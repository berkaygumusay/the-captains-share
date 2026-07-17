from __future__ import annotations

import json
import unittest

from tools.project_audit.authority import AuthorityRegistry, ResourcePolicy
from tools.project_audit.paths import RepositoryPaths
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
                mutable_fields=frozenset({"status", "owner"}),
                commands=frozenset({"work.transition"}),
                max_bytes=max_bytes,
            ),
            ResourcePolicy(
                kind="decisions",
                path="docs/production/decision-log.csv",
                format="csv",
                id_field="decision_id",
                collection=None,
                mutable_fields=frozenset(),
                commands=frozenset({"decision.append"}),
                max_bytes=max_bytes,
            ),
            ResourcePolicy(
                kind="risks",
                path="docs/production/project-command-center.json",
                format="json",
                id_field="risk_id",
                collection="risks",
                mutable_fields=frozenset({"status"}),
                commands=frozenset({"risk.update"}),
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

    def test_reads_are_rejected_before_parsing_when_policy_limit_is_exceeded(self) -> None:
        limited = ResourceStore(self.paths, test_registry(max_bytes=8))

        with self.assertRaisesRegex(ResourceStoreError, "RESOURCE_SOURCE_TOO_LARGE"):
            limited.list("work")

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
