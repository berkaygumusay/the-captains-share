from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import tools.verify_m0_week3 as week3
from tools.verify_m0_week3 import (
    load_json,
    resolve_article_set,
    resolve_article_transaction,
    verify_article_catalog,
    verify_article_fixture,
    verify_article_rules,
    verify_conflict_matrix,
    verify_repository,
)


ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / "prototypes" / "articles" / "article-rules.json"
CATALOG_PATH = ROOT / "prototypes" / "articles" / "article-definitions.json"
MATRIX_PATH = ROOT / "prototypes" / "articles" / "conflict-matrix.json"
FIXTURE_DIRECTORY = ROOT / "prototypes" / "articles" / "fixtures"

LATER_ARTIFACTS = [
    "docs/playtests/m0-week-3-articles-audit.md",
    "docs/production/m0-week-3-scorecard.md",
    "prototypes/articles/article-definitions.json",
    "prototypes/articles/conflict-matrix.json",
    "prototypes/articles/fixtures/001_starting_slate_exact_threshold_passes.json",
    "prototypes/articles/fixtures/002_amendment_strict_majority_passes.json",
    "prototypes/articles/fixtures/003_tied_vote_rejected_without_mutation.json",
    "prototypes/articles/fixtures/004_ineligible_duplicate_ballot_rejected.json",
    "prototypes/articles/fixtures/005_compatible_articles_coexist.json",
    "prototypes/articles/fixtures/006_conflicting_resulting_set_rejected_atomically.json",
    "prototypes/articles/fixtures/007_same_category_replacement_succeeds.json",
    "prototypes/articles/fixtures/008_amendment_cooldown_boundary.json",
    "prototypes/articles/fixtures/009_economy_terms_projection.json",
    "prototypes/articles/fixtures/010_politics_terms_projection.json",
    "prototypes/articles/fixtures/011_visible_violation_emits_evidence.json",
    "prototypes/articles/fixtures/012_locked_snapshot_survives_later_amendment.json",
]


CATEGORIES = [
    "prize_and_common_stock",
    "welfare_and_compensation",
    "offices_and_votes",
    "command_and_ship",
    "conduct_and_discipline",
]

HOOKS = [
    ("economy.reserve_rule", "prize_and_common_stock"),
    ("economy.injury_compensation_rule", "welfare_and_compensation"),
    ("politics.electorate_rule", "offices_and_votes"),
    ("command.flagship_change_rule", "command_and_ship"),
    ("conduct.discipline_rule", "conduct_and_discipline"),
]

LOCKED_DEFINITION_IDS = [
    "article.prize.equal_hands.v1",
    "article.prize.deep_chest.v1",
    "article.welfare.fixed_claims.v1",
    "article.welfare.generous_claims.v1",
    "article.governance.whole_company.v1",
    "article.governance.entrenched.v1",
    "article.command.captains_danger.v1",
    "article.command.council_before_action.v1",
    "article.discipline.no_concealed_prize.v1",
    "article.discipline.measured_punishment.v1",
]

BASELINE_DEFINITION_IDS = [
    "article.prize.equal_hands.v1",
    "article.welfare.fixed_claims.v1",
    "article.governance.whole_company.v1",
    "article.command.captains_danger.v1",
    "article.discipline.no_concealed_prize.v1",
]

DEFINITION_KEYS_V1 = {
    "schema_version",
    "id",
    "definition_version",
    "lineage_id",
    "category",
    "historical_posture",
    "capabilities_provided",
    "capabilities_required",
    "hooks",
}

FIXTURE_NAMES_001_004 = [
    "001_starting_slate_exact_threshold_passes.json",
    "002_amendment_strict_majority_passes.json",
    "003_tied_vote_rejected_without_mutation.json",
    "004_ineligible_duplicate_ballot_rejected.json",
]

FIXTURE_NAMES_005_008 = [
    "005_compatible_articles_coexist.json",
    "006_conflicting_resulting_set_rejected_atomically.json",
    "007_same_category_replacement_succeeds.json",
    "008_amendment_cooldown_boundary.json",
]


def minimal_rules():
    hook_values = {
        "economy.reserve_rule": {"kind": "basis_points", "basis_points": 1000},
        "economy.injury_compensation_rule": {
            "kind": "severity_table",
            "severity_units": [1, 2, 3, 4, 5],
        },
        "politics.electorate_rule": {
            "electorate_rule": "eligible_named_and_cohort_members",
            "majority_rule": "strict_yes",
        },
        "command.flagship_change_rule": {
            "kind": "company_vote",
            "surface": "port_crew_politics",
        },
        "conduct.discipline_rule": {"prohibition": "test_prohibited_action"},
    }
    definitions = []
    for category_index, (hook_id, category) in enumerate(HOOKS):
        for variant in range(2):
            definitions.append(
                {
                    "id": f"article.definition.{category_index + 1}.{variant + 1}",
                    "category": category,
                    "lineage_id": f"article.lineage.{category_index + 1}",
                    "title": f"Test Article {category_index + 1}.{variant + 1}",
                    "bootstrap": variant == 0,
                    "hook_id": hook_id,
                    "hook_value": copy.deepcopy(hook_values[hook_id]),
                    "enforcement": "hard_guard" if variant == 0 else "breachable",
                    "violation_action": None if variant == 0 else f"violate_{category_index + 1}",
                    "visibility_rule": None if variant == 0 else "company_record",
                }
            )
    definition_ids = [definition["id"] for definition in definitions]
    matrix = {}
    for row_id in definition_ids:
        matrix[row_id] = {
            column_id: "self" if row_id == column_id else "compatible"
            for column_id in definition_ids
        }
    return {
        "schema_version": 1,
        "rules_version": 1,
        "categories": CATEGORIES.copy(),
        "proposal_lifecycle": {
            "phases": [
                "eligible",
                "drafted",
                "debated",
                "ballot_ready",
                "passed",
                "failed",
                "withdrawn",
            ],
            "transitions": [
                ["eligible", "drafted"],
                ["drafted", "debated"],
                ["drafted", "withdrawn"],
                ["debated", "ballot_ready"],
                ["debated", "withdrawn"],
                ["ballot_ready", "passed"],
                ["ballot_ready", "failed"],
            ],
        },
        "surfaces": ["origin", "port_crew_politics"],
        "change_kinds": ["adoption", "amendment", "replacement"],
        "stances": ["support", "oppose", "propose_amendment"],
        "ballots": ["yes", "no"],
        "majority_rules": ["strict_yes", "two_thirds_yes"],
        "cooldown_completed_watches": 3,
        "blocker_stages": [
            "challenge_pending",
            "active",
            "deferred_for_combat",
            "electorate_locked",
        ],
        "integer_bounds": {
            "signed_64": {"minimum": -(2**63), "maximum": 2**63 - 1},
            "weight": {"minimum": 1, "maximum": 64},
            "electorate": {"minimum": 1, "maximum": 256},
            "share_units": {"minimum": 0, "maximum": 256},
            "basis_points": {"minimum": 0, "maximum": 10000},
            "severity": {"minimum": 1, "maximum": 5},
            "watch_and_revision": {"minimum": 0, "maximum": 2**63 - 1},
        },
        "hooks": [
            {"id": hook_id, "owner_category": owner_category}
            for hook_id, owner_category in HOOKS
        ],
        "enforcement_modes": ["hard_guard", "breachable"],
        "article_event_schema": {
            "required": [
                "event_id",
                "sequence",
                "watch",
                "revision_id",
                "article_instance_id",
                "kind",
                "transaction_id",
            ]
        },
        "violation_fact_schema": {
            "event": "ArticleViolationRecorded",
            "required": [
                "fact_instance_id",
                "article_instance_id",
                "definition_id",
                "action_id",
                "actor_id",
                "subject_id",
                "watch",
                "severity",
                "visibility_rule",
                "causation_id",
            ],
        },
        "article_set_snapshot_schema": {
            "name": "ArticleSetSnapshotV1",
            "required": ["snapshot_id", "revision_id", "ordered_articles"],
            "article_required": ["article_instance_id", "definition_id", "category"],
            "reference_binding": "exact_structural_equality",
            "hash_algorithm": None,
        },
        "economy_projection_schema": {
            "required": [
                "snapshot_id",
                "source_article_id",
                "reserve_rule",
                "claimants",
                "vote_override",
            ],
            "vote_override": None,
        },
        "politics_projection_schema": {
            "required": ["id", "electorate_rule", "majority_rule"]
        },
        "diagnostic_precedence": [
            "JSON_INVALID",
            "ARTICLE_RULES_TYPE_INVALID",
            "ARTICLE_RULES_VERSION_MISMATCH",
            "ARTICLE_KEY_INVALID",
            "ARTICLE_INTEGER_INVALID",
            "ARTICLE_CATEGORY_INVALID",
            "ARTICLE_LIFECYCLE_INVALID",
            "ARTICLE_VOCABULARY_INVALID",
            "ARTICLE_HOOK_INVALID",
            "ARTICLE_ENFORCEMENT_INVALID",
            "ARTICLE_SCHEMA_INVALID",
            "ARTICLE_ID_DUPLICATE",
            "ARTICLE_CATALOG_INVALID",
            "ARTICLE_MATRIX_INVALID",
        ],
        "definitions": definitions,
        "conflict_matrix": matrix,
        "rng": None,
    }


class ArticleRulesValidationTests(unittest.TestCase):
    def verify(self, rules):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article-rules.json"
            path.write_text(json.dumps(rules), encoding="utf-8")
            return verify_article_rules(path)

    def assert_has_prefix(self, errors, prefix):
        self.assertTrue(
            any(error.startswith(prefix) for error in errors),
            msg=f"missing {prefix!r} in:\n" + "\n".join(errors),
        )

    def test_minimal_closed_rules_object_passes(self):
        self.assertEqual([], self.verify(minimal_rules()))

    def test_load_json_returns_diagnostic_instead_of_raising(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "malformed.json"
            path.write_text("{", encoding="utf-8")
            value, errors = load_json(path)
        self.assertIsNone(value)
        self.assert_has_prefix(errors, "[JSON_INVALID]")
        self.assertIn("fixture=article-rules transaction=rules", errors[0])

    def test_load_json_rejects_invalid_utf8_without_raising(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article-rules.json"
            path.write_bytes(b"\xff")
            value, errors = load_json(path)
        self.assertIsNone(value)
        self.assert_has_prefix(errors, "[JSON_INVALID]")
        self.assertIn("fixture=article-rules transaction=rules", errors[0])

    def test_rejects_rules_version_mismatch(self):
        rules = minimal_rules()
        rules["rules_version"] = 2
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_RULES_VERSION_MISMATCH]")

    def test_rejects_unknown_category(self):
        rules = minimal_rules()
        rules["categories"][-1] = "unknown"
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_CATEGORY_INVALID]")

    def test_rejects_missing_category(self):
        rules = minimal_rules()
        rules["categories"].pop()
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_CATEGORY_INVALID]")

    def test_rejects_wrong_container_type(self):
        rules = minimal_rules()
        rules["categories"] = {"not": "an array"}
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_CATEGORY_INVALID]")

    def test_rejects_missing_lifecycle_transition(self):
        rules = minimal_rules()
        rules["proposal_lifecycle"]["transitions"].pop()
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_LIFECYCLE_INVALID]")

    def test_rejects_arbitrary_hook_path(self):
        rules = minimal_rules()
        rules["hooks"][0]["id"] = "/state/company/gold"
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_HOOK_INVALID]")

    def test_rejects_foreign_category_hook(self):
        rules = minimal_rules()
        rules["definitions"][0]["hook_id"] = "conduct.discipline_rule"
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_HOOK_INVALID]")

    def test_rejects_untyped_hook_value(self):
        rules = minimal_rules()
        rules["definitions"][0]["hook_value"] = False
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_HOOK_INVALID]")

    def test_nested_wrong_types_return_diagnostics_without_raising(self):
        mutations = [
            ("hook ID", lambda rules: rules["hooks"][0].update({"id": {}})),
            (
                "enforcement",
                lambda rules: rules["definitions"][0].update({"enforcement": {}}),
            ),
            (
                "matrix cell",
                lambda rules: rules["conflict_matrix"][rules["definitions"][0]["id"]].update(
                    {rules["definitions"][1]["id"]: {}}
                ),
            ),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label):
                rules = minimal_rules()
                mutate(rules)
                self.assertTrue(self.verify(rules))

    def test_rejects_unknown_enforcement(self):
        rules = minimal_rules()
        rules["definitions"][0]["enforcement"] = "best_effort"
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_ENFORCEMENT_INVALID]")

    def test_rejects_boolean_integer(self):
        rules = minimal_rules()
        rules["cooldown_completed_watches"] = True
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_INTEGER_INVALID]")

    def test_rejects_integer_bounds_violation(self):
        rules = minimal_rules()
        rules["integer_bounds"]["weight"]["maximum"] = 65
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_INTEGER_INVALID]")

    def test_rejects_duplicate_definition_id(self):
        rules = minimal_rules()
        rules["definitions"][-1]["id"] = rules["definitions"][0]["id"]
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_ID_DUPLICATE]")

    def test_rejects_missing_projection_schema(self):
        rules = minimal_rules()
        del rules["politics_projection_schema"]
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_SCHEMA_INVALID]")

    def test_rejects_non_null_vote_override(self):
        rules = minimal_rules()
        rules["economy_projection_schema"]["vote_override"] = "captain_breaks_tie"
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_SCHEMA_INVALID]")

    def test_diagnostics_use_declared_precedence_and_lexical_tiebreak(self):
        rules = minimal_rules()
        rules["rules_version"] = 2
        rules["cooldown_completed_watches"] = True
        rules["categories"][-1] = "unknown"
        rules["z_unknown"] = None
        rules["a_unknown"] = None
        errors = self.verify(rules)
        self.assertEqual(
            [
                "ARTICLE_RULES_VERSION_MISMATCH",
                "ARTICLE_KEY_INVALID",
                "ARTICLE_KEY_INVALID",
                "ARTICLE_INTEGER_INVALID",
                "ARTICLE_CATEGORY_INVALID",
            ],
            [error.split("]", 1)[0][1:] for error in errors],
        )
        key_errors = [error for error in errors if error.startswith("[ARTICLE_KEY_INVALID]")]
        self.assertEqual(sorted(key_errors), key_errors)
        self.assertEqual(errors, self.verify(rules))

    def test_validation_does_not_mutate_loaded_rules(self):
        rules = minimal_rules()
        before = copy.deepcopy(rules)
        self.verify(rules)
        self.assertEqual(before, rules)


class ArticleCatalogValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules, errors = load_json(RULES_PATH)
        if errors:
            raise AssertionError(errors)

    def load_catalog(self):
        catalog, errors = load_json(CATALOG_PATH)
        self.assertEqual([], errors)
        return catalog

    def load_matrix(self):
        matrix, errors = load_json(MATRIX_PATH)
        self.assertEqual([], errors)
        return matrix

    def verify_catalog_value(self, catalog):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article-definitions.json"
            path.write_text(json.dumps(catalog), encoding="utf-8")
            return verify_article_catalog(path, self.rules)

    def verify_matrix_value(self, matrix, definitions):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "conflict-matrix.json"
            path.write_text(json.dumps(matrix), encoding="utf-8")
            return verify_conflict_matrix(path, self.rules, definitions)

    def assert_code(self, diagnostics, code):
        self.assertTrue(
            any(diagnostic.startswith(f"[{code}]") for diagnostic in diagnostics),
            msg="\n".join(diagnostics),
        )

    def article_set(self, selected_ids):
        definitions = self.definitions_by_id()
        return {
            "schema_version": 1,
            "article_set_id": "article_set.test",
            "revision": 1,
            "revision_id": "article_set_revision.test.001",
            "instances": [
                {
                    "article_instance_id": f"article_instance.test.{index + 1}",
                    "article_definition_id": definition_id,
                    "definition_version": 1,
                    "category": definitions[definition_id]["category"],
                    "adopted_watch": 0,
                    "adoption_transaction_id": "article_transaction.test.bootstrap",
                }
                for index, definition_id in enumerate(selected_ids)
            ],
            "category_cooldowns": {category: None for category in CATEGORIES},
            "last_resolved_port_call_id": None,
        }

    def definitions_by_id(self):
        return {
            definition["id"]: definition
            for definition in self.load_catalog()["definitions"]
        }

    def test_locked_catalog_has_exact_ten_v1_definitions_and_closed_schema(self):
        catalog = self.load_catalog()
        self.assertEqual(
            {
                "schema_version",
                "known_capabilities",
                "baseline_definition_ids",
                "amendment_successors",
                "definitions",
            },
            set(catalog),
        )
        self.assertEqual(1, catalog["schema_version"])
        self.assertEqual(["eligible_officer_concurrence"], catalog["known_capabilities"])
        self.assertEqual(BASELINE_DEFINITION_IDS, catalog["baseline_definition_ids"])
        self.assertEqual(LOCKED_DEFINITION_IDS, [item["id"] for item in catalog["definitions"]])
        self.assertEqual(10, len(set(LOCKED_DEFINITION_IDS)))
        self.assertEqual(
            [
                {
                    "from_definition_id": "article.prize.equal_hands.v1",
                    "to_definition_id": "article.prize.deep_chest.v1",
                },
                {
                    "from_definition_id": "article.welfare.fixed_claims.v1",
                    "to_definition_id": "article.welfare.generous_claims.v1",
                },
                {
                    "from_definition_id": "article.governance.whole_company.v1",
                    "to_definition_id": "article.governance.entrenched.v1",
                },
            ],
            catalog["amendment_successors"],
        )
        for definition in catalog["definitions"]:
            self.assertEqual(DEFINITION_KEYS_V1, set(definition))
            self.assertEqual(1, definition["schema_version"])
            self.assertEqual(1, definition["definition_version"])
            self.assertEqual("fictional_composite", definition["historical_posture"])
            self.assertEqual([], definition["capabilities_provided"])
            self.assertEqual([], definition["capabilities_required"])
            self.assertEqual(1, len(definition["hooks"]))
        self.assertEqual([], verify_article_catalog(CATALOG_PATH, self.rules))

    def test_locked_typed_hook_values_are_verbatim(self):
        definitions = self.definitions_by_id()
        payloads = {
            definition_id: definition["hooks"][0]["payload"]
            for definition_id, definition in definitions.items()
        }
        self.assertEqual(
            {"reserve_basis_points": 1000, "role_share_units": {"ordinary": 2, "captain": 4, "quartermaster": 4, "other_officer": 3}},
            payloads["article.prize.equal_hands.v1"],
        )
        self.assertEqual(
            {"reserve_basis_points": 2500, "role_share_units": {"ordinary": 2, "captain": 3, "quartermaster": 3, "other_officer": 3}},
            payloads["article.prize.deep_chest.v1"],
        )
        self.assertEqual(
            {"eligible_injuries": ["treatment", "incapacitation", "permanent_loss"], "compensation_units": [5, 15, 30]},
            payloads["article.welfare.fixed_claims.v1"],
        )
        self.assertEqual(
            {"eligible_injuries": ["treatment", "incapacitation", "permanent_loss"], "compensation_units": [8, 20, 40]},
            payloads["article.welfare.generous_claims.v1"],
        )
        self.assertEqual("strict_yes", payloads["article.governance.whole_company.v1"]["adoption_majority_rule"])
        self.assertEqual("two_thirds_yes", payloads["article.governance.entrenched.v1"]["adoption_majority_rule"])
        self.assertEqual("captain", payloads["article.command.captains_danger.v1"]["ordinary_attack_authority"])
        self.assertEqual("eligible_officer_concurrence", payloads["article.command.council_before_action.v1"]["ordinary_attack_authority"])
        self.assertEqual("breachable", payloads["article.discipline.no_concealed_prize.v1"]["enforcement"])
        self.assertEqual("hard_guard", payloads["article.discipline.measured_punishment.v1"]["enforcement"])

    def test_rejects_lineage_successor_hook_provider_and_capability_mutations(self):
        mutations = []
        catalog = self.load_catalog()
        catalog["definitions"][2]["lineage_id"] = catalog["definitions"][0]["lineage_id"]
        mutations.append(("cross-category lineage", catalog, "ARTICLE_CATALOG_INVALID"))
        catalog = self.load_catalog()
        catalog["amendment_successors"].pop()
        mutations.append(("undeclared successor", catalog, "ARTICLE_CATALOG_INVALID"))
        catalog = self.load_catalog()
        catalog["definitions"][2]["hooks"][0]["kind"] = "ledger.obligation_priority"
        mutations.append(("foreign welfare ledger priority", catalog, "ARTICLE_HOOK_INVALID"))
        catalog = self.load_catalog()
        catalog["definitions"][0]["hooks"].append(copy.deepcopy(catalog["definitions"][0]["hooks"][0]))
        mutations.append(("duplicate provider", catalog, "ARTICLE_HOOK_INVALID"))
        for label, mutated, code in mutations:
            with self.subTest(label=label):
                self.assert_code(self.verify_catalog_value(mutated), code)

        definitions = self.definitions_by_id()
        definitions[BASELINE_DEFINITION_IDS[0]]["capabilities_required"] = ["eligible_officer_concurrence"]
        result, diagnostics = resolve_article_set(
            self.article_set(BASELINE_DEFINITION_IDS), definitions, self.load_matrix()
        )
        self.assertIsNone(result)
        self.assert_code(diagnostics, "ARTICLE_CAPABILITY_UNSATISFIED")

    def test_rejects_locked_prototype_payload_drift(self):
        catalog = self.load_catalog()
        catalog["definitions"][0]["hooks"][0]["payload"]["reserve_basis_points"] = 1001
        self.assert_code(self.verify_catalog_value(catalog), "ARTICLE_CATALOG_INVALID")

    def test_malformed_nested_catalog_types_return_diagnostics_without_raising(self):
        for label, mutate in (
            ("capability object", lambda catalog: catalog["definitions"][0].update({"capabilities_required": [{}]})),
            ("hook object", lambda catalog: catalog["definitions"][0]["hooks"][0].update({"kind": {}})),
            ("category object", lambda catalog: catalog["definitions"][0].update({"category": {}})),
        ):
            with self.subTest(label=label):
                catalog = self.load_catalog()
                mutate(catalog)
                self.assertTrue(self.verify_catalog_value(catalog))

    def test_complete_symmetric_matrix_and_pair_resolution_are_order_independent(self):
        matrix = self.load_matrix()
        definitions = self.definitions_by_id()
        self.assertEqual(
            {"schema_version", "definition_ids", "classifications", "capability_requirements"},
            set(matrix),
        )
        self.assertEqual(LOCKED_DEFINITION_IDS, matrix["definition_ids"])
        self.assertEqual([], matrix["capability_requirements"])
        self.assertEqual(10, len(matrix["classifications"]))
        self.assertEqual(100, sum(len(row) for row in matrix["classifications"].values()))
        for row_id in LOCKED_DEFINITION_IDS:
            row = matrix["classifications"][row_id]
            self.assertEqual(set(LOCKED_DEFINITION_IDS), set(row))
            for column_id in LOCKED_DEFINITION_IDS:
                self.assertEqual("self" if row_id == column_id else row[column_id], row[column_id])
                self.assertEqual(row[column_id], matrix["classifications"][column_id][row_id])
                if definitions[row_id]["category"] == definitions[column_id]["category"] and row_id != column_id:
                    self.assertEqual("incompatible", row[column_id])
        self.assertEqual(
            "incompatible",
            matrix["classifications"]["article.governance.entrenched.v1"]["article.command.captains_danger.v1"],
        )
        self.assertEqual([], verify_conflict_matrix(MATRIX_PATH, self.rules, definitions))

        cross_category_pairs = []
        for left_index, left_id in enumerate(LOCKED_DEFINITION_IDS):
            for right_id in LOCKED_DEFINITION_IDS[left_index + 1 :]:
                if definitions[left_id]["category"] != definitions[right_id]["category"]:
                    cross_category_pairs.append((left_id, right_id))
        self.assertEqual(40, len(cross_category_pairs))
        for left_id, right_id in cross_category_pairs:
            selected = BASELINE_DEFINITION_IDS.copy()
            for definition_id in (left_id, right_id):
                category_index = CATEGORIES.index(definitions[definition_id]["category"])
                selected[category_index] = definition_id
            forward, forward_errors = resolve_article_set(self.article_set(selected), definitions, matrix)
            reverse_set = self.article_set(selected)
            reverse_set["instances"].reverse()
            reverse, reverse_errors = resolve_article_set(reverse_set, definitions, matrix)
            with self.subTest(left=left_id, right=right_id):
                self.assertEqual(forward_errors, reverse_errors)
                self.assertEqual(forward, reverse)

    def test_matrix_rejects_missing_and_asymmetric_cells(self):
        definitions = self.definitions_by_id()
        matrix = self.load_matrix()
        del matrix["classifications"][LOCKED_DEFINITION_IDS[0]][LOCKED_DEFINITION_IDS[1]]
        self.assert_code(self.verify_matrix_value(matrix, definitions), "ARTICLE_MATRIX_INVALID")
        matrix = self.load_matrix()
        matrix["classifications"][LOCKED_DEFINITION_IDS[0]][LOCKED_DEFINITION_IDS[2]] = "incompatible"
        self.assert_code(self.verify_matrix_value(matrix, definitions), "ARTICLE_MATRIX_INVALID")

    def test_set_resolution_rejects_unhashable_matrix_enum_values(self):
        for malformed in ({}, []):
            with self.subTest(malformed=malformed):
                matrix = self.load_matrix()
                matrix["classifications"][BASELINE_DEFINITION_IDS[0]][
                    BASELINE_DEFINITION_IDS[1]
                ] = malformed
                result, diagnostics = resolve_article_set(
                    self.article_set(BASELINE_DEFINITION_IDS),
                    self.definitions_by_id(),
                    matrix,
                )
                self.assertIsNone(result)
                self.assert_code(diagnostics, "ARTICLE_MATRIX_INVALID")

    def test_set_resolution_rejects_boolean_and_signed_64_bounds(self):
        definitions = self.definitions_by_id()
        matrix = self.load_matrix()
        article_set = self.article_set(BASELINE_DEFINITION_IDS)
        article_set["instances"][0]["adopted_watch"] = True
        result, diagnostics = resolve_article_set(article_set, definitions, matrix)
        self.assertIsNone(result)
        self.assert_code(diagnostics, "ARTICLE_INTEGER_INVALID")

    def test_set_resolution_requires_unique_ids_owned_hooks_and_explicit_matrix_cells(self):
        matrix = self.load_matrix()
        article_set = self.article_set(BASELINE_DEFINITION_IDS)
        article_set["instances"][1]["article_instance_id"] = article_set["instances"][0]["article_instance_id"]
        result, diagnostics = resolve_article_set(article_set, self.definitions_by_id(), matrix)
        self.assertIsNone(result)
        self.assert_code(diagnostics, "ARTICLE_ID_DUPLICATE")

        definitions = self.definitions_by_id()
        definitions[BASELINE_DEFINITION_IDS[0]]["hooks"] = []
        result, diagnostics = resolve_article_set(self.article_set(BASELINE_DEFINITION_IDS), definitions, matrix)
        self.assertIsNone(result)
        self.assert_code(diagnostics, "ARTICLE_HOOK_INVALID")

        definitions = self.definitions_by_id()
        definitions[BASELINE_DEFINITION_IDS[0]]["hooks"][0]["kind"] = "foreign.unique_hook"
        result, diagnostics = resolve_article_set(self.article_set(BASELINE_DEFINITION_IDS), definitions, matrix)
        self.assertIsNone(result)
        self.assert_code(diagnostics, "ARTICLE_HOOK_INVALID")

        matrix = self.load_matrix()
        del matrix["classifications"][BASELINE_DEFINITION_IDS[0]][BASELINE_DEFINITION_IDS[1]]
        result, diagnostics = resolve_article_set(self.article_set(BASELINE_DEFINITION_IDS), self.definitions_by_id(), matrix)
        self.assertIsNone(result)
        self.assert_code(diagnostics, "ARTICLE_MATRIX_INVALID")

        article_set = self.article_set(BASELINE_DEFINITION_IDS)
        article_set["revision"] = 2**63
        result, diagnostics = resolve_article_set(article_set, definitions, matrix)
        self.assertIsNone(result)
        self.assert_code(diagnostics, "ARTICLE_INTEGER_INVALID")

    def test_set_resolution_prevalidates_consumed_definition_capabilities_and_hooks(self):
        mutations = [
            (
                "capability container",
                "ARTICLE_CATALOG_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[0]].update(
                    {"capabilities_provided": {}}
                ),
            ),
            (
                "capability entry",
                "ARTICLE_CATALOG_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[0]].update(
                    {"capabilities_required": [{}]}
                ),
            ),
            (
                "Boolean reserve",
                "ARTICLE_HOOK_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[0]]["hooks"][0][
                    "payload"
                ].update({"reserve_basis_points": True}),
            ),
            (
                "unknown majority",
                "ARTICLE_HOOK_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[2]]["hooks"][0][
                    "payload"
                ].update({"adoption_majority_rule": "captain_decides"}),
            ),
            (
                "object majority",
                "ARTICLE_HOOK_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[2]]["hooks"][0][
                    "payload"
                ].update({"adoption_majority_rule": {}}),
            ),
            (
                "object command authority",
                "ARTICLE_HOOK_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[3]]["hooks"][0][
                    "payload"
                ].update({"ordinary_attack_authority": {}}),
            ),
            (
                "unknown enforcement",
                "ARTICLE_HOOK_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[4]]["hooks"][0][
                    "payload"
                ].update({"enforcement": "spectacle"}),
            ),
            (
                "object enforcement",
                "ARTICLE_HOOK_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[4]]["hooks"][0][
                    "payload"
                ].update({"enforcement": {}}),
            ),
            (
                "untyped payload",
                "ARTICLE_HOOK_INVALID",
                lambda definitions: definitions[BASELINE_DEFINITION_IDS[1]]["hooks"][0].update(
                    {"payload": []}
                ),
            ),
        ]
        for label, code, mutate in mutations:
            with self.subTest(label=label):
                definitions = self.definitions_by_id()
                mutate(definitions)
                result, diagnostics = resolve_article_set(
                    self.article_set(BASELINE_DEFINITION_IDS),
                    definitions,
                    self.load_matrix(),
                )
                self.assertIsNone(result)
                self.assert_code(diagnostics, code)


class ArticleAdoptionFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules, errors = load_json(RULES_PATH)
        if errors:
            raise AssertionError(errors)
        cls.catalog, errors = load_json(CATALOG_PATH)
        if errors:
            raise AssertionError(errors)
        cls.matrix, errors = load_json(MATRIX_PATH)
        if errors:
            raise AssertionError(errors)
        cls.definitions = {definition["id"]: definition for definition in cls.catalog["definitions"]}

    def load_fixture(self, name):
        fixture, errors = load_json(FIXTURE_DIRECTORY / name)
        self.assertEqual([], errors)
        return fixture

    def transaction(self, fixture, case, before, submitted_input):
        return {
            "fixture_id": fixture["id"],
            "case_id": case["id"],
            "before": copy.deepcopy(before),
            "submitted_input": copy.deepcopy(submitted_input),
        }

    def test_exact_four_fixture_files_and_locked_root_case_input_schemas(self):
        present = sorted(path.name for path in FIXTURE_DIRECTORY.glob("*.json"))
        self.assertEqual(FIXTURE_NAMES_001_004, present[:4])
        case_count = 0
        input_count = 0
        for name in FIXTURE_NAMES_001_004:
            fixture = self.load_fixture(name)
            self.assertEqual({"schema_version", "rules_version", "id", "purpose", "cases"}, set(fixture))
            self.assertEqual(1, fixture["schema_version"])
            self.assertEqual(1, fixture["rules_version"])
            for case in fixture["cases"]:
                case_count += 1
                self.assertEqual(
                    {"id", "before", "submitted_inputs", "expected_events", "expected_after", "expected_projections", "run_loss", "loss_reason"},
                    set(case),
                )
                self.assertFalse(case["run_loss"])
                self.assertIsNone(case["loss_reason"])
                self.assertEqual([], case["expected_projections"])
                for submitted_input in case["submitted_inputs"]:
                    input_count += 1
                    self.assertEqual(
                        {"id", "command", "payload", "expected_acceptance", "expected_diagnostics", "expected_event_ids"},
                        set(submitted_input),
                    )
        self.assertEqual(5, case_count)
        self.assertEqual(5, input_count)

    def test_replays_every_input_and_compares_full_events_and_after_state(self):
        for name in FIXTURE_NAMES_001_004:
            fixture = self.load_fixture(name)
            self.assertEqual([], verify_article_fixture(FIXTURE_DIRECTORY / name, self.rules, self.definitions, self.matrix))
            for case in fixture["cases"]:
                before = copy.deepcopy(case["before"])
                emitted = []
                for submitted_input in case["submitted_inputs"]:
                    after, events, diagnostics = resolve_article_transaction(
                        self.transaction(fixture, case, before, submitted_input),
                        self.rules,
                        self.definitions,
                        self.matrix,
                    )
                    with self.subTest(fixture=fixture["id"], case=case["id"], input=submitted_input["id"]):
                        self.assertEqual(submitted_input["expected_diagnostics"], diagnostics)
                        self.assertEqual(
                            [event["event_id"] for event in events],
                            submitted_input["expected_event_ids"],
                        )
                    emitted.extend(events)
                    before = after
                self.assertEqual(case["expected_events"], emitted)
                self.assertEqual(case["expected_after"], before)

    def test_resolver_uses_authored_payload_event_ids_not_fixture_expectations(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        submitted_input = copy.deepcopy(case["submitted_inputs"][0])
        authored_ids = submitted_input["payload"]["event_ids"]
        submitted_input["expected_event_ids"] = ["fixture_expectation.must_not_author_runtime_event"] * 3
        _after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(authored_ids, [event["event_id"] for event in events])

    def test_bootstrap_and_locked_adoption_totals_and_mutation_boundaries(self):
        fixture_001 = self.load_fixture(FIXTURE_NAMES_001_004[0])
        bootstrap = fixture_001["cases"][0]
        self.assertEqual(
            ["ArticleInstanceAdopted"] * 5 + ["ArticleSetFounded"],
            [event["kind"] for event in bootstrap["expected_events"]],
        )
        self.assertEqual(0, bootstrap["before"]["article_set"]["revision"])
        self.assertEqual(1, bootstrap["expected_after"]["article_set"]["revision"])
        self.assertEqual(BASELINE_DEFINITION_IDS, [item["article_definition_id"] for item in bootstrap["expected_after"]["article_set"]["instances"]])

        expected_totals = {
            "fixture.article_adoption.001": (10, 7, 3, "passed"),
            "fixture.article_adoption.002": (12, 7, 5, "passed"),
            "fixture.article_adoption.003": (10, 5, 5, "failed"),
        }
        for name in FIXTURE_NAMES_001_004[:3]:
            fixture = self.load_fixture(name)
            ballot_cases = [case for case in fixture["cases"] if case["submitted_inputs"][0]["command"] == "resolve_article_ballot"]
            for case in ballot_cases:
                ballot_event = case["expected_events"][0]
                eligible, yes, no, outcome = expected_totals[fixture["id"]]
                self.assertEqual((eligible, yes, no, outcome), (ballot_event["eligible_weight"], ballot_event["yes_weight"], ballot_event["no_weight"], ballot_event["outcome"]))
                self.assertEqual(case["before"]["article_set"]["revision"] + 1, case["expected_after"]["article_set"]["revision"])
        failed_case = self.load_fixture(FIXTURE_NAMES_001_004[2])["cases"][0]
        self.assertEqual(
            failed_case["before"]["article_set"]["instances"],
            failed_case["expected_after"]["article_set"]["instances"],
        )
        self.assertEqual(["ArticleBallotResolved"], [event["kind"] for event in failed_case["expected_events"]])

    def test_two_thirds_uses_preproposal_governance_and_exact_integer_comparison(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = copy.deepcopy(fixture["cases"][0])
        governance = case["before"]["article_set"]["instances"][2]
        governance["article_definition_id"] = "article.governance.entrenched.v1"
        command = case["before"]["article_set"]["instances"][3]
        command["article_definition_id"] = "article.command.council_before_action.v1"
        submitted_input = case["submitted_inputs"][0]
        submitted_input["payload"]["ballots"][1]["choice"] = "yes"
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual([], diagnostics)
        self.assertEqual((12, 8, 4, "two_thirds_yes", "passed"), (events[0]["eligible_weight"], events[0]["yes_weight"], events[0]["no_weight"], events[0]["majority_rule"], events[0]["outcome"]))
        self.assertNotEqual(case["before"]["article_set"]["instances"], after["article_set"]["instances"])

        submitted_input["payload"]["ballots"][1]["choice"] = "no"
        submitted_input["payload"]["event_ids"] = [submitted_input["payload"]["event_ids"][0]]
        submitted_input["expected_event_ids"] = [submitted_input["expected_event_ids"][0]]
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual([], diagnostics)
        self.assertEqual((12, 7, 5, "two_thirds_yes", "failed"), (events[0]["eligible_weight"], events[0]["yes_weight"], events[0]["no_weight"], events[0]["majority_rule"], events[0]["outcome"]))
        self.assertEqual(case["before"]["article_set"]["instances"], after["article_set"]["instances"])

    def test_invalid_overlap_and_ineligible_ballot_reject_before_tally_without_mutation(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[3])
        case = fixture["cases"][0]
        submitted_input = case["submitted_inputs"][0]
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual(
            ["[ARTICLE_ADOPTION_ELECTORATE_INVALID] fixture=fixture.article_adoption.004 transaction=article_transaction.004 detail=invalid accepted pre-vote electorate"],
            diagnostics,
        )
        self.assertEqual(case["before"], after)
        self.assertEqual([], events)

        valid_fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        valid_case = copy.deepcopy(valid_fixture["cases"][0])
        duplicate_member_input = valid_case["submitted_inputs"][0]
        duplicate_member_input["payload"]["electorate"]["cohorts"][0]["members"].append(
            copy.deepcopy(duplicate_member_input["payload"]["electorate"]["cohorts"][0]["members"][0])
        )
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(valid_fixture, valid_case, valid_case["before"], duplicate_member_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertTrue(diagnostics[0].startswith("[ARTICLE_ADOPTION_ELECTORATE_INVALID]"))
        self.assertEqual(valid_case["before"], after)
        self.assertEqual([], events)

    def test_boolean_revision_rejects_without_tally_or_mutation(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        submitted_input = copy.deepcopy(case["submitted_inputs"][0])
        submitted_input["payload"]["expected_revision"] = True
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertTrue(diagnostics[0].startswith("[ARTICLE_ADOPTION_INPUT_INVALID]"))
        self.assertEqual(case["before"], after)
        self.assertEqual([], events)

    def test_ballot_requires_ready_phase_fresh_port_and_bounded_cooldown(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        mutations = [
            ("not ballot ready", lambda before, submitted: before.update({"proposal_stage": None})),
            (
                "same port",
                lambda before, submitted: before["article_set"].update(
                    {"last_resolved_port_call_id": submitted["payload"]["port_call_id"]}
                ),
            ),
            ("missing port ID", lambda before, submitted: submitted["payload"].update({"port_call_id": None})),
            (
                "cooldown overflow",
                lambda before, submitted: (
                    before.update({"watch": 2**63 - 1}),
                    submitted["payload"].update({"watch": 2**63 - 1}),
                ),
            ),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label):
                before = copy.deepcopy(case["before"])
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                mutate(before, submitted_input)
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, before, submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(diagnostics)
                self.assertEqual(before, after)
                self.assertEqual([], events)

    def test_ballot_ids_and_event_ids_are_unique_and_exact(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        for label, mutate in (
            (
                "duplicate ballot ID",
                lambda submitted: submitted["payload"]["ballots"][1].update(
                    {"id": submitted["payload"]["ballots"][0]["id"]}
                ),
            ),
            (
                "surplus event ID",
                lambda submitted: submitted["payload"]["event_ids"].append("article_event.surplus"),
            ),
        ):
            with self.subTest(label=label):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                mutate(submitted_input)
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(diagnostics)
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)

    def test_malformed_current_state_and_fixture_payload_return_diagnostics_without_raising(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]

        before = copy.deepcopy(case["before"])
        before["article_set"]["category_cooldowns"] = []
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, before, case["submitted_inputs"][0]),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertTrue(diagnostics)
        self.assertEqual(before, after)
        self.assertEqual([], events)

        before = copy.deepcopy(case["before"])
        before["article_set"]["instances"][-1]["article_definition_id"] = "article.unknown"
        submitted_input = copy.deepcopy(case["submitted_inputs"][0])
        submitted_input["payload"].update(
            {
                "change_kind": "replacement",
                "proposed_definition_id": "article.discipline.measured_punishment.v1",
                "replaced_article_instance_id": before["article_set"]["instances"][-1][
                    "article_instance_id"
                ],
            }
        )
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, before, submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertTrue(
            diagnostics[0].startswith("[ARTICLE_ADOPTION_SET_INVALID]"),
            msg="\n".join(diagnostics),
        )
        self.assertEqual(before, after)
        self.assertEqual([], events)

        malformed = copy.deepcopy(fixture)
        malformed["cases"][0]["submitted_inputs"][0]["payload"] = []
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "malformed_fixture.json"
            path.write_text(json.dumps(malformed), encoding="utf-8")
            self.assertTrue(verify_article_fixture(path, self.rules, self.definitions, self.matrix))

    def test_malformed_prospective_definition_rejects_before_category_or_lineage_access(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        definitions = copy.deepcopy(self.definitions)
        definitions["article.prize.deep_chest.v1"] = []
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], case["submitted_inputs"][0]),
            self.rules,
            definitions,
            self.matrix,
        )
        self.assertTrue(
            diagnostics[0].startswith("[ARTICLE_CATALOG_INVALID]"),
            msg="\n".join(diagnostics),
        )
        self.assertEqual(case["before"], after)
        self.assertEqual([], events)

    def test_malformed_ballot_choice_returns_electorate_diagnostic_without_mutation(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        for malformed in ({}, [], True):
            with self.subTest(malformed=malformed):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                submitted_input["payload"]["ballots"][0]["choice"] = malformed
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(
                    diagnostics[0].startswith("[ARTICLE_ADOPTION_ELECTORATE_INVALID]"),
                    msg="\n".join(diagnostics),
                )
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)

    def test_malformed_change_kind_returns_input_diagnostic_without_mutation(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        for malformed in ({}, [], True):
            with self.subTest(malformed=malformed):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                submitted_input["payload"]["change_kind"] = malformed
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(
                    diagnostics[0].startswith("[ARTICLE_ADOPTION_INPUT_INVALID]"),
                    msg="\n".join(diagnostics),
                )
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)

    def test_other_malformed_transaction_membership_values_return_diagnostics(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        mutations = (
            (
                "ballot voter ID",
                "ARTICLE_ADOPTION_ELECTORATE_INVALID",
                lambda before, submitted, value: submitted["payload"]["ballots"][0].update(
                    {"voter_id": value}
                ),
            ),
            (
                "surface",
                "ARTICLE_ADOPTION_INPUT_INVALID",
                lambda before, submitted, value: (
                    before.update({"surface": value}),
                    submitted["payload"].update({"surface": value}),
                ),
            ),
            (
                "challenge stage",
                "ARTICLE_ADOPTION_INPUT_INVALID",
                lambda before, submitted, value: before.update({"challenge_stage": value}),
            ),
        )
        for label, code, mutate in mutations:
            for malformed in ({}, [], True):
                with self.subTest(label=label, malformed=malformed):
                    before = copy.deepcopy(case["before"])
                    submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                    mutate(before, submitted_input, malformed)
                    after, events, diagnostics = resolve_article_transaction(
                        self.transaction(fixture, case, before, submitted_input),
                        self.rules,
                        self.definitions,
                        self.matrix,
                    )
                    self.assertTrue(
                        diagnostics[0].startswith(f"[{code}]"),
                        msg="\n".join(diagnostics),
                    )
                    self.assertEqual(before, after)
                    self.assertEqual([], events)

    def test_new_identity_roles_are_nonempty_fresh_and_namespace_distinct(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        current_revision_id = case["before"]["article_set"]["revision_id"]
        current_instance_id = case["before"]["article_set"]["instances"][0][
            "article_instance_id"
        ]
        current_adoption_id = case["before"]["article_set"]["instances"][0][
            "adoption_transaction_id"
        ]
        mutations = [
            ("null transaction", lambda item: item["payload"].update({"transaction_id": None})),
            ("Boolean proposal", lambda item: item["payload"].update({"proposal_id": True})),
            ("empty vote", lambda item: item["payload"].update({"vote_id": ""})),
            (
                "null electorate snapshot",
                lambda item: item["payload"]["electorate"].update({"id": None}),
            ),
            (
                "Boolean Article terms snapshot",
                lambda item: item["payload"]["electorate"].update(
                    {"article_terms_snapshot_id": False}
                ),
            ),
            (
                "reused revision",
                lambda item: item["payload"].update({"revision_id": current_revision_id}),
            ),
            (
                "reused removed instance",
                lambda item: item["payload"].update({"article_instance_id": current_instance_id}),
            ),
            (
                "reused prior adoption transaction",
                lambda item: item["payload"].update({"transaction_id": current_adoption_id}),
            ),
            (
                "proposal and vote collision",
                lambda item: item["payload"].update({"proposal_id": item["payload"]["vote_id"]}),
            ),
            (
                "adoption input and transaction collision",
                lambda item: item.update({"id": item["payload"]["transaction_id"]}),
            ),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                mutate(submitted_input)
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(
                    diagnostics[0].startswith("[ARTICLE_ADOPTION_ID_INVALID]"),
                    msg="\n".join(diagnostics),
                )
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)

    def test_founding_identity_roles_are_nonempty_fresh_and_distinct(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[0])
        case = fixture["cases"][0]
        mutations = [
            ("Boolean transaction", lambda item: item["payload"].update({"transaction_id": True})),
            (
                "reused current revision",
                lambda item: item["payload"].update(
                    {"revision_id": case["before"]["article_set"]["revision_id"]}
                ),
            ),
            (
                "Boolean instance",
                lambda item: item["payload"]["article_instance_ids"].__setitem__(0, False),
            ),
            (
                "input and transaction collision",
                lambda item: item.update({"id": item["payload"]["transaction_id"]}),
            ),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                mutate(submitted_input)
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(
                    diagnostics[0].startswith("[ARTICLE_ADOPTION_ID_INVALID]"),
                    msg="\n".join(diagnostics),
                )
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)

    def test_excluded_roster_uses_canonical_week_two_id_reason_schema(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        valid_excluded = {
            "id": "crew.excluded.test",
            "reason": "dead",
        }
        locked_invalid_fixture = self.load_fixture(FIXTURE_NAMES_001_004[3])
        self.assertEqual(
            [{"id": "crew.dead", "reason": "dead"}],
            locked_invalid_fixture["cases"][0]["submitted_inputs"][0]["payload"][
                "electorate"
            ]["excluded_members"],
        )
        for reason in ("dead", "missing", "incapacitated", "ineligible"):
            with self.subTest(valid_reason=reason):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                member = copy.deepcopy(valid_excluded)
                member["reason"] = reason
                submitted_input["payload"]["electorate"]["excluded_members"] = [member]
                _after, _events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertEqual([], diagnostics)

        mutations = [
            ("active reason", lambda member: member.update({"reason": "active"})),
            ("unknown reason", lambda member: member.update({"reason": "marooned"})),
            ("object reason", lambda member: member.update({"reason": {}})),
            ("Boolean reason", lambda member: member.update({"reason": True})),
            ("null reason", lambda member: member.update({"reason": None})),
            ("empty ID", lambda member: member.update({"id": ""})),
            ("named overlap", lambda member: member.update({"id": "crew.mercer"})),
            ("legacy weight key", lambda member: member.update({"weight": 1})),
            ("unknown key", lambda member: member.update({"note": "copy only"})),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                member = copy.deepcopy(valid_excluded)
                mutate(member)
                submitted_input["payload"]["electorate"]["excluded_members"] = [member]
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(
                    diagnostics[0].startswith("[ARTICLE_ADOPTION_ELECTORATE_INVALID]"),
                    msg="\n".join(diagnostics),
                )
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)


class ArticleConflictFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules, errors = load_json(RULES_PATH)
        if errors:
            raise AssertionError(errors)
        cls.catalog, errors = load_json(CATALOG_PATH)
        if errors:
            raise AssertionError(errors)
        cls.matrix, errors = load_json(MATRIX_PATH)
        if errors:
            raise AssertionError(errors)
        cls.definitions = {
            definition["id"]: definition for definition in cls.catalog["definitions"]
        }

    def load_fixture(self, name):
        fixture, errors = load_json(FIXTURE_DIRECTORY / name)
        self.assertEqual([], errors)
        return fixture

    def resolve(self, fixture, case, before, submitted_input, *, definitions=None, matrix=None):
        return resolve_article_transaction(
            {
                "fixture_id": fixture["id"],
                "case_id": case["id"],
                "before": copy.deepcopy(before),
                "submitted_input": copy.deepcopy(submitted_input),
            },
            self.rules,
            self.definitions if definitions is None else definitions,
            self.matrix if matrix is None else matrix,
        )

    def assert_rejection_is_pure(self, before, after, events, diagnostics, code):
        self.assertTrue(diagnostics, "expected rejection diagnostics")
        self.assertTrue(diagnostics[0].startswith(f"[{code}]"), msg="\n".join(diagnostics))
        self.assertEqual(before, after)
        self.assertEqual([], events)

    def freshen_ballot_identities(self, submitted_input, suffix):
        payload = submitted_input["payload"]
        submitted_input["id"] = f"submitted_input.mutation.{suffix}"
        for key in (
            "transaction_id",
            "proposal_id",
            "vote_id",
            "revision_id",
            "article_instance_id",
        ):
            payload[key] = f"{key}.mutation.{suffix}"
        payload["electorate"]["id"] = f"article_electorate.mutation.{suffix}"
        payload["electorate"]["article_terms_snapshot_id"] = (
            f"politics_projection.mutation.{suffix}"
        )
        for index, ballot in enumerate(payload["ballots"]):
            ballot["id"] = f"article_ballot.mutation.{suffix}.{index + 1}"
        payload["event_ids"] = [
            f"article_event.mutation.{suffix}.{index + 1}"
            for index in range(len(payload["event_ids"]))
        ]

    def failed_port_ballot(self, case, before, suffix, watch, port_call_id):
        submitted_input = copy.deepcopy(case["submitted_inputs"][0])
        self.freshen_ballot_identities(submitted_input, suffix)
        payload = submitted_input["payload"]
        payload.update(
            {
                "expected_revision": before["article_set"]["revision"],
                "revision_id": f"article_set_revision.mutation.{suffix}",
                "watch": watch,
                "port_call_id": port_call_id,
            }
        )
        for ballot in payload["ballots"]:
            ballot["choice"] = "no"
        payload["event_ids"] = [f"article_event.mutation.{suffix}.1"]
        return submitted_input

    def authoritative_ballot_state(self, state, watch, port_call_id):
        advanced = copy.deepcopy(state)
        advanced.update(
            {
                "watch": watch,
                "port_call_id": port_call_id,
                "proposal_stage": "ballot_ready",
            }
        )
        return advanced

    def replay_history(self, before):
        history_type = getattr(week3, "_ArticleReplayHistory", None)
        self.assertIsNotNone(
            history_type,
            "ordered replay must own identity and resolved-port history",
        )
        return history_type(before)

    def resolve_for_replay(self, fixture, case, before, submitted_input, history):
        resolver = getattr(week3, "_resolve_article_transaction_for_replay", None)
        self.assertIsNotNone(
            resolver,
            "ordered replay wrapper must preserve pure resolver signatures",
        )
        return resolver(
            {
                "fixture_id": fixture["id"],
                "case_id": case["id"],
                "before": copy.deepcopy(before),
                "submitted_input": copy.deepcopy(submitted_input),
            },
            self.rules,
            self.definitions,
            self.matrix,
            history,
        )

    def test_exact_eight_cumulative_fixture_files_and_task_three_counts(self):
        present = sorted(path.name for path in FIXTURE_DIRECTORY.glob("*.json"))
        self.assertEqual(FIXTURE_NAMES_001_004 + FIXTURE_NAMES_005_008, present)
        fixtures = [self.load_fixture(name) for name in present]
        self.assertEqual(9, sum(len(fixture["cases"]) for fixture in fixtures))
        self.assertEqual(
            10,
            sum(
                len(case["submitted_inputs"])
                for fixture in fixtures
                for case in fixture["cases"]
            ),
        )
        fixture_008 = fixtures[-1]
        self.assertEqual(1, len(fixture_008["cases"]))
        self.assertEqual(2, len(fixture_008["cases"][0]["submitted_inputs"]))

    def test_replays_all_task_three_fixtures_with_exact_events_and_after_state(self):
        for name in FIXTURE_NAMES_005_008:
            with self.subTest(name=name):
                self.assertEqual(
                    [],
                    verify_article_fixture(
                        FIXTURE_DIRECTORY / name,
                        self.rules,
                        self.definitions,
                        self.matrix,
                    ),
                )

    def test_compatible_result_is_stable_under_all_input_permutations(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[0])
        case = fixture["cases"][0]
        submitted_input = copy.deepcopy(case["submitted_inputs"][0])
        expected = self.resolve(fixture, case, case["before"], submitted_input)
        self.assertEqual([], expected[2])

        definitions = dict(reversed(list(self.definitions.items())))
        matrix = copy.deepcopy(self.matrix)
        matrix["definition_ids"].reverse()
        matrix["classifications"] = {
            row_id: dict(reversed(list(row.items())))
            for row_id, row in reversed(list(matrix["classifications"].items()))
        }
        before = copy.deepcopy(case["before"])
        before["article_set"]["instances"].reverse()
        electorate = submitted_input["payload"]["electorate"]
        electorate["named_voters"].reverse()
        electorate["cohorts"].reverse()
        for cohort in electorate["cohorts"]:
            cohort["members"].reverse()
        electorate["membership_proof"] = [
            *[voter["id"] for voter in electorate["named_voters"]],
            *[cohort["id"] for cohort in electorate["cohorts"]],
        ]
        submitted_input["payload"]["ballots"].reverse()

        actual = self.resolve(
            fixture,
            case,
            before,
            submitted_input,
            definitions=definitions,
            matrix=matrix,
        )
        self.assertEqual(expected, actual)

        expected_set = resolve_article_set(
            case["before"]["article_set"], self.definitions, self.matrix
        )
        permuted_set = copy.deepcopy(case["before"]["article_set"])
        permuted_set["instances"].reverse()
        actual_set = resolve_article_set(permuted_set, definitions, matrix)
        self.assertEqual([], expected_set[1])
        self.assertEqual([], actual_set[1])
        self.assertEqual(expected_set[0], actual_set[0])
        self.assertEqual(
            expected_set[0]["resolved_hooks"],
            actual_set[0]["resolved_hooks"],
        )

    def test_replay_rejects_every_ephemeral_identity_reused_after_failed_ballot(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        reuse_mutations = (
            ("adoption_input_id", lambda current, prior: current.update({"id": prior["id"]})),
            ("transaction_id", lambda current, prior: current["payload"].update({"transaction_id": prior["payload"]["transaction_id"]})),
            ("proposal_id", lambda current, prior: current["payload"].update({"proposal_id": prior["payload"]["proposal_id"]})),
            ("vote_id", lambda current, prior: current["payload"].update({"vote_id": prior["payload"]["vote_id"]})),
            ("electorate_snapshot_id", lambda current, prior: current["payload"]["electorate"].update({"id": prior["payload"]["electorate"]["id"]})),
            ("article_terms_snapshot_id", lambda current, prior: current["payload"]["electorate"].update({"article_terms_snapshot_id": prior["payload"]["electorate"]["article_terms_snapshot_id"]})),
            ("new_article_instance_id", lambda current, prior: current["payload"].update({"article_instance_id": prior["payload"]["article_instance_id"]})),
            ("ballot_id", lambda current, prior: current["payload"]["ballots"][0].update({"id": prior["payload"]["ballots"][0]["id"]})),
            ("event_id", lambda current, prior: current["payload"].update({"event_ids": prior["payload"]["event_ids"]})),
        )
        for role, reuse in reuse_mutations:
            with self.subTest(role=role):
                history = self.replay_history(case["before"])
                first = self.failed_port_ballot(
                    case,
                    case["before"],
                    f"history_first_{role}",
                    6,
                    "port_call.history.a",
                )
                first_before = self.authoritative_ballot_state(
                    case["before"], 6, "port_call.history.a"
                )
                after_first, first_events, first_diagnostics = self.resolve_for_replay(
                    fixture, case, first_before, first, history
                )
                self.assertEqual([], first_diagnostics)
                self.assertEqual("failed", first_events[0]["outcome"])

                second_before = self.authoritative_ballot_state(
                    after_first, 9, "port_call.history.b"
                )
                second = self.failed_port_ballot(
                    case,
                    second_before,
                    f"history_second_{role}",
                    9,
                    "port_call.history.b",
                )
                reuse(second, first)
                after, events, diagnostics = self.resolve_for_replay(
                    fixture, case, second_before, second, history
                )
                self.assert_rejection_is_pure(
                    second_before,
                    after,
                    events,
                    diagnostics,
                    "ARTICLE_ADOPTION_ID_INVALID",
                )
                self.assertIn(f"role={role}", diagnostics[0])

    def test_replay_rejects_nonconsecutive_resolved_port_revisit(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        history = self.replay_history(case["before"])
        state = self.authoritative_ballot_state(
            case["before"], 6, "port_call.history.a"
        )
        for suffix, watch, port_call_id in (
            ("port_a_6", 6, "port_call.history.a"),
            ("port_b_9", 9, "port_call.history.b"),
        ):
            submitted_input = self.failed_port_ballot(
                case, state, suffix, watch, port_call_id
            )
            state, events, diagnostics = self.resolve_for_replay(
                fixture, case, state, submitted_input, history
            )
            self.assertEqual([], diagnostics)
            self.assertEqual("failed", events[0]["outcome"])
            state = self.authoritative_ballot_state(
                state, watch + 3, "port_call.history.a"
                if suffix == "port_b_9"
                else "port_call.history.b"
            )

        revisit = self.failed_port_ballot(
            case, state, "port_a_12", 12, "port_call.history.a"
        )
        after, events, diagnostics = self.resolve_for_replay(
            fixture, case, state, revisit, history
        )
        self.assert_rejection_is_pure(
            state,
            after,
            events,
            diagnostics,
            "ARTICLE_ADOPTION_PORT_LIMIT",
        )

    def test_rejected_replay_input_consumes_neither_identities_nor_port(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        for rejection_kind in ("cooldown", "invalid"):
            with self.subTest(rejection_kind=rejection_kind):
                history = self.replay_history(case["before"])
                first_before = self.authoritative_ballot_state(
                    case["before"], 6, "port_call.history.a"
                )
                first = self.failed_port_ballot(
                    case, first_before, f"{rejection_kind}_first", 6, "port_call.history.a"
                )
                state, _events, diagnostics = self.resolve_for_replay(
                    fixture, case, first_before, first, history
                )
                self.assertEqual([], diagnostics)

                attempt_watch = 8 if rejection_kind == "cooldown" else 9
                attempt_before = self.authoritative_ballot_state(
                    state, attempt_watch, f"port_call.history.{rejection_kind}"
                )
                attempt = self.failed_port_ballot(
                    case,
                    attempt_before,
                    f"{rejection_kind}_retry",
                    attempt_watch,
                    f"port_call.history.{rejection_kind}",
                )
                if rejection_kind == "invalid":
                    attempt["payload"]["ballots"][0]["choice"] = "abstain"
                rejected_after, rejected_events, rejected_diagnostics = self.resolve_for_replay(
                    fixture, case, attempt_before, attempt, history
                )
                self.assert_rejection_is_pure(
                    attempt_before,
                    rejected_after,
                    rejected_events,
                    rejected_diagnostics,
                    "ARTICLE_ADOPTION_COOLDOWN"
                    if rejection_kind == "cooldown"
                    else "ARTICLE_ADOPTION_ELECTORATE_INVALID",
                )

                retry_before = self.authoritative_ballot_state(
                    state, 9, f"port_call.history.{rejection_kind}"
                )
                retry = copy.deepcopy(attempt)
                retry["payload"]["watch"] = 9
                if rejection_kind == "invalid":
                    retry["payload"]["ballots"][0]["choice"] = "no"
                after, events, diagnostics = self.resolve_for_replay(
                    fixture, case, retry_before, retry, history
                )
                self.assertEqual([], diagnostics)
                self.assertEqual("failed", events[0]["outcome"])
                self.assertEqual(
                    retry["payload"]["port_call_id"],
                    after["article_set"]["last_resolved_port_call_id"],
                )

    def test_fixture_verifier_routes_ordered_inputs_through_replay_history(self):
        source = self.load_fixture(FIXTURE_NAMES_001_004[0])
        foundation_case, ballot_case = source["cases"]
        before = copy.deepcopy(foundation_case["before"])
        before["proposal_stage"] = "ballot_ready"
        foundation = copy.deepcopy(foundation_case["submitted_inputs"][0])
        after_foundation, foundation_events, diagnostics = resolve_article_transaction(
            {
                "fixture_id": "fixture.article_replay.integration",
                "case_id": "case.article_replay.integration",
                "before": before,
                "submitted_input": foundation,
            },
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual([], diagnostics)

        duplicate_event = copy.deepcopy(ballot_case["submitted_inputs"][0])
        duplicate_event["payload"]["event_ids"][0] = foundation["payload"][
            "event_ids"
        ][0]
        duplicate_event.update(
            {
                "expected_acceptance": False,
                "expected_diagnostics": [
                    "[ARTICLE_ADOPTION_ID_INVALID] "
                    "fixture=fixture.article_replay.integration "
                    "transaction=article_transaction.001.welfare_amendment "
                    "detail=role=event_id[0] identity already resolved"
                ],
                "expected_event_ids": [],
            }
        )
        replay_fixture = {
            "schema_version": 1,
            "rules_version": 1,
            "id": "fixture.article_replay.integration",
            "purpose": "Ordered replay rejects an event identity consumed by founding.",
            "cases": [
                {
                    "id": "case.article_replay.integration",
                    "before": before,
                    "submitted_inputs": [foundation, duplicate_event],
                    "expected_events": foundation_events,
                    "expected_after": after_foundation,
                    "expected_projections": [],
                    "run_loss": False,
                    "loss_reason": None,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article_replay_integration.json"
            path.write_text(json.dumps(replay_fixture), encoding="utf-8")
            self.assertEqual(
                [],
                verify_article_fixture(
                    path, self.rules, self.definitions, self.matrix
                ),
            )

    def test_conflicting_prospective_set_rejects_atomically_with_no_winner(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        submitted_input = case["submitted_inputs"][0]
        after, events, diagnostics = self.resolve(
            fixture, case, case["before"], submitted_input
        )
        self.assertEqual(submitted_input["expected_diagnostics"], diagnostics)
        self.assert_rejection_is_pure(
            case["before"], after, events, diagnostics, "ARTICLE_SET_CONFLICT"
        )
        self.assertEqual(
            case["before"]["article_set"]["instances"],
            after["article_set"]["instances"],
        )
        self.assertEqual(
            case["before"]["article_set"]["category_cooldowns"],
            after["article_set"]["category_cooldowns"],
        )

    def test_asymmetric_matrix_preempts_transaction_resolution(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        matrix = copy.deepcopy(self.matrix)
        matrix["classifications"]["article.governance.entrenched.v1"][
            "article.command.captains_danger.v1"
        ] = "compatible"
        after, events, diagnostics = self.resolve(
            fixture,
            case,
            case["before"],
            case["submitted_inputs"][0],
            matrix=matrix,
        )
        self.assert_rejection_is_pure(
            case["before"],
            after,
            events,
            diagnostics,
            "ARTICLE_CONFLICT_MATRIX_INVALID",
        )

    def test_malformed_matrix_axes_reject_without_traceback_or_mutation(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        mutations = (
            (
                "unhashable definition axis",
                lambda matrix, definitions: matrix["definition_ids"].__setitem__(0, {}),
            ),
            (
                "unhashable definitions lookup",
                lambda matrix, definitions: definitions.append({}),
            ),
        )
        for label, mutate in mutations:
            with self.subTest(label=label):
                matrix = copy.deepcopy(self.matrix)
                definitions = [] if label == "unhashable definitions lookup" else copy.deepcopy(self.definitions)
                mutate(matrix, definitions)
                after, events, diagnostics = self.resolve(
                    fixture,
                    case,
                    case["before"],
                    case["submitted_inputs"][0],
                    definitions=definitions,
                    matrix=matrix,
                )
                self.assert_rejection_is_pure(
                    case["before"],
                    after,
                    events,
                    diagnostics,
                    "ARTICLE_CONFLICT_MATRIX_INVALID",
                )

    def test_replacement_names_exact_old_instance_and_obeys_lineage(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        valid = case["submitted_inputs"][0]
        old_instance_id = case["before"]["article_set"]["instances"][3][
            "article_instance_id"
        ]
        self.assertEqual(
            old_instance_id, valid["payload"]["replaced_article_instance_id"]
        )

        for label, mutate in (
            (
                "missing target",
                lambda item: item["payload"].pop("replaced_article_instance_id"),
            ),
            (
                "wrong target",
                lambda item: item["payload"].update(
                    {"replaced_article_instance_id": "article_instance.not_active"}
                ),
            ),
            (
                "Boolean target",
                lambda item: item["payload"].update(
                    {"replaced_article_instance_id": True}
                ),
            ),
        ):
            with self.subTest(label=label):
                submitted_input = copy.deepcopy(valid)
                mutate(submitted_input)
                after, events, diagnostics = self.resolve(
                    fixture, case, case["before"], submitted_input
                )
                self.assert_rejection_is_pure(
                    case["before"],
                    after,
                    events,
                    diagnostics,
                    "ARTICLE_ADOPTION_TARGET_INVALID",
                )

        same_lineage = copy.deepcopy(valid)
        same_lineage["payload"].update(
            {
                "proposed_definition_id": "article.governance.entrenched.v1",
                "replaced_article_instance_id": case["before"]["article_set"][
                    "instances"
                ][2]["article_instance_id"],
            }
        )
        after, events, diagnostics = self.resolve(
            fixture, case, case["before"], same_lineage
        )
        self.assert_rejection_is_pure(
            case["before"],
            after,
            events,
            diagnostics,
            "ARTICLE_ADOPTION_LINEAGE_INVALID",
        )

        different_lineage_amendment = copy.deepcopy(valid)
        different_lineage_amendment["payload"]["change_kind"] = "amendment"
        different_lineage_amendment["payload"].pop("replaced_article_instance_id")
        after, events, diagnostics = self.resolve(
            fixture, case, case["before"], different_lineage_amendment
        )
        self.assert_rejection_is_pure(
            case["before"],
            after,
            events,
            diagnostics,
            "ARTICLE_ADOPTION_LINEAGE_INVALID",
        )

    def test_pass_changes_only_target_category_once_and_starts_cooldown(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        before = case["before"]
        after = case["expected_after"]
        self.assertEqual(before["article_set"]["revision"] + 1, after["article_set"]["revision"])
        self.assertEqual(9, after["article_set"]["category_cooldowns"]["command_and_ship"])
        self.assertEqual(
            [item["article_instance_id"] for item in before["article_set"]["instances"][:3] + before["article_set"]["instances"][4:]],
            [item["article_instance_id"] for item in after["article_set"]["instances"][:3] + after["article_set"]["instances"][4:]],
        )
        self.assertEqual(
            ["ArticleBallotResolved", "ArticleInstanceAdopted", "ArticleSetChanged"],
            [event["kind"] for event in case["expected_events"]],
        )
        self.assertEqual((12, 8, 4, "passed"), tuple(case["expected_events"][0][key] for key in ("eligible_weight", "yes_weight", "no_weight", "outcome")))

    def test_second_ballot_in_same_port_call_rejects_without_changes(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        after, events, diagnostics = self.resolve(
            fixture, case, case["before"], case["submitted_inputs"][0]
        )
        self.assertEqual([], diagnostics)
        self.assertTrue(events)
        before_second = copy.deepcopy(after)
        before_second["proposal_stage"] = "ballot_ready"
        second = copy.deepcopy(case["submitted_inputs"][0])
        self.freshen_ballot_identities(second, "same_port")
        second["payload"].update(
            {
                "expected_revision": after["article_set"]["revision"],
                "revision_id": "article_set_revision.mutation.same_port.003",
                "proposed_definition_id": "article.command.captains_danger.v1",
                "replaced_article_instance_id": after["article_set"]["instances"][3][
                    "article_instance_id"
                ],
            }
        )
        second_after, second_events, second_diagnostics = self.resolve(
            fixture, case, before_second, second
        )
        self.assert_rejection_is_pure(
            before_second,
            second_after,
            second_events,
            second_diagnostics,
            "ARTICLE_ADOPTION_PORT_LIMIT",
        )

    def test_failed_and_passed_valid_ballots_each_advance_once_and_start_cooldown(self):
        failed_fixture = self.load_fixture(FIXTURE_NAMES_001_004[2])
        failed_case = failed_fixture["cases"][0]
        passed_fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        passed_case = passed_fixture["cases"][0]
        for label, case, category, expected_instances_equal in (
            ("failed", failed_case, "welfare_and_compensation", True),
            ("passed", passed_case, "command_and_ship", False),
        ):
            with self.subTest(label=label):
                self.assertEqual(
                    case["before"]["article_set"]["revision"] + 1,
                    case["expected_after"]["article_set"]["revision"],
                )
                self.assertEqual(
                    case["before"]["watch"] + 3,
                    case["expected_after"]["article_set"]["category_cooldowns"][category],
                )
                self.assertEqual(
                    expected_instances_equal,
                    case["before"]["article_set"]["instances"]
                    == case["expected_after"]["article_set"]["instances"],
                )

    def test_failed_port_ballot_records_port_limit_and_blocks_a_second_ballot(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        failed = copy.deepcopy(case["submitted_inputs"][0])
        self.freshen_ballot_identities(failed, "failed_port")
        for ballot in failed["payload"]["ballots"]:
            ballot["choice"] = "no"
        failed["payload"]["event_ids"] = [
            "article_event.mutation.failed_port.1"
        ]

        after, events, diagnostics = self.resolve(
            fixture, case, case["before"], failed
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(1, len(events))
        self.assertEqual("failed", events[0]["outcome"])
        self.assertEqual(
            case["before"]["article_set"]["instances"],
            after["article_set"]["instances"],
        )
        self.assertEqual(2, after["article_set"]["revision"])
        self.assertEqual(9, after["article_set"]["category_cooldowns"]["command_and_ship"])
        self.assertEqual(
            case["before"]["port_call_id"],
            after["article_set"]["last_resolved_port_call_id"],
        )

        before_second = copy.deepcopy(after)
        before_second["proposal_stage"] = "ballot_ready"
        second = copy.deepcopy(case["submitted_inputs"][0])
        self.freshen_ballot_identities(second, "failed_port_second")
        second["payload"].update(
            {
                "expected_revision": after["article_set"]["revision"],
                "revision_id": "article_set_revision.mutation.failed_port_second.003",
            }
        )
        second_after, second_events, second_diagnostics = self.resolve(
            fixture, case, before_second, second
        )
        self.assert_rejection_is_pure(
            before_second,
            second_after,
            second_events,
            second_diagnostics,
            "ARTICLE_ADOPTION_PORT_LIMIT",
        )

    def test_cooldown_watch_eight_rejects_and_watch_nine_accepts(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[3])
        case = fixture["cases"][0]
        first, second = case["submitted_inputs"]
        after_eight, events_eight, diagnostics_eight = self.resolve(
            fixture, case, case["before"], first
        )
        self.assert_rejection_is_pure(
            case["before"],
            after_eight,
            events_eight,
            diagnostics_eight,
            "ARTICLE_ADOPTION_COOLDOWN",
        )
        after_nine, events_nine, diagnostics_nine = self.resolve(
            fixture, case, after_eight, second
        )
        self.assertEqual([], diagnostics_nine)
        self.assertEqual(second["expected_event_ids"], [event["event_id"] for event in events_nine])
        self.assertEqual(case["expected_after"], after_nine)
        self.assertEqual(
            case["before"]["article_set"]["revision"] + 1,
            after_nine["article_set"]["revision"],
        )

    def test_boolean_and_malformed_cooldown_inputs_reject_without_traceback_or_mutation(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[3])
        case = fixture["cases"][0]
        second = case["submitted_inputs"][1]
        mutations = (
            ("Boolean Watch", lambda before, item: item["payload"].update({"watch": True})),
            (
                "Boolean cooldown",
                lambda before, item: before["article_set"]["category_cooldowns"].update(
                    {"prize_and_common_stock": True}
                ),
            ),
            ("object event sequence", lambda before, item: before.update({"event_sequence": {}})),
            ("object payload", lambda before, item: item.update({"payload": {}})),
        )
        for label, mutate in mutations:
            with self.subTest(label=label):
                before = copy.deepcopy(case["before"])
                submitted_input = copy.deepcopy(second)
                mutate(before, submitted_input)
                after, events, diagnostics = self.resolve(
                    fixture, case, before, submitted_input
                )
                self.assertTrue(diagnostics)
                self.assertEqual(before, after)
                self.assertEqual([], events)


class ArticleRepositoryValidationTests(unittest.TestCase):
    def populate_rules(self, root):
        destination = root / "prototypes" / "articles" / "article-rules.json"
        destination.parent.mkdir(parents=True)
        shutil.copyfile(RULES_PATH, destination)

    def test_repository_reports_every_absent_later_artifact_in_stable_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_rules(root)
            errors = verify_repository(root)

        expected = [
            "[ARTICLE_REPOSITORY_ARTIFACT_MISSING] fixture=repository "
            f"transaction=load detail=path={path}"
            for path in sorted(LATER_ARTIFACTS)
        ]
        self.assertEqual(expected, errors)

    def test_cli_reports_absent_later_artifacts_without_traceback(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_rules(root)
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "verify_m0_week3.py"), str(root)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(1, result.returncode)
        self.assertIn(
            "[ARTICLE_REPOSITORY_ARTIFACT_MISSING] fixture=repository "
            "transaction=load detail=path=docs/playtests/m0-week-3-articles-audit.md",
            result.stderr,
        )
        self.assertIn("M0 Week 3 verification failed: 16 diagnostics", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual("", result.stdout)


if __name__ == "__main__":
    unittest.main()
