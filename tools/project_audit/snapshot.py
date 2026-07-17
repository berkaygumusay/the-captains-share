from __future__ import annotations

import ast
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .paths import PathAccessError, RepositoryPaths
from .safe_io import read_limited_bytes
from .sources import (
    FileRecord,
    SourceReadError,
    list_repository_files,
    parse_markdown_headings,
    read_csv_records,
    read_json,
    read_markdown,
    run_git_read,
)


class SnapshotRequestError(ValueError):
    """A detail request is outside the public snapshot contract."""


RECORD_SOURCES = {
    "decisions": "docs/production/decision-log.csv",
    "dependencies": "docs/production/dependency-register.csv",
    "scope": "docs/production/scope-register.csv",
    "research": "docs/research/research-register.csv",
}
FIXTURE_DIRECTORIES = {"fixtures", "grievance-fixtures", "vote-fixtures"}
PREVIEW_LIMIT = 131072
MAX_TEST_SOURCE_BYTES = 1_048_576


def generated_at() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _now() -> str:
    return generated_at()


def _warning(code: str, message: str, source: Optional[str] = None) -> dict[str, str]:
    result = {"code": code, "message": message}
    if source:
        result["source"] = source
    return result


class ProjectSnapshotBuilder:
    def __init__(self, paths: RepositoryPaths):
        self.paths = paths

    def overview(self) -> dict[str, Any]:
        warnings: List[dict[str, str]] = []
        files = list_repository_files(self.paths, warnings=warnings)
        passage = self._passage(warnings)
        repository = self._repository(warnings)
        next_item = next((item for item in passage if item["state"] != "complete"), None)
        latest_evidence = self._latest_evidence(files)
        return {
            "generated_at": _now(),
            "repository": repository,
            "counts": {
                "tracked_files": len(files),
                "documents": sum(record.path.startswith("docs/") for record in files),
                "prototype_files": sum(record.path.startswith("prototypes/") for record in files),
                "fixtures": sum(Path(record.path).parent.name in FIXTURE_DIRECTORIES for record in files),
                "test_definitions": self._count_test_definitions(files, warnings),
            },
            "passage": passage,
            "next_work": None
            if next_item is None
            else {
                "label": next_item["label"],
                "summary": next_item["summary"],
                "track": next_item["track"],
                "evidence": next_item["evidence"],
            },
            "latest_evidence": latest_evidence,
            "warnings": warnings,
        }

    def _repository(self, warnings: List[dict[str, str]]) -> dict[str, Any]:
        branch = run_git_read(self.paths, ["branch", "--show-current"])
        status = run_git_read(self.paths, ["status", "--porcelain"])
        upstream = run_git_read(self.paths, ["rev-parse", "--abbrev-ref", "@{upstream}"])
        counts = run_git_read(self.paths, ["rev-list", "--left-right", "--count", "HEAD...@{upstream}"])
        if not branch.available:
            warnings.append(_warning("GIT_UNAVAILABLE", "Git metadata is unavailable."))
        ahead = behind = None
        if counts.returncode == 0:
            pieces = counts.stdout.strip().split()
            if len(pieces) == 2:
                ahead, behind = int(pieces[0]), int(pieces[1])
        return {
            "root": self.paths.root.as_posix(),
            "branch": branch.stdout.strip() if branch.returncode == 0 else "unknown",
            "upstream": upstream.stdout.strip() if upstream.returncode == 0 else None,
            "ahead": ahead,
            "behind": behind,
            "clean": status.returncode == 0 and not status.stdout.strip(),
            "warnings": [] if branch.available else ["GIT_UNAVAILABLE"],
        }

    def _passage(self, warnings: List[dict[str, str]]) -> List[dict[str, Any]]:
        relative = "docs/production/game-development-master-plan.md"
        try:
            document = read_markdown(self.paths.resolve_text_path(relative), root=self.paths.root)
        except (PathAccessError, SourceReadError) as error:
            warnings.append(_warning("MASTER_PLAN_UNAVAILABLE", str(error), relative))
            return []
        start = document.text.find("## 14. Current and Next M0 Work Packages")
        if start < 0:
            warnings.append(_warning("M0_SECTION_MISSING", "Current M0 work section was not found.", relative))
            return []
        section = document.text[start:]
        track_start = section.find("### Track A")
        if track_start < 0:
            return []
        track = section[track_start:]
        next_heading = track.find("\n### ", 5)
        if next_heading >= 0:
            track = track[:next_heading]
        passage: List[dict[str, Any]] = []
        pattern = re.compile(r"^\s*(\d+)\.\s+\*\*(Complete|Incomplete)(?:\s+—\s+([^*]+))?:\*\*\s+(.+?)\s*$", re.M)
        for match in pattern.finditer(track):
            index, raw_state, phase, label = match.groups()
            normalized_label = label.strip()
            passage.append(
                {
                    "id": f"track-a-{index}",
                    "label": normalized_label,
                    "state": raw_state.lower(),
                    "summary": (phase or "Track A").strip(),
                    "track": "Track A",
                    "evidence": {"path": relative, "line": document.text[: start + track_start + match.start()].count("\n") + 1},
                }
            )
        return passage

    def _count_test_definitions(self, files: List[FileRecord], warnings: List[dict[str, str]]) -> int:
        total = 0
        for record in files:
            if not record.path.startswith("tests/") or not record.path.endswith(".py"):
                continue
            try:
                limited = read_limited_bytes(
                    self.paths.root / record.path, MAX_TEST_SOURCE_BYTES
                )
                if limited.truncated:
                    warnings.append(
                        _warning(
                            "TEST_SOURCE_TOO_LARGE",
                            "Test source exceeded its parse limit.",
                            record.path,
                        )
                    )
                    continue
                source = limited.data.decode("utf-8")
                tree = ast.parse(source, filename=record.path)
            except (OSError, ValueError, UnicodeError, SyntaxError) as error:
                warnings.append(_warning("TEST_SOURCE_PARSE_FAILED", str(error), record.path))
                continue
            total += sum(
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
                for node in ast.walk(tree)
            )
        return total

    def _latest_evidence(self, files: List[FileRecord]) -> List[dict[str, Any]]:
        evidence = []
        for record in files:
            if record.path.startswith("docs/production/m0-week-") and record.path.endswith("-scorecard.md"):
                evidence.append({"kind": "scorecard", "label": Path(record.path).stem, "state": "recorded", "source": {"path": record.path}})
            elif record.path.startswith("docs/playtests/") and "audit" in record.path:
                evidence.append({"kind": "audit", "label": Path(record.path).stem, "state": "recorded", "source": {"path": record.path}})
        return evidence[-8:]

    def _envelope(self, data: Any, warnings: Optional[List[dict[str, str]]] = None) -> dict[str, Any]:
        return {"generated_at": _now(), "data": data, "warnings": warnings or []}

    def records(self, kind: str) -> dict[str, Any]:
        relative = RECORD_SOURCES.get(kind)
        if relative is None:
            raise SnapshotRequestError("RECORD_KIND_NOT_ALLOWED")
        try:
            data = read_csv_records(self.paths.resolve_text_path(relative), root=self.paths.root)
            return self._envelope(data)
        except (PathAccessError, SourceReadError) as error:
            return self._envelope([], [_warning("SOURCE_PARSE_FAILED", str(error), relative)])

    def files(self, query: str = "") -> dict[str, Any]:
        needle = query.casefold().strip()
        data = []
        warnings: List[dict[str, str]] = []
        for record in list_repository_files(self.paths, warnings=warnings):
            if needle and needle not in record.path.casefold():
                continue
            data.append({"path": record.path, "suffix": record.suffix, "size": record.size, "modified_ns": record.modified_ns})
        return self._envelope(data, warnings)

    def file_detail(self, relative: str) -> dict[str, Any]:
        path = self.paths.resolve_text_path(relative)
        limited = read_limited_bytes(path, PREVIEW_LIMIT)
        text = limited.data.decode("utf-8", errors="replace")
        headings = []
        if path.suffix.lower() == ".md":
            heading_text = text
            if limited.truncated and limited.data and not limited.data.endswith((b"\n", b"\r")):
                heading_text = text.rsplit("\n", 1)[0] if "\n" in text else ""
            headings = [heading.__dict__ for heading in parse_markdown_headings(heading_text)]
        return self._envelope(
            {
                "path": relative,
                "text": text,
                "truncated": limited.truncated,
                "size": limited.total_size,
                "headings": headings,
            }
        )

    def fixtures(self) -> dict[str, Any]:
        data: List[dict[str, Any]] = []
        warnings: List[dict[str, str]] = []
        for record in list_repository_files(self.paths, warnings=warnings):
            if Path(record.path).parent.name not in FIXTURE_DIRECTORIES or not record.path.endswith(".json"):
                continue
            try:
                path = self.paths.resolve_registered_file(record.path, {".json"})
                raw = read_json(path, root=self.paths.root)
                if not isinstance(raw, dict):
                    raise SourceReadError(f"{record.path}: FIXTURE_ROOT_NOT_OBJECT")
                data.append(
                    {
                        "path": record.path,
                        "domain": Path(record.path).parts[1] if len(Path(record.path).parts) > 1 else "unknown",
                        "id": raw.get("id", "not recorded"),
                        "purpose": raw.get("purpose", "not recorded"),
                        "raw": raw,
                    }
                )
            except PathAccessError as error:
                warnings.append(_warning(str(error), str(error), record.path))
            except SourceReadError as error:
                warnings.append(_warning("SOURCE_PARSE_FAILED", str(error), record.path))
        return self._envelope(data, warnings)

    def git_status(self) -> dict[str, Any]:
        result = run_git_read(self.paths, ["status", "--porcelain=v1", "--branch"])
        warning = [] if result.available else [_warning("GIT_UNAVAILABLE", "Git metadata is unavailable.")]
        if result.truncated:
            warning.append(_warning("GIT_OUTPUT_TRUNCATED", "Git status output was truncated."))
        return self._envelope({"available": result.available, "returncode": result.returncode, "text": result.stdout, "truncated": result.truncated}, warning)

    def git_log(self, limit: int = 30) -> dict[str, Any]:
        bounded = min(100, max(1, int(limit)))
        separator = "\x1f"
        result = run_git_read(self.paths, ["log", f"-{bounded}", f"--format=%H{separator}%h{separator}%an{separator}%aI{separator}%s"])
        data = []
        if result.returncode == 0:
            for line in result.stdout.splitlines():
                pieces = line.split(separator, 4)
                if len(pieces) == 5:
                    data.append(dict(zip(("hash", "short_hash", "author", "date", "subject"), pieces)))
        warning = [] if result.available else [_warning("GIT_UNAVAILABLE", "Git history is unavailable.")]
        if result.truncated:
            warning.append(_warning("GIT_OUTPUT_TRUNCATED", "Git history output was truncated."))
        return self._envelope(data, warning)

    def git_diff(self, relative: Optional[str] = None) -> dict[str, Any]:
        arguments = ["diff", "--no-ext-diff", "--"]
        if relative:
            self.paths.resolve_text_path(relative)
            arguments.append(relative)
        result = run_git_read(self.paths, arguments)
        warnings = []
        if result.truncated:
            warnings.append(_warning("GIT_OUTPUT_TRUNCATED", "Git diff output was truncated."))
        return self._envelope({"path": relative, "text": result.stdout, "returncode": result.returncode, "truncated": result.truncated}, warnings)
