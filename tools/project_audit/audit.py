from __future__ import annotations

import hashlib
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

    def __init__(self, code: str, *, rollback_failed: bool = False):
        super().__init__(code)
        self.code = code
        self.rollback_failed = rollback_failed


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
        self._validate_path(allow_missing=True)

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
            created = False
            wrote = False
            metadata: os.stat_result | None = None
            prefix_hash = b""
            durable_committed = False
            failure: AuditError | None = None
            failure_cause: Exception | None = None
            try:
                parent_descriptor = self._open_parent()
                descriptor, created = self._open_append_descriptor(parent_descriptor)
                self._lock_file(descriptor)
                records, metadata, prefix_hash = self._validated_snapshot(
                    descriptor, None
                )
                if any(record.get("audit_id") == audit_id for record in records):
                    raise AuditError("AUDIT_ID_DUPLICATED")
                if metadata.st_size + len(encoded) > MAX_AUDIT_READ_BYTES:
                    raise AuditError("AUDIT_HISTORY_TOO_LARGE")
                self._require_same_path(descriptor)
                self._require_unchanged_prefix(descriptor, metadata, prefix_hash)
                os.lseek(descriptor, 0, os.SEEK_END)
                view = memoryview(encoded)
                while view:
                    written = os.write(descriptor, view)
                    if written <= 0:
                        raise OSError("short audit write")
                    wrote = True
                    view = view[written:]
                os.fsync(descriptor)
                self._require_exact_append(
                    descriptor, metadata, prefix_hash, encoded
                )
                self._require_same_path(descriptor)
                if created:
                    os.fsync(parent_descriptor)
                durable_committed = True
            except Exception as error:
                if isinstance(error, AuditError):
                    failure = error
                else:
                    failure = AuditError("AUDIT_APPEND_FAILED")
                    failure_cause = error
                if (wrote or created) and metadata is not None:
                    try:
                        self._rollback_append(
                            descriptor,
                            parent_descriptor,
                            metadata,
                            prefix_hash,
                            created=created,
                        )
                    except Exception as rollback_error:
                        failure = AuditError(
                            "AUDIT_APPEND_ROLLBACK_FAILED", rollback_failed=True
                        )
                        failure_cause = rollback_error
            finally:
                cleanup_errors = [
                    error
                    for error in (
                        self._close_best_effort(descriptor),
                        self._close_best_effort(parent_descriptor),
                    )
                    if error is not None
                ]
            if failure is not None:
                if failure_cause is not None:
                    raise failure from failure_cause
                raise failure
            if durable_committed:
                return normalized
            if cleanup_errors and wrote:
                raise AuditError(
                    "AUDIT_APPEND_ROLLBACK_FAILED", rollback_failed=True
                )
            if cleanup_errors:
                raise AuditError("AUDIT_APPEND_FAILED")
            if wrote:
                raise AuditError(
                    "AUDIT_APPEND_ROLLBACK_FAILED", rollback_failed=True
                )
            raise AuditError("AUDIT_APPEND_FAILED")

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
        if not self._validate_path(allow_missing=True):
            return []
        descriptor = -1
        try:
            descriptor = self._open_file(os.O_RDONLY)
            return self._read_tail_descriptor(descriptor, limit)
        except FileNotFoundError:
            return []
        except AuditError:
            raise
        except OSError as error:
            raise AuditError("AUDIT_READ_FAILED") from error
        finally:
            self._close_best_effort(descriptor)

    def _read_tail_descriptor(
        self, descriptor: int, limit: int | None
    ) -> list[dict[str, Any]]:
        records, _, _ = self._validated_snapshot(descriptor, limit)
        return records

    def _validated_snapshot(
        self, descriptor: int, limit: int | None
    ) -> tuple[list[dict[str, Any]], os.stat_result, bytes]:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise AuditError("AUDIT_PATH_INVALID")
        size = metadata.st_size
        if size > MAX_AUDIT_READ_BYTES:
            raise AuditError("AUDIT_HISTORY_TOO_LARGE")
        prefix = self._pread_exact(descriptor, size, 0)
        stable = os.fstat(descriptor)
        if self._metadata_signature(stable) != self._metadata_signature(metadata):
            self._require_same_path(descriptor)
            raise AuditError("AUDIT_INTEGRITY_CHANGED")
        records = self._decode_history(prefix, limit)
        validated = os.fstat(descriptor)
        if self._metadata_signature(validated) != self._metadata_signature(stable):
            self._require_same_path(descriptor)
            raise AuditError("AUDIT_INTEGRITY_CHANGED")
        return records, validated, hashlib.sha256(prefix).digest()

    def _decode_history(
        self, prefix: bytes, limit: int | None
    ) -> list[dict[str, Any]]:
        if not prefix:
            return []
        if not prefix.endswith(b"\n"):
            raise AuditError("AUDIT_HISTORY_INVALID")
        newest: list[dict[str, Any]] = []
        seen: set[str] = set()
        for line in reversed(prefix[:-1].split(b"\n")):
            record, audit_id = self._decode_history_line(line)
            if audit_id in seen:
                raise AuditError("AUDIT_HISTORY_INVALID")
            seen.add(audit_id)
            if limit is None or len(newest) < limit:
                newest.append(record)
        return list(reversed(newest))

    @staticmethod
    def _pread_exact(descriptor: int, size: int, offset: int) -> bytes:
        chunks: list[bytes] = []
        remaining = size
        position = offset
        while remaining:
            chunk = os.pread(descriptor, min(65_536, remaining), position)
            if not chunk:
                raise AuditError("AUDIT_INTEGRITY_CHANGED")
            chunks.append(chunk)
            amount = len(chunk)
            remaining -= amount
            position += amount
        return b"".join(chunks)

    @staticmethod
    def _metadata_signature(metadata: os.stat_result) -> tuple[int, ...]:
        return (
            metadata.st_dev,
            metadata.st_ino,
            stat.S_IFMT(metadata.st_mode),
            metadata.st_size,
            metadata.st_mtime_ns,
            metadata.st_ctime_ns,
        )

    def _require_unchanged_prefix(
        self,
        descriptor: int,
        initial: os.stat_result,
        prefix_hash: bytes,
    ) -> None:
        before = os.fstat(descriptor)
        if self._metadata_signature(before) != self._metadata_signature(initial):
            raise AuditError("AUDIT_INTEGRITY_CHANGED")
        prefix = self._pread_exact(descriptor, initial.st_size, 0)
        after = os.fstat(descriptor)
        if (
            self._metadata_signature(after) != self._metadata_signature(initial)
            or hashlib.sha256(prefix).digest() != prefix_hash
        ):
            raise AuditError("AUDIT_INTEGRITY_CHANGED")

    def _require_exact_append(
        self,
        descriptor: int,
        initial: os.stat_result,
        prefix_hash: bytes,
        encoded: bytes,
    ) -> None:
        before = os.fstat(descriptor)
        expected_size = initial.st_size + len(encoded)
        if (
            not stat.S_ISREG(before.st_mode)
            or (before.st_dev, before.st_ino) != (initial.st_dev, initial.st_ino)
            or before.st_size != expected_size
        ):
            raise AuditError("AUDIT_INTEGRITY_CHANGED")
        prefix = self._pread_exact(descriptor, initial.st_size, 0)
        suffix = self._pread_exact(descriptor, len(encoded), initial.st_size)
        after = os.fstat(descriptor)
        if (
            self._metadata_signature(after) != self._metadata_signature(before)
            or hashlib.sha256(prefix).digest() != prefix_hash
            or suffix != encoded
        ):
            raise AuditError("AUDIT_INTEGRITY_CHANGED")

    def _rollback_append(
        self,
        descriptor: int,
        parent_descriptor: int,
        initial: os.stat_result,
        prefix_hash: bytes,
        *,
        created: bool,
    ) -> None:
        os.ftruncate(descriptor, initial.st_size)
        os.fsync(descriptor)
        current = os.fstat(descriptor)
        if (
            not stat.S_ISREG(current.st_mode)
            or (current.st_dev, current.st_ino) != (initial.st_dev, initial.st_ino)
            or current.st_size != initial.st_size
        ):
            raise AuditError("AUDIT_APPEND_ROLLBACK_FAILED", rollback_failed=True)
        prefix = self._pread_exact(descriptor, initial.st_size, 0)
        stable = os.fstat(descriptor)
        if (
            self._metadata_signature(stable) != self._metadata_signature(current)
            or hashlib.sha256(prefix).digest() != prefix_hash
        ):
            raise AuditError("AUDIT_APPEND_ROLLBACK_FAILED", rollback_failed=True)
        self._require_same_path(descriptor)
        if created:
            installed = os.stat(
                self._relative.name,
                dir_fd=parent_descriptor,
                follow_symlinks=False,
            )
            if (installed.st_dev, installed.st_ino) != (
                initial.st_dev,
                initial.st_ino,
            ):
                raise AuditError(
                    "AUDIT_APPEND_ROLLBACK_FAILED", rollback_failed=True
                )
            os.unlink(self._relative.name, dir_fd=parent_descriptor)
            os.fsync(parent_descriptor)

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

    def _validate_path(self, *, allow_missing: bool) -> bool:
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
                return True
            if not allow_missing:
                raise AuditError("AUDIT_PATH_INVALID")
            return False
        except AuditError:
            raise
        except OSError as error:
            raise AuditError("AUDIT_PATH_INVALID") from error
        finally:
            self._close_best_effort(parent_descriptor)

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
                    self._close_best_effort(child)
                    raise AuditError("AUDIT_PATH_INVALID")
                self._close_best_effort(descriptor)
                descriptor = child
            return descriptor
        except Exception:
            self._close_best_effort(descriptor)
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
                self._close_best_effort(descriptor)
                raise AuditError("AUDIT_PATH_INVALID")
            return descriptor
        finally:
            self._close_best_effort(parent_descriptor)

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
            self._close_best_effort(descriptor)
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
            self._close_best_effort(parent_descriptor)

    @staticmethod
    def _close_best_effort(descriptor: int) -> OSError | None:
        if descriptor < 0:
            return None
        try:
            os.close(descriptor)
        except OSError as error:
            return error
        return None
