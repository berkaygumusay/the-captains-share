from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.verify_m0_week3 import load_json, verify_article_rules, verify_repository


ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / "prototypes" / "articles" / "article-rules.json"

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
