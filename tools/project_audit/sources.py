from __future__ import annotations

import csv
import io
import json
import os
import re
import selectors
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, List, Mapping, Optional

from .paths import RepositoryPaths
from .safe_io import read_limited_bytes


MAX_CSV_BYTES = 1_048_576
MAX_JSON_BYTES = 1_048_576
MAX_MARKDOWN_BYTES = 1_048_576
MAX_GIT_FILE_LIST_BYTES = 1_048_576
MAX_REPOSITORY_FILES = 10_000
MAX_REPOSITORY_DIRECTORIES = 5_000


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
    source = Path(path)
    try:
        limited = read_limited_bytes(source, MAX_CSV_BYTES)
    except (OSError, ValueError) as error:
        raise SourceReadError(f"{_display_path(source, root)}: CSV_READ_FAILED") from error
    if limited.truncated:
        raise SourceReadError(f"{_display_path(source, root)}: CSV_TOO_LARGE")
    try:
        text = limited.data.decode("utf-8")
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        if reader.fieldnames is None:
            raise SourceReadError(f"{_display_path(source, root)}: CSV_HEADER_MISSING")
        return [{str(key): value or "" for key, value in row.items()} for row in reader]
    except UnicodeError as error:
        raise SourceReadError(f"{_display_path(source, root)}: CSV_ENCODING_INVALID") from error
    except csv.Error as error:
        raise SourceReadError(f"{_display_path(source, root)}: CSV_READ_FAILED") from error


def read_json(path: Path, *, root: Optional[Path] = None) -> Any:
    source = Path(path)
    try:
        limited = read_limited_bytes(source, MAX_JSON_BYTES)
    except (OSError, ValueError) as error:
        raise SourceReadError(f"{_display_path(source, root)}: JSON_READ_FAILED") from error
    if limited.truncated:
        raise SourceReadError(f"{_display_path(source, root)}: JSON_TOO_LARGE")
    try:
        return json.loads(limited.data.decode("utf-8"))
    except UnicodeError as error:
        raise SourceReadError(f"{_display_path(source, root)}: JSON_ENCODING_INVALID") from error
    except json.JSONDecodeError as error:
        raise SourceReadError(f"{_display_path(source, root)}: JSON_READ_FAILED") from error


def read_markdown(path: Path, *, root: Optional[Path] = None) -> MarkdownDocument:
    source = Path(path)
    try:
        limited = read_limited_bytes(source, MAX_MARKDOWN_BYTES)
    except (OSError, ValueError) as error:
        raise SourceReadError(f"{_display_path(source, root)}: MARKDOWN_READ_FAILED") from error
    if limited.truncated:
        raise SourceReadError(f"{_display_path(source, root)}: MARKDOWN_TOO_LARGE")
    try:
        text = limited.data.decode("utf-8")
    except UnicodeError as error:
        raise SourceReadError(f"{_display_path(source, root)}: MARKDOWN_ENCODING_INVALID") from error
    headings = parse_markdown_headings(text)
    checklist: List[ChecklistItem] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        item = re.match(r"^\s*- \[([ xX])\]\s+(.+?)\s*$", line)
        if item:
            checklist.append(ChecklistItem(item.group(1).lower() == "x", item.group(2), line_number))
    title = headings[0].title if headings else source.stem
    return MarkdownDocument(_display_path(source, root), title, headings, checklist, text)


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
                if allowed < len(chunk):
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


def list_repository_files(
    paths: RepositoryPaths,
    *,
    warnings: Optional[List[dict[str, str]]] = None,
) -> List[FileRecord]:
    scoped_warnings = warnings if warnings is not None else []
    git_files = run_git_read(
        paths, ["ls-files", "-z"], max_bytes=MAX_GIT_FILE_LIST_BYTES
    )
    if git_files.available and git_files.returncode == 0 and not git_files.truncated:
        relative_paths = sorted(
            {value for value in git_files.stdout.split("\x00") if value}
        )
        if len(relative_paths) > MAX_REPOSITORY_FILES:
            relative_paths = relative_paths[:MAX_REPOSITORY_FILES]
            scoped_warnings.append(
                {
                    "code": "REPOSITORY_FILE_LIMIT_REACHED",
                    "message": "Repository file enumeration reached its limit.",
                    "source": "git-ls-files",
                }
            )
    else:
        code = (
            "GIT_FILE_LIST_TRUNCATED"
            if git_files.truncated
            else "GIT_FILE_LIST_UNAVAILABLE"
        )
        scoped_warnings.extend(
            [
                {
                    "code": code,
                    "message": "Git file enumeration was incomplete.",
                    "source": "git-ls-files",
                },
                {
                    "code": "REPOSITORY_FILE_LIST_FALLBACK",
                    "message": "A bounded filesystem file listing was used.",
                    "source": "repository",
                },
            ]
        )
        relative_paths = _bounded_repository_walk(paths, scoped_warnings)
    records: List[FileRecord] = []
    for relative in relative_paths:
        candidate = paths.root / relative
        try:
            stat = candidate.lstat()
        except OSError:
            continue
        records.append(FileRecord(relative, candidate.suffix.lower(), stat.st_size, stat.st_mtime_ns))
    return records


def _bounded_repository_walk(
    paths: RepositoryPaths, warnings: List[dict[str, str]]
) -> List[str]:
    relative_paths: List[str] = []
    directory_count = 0
    limit_reached = False
    pending: List[tuple[Path, PurePosixPath]] = [(paths.root, PurePosixPath())]
    while pending and not limit_reached:
        root, relative_root = pending.pop()
        directory_count += 1
        if directory_count > MAX_REPOSITORY_DIRECTORIES:
            limit_reached = True
            break
        try:
            entries = os.scandir(root)
        except OSError:
            continue
        with entries:
            for entry in entries:
                relative_entry = relative_root / entry.name
                try:
                    if entry.is_dir(follow_symlinks=False):
                        if entry.name == ".git":
                            continue
                        if directory_count + len(pending) >= MAX_REPOSITORY_DIRECTORIES:
                            limit_reached = True
                            break
                        pending.append((root / entry.name, relative_entry))
                        continue
                    if not (
                        entry.is_file(follow_symlinks=False) or entry.is_symlink()
                    ):
                        continue
                except OSError:
                    continue
                relative_paths.append(relative_entry.as_posix())
                if len(relative_paths) >= MAX_REPOSITORY_FILES:
                    limit_reached = True
                    break
    if limit_reached:
        warnings.append(
            {
                "code": "REPOSITORY_FILE_LIMIT_REACHED",
                "message": "Repository file enumeration reached its limit.",
                "source": "repository",
            }
        )
    return sorted(set(relative_paths))
