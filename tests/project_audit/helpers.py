from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class StagedFsyncOS:
    def __init__(self, fail_calls: set[int]):
        self.fail_calls = fail_calls
        self.calls = 0

    def __getattr__(self, name: str):
        return getattr(os, name)

    def fsync(self, descriptor: int) -> None:
        self.calls += 1
        if self.calls in self.fail_calls:
            raise OSError(f"injected fsync failure {self.calls}")
        os.fsync(descriptor)


class StagedCloseOS:
    def __init__(
        self,
        fail_calls: set[int],
        *,
        fail_fsync_calls: set[int] | None = None,
    ):
        self.fail_calls = fail_calls
        self.fail_fsync_calls = fail_fsync_calls or set()
        self.calls = 0
        self.fsync_calls = 0

    def __getattr__(self, name: str):
        return getattr(os, name)

    def close(self, descriptor: int) -> None:
        self.calls += 1
        os.close(descriptor)
        if self.calls in self.fail_calls:
            raise OSError(f"injected close failure {self.calls}")

    def fsync(self, descriptor: int) -> None:
        self.fsync_calls += 1
        if self.fsync_calls in self.fail_fsync_calls:
            raise OSError(f"injected fsync failure {self.fsync_calls}")
        os.fsync(descriptor)


class TemporaryRepositoryTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._temporary_directory = tempfile.TemporaryDirectory()
        self.repo = Path(self._temporary_directory.name)
        (self.repo / "docs").mkdir()
        (self.repo / "prototypes" / "combat" / "fixtures").mkdir(parents=True)
        (self.repo / "tests").mkdir()
        (self.repo / "docs" / "plan.md").write_text(
            "# Plan\n\n- [x] Closed\n- [ ] Open\n\n## Gate\nEvidence.\n",
            encoding="utf-8",
        )
        (self.repo / "docs" / "records.csv").write_text(
            'id,title,state\nDEC-001,"Shares, votes",accepted\n', encoding="utf-8"
        )
        (self.repo / "prototypes" / "combat" / "fixtures" / "001.json").write_text(
            '{"id":"fixture.001","purpose":"capture"}\n', encoding="utf-8"
        )
        (self.repo / "tests" / "test_sample.py").write_text(
            "import unittest\nclass Sample(unittest.TestCase):\n    def test_one(self): pass\n",
            encoding="utf-8",
        )
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        subprocess.run(["git", "config", "user.email", "audit@example.test"], cwd=self.repo, check=True)
        subprocess.run(["git", "config", "user.name", "Audit Test"], cwd=self.repo, check=True)
        subprocess.run(["git", "add", "."], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], cwd=self.repo, check=True)

    def tearDown(self) -> None:
        self._temporary_directory.cleanup()
