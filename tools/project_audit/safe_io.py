from __future__ import annotations

import os
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping, Optional


MAX_ATOMIC_ORIGINAL_BYTES = 16_777_216


class AtomicWriteError(OSError):
    """A group of file replacements could not be completed atomically."""

    def __init__(
        self,
        code: str,
        *,
        rollback_failures: tuple[Path, ...] = (),
        cleanup_failures: tuple[Path, ...] = (),
    ):
        super().__init__(code)
        self.code = code
        self.rollback_failures = rollback_failures
        self.cleanup_failures = cleanup_failures

    @property
    def rollback_failed(self) -> bool:
        return bool(self.rollback_failures)

    @property
    def cleanup_failed(self) -> bool:
        return bool(self.cleanup_failures)


@dataclass(frozen=True)
class LimitedBytes:
    data: bytes
    total_size: int
    truncated: bool


@dataclass(frozen=True)
class AtomicWriteResult:
    replaced: tuple[Path, ...]
    rolled_back: bool
    cleanup_failures: tuple[Path, ...] = ()

    @property
    def cleanup_failed(self) -> bool:
        return bool(self.cleanup_failures)


def read_limited_bytes(path: Path, limit: int) -> LimitedBytes:
    if limit <= 0:
        raise ValueError("READ_LIMIT_INVALID")
    total_size = path.stat().st_size
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    return LimitedBytes(data[:limit], total_size, len(data) > limit or total_size > limit)


def read_exact_regular_bytes(path: Path, limit: int) -> bytes:
    data, _ = _read_exact_regular(path, limit)
    return data


def _read_exact_regular(path: Path, limit: int) -> tuple[bytes, os.stat_result]:
    if type(limit) is not int or limit <= 0:
        raise ValueError("READ_LIMIT_INVALID")
    descriptor = -1
    try:
        flags = os.O_RDONLY
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(Path(path), flags)
        before = os.fstat(descriptor)
        if not stat.S_ISREG(before.st_mode):
            raise AtomicWriteError("ATOMIC_TARGET_INVALID")
        if before.st_size > limit:
            raise AtomicWriteError("ATOMIC_TARGET_TOO_LARGE")
        chunks: list[bytes] = []
        total = 0
        while total <= limit:
            chunk = os.read(descriptor, min(65_536, limit + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        if total > limit:
            raise AtomicWriteError("ATOMIC_TARGET_TOO_LARGE")
        after = os.fstat(descriptor)
        identity_before = (
            before.st_dev,
            before.st_ino,
            before.st_size,
            before.st_mtime_ns,
            before.st_ctime_ns,
        )
        identity_after = (
            after.st_dev,
            after.st_ino,
            after.st_size,
            after.st_mtime_ns,
            after.st_ctime_ns,
        )
        data = b"".join(chunks)
        if identity_after != identity_before or len(data) != before.st_size:
            raise AtomicWriteError("ATOMIC_TARGET_CHANGED")
        return data, before
    except AtomicWriteError:
        raise
    except OSError as error:
        raise AtomicWriteError("ATOMIC_TARGET_INVALID") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def atomic_replace_many(
    changes: Mapping[Path, bytes],
    *,
    replacer: Callable[[Path, Path], None] = os.replace,
    precondition: Optional[Callable[[], None]] = None,
    validator: Optional[Callable[[], None]] = None,
    max_original_bytes: int = MAX_ATOMIC_ORIGINAL_BYTES,
) -> AtomicWriteResult:
    ordered = [
        (Path(path), content)
        for path, content in sorted(changes.items(), key=lambda item: str(item[0]))
    ]
    if not ordered:
        return AtomicWriteResult((), False)
    originals: dict[Path, bytes] = {}
    modes: dict[Path, int] = {}
    staged: dict[Path, Path] = {}
    replaced: list[Path] = []
    primary_error: Exception | None = None
    rollback_failures: list[Path] = []
    cleanup_failures: list[Path] = []
    try:
        for path, _ in ordered:
            originals[path], metadata = _read_exact_regular(
                path, max_original_bytes
            )
            modes[path] = stat.S_IMODE(metadata.st_mode)
        for path, content in ordered:
            descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
            staged[path] = Path(name)
            with os.fdopen(descriptor, "wb") as handle:
                os.fchmod(handle.fileno(), modes[path])
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
        if precondition is not None:
            precondition()
        for path, _ in ordered:
            replacer(staged[path], path)
            replaced.append(path)
        for directory in sorted({path.parent for path, _ in ordered}, key=str):
            _fsync_directory(directory)
        if validator is not None:
            validator()
    except Exception as error:
        primary_error = error
        for path in reversed(replaced):
            try:
                _restore_original(path, originals[path], modes[path])
            except Exception:
                rollback_failures.append(path)
    for staged_path in staged.values():
        try:
            staged_path.unlink(missing_ok=True)
        except Exception:
            cleanup_failures.append(staged_path)
    if primary_error is not None:
        code = "ATOMIC_ROLLBACK_FAILED" if rollback_failures else "ATOMIC_REPLACE_FAILED"
        raise AtomicWriteError(
            code,
            rollback_failures=tuple(rollback_failures),
            cleanup_failures=tuple(cleanup_failures),
        ) from primary_error
    return AtomicWriteResult(tuple(replaced), False, tuple(cleanup_failures))


def _restore_original(path: Path, content: bytes, mode: int) -> None:
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.rollback.", dir=path.parent)
    staged = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            os.fchmod(handle.fileno(), mode)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(staged, path)
        _fsync_directory(path.parent)
    finally:
        try:
            staged.unlink(missing_ok=True)
        except OSError:
            pass


def _fsync_directory(directory: Path) -> None:
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
