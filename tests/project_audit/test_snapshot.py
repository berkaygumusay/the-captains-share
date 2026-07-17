from __future__ import annotations

import json
import subprocess
from pathlib import Path
from unittest.mock import patch

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.snapshot import PREVIEW_LIMIT, ProjectSnapshotBuilder, SnapshotRequestError
from tools.project_audit.sources import read_markdown
from tools.project_audit.sources import GitResult


class ProjectSnapshotTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        production = self.repo / "docs" / "production"
        production.mkdir()
        (production / "game-development-master-plan.md").write_text(
            "# Master Plan\n\n## 14. Current and Next M0 Work Packages\n\n"
            "### Track A — Game Contracts\n\n"
            "1. **Complete — Week 1:** Combat skeleton.\n"
            "2. **Complete — Week 2:** Economy and politics.\n"
            "3. **Incomplete — later M0:** Article categories/conflict matrix.\n\n"
            "### Track B — Technical ADR\n",
            encoding="utf-8",
        )
        (production / "decision-log.csv").write_text(
            "decision_id,status,area,summary\nDEC-001,accepted,product,Locked scope\n",
            encoding="utf-8",
        )
        (production / "dependency-register.csv").write_text(
            "work_id,deliverable,status\nM0W1-01,Combat,complete\n",
            encoding="utf-8",
        )
        (production / "scope-register.csv").write_text(
            "scope_id,decision,summary\nSCOPE-001,keep,One flagship\n", encoding="utf-8"
        )
        research = self.repo / "docs" / "research"
        research.mkdir()
        (research / "research-register.csv").write_text(
            "research_id,question,status\nRES-001,What works?,accepted\n", encoding="utf-8"
        )
        (self.repo / "docs" / "huge.md").write_text("x" * 300_000, encoding="utf-8")
        self._commit_changes()

    def _commit_changes(self) -> None:
        import subprocess

        subprocess.run(["git", "add", "."], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "-qm", "production sources"], cwd=self.repo, check=True)

    def test_overview_uses_explicit_sources_and_links_evidence(self) -> None:
        import subprocess

        payload = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).overview()
        expected_branch = subprocess.run(
            ["git", "branch", "--show-current"], cwd=self.repo, check=True, capture_output=True, text=True
        ).stdout.strip()
        self.assertEqual(payload["repository"]["branch"], expected_branch)
        self.assertGreater(payload["counts"]["tracked_files"], 0)
        self.assertEqual([item["state"] for item in payload["passage"]], ["complete", "complete", "incomplete"])
        self.assertEqual(payload["next_work"]["label"], "Article categories/conflict matrix.")
        self.assertTrue(payload["passage"][0]["evidence"]["path"])
        self.assertNotIn("percent_complete", json.dumps(payload))

    def test_counts_fixture_files_and_test_definitions_without_running_them(self) -> None:
        payload = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).overview()
        self.assertEqual(payload["counts"]["fixtures"], 1)
        self.assertEqual(payload["counts"]["test_definitions"], 1)

    def test_overview_bounds_test_source_reads_before_ast_parse(self) -> None:
        huge = self.repo / "tests" / "test_huge.py"
        huge.write_bytes(b"#" + b"x" * 1_048_576)
        self._commit_changes()
        payload = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).overview()
        self.assertIn(
            "TEST_SOURCE_TOO_LARGE",
            {warning["code"] for warning in payload["warnings"]},
        )

    def test_file_listing_fallback_limit_is_reported_by_legacy_projections(self) -> None:
        result = GitResult(True, 0, "docs/plan.md\0", "", True)
        with patch("tools.project_audit.sources.run_git_read", return_value=result), patch(
            "tools.project_audit.sources.MAX_REPOSITORY_FILES", 2
        ):
            builder = ProjectSnapshotBuilder(RepositoryPaths(self.repo))
            overview = builder.overview()
            files = builder.files()
            fixtures = builder.fixtures()
        for payload in (overview, files, fixtures):
            self.assertIn(
                "GIT_FILE_LIST_TRUNCATED",
                {warning["code"] for warning in payload["warnings"]},
            )

    def test_record_kinds_are_closed(self) -> None:
        builder = ProjectSnapshotBuilder(RepositoryPaths(self.repo))
        self.assertEqual(builder.records("decisions")["data"][0]["decision_id"], "DEC-001")
        with self.assertRaisesRegex(SnapshotRequestError, "RECORD_KIND_NOT_ALLOWED"):
            builder.records("secrets")

    def test_file_search_preview_and_truncation(self) -> None:
        builder = ProjectSnapshotBuilder(RepositoryPaths(self.repo))
        results = builder.files("PLAN")["data"]
        self.assertIn("docs/plan.md", [record["path"] for record in results])
        detail = builder.file_detail("docs/huge.md")
        self.assertTrue(detail["data"]["truncated"])
        self.assertLessEqual(len(detail["data"]["text"].encode("utf-8")), 131072)

    def test_file_detail_heading_parser_matches_shared_markdown_parser(self) -> None:
        path = self.repo / "docs" / "heading-parity.md"
        path.write_text(
            "# Visible\n\n```markdown\n## Fenced by existing contract\n```\n\n### Final\n",
            encoding="utf-8",
        )
        expected = [heading.__dict__ for heading in read_markdown(path, root=self.repo).headings]
        detail = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).file_detail("docs/heading-parity.md")
        self.assertEqual(detail["data"]["headings"], expected)

    def test_file_detail_ignores_heading_cut_off_by_preview_limit(self) -> None:
        path = self.repo / "docs" / "partial-heading.md"
        path.write_bytes(b"x" * (PREVIEW_LIMIT - 4) + b"\n# Partial heading\n")
        detail = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).file_detail("docs/partial-heading.md")
        self.assertTrue(detail["data"]["truncated"])
        self.assertEqual(detail["data"]["headings"], [])

    def test_fixtures_preserve_raw_payload_and_summary(self) -> None:
        fixtures = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).fixtures()["data"]
        self.assertEqual(fixtures[0]["id"], "fixture.001")
        self.assertEqual(fixtures[0]["raw"]["purpose"], "capture")

    def test_fixture_symlink_escape_is_rejected(self) -> None:
        outside = self.repo.parent / f"{self.repo.name}-outside.json"
        self.addCleanup(outside.unlink, missing_ok=True)
        outside.write_text('{"id":"outside"}', encoding="utf-8")
        existing = self.repo / "prototypes" / "combat" / "fixtures" / "001.json"
        existing.unlink()
        link = self.repo / "prototypes" / "combat" / "fixtures" / "escape.json"
        link.symlink_to(outside)
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        payload = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).fixtures()
        self.assertEqual(payload["data"], [])
        self.assertEqual(payload["warnings"][0]["code"], "PATH_OUTSIDE_REPOSITORY")

    def test_git_log_limit_is_bounded_and_diff_path_is_validated(self) -> None:
        builder = ProjectSnapshotBuilder(RepositoryPaths(self.repo))
        self.assertLessEqual(len(builder.git_log(500)["data"]), 100)
        with self.assertRaises(Exception):
            builder.git_diff("../outside.md")

    def test_legacy_git_views_report_truncated_output(self) -> None:
        builder = ProjectSnapshotBuilder(RepositoryPaths(self.repo))
        truncated = GitResult(True, 0, "partial", "", truncated=True)
        with patch("tools.project_audit.snapshot.run_git_read", return_value=truncated):
            status = builder.git_status()
            log = builder.git_log()
            diff = builder.git_diff()
        for payload in (status, log, diff):
            self.assertIn(
                "GIT_OUTPUT_TRUNCATED",
                {warning["code"] for warning in payload["warnings"]},
            )
        self.assertTrue(status["data"]["truncated"])
        self.assertTrue(diff["data"]["truncated"])


class RealRepositorySnapshotTests(TemporaryRepositoryTestCase):
    def test_real_repository_snapshot_is_serializable_and_evidenced(self) -> None:
        real_root = Path(__file__).resolve().parents[2]
        payload = ProjectSnapshotBuilder(RepositoryPaths(real_root)).overview()
        json.dumps(payload)
        self.assertGreaterEqual(payload["counts"]["tracked_files"], 63)
        self.assertTrue(all(item.get("evidence") for item in payload["passage"]))
        self.assertEqual(payload["next_work"]["label"], "Article categories/conflict matrix.")
