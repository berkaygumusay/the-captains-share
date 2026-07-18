from __future__ import annotations

import json
import mimetypes
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import parse_qs, unquote, urlsplit

from .actions import ActionError, ActionRunner, OpenFileResult, open_file
from .audit import AuditError, AuditJournal
from .authority import default_authority_registry
from .commands import CommandError, CommandService
from .paths import PathAccessError, RepositoryPaths
from .project_state import ProjectStateBuilder, ProjectStateError
from .resource_store import ResourceStore, ResourceStoreError
from .snapshot import ProjectSnapshotBuilder, SnapshotRequestError, generated_at


MAX_BODY_BYTES = 4096
MAX_PROJECT_RESPONSE_BYTES = 2_097_152
MAX_CONCURRENT_PROJECT_READS = 4
SESSION_TTL_SECONDS = 300
PROJECT_READ_ROUTES = frozenset(
    {
        "/api/capabilities",
        "/api/snapshot",
        "/api/meeting-brief",
        "/api/project-map",
        "/api/search",
        "/api/overview",
        "/api/files",
        "/api/file",
        "/api/fixtures",
        "/api/records",
        "/api/git/status",
        "/api/git/log",
        "/api/git/diff",
    }
)
STATIC_ROOT = Path(__file__).with_name("static")


class RequestError(ValueError):
    def __init__(self, code: str, status: HTTPStatus = HTTPStatus.BAD_REQUEST):
        super().__init__(code)
        self.code = code
        self.status = status


class AuditHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(
        self,
        address,
        handler,
        *,
        paths: RepositoryPaths,
        snapshot: ProjectSnapshotBuilder,
        project_state: ProjectStateBuilder,
        command_service: CommandService,
        actions: ActionRunner,
        file_opener: Callable[[str], OpenFileResult],
    ):
        super().__init__(address, handler)
        self.paths = paths
        self.snapshot = snapshot
        self.project_state = project_state
        self.command_service = command_service
        self.max_project_reads = MAX_CONCURRENT_PROJECT_READS
        self.project_read_slots = threading.BoundedSemaphore(self.max_project_reads)
        self.actions = actions
        self.file_opener = file_opener
        port = self.server_address[1]
        self.allowed_hosts = frozenset(
            {f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}"}
        )
        self.allowed_origins = frozenset(
            {f"http://127.0.0.1:{port}", f"http://localhost:{port}", f"http://[::1]:{port}"}
        )
        self._session_lock = threading.Lock()
        self.session_capability = secrets.token_urlsafe(32)
        self.session_expires_at = time.monotonic() + SESSION_TTL_SECONDS

    def issue_session(self) -> dict[str, str]:
        with self._session_lock:
            remaining = self.session_expires_at - time.monotonic()
            if remaining <= 0:
                self.session_capability = secrets.token_urlsafe(32)
                self.session_expires_at = time.monotonic() + SESSION_TTL_SECONDS
                remaining = SESSION_TTL_SECONDS
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=remaining)
            return {
                "capability": self.session_capability,
                "expires_at": expires_at.isoformat().replace("+00:00", "Z"),
            }

    def validate_session(self, capability: str) -> None:
        with self._session_lock:
            if time.monotonic() >= self.session_expires_at:
                raise RequestError(
                    "SESSION_CAPABILITY_EXPIRED", HTTPStatus.FORBIDDEN
                )
            if not secrets.compare_digest(capability, self.session_capability):
                raise RequestError(
                    "SESSION_CAPABILITY_INVALID", HTTPStatus.FORBIDDEN
                )


class AuditRequestHandler(BaseHTTPRequestHandler):
    server: AuditHTTPServer
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        try:
            if parsed.path.startswith("/api/"):
                self._handle_get_api(parsed.path, parse_qs(parsed.query, keep_blank_values=True))
            else:
                self._serve_static(parsed.path)
        except RequestError as error:
            self._error(error.status, error.code)
        except (PathAccessError, SnapshotRequestError, ProjectStateError, ResourceStoreError, ActionError, CommandError, AuditError, ValueError) as error:
            self._domain_error(error)
        except Exception:
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "The audit request could not be completed.")

    def do_POST(self) -> None:
        parsed = urlsplit(self.path)
        try:
            if not self._is_mutation_route(parsed.path):
                self._error(HTTPStatus.NOT_FOUND, "ROUTE_NOT_FOUND", "The requested route does not exist.")
                return
            self._require_local_mutation()
            self._require_query_keys(parse_qs(parsed.query, keep_blank_values=True), set())
            body = self._read_json_body()
            if parsed.path == "/api/actions":
                self._require_keys(body, {"action"})
                record = self.server.actions.start(body["action"])
                self._json(HTTPStatus.ACCEPTED, record.to_dict())
                return
            if parsed.path == "/api/open-file":
                self._require_keys(body, {"path"})
                result = self.server.file_opener(body["path"])
                self._json(HTTPStatus.OK, result.to_dict())
                return
            if parsed.path == "/api/commands/prepare":
                prepared = self.server.command_service.prepare(body)
                self._command_json(HTTPStatus.CREATED, prepared.to_dict())
                return
            parsed_command = self._parse_command_action(parsed.path)
            if parsed_command is not None:
                command_id, action = parsed_command
                if body:
                    raise RequestError("REQUEST_FIELDS_INVALID")
                if action == "apply":
                    result = self.server.command_service.apply(command_id)
                    self._command_json(HTTPStatus.OK, result.to_dict())
                elif action == "cancel":
                    result = self.server.command_service.cancel(command_id)
                    self._command_json(HTTPStatus.OK, result.to_dict())
                elif action == "restore":
                    result = self.server.command_service.restore(command_id)
                    self._command_json(HTTPStatus.CREATED, result.to_dict())
                else:
                    raise RequestError("ROUTE_NOT_FOUND", HTTPStatus.NOT_FOUND)
                return
            self._error(HTTPStatus.NOT_FOUND, "ROUTE_NOT_FOUND", "The requested route does not exist.")
        except RequestError as error:
            self._error(error.status, error.code)
        except (PathAccessError, SnapshotRequestError, ProjectStateError, ResourceStoreError, ActionError, CommandError, AuditError, ValueError) as error:
            self._domain_error(error)
        except Exception:
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "The audit request could not be completed.")

    def _handle_get_api(self, path: str, query: dict[str, list[str]]) -> None:
        snapshot = self.server.snapshot
        project_state = self.server.project_state
        acquired = False
        if path in PROJECT_READ_ROUTES:
            acquired = self.server.project_read_slots.acquire(blocking=False)
            if not acquired:
                self._error(
                    HTTPStatus.SERVICE_UNAVAILABLE,
                    "PROJECT_STATE_BUSY",
                    "The project read limit is currently saturated.",
                )
                return
        try:
            if path == "/api/session":
                self._require_query_keys(query, set())
                self._require_local_session_request()
                self._project_json(
                    self.server.issue_session(), snapshot_id="session"
                )
            elif path == "/api/capabilities":
                self._require_query_keys(query, set())
                captured = project_state.capture()
                self._project_json(
                    project_state.capabilities(),
                    snapshot_id=captured.snapshot_id,
                    warnings=captured.warnings,
                )
            elif path == "/api/snapshot":
                self._require_query_keys(query, set())
                data = project_state.snapshot()
                self._project_json(data, snapshot_id=data["snapshot_id"])
            elif path == "/api/meeting-brief":
                self._require_query_keys(query, set())
                data = project_state.meeting_brief()
                self._project_json(data, snapshot_id=data["snapshot_id"])
            elif path == "/api/project-map":
                self._require_query_keys(query, set())
                data = project_state.project_map()
                self._project_json(data, snapshot_id=data["snapshot_id"])
            elif path == "/api/search":
                self._require_query_keys(query, {"query"})
                captured, data = project_state.search_with_state(
                    self._one(query, "query", required=True)
                )
                self._project_json(
                    data,
                    snapshot_id=captured.snapshot_id,
                    warnings=captured.warnings,
                )
            elif path == "/api/overview":
                self._json(HTTPStatus.OK, snapshot.overview())
            elif path == "/api/files":
                self._json(HTTPStatus.OK, snapshot.files(self._one(query, "query", default="")))
            elif path == "/api/file":
                self._json(HTTPStatus.OK, snapshot.file_detail(self._one(query, "path", required=True)))
            elif path == "/api/fixtures":
                self._json(HTTPStatus.OK, snapshot.fixtures())
            elif path == "/api/records":
                self._json(HTTPStatus.OK, snapshot.records(self._one(query, "kind", required=True)))
            elif path == "/api/git/status":
                self._json(HTTPStatus.OK, snapshot.git_status())
            elif path == "/api/git/log":
                raw_limit = self._one(query, "limit", default="30")
                try:
                    limit = int(raw_limit)
                except ValueError as error:
                    raise ValueError("GIT_LOG_LIMIT_INVALID") from error
                self._json(HTTPStatus.OK, snapshot.git_log(limit))
            elif path == "/api/git/diff":
                relative = self._one(query, "path", default="") or None
                self._json(HTTPStatus.OK, snapshot.git_diff(relative))
            elif path.startswith("/api/actions/"):
                run_id = unquote(path.removeprefix("/api/actions/"))
                if not run_id or "/" in run_id:
                    raise ActionError("ACTION_RUN_NOT_FOUND")
                self._json(HTTPStatus.OK, self.server.actions.get(run_id).to_dict())
            elif path == "/api/audit":
                self._require_query_keys(query, set())
                self._command_json(HTTPStatus.OK, self.server.command_service.journal.list())
            elif path.startswith("/api/audit/"):
                self._require_query_keys(query, set())
                audit_id = self._decode_single_id(path.removeprefix("/api/audit/"), "AUDIT_ID_INVALID")
                self._command_json(HTTPStatus.OK, self.server.command_service.journal.get(audit_id))
            elif path.startswith("/api/commands/"):
                self._require_query_keys(query, set())
                command_id = self._decode_single_id(path.removeprefix("/api/commands/"), "COMMAND_ID_INVALID")
                self._command_json(HTTPStatus.OK, self.server.command_service.get(command_id).to_dict())
            else:
                self._error(HTTPStatus.NOT_FOUND, "ROUTE_NOT_FOUND", "The requested route does not exist.")
        finally:
            if acquired:
                self.server.project_read_slots.release()

    @staticmethod
    def _require_query_keys(query: dict[str, list[str]], allowed: set[str]) -> None:
        if not set(query).issubset(allowed):
            raise ValueError("QUERY_PARAMETER_UNKNOWN")

    @staticmethod
    def _one(query: dict[str, list[str]], key: str, *, default: str = "", required: bool = False) -> str:
        values = query.get(key, [])
        if len(values) > 1:
            raise ValueError("QUERY_PARAMETER_REPEATED")
        if not values:
            if required:
                raise ValueError("QUERY_PARAMETER_REQUIRED")
            return default
        return values[0]

    def _read_json_body(self) -> dict[str, Any]:
        if self.headers.get_all("Transfer-Encoding"):
            raise RequestError("TRANSFER_ENCODING_NOT_ALLOWED")
        if self.headers.get_all("Content-Encoding"):
            raise RequestError("CONTENT_ENCODING_NOT_ALLOWED")
        content_types = self.headers.get_all("Content-Type") or []
        if len(content_types) != 1:
            raise RequestError("CONTENT_TYPE_INVALID")
        pieces = [piece.strip().lower() for piece in content_types[0].split(";")]
        if not pieces or pieces[0] != "application/json" or any(
            piece != "charset=utf-8" for piece in pieces[1:]
        ):
            raise RequestError("CONTENT_TYPE_INVALID")
        lengths = self.headers.get_all("Content-Length") or []
        if len(lengths) != 1 or not lengths[0].isdigit():
            raise RequestError("CONTENT_LENGTH_INVALID")
        try:
            length = int(lengths[0])
        except ValueError as error:
            raise RequestError("CONTENT_LENGTH_INVALID") from error
        if length <= 0 or length > MAX_BODY_BYTES:
            raise RequestError("REQUEST_BODY_SIZE_INVALID")
        try:
            body = json.loads(
                self.rfile.read(length).decode("utf-8"),
                object_pairs_hook=self._unique_json_object,
                parse_constant=self._reject_json_constant,
            )
        except (UnicodeError, json.JSONDecodeError, ValueError) as error:
            raise RequestError("REQUEST_JSON_INVALID") from error
        if not isinstance(body, dict):
            raise RequestError("REQUEST_JSON_OBJECT_REQUIRED")
        return body

    @staticmethod
    def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    @staticmethod
    def _reject_json_constant(value: str) -> None:
        raise ValueError(f"invalid JSON constant: {value}")

    def _require_local_mutation(self) -> None:
        host = self._single_header("Host", "HOST_NOT_ALLOWED")
        if host not in self.server.allowed_hosts:
            raise RequestError("HOST_NOT_ALLOWED", HTTPStatus.FORBIDDEN)
        origin = self._single_header("Origin", "ORIGIN_NOT_ALLOWED")
        if origin not in self.server.allowed_origins or origin != f"http://{host}":
            raise RequestError("ORIGIN_NOT_ALLOWED", HTTPStatus.FORBIDDEN)
        capability = self._single_header(
            "X-Project-Session", "SESSION_CAPABILITY_INVALID"
        )
        self.server.validate_session(capability)

    def _require_local_session_request(self) -> None:
        host = self._single_header("Host", "HOST_NOT_ALLOWED")
        if host not in self.server.allowed_hosts:
            raise RequestError("HOST_NOT_ALLOWED", HTTPStatus.FORBIDDEN)
        expected_origin = f"http://{host}"
        fetch_site = self.headers.get_all("Sec-Fetch-Site") or []
        if len(fetch_site) == 1 and fetch_site[0].lower() == "same-origin":
            return
        referers = self.headers.get_all("Referer") or []
        if len(referers) == 1:
            referer = urlsplit(referers[0])
            origin = f"{referer.scheme}://{referer.netloc}"
            if origin == expected_origin:
                return
        origins = self.headers.get_all("Origin") or []
        if len(origins) == 1 and origins[0] == expected_origin:
            return
        raise RequestError(
            "SESSION_REQUEST_NOT_SAME_ORIGIN", HTTPStatus.FORBIDDEN
        )

    def _single_header(self, name: str, code: str) -> str:
        values = self.headers.get_all(name) or []
        if len(values) != 1 or not values[0]:
            raise RequestError(code, HTTPStatus.FORBIDDEN)
        return values[0]

    @staticmethod
    def _is_mutation_route(path: str) -> bool:
        return path in {"/api/actions", "/api/open-file", "/api/commands/prepare"} or path.startswith("/api/commands/")

    def _parse_command_action(self, path: str) -> Optional[tuple[str, str]]:
        if not path.startswith("/api/commands/"):
            return None
        remainder = path.removeprefix("/api/commands/")
        pieces = remainder.rsplit("/", 1)
        if len(pieces) != 2:
            raise RequestError("ROUTE_NOT_FOUND", HTTPStatus.NOT_FOUND)
        command_id = self._decode_single_id(pieces[0], "COMMAND_ID_INVALID")
        action = unquote(pieces[1])
        if "/" in action or action not in {"apply", "cancel", "restore"}:
            raise RequestError("ROUTE_NOT_FOUND", HTTPStatus.NOT_FOUND)
        return command_id, action

    @staticmethod
    def _decode_single_id(raw: str, code: str) -> str:
        decoded = unquote(raw)
        if not decoded or "/" in decoded or "\\" in decoded:
            raise RequestError(code)
        return decoded

    @staticmethod
    def _require_keys(body: dict[str, Any], exact: set[str]) -> None:
        if set(body) != exact or any(not isinstance(body[key], str) or not body[key] for key in exact):
            raise ValueError("REQUEST_FIELDS_INVALID")

    def _serve_static(self, request_path: str) -> None:
        if request_path in ("", "/"):
            relative = "index.html"
        else:
            relative = unquote(request_path.lstrip("/"))
        if not relative or ".." in Path(relative).parts or Path(relative).is_absolute():
            self._error(HTTPStatus.NOT_FOUND, "STATIC_NOT_FOUND")
            return
        candidate = (STATIC_ROOT / relative).resolve()
        try:
            candidate.relative_to(STATIC_ROOT.resolve())
        except ValueError:
            self._error(HTTPStatus.NOT_FOUND, "STATIC_NOT_FOUND")
            return
        if candidate.is_file():
            raw = candidate.read_bytes()
            content_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        elif relative == "index.html":
            raw = b"<!doctype html><html><title>Project Audit Desk</title><body><h1>Project Audit Desk</h1></body></html>"
            content_type = "text/html"
        else:
            self._error(HTTPStatus.NOT_FOUND, "STATIC_NOT_FOUND")
            return
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def _json(self, status: HTTPStatus, data: Any) -> None:
        warnings = data.get("warnings", []) if isinstance(data, dict) else []
        payload = {"ok": True, "data": data, "warnings": warnings}
        raw = self._limited_json(payload, MAX_PROJECT_RESPONSE_BYTES)
        if raw is None:
            self._error(
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                "RESPONSE_TOO_LARGE",
                "The bounded response is too large to serialize.",
            )
            return
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def _project_json(
        self,
        data: Any,
        *,
        snapshot_id: Optional[str] = None,
        warnings: Optional[list[dict[str, str]]] = None,
        status: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        current_snapshot_id = snapshot_id
        if current_snapshot_id is None and isinstance(data, dict):
            current_snapshot_id = data.get("snapshot_id")
        if current_snapshot_id is None:
            current_snapshot_id = "capabilities"
        response_warnings = warnings
        if response_warnings is None:
            response_warnings = data.get("warnings", []) if isinstance(data, dict) else []
        payload = {
            "ok": True,
            "generated_at": generated_at(),
            "snapshot_id": current_snapshot_id,
            "data": data,
            "warnings": response_warnings,
        }
        raw = self._limited_json(payload, MAX_PROJECT_RESPONSE_BYTES)
        if raw is None:
            self._error(
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                "RESPONSE_TOO_LARGE",
                "The bounded project response is too large to serialize.",
            )
            return
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def _command_json(self, status: HTTPStatus, data: Any) -> None:
        self._project_json(data, snapshot_id="commands", warnings=[], status=status)

    def _domain_error(self, error: Exception) -> None:
        code = str(error) or type(error).__name__
        status = HTTPStatus.BAD_REQUEST
        if code in {"COMMAND_NOT_FOUND", "AUDIT_NOT_FOUND"}:
            status = HTTPStatus.NOT_FOUND
        elif code in {
            "RESOURCE_REVISION_CONFLICT",
            "RESTORE_STATE_CONFLICT",
            "COMMAND_STATE_INVALID",
            "RESTORE_ALREADY_APPLIED",
        }:
            status = HTTPStatus.CONFLICT
        elif code == "COMMAND_EXPIRED":
            status = HTTPStatus.GONE
        elif code == "COMMAND_PLANE_RECOVERY_REQUIRED":
            status = HTTPStatus.SERVICE_UNAVAILABLE
        self._error(status, code)

    @staticmethod
    def _limited_json(payload: Any, limit: int) -> Optional[bytes]:
        raw = bytearray()
        encoder = json.JSONEncoder(ensure_ascii=False, separators=(",", ":"))
        for chunk in encoder.iterencode(payload):
            encoded = chunk.encode("utf-8")
            if len(raw) + len(encoded) > limit:
                return None
            raw.extend(encoded)
        return bytes(raw)

    def _error(self, status: HTTPStatus, code: str, message: Optional[str] = None) -> None:
        payload = {"ok": False, "error": {"code": code, "message": message or code.replace("_", " ").title()}}
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)


def create_server(
    root: Path,
    *,
    port: int = 8765,
    action_runner: Optional[ActionRunner] = None,
    file_opener: Optional[Callable[[str], OpenFileResult]] = None,
) -> AuditHTTPServer:
    paths = RepositoryPaths(Path(root))
    snapshot = ProjectSnapshotBuilder(paths)
    registry = default_authority_registry()
    store = ResourceStore(paths, registry)
    project_state = ProjectStateBuilder(paths, registry, store)
    journal = AuditJournal(
        paths.root / "docs" / "production" / "project-command-audit.jsonl",
        root=paths.root,
    )
    command_service = CommandService(store, registry, journal)
    actions = action_runner or ActionRunner(paths.root)
    opener = file_opener or (lambda relative: open_file(relative, paths))
    return AuditHTTPServer(
        ("127.0.0.1", port),
        AuditRequestHandler,
        paths=paths,
        snapshot=snapshot,
        project_state=project_state,
        command_service=command_service,
        actions=actions,
        file_opener=opener,
    )
