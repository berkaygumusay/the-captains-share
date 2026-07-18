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

from .actions import OpenFileResult, open_file
from .audit import AuditError, AuditJournal
from .authority import default_authority_registry
from .commands import CommandError, CommandService
from .jobs import JOB_ID_PATTERN, RUN_ID_PATTERN, UNAVAILABLE_SNAPSHOT_ID, JobError, JobRun, JobRunner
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


class RecoveryRequiredJobRunner:
    """Fail-closed job plane used when persistent history cannot be trusted."""

    @staticmethod
    def _raise():
        raise JobError("JOB_PLANE_RECOVERY_REQUIRED")

    def list_specs(self): self._raise()
    def list_runs(self): self._raise()
    def list_runs_with_snapshot(self): self._raise()
    def spec(self, _job_id): self._raise()
    def get(self, _run_id): self._raise()
    def get_with_snapshot(self, _run_id): self._raise()
    def start(self, _job_id): self._raise()
    def cancel(self, _run_id): self._raise()
    def last_known_good(self, _job_id): self._raise()
    def verification_state(self) -> str: return "not_run"
    def shutdown(self) -> None: return None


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
        jobs: JobRunner,
        file_opener: Callable[[str], OpenFileResult],
    ):
        super().__init__(address, handler)
        self.paths = paths
        self.snapshot = snapshot
        self.project_state = project_state
        self.command_service = command_service
        self.max_project_reads = MAX_CONCURRENT_PROJECT_READS
        self.project_read_slots = threading.BoundedSemaphore(self.max_project_reads)
        self.jobs = jobs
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

    def server_close(self) -> None:
        try:
            self.jobs.shutdown()
        finally:
            super().server_close()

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
        except (PathAccessError, SnapshotRequestError, ProjectStateError, ResourceStoreError, JobError, CommandError, AuditError, ValueError) as error:
            self._domain_error(error)
        except Exception:
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "The audit request could not be completed.")

    def do_POST(self) -> None:
        parsed = urlsplit(self.path)
        try:
            route, route_id = self._parse_mutation_route(parsed.path)
            self._require_local_mutation()
            self._require_query_keys(parse_qs(parsed.query, keep_blank_values=True), set())
            body = self._read_json_body()
            if route == "job-start":
                self._require_keys(body, set())
                try:
                    record = self.server.jobs.start(route_id)
                except JobError as error:
                    if str(error) == "JOB_NOT_ALLOWED":
                        raise RequestError("JOB_NOT_FOUND", HTTPStatus.NOT_FOUND) from error
                    raise
                self._project_json(record.to_dict(), snapshot_id=record.snapshot_id, status=HTTPStatus.ACCEPTED)
                return
            if route == "job-cancel":
                self._require_keys(body, set())
                record = self.server.jobs.cancel(route_id)
                self._project_json(record.to_dict(), snapshot_id=record.finished_snapshot_id or record.snapshot_id)
                return
            if route == "open-file":
                self._require_keys(body, {"path"})
                result = self.server.file_opener(body["path"])
                self._json(HTTPStatus.OK, result.to_dict())
                return
            if route == "command-prepare":
                prepared = self.server.command_service.prepare(body)
                self._command_json(HTTPStatus.CREATED, prepared.to_dict())
                return
            if route == "command-action":
                command_id, action = route_id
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
        except (PathAccessError, SnapshotRequestError, ProjectStateError, ResourceStoreError, JobError, CommandError, AuditError, ValueError) as error:
            self._domain_error(error)
        except Exception:
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR", "The audit request could not be completed.")

    def _handle_get_api(self, path: str, query: dict[str, list[str]]) -> None:
        snapshot = self.server.snapshot
        project_state = self.server.project_state
        acquired = False
        if self._is_project_read_route(path):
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
            elif path == "/api/jobs":
                self._require_query_keys(query, set())
                snapshot_id, runs = self.server.jobs.list_runs_with_snapshot()
                self._project_json(self._jobs_summary(runs), snapshot_id=snapshot_id, warnings=self._job_warnings(snapshot_id))
            elif path.startswith("/api/jobs/"):
                self._require_query_keys(query, set())
                job_id = self._decode_job_id(path.removeprefix("/api/jobs/"))
                try:
                    spec = self.server.jobs.spec(job_id)
                except JobError as error:
                    if str(error) == "JOB_NOT_ALLOWED":
                        raise RequestError("JOB_NOT_FOUND", HTTPStatus.NOT_FOUND) from error
                    raise
                snapshot_id, all_runs = self.server.jobs.list_runs_with_snapshot()
                selected = [run for run in all_runs if run.job_id == job_id]
                last_good = self._last_good(selected)
                self._project_json({"spec": spec.to_dict(), "runs": [self._job_summary(run) for run in selected], "last_known_good": self._job_summary(last_good) if last_good else None}, snapshot_id=snapshot_id, warnings=self._job_warnings(snapshot_id))
            elif path.startswith("/api/job-runs/"):
                self._require_query_keys(query, set())
                run_id = self._decode_job_run_id(path.removeprefix("/api/job-runs/"))
                snapshot_id, run = self.server.jobs.get_with_snapshot(run_id)
                self._project_json(run.to_dict(), snapshot_id=snapshot_id, warnings=self._job_warnings(snapshot_id))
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
    def _is_project_read_route(path: str) -> bool:
        return path in PROJECT_READ_ROUTES or path == "/api/jobs" or path.startswith("/api/jobs/") or path.startswith("/api/job-runs/")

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

    def _parse_mutation_route(self, path: str) -> tuple[str, Any]:
        """Resolve and validate a POST route before reading auth or request bytes."""
        if path == "/api/open-file":
            return "open-file", None
        if path == "/api/commands/prepare":
            return "command-prepare", None
        if path.startswith("/api/jobs/"):
            job_id = self._parse_job_start(path)
            if job_id is not None:
                return "job-start", job_id
            raise RequestError("ROUTE_NOT_FOUND", HTTPStatus.NOT_FOUND)
        if path.startswith("/api/job-runs/"):
            run_id = self._parse_job_cancel(path)
            if run_id is not None:
                return "job-cancel", run_id
            raise RequestError("ROUTE_NOT_FOUND", HTTPStatus.NOT_FOUND)
        if path.startswith("/api/commands/"):
            command = self._parse_command_action(path)
            if command is not None:
                return "command-action", command
        raise RequestError("ROUTE_NOT_FOUND", HTTPStatus.NOT_FOUND)

    def _parse_job_start(self, path: str) -> Optional[str]:
        if not path.startswith("/api/jobs/") or not path.endswith("/runs"):
            return None
        raw = path[len("/api/jobs/") : -len("/runs")]
        return self._decode_job_id(raw)

    def _parse_job_cancel(self, path: str) -> Optional[str]:
        if not path.startswith("/api/job-runs/") or not path.endswith("/cancel"):
            return None
        raw = path[len("/api/job-runs/") : -len("/cancel")]
        return self._decode_job_run_id(raw)

    @staticmethod
    def _decode_job_id(raw: str) -> str:
        decoded = unquote(raw)
        if "/" in decoded or "\\" in decoded or JOB_ID_PATTERN.fullmatch(decoded) is None:
            raise RequestError("JOB_ID_INVALID")
        return decoded

    @staticmethod
    def _decode_job_run_id(raw: str) -> str:
        decoded = unquote(raw)
        if "/" in decoded or "\\" in decoded or RUN_ID_PATTERN.fullmatch(decoded) is None:
            raise RequestError("JOB_RUN_ID_INVALID")
        return decoded

    @staticmethod
    def _job_summary(run: JobRun) -> dict[str, Any]:
        return {
            "run_id": run.run_id,
            "job_id": run.job_id,
            "title": run.title,
            "state": run.state,
            "started_at": run.started_at,
            "finished_at": run.finished_at,
            "duration_seconds": run.duration_seconds,
            "returncode": run.returncode,
            "output_truncated": run.output_truncated,
            "snapshot_id": run.snapshot_id,
            "finished_snapshot_id": run.finished_snapshot_id,
            "source_changed_during_run": run.source_changed_during_run,
            "stale": run.stale,
            "read_only": run.read_only,
        }

    @staticmethod
    def _last_good(runs: list[JobRun]) -> Optional[JobRun]:
        return next((run for run in runs if run.state == "passed" and not run.stale and not run.source_changed_during_run), None)

    @staticmethod
    def _job_warnings(snapshot_id: str) -> list[dict[str, str]]:
        if snapshot_id != UNAVAILABLE_SNAPSHOT_ID:
            return []
        return [{
            "code": "JOB_PROVENANCE_UNAVAILABLE",
            "message": "Current source provenance is unavailable; persisted job evidence is marked stale.",
        }]

    def _jobs_summary(self, runs: list[JobRun]) -> dict[str, Any]:
        specs = self.server.jobs.list_specs()
        last_good = {}
        for spec in specs:
            record = self._last_good([run for run in runs if run.job_id == spec["job_id"]])
            last_good[spec["job_id"]] = self._job_summary(record) if record else None
        return {"specs": specs, "runs": [self._job_summary(run) for run in runs], "last_known_good": last_good}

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
        if code in {"COMMAND_NOT_FOUND", "AUDIT_NOT_FOUND", "JOB_RUN_NOT_FOUND"}:
            status = HTTPStatus.NOT_FOUND
        elif code in {"JOB_NOT_ALLOWED", "JOB_NOT_FOUND"}:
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
        elif code in {"JOB_ALREADY_RUNNING", "JOB_STATE_INVALID", "JOB_RUN_STATE_INVALID"}:
            status = HTTPStatus.CONFLICT
        elif code == "JOB_PLANE_RECOVERY_REQUIRED" or code.startswith("JOB_HISTORY_"):
            status = HTTPStatus.SERVICE_UNAVAILABLE
        if code == "JOB_STATE_INVALID":
            code = "JOB_RUN_STATE_INVALID"
        elif code.startswith("JOB_HISTORY_") or code == "JOB_PLANE_RECOVERY_REQUIRED":
            code = "JOB_HISTORY_RECOVERY_REQUIRED"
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
    job_runner: Optional[JobRunner] = None,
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
    if job_runner is not None:
        jobs = job_runner
    else:
        try:
            jobs = JobRunner(
                paths.root,
                project_state,
                history_path=paths.root / "docs" / "production" / "project-command-job-history.json",
            )
        except JobError as error:
            if str(error) not in {"JOB_HISTORY_PATH_INVALID", "JOB_HISTORY_TOO_LARGE", "JOB_HISTORY_INVALID", "JOB_HISTORY_BUSY", "JOB_HISTORY_LOCK_UNAVAILABLE"}:
                raise
            jobs = RecoveryRequiredJobRunner()
    project_state.set_verification_provider(jobs.verification_state)
    opener = file_opener or (lambda relative: open_file(relative, paths))
    return AuditHTTPServer(
        ("127.0.0.1", port),
        AuditRequestHandler,
        paths=paths,
        snapshot=snapshot,
        project_state=project_state,
        command_service=command_service,
        jobs=jobs,
        file_opener=opener,
    )
