from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Mapping, Optional, Sequence

from .paths import RepositoryPaths


OUTPUT_DRAIN_GRACE_SECONDS = 0.25
# ActionRunner remains only for compatibility tests. The HTTP execution surface
# is disabled; production verification is declared and persisted by jobs.py.


class ActionError(ValueError):
    """An action request is not permitted or cannot be scheduled."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class ActionRecord:
    run_id: str
    action: str
    state: str
    started_at: str
    finished_at: Optional[str] = None
    duration_seconds: Optional[float] = None
    returncode: Optional[int] = None
    output: str = ""
    output_truncated: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class OpenFileResult:
    state: str
    path: str
    message: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class ActionRunner:
    def __init__(
        self,
        root: Path,
        *,
        python_executable: str = sys.executable,
        timeout_seconds: float = 60,
        output_limit: int = 131072,
        action_specs: Optional[Mapping[str, Sequence[str]]] = None,
    ):
        self.root = Path(root).resolve(strict=True)
        self.timeout_seconds = timeout_seconds
        self.output_limit = output_limit
        self._commands: Dict[str, List[str]] = (
            {name: list(command) for name, command in action_specs.items()}
            if action_specs is not None
            else {
                "tests": [python_executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
                "week2-verifier": [python_executable, "tools/verify_m0_week2.py"],
            }
        )
        self._records: Dict[str, ActionRecord] = {}
        self._active_run_id: Optional[str] = None
        self._lock = threading.Lock()

    def command_for(self, action_name: str) -> List[str]:
        command = self._commands.get(action_name)
        if command is None:
            raise ActionError("ACTION_NOT_ALLOWED")
        return list(command)

    def start(self, action_name: str) -> ActionRecord:
        self.command_for(action_name)
        with self._lock:
            if self._active_run_id is not None:
                raise ActionError("ACTION_ALREADY_RUNNING")
            run_id = uuid.uuid4().hex
            record = ActionRecord(run_id, action_name, "running", _now())
            self._records[run_id] = record
            self._active_run_id = run_id
        threading.Thread(target=self._execute, args=(record,), daemon=True).start()
        return record

    def get(self, run_id: str) -> ActionRecord:
        with self._lock:
            try:
                return self._records[run_id]
            except KeyError as error:
                raise ActionError("ACTION_RUN_NOT_FOUND") from error

    def _execute(self, record: ActionRecord) -> None:
        began = time.monotonic()
        output = ""
        returncode: Optional[int] = None
        state = "failed"
        process_truncated = False
        try:
            output, returncode, state, process_truncated = self._execute_process(
                self.command_for(record.action)
            )
        except Exception as error:
            output = f"{type(error).__name__}: {error}"
            state = "failed"
        finally:
            encoded = output.encode("utf-8", errors="replace")
            limit = max(0, self.output_limit)
            final_truncated = len(encoded) > limit
            decoding_truncated = False
            if final_truncated:
                output, decoding_truncated = self._decode_bounded_output(encoded, limit)
            truncated = process_truncated or decoding_truncated or final_truncated
            finished = replace(
                record,
                state=state,
                finished_at=_now(),
                duration_seconds=round(time.monotonic() - began, 3),
                returncode=returncode,
                output=output,
                output_truncated=truncated,
            )
            with self._lock:
                self._records[record.run_id] = finished
                if self._active_run_id == record.run_id:
                    self._active_run_id = None

    def _execute_process(self, command: Sequence[str]) -> tuple[str, Optional[int], str, bool]:
        process = subprocess.Popen(
            command,
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=False,
            shell=False,
            start_new_session=True,
        )
        if process.stdout is None:
            self._terminate(process)
            raise subprocess.SubprocessError("ACTION_OUTPUT_PIPE_UNAVAILABLE")
        captured = bytearray()
        capture_truncated = False
        read_errors: list[Exception] = []
        limit = max(0, self.output_limit)

        def drain_output() -> None:
            nonlocal capture_truncated
            try:
                while True:
                    chunk = process.stdout.read(65536)
                    if not chunk:
                        return
                    if limit <= 0:
                        capture_truncated = True
                        continue
                    overflow = len(captured) + len(chunk) - limit
                    if overflow > 0:
                        capture_truncated = True
                        del captured[: min(overflow, len(captured))]
                        if len(chunk) > limit:
                            chunk = chunk[-limit:]
                    captured.extend(chunk)
            except Exception as error:
                read_errors.append(error)

        reader = threading.Thread(target=drain_output, daemon=True)
        reader.start()
        state = "failed"
        try:
            returncode = process.wait(timeout=self.timeout_seconds)
            state = "passed" if returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            self._terminate(process)
            returncode = process.returncode
            state = "timed_out"
        finally:
            reader.join(OUTPUT_DRAIN_GRACE_SECONDS)
            drain_timed_out = reader.is_alive()
            if drain_timed_out:
                self._terminate(process)
                reader.join(OUTPUT_DRAIN_GRACE_SECONDS)
            if reader.is_alive():
                self._kill_process_group(process)
                reader.join(OUTPUT_DRAIN_GRACE_SECONDS)
            reader_stopped = not reader.is_alive()
            if reader_stopped:
                process.stdout.close()
        if drain_timed_out:
            raise subprocess.SubprocessError("ACTION_OUTPUT_DRAIN_TIMEOUT")
        if not reader_stopped:
            raise subprocess.SubprocessError("ACTION_OUTPUT_READER_STUCK")
        if read_errors:
            raise subprocess.SubprocessError("ACTION_OUTPUT_READ_FAILED") from read_errors[0]
        output, decoding_truncated = self._decode_bounded_output(bytes(captured), limit)
        return output, returncode, state, capture_truncated or decoding_truncated

    @staticmethod
    def _decode_bounded_output(data: bytes, limit: int) -> tuple[str, bool]:
        if limit <= 0:
            return "", bool(data)
        decoded = data[-limit:].decode("utf-8", errors="replace")
        encoded_size = 0
        start = len(decoded)
        for index in range(len(decoded) - 1, -1, -1):
            character_size = len(decoded[index].encode("utf-8"))
            if encoded_size + character_size > limit:
                break
            encoded_size += character_size
            start = index
        return decoded[start:], start > 0

    @staticmethod
    def _terminate(process: subprocess.Popen) -> None:
        try:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGTERM)
            else:
                process.terminate()
            process.wait(timeout=1)
        except (OSError, subprocess.TimeoutExpired):
            process.kill()

    @staticmethod
    def _kill_process_group(process: subprocess.Popen) -> None:
        try:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except OSError:
            pass


def _system_opener(path: Path) -> None:
    if sys.platform == "darwin":
        subprocess.run(["open", str(path)], check=True, shell=False)
    elif os.name == "nt":
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif sys.platform.startswith("linux"):
        subprocess.run(["xdg-open", str(path)], check=True, shell=False)
    else:
        raise OSError("UNSUPPORTED_PLATFORM")


def open_file(
    relative_path: str,
    paths: RepositoryPaths,
    *,
    opener: Callable[[Path], None] = _system_opener,
) -> OpenFileResult:
    path = paths.resolve_text_path(relative_path)
    try:
        opener(path)
        return OpenFileResult("opened", paths.relative(path))
    except OSError as error:
        return OpenFileResult("failed", paths.relative(path), f"{type(error).__name__}: {error}")
