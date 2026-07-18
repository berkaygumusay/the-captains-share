from __future__ import annotations

import json
import hashlib
import os
import re
import signal
import stat
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Optional

from .project_state import ProjectStateBuilder
from .paths import RepositoryPaths
from .safe_io import AtomicWriteError, read_exact_regular_bytes
from .sources import run_git_read

try:
    import fcntl
except ImportError:  # pragma: no cover - the command center targets POSIX hosts
    fcntl = None  # type: ignore[assignment]


MAX_JOB_HISTORY_BYTES = 16_777_216
MAX_JOB_HISTORY_RUNS = 200
MAX_JOB_INPUT_FILES = 10_000
MAX_JOB_INPUT_FILE_BYTES = 1_048_576
MAX_JOB_INPUT_TOTAL_BYTES = 16_777_216
OUTPUT_DRAIN_GRACE_SECONDS = 0.25
TERMINATE_GRACE_SECONDS = 1.0
JOB_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
RUN_ID_PATTERN = re.compile(r"^JOB-[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
TERMINAL_STATES = frozenset({"passed", "failed", "timed_out", "canceled", "interrupted"})
RUN_STATES = frozenset({"running", *TERMINAL_STATES})
UNAVAILABLE_SNAPSHOT_ID = hashlib.sha256(b"jobs-unavailable").hexdigest()[:24]
HISTORY_FIELDS = frozenset(
    {
        "run_id",
        "job_id",
        "title",
        "argv",
        "state",
        "started_at",
        "finished_at",
        "duration_seconds",
        "returncode",
        "output",
        "output_truncated",
        "snapshot_id",
        "source_hashes",
        "finished_snapshot_id",
        "finished_source_hashes",
        "source_changed_during_run",
        "concurrency_class",
        "read_only",
    }
)


class JobError(ValueError):
    """A declared job or its persistent history is invalid or unavailable."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class JobSpec:
    job_id: str
    title: str
    argv: tuple[str, ...]
    timeout_seconds: float
    output_limit: int
    concurrency_class: str
    read_only: bool

    def __post_init__(self) -> None:
        valid_argv = (
            isinstance(self.argv, tuple)
            and bool(self.argv)
            and all(isinstance(value, str) and value and "\x00" not in value for value in self.argv)
        )
        if (
            not isinstance(self.job_id, str)
            or JOB_ID_PATTERN.fullmatch(self.job_id) is None
            or not isinstance(self.title, str)
            or not self.title.strip()
            or not valid_argv
            or type(self.timeout_seconds) not in {int, float}
            or self.timeout_seconds <= 0
            or type(self.output_limit) is not int
            or self.output_limit <= 0
            or not isinstance(self.concurrency_class, str)
            or JOB_ID_PATTERN.fullmatch(self.concurrency_class) is None
            or type(self.read_only) is not bool
        ):
            raise JobError("JOB_SPEC_INVALID")

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["argv"] = list(self.argv)
        return value


@dataclass(frozen=True)
class JobRun:
    run_id: str
    job_id: str
    title: str
    argv: tuple[str, ...]
    state: str
    started_at: str
    finished_at: Optional[str]
    duration_seconds: Optional[float]
    returncode: Optional[int]
    output: str
    output_truncated: bool
    snapshot_id: str
    source_hashes: dict[str, str]
    finished_snapshot_id: Optional[str]
    finished_source_hashes: Optional[dict[str, str]]
    source_changed_during_run: bool
    concurrency_class: str
    read_only: bool
    stale: bool = False

    @property
    def action(self) -> str:
        return self.job_id

    def to_history_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value.pop("stale", None)
        value["argv"] = list(self.argv)
        return value

    def to_dict(self) -> dict[str, Any]:
        value = self.to_history_dict()
        value["stale"] = self.stale
        return value

    def to_action_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "action": self.job_id,
            "state": self.state,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "duration_seconds": self.duration_seconds,
            "returncode": self.returncode,
            "output": self.output,
            "output_truncated": self.output_truncated,
        }


def _append_bounded_tail(current: bytes, chunk: bytes, limit: int) -> tuple[bytes, bool]:
    combined = current + chunk
    if len(combined) <= limit:
        return combined, False
    return combined[-limit:], True


def _decode_utf8_tail(data: bytes, limit: int) -> tuple[str, bool]:
    if limit <= 0:
        return "", bool(data)
    bounded = data[-limit:]
    decoded = bounded.decode("utf-8", errors="replace")
    encoded_size = 0
    start = len(decoded)
    for index in range(len(decoded) - 1, -1, -1):
        size = len(decoded[index].encode("utf-8"))
        if encoded_size + size > limit:
            break
        encoded_size += size
        start = index
    return decoded[start:], len(data) > limit or start > 0


_HISTORY_LOCKS_GUARD = threading.Lock()
_HISTORY_LOCKS: dict[str, threading.RLock] = {}


def _history_lock(path: Path) -> threading.RLock:
    key = str(path)
    with _HISTORY_LOCKS_GUARD:
        return _HISTORY_LOCKS.setdefault(key, threading.RLock())


class JobRunner:
    def __init__(
        self,
        root: Path,
        project_state: ProjectStateBuilder,
        *,
        history_path: Path,
        python_executable: str = sys.executable,
        specs: Optional[Mapping[str, JobSpec]] = None,
    ):
        self._requested_root = Path(root).absolute()
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise JobError("JOB_ROOT_INVALID")
        self.project_state = project_state
        self._paths = RepositoryPaths(self.root)
        self.history_path = self._canonical_history_path(history_path)
        self._history_lock = _history_lock(self.history_path)
        self._history_parent_fd = self._open_history_parent()
        self._closed = False
        try:
            self._acquire_history_owner()
        except Exception:
            os.close(self._history_parent_fd)
            self._history_parent_fd = -1
            raise
        defaults = (
            JobSpec(
                "tests",
                "Test paketi",
                (python_executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"),
                60.0,
                131_072,
                "verification",
                True,
            ),
            JobSpec(
                "week2-verifier",
                "Week 2 doğrulayıcısı",
                (python_executable, "tools/verify_m0_week2.py"),
                60.0,
                131_072,
                "verification",
                True,
            ),
        )
        selected = dict(specs) if specs is not None else {spec.job_id: spec for spec in defaults}
        if not selected or any(key != spec.job_id for key, spec in selected.items()):
            raise JobError("JOB_SPEC_INVALID")
        self._specs = selected
        self._lock = threading.RLock()
        self._runs: dict[str, JobRun] = {}
        self._order: list[str] = []
        self._active_classes: dict[str, str] = {}
        self._processes: dict[str, subprocess.Popen] = {}
        self._cancel_events: dict[str, threading.Event] = {}
        self._blocked = False
        try:
            self._load_history()
        except Exception:
            self._release_history_owner()
            raise

    def _open_history_parent(self) -> int:
        relative = self.history_path.relative_to(self.root)
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(self.root, flags)
        try:
            for part in relative.parts[:-1]:
                child = os.open(part, flags, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = child
            return descriptor
        except Exception:
            os.close(descriptor)
            raise

    def _acquire_history_owner(self) -> None:
        if fcntl is None:
            raise JobError("JOB_HISTORY_LOCK_UNAVAILABLE")
        try:
            fcntl.flock(self._history_parent_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise JobError("JOB_HISTORY_BUSY") from error

    def _release_history_owner(self) -> None:
        descriptor = getattr(self, "_history_parent_fd", -1)
        if descriptor < 0:
            return
        try:
            if fcntl is not None:
                fcntl.flock(descriptor, fcntl.LOCK_UN)
        finally:
            os.close(descriptor)
            self._history_parent_fd = -1
            self._closed = True

    def _require_history_parent(self) -> None:
        if self._history_parent_fd < 0 or self._closed:
            raise JobError("JOB_HISTORY_OWNER_CLOSED")
        try:
            held = os.fstat(self._history_parent_fd)
            current = os.stat(self.history_path.parent, follow_symlinks=False)
        except OSError as error:
            raise JobError("JOB_HISTORY_PATH_CHANGED") from error
        if not stat.S_ISDIR(current.st_mode) or (held.st_dev, held.st_ino) != (current.st_dev, current.st_ino):
            raise JobError("JOB_HISTORY_PATH_CHANGED")

    def _canonical_history_path(self, history_path: Path) -> Path:
        try:
            requested = Path(history_path)
            if not requested.is_absolute():
                relative = requested
            else:
                relative = requested.absolute().relative_to(self._requested_root)
            if not relative.parts or ".." in relative.parts:
                raise JobError("JOB_HISTORY_PATH_INVALID")
            current = self.root
            for part in relative.parts:
                current = current / part
                if current.is_symlink():
                    raise JobError("JOB_HISTORY_PATH_INVALID")
            canonical = current
            canonical.relative_to(self.root)
            if not canonical.exists() or canonical.is_symlink():
                raise JobError("JOB_HISTORY_PATH_INVALID")
            metadata = os.lstat(canonical)
            if not stat.S_ISREG(metadata.st_mode):
                raise JobError("JOB_HISTORY_PATH_INVALID")
            return canonical
        except JobError:
            raise
        except (FileNotFoundError, OSError, ValueError) as error:
            raise JobError("JOB_HISTORY_PATH_INVALID") from error

    def spec(self, job_id: str) -> JobSpec:
        try:
            return self._specs[job_id]
        except (KeyError, TypeError) as error:
            raise JobError("JOB_NOT_ALLOWED") from error

    def list_specs(self) -> list[dict[str, Any]]:
        return [self._specs[key].to_dict() for key in sorted(self._specs)]

    def start(self, job_id: str) -> JobRun:
        spec = self.spec(job_id)
        run_id = f"JOB-{uuid.uuid4().hex}"
        with self._lock:
            if self._blocked or self._closed:
                raise JobError("JOB_PLANE_RECOVERY_REQUIRED")
            if spec.concurrency_class in self._active_classes:
                raise JobError("JOB_ALREADY_RUNNING")
            self._active_classes[spec.concurrency_class] = run_id
        try:
            captured = self.project_state.capture()
            source_hashes = self._job_input_hashes(captured)
        except Exception:
            with self._lock:
                if self._active_classes.get(spec.concurrency_class) == run_id:
                    self._active_classes.pop(spec.concurrency_class, None)
            raise
        run = JobRun(
            run_id=run_id,
            job_id=spec.job_id,
            title=spec.title,
            argv=spec.argv,
            state="running",
            started_at=_now(),
            finished_at=None,
            duration_seconds=None,
            returncode=None,
            output="",
            output_truncated=False,
            snapshot_id=captured.snapshot_id,
            source_hashes=source_hashes,
            finished_snapshot_id=None,
            finished_source_hashes=None,
            source_changed_during_run=False,
            concurrency_class=spec.concurrency_class,
            read_only=spec.read_only,
        )
        with self._lock:
            self._runs[run.run_id] = run
            self._order.append(run.run_id)
            self._cancel_events[run.run_id] = threading.Event()
            try:
                self._persist_locked()
            except Exception:
                self._blocked = True
                self._runs.pop(run.run_id, None)
                self._order.remove(run.run_id)
                self._active_classes.pop(spec.concurrency_class, None)
                self._cancel_events.pop(run.run_id, None)
                raise
        threading.Thread(target=self._execute, args=(run.run_id, spec), daemon=True).start()
        return self.get(run.run_id)

    def cancel(self, run_id: str) -> JobRun:
        with self._lock:
            run = self._require_run(run_id)
            if run.state != "running":
                raise JobError("JOB_STATE_INVALID")
            event = self._cancel_events[run_id]
            event.set()
            process = self._processes.get(run_id)
        if process is not None:
            self._terminate_process_group(process)
        deadline = time.monotonic() + TERMINATE_GRACE_SECONDS + 1.5
        while time.monotonic() < deadline:
            current = self.get(run_id)
            if current.state != "running":
                return current
            time.sleep(0.01)
        raise JobError("JOB_CANCEL_FAILED")

    def shutdown(self) -> None:
        with self._lock:
            active = list(self._active_classes.values())
        failure: Optional[JobError] = None
        try:
            for run_id in active:
                try:
                    self.cancel(run_id)
                except JobError as error:
                    if str(error) != "JOB_STATE_INVALID" and failure is None:
                        failure = error
        finally:
            self._release_history_owner()
        if failure is not None:
            raise failure

    def __del__(self) -> None:
        try:
            self._release_history_owner()
        except Exception:
            pass

    def get(self, run_id: str) -> JobRun:
        with self._lock:
            run = self._require_run(run_id)
        if run.state == "running":
            return run
        return self._derive_stale(run)

    def get_with_snapshot(self, run_id: str) -> tuple[str, JobRun]:
        with self._lock:
            run = self._require_run(run_id)
        if run.state == "running":
            return run.snapshot_id, run
        try:
            captured = self.project_state.capture()
            current = self._job_input_hashes(captured)
        except Exception:
            return UNAVAILABLE_SNAPSHOT_ID, replace(run, stale=True)
        return captured.snapshot_id, replace(
            run,
            stale=run.source_changed_during_run or run.source_hashes != current,
        )

    def list_runs(self) -> list[JobRun]:
        return self.list_runs_with_snapshot()[1]

    def list_runs_with_snapshot(self) -> tuple[str, list[JobRun]]:
        try:
            captured = self.project_state.capture()
            current = self._job_input_hashes(captured)
            snapshot_id = captured.snapshot_id
        except Exception:
            current = None
            snapshot_id = UNAVAILABLE_SNAPSHOT_ID
        with self._lock:
            runs = [self._runs[run_id] for run_id in reversed(self._order)]
        return snapshot_id, [replace(run, stale=current is None or run.source_changed_during_run or run.source_hashes != current) for run in runs]

    def last_known_good(self, job_id: str) -> Optional[JobRun]:
        self.spec(job_id)
        for run in self.list_runs():
            if run.job_id == job_id and run.state == "passed" and not run.stale and not run.source_changed_during_run:
                return run
        return None

    def verification_state(self) -> str:
        runs = [run for run in self.list_runs() if run.job_id == "tests"]
        if not runs:
            return "not_run"
        newest = runs[0]
        if newest.state == "running":
            return "running"
        if newest.state == "passed":
            return "passed/stale" if newest.stale else "passed/fresh"
        return "failed"

    def _require_run(self, run_id: str) -> JobRun:
        if not isinstance(run_id, str) or RUN_ID_PATTERN.fullmatch(run_id) is None:
            raise JobError("JOB_RUN_ID_INVALID")
        try:
            return self._runs[run_id]
        except KeyError as error:
            raise JobError("JOB_RUN_NOT_FOUND") from error

    def _derive_stale(self, run: JobRun) -> JobRun:
        try:
            stale = run.source_changed_during_run or run.source_hashes != self._current_source_hashes()
        except Exception:
            stale = True
        return replace(run, stale=stale)

    @staticmethod
    def _registered_source_hashes(captured) -> dict[str, str]:
        return {
            f"{revision.kind}:{revision.path}": revision.sha256
            for revision in sorted(captured.revisions, key=lambda item: (item.kind, item.path))
        }

    def _current_source_hashes(self) -> dict[str, str]:
        captured = self.project_state.capture()
        return self._job_input_hashes(captured)

    def _job_input_hashes(self, captured) -> dict[str, str]:
        hashes = self._registered_source_hashes(captured)
        listing = run_git_read(
            self._paths,
            ["ls-files", "-co", "--exclude-standard", "-z"],
            timeout=10,
            max_bytes=1_048_576,
        )
        if not listing.available or listing.returncode != 0 or listing.truncated:
            raise JobError("JOB_PROVENANCE_UNAVAILABLE")
        relative_history = self.history_path.relative_to(self.root).as_posix()
        candidates = sorted({value for value in listing.stdout.split("\0") if value})
        if len(candidates) > MAX_JOB_INPUT_FILES:
            raise JobError("JOB_PROVENANCE_TOO_LARGE")
        total = 0
        for relative in candidates:
            if relative == relative_history or relative.startswith(f"{relative_history}."):
                continue
            path = Path(relative)
            if path.is_absolute() or ".." in path.parts or path.as_posix() != relative:
                raise JobError("JOB_PROVENANCE_PATH_INVALID")
            target = self.root / path
            try:
                data = read_exact_regular_bytes(target, MAX_JOB_INPUT_FILE_BYTES)
            except AtomicWriteError as error:
                raise JobError("JOB_PROVENANCE_PATH_INVALID") from error
            total += len(data)
            if total > MAX_JOB_INPUT_TOTAL_BYTES:
                raise JobError("JOB_PROVENANCE_TOO_LARGE")
            hashes[f"file:{relative}"] = hashlib.sha256(data).hexdigest()
        head = run_git_read(self._paths, ["rev-parse", "HEAD"], timeout=5, max_bytes=256)
        if not head.available or head.returncode != 0 or head.truncated:
            raise JobError("JOB_PROVENANCE_UNAVAILABLE")
        hashes["git:HEAD"] = head.stdout.strip()
        return hashes

    def _execute(self, run_id: str, spec: JobSpec) -> None:
        began = time.monotonic()
        process: Optional[subprocess.Popen] = None
        reader: Optional[threading.Thread] = None
        captured = bytearray()
        capture_truncated = False
        read_errors: list[Exception] = []
        state = "failed"
        returncode: Optional[int] = None
        failure_message = ""
        cancel_event = self._cancel_events[run_id]
        try:
            if cancel_event.is_set():
                state = "canceled"
                return
            process = subprocess.Popen(
                spec.argv,
                cwd=self.root,
                env=self._bounded_environment(spec),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                shell=False,
                text=False,
                start_new_session=True,
                close_fds=True,
            )
            if process.stdout is None:
                raise subprocess.SubprocessError("JOB_OUTPUT_PIPE_UNAVAILABLE")
            with self._lock:
                self._processes[run_id] = process
            if cancel_event.is_set():
                self._terminate_process_group(process)

            def drain() -> None:
                nonlocal capture_truncated
                try:
                    while True:
                        chunk = os.read(process.stdout.fileno(), 4096)
                        if not chunk:
                            return
                        tail, truncated = _append_bounded_tail(bytes(captured), chunk, spec.output_limit)
                        captured[:] = tail
                        capture_truncated = capture_truncated or truncated
                        output, decoding_truncated = _decode_utf8_tail(bytes(captured), spec.output_limit)
                        with self._lock:
                            current = self._runs[run_id]
                            self._runs[run_id] = replace(
                                current,
                                output=output,
                                output_truncated=capture_truncated or decoding_truncated,
                            )
                except Exception as error:
                    read_errors.append(error)

            reader = threading.Thread(target=drain, daemon=True)
            reader.start()
            try:
                returncode = process.wait(timeout=spec.timeout_seconds)
                state = "canceled" if cancel_event.is_set() else ("passed" if returncode == 0 else "failed")
            except subprocess.TimeoutExpired:
                self._terminate_process_group(process)
                returncode = process.returncode
                state = "timed_out"
        except Exception as error:
            failure_message = f"{type(error).__name__}: {error}"
            state = "canceled" if cancel_event.is_set() else "failed"
        finally:
            if reader is not None:
                reader.join(OUTPUT_DRAIN_GRACE_SECONDS)
                if reader.is_alive() and process is not None:
                    self._kill_process_group(process)
                    reader.join(OUTPUT_DRAIN_GRACE_SECONDS)
                if reader.is_alive():
                    failure_message = "SubprocessError: JOB_OUTPUT_READER_STUCK"
                    state = "failed"
            if process is not None and process.stdout is not None and (reader is None or not reader.is_alive()):
                process.stdout.close()
            if read_errors:
                failure_message = "SubprocessError: JOB_OUTPUT_READ_FAILED"
                state = "failed"
            output, decoding_truncated = _decode_utf8_tail(bytes(captured), spec.output_limit)
            if failure_message:
                failure_bytes = failure_message.encode("utf-8")
                tail, appended_truncated = _append_bounded_tail(bytes(captured), failure_bytes, spec.output_limit)
                output, decoding_truncated = _decode_utf8_tail(tail, spec.output_limit)
                capture_truncated = capture_truncated or appended_truncated
            finished_snapshot_id: Optional[str] = None
            finished_source_hashes: Optional[dict[str, str]] = None
            source_changed = True
            try:
                finished_capture = self.project_state.capture()
                finished_snapshot_id = finished_capture.snapshot_id
                finished_source_hashes = self._job_input_hashes(finished_capture)
                source_changed = self._runs[run_id].source_hashes != finished_source_hashes
            except Exception as error:
                state = "failed"
                output = self._bounded_failure_output(output, error, spec.output_limit)
                capture_truncated = True
            with self._lock:
                current = self._runs[run_id]
                finished = replace(
                    current,
                    state=state,
                    finished_at=_now(),
                    duration_seconds=round(time.monotonic() - began, 3),
                    returncode=returncode,
                    output=output,
                    output_truncated=capture_truncated or decoding_truncated,
                    finished_snapshot_id=finished_snapshot_id,
                    finished_source_hashes=finished_source_hashes,
                    source_changed_during_run=source_changed,
                )
                self._runs[run_id] = finished
                self._processes.pop(run_id, None)
                self._cancel_events.pop(run_id, None)
                if self._active_classes.get(spec.concurrency_class) == run_id:
                    self._active_classes.pop(spec.concurrency_class, None)
                try:
                    self._persist_locked()
                except Exception as error:
                    self._blocked = True
                    self._runs[run_id] = replace(
                        finished,
                        state="failed",
                        output=self._bounded_failure_output(finished.output, error, spec.output_limit),
                        output_truncated=True,
                    )

    @staticmethod
    def _bounded_environment(spec: JobSpec) -> dict[str, str]:
        executable_parent = str(Path(spec.argv[0]).parent) if Path(spec.argv[0]).is_absolute() else "/usr/bin"
        return {
            "PATH": os.pathsep.join(dict.fromkeys((executable_parent, "/usr/bin", "/bin"))),
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            "PYTHONIOENCODING": "utf-8",
            "PYTHONUNBUFFERED": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
        }

    @staticmethod
    def _bounded_failure_output(output: str, error: Exception, limit: int) -> str:
        data = output.encode("utf-8") + f"\n{type(error).__name__}: {error}".encode("utf-8")
        return _decode_utf8_tail(data, limit)[0]

    @staticmethod
    def _terminate_process_group(process: subprocess.Popen) -> None:
        pgid = process.pid
        try:
            if os.name == "posix":
                os.killpg(pgid, signal.SIGTERM)
            else:
                process.terminate()
        except OSError:
            pass
        deadline = time.monotonic() + TERMINATE_GRACE_SECONDS
        group_alive = True
        while time.monotonic() < deadline:
            if os.name != "posix":
                group_alive = process.poll() is None
            else:
                try:
                    os.killpg(pgid, 0)
                    group_alive = True
                except ProcessLookupError:
                    group_alive = False
                except OSError:
                    group_alive = False
            if not group_alive:
                break
            time.sleep(0.02)
        if group_alive:
            JobRunner._kill_process_group(process)
        try:
            process.wait(timeout=TERMINATE_GRACE_SECONDS)
        except subprocess.TimeoutExpired:
            JobRunner._kill_process_group(process)

    @staticmethod
    def _kill_process_group(process: subprocess.Popen) -> None:
        try:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except OSError:
            pass

    def _load_history(self) -> None:
        records = self._read_history()
        seen: set[str] = set()
        interrupted = False
        for record in records:
            run = self._run_from_history(record)
            if run.run_id in seen:
                raise JobError("JOB_HISTORY_INVALID")
            seen.add(run.run_id)
            if run.state == "running":
                try:
                    finished = self.project_state.capture()
                    finished_hashes = self._job_input_hashes(finished)
                    finished_snapshot_id = finished.snapshot_id
                except Exception:
                    finished_hashes = None
                    finished_snapshot_id = None
                run = replace(
                    run,
                    state="interrupted",
                    finished_at=_now(),
                    duration_seconds=run.duration_seconds,
                    finished_snapshot_id=finished_snapshot_id,
                    finished_source_hashes=finished_hashes,
                    source_changed_during_run=True,
                )
                interrupted = True
            self._runs[run.run_id] = run
            self._order.append(run.run_id)
        if interrupted:
            with self._lock:
                self._persist_locked()

    def _read_history(self) -> list[dict[str, Any]]:
        try:
            raw, _ = self._read_history_bytes()
        except JobError:
            raise
        except OSError as error:
            code = "JOB_HISTORY_TOO_LARGE" if getattr(error, "errno", None) == getattr(os, "EFBIG", -1) else "JOB_HISTORY_PATH_INVALID"
            raise JobError(code) from error
        return self._parse_history_bytes(raw)

    def _read_history_bytes(self) -> tuple[bytes, os.stat_result]:
        self._require_history_parent()
        flags = os.O_RDONLY
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(self.history_path.name, flags, dir_fd=self._history_parent_fd)
        try:
            before = os.fstat(descriptor)
            if not stat.S_ISREG(before.st_mode):
                raise JobError("JOB_HISTORY_PATH_INVALID")
            if before.st_size > MAX_JOB_HISTORY_BYTES:
                raise JobError("JOB_HISTORY_TOO_LARGE")
            chunks: list[bytes] = []
            remaining = MAX_JOB_HISTORY_BYTES + 1
            while remaining:
                chunk = os.read(descriptor, min(65_536, remaining))
                if not chunk:
                    break
                chunks.append(chunk)
                remaining -= len(chunk)
            raw = b"".join(chunks)
            after = os.fstat(descriptor)
            if len(raw) > MAX_JOB_HISTORY_BYTES:
                raise JobError("JOB_HISTORY_TOO_LARGE")
            if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                raise JobError("JOB_HISTORY_CHANGED")
            return raw, before
        finally:
            os.close(descriptor)

    def _parse_history_bytes(self, raw: bytes) -> list[dict[str, Any]]:
        try:
            payload = json.loads(raw.decode("utf-8"), object_pairs_hook=self._unique_object, parse_constant=self._reject_constant)
        except (UnicodeError, json.JSONDecodeError, ValueError) as error:
            raise JobError("JOB_HISTORY_INVALID") from error
        if not isinstance(payload, list) or len(payload) > MAX_JOB_HISTORY_RUNS:
            raise JobError("JOB_HISTORY_INVALID")
        if any(not isinstance(record, dict) for record in payload):
            raise JobError("JOB_HISTORY_INVALID")
        return payload

    @staticmethod
    def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        value: dict[str, Any] = {}
        for key, item in pairs:
            if key in value:
                raise ValueError("duplicate key")
            value[key] = item
        return value

    @staticmethod
    def _reject_constant(value: str) -> None:
        raise ValueError(value)

    def _run_from_history(self, record: dict[str, Any]) -> JobRun:
        if set(record) != HISTORY_FIELDS:
            raise JobError("JOB_HISTORY_INVALID")
        try:
            run = JobRun(
                run_id=record["run_id"],
                job_id=record["job_id"],
                title=record["title"],
                argv=tuple(record["argv"]),
                state=record["state"],
                started_at=record["started_at"],
                finished_at=record["finished_at"],
                duration_seconds=record["duration_seconds"],
                returncode=record["returncode"],
                output=record["output"],
                output_truncated=record["output_truncated"],
                snapshot_id=record["snapshot_id"],
                source_hashes=dict(record["source_hashes"]),
                finished_snapshot_id=record["finished_snapshot_id"],
                finished_source_hashes=(
                    None if record["finished_source_hashes"] is None else dict(record["finished_source_hashes"])
                ),
                source_changed_during_run=record["source_changed_during_run"],
                concurrency_class=record["concurrency_class"],
                read_only=record["read_only"],
            )
        except (KeyError, TypeError, ValueError) as error:
            raise JobError("JOB_HISTORY_INVALID") from error
        valid = (
            RUN_ID_PATTERN.fullmatch(run.run_id) is not None
            and JOB_ID_PATTERN.fullmatch(run.job_id) is not None
            and isinstance(run.title, str)
            and bool(run.title)
            and bool(run.argv)
            and all(isinstance(value, str) and value for value in run.argv)
            and run.state in RUN_STATES
            and isinstance(run.started_at, str)
            and (run.finished_at is None or isinstance(run.finished_at, str))
            and (run.duration_seconds is None or type(run.duration_seconds) in {int, float})
            and (run.returncode is None or type(run.returncode) is int)
            and isinstance(run.output, str)
            and len(run.output.encode("utf-8")) <= 131_072
            and type(run.output_truncated) is bool
            and isinstance(run.snapshot_id, str)
            and bool(run.snapshot_id)
            and all(isinstance(key, str) and isinstance(value, str) for key, value in run.source_hashes.items())
            and (run.finished_snapshot_id is None or isinstance(run.finished_snapshot_id, str))
            and (
                run.finished_source_hashes is None
                or all(isinstance(key, str) and isinstance(value, str) for key, value in run.finished_source_hashes.items())
            )
            and type(run.source_changed_during_run) is bool
            and JOB_ID_PATTERN.fullmatch(run.concurrency_class) is not None
            and type(run.read_only) is bool
            and ((run.state == "running") == (run.finished_at is None))
        )
        if not valid:
            raise JobError("JOB_HISTORY_INVALID")
        return run

    def _persist_locked(self) -> None:
        records = [self._runs[run_id].to_history_dict() for run_id in self._order[-MAX_JOB_HISTORY_RUNS:]]
        with self._history_lock:
            try:
                before, metadata = self._read_history_bytes()
                signature = (metadata.st_dev, metadata.st_ino, metadata.st_size, metadata.st_mtime_ns, metadata.st_ctime_ns)
                while True:
                    payload = (json.dumps(records, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
                    if len(payload) <= MAX_JOB_HISTORY_BYTES:
                        break
                    if not records:
                        raise JobError("JOB_HISTORY_TOO_LARGE")
                    records.pop(0)
            except JobError:
                raise
            except (AtomicWriteError, TypeError, ValueError, UnicodeError, OSError) as error:
                raise JobError("JOB_HISTORY_WRITE_FAILED") from error

            try:
                self._replace_history(payload, before, signature, stat.S_IMODE(metadata.st_mode))
            except (JobError, OSError) as error:
                raise JobError("JOB_HISTORY_WRITE_FAILED") from error

    def _replace_history(self, payload: bytes, before: bytes, signature: tuple[int, ...], mode: int) -> None:
        self._parse_history_bytes(payload)
        self._require_history_parent()
        current_data, current = self._read_history_bytes()
        current_signature = (current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns, current.st_ctime_ns)
        if current_signature != signature or current_data != before:
            raise JobError("JOB_HISTORY_CHANGED")
        temporary = f".{self.history_path.name}.{uuid.uuid4().hex}.tmp"
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(temporary, flags, mode, dir_fd=self._history_parent_fd)
        try:
            offset = 0
            while offset < len(payload):
                offset += os.write(descriptor, payload[offset:])
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        try:
            self._require_history_parent()
            current_data, current = self._read_history_bytes()
            check = (current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns, current.st_ctime_ns)
            if check != signature or current_data != before:
                raise JobError("JOB_HISTORY_CHANGED")
            os.replace(temporary, self.history_path.name, src_dir_fd=self._history_parent_fd, dst_dir_fd=self._history_parent_fd)
            os.fsync(self._history_parent_fd)
            self._read_history()
        finally:
            try:
                os.unlink(temporary, dir_fd=self._history_parent_fd)
            except FileNotFoundError:
                pass
