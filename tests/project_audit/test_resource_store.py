from __future__ import annotations

import json
import unittest
from unittest import mock

from tools.project_audit.authority import AuthorityRegistry, ResourcePolicy
from tools.project_audit.paths import RepositoryPaths
from tools.project_audit import resource_store
from tools.project_audit.resource_store import ResourceStore, ResourceStoreError, revision_for

from tests.project_audit.helpers import TemporaryRepositoryTestCase


def test_registry(*, max_bytes: int = 1_048_576) -> AuthorityRegistry:
    return AuthorityRegistry(
        (
            ResourcePolicy(
                kind="work",
                path="docs/production/dependency-register.csv",
                format="csv",
                id_field="work_id",
                collection=None,
                mutable_fields=frozenset({"deliverable", "status", "owner"}),
                commands=frozenset({"work.transition"}),
                max_bytes=max_bytes,
            ),
            ResourcePolicy(
                kind="decisions",
                path="docs/production/decision-log.csv",
                format="csv",
                id_field="decision_id",
                collection=None,
                mutable_fields=frozenset({"status", "title", "decision"}),
                commands=frozenset({"decision.append"}),
                max_bytes=max_bytes,
            ),
            ResourcePolicy(
                kind="risks",
                path="docs/production/project-command-center.json",
                format="json",
                id_field="risk_id",
                collection="risks",
                mutable_fields=frozenset({"status", "title"}),
                commands=frozenset({"risk.update"}),
                max_bytes=max_bytes,
            ),
            ResourcePolicy(
                kind="fixtures",
                path="prototypes",
                format="json-directory",
                id_field="id",
                collection=None,
                mutable_fields=frozenset({"purpose"}),
                commands=frozenset({"fixture.create_or_update"}),
                max_bytes=max_bytes,
            ),
            ResourcePolicy(
                kind="master-plan",
                path="docs/production/game-development-master-plan.md",
                format="markdown",
                id_field="passage_id",
                collection=None,
                mutable_fields=frozenset(),
                commands=frozenset(),
                max_bytes=max_bytes,
            ),
        )
    )


class ResourceStoreTests(TemporaryRepositoryTestCase):
    def setUp(self) -> None:
        super().setUp()
        production = self.repo / "docs" / "production"
        production.mkdir()
        (production / "dependency-register.csv").write_text(
            "work_id,deliverable,owner,status\n"
            "M0W3-01,Command center,Berkay,planned\n",
            encoding="utf-8",
        )
        (production / "decision-log.csv").write_text(
            "decision_id,status,title,decision\n"
            'DEC-001,accepted,"Shares, votes","Keep commas, and quotes: ""yes"""\n'
            'DEC-002,accepted,Duration,"A semicolon; intentionally quoted"\n',
            encoding="utf-8",
        )
        (production / "project-command-center.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "risks": [],
                    "actions": [],
                    "meeting_notes": [],
                    "archive": [],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        (production / "game-development-master-plan.md").write_text(
            "# Master Plan\n\n## Current work\n", encoding="utf-8"
        )
        self.paths = RepositoryPaths(self.repo)
        self.store = ResourceStore(self.paths, test_registry())

    def append_dependency_row(self, work_id: str) -> None:
        path = self.repo / "docs" / "production" / "dependency-register.csv"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"{work_id},Follow-up,Producer,planned\n")

    def test_command_center_json_has_stable_schema(self) -> None:
        payload = self.store.document("command-center")

        self.assertEqual(payload["schema_version"], 1)
        self.assertEqual(payload["risks"], [])
        self.assertEqual(payload["actions"], [])
        self.assertEqual(payload["meeting_notes"], [])

    def test_command_center_rejects_wrong_version_missing_extra_or_malformed_collections(self) -> None:
        source = self.repo / "docs" / "production" / "project-command-center.json"
        invalid_documents = (
            (
                {"schema_version": 2, "risks": [], "actions": [], "meeting_notes": [], "archive": []},
                "RESOURCE_SCHEMA_VERSION_UNSUPPORTED",
            ),
            (
                {"schema_version": True, "risks": [], "actions": [], "meeting_notes": [], "archive": []},
                "RESOURCE_SCHEMA_VERSION_UNSUPPORTED",
            ),
            (
                {"schema_version": 1, "risks": [], "actions": [], "meeting_notes": []},
                "RESOURCE_DOCUMENT_SCHEMA_INVALID",
            ),
            (
                {
                    "schema_version": 1,
                    "risks": [],
                    "actions": [],
                    "meeting_notes": [],
                    "archive": [],
                    "unexpected": [],
                },
                "RESOURCE_DOCUMENT_SCHEMA_INVALID",
            ),
            (
                {
                    "schema_version": 1,
                    "risks": [],
                    "actions": {},
                    "meeting_notes": [],
                    "archive": [],
                },
                "RESOURCE_COLLECTION_INVALID",
            ),
        )
        for document, code in invalid_documents:
            with self.subTest(code=code, document=document):
                source.write_text(json.dumps(document), encoding="utf-8")
                with self.assertRaisesRegex(ResourceStoreError, code):
                    self.store.document("command-center")

    def test_csv_round_trip_preserves_header_and_quoting(self) -> None:
        records = self.store.list("decisions")
        encoded = self.store.serialize("decisions", records)

        self.assertEqual(
            encoded,
            (self.repo / "docs" / "production" / "decision-log.csv").read_bytes(),
        )

    def test_csv_edit_preserves_untouched_rows_verbatim(self) -> None:
        records = self.store.list("decisions")
        records[0]["decision"] = "Updated, with comma"

        encoded = self.store.serialize("decisions", records)

        self.assertTrue(
            encoded.endswith(
                b'DEC-002,accepted,Duration,"A semicolon; intentionally quoted"\n'
            )
        )

    def test_json_serialization_preserves_document_order_and_terminal_newline(self) -> None:
        records = [{"risk_id": "RISK-001", "status": "open", "title": "Storm"}]

        encoded = self.store.serialize("risks", records)

        self.assertEqual(
            encoded,
            (
                '{\n'
                '  "schema_version": 1,\n'
                '  "risks": [\n'
                '    {\n'
                '      "risk_id": "RISK-001",\n'
                '      "status": "open",\n'
                '      "title": "Storm"\n'
                '    }\n'
                '  ],\n'
                '  "actions": [],\n'
                '  "meeting_notes": [],\n'
                '  "archive": []\n'
                '}\n'
            ).encode("utf-8"),
        )

    def test_json_serialization_rejects_fields_outside_policy_schema(self) -> None:
        records = [
            {
                "risk_id": "RISK-001",
                "status": "open",
                "title": "Storm",
                "injected": "not registered",
            }
        ]

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_FIELDS_INVALID"):
            self.store.serialize("risks", records)

    def test_json_serialization_allows_sparse_registered_fields(self) -> None:
        try:
            encoded = self.store.serialize(
                "risks",
                [{"risk_id": "RISK-001", "status": "open"}],
            )
        except ResourceStoreError as error:
            self.fail(f"registered sparse JSON fields were rejected: {error}")

        self.assertIn(b'"risk_id": "RISK-001"', encoded)

    def test_list_and_get_return_real_records_without_exposing_internal_state(self) -> None:
        records = self.store.list("work")

        self.assertEqual(records[0]["work_id"], "M0W3-01")
        self.assertEqual(self.store.get("work", "M0W3-01")["owner"], "Berkay")
        records[0]["owner"] = "Changed in memory"
        self.assertEqual(self.store.get("work", "M0W3-01")["owner"], "Berkay")
        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_NOT_FOUND"):
            self.store.get("work", "MISSING")

    def test_revision_changes_when_source_bytes_change(self) -> None:
        first = self.store.revision("work")
        self.append_dependency_row("M0W3-02")
        second = self.store.revision("work")

        self.assertEqual(first.kind, "work")
        self.assertEqual(first.path, "docs/production/dependency-register.csv")
        self.assertNotEqual(first.sha256, second.sha256)
        self.assertEqual(
            second,
            revision_for(
                "work",
                self.repo / "docs" / "production" / "dependency-register.csv",
                root=self.repo,
            ),
        )

    def test_registered_text_read_has_same_byte_revision_and_stable_errors(self) -> None:
        source = self.repo / "docs" / "production" / "game-development-master-plan.md"
        text, revision = self.store.read_text_with_revision("master-plan")
        self.assertIn("Master Plan", text)
        self.assertEqual(revision, revision_for("master-plan", source, root=self.repo))
        source.write_bytes(b"\xff")
        with self.assertRaisesRegex(ResourceStoreError, "MASTER_PLAN_ENCODING_INVALID"):
            self.store.read_text_with_revision("master-plan")
        source.unlink()
        with self.assertRaisesRegex(ResourceStoreError, "MASTER_PLAN_UNAVAILABLE"):
            self.store.read_text_with_revision("master-plan")

    def test_registered_text_read_reports_master_plan_too_large(self) -> None:
        limited = ResourceStore(self.paths, test_registry(max_bytes=8))
        with self.assertRaisesRegex(ResourceStoreError, "MASTER_PLAN_TOO_LARGE"):
            limited.read_text_with_revision("master-plan")

    def test_reads_are_rejected_before_parsing_when_policy_limit_is_exceeded(self) -> None:
        limited = ResourceStore(self.paths, test_registry(max_bytes=8))

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_SOURCE_TOO_LARGE"):
            limited.list("work")

    def test_revision_rejects_source_over_policy_limit(self) -> None:
        limited = ResourceStore(self.paths, test_registry(max_bytes=8))

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_SOURCE_TOO_LARGE"):
            limited.revision("work")

    def test_csv_source_header_must_match_registered_field_schema(self) -> None:
        source = self.repo / "docs" / "production" / "dependency-register.csv"
        invalid_sources = (
            "work_id,deliverable,status\nM0W3-01,Command center,planned\n",
            "work_id,deliverable,owner,status,unexpected\nM0W3-01,Command center,Berkay,planned,no\n",
        )
        for content in invalid_sources:
            with self.subTest(header=content.splitlines()[0]):
                source.write_text(content, encoding="utf-8")
                with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_FIELDS_INVALID"):
                    self.store.list("work")

    def test_csv_serialization_requires_every_registered_field(self) -> None:
        records = self.store.list("work")
        del records[0]["owner"]

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_FIELDS_INVALID"):
            self.store.serialize("work", records)

    def test_csv_parser_rejects_unterminated_quoted_field(self) -> None:
        source = self.repo / "docs" / "production" / "dependency-register.csv"
        source.write_text(
            'work_id,deliverable,owner,status\nM0W3-01,"unterminated,Berkay,planned\n',
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_CSV_INVALID"):
            self.store.list("work")

    def test_csv_parser_rejects_row_with_missing_trailing_field(self) -> None:
        source = self.repo / "docs" / "production" / "dependency-register.csv"
        source.write_text(
            "work_id,deliverable,owner,status\n"
            "M0W3-01,Command center,Berkay\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_FIELDS_INVALID"):
            self.store.list("work")

    def test_csv_explicit_empty_trailing_field_reads_and_round_trips(self) -> None:
        source = self.repo / "docs" / "production" / "dependency-register.csv"
        source.write_text(
            "work_id,deliverable,owner,status\n"
            "M0W3-01,Command center,Berkay,\n",
            encoding="utf-8",
        )

        records = self.store.list("work")

        self.assertEqual(records[0]["status"], "")
        self.assertEqual(self.store.serialize("work", records), source.read_bytes())

    def test_csv_serialization_rejects_output_over_policy_limit(self) -> None:
        limited = ResourceStore(self.paths, test_registry(max_bytes=128))
        records = limited.list("work")
        records[0]["owner"] = "x" * 256

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_SERIALIZATION_TOO_LARGE"):
            limited.serialize("work", records)

    def test_json_serialization_rejects_output_over_policy_limit(self) -> None:
        limited = ResourceStore(self.paths, test_registry(max_bytes=160))
        records = [{"risk_id": "RISK-001", "status": "open", "title": "x" * 256}]

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_SERIALIZATION_TOO_LARGE"):
            limited.serialize("risks", records)

    def test_fixture_alias_to_unregistered_json_is_rejected(self) -> None:
        unrelated = self.repo / "prototypes" / "unrelated.json"
        unrelated.write_text('{"id":"unrelated"}\n', encoding="utf-8")
        alias = self.repo / "prototypes" / "combat" / "fixtures" / "alias.json"
        alias.symlink_to(unrelated)

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_FIXTURE_ALIAS_FORBIDDEN"):
            self.store.list("fixtures")

    def test_registered_fixture_root_alias_is_rejected_by_list_and_revision(self) -> None:
        registered = self.repo / "prototypes"
        unrelated = self.repo / "unrelated-fixture-data"
        registered.rename(unrelated)
        registered.symlink_to(unrelated, target_is_directory=True)

        for operation in (self.store.list, self.store.revision):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(
                    ResourceStoreError,
                    "RESOURCE_FIXTURE_ALIAS_FORBIDDEN",
                ):
                    operation("fixtures")

    def test_fixture_count_limit_applies_to_list_and_revision(self) -> None:
        second = self.repo / "prototypes" / "combat" / "fixtures" / "002.json"
        second.write_text('{"id":"fixture.002","other":"shape"}\n', encoding="utf-8")

        with mock.patch.object(resource_store, "MAX_FIXTURE_FILES", 1, create=True):
            with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_RECORD_LIMIT_EXCEEDED"):
                self.store.list("fixtures")
            with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_RECORD_LIMIT_EXCEEDED"):
                self.store.revision("fixtures")

    def test_fixture_scan_stops_consuming_irrelevant_entries_at_budget(self) -> None:
        consumed = 0

        class FakeEntry:
            def __init__(self, index: int):
                self.name = f"irrelevant-{index:05d}.txt"

            def is_symlink(self) -> bool:
                return False

            def is_dir(self, *, follow_symlinks: bool = True) -> bool:
                return False

        class CountingScandir:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def __iter__(self):
                return self

            def __next__(self):
                nonlocal consumed
                if consumed >= 10_000:
                    raise StopIteration
                consumed += 1
                return FakeEntry(consumed)

        with mock.patch.object(resource_store, "MAX_FIXTURE_SCAN_ENTRIES", 3, create=True), mock.patch.object(
            resource_store, "MAX_FIXTURE_DIRECTORIES", 10, create=True
        ), mock.patch("os.scandir", return_value=CountingScandir()):
            with self.assertRaisesRegex(
                ResourceStoreError, "RESOURCE_SCAN_LIMIT_EXCEEDED"
            ):
                self.store.list("fixtures")
        self.assertLessEqual(consumed, 4)

    def test_fixture_scan_preserves_all_twenty_six_registered_fixtures(self) -> None:
        fixture_root = self.repo / "prototypes" / "combat" / "fixtures"
        for index in range(2, 27):
            (fixture_root / f"{index:03d}.json").write_text(
                json.dumps({"id": f"fixture.{index:03d}"}) + "\n",
                encoding="utf-8",
            )
        records = self.store.list("fixtures")
        self.assertEqual(len(records), 26)
        self.assertEqual(
            {record["id"] for record in records},
            {f"fixture.{index:03d}" for index in range(1, 27)},
        )

    def test_fixture_aggregate_byte_limit_applies_to_list_and_revision(self) -> None:
        second = self.repo / "prototypes" / "combat" / "fixtures" / "002.json"
        second.write_text(
            '{"id":"fixture.002","payload":"xxxxxxxxxxxxxxxxxxxxxxxx"}\n',
            encoding="utf-8",
        )
        limited = ResourceStore(self.paths, test_registry(max_bytes=80))

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_SOURCE_TOO_LARGE"):
            limited.list("fixtures")
        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_SOURCE_TOO_LARGE"):
            limited.revision("fixtures")

    def test_fixture_reads_allow_heterogeneous_fields(self) -> None:
        fixture = self.repo / "prototypes" / "combat" / "fixtures" / "001.json"
        fixture.write_text(
            '{"id":"fixture.001","purpose":"capture","system_specific":{"value":1}}\n',
            encoding="utf-8",
        )

        self.assertEqual(
            self.store.list("fixtures")[0]["system_specific"],
            {"value": 1},
        )

    def test_duplicate_or_missing_stable_ids_are_rejected(self) -> None:
        source = self.repo / "docs" / "production" / "dependency-register.csv"
        source.write_text(
            "work_id,deliverable,owner,status\n"
            "M0W3-01,One,Berkay,planned\n"
            "M0W3-01,Two,Producer,planned\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_ID_DUPLICATED"):
            self.store.list("work")

        source.write_text(
            "work_id,deliverable,owner,status\n"
            ",One,Berkay,planned\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_ID_MISSING"):
            self.store.list("work")


if __name__ == "__main__":
    unittest.main()
