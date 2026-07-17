from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any, Optional, Sequence

from .authority import AuthorityRegistry
from .paths import PathAccessError, RepositoryPaths
from .resource_store import (
    FIXTURE_DIRECTORIES,
    ResourceRevision,
    ResourceStore,
    ResourceStoreError,
)
from .safe_io import read_limited_bytes
from .snapshot import generated_at
from .sources import GitResult, run_git_read


MAX_SEARCH_QUERY_LENGTH = 256
MAX_SEARCH_RESULTS = 100
MAX_GRAPH_NODES = 1000
MAX_GRAPH_EDGES = 3000
MAX_CAPTURE_ATTEMPTS = 3
MAX_CHANGED_PATHS = 512
MAX_GIT_OUTPUT_BYTES = 262_144
RESOURCE_KINDS = (
    "work",
    "decisions",
    "scope",
    "research",
    "risks",
    "actions",
    "meeting-notes",
    "fixtures",
)
LABEL_FIELDS = ("title", "deliverable", "item", "question", "purpose", "label")
STABLE_ID_PATTERN = re.compile(r"\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\b")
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


def _typed_ids(value: Any) -> set[str]:
    if isinstance(value, str):
        return set(STABLE_ID_PATTERN.findall(value))
    if isinstance(value, list):
        return {item for item in value if isinstance(item, str) and STABLE_ID_PATTERN.fullmatch(item)}
    return set()


@dataclass(frozen=True)
class _GitState:
    head: str
    branch: str
    clean: bool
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

    def capabilities(self) -> dict[str, Any]:
        kinds = (*RESOURCE_KINDS, "master-plan")
        return {
            "read_only": True,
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
        }

    def snapshot(self) -> dict[str, Any]:
        return self.capture().as_snapshot()

    def capture(self) -> CapturedProjectState:
        latest: Optional[CapturedProjectState] = None
        for _ in range(MAX_CAPTURE_ATTEMPTS):
            before = self._git_state()
            resources, revisions, warnings = self._read_resources()
            passage, passage_revision, passage_warnings = self._read_passage()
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
                after, resources, revisions, passage, warnings, coherent=coherent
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
                "worktree_fingerprint": git.worktree_fingerprint,
            },
            revisions,
            resources,
            passage,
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
                resources[kind], revision = self.store.read_with_revision(kind)
                revisions.append(revision)
            except ResourceStoreError as error:
                resources[kind] = []
                warnings.append(_warning(str(error), str(error), kind))
        return resources, revisions, warnings

    def _read_passage(
        self,
    ) -> tuple[list[dict[str, Any]], list[ResourceRevision], list[dict[str, str]]]:
        policy = self.registry.policy("master-plan")
        try:
            path = self.paths.resolve_registered_file(policy.path, {".md"})
            limited = read_limited_bytes(path, policy.max_bytes)
            if limited.truncated:
                raise ValueError("MASTER_PLAN_TOO_LARGE")
            data = limited.data
            text = data.decode("utf-8")
        except (PathAccessError, OSError, UnicodeError, ValueError) as error:
            code = str(error) or "MASTER_PLAN_UNAVAILABLE"
            return [], [], [_warning(code, code, policy.path)]
        revision = ResourceRevision(
            "master-plan", policy.path, hashlib.sha256(data).hexdigest()
        )
        start = text.find("## 14. Current and Next M0 Work Packages")
        track_start = text.find("### Track A", max(0, start)) if start >= 0 else -1
        if start < 0 or track_start < 0:
            return [], [revision], [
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
        return passage, [revision], []

    def _git_state(self) -> _GitState:
        head_result = run_git_read(
            self.paths, ["rev-parse", "HEAD"], max_bytes=256
        )
        branch_result = run_git_read(
            self.paths, ["branch", "--show-current"], max_bytes=1024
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
        for relative in paths:
            if not self._is_relevant_path(relative):
                continue
            digest.update(relative.encode("utf-8"))
            digest.update(b"\0")
            digest.update(self._hash_relevant_path(relative, warnings).encode("ascii"))
            digest.update(b"\0")
        fingerprint = digest.hexdigest()[:16]
        head = head_result.stdout.strip() if head_result.returncode == 0 else "unknown"
        branch = branch_result.stdout.strip() if branch_result.returncode == 0 else "unknown"
        clean = status_result.returncode == 0 and not status_result.stdout
        signature_digest = hashlib.sha256()
        signature_digest.update(head.encode("utf-8"))
        signature_digest.update(b"\0")
        signature_digest.update(branch.encode("utf-8"))
        signature_digest.update(b"\0")
        signature_digest.update(str(clean).encode("ascii"))
        signature_digest.update(b"\0")
        signature_digest.update(fingerprint.encode("ascii"))
        return _GitState(
            head,
            branch,
            clean,
            fingerprint,
            signature_digest.hexdigest(),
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
            if len(paths) >= MAX_CHANGED_PATHS:
                return paths, _warning(
                    "CHANGED_PATHS_TRUNCATED",
                    "Changed path enumeration exceeded its limit.",
                    "git-status",
                )
        return paths, None

    def _is_relevant_path(self, relative: str) -> bool:
        exact = {
            self.registry.policy(kind).path
            for kind in RESOURCE_KINDS
            if self.registry.policy(kind).format != "json-directory"
        }
        exact.add(self.registry.policy("master-plan").path)
        path = PurePosixPath(relative)
        return relative in exact or (
            relative.startswith(self.registry.policy("fixtures").path + "/")
            and path.suffix == ".json"
            and any(part in FIXTURE_DIRECTORIES for part in path.parts)
        )

    def _hash_relevant_path(
        self, relative: str, warnings: list[dict[str, str]]
    ) -> str:
        if not (self.paths.root / relative).exists():
            return hashlib.sha256(b"deleted").hexdigest()
        suffix = Path(relative).suffix
        try:
            path = self.paths.resolve_registered_file(relative, {suffix})
            max_bytes = self.registry.policy("master-plan").max_bytes
            if relative != self.registry.policy("master-plan").path:
                max_bytes = 1_048_576
            limited = read_limited_bytes(path, max_bytes)
            if limited.truncated:
                warnings.append(_warning("WORKTREE_FILE_TOO_LARGE", "Changed file exceeded its hash limit.", relative))
                return hashlib.sha256(b"too-large").hexdigest()
            return hashlib.sha256(limited.data).hexdigest()
        except (PathAccessError, OSError, ValueError):
            warnings.append(_warning("WORKTREE_FILE_UNAVAILABLE", "Changed file could not be hashed.", relative))
            return hashlib.sha256(b"unavailable").hexdigest()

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
        attention = self._attention_items(resources, captured.freshness["stale"])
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
                "verification": "stale" if captured.freshness["stale"] else "not_run",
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
        stale: bool,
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
        if stale:
            attention.append({"id": "verification", "kind": "stale_verification", "priority": 4, "label": "Project verification is stale", "owner": ""})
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
        for kind in RESOURCE_KINDS:
            policy = self.registry.policy(kind)
            for record in resources[kind]:
                identifier = str(record.get(policy.id_field, ""))
                if not identifier:
                    continue
                node_id = add_node(kind, identifier, _record_label(record, identifier), str(record.get("status", "recorded")), policy.path)
                if node_id:
                    index[(kind, identifier)] = node_id

        graph_warnings = list(captured.warnings)
        for decision in resources["decisions"]:
            decision_id = str(decision.get("decision_id", ""))
            source = index.get(("decisions", decision_id))
            artifact = self._safe_artifact(str(decision.get("source_artifact", "")))
            if decision.get("source_artifact") and artifact is None:
                graph_warnings.append(_warning("SOURCE_ARTIFACT_INVALID", "Decision source_artifact is not a safe relative path.", decision_id))
            if artifact:
                target = add_node("source_artifact", artifact, artifact, "recorded", artifact)
                if target:
                    index[("source_artifact", artifact)] = target
                add_edge(source, target, "implemented_in")

        for work in resources["work"]:
            source = index.get(("work", str(work.get("work_id", ""))))
            for dependency in _typed_ids(work.get("depends_on")):
                add_edge(source, index.get(("work", dependency)), "depends_on")
        for kind in RESOURCE_KINDS:
            if kind == "decisions":
                continue
            for record in resources[kind]:
                source = index.get((kind, str(record.get(self.registry.policy(kind).id_field, ""))))
                decision_ids = _typed_ids(record.get("decision_id")) | _typed_ids(record.get("decision_ids"))
                for decision_id in decision_ids:
                    add_edge(source, index.get(("decisions", decision_id)), "authorized_by")
        for fixture in resources["fixtures"]:
            fixture = dict(fixture)
            target = index.get(("fixtures", str(fixture.get("id", ""))))
            for work_id in _typed_ids(fixture.get("work_ids")):
                add_edge(index.get(("work", work_id)), target, "verified_by")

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

    def search(self, query: str) -> dict[str, Any]:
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
        return {
            "snapshot_id": captured.snapshot_id,
            "freshness": captured.freshness,
            "warnings": captured.warnings,
            "results": results,
        }
