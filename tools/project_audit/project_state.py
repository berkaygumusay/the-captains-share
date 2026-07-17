from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from typing import Any, Iterable, Sequence

from .authority import AuthorityRegistry
from .paths import RepositoryPaths
from .resource_store import ResourceRevision, ResourceStore, ResourceStoreError
from .snapshot import ProjectSnapshotBuilder, generated_at
from .sources import run_git_read


MAX_SEARCH_QUERY_LENGTH = 256
MAX_SEARCH_RESULTS = 100
MAX_GRAPH_NODES = 1000
MAX_GRAPH_EDGES = 3000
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


class ProjectStateError(ValueError):
    """A read-plane request exceeds the Project Command Center contract."""


def _snapshot_id(
    head: str,
    revisions: Sequence[ResourceRevision],
    worktree: str,
) -> str:
    digest = hashlib.sha256()
    digest.update(head.encode("utf-8"))
    digest.update(b"\0")
    digest.update(worktree.encode("utf-8"))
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


def _references(value: Any, pattern: re.Pattern[str] = STABLE_ID_PATTERN) -> set[str]:
    if isinstance(value, str):
        return set(pattern.findall(value))
    if isinstance(value, dict):
        return set().union(*(_references(item, pattern) for item in value.values())) if value else set()
    if isinstance(value, list):
        return set().union(*(_references(item, pattern) for item in value)) if value else set()
    return set()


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
        self.legacy = ProjectSnapshotBuilder(paths)

    def capabilities(self) -> dict[str, Any]:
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
                for kind in RESOURCE_KINDS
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
        warnings: list[dict[str, str]] = []
        resources: dict[str, list[dict[str, Any]]] = {}
        revisions: list[ResourceRevision] = []
        for kind in RESOURCE_KINDS:
            try:
                resources[kind] = self.store.list(kind)
                revisions.append(self.store.revision(kind))
            except ResourceStoreError as error:
                resources[kind] = []
                warnings.append(
                    {"code": str(error), "message": str(error), "source": kind}
                )

        head_result = run_git_read(self.paths, ["rev-parse", "HEAD"])
        branch_result = run_git_read(self.paths, ["branch", "--show-current"])
        status_result = run_git_read(
            self.paths,
            ["status", "--porcelain=v1", "--untracked-files=all"],
        )
        head = head_result.stdout.strip() if head_result.returncode == 0 else "unknown"
        worktree = status_result.stdout if status_result.returncode == 0 else "unavailable"
        overview = self.legacy.overview()
        warnings.extend(overview.get("warnings", []))
        now = generated_at()
        return {
            "snapshot_id": _snapshot_id(head, revisions, worktree),
            "generated_at": now,
            "last_success_at": now,
            "freshness": {"state": "fresh", "stale": False, "generated_at": now},
            "repository": {
                **overview.get("repository", {}),
                "head": head,
                "branch": branch_result.stdout.strip()
                if branch_result.returncode == 0
                else "unknown",
                "worktree_fingerprint": hashlib.sha256(worktree.encode("utf-8")).hexdigest()[:16],
            },
            "revisions": [revision.__dict__ for revision in revisions],
            "resources": resources,
            "passage": overview.get("passage", []),
            "warnings": warnings,
        }

    def meeting_brief(self) -> dict[str, Any]:
        snapshot = self.snapshot()
        resources = snapshot["resources"]
        work = resources["work"]
        attention = self._attention_items(resources)
        focus_record = next(
            (item for item in work if str(item.get("status", "")).casefold() == "blocked"),
            next((item for item in work if str(item.get("status", "")).casefold() not in {"complete", "completed", "done"}), {}),
        )
        workflow: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in work:
            workflow[str(item.get("status") or "unknown")].append(item)
        accepted = sum(
            str(item.get("status", "")).casefold() == "accepted"
            for item in resources["decisions"]
        )
        open_risks = sum(
            str(item.get("status", "")).casefold() not in {"closed", "archived", "resolved"}
            for item in resources["risks"]
        )
        return {
            "snapshot_id": snapshot["snapshot_id"],
            "freshness": snapshot["freshness"],
            "health": {
                "progress": {
                    "complete": sum(str(item.get("status", "")).casefold() in {"complete", "completed", "done"} for item in work),
                    "total": len(work),
                },
                "decisions": {"accepted": accepted, "total": len(resources["decisions"])},
                "open_risks": open_risks,
                "verification": "not_run",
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
            "passage": snapshot["passage"],
            "recent_activity": self.legacy.git_log(8).get("data", []),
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
            elif not str(item.get("owner", "")).strip():
                attention.append({"id": work_id, "kind": "unassigned", "priority": 1, "label": _record_label(item, work_id), "owner": ""})
        for item in resources["actions"]:
            if str(item.get("status", "")).casefold() not in {"complete", "completed", "done", "archived"}:
                attention.append({"id": item["action_id"], "kind": "action", "priority": 2, "label": _record_label(item, item["action_id"]), "owner": item.get("owner", ""), "due_date": item.get("due_date")})
        for item in resources["risks"]:
            if str(item.get("status", "")).casefold() not in {"closed", "resolved", "archived"}:
                attention.append({"id": item["risk_id"], "kind": "risk", "priority": 3, "label": _record_label(item, item["risk_id"]), "owner": item.get("owner", "")})
        return sorted(attention, key=lambda item: (item["priority"], item.get("due_date") or "9999-12-31", item["id"]))

    def project_map(self) -> dict[str, Any]:
        snapshot = self.snapshot()
        resources = snapshot["resources"]
        nodes: dict[tuple[str, str], dict[str, Any]] = {}
        edges: set[tuple[str, str, str]] = set()

        def add_node(kind: str, identifier: str, label: str, state: str, source: str) -> str:
            key = (kind, identifier)
            node_id = f"{kind}:{identifier}"
            if key not in nodes and len(nodes) < MAX_GRAPH_NODES:
                nodes[key] = {"id": node_id, "kind": kind, "label": label, "state": state, "source": source}
            return node_id

        def add_edge(source: str, target: str, edge_type: str) -> None:
            if len(edges) < MAX_GRAPH_EDGES:
                edges.add((source, target, edge_type))

        index: dict[str, str] = {}
        for kind in RESOURCE_KINDS:
            policy = self.registry.policy(kind)
            source_node = add_node("source", policy.path, policy.path, "registered", policy.path)
            for record in resources[kind]:
                identifier = str(record.get(policy.id_field, ""))
                if not identifier:
                    continue
                node_id = add_node(kind, identifier, _record_label(record, identifier), str(record.get("status", "recorded")), policy.path)
                index[identifier] = node_id
                if kind == "work":
                    add_edge(node_id, source_node, "implemented_in")

        for record in resources["work"]:
            work_id = str(record.get("work_id", ""))
            source = index.get(work_id)
            if not source:
                continue
            for dependency in _references(record.get("depends_on", "")):
                if dependency in index:
                    add_edge(source, index[dependency], "depends_on")
            for decision in _references(record):
                if decision.startswith("DEC-") and decision in index:
                    add_edge(source, index[decision], "authorized_by")
        for fixture in resources["fixtures"]:
            fixture_id = str(fixture.get("id", ""))
            target = index.get(fixture_id)
            if not target:
                continue
            for work_id in _references(fixture):
                if work_id.startswith("M") and work_id in index:
                    add_edge(index[work_id], target, "verified_by")
            if any(edge[1] == target and edge[2] == "verified_by" for edge in edges):
                continue
            pieces = fixture_id.casefold().split(".")
            domain = pieces[1] if len(pieces) > 2 and pieces[0] == "prototype" else ""
            for work in resources["work"]:
                label = _record_label(work, "").casefold()
                if "fixture" in label and (not domain or domain in label):
                    work_id = str(work.get("work_id", ""))
                    if work_id in index:
                        add_edge(index[work_id], target, "verified_by")
        return {
            "snapshot_id": snapshot["snapshot_id"],
            "nodes": list(nodes.values()),
            "edges": [
                {"source": source, "target": target, "type": edge_type}
                for source, target, edge_type in sorted(edges)
            ],
            "limits": {"nodes": MAX_GRAPH_NODES, "edges": MAX_GRAPH_EDGES},
        }

    def search(self, query: str) -> list[dict[str, Any]]:
        if not isinstance(query, str):
            raise ProjectStateError("SEARCH_QUERY_INVALID")
        needle = query.strip().casefold()
        if len(query) > MAX_SEARCH_QUERY_LENGTH:
            raise ProjectStateError("SEARCH_QUERY_TOO_LONG")
        if not needle:
            return []
        results: list[dict[str, Any]] = []
        for kind in RESOURCE_KINDS:
            policy = self.registry.policy(kind)
            path_matches = needle in policy.path.casefold()
            for record in self.store.list(kind):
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
                    return results
        return results
