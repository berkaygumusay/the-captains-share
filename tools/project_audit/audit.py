from __future__ import annotations

import json
import os
import re
import stat
import threading
from pathlib import Path
from typing import Any, Mapping

try:
    import fcntl
except ImportError:  # pragma: no cover - unavailable on Windows
    fcntl = None  # type: ignore[assignment]


MAX_AUDIT_RECORD_BYTES = 65_536
MAX_AUDIT_READ_BYTES = 8_388_608
MAX_AUDIT_LIST_RECORDS = 200
AUDIT_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
AUDIT_STATES = frozenset({"applied", "restored", "rolled_back", "failed"})


class AuditError(ValueError):
    """The append-only project command journal is invalid or unavailable."""


class AuditJournal:
    def __init__(self, path: Path, *, root: Path):
        try:
            self.root = Path(root).resolve(strict=True)
            requested = Path(path)
            if not requested.is_absolute():
                requested = self.root / requested
            if requested.is_symlink():
                raise AuditError("AUDIT_PATH_INVALID")
            self.path = requested.parent.resolve(strict=True) / requested.name
            self._relative = self.path.relative_to(self.root)
            if not self._relative.parts or self._relative.name in {"", ".", ".."}:
                raise AuditError("AUDIT_PATH_INVALID")
        except AuditError:
            raise
        except (FileNotFoundError, OSError, ValueError) as error:
            raise AuditError("AUDIT_PATH_INVALID") from error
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
            parent_descriptor = -1
            descriptor = -1
            try:
                parent_descriptor = self._open_parent()
                descriptor, created = self._open_append_descriptor(parent_descriptor)
                self._lock_file(descriptor)
                records = self._read_tail_descriptor(descriptor, None)
                if any(record.get("audit_id") == audit_id for record in records):
                    raise AuditError("AUDIT_ID_DUPLICATED")
                metadata = os.fstat(descriptor)
                if metadata.st_size + len(encoded) > MAX_AUDIT_READ_BYTES:
                    raise AuditError("AUDIT_HISTORY_TOO_LARGE")
                self._require_same_path(descriptor)
                os.lseek(descriptor, 0, os.SEEK_END)
                view = memoryview(encoded)
                while view:
                    written = os.write(descriptor, view)
                    if written <= 0:
                        raise OSError("short audit write")
                    view = view[written:]
                os.fsync(descriptor)
                self._require_same_path(descriptor)
                if created:
                    os.fsync(parent_descriptor)
            except AuditError:
                raise
            except OSError as error:
                raise AuditError("AUDIT_APPEND_FAILED") from error
            finally:
                if descriptor >= 0:
                    os.close(descriptor)
                if parent_descriptor >= 0:
                    os.close(parent_descriptor)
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
            descriptor = self._open_file(os.O_RDONLY)
            return self._read_tail_descriptor(descriptor, limit)
        except AuditError:
            raise
        except OSError as error:
            raise AuditError("AUDIT_READ_FAILED") from error
        finally:
            if descriptor >= 0:
                os.close(descriptor)

    def _read_tail_descriptor(
        self, descriptor: int, limit: int | None
    ) -> list[dict[str, Any]]:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise AuditError("AUDIT_PATH_INVALID")
        size = metadata.st_size
        if size == 0:
            return []
        if size > MAX_AUDIT_READ_BYTES:
            raise AuditError("AUDIT_HISTORY_TOO_LARGE")
        if os.pread(descriptor, 1, size - 1) != b"\n":
            raise AuditError("AUDIT_HISTORY_INVALID")
        newest: list[dict[str, Any]] = []
        seen: set[str] = set()
        for line in self._reverse_lines(descriptor, size):
            record, audit_id = self._decode_history_line(line)
            if audit_id in seen:
                raise AuditError("AUDIT_HISTORY_INVALID")
            seen.add(audit_id)
            if limit is None or len(newest) < limit:
                newest.append(record)
        return list(reversed(newest))

    @staticmethod
    def _reverse_lines(descriptor: int, size: int):
        position = size
        carry = b""
        skip_terminal_empty = True
        while position > 0:
            amount = min(65_536, position)
            position -= amount
            block = os.pread(descriptor, amount, position) + carry
            parts = block.split(b"\n")
            carry = parts[0]
            for line in reversed(parts[1:]):
                if skip_terminal_empty:
                    skip_terminal_empty = False
                    if line == b"":
                        continue
                yield line
        yield carry

    def _decode_history_line(self, line: bytes) -> tuple[dict[str, Any], str]:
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
            raise AuditError("AUDIT_HISTORY_INVALID") from error
        return record, audit_id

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
        parent_descriptor = -1
        try:
            parent_descriptor = self._open_parent()
            try:
                metadata = os.stat(
                    self._relative.name,
                    dir_fd=parent_descriptor,
                    follow_symlinks=False,
                )
            except FileNotFoundError:
                metadata = None
            if metadata is not None:
                if not stat.S_ISREG(metadata.st_mode):
                    raise AuditError("AUDIT_PATH_INVALID")
            elif create:
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
                if hasattr(os, "O_NOFOLLOW"):
                    flags |= os.O_NOFOLLOW
                descriptor = os.open(
                    self._relative.name,
                    flags,
                    0o600,
                    dir_fd=parent_descriptor,
                )
                os.close(descriptor)
            else:
                raise AuditError("AUDIT_PATH_INVALID")
        except AuditError:
            raise
        except OSError as error:
            raise AuditError("AUDIT_PATH_INVALID") from error
        finally:
            if parent_descriptor >= 0:
                os.close(parent_descriptor)

    def _open_parent(self) -> int:
        flags = os.O_RDONLY
        if hasattr(os, "O_DIRECTORY"):
            flags |= os.O_DIRECTORY
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(self.root, flags)
        try:
            for part in self._relative.parent.parts:
                if part in {"", "."}:
                    continue
                child = os.open(part, flags, dir_fd=descriptor)
                metadata = os.fstat(child)
                if not stat.S_ISDIR(metadata.st_mode):
                    os.close(child)
                    raise AuditError("AUDIT_PATH_INVALID")
                os.close(descriptor)
                descriptor = child
            return descriptor
        except Exception:
            os.close(descriptor)
            raise

    def _open_file(self, flags: int, *, mode: int = 0o600) -> int:
        parent_descriptor = self._open_parent()
        try:
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            descriptor = os.open(
                self._relative.name,
                flags,
                mode,
                dir_fd=parent_descriptor,
            )
            metadata = os.fstat(descriptor)
            if not stat.S_ISREG(metadata.st_mode):
                os.close(descriptor)
                raise AuditError("AUDIT_PATH_INVALID")
            return descriptor
        finally:
            os.close(parent_descriptor)

    def _open_append_descriptor(self, parent_descriptor: int) -> tuple[int, bool]:
        flags = os.O_RDWR
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        try:
            descriptor = os.open(
                self._relative.name,
                flags,
                dir_fd=parent_descriptor,
            )
            created = False
        except FileNotFoundError:
            descriptor = os.open(
                self._relative.name,
                flags | os.O_CREAT | os.O_EXCL,
                0o600,
                dir_fd=parent_descriptor,
            )
            created = True
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            os.close(descriptor)
            raise AuditError("AUDIT_PATH_INVALID")
        return descriptor, created

    @staticmethod
    def _lock_file(descriptor: int) -> None:
        if fcntl is not None:
            fcntl.flock(descriptor, fcntl.LOCK_EX)

    def _require_same_path(self, descriptor: int) -> None:
        parent_descriptor = -1
        try:
            parent_descriptor = self._open_parent()
            current = os.stat(
                self._relative.name,
                dir_fd=parent_descriptor,
                follow_symlinks=False,
            )
            opened = os.fstat(descriptor)
            if (
                not stat.S_ISREG(current.st_mode)
                or (current.st_dev, current.st_ino) != (opened.st_dev, opened.st_ino)
            ):
                raise AuditError("AUDIT_PATH_CHANGED")
        except AuditError:
            raise
        except OSError as error:
            raise AuditError("AUDIT_PATH_CHANGED") from error
        finally:
            if parent_descriptor >= 0:
                os.close(parent_descriptor)
