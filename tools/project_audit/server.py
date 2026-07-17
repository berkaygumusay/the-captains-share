from __future__ import annotations

import json
import mimetypes
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import parse_qs, unquote, urlsplit

from .actions import ActionError, ActionRunner, OpenFileResult, open_file
from .authority import default_authority_registry
from .paths import PathAccessError, RepositoryPaths
from .project_state import ProjectStateBuilder, ProjectStateError
from .resource_store import ResourceStore, ResourceStoreError
from .snapshot import ProjectSnapshotBuilder, SnapshotRequestError, generated_at


MAX_BODY_BYTES = 4096
MAX_PROJECT_RESPONSE_BYTES = 2_097_152
MAX_CONCURRENT_PROJECT_READS = 4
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
        actions: ActionRunner,
        file_opener: Callable[[str], OpenFileResult],
    ):
        super().__init__(address, handler)
        self.paths = paths
        self.snapshot = snapshot
        self.project_state = project_state
        self.max_project_reads = MAX_CONCURRENT_PROJECT_READS
        self.project_read_slots = threading.BoundedSemaphore(self.max_project_reads)
        self.actions = actions
        self.file_opener = file_opener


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
        except (PathAccessError, SnapshotRequestError, ProjectStateError, ResourceStoreError, ActionError, ValueError) as error:
            self._error(HTTPStatus.BAD_REQUEST, str(error) or type(error).__name__)
        except Exception:
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "The audit request could not be completed.")

    def do_POST(self) -> None:
        parsed = urlsplit(self.path)
        try:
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
            self._error(HTTPStatus.NOT_FOUND, "ROUTE_NOT_FOUND", "The requested route does not exist.")
        except (PathAccessError, SnapshotRequestError, ProjectStateError, ResourceStoreError, ActionError, ValueError) as error:
            self._error(HTTPStatus.BAD_REQUEST, str(error) or type(error).__name__)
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
            if path == "/api/capabilities":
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
        media_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
        if media_type != "application/json":
            raise ValueError("CONTENT_TYPE_INVALID")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as error:
            raise ValueError("CONTENT_LENGTH_INVALID") from error
        if length <= 0 or length > MAX_BODY_BYTES:
            raise ValueError("REQUEST_BODY_SIZE_INVALID")
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as error:
            raise ValueError("REQUEST_JSON_INVALID") from error
        if not isinstance(body, dict):
            raise ValueError("REQUEST_JSON_OBJECT_REQUIRED")
        return body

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
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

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
    project_state = ProjectStateBuilder(paths, registry, ResourceStore(paths, registry))
    actions = action_runner or ActionRunner(paths.root)
    opener = file_opener or (lambda relative: open_file(relative, paths))
    return AuditHTTPServer(
        ("127.0.0.1", port),
        AuditRequestHandler,
        paths=paths,
        snapshot=snapshot,
        project_state=project_state,
        actions=actions,
        file_opener=opener,
    )
