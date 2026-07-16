from __future__ import annotations

import os
from pathlib import Path

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.paths import PathAccessError, RepositoryPaths


class RepositoryPathsTests(TemporaryRepositoryTestCase):
    def test_accepts_text_file_below_root(self) -> None:
        paths = RepositoryPaths(self.repo)
        self.assertEqual(paths.resolve_text_path("docs/plan.md"), (self.repo / "docs" / "plan.md").resolve())

    def test_rejects_traversal_absolute_binary_and_null_byte(self) -> None:
        (self.repo / "asset.png").write_bytes(b"png")
        paths = RepositoryPaths(self.repo)
        for value in ("../secret", "/etc/passwd", "asset.png", "docs/plan.md\x00"):
            with self.subTest(value=value), self.assertRaises(PathAccessError):
                paths.resolve_text_path(value)

    def test_rejects_symlink_escape(self) -> None:
        outside = Path(self._temporary_directory.name).parent / "outside-audit-secret.md"
        outside.write_text("secret", encoding="utf-8")
        try:
            os.symlink(outside, self.repo / "docs" / "escape.md")
            with self.assertRaisesRegex(PathAccessError, "PATH_OUTSIDE_REPOSITORY"):
                RepositoryPaths(self.repo).resolve_text_path("docs/escape.md")
        finally:
            outside.unlink(missing_ok=True)
