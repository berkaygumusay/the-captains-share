from __future__ import annotations

import csv
import hashlib
import io
import json
import os
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional

from .authority import AuthorityRegistry, ResourcePolicy, project_link_validation_code
from .paths import PathAccessError, RepositoryPaths
from .safe_io import AtomicWriteError, read_exact_regular_bytes, read_limited_bytes


FIXTURE_DIRECTORIES = frozenset({"fixtures", "grievance-fixtures", "vote-fixtures"})
COMMAND_CENTER_FIELDS = frozenset(
    {"schema_version", "risks", "actions", "meeting_notes", "archive"}
)
MAX_FIXTURE_FILES = 512
MAX_FIXTURE_SCAN_ENTRIES = 20_000
MAX_FIXTURE_DIRECTORIES = 2_000


class ResourceStoreError(ValueError):
    """A registered source could not be loaded or serialized safely."""


@dataclass(frozen=True)
class ResourceRevision:
    kind: str
    path: str
    sha256: str


@dataclass(frozen=True)
class ResourceWriteSnapshot:
    kind: str
    path: Path
    relative_path: str
    source_bytes: bytes
    records: list[dict[str, Any]]
    revision: ResourceRevision


@dataclass(frozen=True)
class _CsvSource:
    records: list[dict[str, str]]
    fieldnames: list[str]
    header: str
    rows: list[str]


def revision_for(
    kind: str,
    path: Path,
    *,
    root: Optional[Path] = None,
) -> ResourceRevision:
    source = Path(path)
    display_path = source.as_posix()
    if root is not None:
        display_path = source.relative_to(Path(root)).as_posix()
    return ResourceRevision(
        kind,
        display_path,
        hashlib.sha256(source.read_bytes()).hexdigest(),
    )


class ResourceStore:
    def __init__(self, paths: RepositoryPaths, registry: AuthorityRegistry):
        self.paths = paths
        self.registry = registry

    def document(self, name: str) -> dict[str, Any]:
        if name != "command-center":
            raise ResourceStoreError("RESOURCE_DOCUMENT_NOT_REGISTERED")
        policy = self.registry.policy("risks")
        return deepcopy(self._read_command_center(policy))

    def list(self, kind: str) -> list[dict[str, Any]]:
        records, _ = self.read_with_revision(kind)
        return records

    def read_with_revision(
        self, kind: str
    ) -> tuple[list[dict[str, Any]], ResourceRevision]:
        """Parse records and compute their revision from the exact same bytes."""
        policy = self.registry.policy(kind)
        if policy.format in {"csv", "json"}:
            snapshot = self.write_snapshot(kind)
            return deepcopy(snapshot.records), snapshot.revision
        if policy.format == "json-directory":
            sources = self._fixture_sources(policy)
            records = [
                self._read_fixture(data)
                for _, data in sources
            ]
            digest = hashlib.sha256()
            for path, data in sources:
                digest.update(self.paths.relative(path).encode("utf-8"))
                digest.update(b"\0")
                digest.update(data)
                digest.update(b"\0")
            revision = ResourceRevision(kind, policy.path, digest.hexdigest())
        else:
            raise ResourceStoreError("RESOURCE_FORMAT_NOT_SUPPORTED")
        normalized = self._validated_records(
            policy,
            records,
            enforce_fields=policy.format != "json-directory",
        )
        return deepcopy(normalized), revision

    def read_text_with_revision(
        self, kind: str
    ) -> tuple[str, ResourceRevision]:
        policy = self.registry.policy(kind)
        if policy.format not in {"markdown", "text"}:
            raise ResourceStoreError("RESOURCE_FORMAT_NOT_SUPPORTED")
        try:
            path = self.paths.resolve_registered_file(policy.path, {".md", ".txt"})
        except PathAccessError as error:
            raise ResourceStoreError("MASTER_PLAN_UNAVAILABLE") from error
        try:
            limited = read_limited_bytes(path, policy.max_bytes)
        except (OSError, ValueError) as error:
            raise ResourceStoreError("MASTER_PLAN_UNAVAILABLE") from error
        if limited.truncated:
            raise ResourceStoreError("MASTER_PLAN_TOO_LARGE")
        try:
            text = limited.data.decode("utf-8")
        except UnicodeError as error:
            raise ResourceStoreError("MASTER_PLAN_ENCODING_INVALID") from error
        return text, ResourceRevision(
            kind,
            self.paths.relative(path),
            hashlib.sha256(limited.data).hexdigest(),
        )

    def read_project_links_with_revision(
        self,
    ) -> tuple[
        list[dict[str, Any]],
        ResourceRevision,
        list[tuple[str, str]],
    ]:
        records, revision = self.read_with_revision("project-links")
        valid: list[dict[str, Any]] = []
        invalid: list[tuple[str, str]] = []
        for record in records:
            code = project_link_validation_code(record)
            if code is None:
                valid.append(record)
            else:
                invalid.append((str(record.get("link_id", "")), code))
        return valid, revision, invalid

    def get(self, kind: str, resource_id: str) -> dict[str, Any]:
        policy = self.registry.policy(kind)
        for record in self.list(kind):
            if record[policy.id_field] == resource_id:
                return record
        raise ResourceStoreError("RESOURCE_NOT_FOUND")

    def serialize(self, kind: str, records: Iterable[dict[str, Any]]) -> bytes:
        snapshot = self.write_snapshot(kind)
        return self.serialize_from_snapshot(kind, records, snapshot.source_bytes)

    def write_snapshot(self, kind: str) -> ResourceWriteSnapshot:
        policy = self.registry.policy(kind)
        if policy.format not in {"csv", "json"}:
            raise ResourceStoreError("RESOURCE_SERIALIZATION_NOT_SUPPORTED")
        path = self._source_path(policy)
        try:
            data = read_exact_regular_bytes(path, policy.max_bytes)
        except AtomicWriteError as error:
            code = (
                "RESOURCE_SOURCE_TOO_LARGE"
                if error.code == "ATOMIC_TARGET_TOO_LARGE"
                else "RESOURCE_SOURCE_READ_FAILED"
            )
            raise ResourceStoreError(code) from error
        if policy.format == "csv":
            records = self._parse_csv(policy, data).records
        else:
            document = self._parse_command_center(policy, data)
            if policy.collection is None:
                raise ResourceStoreError("RESOURCE_DOCUMENT_INVALID")
            records = document[policy.collection]
        normalized = self._validated_records(policy, records)
        relative = self.paths.relative(path)
        revision = ResourceRevision(
            kind, relative, hashlib.sha256(data).hexdigest()
        )
        return ResourceWriteSnapshot(
            kind,
            path,
            relative,
            data,
            deepcopy(normalized),
            revision,
        )

    def serialize_from_snapshot(
        self,
        kind: str,
        records: Iterable[dict[str, Any]],
        source_bytes: bytes,
    ) -> bytes:
        policy = self.registry.policy(kind)
        record_list = self._validated_records(policy, list(records))
        if policy.format == "csv":
            source = self._parse_csv(policy, source_bytes)
            output = io.StringIO(newline="")
            writer = csv.DictWriter(
                output,
                fieldnames=source.fieldnames,
                lineterminator="\n",
            )
            originals = {
                record[policy.id_field]: (record, row)
                for record, row in zip(source.records, source.rows)
            }
            try:
                output.write(source.header)
                for record in record_list:
                    original = originals.get(record[policy.id_field])
                    if original is not None and record == original[0]:
                        output.write(original[1])
                    else:
                        writer.writerow(record)
            except (csv.Error, ValueError) as error:
                raise ResourceStoreError("RESOURCE_FIELDS_INVALID") from error
            return self._bounded_serialization(
                output.getvalue().encode("utf-8"),
                policy.max_bytes,
            )
        if policy.format == "json":
            if policy.collection is None:
                raise ResourceStoreError("RESOURCE_COLLECTION_INVALID")
            document = self._parse_command_center(policy, source_bytes)
            document[policy.collection] = record_list
            return self._bounded_serialization(
                (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode(
                    "utf-8"
                ),
                policy.max_bytes,
            )
        raise ResourceStoreError("RESOURCE_SERIALIZATION_NOT_SUPPORTED")

    def validate_serialized(self, kind: str, data: bytes) -> None:
        policy = self.registry.policy(kind)
        if policy.format == "csv":
            records = self._parse_csv(policy, data).records
        elif policy.format == "json":
            document = self._parse_command_center(policy, data)
            if policy.collection is None:
                raise ResourceStoreError("RESOURCE_COLLECTION_INVALID")
            records = document[policy.collection]
        else:
            raise ResourceStoreError("RESOURCE_SERIALIZATION_NOT_SUPPORTED")
        self._validated_records(policy, records)

    def revision(self, kind: str) -> ResourceRevision:
        policy = self.registry.policy(kind)
        if policy.format != "json-directory":
            path = self._source_path(policy)
            data = self._read_bytes(path, policy.max_bytes)
            return ResourceRevision(
                kind,
                self.paths.relative(path),
                hashlib.sha256(data).hexdigest(),
            )
        digest = hashlib.sha256()
        for path, data in self._fixture_sources(policy):
            relative = self.paths.relative(path)
            digest.update(relative.encode("utf-8"))
            digest.update(b"\0")
            digest.update(data)
            digest.update(b"\0")
        return ResourceRevision(kind, policy.path, digest.hexdigest())

    def _source_path(self, policy: ResourcePolicy) -> Path:
        suffixes = {".csv"} if policy.format == "csv" else {".json"}
        try:
            return self.paths.resolve_registered_file(policy.path, suffixes)
        except PathAccessError as error:
            raise ResourceStoreError(str(error)) from error

    def _read_bytes(self, path: Path, max_bytes: int) -> bytes:
        try:
            limited = read_limited_bytes(path, max_bytes)
        except (OSError, ValueError) as error:
            raise ResourceStoreError("RESOURCE_SOURCE_READ_FAILED") from error
        if limited.truncated:
            raise ResourceStoreError("RESOURCE_SOURCE_TOO_LARGE")
        return limited.data

    def _read_csv(self, policy: ResourcePolicy) -> _CsvSource:
        data = self._read_bytes(self._source_path(policy), policy.max_bytes)
        return self._parse_csv(policy, data)

    def _parse_csv(self, policy: ResourcePolicy, data: bytes) -> _CsvSource:
        try:
            text = data.decode("utf-8")
            reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
            if reader.fieldnames is None or not reader.fieldnames:
                raise ResourceStoreError("RESOURCE_HEADER_MISSING")
            if len(set(reader.fieldnames)) != len(reader.fieldnames):
                raise ResourceStoreError("RESOURCE_HEADER_DUPLICATED")
            if set(reader.fieldnames) != self._record_fields(policy):
                raise ResourceStoreError("RESOURCE_FIELDS_INVALID")
            physical_lines = text.splitlines(keepends=True)
            previous_line = reader.line_num
            header = self._normalized_csv_lines(physical_lines[:previous_line])
            records = []
            rows = []
            for row in reader:
                if None in row or any(value is None for value in row.values()):
                    raise ResourceStoreError("RESOURCE_FIELDS_INVALID")
                records.append({field: row.get(field) or "" for field in reader.fieldnames})
                rows.append(
                    self._normalized_csv_lines(
                        physical_lines[previous_line : reader.line_num]
                    )
                )
                previous_line = reader.line_num
            return _CsvSource(records, list(reader.fieldnames), header, rows)
        except UnicodeError as error:
            raise ResourceStoreError("RESOURCE_ENCODING_INVALID") from error
        except csv.Error as error:
            raise ResourceStoreError("RESOURCE_CSV_INVALID") from error

    def _normalized_csv_lines(self, lines: Iterable[str]) -> str:
        text = "".join(lines).replace("\r\n", "\n").replace("\r", "\n")
        return text if text.endswith("\n") else text + "\n"

    def _read_json(self, policy: ResourcePolicy) -> Any:
        data = self._read_bytes(self._source_path(policy), policy.max_bytes)
        try:
            return json.loads(data.decode("utf-8"))
        except UnicodeError as error:
            raise ResourceStoreError("RESOURCE_ENCODING_INVALID") from error
        except json.JSONDecodeError as error:
            raise ResourceStoreError("RESOURCE_JSON_INVALID") from error

    def _read_command_center(self, policy: ResourcePolicy) -> dict[str, Any]:
        data = self._read_bytes(self._source_path(policy), policy.max_bytes)
        return self._parse_command_center(policy, data)

    def _parse_command_center(
        self, policy: ResourcePolicy, data: bytes
    ) -> dict[str, Any]:
        try:
            payload = json.loads(data.decode("utf-8"))
        except UnicodeError as error:
            raise ResourceStoreError("RESOURCE_ENCODING_INVALID") from error
        except json.JSONDecodeError as error:
            raise ResourceStoreError("RESOURCE_JSON_INVALID") from error
        if not isinstance(payload, dict):
            raise ResourceStoreError("RESOURCE_DOCUMENT_INVALID")
        if set(payload) != COMMAND_CENTER_FIELDS:
            raise ResourceStoreError("RESOURCE_DOCUMENT_SCHEMA_INVALID")
        if type(payload["schema_version"]) is not int or payload["schema_version"] != 1:
            raise ResourceStoreError("RESOURCE_SCHEMA_VERSION_UNSUPPORTED")
        for collection in ("risks", "actions", "meeting_notes", "archive"):
            if not isinstance(payload[collection], list):
                raise ResourceStoreError("RESOURCE_COLLECTION_INVALID")
        return payload

    def _record_fields(self, policy: ResourcePolicy) -> set[str]:
        return {policy.id_field, *policy.mutable_fields}

    def _validated_records(
        self,
        policy: ResourcePolicy,
        records: Iterable[Any],
        *,
        enforce_fields: bool = True,
    ) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        identifiers: set[str] = set()
        for record in records:
            if not isinstance(record, dict):
                raise ResourceStoreError("RESOURCE_RECORD_INVALID")
            if enforce_fields:
                fields = set(record)
                allowed_fields = self._record_fields(policy)
                if not fields.issubset(allowed_fields):
                    raise ResourceStoreError("RESOURCE_FIELDS_INVALID")
                if policy.format == "csv" and fields != allowed_fields:
                    raise ResourceStoreError("RESOURCE_FIELDS_INVALID")
            identifier = record.get(policy.id_field)
            if not isinstance(identifier, str) or not identifier:
                raise ResourceStoreError("RESOURCE_ID_MISSING")
            if identifier in identifiers:
                raise ResourceStoreError("RESOURCE_ID_DUPLICATED")
            identifiers.add(identifier)
            normalized.append(dict(record))
        return normalized

    def _fixture_paths(self, policy: ResourcePolicy) -> list[Path]:
        root = self._registered_directory(policy)
        result: list[Path] = []
        pending: list[tuple[Path, Optional[Path]]] = [(root, None)]
        scanned_entries = 0
        scanned_directories = 0
        while pending:
            directory, fixture_root = pending.pop()
            scanned_directories += 1
            if scanned_directories > MAX_FIXTURE_DIRECTORIES:
                raise ResourceStoreError("RESOURCE_SCAN_LIMIT_EXCEEDED")
            try:
                entries = os.scandir(directory)
            except OSError as error:
                raise ResourceStoreError("RESOURCE_DIRECTORY_INVALID") from error
            with entries:
                for entry in entries:
                    scanned_entries += 1
                    if scanned_entries > MAX_FIXTURE_SCAN_ENTRIES:
                        raise ResourceStoreError("RESOURCE_SCAN_LIMIT_EXCEEDED")
                    candidate = directory / entry.name
                    try:
                        is_symlink = entry.is_symlink()
                        is_directory = entry.is_dir(follow_symlinks=False)
                    except OSError as error:
                        raise ResourceStoreError("RESOURCE_DIRECTORY_INVALID") from error
                    if is_symlink:
                        if entry.name in FIXTURE_DIRECTORIES or (
                            fixture_root is not None
                            and candidate.suffix.lower() == ".json"
                        ):
                            raise ResourceStoreError(
                                "RESOURCE_FIXTURE_ALIAS_FORBIDDEN"
                            )
                        continue
                    if is_directory:
                        try:
                            resolved_directory = candidate.resolve(strict=True)
                            resolved_directory.relative_to(root)
                        except (FileNotFoundError, OSError, ValueError) as error:
                            raise ResourceStoreError(
                                "RESOURCE_DIRECTORY_INVALID"
                            ) from error
                        if resolved_directory != candidate:
                            raise ResourceStoreError(
                                "RESOURCE_FIXTURE_ALIAS_FORBIDDEN"
                            )
                        if (
                            scanned_directories + len(pending)
                            >= MAX_FIXTURE_DIRECTORIES
                        ):
                            raise ResourceStoreError(
                                "RESOURCE_SCAN_LIMIT_EXCEEDED"
                            )
                        nested_fixture_root = fixture_root
                        if (
                            nested_fixture_root is None
                            and entry.name in FIXTURE_DIRECTORIES
                        ):
                            nested_fixture_root = resolved_directory
                        pending.append((resolved_directory, nested_fixture_root))
                        continue
                    if fixture_root is None or candidate.suffix.lower() != ".json":
                        continue
                    try:
                        resolved = candidate.resolve(strict=True)
                        resolved.relative_to(fixture_root)
                        relative = candidate.relative_to(self.paths.root).as_posix()
                        registered = self.paths.resolve_registered_file(
                            relative, {".json"}
                        )
                    except (
                        FileNotFoundError,
                        OSError,
                        ValueError,
                        PathAccessError,
                    ) as error:
                        raise ResourceStoreError(
                            "RESOURCE_FIXTURE_ALIAS_FORBIDDEN"
                        ) from error
                    if registered != resolved:
                        raise ResourceStoreError("RESOURCE_FIXTURE_ALIAS_FORBIDDEN")
                    if len(result) >= MAX_FIXTURE_FILES:
                        raise ResourceStoreError("RESOURCE_RECORD_LIMIT_EXCEEDED")
                    result.append(resolved)
        paths = sorted(set(result), key=lambda path: self.paths.relative(path))
        return paths

    def _registered_directory(self, policy: ResourcePolicy) -> Path:
        requested = Path(policy.path)
        if requested.is_absolute() or not requested.parts or ".." in requested.parts:
            raise ResourceStoreError("RESOURCE_DIRECTORY_INVALID")
        registered = self.paths.root
        try:
            for part in requested.parts:
                registered = registered / part
                if registered.is_symlink():
                    raise ResourceStoreError("RESOURCE_FIXTURE_ALIAS_FORBIDDEN")
            resolved = registered.resolve(strict=True)
            resolved.relative_to(self.paths.root)
        except ResourceStoreError:
            raise
        except (FileNotFoundError, OSError, ValueError) as error:
            raise ResourceStoreError("RESOURCE_DIRECTORY_INVALID") from error
        if resolved != registered or not resolved.is_dir():
            raise ResourceStoreError("RESOURCE_DIRECTORY_INVALID")
        return resolved

    def _fixture_sources(self, policy: ResourcePolicy) -> list[tuple[Path, bytes]]:
        sources: list[tuple[Path, bytes]] = []
        total = 0
        for path in self._fixture_paths(policy):
            remaining = policy.max_bytes - total
            if remaining <= 0:
                raise ResourceStoreError("RESOURCE_SOURCE_TOO_LARGE")
            data = self._read_bytes(path, remaining)
            total += len(data)
            sources.append((path, data))
        return sources

    def _read_fixture(self, data: bytes) -> dict[str, Any]:
        try:
            payload = json.loads(data.decode("utf-8"))
        except UnicodeError as error:
            raise ResourceStoreError("RESOURCE_ENCODING_INVALID") from error
        except json.JSONDecodeError as error:
            raise ResourceStoreError("RESOURCE_JSON_INVALID") from error
        if not isinstance(payload, dict):
            raise ResourceStoreError("RESOURCE_RECORD_INVALID")
        return payload

    def _bounded_serialization(self, data: bytes, max_bytes: int) -> bytes:
        if len(data) > max_bytes:
            raise ResourceStoreError("RESOURCE_SERIALIZATION_TOO_LARGE")
        return data
