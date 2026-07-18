from __future__ import annotations

import json
import hashlib
import subprocess
import os
from datetime import date, timedelta
from unittest.mock import patch

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.authority import default_authority_registry
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.project_state import ProjectStateBuilder, ProjectStateError
from tools.project_audit.resource_store import ResourceStore
from tools.project_audit.sources import GitResult


class ProjectStateBuilderTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        production = self.repo / "docs" / "production"
        production.mkdir()
        (production / "dependency-register.csv").write_text(
            "work_id,deliverable,owner,reviewer,depends_on,blocks,milestone,estimated_person_days,status,cut_fallback\n"
            "M0W3-01,Command center fixture,Berkay,QA,none,M0W3-02,M0,1.0,blocked,Use DEC-001\n"
            "M0W3-02,Search view,,QA,M0W3-01,none,M0,1.0,planned,Cut search\n",
            encoding="utf-8",
        )
        (production / "decision-log.csv").write_text(
            "decision_id,status,category,title,decision,rule_class,owner,reviewer,source_artifact,approved_at,changes_decision_id\n"
            "DEC-001,accepted,product,Command center authority,Expose registered project data,[P],Berkay,QA,docs/production/dependency-register.csv,2026-07-17,\n",
            encoding="utf-8",
        )
        (production / "scope-register.csv").write_text(
            "scope_id,status,item,release,reason,replacement_required,owner,reviewer,decision_id\n"
            "SCOPE-001,keep,Local read plane,1.0,Safe visibility,no,Berkay,QA,DEC-001\n",
            encoding="utf-8",
        )
        (production / "project-link-register.csv").write_text(
            "link_id,source_kind,source_id,target_kind,target_id,relation\n"
            "LINK-001,work,M0W3-02,work,M0W3-01,depends_on\n"
            "LINK-002,work,M0W3-01,decisions,DEC-001,authorized_by\n"
            "LINK-003,work,M0W3-01,file,docs/plan.md,implemented_in\n"
            "LINK-004,work,M0W3-01,test,tests/test_sample.py,verified_by\n"
            "LINK-005,work,M0W3-01,fixtures,fixture.001,verified_by\n"
            "LINK-006,work,M0W3-01,evidence,docs/plan.md,evidenced_by\n"
            "LINK-007,decisions,DEC-001,file,docs/production/dependency-register.csv,documented_in\n",
            encoding="utf-8",
        )
        research = self.repo / "docs" / "research"
        research.mkdir()
        (research / "research-register.csv").write_text(
            "research_id,question,source_url,source_type,published_or_updated,accessed_at,finding,product_implication,owner,reviewer,status,decision_id\n"
            "RES-001,How should search work?,https://example.test,primary,2026-07-17,2026-07-17,Bound it,Use registered sources,Berkay,QA,accepted,DEC-001\n",
            encoding="utf-8",
        )
        (production / "project-command-center.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "risks": [
                        {
                            "risk_id": "RISK-001",
                            "title": "Blocked delivery",
                            "severity": "critical",
                            "status": "open",
                            "owner": "Berkay",
                            "work_ids": ["M0W3-01"],
                            "decision_ids": ["DEC-001"],
                        }
                    ],
                    "actions": [
                        {
                            "action_id": "ACTION-001",
                            "title": "Assign search owner",
                            "status": "open",
                            "owner": "",
                            "due_date": "2026-07-16",
                            "work_ids": ["M0W3-02"],
                            "decision_ids": ["DEC-001"],
                        }
                    ],
                    "meeting_notes": [],
                    "archive": [],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        (self.repo / "prototypes" / "combat" / "fixtures" / "001.json").write_text(
            '{"id":"fixture.001","purpose":"verify command center","work_ids":["M0W3-01"]}\n',
            encoding="utf-8",
        )
        (production / "game-development-master-plan.md").write_text(
            "# Master Plan\n\n## 14. Current and Next M0 Work Packages\n\n"
            "### Track A — Game Contracts\n\n"
            "1. **Incomplete — Week 3:** Project command center.\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "."], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "-qm", "project state sources"], cwd=self.repo, check=True)
        paths = RepositoryPaths(self.repo)
        registry = default_authority_registry()
        self.builder = ProjectStateBuilder(paths, registry, ResourceStore(paths, registry))

    def append_dependency_row(self, work_id: str) -> None:
        with (self.repo / "docs" / "production" / "dependency-register.csv").open(
            "a", encoding="utf-8"
        ) as handle:
            handle.write(
                f"{work_id},Follow-up,Producer,QA,M0W3-01,none,M0,1.0,planned,Cut follow-up\n"
            )

    def test_snapshot_id_is_deterministic_and_changes_with_sources_and_worktree(self) -> None:
        first = self.builder.snapshot()["snapshot_id"]
        self.assertRegex(first, r"^[0-9a-f]{24}$")
        self.assertEqual(first, self.builder.snapshot()["snapshot_id"])
        self.append_dependency_row("M0W3-03")
        second = self.builder.snapshot()["snapshot_id"]
        self.assertNotEqual(first, second)
        (self.repo / "docs" / "plan.md").write_text("# unrelated worktree\n", encoding="utf-8")
        third = self.builder.snapshot()["snapshot_id"]
        self.assertNotEqual(second, third)
        (self.repo / "docs" / "plan.md").write_text("# other unrelated bytes\n", encoding="utf-8")
        self.assertNotEqual(third, self.builder.snapshot()["snapshot_id"])

    def test_snapshot_identity_includes_branch_clean_and_upstream_state(self) -> None:
        first = self.builder.snapshot()
        subprocess.run(["git", "branch", "same-head"], cwd=self.repo, check=True)
        subprocess.run(["git", "switch", "-q", "same-head"], cwd=self.repo, check=True)
        second = self.builder.snapshot()
        self.assertNotEqual(first["snapshot_id"], second["snapshot_id"])
        self.assertEqual(second["repository"]["branch"], "same-head")
        self.assertIn("upstream", second["repository"])
        self.assertIn("ahead", second["repository"])
        self.assertIn("behind", second["repository"])
        subprocess.run(
            [
                "git",
                "branch",
                f"--set-upstream-to={first['repository']['branch']}",
                "same-head",
            ],
            cwd=self.repo,
            check=True,
            capture_output=True,
        )
        tracked = self.builder.snapshot()
        self.assertEqual(
            tracked["repository"]["upstream"], first["repository"]["branch"]
        )
        self.assertEqual(tracked["repository"]["ahead"], 0)
        self.assertEqual(tracked["repository"]["behind"], 0)
        self.assertNotEqual(second["snapshot_id"], tracked["snapshot_id"])
        clean_id = tracked["snapshot_id"]
        unrelated = self.repo / "untracked.bin"
        unrelated.write_bytes(b"\x00" * 1024)
        self.assertNotEqual(clean_id, self.builder.snapshot()["snapshot_id"])
        unrelated.unlink()
        self.assertEqual(clean_id, self.builder.snapshot()["snapshot_id"])

    def test_changed_path_cap_allows_exact_limit_and_warns_only_beyond_it(self) -> None:
        exact = GitResult(
            True,
            0,
            "".join(f"?? file-{index}\0" for index in range(512)),
            "",
        )
        paths, warning = self.builder._status_paths(exact)
        self.assertEqual(len(paths), 512)
        self.assertIsNone(warning)
        over = GitResult(True, 0, exact.stdout + "?? file-513\0", "")
        paths, warning = self.builder._status_paths(over)
        self.assertEqual(len(paths), 512)
        self.assertEqual(warning["code"], "CHANGED_PATHS_TRUNCATED")

    def test_snapshot_hashes_master_plan_bytes_even_when_dirty_status_is_unchanged(self) -> None:
        plan = self.repo / "docs" / "production" / "game-development-master-plan.md"
        plan.write_text(plan.read_text(encoding="utf-8") + "\nfirst content\n", encoding="utf-8")
        first = self.builder.snapshot()["snapshot_id"]
        plan.write_text(plan.read_text(encoding="utf-8").replace("first content", "other content"), encoding="utf-8")
        second = self.builder.snapshot()["snapshot_id"]
        self.assertNotEqual(first, second)

    def test_worktree_hash_never_follows_symlinks_or_aliased_components(self) -> None:
        outside = self.repo.parent / f"{self.repo.name}-outside"
        outside.mkdir()
        self.addCleanup(lambda: __import__("shutil").rmtree(outside, ignore_errors=True))
        first_target = outside / "first.bin"
        second_target = outside / "second.bin"
        first_target.write_bytes(b"external-one")
        second_target.write_bytes(b"external-two")
        link = self.repo / "external-link"
        link.symlink_to(first_target)
        warnings = []
        with patch("tools.project_audit.project_state.run_git_read") as git_read:
            first = self.builder._hash_worktree_path("external-link", warnings)
        git_read.assert_not_called()
        expected = hashlib.sha256(
            b"symlink\0" + os.fsencode(os.readlink(link))
        ).hexdigest()
        self.assertEqual(first, expected)
        first_snapshot = self.builder.snapshot()["snapshot_id"]
        first_target.write_bytes(b"changed external bytes")
        self.assertEqual(
            first, self.builder._hash_worktree_path("external-link", [])
        )
        self.assertEqual(first_snapshot, self.builder.snapshot()["snapshot_id"])
        link.unlink()
        link.symlink_to(second_target)
        self.assertNotEqual(
            first, self.builder._hash_worktree_path("external-link", [])
        )
        self.assertNotEqual(first_snapshot, self.builder.snapshot()["snapshot_id"])
        directory_link = self.repo / "aliased-directory"
        directory_link.symlink_to(outside, target_is_directory=True)
        warnings = []
        with patch("tools.project_audit.project_state.run_git_read") as git_read:
            self.builder._hash_worktree_path("aliased-directory/first.bin", warnings)
        git_read.assert_not_called()
        self.assertIn(
            "WORKTREE_PATH_ALIAS_FORBIDDEN",
            {warning["code"] for warning in warnings},
        )

    def test_worktree_hash_rejects_final_symlink_swap_after_inspection(self) -> None:
        outside = self.repo.parent / f"{self.repo.name}-race-target"
        outside.write_bytes(b"external-secret-bytes")
        self.addCleanup(outside.unlink)
        changed = self.repo / "racy-file.bin"
        changed.write_bytes(b"repository-bytes")
        external_blob = hashlib.sha1(
            b"blob " + str(outside.stat().st_size).encode("ascii") + b"\0" + outside.read_bytes()
        ).hexdigest()
        real_stat = os.stat
        swapped = False

        def swap_after_stat(path, *args, **kwargs):
            nonlocal swapped
            result = real_stat(path, *args, **kwargs)
            if path == "racy-file.bin" and kwargs.get("follow_symlinks") is False:
                changed.unlink()
                changed.symlink_to(outside)
                swapped = True
            return result

        warnings = []
        with patch("tools.project_audit.project_state.os.stat", side_effect=swap_after_stat), patch(
            "tools.project_audit.project_state.run_git_read",
            return_value=GitResult(True, 0, external_blob, ""),
        ) as git_read:
            digest = self.builder._hash_worktree_path("racy-file.bin", warnings)
        self.assertTrue(swapped)
        git_read.assert_not_called()
        self.assertNotEqual(digest, external_blob)
        self.assertIn(
            "WORKTREE_FILE_UNAVAILABLE",
            {warning["code"] for warning in warnings},
        )

    def test_worktree_regular_file_uses_descriptor_git_blob_hash(self) -> None:
        changed = self.repo / "descriptor-hash.bin"
        payload = b"descriptor-bound-content\x00with-binary"
        changed.write_bytes(payload)
        expected = hashlib.sha1(
            b"blob " + str(len(payload)).encode("ascii") + b"\0" + payload
        ).hexdigest()
        warnings = []
        with patch("tools.project_audit.project_state.run_git_read") as git_read:
            digest = self.builder._hash_worktree_path(
                "descriptor-hash.bin", warnings
            )
        self.assertEqual(digest, expected)
        self.assertEqual(warnings, [])
        git_read.assert_not_called()

    def test_worktree_large_sparse_file_is_not_read_and_marks_snapshot_partial(self) -> None:
        changed = self.repo / "large-sparse.bin"
        with changed.open("wb") as handle:
            handle.truncate(1_048_577)
        metadata = changed.stat()
        marker = (
            b"hash-limit\0large-sparse.bin\0"
            + f"{metadata.st_size}:{metadata.st_mtime_ns}:{metadata.st_mode}".encode(
                "ascii"
            )
        )
        warnings = []
        with patch("tools.project_audit.project_state.os.read") as descriptor_read:
            digest = self.builder._hash_worktree_path("large-sparse.bin", warnings)
        descriptor_read.assert_not_called()
        self.assertEqual(digest, hashlib.sha256(marker).hexdigest())
        self.assertIn(
            "WORKTREE_FILE_HASH_LIMIT",
            {warning["code"] for warning in warnings},
        )
        snapshot = self.builder.snapshot()
        self.assertEqual(snapshot["freshness"]["state"], "partial")
        self.assertIn(
            "WORKTREE_FILE_HASH_LIMIT",
            {warning["code"] for warning in snapshot["warnings"]},
        )

    def test_worktree_hash_rejects_intermediate_directory_swap(self) -> None:
        inside = self.repo / "racy-directory"
        inside.mkdir()
        (inside / "payload.bin").write_bytes(b"repository-bytes")
        outside = self.repo.parent / f"{self.repo.name}-race-directory"
        outside.mkdir()
        self.addCleanup(lambda: __import__("shutil").rmtree(outside, ignore_errors=True))
        secret = outside / "payload.bin"
        secret.write_bytes(b"external-secret-bytes")
        external_blob = hashlib.sha1(
            b"blob " + str(secret.stat().st_size).encode("ascii") + b"\0" + secret.read_bytes()
        ).hexdigest()
        parked = self.repo / "parked-racy-directory"
        real_open = os.open
        swapped = False

        def swap_before_open(path, flags, mode=0o777, *, dir_fd=None):
            nonlocal swapped
            if path == "racy-directory" and dir_fd is not None and not swapped:
                inside.rename(parked)
                inside.symlink_to(outside, target_is_directory=True)
                swapped = True
            return real_open(path, flags, mode, dir_fd=dir_fd)

        warnings = []
        with patch("tools.project_audit.project_state.os.open", side_effect=swap_before_open), patch(
            "tools.project_audit.project_state.run_git_read",
            return_value=GitResult(True, 0, external_blob, ""),
        ) as git_read:
            digest = self.builder._hash_worktree_path(
                "racy-directory/payload.bin", warnings
            )
        self.assertTrue(swapped)
        git_read.assert_not_called()
        self.assertNotEqual(digest, external_blob)
        self.assertIn(
            "WORKTREE_PATH_ALIAS_FORBIDDEN",
            {warning["code"] for warning in warnings},
        )

    def test_snapshot_retries_a_torn_resource_capture(self) -> None:
        path = self.repo / "docs" / "production" / "dependency-register.csv"

        class RacingStore(ResourceStore):
            changed = False

            def read_with_revision(inner_self, kind):
                result = super(RacingStore, inner_self).read_with_revision(kind)
                if kind == "work" and not inner_self.changed:
                    inner_self.changed = True
                    with path.open("a", encoding="utf-8") as handle:
                        handle.write("M0W3-09,Raced update,Berkay,QA,none,none,M0,1.0,planned,Cut\n")
                return result

        paths = RepositoryPaths(self.repo)
        registry = default_authority_registry()
        builder = ProjectStateBuilder(paths, registry, RacingStore(paths, registry))
        snapshot = builder.snapshot()
        self.assertIn("M0W3-09", {item["work_id"] for item in snapshot["resources"]["work"]})
        revision = next(item for item in snapshot["revisions"] if item["kind"] == "work")
        self.assertEqual(revision["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())

    def test_meeting_brief_orders_attention_by_actionability(self) -> None:
        brief = self.builder.meeting_brief()
        self.assertEqual(brief["attention"][0]["kind"], "blocker")
        self.assertIn("owner", brief["focus"])
        self.assertIn("verification", brief["health"])

    def test_meeting_brief_uses_bounded_verification_provider_states(self) -> None:
        for state in ("passed/fresh", "passed/stale", "failed", "running", "not_run"):
            with self.subTest(state=state):
                self.builder.set_verification_provider(lambda state=state: state)
                self.assertEqual(self.builder.meeting_brief()["health"]["verification"], state)
        self.builder.set_verification_provider(lambda: "unexpected")
        self.assertEqual(self.builder.meeting_brief()["health"]["verification"], "not_run")
        self.builder.set_verification_provider(lambda: (_ for _ in ()).throw(RuntimeError("offline")))
        self.assertEqual(self.builder.meeting_brief()["health"]["verification"], "not_run")

    def test_attention_is_signal_only_and_partial_freshness_propagates(self) -> None:
        command_center = self.repo / "docs" / "production" / "project-command-center.json"
        payload = json.loads(command_center.read_text(encoding="utf-8"))
        payload["actions"].append(
            {
                "action_id": "ACTION-002",
                "title": "Future ordinary action",
                "status": "open",
                "owner": "Berkay",
                "due_date": (date.today() + timedelta(days=10)).isoformat(),
                "work_ids": [],
                "decision_ids": [],
            }
        )
        command_center.write_text(json.dumps(payload), encoding="utf-8")
        decisions = self.repo / "docs" / "production" / "decision-log.csv"
        with decisions.open("a", encoding="utf-8") as handle:
            handle.write("DEC-002,pending,product,Pending choice,Choose,[P],Berkay,QA,docs/plan.md,,\n")
        (self.repo / "docs" / "production" / "scope-register.csv").unlink()
        brief = self.builder.meeting_brief()
        kinds = {item["kind"] for item in brief["attention"]}
        ids = {item["id"] for item in brief["attention"]}
        self.assertIn("overdue_action", kinds)
        self.assertIn("pending_decision", kinds)
        self.assertNotIn("stale_verification", kinds)
        self.assertNotIn("ACTION-002", ids)
        self.assertEqual(brief["freshness"]["state"], "partial")
        self.assertTrue(brief["freshness"]["stale"])
        self.assertTrue(brief["warnings"])
        self.assertEqual(brief["health"]["verification"], "not_run")

    def test_project_map_connects_registered_work_to_authority_source_and_evidence(self) -> None:
        graph = self.builder.project_map()
        edge_types = {edge["type"] for edge in graph["edges"]}
        self.assertTrue(
            {"depends_on", "authorized_by", "implemented_in", "verified_by"}.issubset(
                edge_types
            )
        )
        self.assertEqual(
            len(graph["edges"]),
            len({(edge["source"], edge["target"], edge["type"]) for edge in graph["edges"]}),
        )
        self.assertEqual(
            len(graph["nodes"]),
            len({(node["kind"], node["id"]) for node in graph["nodes"]}),
        )
        self.assertLessEqual(len(graph["nodes"]), 1000)
        self.assertLessEqual(len(graph["edges"]), 3000)
        implemented = [edge for edge in graph["edges"] if edge["type"] == "implemented_in"]
        self.assertTrue(implemented)
        self.assertTrue(all(edge["source"].startswith("work:") for edge in implemented))
        self.assertTrue(all(edge["target"].startswith("file:") for edge in implemented))
        self.assertIn("evidenced_by", edge_types)
        self.assertIn("documented_in", edge_types)
        self.assertTrue(any(node["kind"] == "test" for node in graph["nodes"]))
        self.assertFalse(
            any(
                edge["type"] == "authorized_by"
                and edge["source"] == edge["target"]
                for edge in graph["edges"]
            )
        )

    def test_project_map_caps_never_leave_dangling_edges_and_report_truncation(self) -> None:
        with patch("tools.project_audit.project_state.MAX_GRAPH_NODES", 6), patch(
            "tools.project_audit.project_state.MAX_GRAPH_EDGES", 2
        ):
            graph = self.builder.project_map()
        node_ids = {node["id"] for node in graph["nodes"]}
        self.assertTrue(all(edge["source"] in node_ids and edge["target"] in node_ids for edge in graph["edges"]))
        self.assertTrue(graph["truncation"]["nodes"] or graph["truncation"]["edges"])
        self.assertIn("PROJECT_MAP_TRUNCATED", {warning["code"] for warning in graph["warnings"]})

    def test_project_map_rejects_every_incompatible_relation_family(self) -> None:
        baseline = self.builder.project_map()
        register = self.repo / "docs" / "production" / "project-link-register.csv"
        with register.open("a", encoding="utf-8") as handle:
            handle.write(
                "BAD-DEPENDS,work,M0W3-01,decisions,DEC-001,depends_on\n"
                "BAD-AUTH,decisions,DEC-001,file,docs/plan.md,authorized_by\n"
                "BAD-IMPL,decisions,DEC-001,file,docs/production/dependency-register.csv,implemented_in\n"
                "BAD-VERIFY,work,M0W3-01,evidence,docs/plan.md,verified_by\n"
                "BAD-EVIDENCE,work,M0W3-01,file,docs/plan.md,evidenced_by\n"
                "BAD-DOCUMENT,work,M0W3-01,file,docs/plan.md,documented_in\n"
                "BAD-SOURCE,work,M0W3-01,file,docs/plan.md,sourced_from\n"
            )
        graph = self.builder.project_map()
        self.assertEqual(graph["edges"], baseline["edges"])
        incompatible = [
            warning
            for warning in graph["warnings"]
            if warning["code"] == "PROJECT_LINK_RELATION_INCOMPATIBLE"
        ]
        self.assertEqual(len(incompatible), 7)

    def test_search_matches_registered_ids_headings_paths_and_text(self) -> None:
        self.assertIn("stable_id", {item["match_kind"] for item in self.builder.search("M0W3-01")})
        self.assertIn("heading", {item["match_kind"] for item in self.builder.search("Command center")})
        self.assertIn("path", {item["match_kind"] for item in self.builder.search("dependency-register")})
        self.assertIn("text", {item["match_kind"] for item in self.builder.search("Berkay")})
        self.assertIn("master-plan", {item["type"] for item in self.builder.search("Current and Next M0")})
        (self.repo / "docs" / "secret.md").write_text("PRIVATE-NEEDLE", encoding="utf-8")
        self.assertEqual(self.builder.search("PRIVATE-NEEDLE"), [])

    def test_search_is_bounded_and_rejects_unbounded_input(self) -> None:
        for index in range(120):
            self.append_dependency_row(f"M0W3-{index + 10:03d}")
        self.assertLessEqual(len(self.builder.search("planned")), 100)
        with self.assertRaisesRegex(ProjectStateError, "SEARCH_QUERY_TOO_LONG"):
            self.builder.search("x" * 257)

    def test_partial_search_remains_usable_and_reports_same_snapshot(self) -> None:
        (self.repo / "docs" / "production" / "scope-register.csv").unlink()
        captured, results = self.builder.search_with_state("M0W3-01")
        self.assertTrue(results)
        self.assertEqual(captured.freshness["state"], "partial")
        self.assertTrue(captured.warnings)
        self.assertRegex(captured.snapshot_id, r"^[0-9a-f]{24}$")

    def test_capabilities_expose_bounded_read_and_controlled_command_planes(self) -> None:
        capabilities = self.builder.capabilities()
        self.assertFalse(capabilities["read_only"])
        self.assertEqual(
            capabilities["commands"]["implemented"],
            ["decision.append", "work.transition"],
        )
        self.assertEqual(capabilities["commands"]["ttl_seconds"], 300)
        self.assertEqual(
            capabilities["commands"]["routes"],
            [
                "/api/commands/prepare",
                "/api/commands/{id}/apply",
                "/api/commands/{id}/cancel",
                "/api/commands/{id}/restore",
            ],
        )
        self.assertEqual(capabilities["search"]["max_query_length"], 256)
        self.assertEqual(capabilities["search"]["max_results"], 100)
        self.assertEqual(
            capabilities["routes"],
            [
                "/api/capabilities",
                "/api/snapshot",
                "/api/meeting-brief",
                "/api/project-map",
                "/api/search",
            ],
        )


if __name__ == "__main__":
    import unittest

    unittest.main()
