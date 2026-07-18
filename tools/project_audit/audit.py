from __future__ import annotations

import json
import os
import re
import stat
import threading
from pathlib import Path
from typing import Any, Mapping


MAX_AUDIT_RECORD_BYTES = 65_536
MAX_AUDIT_READ_BYTES = 8_388_608
MAX_AUDIT_LIST_RECORDS = 200
AUDIT_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
AUDIT_STATES = frozenset({"applied", "restored", "rolled_back", "failed"})


class AuditError(ValueError):
    """The append-only project command journal is invalid or unavailable."""


class AuditJournal:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.RLock()
        self._validate_path(create=True)

    def append(self, record: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(record, Mapping):
            raise AuditError("AUDIT_RECORD_INVALID")
        normalized = dict(record)
        audit_id = self._validate_record(normalized, append=True)
        try:
            encoded = (
                json.dumps(
                    normalized,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                    allow_nan=False,
                )
                + "\n"
            ).encode("utf-8")
        except (TypeError, ValueError, UnicodeError) as error:
            raise AuditError("AUDIT_RECORD_INVALID") from error
        if len(encoded) > MAX_AUDIT_RECORD_BYTES:
            raise AuditError("AUDIT_RECORD_TOO_LARGE")

        with self._lock:
            self._validate_path(create=True)
            if self._find(audit_id) is not None:
                raise AuditError("AUDIT_ID_DUPLICATED")
            flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            try:
                descriptor = os.open(self.path, flags, 0o600)
                try:
                    mode = os.fstat(descriptor).st_mode
                    if not stat.S_ISREG(mode):
                        raise AuditError("AUDIT_PATH_INVALID")
                    view = memoryview(encoded)
                    while view:
                        written = os.write(descriptor, view)
                        if written <= 0:
                            raise OSError("short audit write")
                        view = view[written:]
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
            except AuditError:
                raise
            except OSError as error:
                raise AuditError("AUDIT_APPEND_FAILED") from error
        return normalized

    def list(self, *, limit: int = MAX_AUDIT_LIST_RECORDS) -> list[dict[str, Any]]:
        if type(limit) is not int or limit <= 0 or limit > MAX_AUDIT_LIST_RECORDS:
            raise AuditError("AUDIT_LIMIT_INVALID")
        with self._lock:
            return list(reversed(self._read_tail(limit)))

    def get(self, audit_id: str) -> dict[str, Any]:
        if not isinstance(audit_id, str) or AUDIT_ID_PATTERN.fullmatch(audit_id) is None:
            raise AuditError("AUDIT_ID_INVALID")
        with self._lock:
            record = self._find(audit_id)
        if record is None:
            raise AuditError("AUDIT_NOT_FOUND")
        return record

    def _find(self, audit_id: str) -> dict[str, Any] | None:
        for record in reversed(self._read_tail(None)):
            if record.get("audit_id") == audit_id:
                return record
        return None

    def _read_tail(self, limit: int | None) -> list[dict[str, Any]]:
        self._validate_path(create=False)
        descriptor = -1
        try:
            flags = os.O_RDONLY
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            descriptor = os.open(self.path, flags)
            metadata = os.fstat(descriptor)
            if not stat.S_ISREG(metadata.st_mode):
                raise AuditError("AUDIT_PATH_INVALID")
            size = metadata.st_size
            if size == 0:
                return []
            if size > MAX_AUDIT_READ_BYTES:
                raise AuditError("AUDIT_HISTORY_TOO_LARGE")
            with os.fdopen(descriptor, "rb") as handle:
                descriptor = -1
                raw = handle.read(MAX_AUDIT_READ_BYTES)
        except AuditError:
            raise
        except OSError as error:
            raise AuditError("AUDIT_READ_FAILED") from error
        finally:
            if descriptor >= 0:
                os.close(descriptor)
        if not raw.endswith(b"\n"):
            raise AuditError("AUDIT_HISTORY_INVALID")
        lines = raw.splitlines()
        if limit is not None:
            lines = lines[-limit:]
        records: list[dict[str, Any]] = []
        seen: set[str] = set()
        for line in lines:
            if not line or len(line) + 1 > MAX_AUDIT_RECORD_BYTES:
                raise AuditError("AUDIT_HISTORY_INVALID")
            try:
                record = json.loads(
                    line.decode("utf-8"),
                    object_pairs_hook=self._unique_object,
                    parse_constant=self._reject_constant,
                )
            except (UnicodeError, json.JSONDecodeError, ValueError) as error:
                raise AuditError("AUDIT_HISTORY_INVALID") from error
            if not isinstance(record, dict):
                raise AuditError("AUDIT_HISTORY_INVALID")
            try:
                audit_id = self._validate_record(record, append=False)
            except AuditError as error:
                raise AuditError("AUDIT_HISTORY_INVALID")
            if audit_id in seen:
                raise AuditError("AUDIT_HISTORY_INVALID")
            seen.add(audit_id)
            records.append(record)
        return records

    @staticmethod
    def _validate_record(record: dict[str, Any], *, append: bool) -> str:
        required = ("audit_id", "command_id", "capability", "timestamp", "state")
        if any(not isinstance(record.get(field), str) or not record[field] for field in required):
            raise AuditError("AUDIT_RECORD_INVALID")
        audit_id = record["audit_id"]
        if AUDIT_ID_PATTERN.fullmatch(audit_id) is None:
            raise AuditError("AUDIT_ID_INVALID" if append else "AUDIT_RECORD_INVALID")
        if record["state"] not in AUDIT_STATES:
            raise AuditError("AUDIT_RECORD_INVALID")
        return audit_id

    @staticmethod
    def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    @staticmethod
    def _reject_constant(value: str) -> None:
        raise ValueError(f"invalid JSON constant: {value}")

    def _validate_path(self, *, create: bool) -> None:
        try:
            parent = self.path.parent
            if not parent.resolve(strict=True).is_dir():
                raise AuditError("AUDIT_PATH_INVALID")
            if self.path.exists() or self.path.is_symlink():
                mode = self.path.lstat().st_mode
                if self.path.is_symlink() or not stat.S_ISREG(mode):
                    raise AuditError("AUDIT_PATH_INVALID")
            elif create:
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
                if hasattr(os, "O_NOFOLLOW"):
                    flags |= os.O_NOFOLLOW
                descriptor = os.open(self.path, flags, 0o600)
                os.close(descriptor)
            else:
                raise AuditError("AUDIT_PATH_INVALID")
        except AuditError:
            raise
        except OSError as error:
            raise AuditError("AUDIT_PATH_INVALID") from error
