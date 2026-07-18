from __future__ import annotations

import json
import os
import unittest
from pathlib import Path

from tests.project_audit.helpers import TemporaryRepositoryTestCase
from tools.project_audit.audit import AuditError, AuditJournal


class AuditJournalTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.path = self.repo / "docs" / "production" / "project-command-audit.jsonl"
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_bytes(b"")
        self.journal = AuditJournal(self.path)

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
            AuditJournal(self.path)
        self.path.unlink()
        self.path.mkdir()
        with self.assertRaisesRegex(AuditError, "AUDIT_PATH_INVALID"):
            AuditJournal(self.path)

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

    def test_unknown_and_malformed_ids_are_rejected(self) -> None:
        for audit_id, code in (("missing", "AUDIT_NOT_FOUND"), ("../escape", "AUDIT_ID_INVALID"), ("", "AUDIT_ID_INVALID")):
            with self.subTest(audit_id=audit_id):
                with self.assertRaisesRegex(AuditError, code):
                    self.journal.get(audit_id)


if __name__ == "__main__":
    unittest.main()
