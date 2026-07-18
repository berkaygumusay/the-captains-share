from __future__ import annotations

import difflib
import hashlib
import json
import re
import secrets
import threading
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

from .audit import AuditError, AuditJournal
from .authority import AuthorityError, AuthorityRegistry
from .resource_store import ResourceStore, ResourceStoreError, ResourceWriteSnapshot
from .safe_io import AtomicWriteError, AtomicWriteResult, atomic_replace_many


COMMAND_TTL_SECONDS = 300
MAX_COMMAND_PAYLOAD_BYTES = 65_536
MAX_COMMAND_DIFF_BYTES = 524_288
COMMAND_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
IMPLEMENTED_CAPABILITIES = {
    "work.transition": "work",
    "decision.append": "decisions",
}
WORK_TRANSITION_FIELDS = frozenset({"status", "owner", "reviewer"})
WORK_STATES = frozenset({"planned", "in_progress", "blocked", "complete"})
WORK_TRANSITIONS = {
    "planned": frozenset({"in_progress", "blocked"}),
    "in_progress": frozenset({"blocked", "complete"}),
    "blocked": frozenset({"in_progress"}),
    "complete": frozenset(),
}


class CommandError(ValueError):
    """A named project command violated its authority or lifecycle."""


@dataclass(frozen=True)
class PreparedCommand:
    command_id: str
    capability: str
    kind: str
    resource_id: str
    expected_revisions: dict[str, str]
    before_hashes: dict[str, str]
    after_hashes: dict[str, str]
    changes: dict[str, Any]
    affected_files: tuple[str, ...]
    unified_diff: str
    warnings: tuple[str, ...]
    created_at: str
    expires_at: str
    restore_of: Optional[str] = None
    state: str = "prepared"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CommandRecord(PreparedCommand):
    audit_id: Optional[str] = None
    error_code: Optional[str] = None
    applied_at: Optional[str] = None
    restored_by: Optional[str] = None


@dataclass(frozen=True)
class _Draft:
    prepared: PreparedCommand
    before_bytes: dict[str, bytes]
    after_bytes: dict[str, bytes]


Writer = Callable[..., AtomicWriteResult]


class CommandService:
    def __init__(
        self,
        store: ResourceStore,
        registry: AuthorityRegistry,
        journal: AuditJournal,
        *,
        clock: Optional[Callable[[], datetime]] = None,
        id_factory: Optional[Callable[[str], str]] = None,
        ttl_seconds: int = COMMAND_TTL_SECONDS,
        writer: Writer = atomic_replace_many,
    ):
        if type(ttl_seconds) is not int or ttl_seconds <= 0 or ttl_seconds > 3600:
            raise CommandError("COMMAND_TTL_INVALID")
        self.store = store
        self.registry = registry
        self.journal = journal
        self._clock = clock or (lambda: datetime.now(timezone.utc))
        self._id_factory = id_factory or (
            lambda prefix: f"{prefix}-{secrets.token_hex(16)}"
        )
        self._ttl = timedelta(seconds=ttl_seconds)
        self._writer = writer
        self._lock = threading.RLock()
        self._commands: dict[str, PreparedCommand | CommandRecord] = {}
        self._drafts: dict[str, _Draft] = {}
        self._blocked = False

    def prepare(self, payload: Mapping[str, Any]) -> PreparedCommand:
        with self._lock:
            self._require_available()
            normalized = self._validate_payload(payload)
            kind = normalized["kind"]
            capability = normalized["capability"]
            resource_id = normalized["resource_id"]
            changes = normalized["changes"]
            try:
                policy = self.registry.policy(kind)
            except AuthorityError as error:
                raise CommandError(str(error)) from error
            expected_kind = IMPLEMENTED_CAPABILITIES.get(capability)
            if expected_kind is None:
                raise CommandError("COMMAND_CAPABILITY_NOT_IMPLEMENTED")
            if kind != expected_kind:
                raise CommandError("COMMAND_CAPABILITY_KIND_MISMATCH")
            if capability not in policy.commands:
                raise CommandError("COMMAND_CAPABILITY_NOT_AUTHORIZED")
            try:
                snapshot = self.store.write_snapshot(kind)
            except ResourceStoreError as error:
                raise CommandError(str(error)) from error
            if normalized["expected_revision"] != snapshot.revision.sha256:
                raise CommandError("RESOURCE_REVISION_CONFLICT")
            records = self._mutated_records(
                capability, policy.id_field, resource_id, changes, snapshot.records
            )
            try:
                after = self.store.serialize_from_snapshot(
                    kind, records, snapshot.source_bytes
                )
                self.store.validate_serialized(kind, after)
                rechecked = self.store.write_snapshot(kind)
            except ResourceStoreError as error:
                raise CommandError(str(error)) from error
            if rechecked.revision.sha256 != snapshot.revision.sha256:
                raise CommandError("RESOURCE_REVISION_CONFLICT")
            prepared = self._new_prepared(
                capability=capability,
                kind=kind,
                resource_id=resource_id,
                changes=changes,
                snapshot=snapshot,
                after=after,
            )
            self._commands[prepared.command_id] = prepared
            self._drafts[prepared.command_id] = _Draft(
                prepared,
                {snapshot.relative_path: snapshot.source_bytes},
                {snapshot.relative_path: after},
            )
            return deepcopy(prepared)

    def apply(self, command_id: str) -> CommandRecord:
        with self._lock:
            self._require_available()
            current = self._require_command(command_id)
            if current.state != "prepared":
                raise CommandError("COMMAND_STATE_INVALID")
            prepared = self._as_prepared(current)
            if self._now() >= self._parse_time(prepared.expires_at):
                expired = self._record(prepared, state="expired", error_code="COMMAND_EXPIRED")
                self._commands[command_id] = expired
                raise CommandError("COMMAND_EXPIRED")
            draft = self._drafts[command_id]
            try:
                snapshot = self.store.write_snapshot(prepared.kind)
            except ResourceStoreError as error:
                self._mark_conflict(prepared)
                raise CommandError("RESOURCE_REVISION_CONFLICT") from error
            relative = snapshot.relative_path
            if (
                prepared.expected_revisions.get(prepared.kind)
                != snapshot.revision.sha256
                or prepared.before_hashes.get(relative) != snapshot.revision.sha256
            ):
                self._mark_conflict(prepared)
                raise CommandError("RESOURCE_REVISION_CONFLICT")
            after = draft.after_bytes[relative]
            if hashlib.sha256(after).hexdigest() != prepared.after_hashes[relative]:
                failed = self._record(
                    prepared, state="failed", error_code="COMMAND_DRAFT_CORRUPTED"
                )
                self._commands[command_id] = failed
                self._blocked = True
                raise CommandError("COMMAND_DRAFT_CORRUPTED")

            def validate_final() -> None:
                self.store.validate_serialized(prepared.kind, snapshot.path.read_bytes())
                final = self.store.write_snapshot(prepared.kind)
                if (
                    final.relative_path != relative
                    or final.revision.sha256 != prepared.after_hashes[relative]
                ):
                    raise CommandError("COMMAND_FINAL_VALIDATION_FAILED")

            def validate_before() -> None:
                latest = self.store.write_snapshot(prepared.kind)
                if (
                    latest.relative_path != relative
                    or latest.revision.sha256 != prepared.before_hashes[relative]
                ):
                    raise CommandError("RESOURCE_REVISION_CONFLICT")

            try:
                self._writer(
                    {snapshot.path: after},
                    precondition=validate_before,
                    validator=validate_final,
                )
            except Exception as error:
                if (
                    isinstance(error, AtomicWriteError)
                    and str(error.__cause__) == "RESOURCE_REVISION_CONFLICT"
                    and not error.rollback_failed
                ):
                    self._mark_conflict(prepared)
                    raise CommandError("RESOURCE_REVISION_CONFLICT") from error
                return self._raise_apply_failure(prepared, error)

            state = "restored" if prepared.restore_of else "applied"
            timestamp = self._format_time(self._now())
            audit_id = self._new_id("AUD")
            audit = self._audit_record(
                prepared,
                audit_id=audit_id,
                state=state,
                timestamp=timestamp,
            )
            try:
                self.journal.append(audit)
            except AuditError as error:
                self._rollback_after_audit_failure(prepared, snapshot.path, draft, error)
            record = self._record(
                prepared,
                state=state,
                audit_id=audit_id,
                applied_at=timestamp,
            )
            self._commands[command_id] = record
            if prepared.restore_of is not None:
                original = self._commands.get(prepared.restore_of)
                if isinstance(original, CommandRecord):
                    self._commands[prepared.restore_of] = replace(
                        original, restored_by=record.command_id
                    )
            return deepcopy(record)

    def cancel(self, command_id: str) -> CommandRecord:
        with self._lock:
            current = self._require_command(command_id)
            if current.state != "prepared":
                raise CommandError("COMMAND_STATE_INVALID")
            prepared = self._as_prepared(current)
            if self._now() >= self._parse_time(prepared.expires_at):
                record = self._record(
                    prepared, state="expired", error_code="COMMAND_EXPIRED"
                )
                self._commands[command_id] = record
                raise CommandError("COMMAND_EXPIRED")
            record = self._record(prepared, state="canceled")
            self._commands[command_id] = record
            return deepcopy(record)

    def restore(self, command_id: str) -> PreparedCommand:
        with self._lock:
            self._require_available()
            current = self._require_command(command_id)
            if not isinstance(current, CommandRecord) or current.state != "applied":
                raise CommandError("COMMAND_STATE_INVALID")
            if current.capability == "decision.append":
                raise CommandError("RESTORE_NOT_ALLOWED")
            if current.restored_by is not None:
                raise CommandError("RESTORE_ALREADY_APPLIED")
            original_draft = self._drafts[command_id]
            try:
                snapshot = self.store.write_snapshot(current.kind)
            except ResourceStoreError as error:
                raise CommandError("RESTORE_STATE_CONFLICT") from error
            relative = snapshot.relative_path
            if current.after_hashes.get(relative) != snapshot.revision.sha256:
                raise CommandError("RESTORE_STATE_CONFLICT")
            before = snapshot.source_bytes
            after = original_draft.before_bytes[relative]
            self.store.validate_serialized(current.kind, after)
            now = self._now()
            prepared = PreparedCommand(
                command_id=self._new_id("CMD"),
                capability="artifact.restore",
                kind=current.kind,
                resource_id=current.resource_id,
                expected_revisions={current.kind: snapshot.revision.sha256},
                before_hashes={relative: snapshot.revision.sha256},
                after_hashes={relative: hashlib.sha256(after).hexdigest()},
                changes={"restore_command_id": current.command_id},
                affected_files=(relative,),
                unified_diff=self._diff(relative, before, after),
                warnings=(),
                created_at=self._format_time(now),
                expires_at=self._format_time(now + self._ttl),
                restore_of=current.command_id,
            )
            self._commands[prepared.command_id] = prepared
            self._drafts[prepared.command_id] = _Draft(
                prepared, {relative: before}, {relative: after}
            )
            return deepcopy(prepared)

    def get(self, command_id: str) -> PreparedCommand | CommandRecord:
        with self._lock:
            return deepcopy(self._require_command(command_id))

    def _validate_payload(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(payload, Mapping) or set(payload) != {
            "capability",
            "kind",
            "resource_id",
            "expected_revision",
            "changes",
        }:
            raise CommandError("COMMAND_PAYLOAD_FIELDS_INVALID")
        normalized = dict(payload)
        for field in ("capability", "kind", "resource_id", "expected_revision"):
            value = normalized[field]
            if not isinstance(value, str) or not value or len(value) > 256:
                raise CommandError("COMMAND_PAYLOAD_INVALID")
        if COMMAND_ID_PATTERN.fullmatch(normalized["resource_id"]) is None:
            raise CommandError("RESOURCE_ID_INVALID")
        changes = normalized["changes"]
        if not isinstance(changes, dict):
            raise CommandError("COMMAND_CHANGES_INVALID")
        try:
            encoded = json.dumps(
                normalized, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).encode("utf-8")
        except (TypeError, ValueError, UnicodeError) as error:
            raise CommandError("COMMAND_PAYLOAD_INVALID") from error
        if len(encoded) > MAX_COMMAND_PAYLOAD_BYTES:
            raise CommandError("COMMAND_PAYLOAD_TOO_LARGE")
        normalized["changes"] = deepcopy(changes)
        return normalized

    def _mutated_records(
        self,
        capability: str,
        id_field: str,
        resource_id: str,
        changes: dict[str, Any],
        source_records: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        records = deepcopy(source_records)
        if capability == "work.transition":
            if not changes or not set(changes).issubset(WORK_TRANSITION_FIELDS):
                raise CommandError("COMMAND_CHANGES_INVALID")
            if "status" not in changes:
                raise CommandError("WORK_STATUS_REQUIRED")
            if any(not isinstance(value, str) for value in changes.values()):
                raise CommandError("COMMAND_CHANGES_INVALID")
            index = self._record_index(records, id_field, resource_id)
            current = records[index]
            target = changes["status"]
            if target not in WORK_STATES:
                raise CommandError("WORK_STATUS_INVALID")
            if target not in WORK_TRANSITIONS.get(current.get("status", ""), frozenset()):
                raise CommandError("WORK_TRANSITION_INVALID")
            updated = {**current, **changes}
            if target in {"in_progress", "complete"} and (
                not updated.get("owner") or not updated.get("reviewer")
            ):
                raise CommandError("WORK_ASSIGNMENT_REQUIRED")
            if target == "complete":
                self._require_complete_dependencies(updated, records, id_field)
            records[index] = updated
            return records
        if capability == "decision.append":
            if any(record[id_field] == resource_id for record in records):
                raise CommandError("RESOURCE_ID_DUPLICATED")
            policy = self.registry.policy("decisions")
            if set(changes) != set(policy.mutable_fields) or any(
                not isinstance(value, str) for value in changes.values()
            ):
                raise CommandError("COMMAND_CHANGES_INVALID")
            predecessor = changes.get("changes_decision_id")
            if not predecessor or not any(
                record[id_field] == predecessor for record in records
            ):
                raise CommandError("DECISION_PREDECESSOR_NOT_FOUND")
            if changes.get("status") == "accepted" and any(
                not changes.get(field)
                for field in ("owner", "reviewer", "source_artifact", "approved_at")
            ):
                raise CommandError("DECISION_ACCEPTANCE_EVIDENCE_REQUIRED")
            records.append({id_field: resource_id, **changes})
            return records
        raise CommandError("COMMAND_CAPABILITY_NOT_IMPLEMENTED")

    def _require_complete_dependencies(
        self,
        record: dict[str, Any],
        records: list[dict[str, Any]],
        id_field: str,
    ) -> None:
        by_id = {item[id_field]: item for item in records}
        dependencies = str(record.get("depends_on", "")).strip()
        if not dependencies or dependencies.lower() == "none":
            return
        for dependency in dependencies.split("|"):
            linked = by_id.get(dependency.strip())
            if linked is None:
                raise CommandError("WORK_DEPENDENCY_NOT_FOUND")
            if linked.get("status") != "complete":
                raise CommandError("WORK_DEPENDENCY_INCOMPLETE")

    @staticmethod
    def _record_index(
        records: list[dict[str, Any]], id_field: str, resource_id: str
    ) -> int:
        for index, record in enumerate(records):
            if record.get(id_field) == resource_id:
                return index
        raise CommandError("RESOURCE_NOT_FOUND")

    def _new_prepared(
        self,
        *,
        capability: str,
        kind: str,
        resource_id: str,
        changes: dict[str, Any],
        snapshot: ResourceWriteSnapshot,
        after: bytes,
    ) -> PreparedCommand:
        now = self._now()
        relative = snapshot.relative_path
        return PreparedCommand(
            command_id=self._new_id("CMD"),
            capability=capability,
            kind=kind,
            resource_id=resource_id,
            expected_revisions={kind: snapshot.revision.sha256},
            before_hashes={relative: snapshot.revision.sha256},
            after_hashes={relative: hashlib.sha256(after).hexdigest()},
            changes=deepcopy(changes),
            affected_files=(relative,),
            unified_diff=self._diff(relative, snapshot.source_bytes, after),
            warnings=(),
            created_at=self._format_time(now),
            expires_at=self._format_time(now + self._ttl),
        )

    def _diff(self, relative: str, before: bytes, after: bytes) -> str:
        try:
            before_text = before.decode("utf-8").splitlines(keepends=True)
            after_text = after.decode("utf-8").splitlines(keepends=True)
        except UnicodeError as error:
            raise CommandError("COMMAND_DIFF_ENCODING_INVALID") from error
        diff = "".join(
            difflib.unified_diff(
                before_text,
                after_text,
                fromfile=f"a/{relative}",
                tofile=f"b/{relative}",
                lineterm="\n",
            )
        )
        if len(diff.encode("utf-8")) > MAX_COMMAND_DIFF_BYTES:
            raise CommandError("COMMAND_DIFF_TOO_LARGE")
        return diff

    def _raise_apply_failure(
        self, prepared: PreparedCommand, error: Exception
    ) -> CommandRecord:
        code = self._error_code(error)
        rollback_failed = isinstance(error, AtomicWriteError) and error.rollback_failed
        if rollback_failed:
            self._blocked = True
        audit_state = "failed" if rollback_failed else "rolled_back"
        audit_id = self._new_id("AUD")
        record = self._record(
            prepared,
            state="failed",
            audit_id=audit_id,
            error_code=code,
        )
        try:
            self.journal.append(
                self._audit_record(
                    prepared,
                    audit_id=audit_id,
                    state=audit_state,
                    timestamp=self._format_time(self._now()),
                    error_code=code,
                )
            )
        except AuditError:
            self._blocked = True
            record = replace(record, audit_id=None, error_code="AUDIT_APPEND_FAILED")
            self._commands[prepared.command_id] = record
            raise CommandError("AUDIT_APPEND_FAILED") from error
        self._commands[prepared.command_id] = record
        raise CommandError(code) from error

    def _rollback_after_audit_failure(
        self,
        prepared: PreparedCommand,
        path: Path,
        draft: _Draft,
        audit_error: AuditError,
    ) -> None:
        relative = prepared.affected_files[0]

        def validate_rollback() -> None:
            current = self.store.write_snapshot(prepared.kind)
            if current.revision.sha256 != prepared.before_hashes[relative]:
                raise CommandError("COMMAND_AUDIT_ROLLBACK_INVALID")

        try:
            self._writer(
                {path: draft.before_bytes[relative]}, validator=validate_rollback
            )
        except Exception as rollback_error:
            self._blocked = True
            failed = self._record(
                prepared, state="failed", error_code="ATOMIC_ROLLBACK_FAILED"
            )
            self._commands[prepared.command_id] = failed
            raise CommandError("ATOMIC_ROLLBACK_FAILED") from rollback_error
        failed = self._record(
            prepared, state="failed", error_code="AUDIT_APPEND_FAILED"
        )
        self._commands[prepared.command_id] = failed
        raise CommandError("AUDIT_APPEND_FAILED") from audit_error

    def _audit_record(
        self,
        prepared: PreparedCommand,
        *,
        audit_id: str,
        state: str,
        timestamp: str,
        error_code: Optional[str] = None,
    ) -> dict[str, Any]:
        return {
            "audit_id": audit_id,
            "command_id": prepared.command_id,
            "capability": prepared.capability,
            "timestamp": timestamp,
            "actor": "local-project-owner",
            "state": state,
            "error_code": error_code,
            "expected_revisions": prepared.expected_revisions,
            "before_hashes": prepared.before_hashes,
            "after_hashes": prepared.after_hashes,
            "validated_payload": {
                "kind": prepared.kind,
                "resource_id": prepared.resource_id,
                "changes": prepared.changes,
            },
            "affected_resources": [
                {"kind": prepared.kind, "resource_id": prepared.resource_id}
            ],
            "affected_files": list(prepared.affected_files),
            "diff_summary": prepared.unified_diff[:2048],
            "validation_results": ["authority", "schema", "revision", "final-state"],
            "restore_of": prepared.restore_of,
        }

    def _mark_conflict(self, prepared: PreparedCommand) -> None:
        self._commands[prepared.command_id] = self._record(
            prepared, state="conflict", error_code="RESOURCE_REVISION_CONFLICT"
        )

    def _require_available(self) -> None:
        if self._blocked:
            raise CommandError("COMMAND_SERVICE_BLOCKED")

    def _require_command(self, command_id: str) -> PreparedCommand | CommandRecord:
        if not isinstance(command_id, str) or COMMAND_ID_PATTERN.fullmatch(command_id) is None:
            raise CommandError("COMMAND_ID_INVALID")
        try:
            return self._commands[command_id]
        except KeyError as error:
            raise CommandError("COMMAND_NOT_FOUND") from error

    @staticmethod
    def _as_prepared(record: PreparedCommand | CommandRecord) -> PreparedCommand:
        values = asdict(record)
        for field in ("audit_id", "error_code", "applied_at", "restored_by"):
            values.pop(field, None)
        return PreparedCommand(**values)

    @staticmethod
    def _record(prepared: PreparedCommand, **changes: Any) -> CommandRecord:
        values = prepared.to_dict()
        values.update(changes)
        return CommandRecord(**values)

    def _new_id(self, prefix: str) -> str:
        identifier = self._id_factory(prefix)
        if not isinstance(identifier, str) or COMMAND_ID_PATTERN.fullmatch(identifier) is None:
            raise CommandError("COMMAND_ID_GENERATION_FAILED")
        if identifier in self._commands:
            raise CommandError("COMMAND_ID_GENERATION_FAILED")
        return identifier

    def _now(self) -> datetime:
        value = self._clock()
        if not isinstance(value, datetime) or value.tzinfo is None:
            raise CommandError("COMMAND_CLOCK_INVALID")
        return value.astimezone(timezone.utc)

    @staticmethod
    def _format_time(value: datetime) -> str:
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

    @staticmethod
    def _parse_time(value: str) -> datetime:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as error:
            raise CommandError("COMMAND_TIME_INVALID") from error

    @staticmethod
    def _error_code(error: Exception) -> str:
        if isinstance(error, AtomicWriteError):
            return error.code
        if isinstance(error, (CommandError, ResourceStoreError, AuditError)):
            return str(error) or type(error).__name__
        return "COMMAND_APPLY_FAILED"
