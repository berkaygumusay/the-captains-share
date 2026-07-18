from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import stat
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import PurePosixPath
from typing import Any, Callable, Optional, Sequence

from .authority import AuthorityRegistry, project_link_validation_code
from .paths import PathAccessError, RepositoryPaths
from .resource_store import ResourceRevision, ResourceStore, ResourceStoreError
from .snapshot import generated_at
from .sources import GitResult, parse_markdown_headings, run_git_read


MAX_SEARCH_QUERY_LENGTH = 256
MAX_SEARCH_RESULTS = 100
MAX_GRAPH_NODES = 1000
MAX_GRAPH_EDGES = 3000
MAX_CAPTURE_ATTEMPTS = 3
MAX_CHANGED_PATHS = 512
MAX_GIT_OUTPUT_BYTES = 262_144
MAX_WORKTREE_HASH_BYTES = 1_048_576
RESOURCE_KINDS = (
    "work",
    "decisions",
    "scope",
    "research",
    "risks",
    "actions",
    "meeting-notes",
    "fixtures",
    "project-links",
)
GRAPH_RESOURCE_KINDS = tuple(kind for kind in RESOURCE_KINDS if kind != "project-links")
LABEL_FIELDS = ("title", "deliverable", "item", "question", "purpose", "label")
PATH_NODE_KINDS = frozenset({"file", "test", "evidence"})
PASSAGE_PATTERN = re.compile(
    r"^\s*(\d+)\.\s+\*\*(Complete|Incomplete)(?:\s+—\s+([^*]+))?:\*\*\s+(.+?)\s*$",
    re.M,
)


class ProjectStateError(ValueError):
    """A read-plane request exceeds the Project Command Center contract."""


def _warning(code: str, message: str, source: Optional[str] = None) -> dict[str, str]:
    value = {"code": code, "message": message}
    if source:
        value["source"] = source
    return value


def _snapshot_id(
    head: str,
    revisions: Sequence[ResourceRevision],
    worktree: str,
) -> str:
    digest = hashlib.sha256()
    digest.update(head.encode("utf-8"))
    digest.update(b"\0")
    digest.update(worktree.encode("ascii"))
    for revision in sorted(revisions, key=lambda item: (item.kind, item.path)):
        digest.update(b"\0")
        digest.update(revision.kind.encode("utf-8"))
        digest.update(b"\0")
        digest.update(revision.path.encode("utf-8"))
        digest.update(b"\0")
        digest.update(revision.sha256.encode("ascii"))
    return digest.hexdigest()[:24]


def _record_label(record: dict[str, Any], fallback: str) -> str:
    for field in LABEL_FIELDS:
        value = record.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return fallback


def _record_text(record: dict[str, Any]) -> str:
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True)
class _GitState:
    head: str
    branch: str
    clean: bool
    upstream: Optional[str]
    ahead: Optional[int]
    behind: Optional[int]
    worktree_fingerprint: str
    signature: str
    recent_activity: list[dict[str, str]]
    warnings: list[dict[str, str]]


@dataclass(frozen=True)
class CapturedProjectState:
    snapshot_id: str
    generated_at: str
    last_success_at: Optional[str]
    freshness: dict[str, Any]
    repository: dict[str, Any]
    revisions: list[ResourceRevision]
    resources: dict[str, list[dict[str, Any]]]
    passage: list[dict[str, Any]]
    master_plan_text: str
    warnings: list[dict[str, str]]
    recent_activity: list[dict[str, str]]

    def as_snapshot(self) -> dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "generated_at": self.generated_at,
            "last_success_at": self.last_success_at,
            "freshness": self.freshness,
            "repository": self.repository,
            "revisions": [revision.__dict__ for revision in self.revisions],
            "resources": self.resources,
            "passage": self.passage,
            "warnings": self.warnings,
        }


class ProjectStateBuilder:
    def __init__(
        self,
        paths: RepositoryPaths,
        registry: AuthorityRegistry,
        store: ResourceStore,
    ):
        self.paths = paths
        self.registry = registry
        self.store = store
        self._last_success_at: Optional[str] = None
        self._verification_provider: Callable[[], str] = lambda: "not_run"

    def set_verification_provider(self, provider: Callable[[], str]) -> None:
        self._verification_provider = provider

    def _verification_state(self) -> str:
        try:
            state = self._verification_provider()
        except Exception:
            return "not_run"
        if state not in {"passed/fresh", "passed/stale", "failed", "running", "not_run"}:
            return "not_run"
        return state

    def capabilities(self) -> dict[str, Any]:
        kinds = (*RESOURCE_KINDS, "master-plan")
        return {
            "read_only": False,
            "routes": [
                "/api/capabilities",
                "/api/snapshot",
                "/api/meeting-brief",
                "/api/project-map",
                "/api/search",
            ],
            "resources": [
                {
                    "kind": kind,
                    "path": self.registry.policy(kind).path,
                    "commands": sorted(self.registry.policy(kind).commands),
                }
                for kind in kinds
            ],
            "search": {
                "max_query_length": MAX_SEARCH_QUERY_LENGTH,
                "max_results": MAX_SEARCH_RESULTS,
            },
            "project_map": {
                "max_nodes": MAX_GRAPH_NODES,
                "max_edges": MAX_GRAPH_EDGES,
            },
            "commands": {
                "implemented": ["decision.append", "work.transition"],
                "ttl_seconds": 300,
                "routes": [
                    "/api/commands/prepare",
                    "/api/commands/{id}/apply",
                    "/api/commands/{id}/cancel",
                    "/api/commands/{id}/restore",
                ],
            },
        }

    def snapshot(self) -> dict[str, Any]:
        return self.capture().as_snapshot()

    def capture(self) -> CapturedProjectState:
        latest: Optional[CapturedProjectState] = None
        for _ in range(MAX_CAPTURE_ATTEMPTS):
            before = self._git_state()
            resources, revisions, warnings = self._read_resources()
            passage, master_plan_text, passage_revision, passage_warnings = self._read_passage()
            revisions.extend(passage_revision)
            warnings.extend(passage_warnings)
            after = self._git_state()
            warnings.extend(after.warnings)
            coherent = before.signature == after.signature
            if not coherent:
                warnings.append(
                    _warning(
                        "SNAPSHOT_CHANGED_DURING_READ",
                        "Registered project state changed while it was being captured.",
                    )
                )
            latest = self._captured(
                after,
                resources,
                revisions,
                passage,
                master_plan_text,
                warnings,
                coherent=coherent,
            )
            if coherent:
                return latest
        assert latest is not None
        warnings = [
            *latest.warnings,
            _warning(
                "SNAPSHOT_UNSTABLE",
                "Project state did not stabilize within the bounded retry limit.",
            ),
        ]
        return self._replace_warnings(latest, warnings)

    def _captured(
        self,
        git: _GitState,
        resources: dict[str, list[dict[str, Any]]],
        revisions: list[ResourceRevision],
        passage: list[dict[str, Any]],
        master_plan_text: str,
        warnings: list[dict[str, str]],
        *,
        coherent: bool,
    ) -> CapturedProjectState:
        now = generated_at()
        deduplicated = list({(item["code"], item.get("source"), item["message"]): item for item in warnings}.values())
        if coherent and not deduplicated:
            self._last_success_at = now
        stale = bool(deduplicated) or not coherent
        freshness = {
            "state": "partial" if stale else "fresh",
            "stale": stale,
            "generated_at": now,
        }
        return CapturedProjectState(
            _snapshot_id(git.head, revisions, git.worktree_fingerprint),
            now,
            self._last_success_at,
            freshness,
            {
                "root": self.paths.root.as_posix(),
                "head": git.head,
                "branch": git.branch,
                "clean": git.clean,
                "upstream": git.upstream,
                "ahead": git.ahead,
                "behind": git.behind,
                "worktree_fingerprint": git.worktree_fingerprint,
            },
            revisions,
            resources,
            passage,
            master_plan_text,
            deduplicated,
            git.recent_activity,
        )

    @staticmethod
    def _replace_warnings(
        captured: CapturedProjectState, warnings: list[dict[str, str]]
    ) -> CapturedProjectState:
        return CapturedProjectState(
            captured.snapshot_id,
            captured.generated_at,
            captured.last_success_at,
            {**captured.freshness, "state": "partial", "stale": True},
            captured.repository,
            captured.revisions,
            captured.resources,
            captured.passage,
            captured.master_plan_text,
            warnings,
            captured.recent_activity,
        )

    def _read_resources(
        self,
    ) -> tuple[
        dict[str, list[dict[str, Any]]],
        list[ResourceRevision],
        list[dict[str, str]],
    ]:
        resources: dict[str, list[dict[str, Any]]] = {}
        revisions: list[ResourceRevision] = []
        warnings: list[dict[str, str]] = []
        for kind in RESOURCE_KINDS:
            try:
                if kind == "project-links":
                    resources[kind], revision, invalid = (
                        self.store.read_project_links_with_revision()
                    )
                    for link_id, code in invalid:
                        warnings.append(
                            _warning(
                                code,
                                "Project link relation is invalid for its endpoint kinds.",
                                link_id,
                            )
                        )
                else:
                    resources[kind], revision = self.store.read_with_revision(kind)
                revisions.append(revision)
            except ResourceStoreError as error:
                resources[kind] = []
                warnings.append(_warning(str(error), str(error), kind))
        return resources, revisions, warnings

    def _read_passage(
        self,
    ) -> tuple[
        list[dict[str, Any]],
        str,
        list[ResourceRevision],
        list[dict[str, str]],
    ]:
        policy = self.registry.policy("master-plan")
        try:
            text, revision = self.store.read_text_with_revision("master-plan")
        except ResourceStoreError as error:
            code = str(error)
            return [], "", [], [_warning(code, code, policy.path)]
        start = text.find("## 14. Current and Next M0 Work Packages")
        track_start = text.find("### Track A", max(0, start)) if start >= 0 else -1
        if start < 0 or track_start < 0:
            return [], text, [revision], [
                _warning("M0_SECTION_MISSING", "Current M0 work section was not found.", policy.path)
            ]
        track = text[track_start:]
        next_heading = track.find("\n### ", 5)
        if next_heading >= 0:
            track = track[:next_heading]
        passage = []
        for match in PASSAGE_PATTERN.finditer(track):
            index, raw_state, phase, label = match.groups()
            passage.append(
                {
                    "id": f"track-a-{index}",
                    "label": label.strip(),
                    "state": raw_state.lower(),
                    "summary": (phase or "Track A").strip(),
                    "track": "Track A",
                    "evidence": {
                        "path": policy.path,
                        "line": text[: track_start + match.start()].count("\n") + 1,
                    },
                }
            )
        return passage, text, [revision], []

    def _git_state(self) -> _GitState:
        head_result = run_git_read(
            self.paths, ["rev-parse", "HEAD"], max_bytes=256
        )
        branch_result = run_git_read(
            self.paths, ["branch", "--show-current"], max_bytes=1024
        )
        upstream_result = run_git_read(
            self.paths,
            ["rev-parse", "--abbrev-ref", "@{upstream}"],
            max_bytes=1024,
        )
        counts_result = run_git_read(
            self.paths,
            ["rev-list", "--left-right", "--count", "HEAD...@{upstream}"],
            max_bytes=1024,
        )
        status_result = run_git_read(
            self.paths,
            ["status", "--porcelain=v1", "-z", "--untracked-files=all"],
            max_bytes=MAX_GIT_OUTPUT_BYTES,
        )
        log_result = run_git_read(
            self.paths,
            ["log", "-8", "--format=%H%x1f%h%x1f%an%x1f%aI%x1f%s"],
            max_bytes=65_536,
        )
        warnings: list[dict[str, str]] = []
        for source, result in (
            ("git-head", head_result),
            ("git-branch", branch_result),
            ("git-status", status_result),
            ("git-log", log_result),
        ):
            if not result.available or result.returncode != 0:
                warnings.append(_warning("GIT_UNAVAILABLE", "Git metadata is unavailable.", source))
            elif result.truncated:
                warnings.append(_warning("GIT_OUTPUT_TRUNCATED", "Git output exceeded its read limit.", source))
        paths, path_warning = self._status_paths(status_result)
        if path_warning:
            warnings.append(path_warning)
        digest = hashlib.sha256()
        head = head_result.stdout.strip() if head_result.returncode == 0 else "unknown"
        branch = branch_result.stdout.strip() if branch_result.returncode == 0 else "unknown"
        upstream = (
            upstream_result.stdout.strip() if upstream_result.returncode == 0 else None
        )
        ahead = behind = None
        if counts_result.returncode == 0:
            pieces = counts_result.stdout.strip().split()
            if len(pieces) == 2:
                try:
                    ahead, behind = int(pieces[0]), int(pieces[1])
                except ValueError:
                    ahead = behind = None
        digest.update(head.encode("utf-8"))
        digest.update(b"\0")
        digest.update(branch.encode("utf-8"))
        digest.update(b"\0")
        digest.update((upstream or "").encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(ahead).encode("ascii"))
        digest.update(b"\0")
        digest.update(str(behind).encode("ascii"))
        digest.update(b"\0")
        digest.update(status_result.stdout.encode("utf-8"))
        digest.update(b"\0")
        for relative in paths:
            digest.update(relative.encode("utf-8"))
            digest.update(b"\0")
            digest.update(self._hash_worktree_path(relative, warnings).encode("ascii"))
            digest.update(b"\0")
        fingerprint = digest.hexdigest()[:16]
        clean = status_result.returncode == 0 and not status_result.stdout
        return _GitState(
            head,
            branch,
            clean,
            upstream,
            ahead,
            behind,
            fingerprint,
            hashlib.sha256(
                (fingerprint + "\0" + str(clean)).encode("ascii")
            ).hexdigest(),
            self._parse_git_log(log_result),
            warnings,
        )

    def _status_paths(
        self, result: GitResult
    ) -> tuple[list[str], Optional[dict[str, str]]]:
        if result.returncode != 0:
            return [], None
        entries = result.stdout.split("\0")
        paths: list[str] = []
        index = 0
        while index < len(entries):
            entry = entries[index]
            index += 1
            if not entry:
                continue
            if len(entry) < 4:
                continue
            status = entry[:2]
            paths.append(entry[3:])
            if "R" in status or "C" in status:
                index += 1
            if len(paths) > MAX_CHANGED_PATHS:
                return paths[:MAX_CHANGED_PATHS], _warning(
                    "CHANGED_PATHS_TRUNCATED",
                    "Changed path enumeration exceeded its limit.",
                    "git-status",
                )
        return paths, None

    def _hash_worktree_path(
        self, relative: str, warnings: list[dict[str, str]]
    ) -> str:
        if not isinstance(relative, str) or not relative or "\x00" in relative:
            warnings.append(
                _warning(
                    "WORKTREE_PATH_INVALID",
                    "Changed path is not a valid repository-relative path.",
                    str(relative),
                )
            )
            return hashlib.sha256(b"invalid\0").hexdigest()
        requested = PurePosixPath(relative)
        if (
            requested.is_absolute()
            or ".." in requested.parts
            or relative != requested.as_posix()
        ):
            warnings.append(
                _warning(
                    "WORKTREE_PATH_INVALID",
                    "Changed path is not a valid repository-relative path.",
                    relative,
                )
            )
            return hashlib.sha256(b"invalid\0" + relative.encode("utf-8")).hexdigest()
        descriptors: list[int] = []
        try:
            directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            root_fd = os.open(self.paths.root, directory_flags)
            descriptors.append(root_fd)
        except OSError:
            warnings.append(
                _warning(
                    "WORKTREE_PATH_UNAVAILABLE",
                    "Repository root could not be opened for changed-path inspection.",
                    relative,
                )
            )
            return hashlib.sha256(b"unavailable\0" + relative.encode("utf-8")).hexdigest()
        try:
            parent_fd = root_fd
            for component in requested.parts[:-1]:
                try:
                    next_fd = os.open(component, directory_flags, dir_fd=parent_fd)
                except OSError as error:
                    code = (
                        "WORKTREE_PATH_ALIAS_FORBIDDEN"
                        if error.errno in {errno.ELOOP, errno.ENOTDIR}
                        else "WORKTREE_PATH_UNAVAILABLE"
                    )
                    message = (
                        "Changed path contains an aliased or non-directory component."
                        if code == "WORKTREE_PATH_ALIAS_FORBIDDEN"
                        else "Changed path component is unavailable."
                    )
                    warnings.append(_warning(code, message, relative))
                    marker = (
                        b"alias\0"
                        if code == "WORKTREE_PATH_ALIAS_FORBIDDEN"
                        else b"unavailable\0"
                    )
                    return hashlib.sha256(marker + relative.encode("utf-8")).hexdigest()
                descriptors.append(next_fd)
                parent_fd = next_fd

            final_name = requested.parts[-1]
            try:
                final_stat = os.stat(
                    final_name, dir_fd=parent_fd, follow_symlinks=False
                )
            except FileNotFoundError:
                return hashlib.sha256(
                    b"deleted\0" + relative.encode("utf-8")
                ).hexdigest()
            except OSError:
                warnings.append(
                    _warning(
                        "WORKTREE_PATH_UNAVAILABLE",
                        "Changed path component could not be inspected.",
                        relative,
                    )
                )
                return hashlib.sha256(
                    b"unavailable\0" + relative.encode("utf-8")
                ).hexdigest()

            if stat.S_ISLNK(final_stat.st_mode):
                try:
                    target = os.readlink(final_name, dir_fd=parent_fd)
                except OSError:
                    warnings.append(
                        _warning(
                            "WORKTREE_PATH_UNAVAILABLE",
                            "Changed symlink target could not be read.",
                            relative,
                        )
                    )
                    return hashlib.sha256(
                        b"symlink-unavailable\0" + relative.encode("utf-8")
                    ).hexdigest()
                return hashlib.sha256(
                    b"symlink\0" + os.fsencode(target)
                ).hexdigest()
            if stat.S_ISDIR(final_stat.st_mode):
                return hashlib.sha256(
                    b"directory\0" + relative.encode("utf-8")
                ).hexdigest()
            if not stat.S_ISREG(final_stat.st_mode):
                warnings.append(
                    _warning(
                        "WORKTREE_PATH_TYPE_UNSUPPORTED",
                        "Changed path is not a regular file.",
                        relative,
                    )
                )
                return hashlib.sha256(
                    b"special\0"
                    + str(stat.S_IFMT(final_stat.st_mode)).encode("ascii")
                ).hexdigest()

            file_flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0)
            try:
                file_fd = os.open(final_name, file_flags, dir_fd=parent_fd)
                descriptors.append(file_fd)
                opened_stat = os.fstat(file_fd)
                if not stat.S_ISREG(opened_stat.st_mode):
                    raise OSError(errno.EINVAL, "changed path is no longer regular")
                if opened_stat.st_size > MAX_WORKTREE_HASH_BYTES:
                    warnings.append(
                        _warning(
                            "WORKTREE_FILE_HASH_LIMIT",
                            "Changed file exceeded its content hash limit.",
                            relative,
                        )
                    )
                    marker = (
                        b"hash-limit\0"
                        + relative.encode("utf-8")
                        + b"\0"
                        + (
                            f"{opened_stat.st_size}:{opened_stat.st_mtime_ns}:"
                            f"{opened_stat.st_mode}"
                        ).encode("ascii")
                    )
                    return hashlib.sha256(marker).hexdigest()
                digest = hashlib.sha1()
                digest.update(
                    b"blob " + str(opened_stat.st_size).encode("ascii") + b"\0"
                )
                remaining = opened_stat.st_size
                while remaining:
                    chunk = os.read(file_fd, min(131_072, remaining))
                    if not chunk:
                        raise OSError(errno.EIO, "changed file shortened while hashing")
                    digest.update(chunk)
                    remaining -= len(chunk)
                if os.read(file_fd, 1):
                    raise OSError(errno.EFBIG, "changed file grew while hashing")
                return digest.hexdigest()
            except OSError:
                warnings.append(
                    _warning(
                        "WORKTREE_FILE_UNAVAILABLE",
                        "Changed file could not be hashed.",
                        relative,
                    )
                )
                return hashlib.sha256(
                    b"unavailable\0" + relative.encode("utf-8")
                ).hexdigest()
        finally:
            for descriptor in reversed(descriptors):
                try:
                    os.close(descriptor)
                except OSError:
                    pass

    @staticmethod
    def _parse_git_log(result: GitResult) -> list[dict[str, str]]:
        if result.returncode != 0 or result.truncated:
            return []
        data = []
        for line in result.stdout.splitlines():
            pieces = line.split("\x1f", 4)
            if len(pieces) == 5:
                data.append(dict(zip(("hash", "short_hash", "author", "date", "subject"), pieces)))
        return data

    def meeting_brief(self) -> dict[str, Any]:
        captured = self.capture()
        resources = captured.resources
        work = resources["work"]
        attention = self._attention_items(resources)
        focus_record = next(
            (item for item in work if str(item.get("status", "")).casefold() == "blocked"),
            next((item for item in work if str(item.get("status", "")).casefold() not in {"complete", "completed", "done"}), {}),
        )
        workflow: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in work:
            workflow[str(item.get("status") or "unknown")].append(item)
        accepted = sum(str(item.get("status", "")).casefold() == "accepted" for item in resources["decisions"])
        open_risks = sum(str(item.get("status", "")).casefold() not in {"closed", "archived", "resolved"} for item in resources["risks"])
        return {
            "snapshot_id": captured.snapshot_id,
            "freshness": captured.freshness,
            "warnings": captured.warnings,
            "health": {
                "progress": {
                    "complete": sum(str(item.get("status", "")).casefold() in {"complete", "completed", "done"} for item in work),
                    "total": len(work),
                },
                "decisions": {"accepted": accepted, "total": len(resources["decisions"])},
                "open_risks": open_risks,
                "verification": self._verification_state(),
            },
            "focus": {
                "id": focus_record.get("work_id"),
                "label": _record_label(focus_record, "No active work"),
                "owner": focus_record.get("owner", ""),
                "status": focus_record.get("status", "unknown"),
                "gate": focus_record.get("milestone", ""),
                "next_step": focus_record.get("cut_fallback", ""),
            },
            "attention": attention,
            "workflow": dict(sorted(workflow.items())),
            "passage": captured.passage,
            "recent_activity": captured.recent_activity,
        }

    def _attention_items(
        self,
        resources: dict[str, list[dict[str, Any]]],
    ) -> list[dict[str, Any]]:
        attention: list[dict[str, Any]] = []
        for item in resources["work"]:
            work_id = str(item.get("work_id", ""))
            status = str(item.get("status", "")).casefold()
            if status == "blocked":
                attention.append({"id": work_id, "kind": "blocker", "priority": 0, "label": _record_label(item, work_id), "owner": item.get("owner", "")})
            elif status not in {"complete", "completed", "done"} and not str(item.get("owner", "")).strip():
                attention.append({"id": work_id, "kind": "unassigned", "priority": 1, "label": _record_label(item, work_id), "owner": ""})
        today = date.today().isoformat()
        for item in resources["actions"]:
            due = str(item.get("due_date", ""))
            status = str(item.get("status", "")).casefold()
            if status not in {"complete", "completed", "done", "archived"} and due and due < today:
                attention.append({"id": item["action_id"], "kind": "overdue_action", "priority": 2, "label": _record_label(item, item["action_id"]), "owner": item.get("owner", ""), "due_date": due})
        for item in resources["decisions"]:
            if str(item.get("status", "")).casefold() not in {"accepted", "approved", "rejected", "superseded", "archived"}:
                attention.append({"id": item["decision_id"], "kind": "pending_decision", "priority": 3, "label": _record_label(item, item["decision_id"]), "owner": item.get("owner", "")})
        return sorted(attention, key=lambda item: (item["priority"], item.get("due_date") or "9999-12-31", item["id"]))

    def project_map(self) -> dict[str, Any]:
        captured = self.capture()
        resources = captured.resources
        nodes: dict[tuple[str, str], dict[str, Any]] = {}
        edges: set[tuple[str, str, str]] = set()
        omitted_nodes = 0
        omitted_edges = 0

        def add_node(kind: str, identifier: str, label: str, state: str, source: str) -> Optional[str]:
            nonlocal omitted_nodes
            key = (kind, identifier)
            if key in nodes:
                return nodes[key]["id"]
            if len(nodes) >= MAX_GRAPH_NODES:
                omitted_nodes += 1
                return None
            node_id = f"{kind}:{identifier}"
            nodes[key] = {"id": node_id, "kind": kind, "label": label, "state": state, "source": source}
            return node_id

        def add_edge(source: Optional[str], target: Optional[str], edge_type: str) -> None:
            nonlocal omitted_edges
            if source is None or target is None:
                return
            node_ids = {node["id"] for node in nodes.values()}
            candidate = (source, target, edge_type)
            if candidate in edges:
                return
            if source not in node_ids or target not in node_ids:
                return
            if len(edges) >= MAX_GRAPH_EDGES:
                omitted_edges += 1
                return
            edges.add(candidate)

        index: dict[tuple[str, str], str] = {}
        for kind in GRAPH_RESOURCE_KINDS:
            policy = self.registry.policy(kind)
            for record in resources[kind]:
                identifier = str(record.get(policy.id_field, ""))
                if not identifier:
                    continue
                node_id = add_node(kind, identifier, _record_label(record, identifier), str(record.get("status", "recorded")), policy.path)
                if node_id:
                    index[(kind, identifier)] = node_id

        graph_warnings = list(captured.warnings)
        decisions = {
            str(record.get("decision_id", "")): record
            for record in resources["decisions"]
        }

        def endpoint(kind: str, identifier: str, link_id: str) -> Optional[str]:
            if kind in GRAPH_RESOURCE_KINDS:
                return index.get((kind, identifier))
            if kind in PATH_NODE_KINDS:
                artifact = self._safe_artifact(identifier)
                if artifact is None:
                    graph_warnings.append(
                        _warning(
                            "PROJECT_LINK_TARGET_INVALID",
                            "Project link path target is not a safe repository file.",
                            link_id,
                        )
                    )
                    return None
                node_id = add_node(kind, artifact, artifact, "recorded", artifact)
                if node_id:
                    index[(kind, artifact)] = node_id
                return node_id
            graph_warnings.append(
                _warning(
                    "PROJECT_LINK_KIND_INVALID",
                    "Project link endpoint kind is not registered.",
                    link_id,
                )
            )
            return None

        for link in resources["project-links"]:
            link_id = str(link.get("link_id", ""))
            source_kind = str(link.get("source_kind", ""))
            source_id = str(link.get("source_id", ""))
            target_kind = str(link.get("target_kind", ""))
            target_id = str(link.get("target_id", ""))
            relation = str(link.get("relation", ""))
            validation_code = project_link_validation_code(link)
            if validation_code == "PROJECT_LINK_RELATION_INVALID":
                graph_warnings.append(
                    _warning(
                        "PROJECT_LINK_RELATION_INVALID",
                        "Project link relation is not supported.",
                        link_id,
                    )
                )
                continue
            if validation_code == "PROJECT_LINK_RELATION_INCOMPATIBLE":
                graph_warnings.append(
                    _warning(
                        "PROJECT_LINK_RELATION_INCOMPATIBLE",
                        "Project link relation is incompatible with its endpoint kinds.",
                        link_id,
                    )
                )
                continue
            if source_kind == "decisions" and relation in {"sourced_from", "documented_in"}:
                source_artifact = str(decisions.get(source_id, {}).get("source_artifact", ""))
                if target_kind != "file" or source_artifact != target_id:
                    graph_warnings.append(
                        _warning(
                            "PROJECT_LINK_SOURCE_ARTIFACT_MISMATCH",
                            "Decision artifact link does not match source_artifact.",
                            link_id,
                        )
                    )
                    continue
            source = endpoint(source_kind, source_id, link_id)
            target = endpoint(target_kind, target_id, link_id)
            if source is None or target is None:
                graph_warnings.append(
                    _warning(
                        "PROJECT_LINK_ENDPOINT_MISSING",
                        "Project link endpoint does not exist in captured state.",
                        link_id,
                    )
                )
                continue
            add_edge(source, target, relation)

        if omitted_nodes or omitted_edges:
            graph_warnings.append(_warning("PROJECT_MAP_TRUNCATED", "Project map exceeded its node or edge limit."))
        return {
            "snapshot_id": captured.snapshot_id,
            "freshness": captured.freshness,
            "warnings": graph_warnings,
            "nodes": list(nodes.values()),
            "edges": [{"source": source, "target": target, "type": edge_type} for source, target, edge_type in sorted(edges)],
            "limits": {"nodes": MAX_GRAPH_NODES, "edges": MAX_GRAPH_EDGES},
            "truncation": {"nodes": omitted_nodes, "edges": omitted_edges},
        }

    def _safe_artifact(self, value: str) -> Optional[str]:
        if not value:
            return None
        path = PurePosixPath(value)
        if path.is_absolute() or ".." in path.parts or value != path.as_posix():
            return None
        try:
            resolved = self.paths.resolve_text_path(value)
            canonical = self.paths.relative(resolved)
        except PathAccessError:
            return None
        return canonical if canonical == value else None

    def search(self, query: str) -> list[dict[str, Any]]:
        _, results = self.search_with_state(query)
        return results

    def search_with_state(
        self, query: str
    ) -> tuple[CapturedProjectState, list[dict[str, Any]]]:
        if not isinstance(query, str):
            raise ProjectStateError("SEARCH_QUERY_INVALID")
        needle = query.strip().casefold()
        if len(query) > MAX_SEARCH_QUERY_LENGTH:
            raise ProjectStateError("SEARCH_QUERY_TOO_LONG")
        captured = self.capture()
        results: list[dict[str, Any]] = []
        if needle:
            for kind in RESOURCE_KINDS:
                policy = self.registry.policy(kind)
                path_matches = needle in policy.path.casefold()
                for record in captured.resources[kind]:
                    identifier = str(record.get(policy.id_field, ""))
                    label = _record_label(record, identifier)
                    text = _record_text(record)
                    if needle in identifier.casefold():
                        match_kind = "stable_id"
                    elif path_matches:
                        match_kind = "path"
                    elif needle in label.casefold():
                        match_kind = "heading"
                    elif needle in text.casefold():
                        match_kind = "text"
                    else:
                        continue
                    results.append({"id": identifier, "type": kind, "label": label, "source": policy.path, "match_kind": match_kind, "excerpt": text[:240]})
                    if len(results) >= MAX_SEARCH_RESULTS:
                        break
                if len(results) >= MAX_SEARCH_RESULTS:
                    break
            if len(results) < MAX_SEARCH_RESULTS and captured.master_plan_text:
                policy = self.registry.policy("master-plan")
                headings = parse_markdown_headings(captured.master_plan_text)
                matched_heading = next(
                    (heading.title for heading in headings if needle in heading.title.casefold()),
                    None,
                )
                if needle in policy.path.casefold():
                    match_kind = "path"
                elif matched_heading is not None:
                    match_kind = "heading"
                elif needle in captured.master_plan_text.casefold():
                    match_kind = "text"
                else:
                    match_kind = ""
                if match_kind:
                    folded = captured.master_plan_text.casefold()
                    offset = max(0, folded.find(needle) - 80)
                    results.append(
                        {
                            "id": "master-plan",
                            "type": "master-plan",
                            "label": matched_heading
                            or (headings[0].title if headings else "Master Plan"),
                            "source": policy.path,
                            "match_kind": match_kind,
                            "excerpt": captured.master_plan_text[offset : offset + 240],
                        }
                    )
        return captured, results
