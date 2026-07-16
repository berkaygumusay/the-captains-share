from __future__ import annotations

from pathlib import Path


TEXT_SUFFIXES = {
    ".csv",
    ".html",
    ".js",
    ".json",
    ".md",
    ".py",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}


class PathAccessError(ValueError):
    """A requested repository path crossed the preview boundary."""


class RepositoryPaths:
    def __init__(self, root: Path):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise PathAccessError("REPOSITORY_ROOT_NOT_DIRECTORY")

    def resolve_text_path(self, relative: str) -> Path:
        return self.resolve_registered_file(relative, TEXT_SUFFIXES)

    def resolve_registered_file(self, relative: str, suffixes: set[str]) -> Path:
        if not isinstance(relative, str) or not relative or "\x00" in relative:
            raise PathAccessError("INVALID_RELATIVE_PATH")
        requested = Path(relative)
        if requested.is_absolute():
            raise PathAccessError("INVALID_RELATIVE_PATH")
        try:
            candidate = (self.root / requested).resolve(strict=True)
        except (FileNotFoundError, OSError) as error:
            raise PathAccessError("FILE_NOT_FOUND") from error
        try:
            candidate.relative_to(self.root)
        except ValueError as error:
            raise PathAccessError("PATH_OUTSIDE_REPOSITORY") from error
        if not candidate.is_file() or candidate.suffix.lower() not in suffixes:
            raise PathAccessError("FILE_TYPE_NOT_PREVIEWABLE")
        return candidate

    def relative(self, path: Path) -> str:
        candidate = Path(path).resolve(strict=True)
        try:
            return candidate.relative_to(self.root).as_posix()
        except ValueError as error:
            raise PathAccessError("PATH_OUTSIDE_REPOSITORY") from error
