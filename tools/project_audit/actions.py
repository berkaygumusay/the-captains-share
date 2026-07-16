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
        try:
            output, returncode, state = self._execute_process(self.command_for(record.action))
        except Exception as error:
            output = f"{type(error).__name__}: {error}"
            state = "failed"
        finally:
            encoded = output.encode("utf-8", errors="replace")
            truncated = len(encoded) > self.output_limit
            if truncated:
                encoded = encoded[-self.output_limit :]
                output = encoded.decode("utf-8", errors="replace")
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

    def _execute_process(self, command: Sequence[str]) -> tuple[str, Optional[int], str]:
        process = subprocess.Popen(
            command,
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            shell=False,
            start_new_session=True,
        )
        try:
            output, _ = process.communicate(timeout=self.timeout_seconds)
            returncode = process.returncode
            return output, returncode, "passed" if returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            self._terminate(process)
            output, _ = process.communicate()
            return output, process.returncode, "timed_out"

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
