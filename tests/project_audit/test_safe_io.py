from __future__ import annotations

import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.safe_io import AtomicWriteError, atomic_replace_many, read_exact_regular_bytes, read_limited_bytes


class FailOnTarget:
    def __init__(self, target: Path):
        self.target = target

    def __call__(self, source: Path, target: Path) -> None:
        if target == self.target:
            raise OSError("replace failed")
        os.replace(source, target)


class SafeIoTests(TemporaryRepositoryTestCase):
    def test_read_limited_bytes_rejects_invalid_limit(self) -> None:
        path = self.repo / "docs" / "small.md"
        path.write_bytes(b"small")
        for limit in (0, -1):
            with self.subTest(limit=limit), self.assertRaisesRegex(ValueError, "READ_LIMIT_INVALID"):
                read_limited_bytes(path, limit)

    def test_read_limited_bytes_exact_limit_is_not_truncated(self) -> None:
        path = self.repo / "docs" / "exact.md"
        path.write_bytes(b"exact")
        result = read_limited_bytes(path, 5)
        self.assertEqual(result.data, b"exact")
        self.assertEqual(result.total_size, 5)
        self.assertFalse(result.truncated)

    def test_read_limited_bytes_short_file_is_not_truncated(self) -> None:
        path = self.repo / "docs" / "short.md"
        path.write_bytes(b"short")
        result = read_limited_bytes(path, 128)
        self.assertEqual(result.data, b"short")
        self.assertEqual(result.total_size, 5)
        self.assertFalse(result.truncated)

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

    def test_validator_failure_rolls_back_replacements_and_preserves_modes(self) -> None:
        first = self.repo / "docs" / "one.md"
        second = self.repo / "docs" / "two.md"
        first.write_bytes(b"one")
        second.write_bytes(b"two")
        first.chmod(0o640)
        second.chmod(0o600)

        with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_REPLACE_FAILED"):
            atomic_replace_many(
                {first: b"ONE", second: b"TWO"},
                validator=lambda: (_ for _ in ()).throw(ValueError("invalid")),
            )

        self.assertEqual(first.read_bytes(), b"one")
        self.assertEqual(second.read_bytes(), b"two")
        self.assertEqual(first.stat().st_mode & 0o777, 0o640)
        self.assertEqual(second.stat().st_mode & 0o777, 0o600)

    def test_precondition_runs_after_staging_and_before_any_replacement(self) -> None:
        first = self.repo / "docs" / "one.md"
        second = self.repo / "docs" / "two.md"
        first.write_bytes(b"one")
        second.write_bytes(b"two")

        with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_REPLACE_FAILED"):
            atomic_replace_many(
                {first: b"ONE", second: b"TWO"},
                precondition=lambda: (_ for _ in ()).throw(ValueError("stale")),
            )

        self.assertEqual(first.read_bytes(), b"one")
        self.assertEqual(second.read_bytes(), b"two")

    def test_exact_regular_read_rejects_symlink_and_size_before_buffering(self) -> None:
        target = self.repo / "docs" / "target.md"
        alias = self.repo / "docs" / "alias.md"
        target.write_bytes(b"target")
        alias.symlink_to(target)
        with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_TARGET_INVALID"):
            read_exact_regular_bytes(alias, 1024)

        large = self.repo / "docs" / "large.md"
        large.write_bytes(b"x" * 1024)
        with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_TARGET_TOO_LARGE"):
            read_exact_regular_bytes(large, 16)

    def test_atomic_original_limit_rejects_huge_target_without_replacing(self) -> None:
        path = self.repo / "docs" / "large.md"
        original = b"x" * 1024
        path.write_bytes(original)
        with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_REPLACE_FAILED") as raised:
            atomic_replace_many({path: b"replacement"}, max_original_bytes=16)
        self.assertEqual(str(raised.exception.__cause__), "ATOMIC_TARGET_TOO_LARGE")
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(list(path.parent.glob(f".{path.name}.*")), [])

    def test_atomic_replace_many_replaces_every_file_and_cleans_stages(self) -> None:
        first = self.repo / "docs" / "one.md"
        second = self.repo / "docs" / "two.md"
        first.write_text("one", encoding="utf-8")
        second.write_text("two", encoding="utf-8")
        result = atomic_replace_many({second: b"TWO", first: b"ONE"})
        self.assertEqual(result.replaced, (first, second))
        self.assertFalse(result.rolled_back)
        self.assertFalse(result.cleanup_failed)
        self.assertEqual(first.read_bytes(), b"ONE")
        self.assertEqual(second.read_bytes(), b"TWO")
        self.assertEqual(list((self.repo / "docs").glob(".one.md.*")), [])
        self.assertEqual(list((self.repo / "docs").glob(".two.md.*")), [])

    def test_atomic_replace_many_accepts_empty_change_set(self) -> None:
        result = atomic_replace_many({})
        self.assertEqual(result.replaced, ())
        self.assertFalse(result.rolled_back)
        self.assertFalse(result.cleanup_failed)

    def test_atomic_replace_many_cleans_first_stage_when_second_staging_fails(self) -> None:
        first = self.repo / "docs" / "one.md"
        second = self.repo / "docs" / "two.md"
        first.write_text("one", encoding="utf-8")
        second.write_text("two", encoding="utf-8")
        real_mkstemp = tempfile.mkstemp
        calls = 0

        def fail_second_stage(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("stage failed")
            return real_mkstemp(*args, **kwargs)

        with patch("tools.project_audit.safe_io.tempfile.mkstemp", side_effect=fail_second_stage):
            with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_REPLACE_FAILED"):
                atomic_replace_many({first: b"ONE", second: b"TWO"})
        self.assertEqual(first.read_text(encoding="utf-8"), "one")
        self.assertEqual(second.read_text(encoding="utf-8"), "two")
        self.assertEqual(list((self.repo / "docs").glob(".one.md.*")), [])

    def test_atomic_replace_many_cleans_stage_when_fsync_fails_after_creation(self) -> None:
        path = self.repo / "docs" / "one.md"
        path.write_text("one", encoding="utf-8")
        with patch("tools.project_audit.safe_io.os.fsync", side_effect=OSError("fsync failed")):
            with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_REPLACE_FAILED") as raised:
                atomic_replace_many({path: b"ONE"})
        self.assertEqual(path.read_text(encoding="utf-8"), "one")
        self.assertEqual(raised.exception.code, "ATOMIC_REPLACE_FAILED")
        self.assertEqual(raised.exception.cleanup_failures, ())
        self.assertFalse(raised.exception.cleanup_failed)
        self.assertEqual(str(raised.exception.__cause__), "fsync failed")
        self.assertEqual(list((self.repo / "docs").glob(".one.md.*")), [])

    def test_atomic_replace_many_reports_rollback_failure_without_stopping_cleanup(self) -> None:
        first = self.repo / "docs" / "one.md"
        second = self.repo / "docs" / "two.md"
        third = self.repo / "docs" / "zthree.md"
        first.write_text("one", encoding="utf-8")
        second.write_text("two", encoding="utf-8")
        third.write_text("three", encoding="utf-8")
        from tools.project_audit import safe_io

        real_restore = safe_io._restore_original

        def fail_second_rollback(path: Path, data: bytes, mode: int) -> None:
            if path == second:
                raise OSError("rollback failed")
            real_restore(path, data, mode)

        with patch.object(safe_io, "_restore_original", new=fail_second_rollback):
            with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_ROLLBACK_FAILED") as raised:
                atomic_replace_many(
                    {first: b"ONE", second: b"TWO", third: b"THREE"},
                    replacer=FailOnTarget(third),
                )
        self.assertTrue(raised.exception.rollback_failed)
        self.assertEqual(raised.exception.code, "ATOMIC_ROLLBACK_FAILED")
        self.assertEqual(str(raised.exception.__cause__), "replace failed")
        self.assertFalse(raised.exception.cleanup_failed)
        self.assertEqual(first.read_text(encoding="utf-8"), "one")
        self.assertEqual(second.read_text(encoding="utf-8"), "TWO")
        self.assertEqual(third.read_text(encoding="utf-8"), "three")
        self.assertEqual(list((self.repo / "docs").glob(".zthree.md.*")), [])

    def test_atomic_replace_many_cleanup_failure_does_not_mask_success(self) -> None:
        path = self.repo / "docs" / "one.md"
        path.write_text("one", encoding="utf-8")
        with patch.object(Path, "unlink", side_effect=OSError("cleanup failed")):
            result = atomic_replace_many({path: b"ONE"})
        self.assertEqual(path.read_bytes(), b"ONE")
        self.assertTrue(result.cleanup_failed)

    def test_atomic_replace_many_cleanup_failure_preserves_replace_error(self) -> None:
        first = self.repo / "docs" / "one.md"
        second = self.repo / "docs" / "two.md"
        first.write_text("one", encoding="utf-8")
        second.write_text("two", encoding="utf-8")
        with patch.object(Path, "unlink", side_effect=OSError("cleanup failed")) as unlink:
            with self.assertRaisesRegex(AtomicWriteError, "ATOMIC_REPLACE_FAILED") as raised:
                atomic_replace_many(
                    {first: b"ONE", second: b"TWO"},
                    replacer=FailOnTarget(second),
                )
        self.assertTrue(raised.exception.cleanup_failed)
        self.assertFalse(raised.exception.rollback_failed)
        self.assertGreaterEqual(unlink.call_count, 2)
        self.assertEqual(str(raised.exception.__cause__), "replace failed")
