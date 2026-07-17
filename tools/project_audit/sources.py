from __future__ import annotations

import csv
import json
import re
import subprocess
import tempfile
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
    try:
        # File-backed pipes keep child output out of process memory until the
        # bounded reads below. This also avoids stdout/stderr pipe deadlocks.
        with tempfile.TemporaryFile() as stdout_file, tempfile.TemporaryFile() as stderr_file:
            process = subprocess.Popen(
                ["git", *list(arguments)],
                cwd=paths.root,
                stdout=stdout_file,
                stderr=stderr_file,
            )
            try:
                returncode = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                return GitResult(False, 124, "", "TimeoutExpired")
            stdout_size = stdout_file.tell()
            stderr_size = stderr_file.tell()
            stdout_file.seek(0)
            stdout_data = stdout_file.read(max_bytes)
            remaining = max(0, max_bytes - len(stdout_data))
            stderr_file.seek(0)
            stderr_data = stderr_file.read(remaining)
            truncated = stdout_size + stderr_size > max_bytes
            return GitResult(
                True,
                returncode,
                stdout_data.decode("utf-8", errors="replace"),
                stderr_data.decode("utf-8", errors="replace"),
                truncated,
            )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as error:
        return GitResult(False, 127, "", type(error).__name__)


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
