from __future__ import annotations

import json
import subprocess

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.authority import default_authority_registry
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.project_state import ProjectStateBuilder, ProjectStateError
from tools.project_audit.resource_store import ResourceStore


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
        (self.repo / "docs" / "plan.md").write_text("# changed worktree\n", encoding="utf-8")
        self.assertNotEqual(second, self.builder.snapshot()["snapshot_id"])

    def test_meeting_brief_orders_attention_by_actionability(self) -> None:
        brief = self.builder.meeting_brief()
        self.assertEqual(brief["attention"][0]["kind"], "blocker")
        self.assertIn("owner", brief["focus"])
        self.assertIn("verification", brief["health"])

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

    def test_search_matches_registered_ids_headings_paths_and_text(self) -> None:
        self.assertIn("stable_id", {item["match_kind"] for item in self.builder.search("M0W3-01")})
        self.assertIn("heading", {item["match_kind"] for item in self.builder.search("Command center")})
        self.assertIn("path", {item["match_kind"] for item in self.builder.search("dependency-register")})
        self.assertIn("text", {item["match_kind"] for item in self.builder.search("Berkay")})
        (self.repo / "docs" / "secret.md").write_text("PRIVATE-NEEDLE", encoding="utf-8")
        self.assertEqual(self.builder.search("PRIVATE-NEEDLE"), [])

    def test_search_is_bounded_and_rejects_unbounded_input(self) -> None:
        for index in range(120):
            self.append_dependency_row(f"M0W3-{index + 10:03d}")
        self.assertLessEqual(len(self.builder.search("planned")), 100)
        with self.assertRaisesRegex(ProjectStateError, "SEARCH_QUERY_TOO_LONG"):
            self.builder.search("x" * 257)

    def test_capabilities_are_explicitly_read_only_and_bounded(self) -> None:
        capabilities = self.builder.capabilities()
        self.assertTrue(capabilities["read_only"])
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
