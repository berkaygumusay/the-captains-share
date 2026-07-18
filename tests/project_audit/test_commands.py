from __future__ import annotations

import threading
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from tests.project_audit.helpers import (
    StagedCloseOS,
    StagedFsyncOS,
    TemporaryRepositoryTestCase,
)
from tools.project_audit import audit as audit_module
from tools.project_audit.audit import AuditError, AuditJournal
from tools.project_audit.authority import default_authority_registry
from tools.project_audit.commands import CommandError, CommandService, PreparedCommand
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit.resource_store import ResourceStore
from tools.project_audit.safe_io import AtomicWriteError


class DeterministicIds:
    def __init__(self) -> None:
        self.value = 0

    def __call__(self, prefix: str) -> str:
        self.value += 1
        return f"{prefix}-{self.value:04d}"


class CommandServiceTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        production = self.repo / "docs" / "production"
        production.mkdir()
        self.source = production / "dependency-register.csv"
        self.source.write_text(
            "work_id,deliverable,owner,reviewer,depends_on,blocks,milestone,estimated_person_days,status,cut_fallback\n"
            "M0W3-01,Command center,Berkay,QA,none,none,M0,1.0,planned,Cut it\n"
            "M0W3-02,Dependency,Berkay,QA,none,M0W3-01,M0,1.0,complete,Cut it\n",
            encoding="utf-8",
        )
        self.decisions = production / "decision-log.csv"
        self.decisions.write_text(
            "decision_id,status,category,title,decision,rule_class,owner,reviewer,source_artifact,approved_at,changes_decision_id\n"
            "DEC-0001,accepted,product,Original rule,Keep it,[P],Berkay,QA,docs/plan.md,2026-07-17,\n",
            encoding="utf-8",
        )
        (production / "scope-register.csv").write_text(
            "scope_id,status,item,release,reason,replacement_required,owner,reviewer,decision_id\n",
            encoding="utf-8",
        )
        research = self.repo / "docs" / "research"
        research.mkdir()
        (research / "research-register.csv").write_text(
            "research_id,question,source_url,source_type,published_or_updated,accessed_at,finding,product_implication,owner,reviewer,status,decision_id\n",
            encoding="utf-8",
        )
        (production / "project-link-register.csv").write_text(
            "link_id,source_kind,source_id,target_kind,target_id,relation\n",
            encoding="utf-8",
        )
        (production / "project-command-center.json").write_text(
            '{"schema_version":1,"risks":[],"actions":[],"meeting_notes":[],"archive":[]}\n',
            encoding="utf-8",
        )
        self.audit_path = production / "project-command-audit.jsonl"
        self.audit_path.write_bytes(b"")
        self.paths = RepositoryPaths(self.repo)
        self.registry = default_authority_registry()
        self.store = ResourceStore(self.paths, self.registry)
        self.journal = AuditJournal(self.audit_path, root=self.repo.resolve())
        self.now = [datetime(2026, 7, 18, 12, 0, tzinfo=timezone.utc)]
        self.ids = DeterministicIds()
        self.service = CommandService(
            self.store,
            self.registry,
            self.journal,
            clock=lambda: self.now[0],
            id_factory=self.ids,
        )

    def work_payload(self, **changes: str) -> dict[str, object]:
        return {
            "capability": "work.transition",
            "kind": "work",
            "resource_id": "M0W3-01",
            "expected_revision": self.store.revision("work").sha256,
            "changes": changes or {"status": "in_progress"},
        }

    def decision_payload(self) -> dict[str, object]:
        return {
            "capability": "decision.append",
            "kind": "decisions",
            "resource_id": "DEC-0002",
            "expected_revision": self.store.revision("decisions").sha256,
            "changes": {
                "status": "accepted",
                "category": "product",
                "title": "Updated rule",
                "decision": "Use the updated rule",
                "rule_class": "[P]",
                "owner": "Berkay",
                "reviewer": "QA",
                "source_artifact": "docs/plan.md",
                "approved_at": "2026-07-18",
                "changes_decision_id": "DEC-0001",
            },
        }

    def test_prepare_returns_exact_diff_without_mutating_repository(self) -> None:
        before = self.source.read_bytes()
        prepared = self.service.prepare(self.work_payload(status="in_progress", owner="Berkay"))
        self.assertIsInstance(prepared, PreparedCommand)
        self.assertIn("planned", prepared.unified_diff)
        self.assertIn("in_progress", prepared.unified_diff)
        self.assertEqual(prepared.affected_files, ("docs/production/dependency-register.csv",))
        self.assertEqual(prepared.before_hashes[prepared.affected_files[0]], self.store.revision("work").sha256)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(self.journal.list(), [])

    def test_apply_rechecks_revision_writes_once_and_persists_complete_audit(self) -> None:
        prepared = self.service.prepare(self.work_payload())
        applied = self.service.apply(prepared.command_id)
        self.assertEqual(applied.state, "applied")
        self.assertEqual(self.store.get("work", "M0W3-01")["status"], "in_progress")
        audit = self.journal.get(applied.audit_id or "")
        self.assertEqual(audit["before_hashes"], prepared.before_hashes)
        self.assertEqual(audit["after_hashes"], prepared.after_hashes)
        self.assertEqual(audit["validated_payload"]["changes"], {"status": "in_progress"})
        self.assertEqual(audit["affected_files"], ["docs/production/dependency-register.csv"])
        self.assertEqual(audit["state"], "applied")
        with self.assertRaisesRegex(CommandError, "COMMAND_STATE_INVALID"):
            self.service.apply(prepared.command_id)

    def test_apply_rejects_stale_revision_and_preserves_conflicted_draft(self) -> None:
        prepared = self.service.prepare(self.work_payload())
        with self.source.open("a", encoding="utf-8") as handle:
            handle.write("M0W3-99,New row,Berkay,QA,none,none,M0,1.0,planned,Cut it\n")
        with self.assertRaisesRegex(CommandError, "RESOURCE_REVISION_CONFLICT"):
            self.service.apply(prepared.command_id)
        conflicted = self.service.get(prepared.command_id)
        self.assertEqual(conflicted.state, "conflict")
        self.assertEqual(conflicted.changes, {"status": "in_progress"})

    def test_expired_canceled_unknown_and_malformed_commands_never_apply(self) -> None:
        expired = self.service.prepare(self.work_payload())
        self.now[0] += timedelta(minutes=6)
        with self.assertRaisesRegex(CommandError, "COMMAND_EXPIRED"):
            self.service.apply(expired.command_id)
        self.assertEqual(self.service.get(expired.command_id).state, "expired")
        self.now[0] -= timedelta(minutes=6)
        canceled = self.service.prepare(self.work_payload())
        self.assertEqual(self.service.cancel(canceled.command_id).state, "canceled")
        with self.assertRaisesRegex(CommandError, "COMMAND_STATE_INVALID"):
            self.service.apply(canceled.command_id)
        for command_id, code in (("CMD-missing", "COMMAND_NOT_FOUND"), ("../escape", "COMMAND_ID_INVALID")):
            with self.subTest(command_id=command_id):
                with self.assertRaisesRegex(CommandError, code):
                    self.service.get(command_id)

    def test_capability_kind_payload_and_change_allowlists_are_exact(self) -> None:
        cases = (
            ({**self.work_payload(), "extra": True}, "COMMAND_PAYLOAD_FIELDS_INVALID"),
            ({**self.work_payload(), "capability": "work.update"}, "COMMAND_CAPABILITY_NOT_IMPLEMENTED"),
            ({**self.work_payload(), "kind": "decisions"}, "COMMAND_CAPABILITY_KIND_MISMATCH"),
            (self.work_payload(deliverable="injected"), "COMMAND_CHANGES_INVALID"),
        )
        for payload, code in cases:
            with self.subTest(code=code):
                with self.assertRaisesRegex(CommandError, code):
                    self.service.prepare(payload)

    def test_work_transition_rules_enforce_state_assignment_and_dependencies(self) -> None:
        invalid = (
            (self.work_payload(owner="Berkay"), "WORK_STATUS_REQUIRED"),
            (self.work_payload(status="complete"), "WORK_TRANSITION_INVALID"),
            (self.work_payload(status="unknown"), "WORK_STATUS_INVALID"),
            (self.work_payload(status="in_progress", owner=""), "WORK_ASSIGNMENT_REQUIRED"),
        )
        for payload, code in invalid:
            with self.subTest(code=code):
                with self.assertRaisesRegex(CommandError, code):
                    self.service.prepare(payload)
        rows = self.store.list("work")
        rows[0]["status"] = "in_progress"
        rows[0]["depends_on"] = "M0W3-02"
        self.source.write_bytes(self.store.serialize("work", rows))
        prepared = self.service.prepare(self.work_payload(status="complete"))
        self.assertEqual(prepared.state, "prepared")

    def test_decision_append_creates_linked_successor_and_never_rewrites_accepted(self) -> None:
        before = self.store.get("decisions", "DEC-0001")
        prepared = self.service.prepare(self.decision_payload())
        self.service.apply(prepared.command_id)
        records = self.store.list("decisions")
        self.assertEqual(records[0], before)
        self.assertEqual(records[-1]["decision_id"], "DEC-0002")
        self.assertEqual(records[-1]["changes_decision_id"], "DEC-0001")
        with self.assertRaisesRegex(CommandError, "RESTORE_NOT_ALLOWED"):
            self.service.restore(prepared.command_id)

    def test_decision_append_requires_new_id_predecessor_and_acceptance_evidence(self) -> None:
        duplicate = self.decision_payload()
        duplicate["resource_id"] = "DEC-0001"
        missing_predecessor = self.decision_payload()
        missing_predecessor["changes"] = {**missing_predecessor["changes"], "changes_decision_id": "DEC-MISSING"}  # type: ignore[index]
        missing_evidence = self.decision_payload()
        missing_evidence["changes"] = {**missing_evidence["changes"], "approved_at": ""}  # type: ignore[index]
        for payload, code in ((duplicate, "RESOURCE_ID_DUPLICATED"), (missing_predecessor, "DECISION_PREDECESSOR_NOT_FOUND"), (missing_evidence, "DECISION_ACCEPTANCE_EVIDENCE_REQUIRED")):
            with self.subTest(code=code):
                with self.assertRaisesRegex(CommandError, code):
                    self.service.prepare(payload)

    def test_restore_prepares_reverse_diff_then_requires_explicit_apply(self) -> None:
        original = self.source.read_bytes()
        applied = self.service.apply(self.service.prepare(self.work_payload()).command_id)
        restore = self.service.restore(applied.command_id)
        self.assertEqual(restore.state, "prepared")
        self.assertEqual(restore.restore_of, applied.command_id)
        self.assertNotEqual(self.source.read_bytes(), original)
        restored = self.service.apply(restore.command_id)
        self.assertEqual(restored.state, "restored")
        self.assertEqual(self.source.read_bytes(), original)
        self.assertEqual(self.service.get(applied.command_id).restored_by, restored.command_id)
        self.assertEqual(self.journal.get(restored.audit_id or "")["restore_of"], applied.command_id)

    def test_restore_refuses_intervening_change_and_symlink_swap(self) -> None:
        applied = self.service.apply(self.service.prepare(self.work_payload()).command_id)
        with self.source.open("a", encoding="utf-8") as handle:
            handle.write("M0W3-99,New row,Berkay,QA,none,none,M0,1.0,planned,Cut it\n")
        with self.assertRaisesRegex(CommandError, "RESTORE_STATE_CONFLICT"):
            self.service.restore(applied.command_id)
        self.source.write_text(self.source.read_text(encoding="utf-8").replace("in_progress", "planned"), encoding="utf-8")
        prepared = self.service.prepare(self.work_payload())
        outside = self.repo / "outside.csv"
        outside.write_text("do not touch\n", encoding="utf-8")
        self.source.unlink()
        self.source.symlink_to(outside)
        with self.assertRaisesRegex(CommandError, "RESOURCE_REVISION_CONFLICT"):
            self.service.apply(prepared.command_id)
        self.assertEqual(outside.read_text(encoding="utf-8"), "do not touch\n")

    def test_concurrent_apply_has_exactly_one_winner(self) -> None:
        prepared = self.service.prepare(self.work_payload())
        barrier = threading.Barrier(3)
        outcomes: list[str] = []

        def apply() -> None:
            barrier.wait()
            try:
                outcomes.append(self.service.apply(prepared.command_id).state)
            except CommandError as error:
                outcomes.append(str(error))

        threads = [threading.Thread(target=apply) for _ in range(2)]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join(timeout=2)
        self.assertCountEqual(outcomes, ["applied", "COMMAND_STATE_INVALID"])

    def test_change_between_apply_recheck_and_replace_becomes_conflict(self) -> None:
        from tools.project_audit.safe_io import atomic_replace_many

        def racing_writer(changes, *, precondition=None, validator=None, **options):
            with self.source.open("a", encoding="utf-8") as handle:
                handle.write("M0W3-99,Racing row,Berkay,QA,none,none,M0,1.0,planned,Cut it\n")
            return atomic_replace_many(
                changes, precondition=precondition, validator=validator, **options
            )

        service = CommandService(
            self.store,
            self.registry,
            self.journal,
            clock=lambda: self.now[0],
            id_factory=self.ids,
            writer=racing_writer,
        )
        prepared = service.prepare(self.work_payload())
        with self.assertRaisesRegex(CommandError, "RESOURCE_REVISION_CONFLICT"):
            service.apply(prepared.command_id)
        self.assertEqual(service.get(prepared.command_id).state, "conflict")
        self.assertIn("M0W3-99", self.source.read_text(encoding="utf-8"))

    def test_huge_swap_before_precondition_is_rejected_without_buffer_or_replace(self) -> None:
        from tools.project_audit.safe_io import atomic_replace_many

        swapped = b"x" * (self.registry.policy("work").max_bytes + 1)

        def huge_writer(changes, **options):
            self.source.write_bytes(swapped)
            return atomic_replace_many(changes, **options)

        service = CommandService(
            self.store,
            self.registry,
            self.journal,
            clock=lambda: self.now[0],
            id_factory=self.ids,
            writer=huge_writer,
        )
        prepared = service.prepare(self.work_payload())
        with self.assertRaisesRegex(CommandError, "ATOMIC_REPLACE_FAILED"):
            service.apply(prepared.command_id)
        self.assertEqual(self.source.read_bytes(), swapped)
        self.assertEqual(service.get(prepared.command_id).state, "failed")

    def test_rollback_failure_is_audited_and_blocks_all_future_commands(self) -> None:
        def broken_writer(changes, *, precondition=None, validator=None, **options):
            raise AtomicWriteError("ATOMIC_ROLLBACK_FAILED", rollback_failures=(self.source,))

        service = CommandService(self.store, self.registry, self.journal, clock=lambda: self.now[0], id_factory=self.ids, writer=broken_writer)
        prepared = service.prepare(self.work_payload())
        with self.assertRaisesRegex(CommandError, "ATOMIC_ROLLBACK_FAILED"):
            service.apply(prepared.command_id)
        failed = service.get(prepared.command_id)
        self.assertEqual(failed.state, "failed")
        self.assertEqual(self.journal.get(failed.audit_id or "")["state"], "failed")
        with self.assertRaisesRegex(CommandError, "COMMAND_PLANE_RECOVERY_REQUIRED"):
            service.prepare(self.work_payload())

    def test_audit_failure_rollback_preserves_external_edit_and_requires_recovery(self) -> None:
        external = self.source.read_bytes().replace(b"planned", b"blocked")

        class RacingFailingJournal:
            def append(inner_self, record):
                self.source.write_bytes(external)
                raise AuditError("AUDIT_APPEND_FAILED")

        service = CommandService(
            self.store,
            self.registry,
            RacingFailingJournal(),  # type: ignore[arg-type]
            clock=lambda: self.now[0],
            id_factory=self.ids,
        )
        prepared = service.prepare(self.work_payload())

        with self.assertRaisesRegex(
            CommandError, "COMMAND_PLANE_RECOVERY_REQUIRED"
        ):
            service.apply(prepared.command_id)

        self.assertEqual(self.source.read_bytes(), external)
        failed = service.get(prepared.command_id)
        self.assertEqual(failed.state, "failed")
        self.assertEqual(failed.error_code, "COMMAND_PLANE_RECOVERY_REQUIRED")
        self.assertIsNone(failed.audit_id)
        with self.assertRaisesRegex(
            CommandError, "COMMAND_PLANE_RECOVERY_REQUIRED"
        ):
            service.prepare(self.work_payload())

    def test_audit_path_replacement_never_accepts_command_or_overwrites_history(self) -> None:
        seed = {
            "audit_id": "AUD-SEED",
            "command_id": "CMD-SEED",
            "capability": "work.transition",
            "timestamp": "2026-07-18T11:00:00Z",
            "state": "applied",
        }
        self.journal.append(seed)
        original_audit = self.audit_path.read_bytes()
        preserved = self.audit_path.with_name("preserved-audit.jsonl")
        incoming = self.audit_path.with_name("replacement-audit.jsonl")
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

        service = CommandService(
            self.store,
            self.registry,
            ReplacingJournal(self.audit_path, root=self.repo.resolve()),
            clock=lambda: self.now[0],
            id_factory=self.ids,
        )
        original_source = self.source.read_bytes()
        prepared = service.prepare(self.work_payload())

        with self.assertRaisesRegex(CommandError, "AUDIT_APPEND_FAILED"):
            service.apply(prepared.command_id)

        self.assertEqual(service.get(prepared.command_id).state, "failed")
        self.assertEqual(self.source.read_bytes(), original_source)
        self.assertEqual(preserved.read_bytes(), original_audit)
        self.assertEqual(self.audit_path.read_bytes(), replacement)

    def test_audit_same_inode_mutation_rolls_back_command_without_appending(self) -> None:
        seed = {
            "audit_id": "AUD-SEED",
            "command_id": "CMD-SEED",
            "capability": "work.transition",
            "timestamp": "2026-07-18T11:00:00Z",
            "state": "applied",
        }
        self.journal.append(seed)
        corrupted = self.audit_path.read_bytes().replace(
            b'"state":"applied"', b'"state":"failed "'
        )
        inode = self.audit_path.stat().st_ino

        class MutatingJournal(AuditJournal):
            checks = 0

            def _require_same_path(self, descriptor: int) -> None:
                super()._require_same_path(descriptor)
                self.checks += 1
                if self.checks == 1:
                    self.path.write_bytes(corrupted)

        service = CommandService(
            self.store,
            self.registry,
            MutatingJournal(self.audit_path, root=self.repo.resolve()),
            clock=lambda: self.now[0],
            id_factory=self.ids,
        )
        original_source = self.source.read_bytes()
        prepared = service.prepare(self.work_payload())

        with self.assertRaisesRegex(CommandError, "AUDIT_APPEND_FAILED"):
            service.apply(prepared.command_id)

        failed = service.get(prepared.command_id)
        self.assertEqual(failed.state, "failed")
        self.assertIsNone(failed.audit_id)
        self.assertEqual(self.source.read_bytes(), original_source)
        self.assertEqual(self.audit_path.stat().st_ino, inode)
        self.assertEqual(self.audit_path.read_bytes(), corrupted)

    def test_proven_audit_append_rollback_keeps_command_plane_available(self) -> None:
        seed = {
            "audit_id": "AUD-SEED",
            "command_id": "CMD-SEED",
            "capability": "work.transition",
            "timestamp": "2026-07-18T11:00:00Z",
            "state": "applied",
        }
        self.journal.append(seed)
        original_audit = self.audit_path.read_bytes()
        original_source = self.source.read_bytes()
        staged_os = StagedFsyncOS({1})
        prepared = self.service.prepare(self.work_payload())

        with mock.patch.object(audit_module, "os", staged_os):
            with self.assertRaisesRegex(CommandError, "AUDIT_APPEND_FAILED"):
                self.service.apply(prepared.command_id)

        failed = self.service.get(prepared.command_id)
        self.assertEqual(failed.state, "failed")
        self.assertIsNone(failed.audit_id)
        self.assertEqual(self.source.read_bytes(), original_source)
        self.assertEqual(self.audit_path.read_bytes(), original_audit)
        replacement = self.service.prepare(self.work_payload())
        self.assertEqual(replacement.state, "prepared")

    def test_unproven_audit_append_rollback_hard_locks_command_plane(self) -> None:
        self.journal.append(
            {
                "audit_id": "AUD-SEED",
                "command_id": "CMD-SEED",
                "capability": "work.transition",
                "timestamp": "2026-07-18T11:00:00Z",
                "state": "applied",
            }
        )
        original_source = self.source.read_bytes()
        staged_os = StagedFsyncOS({1, 2})
        prepared = self.service.prepare(self.work_payload())

        with mock.patch.object(audit_module, "os", staged_os):
            with self.assertRaisesRegex(
                CommandError, "COMMAND_PLANE_RECOVERY_REQUIRED"
            ):
                self.service.apply(prepared.command_id)

        failed = self.service.get(prepared.command_id)
        self.assertEqual(failed.state, "failed")
        self.assertEqual(failed.error_code, "COMMAND_PLANE_RECOVERY_REQUIRED")
        self.assertIsNone(failed.audit_id)
        self.assertEqual(self.source.read_bytes(), original_source)
        with self.assertRaisesRegex(
            CommandError, "COMMAND_PLANE_RECOVERY_REQUIRED"
        ):
            self.service.prepare(self.work_payload())

    def _assert_durable_close_failure_finishes_lifecycle(self, close_call: int) -> None:
        staged_os = StagedCloseOS({close_call})
        prepared = self.service.prepare(self.work_payload())

        failure: Exception | None = None
        with mock.patch.object(audit_module, "os", staged_os):
            try:
                applied = self.service.apply(prepared.command_id)
            except Exception as error:
                failure = error

        self.assertIsNone(failure)
        self.assertEqual(applied.state, "applied")
        self.assertEqual(self.service.get(prepared.command_id).state, "applied")
        self.assertEqual(self.journal.get(applied.audit_id or "")["state"], "applied")
        self.assertEqual(staged_os.calls, 10)
        with self.assertRaisesRegex(CommandError, "COMMAND_STATE_INVALID"):
            self.service.apply(prepared.command_id)

    def test_descriptor_close_failure_cannot_leave_applied_command_prepared(self) -> None:
        self._assert_durable_close_failure_finishes_lifecycle(9)

    def test_parent_close_failure_cannot_leave_applied_command_prepared(self) -> None:
        self._assert_durable_close_failure_finishes_lifecycle(10)

    def test_expired_drafts_are_pruned_and_terminal_metadata_is_bounded(self) -> None:
        service = CommandService(
            self.store,
            self.registry,
            self.journal,
            clock=lambda: self.now[0],
            id_factory=self.ids,
            ttl_seconds=1,
            max_active_commands=8,
            max_terminal_commands=32,
        )
        first_id = ""
        last_id = ""
        for index in range(1000):
            prepared = service.prepare(self.work_payload())
            if index == 0:
                first_id = prepared.command_id
            last_id = prepared.command_id
            self.now[0] += timedelta(seconds=2)

        self.assertEqual(service.get(last_id).state, "expired")
        self.assertEqual(len(service._drafts), 0)
        self.assertLessEqual(len(service._commands), 32)
        with self.assertRaisesRegex(CommandError, "COMMAND_NOT_FOUND"):
            service.get(first_id)

    def test_active_count_and_total_draft_bytes_have_hard_caps(self) -> None:
        count_limited = CommandService(
            self.store,
            self.registry,
            self.journal,
            clock=lambda: self.now[0],
            id_factory=self.ids,
            max_active_commands=2,
        )
        count_limited.prepare(self.work_payload())
        count_limited.prepare(self.work_payload())
        with self.assertRaisesRegex(CommandError, "COMMAND_CAPACITY_EXCEEDED"):
            count_limited.prepare(self.work_payload())

        byte_limited = CommandService(
            self.store,
            self.registry,
            self.journal,
            clock=lambda: self.now[0],
            id_factory=self.ids,
            max_draft_bytes=1,
        )
        with self.assertRaisesRegex(
            CommandError, "COMMAND_DRAFT_CAPACITY_EXCEEDED"
        ):
            byte_limited.prepare(self.work_payload())

    def test_conflicts_release_binary_drafts_and_expire_bounded_metadata(self) -> None:
        service = CommandService(
            self.store,
            self.registry,
            self.journal,
            clock=lambda: self.now[0],
            id_factory=self.ids,
            ttl_seconds=1,
            max_active_commands=2,
            max_terminal_commands=2,
        )
        first = service.prepare(self.work_payload())
        second = service.prepare(self.work_payload())
        with self.source.open("a", encoding="utf-8") as handle:
            handle.write(
                "M0W3-99,External row,Berkay,QA,none,none,M0,1.0,planned,Cut it\n"
            )

        for prepared in (first, second):
            with self.assertRaisesRegex(CommandError, "RESOURCE_REVISION_CONFLICT"):
                service.apply(prepared.command_id)
            conflict = service.get(prepared.command_id)
            self.assertEqual(conflict.state, "conflict")
            self.assertEqual(conflict.changes, {"status": "in_progress"})
            self.assertTrue(conflict.unified_diff)
            with self.assertRaisesRegex(CommandError, "COMMAND_STATE_INVALID"):
                service.cancel(prepared.command_id)
            with self.assertRaisesRegex(CommandError, "COMMAND_STATE_INVALID"):
                service.restore(prepared.command_id)

        self.assertEqual(service._drafts, {})
        self.assertEqual(service._draft_bytes, 0)
        self.now[0] += timedelta(seconds=2)
        self.assertEqual(service.get(first.command_id).state, "expired")
        replacement = service.prepare(self.work_payload())
        self.assertEqual(replacement.state, "prepared")


if __name__ == "__main__":
    unittest.main()
