from __future__ import annotations

from pathlib import Path
import subprocess
import time
from unittest.mock import patch

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.sources import (
    GitResult,
    SourceReadError,
    list_repository_files,
    read_csv_records,
    read_json,
    read_markdown,
    run_git_read,
)


class SourceAdapterTests(TemporaryRepositoryTestCase):
    def test_reads_quoted_csv_and_json(self) -> None:
        records = read_csv_records(self.repo / "docs" / "records.csv")
        self.assertEqual(records[0]["title"], "Shares, votes")
        payload = read_json(self.repo / "prototypes" / "combat" / "fixtures" / "001.json")
        self.assertEqual(payload["id"], "fixture.001")

    def test_malformed_json_names_source(self) -> None:
        broken = self.repo / "prototypes" / "broken.json"
        broken.write_text("{", encoding="utf-8")
        with self.assertRaisesRegex(SourceReadError, "prototypes/broken.json|broken.json"):
            read_json(broken, root=self.repo)

    def test_extracts_markdown_headings_and_checklists(self) -> None:
        document = read_markdown(self.repo / "docs" / "plan.md")
        self.assertEqual([heading.title for heading in document.headings], ["Plan", "Gate"])
        self.assertEqual([item.checked for item in document.checklist], [True, False])

    def test_lists_files_stably_with_relative_posix_paths(self) -> None:
        files = list_repository_files(RepositoryPaths(self.repo))
        paths = [record.path for record in files]
        self.assertEqual(paths, sorted(paths))
        self.assertIn("docs/plan.md", paths)
        self.assertTrue(all(not Path(path).is_absolute() for path in paths))

    def test_git_read_succeeds_and_failure_is_degraded(self) -> None:
        result = run_git_read(RepositoryPaths(self.repo), ["status", "--porcelain"])
        self.assertTrue(result.available)
        self.assertEqual(result.returncode, 0)
        failed = run_git_read(RepositoryPaths(self.repo), ["not-a-real-subcommand"])
        self.assertTrue(failed.available)
        self.assertNotEqual(failed.returncode, 0)

    def test_git_read_caps_output_before_exposing_it(self) -> None:
        result = run_git_read(
            RepositoryPaths(self.repo), ["ls-files"], max_bytes=8
        )
        self.assertLessEqual(len(result.stdout.encode("utf-8")), 128)
        self.assertTrue(result.truncated)

    def test_git_read_exact_limit_is_not_truncated(self) -> None:
        subprocess.run(
            ["git", "config", "alias.exact", "!printf 12345678"],
            cwd=self.repo,
            check=True,
        )
        result = run_git_read(
            RepositoryPaths(self.repo), ["exact"], max_bytes=8
        )
        self.assertEqual(result.stdout, "12345678")
        self.assertFalse(result.truncated)

    def test_git_read_terminates_a_noisy_process_at_the_combined_cap(self) -> None:
        subprocess.run(
            ["git", "config", "alias.noisy", "!yes noisy-output"],
            cwd=self.repo,
            check=True,
        )
        started = time.monotonic()
        result = run_git_read(
            RepositoryPaths(self.repo), ["noisy"], max_bytes=4096, timeout=5
        )
        self.assertTrue(result.truncated)
        self.assertLessEqual(
            len(result.stdout.encode("utf-8")) + len(result.stderr.encode("utf-8")),
            4096,
        )
        self.assertLess(time.monotonic() - started, 2)

    def test_legacy_parsers_reject_sources_before_unbounded_decode_or_parse(self) -> None:
        huge_markdown = self.repo / "docs" / "too-large.md"
        huge_markdown.write_bytes(b"x" * 1_048_577)
        with self.assertRaisesRegex(SourceReadError, "MARKDOWN_TOO_LARGE"):
            read_markdown(huge_markdown, root=self.repo)
        huge_json = self.repo / "docs" / "too-large.json"
        huge_json.write_bytes(b'"' + b"x" * 1_048_576 + b'"')
        with self.assertRaisesRegex(SourceReadError, "JSON_TOO_LARGE"):
            read_json(huge_json, root=self.repo)
        huge_csv = self.repo / "docs" / "too-large.csv"
        huge_csv.write_bytes(b"id,value\n1," + b"x" * 1_048_576 + b"\n")
        with self.assertRaisesRegex(SourceReadError, "CSV_TOO_LARGE"):
            read_csv_records(huge_csv, root=self.repo)

    def test_repository_file_fallback_is_bounded_and_does_not_follow_symlink_dirs(self) -> None:
        outside = self.repo.parent / f"{self.repo.name}-outside-tree"
        outside.mkdir()
        self.addCleanup(lambda: __import__("shutil").rmtree(outside, ignore_errors=True))
        (outside / "secret.txt").write_text("secret", encoding="utf-8")
        (self.repo / "linked-tree").symlink_to(outside, target_is_directory=True)
        warnings = []
        unavailable = GitResult(False, 127, "", "unavailable")
        with patch("tools.project_audit.sources.run_git_read", return_value=unavailable), patch(
            "tools.project_audit.sources.MAX_REPOSITORY_FILES", 2
        ):
            files = list_repository_files(
                RepositoryPaths(self.repo), warnings=warnings
            )
        self.assertLessEqual(len(files), 2)
        self.assertFalse(any("secret.txt" in item.path for item in files))
        codes = {warning["code"] for warning in warnings}
        self.assertIn("REPOSITORY_FILE_LIST_FALLBACK", codes)
        self.assertIn("REPOSITORY_FILE_LIMIT_REACHED", codes)

    def test_repository_fallback_stops_consuming_a_large_directory_at_budget(self) -> None:
        consumed = 0

        class FakeEntry:
            def __init__(self, index: int):
                self.name = f"file-{index:05d}.txt"

            def is_dir(self, *, follow_symlinks: bool = True) -> bool:
                return False

            def is_file(self, *, follow_symlinks: bool = True) -> bool:
                return True

        class CountingScandir:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def __iter__(self):
                return self

            def __next__(self):
                nonlocal consumed
                if consumed >= 10_000:
                    raise StopIteration
                consumed += 1
                return FakeEntry(consumed)

        warnings = []
        unavailable = GitResult(False, 127, "", "unavailable")
        with patch("tools.project_audit.sources.run_git_read", return_value=unavailable), patch(
            "tools.project_audit.sources.MAX_REPOSITORY_FILES", 3
        ), patch("tools.project_audit.sources.os.scandir", return_value=CountingScandir()):
            list_repository_files(RepositoryPaths(self.repo), warnings=warnings)
        self.assertLessEqual(consumed, 4)
        self.assertIn(
            "REPOSITORY_FILE_LIMIT_REACHED",
            {warning["code"] for warning in warnings},
        )
