from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping


class AtomicWriteError(OSError):
    """A group of file replacements could not be completed atomically."""


@dataclass(frozen=True)
class LimitedBytes:
    data: bytes
    total_size: int
    truncated: bool


@dataclass(frozen=True)
class AtomicWriteResult:
    replaced: tuple[Path, ...]
    rolled_back: bool


def read_limited_bytes(path: Path, limit: int) -> LimitedBytes:
    if limit <= 0:
        raise ValueError("READ_LIMIT_INVALID")
    total_size = path.stat().st_size
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    return LimitedBytes(data[:limit], total_size, len(data) > limit or total_size > limit)


def atomic_replace_many(
    changes: Mapping[Path, bytes],
    *,
    replacer: Callable[[Path, Path], None] = os.replace,
) -> AtomicWriteResult:
    ordered = [(Path(path), content) for path, content in sorted(changes.items(), key=lambda item: str(item[0]))]
    originals = {path: path.read_bytes() for path, _ in ordered}
    staged: dict[Path, Path] = {}
    replaced: list[Path] = []
    try:
        for path, content in ordered:
            descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            staged[path] = Path(name)
        for path, _ in ordered:
            replacer(staged[path], path)
            replaced.append(path)
        return AtomicWriteResult(tuple(replaced), False)
    except Exception as error:
        for path in reversed(replaced):
            path.write_bytes(originals[path])
        raise AtomicWriteError("ATOMIC_REPLACE_FAILED") from error
    finally:
        for staged_path in staged.values():
            staged_path.unlink(missing_ok=True)
