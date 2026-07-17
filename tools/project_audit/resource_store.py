from __future__ import annotations

import csv
import hashlib
import io
import json
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional

from .authority import AuthorityRegistry, ResourcePolicy
from .paths import PathAccessError, RepositoryPaths
from .safe_io import read_limited_bytes


FIXTURE_DIRECTORIES = frozenset({"fixtures", "grievance-fixtures", "vote-fixtures"})


class ResourceStoreError(ValueError):
    """A registered source could not be loaded or serialized safely."""


@dataclass(frozen=True)
class ResourceRevision:
    kind: str
    path: str
    sha256: str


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
        payload = self._read_json(policy)
        if not isinstance(payload, dict):
            raise ResourceStoreError("RESOURCE_DOCUMENT_INVALID")
        return deepcopy(payload)

    def list(self, kind: str) -> list[dict[str, Any]]:
        policy = self.registry.policy(kind)
        if policy.format == "csv":
            records = self._read_csv(policy).records
        elif policy.format == "json":
            document = self._read_json(policy)
            if not isinstance(document, dict) or policy.collection is None:
                raise ResourceStoreError("RESOURCE_DOCUMENT_INVALID")
            records = document.get(policy.collection)
            if not isinstance(records, list):
                raise ResourceStoreError("RESOURCE_COLLECTION_INVALID")
        elif policy.format == "json-directory":
            records = [self._read_fixture(path, policy) for path in self._fixture_paths(policy)]
        else:
            raise ResourceStoreError("RESOURCE_FORMAT_NOT_SUPPORTED")
        normalized = self._validated_records(policy, records)
        return deepcopy(normalized)

    def get(self, kind: str, resource_id: str) -> dict[str, Any]:
        policy = self.registry.policy(kind)
        for record in self.list(kind):
            if record[policy.id_field] == resource_id:
                return record
        raise ResourceStoreError("RESOURCE_NOT_FOUND")

    def serialize(self, kind: str, records: Iterable[dict[str, Any]]) -> bytes:
        policy = self.registry.policy(kind)
        record_list = self._validated_records(policy, list(records))
        if policy.format == "csv":
            source = self._read_csv(policy)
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
            return output.getvalue().encode("utf-8")
        if policy.format == "json":
            if policy.collection is None:
                raise ResourceStoreError("RESOURCE_COLLECTION_INVALID")
            document = self._read_json(policy)
            if not isinstance(document, dict) or policy.collection not in document:
                raise ResourceStoreError("RESOURCE_DOCUMENT_INVALID")
            document[policy.collection] = record_list
            return (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode(
                "utf-8"
            )
        raise ResourceStoreError("RESOURCE_SERIALIZATION_NOT_SUPPORTED")

    def revision(self, kind: str) -> ResourceRevision:
        policy = self.registry.policy(kind)
        if policy.format != "json-directory":
            path = self._source_path(policy)
            return revision_for(kind, path, root=self.paths.root)
        digest = hashlib.sha256()
        for path in self._fixture_paths(policy):
            relative = self.paths.relative(path)
            digest.update(relative.encode("utf-8"))
            digest.update(b"\0")
            digest.update(self._read_bytes(path, policy.max_bytes))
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
        try:
            text = data.decode("utf-8")
            reader = csv.DictReader(io.StringIO(text, newline=""))
            if reader.fieldnames is None or not reader.fieldnames:
                raise ResourceStoreError("RESOURCE_HEADER_MISSING")
            if len(set(reader.fieldnames)) != len(reader.fieldnames):
                raise ResourceStoreError("RESOURCE_HEADER_DUPLICATED")
            physical_lines = text.splitlines(keepends=True)
            previous_line = reader.line_num
            header = self._normalized_csv_lines(physical_lines[:previous_line])
            records = []
            rows = []
            for row in reader:
                if None in row:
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

    def _validated_records(
        self,
        policy: ResourcePolicy,
        records: Iterable[Any],
    ) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        identifiers: set[str] = set()
        for record in records:
            if not isinstance(record, dict):
                raise ResourceStoreError("RESOURCE_RECORD_INVALID")
            identifier = record.get(policy.id_field)
            if not isinstance(identifier, str) or not identifier:
                raise ResourceStoreError("RESOURCE_ID_MISSING")
            if identifier in identifiers:
                raise ResourceStoreError("RESOURCE_ID_DUPLICATED")
            identifiers.add(identifier)
            normalized.append(dict(record))
        return normalized

    def _fixture_paths(self, policy: ResourcePolicy) -> list[Path]:
        try:
            root = (self.paths.root / policy.path).resolve(strict=True)
            root.relative_to(self.paths.root)
        except (FileNotFoundError, OSError, ValueError) as error:
            raise ResourceStoreError("RESOURCE_DIRECTORY_INVALID") from error
        if not root.is_dir():
            raise ResourceStoreError("RESOURCE_DIRECTORY_INVALID")
        result: list[Path] = []
        for candidate in root.rglob("*.json"):
            if candidate.parent.name not in FIXTURE_DIRECTORIES:
                continue
            relative = candidate.relative_to(self.paths.root).as_posix()
            try:
                result.append(self.paths.resolve_registered_file(relative, {".json"}))
            except PathAccessError as error:
                raise ResourceStoreError(str(error)) from error
        return sorted(set(result), key=lambda path: self.paths.relative(path))

    def _read_fixture(self, path: Path, policy: ResourcePolicy) -> dict[str, Any]:
        data = self._read_bytes(path, policy.max_bytes)
        try:
            payload = json.loads(data.decode("utf-8"))
        except UnicodeError as error:
            raise ResourceStoreError("RESOURCE_ENCODING_INVALID") from error
        except json.JSONDecodeError as error:
            raise ResourceStoreError("RESOURCE_JSON_INVALID") from error
        if not isinstance(payload, dict):
            raise ResourceStoreError("RESOURCE_RECORD_INVALID")
        return payload
