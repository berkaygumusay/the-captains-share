from __future__ import annotations

import json
import os
import shutil
import stat
import unittest
from pathlib import Path
from unittest import mock

from tests.project_audit.helpers import (
    StagedCloseOS,
    StagedFsyncOS,
    TemporaryRepositoryTestCase,
)
from tools.project_audit import audit as audit_module
from tools.project_audit.audit import AuditError, AuditJournal


class AuditJournalTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.root = self.repo.resolve()
        self.path = self.root / "docs" / "production" / "project-command-audit.jsonl"
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_bytes(b"")
        self.journal = AuditJournal(self.path, root=self.root)

    def record(self, audit_id: str, **extra: object) -> dict[str, object]:
        return {
            "audit_id": audit_id,
            "command_id": f"CMD-{audit_id}",
            "capability": "work.transition",
            "timestamp": "2026-07-18T12:00:00Z",
            "state": "applied",
            **extra,
        }

    def test_append_is_sorted_utf8_jsonl_with_terminal_newline_and_fsync(self) -> None:
        self.journal.append(self.record("AUD-001", title="İlerleme"))

        raw = self.path.read_bytes()
        self.assertTrue(raw.endswith(b"\n"))
        self.assertIn("İlerleme", raw.decode("utf-8"))
        self.assertEqual(raw, (json.dumps(self.record("AUD-001", title="İlerleme"), ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))

    def test_list_returns_only_newest_two_hundred_and_get_finds_record(self) -> None:
        for index in range(205):
            self.journal.append(self.record(f"AUD-{index:03d}"))

        listed = self.journal.list()
        self.assertEqual(len(listed), 200)
        self.assertEqual(listed[0]["audit_id"], "AUD-204")
        self.assertEqual(listed[-1]["audit_id"], "AUD-005")
        self.assertEqual(self.journal.get("AUD-204")["command_id"], "CMD-AUD-204")
        self.assertEqual(self.journal.get("AUD-000")["command_id"], "CMD-AUD-000")
        with self.assertRaisesRegex(AuditError, "AUDIT_ID_DUPLICATED"):
            self.journal.append(self.record("AUD-000"))

    def test_duplicate_id_non_object_nan_and_oversized_records_fail_closed(self) -> None:
        self.journal.append(self.record("AUD-001"))
        invalid = (
            (self.record("AUD-001"), "AUDIT_ID_DUPLICATED"),
            (["not-an-object"], "AUDIT_RECORD_INVALID"),
            ({"audit_id": "AUD-INCOMPLETE"}, "AUDIT_RECORD_INVALID"),
            (self.record("AUD-NAN", value=float("nan")), "AUDIT_RECORD_INVALID"),
            (self.record("AUD-BIG", value="x" * 70_000), "AUDIT_RECORD_TOO_LARGE"),
        )
        for record, code in invalid:
            with self.subTest(code=code):
                with self.assertRaisesRegex(AuditError, code):
                    self.journal.append(record)  # type: ignore[arg-type]

    def test_symlink_and_non_regular_journal_are_rejected(self) -> None:
        target = self.repo / "outside.jsonl"
        target.write_bytes(b"")
        self.path.unlink()
        self.path.symlink_to(target)
        with self.assertRaisesRegex(AuditError, "AUDIT_PATH_INVALID"):
            AuditJournal(self.path, root=self.root)
        self.path.unlink()
        self.path.mkdir()
        with self.assertRaisesRegex(AuditError, "AUDIT_PATH_INVALID"):
            AuditJournal(self.path, root=self.root)

    def test_repository_boundary_rejects_outside_path_and_symlink_parent(self) -> None:
        outside = self.root.parent / f"{self.root.name}-audit-outside"
        outside.mkdir()
        self.addCleanup(shutil.rmtree, outside, True)
        outside_path = outside / "audit.jsonl"
        with self.assertRaisesRegex(AuditError, "AUDIT_PATH_INVALID"):
            AuditJournal(outside_path, root=self.root)
        self.assertFalse(outside_path.exists())

        alias = self.root / "docs" / "audit-alias"
        alias.symlink_to(outside, target_is_directory=True)
        escaped = alias / "audit.jsonl"
        with self.assertRaisesRegex(AuditError, "AUDIT_PATH_INVALID"):
            AuditJournal(escaped, root=self.root)
        self.assertFalse(escaped.exists())

    def test_invalid_utf8_truncated_or_malformed_history_fails_closed(self) -> None:
        for raw in (
            b"\xff\n",
            b'{"audit_id":"AUD-001"}',
            b"[]\n",
            b"{bad}\n",
            b'{"audit_id":"AUD-001","audit_id":"AUD-002"}\n',
            b'{"audit_id":"AUD-001","value":NaN}\n',
        ):
            with self.subTest(raw=raw):
                self.path.write_bytes(raw)
                with self.assertRaisesRegex(AuditError, "AUDIT_HISTORY_INVALID"):
                    self.journal.list()

    def test_list_validates_old_records_before_selecting_newest_two_hundred(self) -> None:
        old_invalid = b'{"audit_id":"AUD-OLD"}\n'
        valid = b"".join(
            (
                json.dumps(
                    self.record(f"AUD-{index:03d}"),
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                )
                + "\n"
            ).encode("utf-8")
            for index in range(205)
        )
        self.path.write_bytes(old_invalid + valid)

        with self.assertRaisesRegex(AuditError, "AUDIT_HISTORY_INVALID"):
            self.journal.list()

        duplicate_old = (
            json.dumps(self.record("AUD-000"), sort_keys=True, separators=(",", ":"))
            + "\n"
        ).encode("utf-8")
        self.path.write_bytes(duplicate_old + valid)
        with self.assertRaisesRegex(AuditError, "AUDIT_HISTORY_INVALID"):
            self.journal.list()

    def test_append_rejects_path_replacement_after_history_validation(self) -> None:
        self.journal.append(self.record("AUD-001"))
        original = self.path.read_bytes()
        preserved = self.path.with_name("preserved-audit.jsonl")
        incoming = self.path.with_name("replacement-audit.jsonl")
        replacement = b"external replacement\n"
        incoming.write_bytes(replacement)

        class ReplacingJournal(AuditJournal):
            replaced = False

            def _decode_history_line(self, line: bytes):
                decoded = super()._decode_history_line(line)
                if not self.replaced:
                    self.path.replace(preserved)
                    incoming.replace(self.path)
                    self.replaced = True
                return decoded

        racing = ReplacingJournal(self.path, root=self.root)
        with self.assertRaisesRegex(AuditError, "AUDIT_PATH_CHANGED"):
            racing.append(self.record("AUD-002"))

        self.assertEqual(preserved.read_bytes(), original)
        self.assertEqual(self.path.read_bytes(), replacement)

    def test_append_rejects_same_inode_mutation_before_write(self) -> None:
        self.journal.append(self.record("AUD-001"))
        original = self.path.read_bytes()
        corrupted = original.replace(b'"state":"applied"', b'"state":"failed "')
        inode = self.path.stat().st_ino

        class MutatingJournal(AuditJournal):
            checks = 0

            def _require_same_path(self, descriptor: int) -> None:
                super()._require_same_path(descriptor)
                self.checks += 1
                if self.checks == 1:
                    self.path.write_bytes(corrupted)

        racing = MutatingJournal(self.path, root=self.root)
        with self.assertRaisesRegex(AuditError, "AUDIT_INTEGRITY_CHANGED"):
            racing.append(self.record("AUD-002"))

        self.assertEqual(self.path.stat().st_ino, inode)
        self.assertEqual(self.path.read_bytes(), corrupted)

    def test_missing_journal_reads_without_creation_and_append_fsyncs_file_then_parent(self) -> None:
        self.path.unlink()
        journal = AuditJournal(self.path, root=self.root)

        self.assertFalse(self.path.exists())
        self.assertEqual(journal.list(), [])
        with self.assertRaisesRegex(AuditError, "AUDIT_NOT_FOUND"):
            journal.get("AUD-MISSING")
        self.assertFalse(self.path.exists())

        real_fsync = os.fsync
        synced_modes: list[int] = []

        def tracking_fsync(descriptor: int) -> None:
            synced_modes.append(os.fstat(descriptor).st_mode)
            real_fsync(descriptor)

        with mock.patch(
            "tools.project_audit.audit.os.fsync", side_effect=tracking_fsync
        ):
            journal.append(self.record("AUD-001"))

        self.assertEqual(len(synced_modes), 2)
        self.assertTrue(stat.S_ISREG(synced_modes[0]))
        self.assertTrue(stat.S_ISDIR(synced_modes[1]))
        self.assertEqual(journal.get("AUD-001")["state"], "applied")

    def test_file_fsync_failure_rolls_existing_journal_back_exactly(self) -> None:
        self.journal.append(self.record("AUD-001"))
        original = self.path.read_bytes()
        staged_os = StagedFsyncOS({1})

        with mock.patch.object(audit_module, "os", staged_os):
            with self.assertRaisesRegex(AuditError, "AUDIT_APPEND_FAILED") as raised:
                self.journal.append(self.record("AUD-002"))

        self.assertFalse(getattr(raised.exception, "rollback_failed", False))
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual([item["audit_id"] for item in self.journal.list()], ["AUD-001"])

    def test_post_integrity_failure_rolls_existing_journal_back_exactly(self) -> None:
        self.journal.append(self.record("AUD-001"))
        original = self.path.read_bytes()

        class FailingPostCheckJournal(AuditJournal):
            failed = False

            def _require_exact_append(self, *args, **kwargs) -> None:
                super()._require_exact_append(*args, **kwargs)
                if not self.failed:
                    self.failed = True
                    raise AuditError("AUDIT_INTEGRITY_CHANGED")

        journal = FailingPostCheckJournal(self.path, root=self.root)
        with self.assertRaisesRegex(AuditError, "AUDIT_INTEGRITY_CHANGED") as raised:
            journal.append(self.record("AUD-002"))

        self.assertFalse(getattr(raised.exception, "rollback_failed", False))
        self.assertEqual(self.path.read_bytes(), original)

    def test_parent_fsync_failure_removes_new_journal_durably(self) -> None:
        self.path.unlink()
        journal = AuditJournal(self.path, root=self.root)
        staged_os = StagedFsyncOS({2})

        with mock.patch.object(audit_module, "os", staged_os):
            with self.assertRaisesRegex(AuditError, "AUDIT_APPEND_FAILED") as raised:
                journal.append(self.record("AUD-001"))

        self.assertFalse(getattr(raised.exception, "rollback_failed", False))
        self.assertFalse(self.path.exists())
        self.assertEqual(staged_os.calls, 4)

    def test_post_write_path_replacement_restores_old_inode_but_marks_rollback_unproven(self) -> None:
        self.journal.append(self.record("AUD-001"))
        original = self.path.read_bytes()
        preserved = self.path.with_name("preserved-audit.jsonl")
        incoming = self.path.with_name("replacement-audit.jsonl")
        replacement = b"external replacement\n"
        incoming.write_bytes(replacement)

        class ReplacingPostCheckJournal(AuditJournal):
            replaced = False

            def _require_exact_append(self, *args, **kwargs) -> None:
                super()._require_exact_append(*args, **kwargs)
                if not self.replaced:
                    self.path.replace(preserved)
                    incoming.replace(self.path)
                    self.replaced = True

        journal = ReplacingPostCheckJournal(self.path, root=self.root)
        with self.assertRaisesRegex(
            AuditError, "AUDIT_APPEND_ROLLBACK_FAILED"
        ) as raised:
            journal.append(self.record("AUD-002"))

        self.assertTrue(getattr(raised.exception, "rollback_failed", False))
        self.assertEqual(preserved.read_bytes(), original)
        self.assertEqual(self.path.read_bytes(), replacement)

    def test_rollback_fsync_failure_is_reported_as_unproven(self) -> None:
        self.journal.append(self.record("AUD-001"))
        original = self.path.read_bytes()
        staged_os = StagedFsyncOS({1, 2})

        with mock.patch.object(audit_module, "os", staged_os):
            with self.assertRaisesRegex(
                AuditError, "AUDIT_APPEND_ROLLBACK_FAILED"
            ) as raised:
                self.journal.append(self.record("AUD-002"))

        self.assertTrue(getattr(raised.exception, "rollback_failed", False))
        self.assertEqual(self.path.read_bytes(), original)

    def test_durable_append_ignores_descriptor_close_failure_and_closes_parent(self) -> None:
        staged_os = StagedCloseOS({9})

        failure: Exception | None = None
        with mock.patch.object(audit_module, "os", staged_os):
            try:
                appended = self.journal.append(self.record("AUD-001"))
            except Exception as error:
                failure = error

        self.assertIsNone(failure)
        self.assertEqual(appended["audit_id"], "AUD-001")
        self.assertEqual(staged_os.calls, 10)
        self.assertEqual(self.journal.get("AUD-001")["state"], "applied")

    def test_durable_append_ignores_parent_close_failure(self) -> None:
        staged_os = StagedCloseOS({10})

        failure: Exception | None = None
        with mock.patch.object(audit_module, "os", staged_os):
            try:
                appended = self.journal.append(self.record("AUD-001"))
            except Exception as error:
                failure = error

        self.assertIsNone(failure)
        self.assertEqual(appended["audit_id"], "AUD-001")
        self.assertEqual(staged_os.calls, 10)
        self.assertEqual(self.journal.get("AUD-001")["state"], "applied")

    def test_cleanup_close_failures_do_not_mask_primary_append_failure(self) -> None:
        self.journal.append(self.record("AUD-001"))
        original = self.path.read_bytes()
        staged_os = StagedCloseOS({9, 10}, fail_fsync_calls={1})

        caught: Exception | None = None
        with mock.patch.object(audit_module, "os", staged_os):
            try:
                self.journal.append(self.record("AUD-002"))
            except Exception as error:
                caught = error

        self.assertIsInstance(caught, AuditError)
        self.assertEqual(str(caught), "AUDIT_APPEND_FAILED")
        self.assertFalse(getattr(caught, "rollback_failed", True))
        self.assertEqual(staged_os.calls, 10)
        self.assertEqual(self.path.read_bytes(), original)

    def test_unknown_and_malformed_ids_are_rejected(self) -> None:
        for audit_id, code in (("missing", "AUDIT_NOT_FOUND"), ("../escape", "AUDIT_ID_INVALID"), ("", "AUDIT_ID_INVALID")):
            with self.subTest(audit_id=audit_id):
                with self.assertRaisesRegex(AuditError, code):
                    self.journal.get(audit_id)


if __name__ == "__main__":
    unittest.main()
