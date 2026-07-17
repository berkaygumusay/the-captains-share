from __future__ import annotations

import csv
import json
import os
import re
import selectors
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, List, Mapping, Optional

from .paths import RepositoryPaths


class SourceReadError(ValueError):
    """A repository source could not be decoded."""


@dataclass(frozen=True)
class MarkdownHeading:
    level: int
    title: str
    line: int


@dataclass(frozen=True)
class ChecklistItem:
    checked: bool
    text: str
    line: int


@dataclass(frozen=True)
class MarkdownDocument:
    path: str
    title: str
    headings: List[MarkdownHeading]
    checklist: List[ChecklistItem]
    text: str


@dataclass(frozen=True)
class FileRecord:
    path: str
    suffix: str
    size: int
    modified_ns: int


@dataclass(frozen=True)
class GitResult:
    available: bool
    returncode: int
    stdout: str
    stderr: str
    truncated: bool = False


def parse_markdown_headings(text: str) -> List[MarkdownHeading]:
    headings: List[MarkdownHeading] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if heading:
            headings.append(MarkdownHeading(len(heading.group(1)), heading.group(2), line_number))
    return headings


def _display_path(path: Path, root: Optional[Path]) -> str:
    if root is None:
        return path.as_posix()
    try:
        return path.resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return path.name


def read_csv_records(path: Path, *, root: Optional[Path] = None) -> List[dict[str, str]]:
    try:
        with Path(path).open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise SourceReadError(f"{_display_path(Path(path), root)}: CSV_HEADER_MISSING")
            return [{str(key): value or "" for key, value in row.items()} for row in reader]
    except (OSError, UnicodeError, csv.Error) as error:
        raise SourceReadError(f"{_display_path(Path(path), root)}: CSV_READ_FAILED") from error


def read_json(path: Path, *, root: Optional[Path] = None) -> Any:
    try:
        with Path(path).open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise SourceReadError(f"{_display_path(Path(path), root)}: JSON_READ_FAILED") from error


def read_markdown(path: Path, *, root: Optional[Path] = None) -> MarkdownDocument:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise SourceReadError(f"{_display_path(Path(path), root)}: MARKDOWN_READ_FAILED") from error
    headings = parse_markdown_headings(text)
    checklist: List[ChecklistItem] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        item = re.match(r"^\s*- \[([ xX])\]\s+(.+?)\s*$", line)
        if item:
            checklist.append(ChecklistItem(item.group(1).lower() == "x", item.group(2), line_number))
    title = headings[0].title if headings else Path(path).stem
    return MarkdownDocument(_display_path(Path(path), root), title, headings, checklist, text)


def run_git_read(
    paths: RepositoryPaths,
    arguments: Iterable[str],
    *,
    timeout: int = 10,
    max_bytes: int = 1_048_576,
) -> GitResult:
    if max_bytes <= 0:
        raise ValueError("GIT_OUTPUT_LIMIT_INVALID")
    process: Optional[subprocess.Popen[bytes]] = None
    try:
        process = subprocess.Popen(
            ["git", *list(arguments)],
            cwd=paths.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        assert process.stdout is not None and process.stderr is not None
        output = {"stdout": bytearray(), "stderr": bytearray()}
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ, "stdout")
        selector.register(process.stderr, selectors.EVENT_READ, "stderr")
        deadline = time.monotonic() + timeout
        total = 0
        truncated = False
        timed_out = False
        while selector.get_map():
            remaining_time = deadline - time.monotonic()
            if remaining_time <= 0:
                timed_out = True
                break
            events = selector.select(min(0.1, remaining_time))
            if not events and process.poll() is not None:
                # Pipes may still contain final buffered bytes; continue until EOF.
                continue
            for key, _ in events:
                chunk = os.read(key.fileobj.fileno(), min(65_536, max_bytes - total + 1))
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                allowed = min(len(chunk), max_bytes - total)
                output[key.data].extend(chunk[:allowed])
                total += allowed
                if allowed < len(chunk) or total >= max_bytes:
                    truncated = True
                    break
            if truncated:
                break
        selector.close()
        if truncated or timed_out:
            _terminate_process_group(process)
        else:
            try:
                process.wait(timeout=max(0.1, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                timed_out = True
                _terminate_process_group(process)
        if timed_out:
            return GitResult(False, 124, "", "TimeoutExpired")
        return GitResult(
            True,
            process.returncode if process.returncode is not None else 127,
            bytes(output["stdout"]).decode("utf-8", errors="replace"),
            bytes(output["stderr"]).decode("utf-8", errors="replace"),
            truncated,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as error:
        if process is not None:
            _terminate_process_group(process)
        return GitResult(False, 127, "", type(error).__name__)
    finally:
        if process is not None:
            if process.stdout is not None:
                process.stdout.close()
            if process.stderr is not None:
                process.stderr.close()


def _terminate_process_group(process: subprocess.Popen[bytes]) -> None:
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    except PermissionError:
        if process.poll() is None:
            process.terminate()
    if process.poll() is not None:
        return
    try:
        process.wait(timeout=0.25)
        return
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except PermissionError:
        if process.poll() is None:
            process.kill()
    try:
        process.wait(timeout=0.25)
    except subprocess.TimeoutExpired:
        pass


def list_repository_files(paths: RepositoryPaths) -> List[FileRecord]:
    git_files = run_git_read(paths, ["ls-files", "-z"])
    if git_files.available and git_files.returncode == 0:
        relative_paths = [value for value in git_files.stdout.split("\x00") if value]
    else:
        relative_paths = [
            candidate.relative_to(paths.root).as_posix()
            for candidate in paths.root.rglob("*")
            if candidate.is_file() and ".git" not in candidate.parts
        ]
    records: List[FileRecord] = []
    for relative in sorted(set(relative_paths)):
        candidate = paths.root / relative
        try:
            stat = candidate.stat()
        except OSError:
            continue
        records.append(FileRecord(relative, candidate.suffix.lower(), stat.st_size, stat.st_mtime_ns))
    return records
