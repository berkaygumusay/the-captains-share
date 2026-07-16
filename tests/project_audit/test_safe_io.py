from __future__ import annotations

import os
from pathlib import Path

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.safe_io import AtomicWriteError, atomic_replace_many, read_limited_bytes


class FailOnTarget:
    def __init__(self, target: Path):
        self.target = target

    def __call__(self, source: Path, target: Path) -> None:
        if target == self.target:
            raise OSError("replace failed")
        os.replace(source, target)


class SafeIoTests(TemporaryRepositoryTestCase):
    def test_read_limited_bytes_never_buffers_past_limit(self) -> None:
        path = self.repo / "docs" / "large.md"
        path.write_bytes(b"x" * 4096)
        result = read_limited_bytes(path, 128)
        self.assertEqual(len(result.data), 128)
        self.assertTrue(result.truncated)
        self.assertEqual(result.total_size, 4096)

    def test_atomic_replace_many_rolls_back_when_second_replace_fails(self) -> None:
        first = self.repo / "docs" / "one.md"
        second = self.repo / "docs" / "two.md"
        first.write_text("one", encoding="utf-8")
        second.write_text("two", encoding="utf-8")
        with self.assertRaises(AtomicWriteError):
            atomic_replace_many(
                {first: b"ONE", second: b"TWO"},
                replacer=FailOnTarget(second),
            )
        self.assertEqual(first.read_text(encoding="utf-8"), "one")
        self.assertEqual(second.read_text(encoding="utf-8"), "two")
