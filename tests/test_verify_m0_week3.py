from __future__ import annotations

import copy
import itertools
import json
import re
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
ECONOMY_PATH = ROOT / "prototypes" / "foundation" / "economy.json"
POLITICS_PATH = ROOT / "prototypes" / "foundation" / "politics.json"
FIXTURE_DIRECTORY = ROOT / "prototypes" / "articles" / "fixtures"

LATER_ARTIFACTS = [
    "docs/playtests/m0-week-3-articles-audit.md",
    "docs/production/m0-week-3-scorecard.md",
    "prototypes/articles/article-definitions.json",
    "prototypes/articles/conflict-matrix.json",
    "prototypes/articles/fixtures/001_founding_slate_then_welfare_amendment_passes.json",
    "prototypes/articles/fixtures/002_amendment_strict_majority_passes.json",
    "prototypes/articles/fixtures/003_tied_ballot_fails_and_starts_cooldown.json",
    "prototypes/articles/fixtures/004_ineligible_duplicate_ballot_rejected.json",
    "prototypes/articles/fixtures/005_compatible_articles_coexist.json",
    "prototypes/articles/fixtures/006_conflicting_resulting_set_rejected_atomically.json",
    "prototypes/articles/fixtures/007_same_category_replacement_succeeds.json",
    "prototypes/articles/fixtures/008_amendment_cooldown_boundary.json",
    "prototypes/articles/fixtures/009_economy_terms_projection.json",
    "prototypes/articles/fixtures/010_politics_terms_projection.json",
    "prototypes/articles/fixtures/011_visible_violation_emits_evidence.json",
    "prototypes/articles/fixtures/012_locked_snapshot_survives_later_amendment.json",
    "prototypes/articles/fixtures/013_two_thirds_boundary.json",
    "prototypes/articles/fixtures/014_crew_proposal_against_the_captain.json",
    "prototypes/articles/fixtures/015_hard_guard_closes_the_action.json",
    "prototypes/foundation/economy.json",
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
    "article.prize.captains_risk.v1",
    "article.welfare.fixed_claims.v1",
    "article.welfare.generous_claims.v1",
    "article.governance.whole_company.v1",
    "article.governance.entrenched.v1",
    "article.command.captains_danger.v1",
    "article.command.council_before_action.v1",
    "article.discipline.no_concealed_prize.v1",
    "article.discipline.measured_punishment.v1",
    "article.discipline.chest_buys_no_favour.v1",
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
    "enforcement",
    "violation_action",
    "capabilities_provided",
    "capabilities_required",
    "display",
    "voter_leanings",
    "hooks",
}

VOTERS = [
    "crew.mercer",
    "crew.shaw",
    "crew.baptiste",
    "crew.cole",
    "crew.rooke",
    "cohort.deckhands",
    "cohort.gunners",
    "cohort.artisans",
]

FIXTURE_NAMES_001_004 = [
    "001_founding_slate_then_welfare_amendment_passes.json",
    "002_amendment_strict_majority_passes.json",
    "003_tied_ballot_fails_and_starts_cooldown.json",
    "004_ineligible_duplicate_ballot_rejected.json",
]

FIXTURE_NAMES_005_008 = [
    "005_compatible_articles_coexist.json",
    "006_conflicting_resulting_set_rejected_atomically.json",
    "007_same_category_replacement_succeeds.json",
    "008_amendment_cooldown_boundary.json",
]

FIXTURE_NAMES_013_015 = [
    "013_two_thirds_boundary.json",
    "014_crew_proposal_against_the_captain.json",
    "015_hard_guard_closes_the_action.json",
]


def minimal_rules():
    """Return a fresh copy of the published rules; the verifier holds the lock."""
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


def with_proposal(before, submitted_input, stage="ballot_ready", position="support"):
    """Attach the unresolved proposal that a submitted ballot refers to."""
    payload = submitted_input["payload"]
    state = copy.deepcopy(before)
    state["article_proposal"] = {
        "proposal_id": payload["proposal_id"],
        "proposer_id": "captain.player",
        "stage": stage,
        "change_kind": payload["change_kind"],
        "proposed_definition_id": payload["proposed_definition_id"],
        "replaced_article_instance_id": payload.get("replaced_article_instance_id"),
        "captain_position": position if stage == "ballot_ready" else None,
    }
    return state


def case_input(case, input_id):
    return next(item for item in case["submitted_inputs"] if item["id"] == input_id)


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

    def test_rules_name_the_catalog_files_and_reject_a_second_catalog(self):
        rules = minimal_rules()
        self.assertEqual(
            {"definitions": "article-definitions.json", "conflict_matrix": "conflict-matrix.json"},
            rules["catalog_files"],
        )
        for key, value in (("definitions", []), ("conflict_matrix", {})):
            with self.subTest(key=key):
                rules = minimal_rules()
                rules[key] = value
                self.assert_has_prefix(self.verify(rules), "[ARTICLE_KEY_INVALID]")

    def test_every_majority_has_an_exact_integer_formula(self):
        rules = minimal_rules()
        self.assertEqual(
            {"strict_yes": (2, "greater_than", 1), "two_thirds_yes": (3, "greater_than_or_equal", 2), "strict_challenger": (2, "greater_than", 1)},
            {
                name: (item["side_multiplier"], item["comparison"], item["eligible_multiplier"])
                for name, item in rules["majority_formulas"].items()
            },
        )
        rules["majority_formulas"]["two_thirds_yes"]["comparison"] = "greater_than"
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_SCHEMA_INVALID]")

    def test_lifecycle_has_an_exit_from_every_unresolved_stage(self):
        rules = minimal_rules()
        transitions = {tuple(item) for item in rules["proposal_lifecycle"]["transitions"]}
        for stage in rules["article_proposal_schema"]["unresolved_stages"]:
            with self.subTest(stage=stage):
                self.assertIn((stage, "withdrawn"), transitions)
        self.assertEqual(["draft", "ballot"], rules["article_proposal_schema"]["complete_set_validated_at"])
        self.assertEqual("port_departure", rules["article_proposal_schema"]["lapses_at"])

    def test_rules_schemas_are_the_shapes_the_verifier_enforces(self):
        rules = minimal_rules()
        self.assertEqual(week3.ARTICLE_SNAPSHOT_KEYS, set(rules["article_set_snapshot_schema"]["required"]))
        self.assertEqual(week3.RESOLVED_HOOK_KEYS, set(rules["article_set_snapshot_schema"]["resolved_hook_required"]))
        self.assertEqual(week3.TERM_SOURCE_KEYS, set(rules["article_set_snapshot_schema"]["term_source_required"]))
        self.assertEqual(week3.POLITICAL_FACT_V2_KEYS, set(rules["violation_fact_schema"]["required"]))
        self.assertEqual(week3.ARTICLE_PROPOSAL_KEYS, set(rules["article_proposal_schema"]["required"]))
        self.assertEqual(
            week3.REQUIRED_SEMANTIC_TERMS,
            {item["semantic_term_id"] for item in rules["article_set_snapshot_schema"]["semantic_terms"]},
        )
        for schema, field in (
            ("article_set_snapshot_schema", "required"),
            ("violation_fact_schema", "required"),
            ("article_proposal_schema", "required"),
            ("injury_projection_schema", "required"),
            ("article_event_schema", "proposed_required"),
            ("article_event_schema", "withdrawn_required"),
            ("article_event_schema", "withdrawal_reasons"),
            ("article_event_schema", "violation_required"),
            ("violation_fact_schema", "receipt_required"),
            ("violation_fact_schema", "receipt_observers"),
            ("violation_fact_schema", "witness_unavailable_status"),
            ("article_set_snapshot_schema", "semantic_terms"),
            ("content_option_tag", "allowed_values"),
        ):
            with self.subTest(schema=schema, field=field):
                broken = minimal_rules()
                broken[schema][field].pop()
                self.assert_has_prefix(self.verify(broken), "[ARTICLE_SCHEMA_INVALID]")

    def test_every_hook_lists_its_payload_and_every_payload_field_has_a_term_source(self):
        rules = minimal_rules()
        schema = rules["article_set_snapshot_schema"]
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        listed = {item["id"]: item["payload_fields"] for item in rules["hooks"]}
        for definition in catalog["definitions"]:
            hook = definition["hooks"][0]
            self.assertEqual(listed[hook["kind"]], list(hook["payload"]))
            self.assertEqual(([], []), (definition["capabilities_provided"], definition["capabilities_required"]))
        for hook_kind, fields in listed.items():
            with self.subTest(hook_kind=hook_kind):
                sourced = {
                    field
                    for item in schema["semantic_terms"]
                    if item["hook_kind"] == hook_kind
                    for field in item["payload_fields"]
                }
                self.assertEqual(set(fields), sourced | (set(schema["payload_fields_without_term"]) & set(fields)))
        rules["hooks"][0]["payload_fields"].append("captain_bonus")
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_HOOK_INVALID]")

    def test_every_breachable_action_names_its_witnesses_and_evidence(self):
        rules = minimal_rules()
        breachable = {
            item["violation_action"]
            for item in json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["definitions"]
            if item["enforcement"] == "breachable"
        }
        self.assertEqual(breachable, {item["action_id"] for item in rules["article_actions"] if item["witnesses"] is not None})
        self.assertEqual(breachable, {item["action_id"] for item in rules["article_actions"] if item["evidence"] is not None})
        for label, mutate in (
            ("no witness rule", lambda item: item["article_actions"][3].update({"witnesses": None})),
            ("other witnesses", lambda item: item["article_actions"][4]["witnesses"].update({"candidates": ["crew.shaw"]})),
            ("no evidence", lambda item: item["article_actions"][4].update({"evidence": None})),
            ("witness of a guard", lambda item: item["article_actions"][5].update({"witnesses": item["article_actions"][4]["witnesses"]})),
            ("evidence of a guard", lambda item: item["article_actions"][5].update({"evidence": ""})),
            ("missing action", lambda item: item["article_actions"].pop(4)),
            ("missing guard", lambda item: item["article_actions"].pop(2)),
            ("a false flag is not a chase", lambda item: item["article_actions"][1].update({"detected_by": "ChooseContactOrder order=pursue"})),
        ):
            with self.subTest(label=label):
                rules = minimal_rules()
                mutate(rules)
                self.assert_has_prefix(self.verify(rules), "[ARTICLE_SCHEMA_INVALID]")

    def test_every_emitted_diagnostic_code_has_a_declared_precedence(self):
        source = (ROOT / "tools" / "verify_m0_week3.py").read_text(encoding="utf-8")
        emitted = set(re.findall(r'"(ARTICLE_[A-Z_]*(?:INVALID|MISMATCH|DUPLICATE|INCOMPLETE|COLLISION|UNSATISFIED|CONFLICT|BLOCKED|LIMIT|COOLDOWN|GUARD|MISSING))"', source))
        emitted.add("JSON_INVALID")
        self.assertEqual(emitted, set(minimal_rules()["diagnostic_precedence"]))

    def test_player_messages_are_bilingual_and_use_declared_variables(self):
        rules = minimal_rules()
        for message in rules["player_messages"]:
            with self.subTest(message=message["id"]):
                self.assertEqual({"tr", "en"}, set(message["text"]))
                for text in message["text"].values():
                    self.assertEqual(set(message["variables"]), set(re.findall(r"{([a-z]+)}", text)))
        rules["player_messages"][0]["text"]["tr"] = ""
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_TEXT_INVALID]")

    def test_two_messages_of_one_code_are_told_apart_by_reason(self):
        messages = minimal_rules()["player_messages"]
        triggers = [(item["code"], item["reason"]) for item in messages if item["code"] is not None]
        self.assertEqual(len(triggers), len(set(triggers)))
        self.assertLessEqual(
            {
                ("ARTICLE_ADOPTION_BLOCKED", "challenge_open"),
                ("ARTICLE_ADOPTION_BLOCKED", "proposal_open"),
                ("ARTICLE_HARD_GUARD", "officer_refuses"),
                ("ARTICLE_HARD_GUARD", "quartermaster_refuses"),
            },
            set(triggers),
        )
        blocked = [index for index, item in enumerate(messages) if item["code"] == "ARTICLE_ADOPTION_BLOCKED"]
        for index in blocked:
            for reason in (None, messages[blocked[0]]["reason"], messages[blocked[1]]["reason"]):
                if reason == messages[index]["reason"]:
                    continue
                with self.subTest(index=index, reason=reason):
                    rules = minimal_rules()
                    rules["player_messages"][index]["reason"] = reason
                    self.assert_has_prefix(self.verify(rules), "[ARTICLE_TEXT_INVALID]")

    def test_tunable_vote_numbers_are_typed_and_bounded(self):
        for label, mutate in (
            ("Boolean yes boundary", lambda item: item["ballot_derivation"].update({"yes_at_least": True})),
            ("open-ended silence", lambda item: item["ballot_derivation"].update({"own_breach_silenced_while": "for the next 6 Watches"})),
            ("silence without a start", lambda item: item["ballot_derivation"].pop("own_breach_watch")),
            ("random vote", lambda item: item["ballot_derivation"].update({"random": "margin"})),
            ("missing trust step", lambda item: item["ballot_derivation"]["trust_step_by_absolute_trust"].pop("5")),
            ("trust step without a sign", lambda item: item["ballot_derivation"].pop("trust_step_sign")),
            ("crew proposal at no stated moment", lambda item: item["crew_proposals"].pop("checked_at")),
            ("crew proposal at another moment", lambda item: item["crew_proposals"].update({"checked_at": "at port arrival"})),
            ("unknown proposer", lambda item: item["crew_proposals"]["proposer_order"].append("crew.harrow")),
            ("free crew proposal", lambda item: item["crew_proposals"].update({"must_pass_forecast_without_captain": False})),
            ("price of the word at no stated moment", lambda item: item["position_effects"].pop("applied_at")),
            ("price of the word before the count", lambda item: item["position_effects"].update({"applied_at": "before the ballot"})),
            ("a larger share at no price", lambda item: item["position_effects"].pop("support_own_gain")),
            ("a larger share that earns Fairness", lambda item: item["position_effects"]["support_own_gain"].update({"delta": 2})),
            ("a smaller share that costs Fairness", lambda item: item["position_effects"]["support_own_loss"].update({"delta": -1})),
            ("a larger share paid in Courage", lambda item: item["position_effects"]["support_own_gain"].update({"pillar": "courage"})),
            ("cohort weight without a divisor", lambda item: item["ballot_derivation"]["cohort_weight"].pop("divisor")),
            ("divisor moved by equipment", lambda item: item["ballot_derivation"]["cohort_weight"].update({"divisor": 46})),
            ("Boolean divisor", lambda item: item["ballot_derivation"]["cohort_weight"].update({"divisor": True})),
            ("no cohort weight", lambda item: item["ballot_derivation"].pop("cohort_weight")),
        ):
            with self.subTest(label=label):
                rules = minimal_rules()
                mutate(rules)
                self.assertTrue(self.verify(rules))

    def test_load_json_returns_diagnostic_instead_of_raising(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "malformed.json"
            path.write_text("{", encoding="utf-8")
            value, errors = load_json(path)
        self.assertIsNone(value)
        self.assert_has_prefix(errors, "[JSON_INVALID]")
        self.assertIn("fixture=article-rules transaction=rules", errors[0])

    def test_load_json_rejects_endless_nesting_without_raising(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "article-rules.json"
            path.write_text("[" * 200000, encoding="utf-8")
            value, errors = load_json(path)
        self.assertIsNone(value)
        self.assert_has_prefix(errors, "[JSON_INVALID]")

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

    def test_nested_wrong_types_return_diagnostics_without_raising(self):
        mutations = [
            ("hook ID", lambda rules: rules["hooks"][0].update({"id": {}})),
            ("claimant role", lambda rules: rules["claimant_roles"][0].update({"role": {}})),
            ("player message", lambda rules: rules["player_messages"].append([])),
            ("ballot derivation", lambda rules: rules.update({"ballot_derivation": []})),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label):
                rules = minimal_rules()
                mutate(rules)
                self.assertTrue(self.verify(rules))

    def test_rejects_unknown_enforcement(self):
        rules = minimal_rules()
        rules["enforcement_modes"].append("best_effort")
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_ENFORCEMENT_INVALID]")

    def test_rejects_boolean_integer(self):
        rules = minimal_rules()
        rules["cooldown_completed_watches"] = True
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_INTEGER_INVALID]")

    def test_a_port_call_holds_exactly_one_ballot(self):
        self.assertEqual(1, minimal_rules()["maximum_ballots_per_port_call"])
        for value in (True, 0, 2, "1", None):
            with self.subTest(value=value):
                rules = minimal_rules()
                rules["maximum_ballots_per_port_call"] = value
                self.assert_has_prefix(self.verify(rules), "[ARTICLE_INTEGER_INVALID]")
        rules = minimal_rules()
        rules.pop("maximum_ballots_per_port_call")
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_KEY_INVALID]")

    def test_rejects_integer_bounds_violation(self):
        rules = minimal_rules()
        rules["integer_bounds"]["weight"]["maximum"] = 65
        self.assert_has_prefix(self.verify(rules), "[ARTICLE_INTEGER_INVALID]")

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

    def test_a_malformed_catalog_vocabulary_is_a_diagnostic_and_not_a_traceback(self):
        for label, mutate in (
            ("hooks are no array", lambda rules: rules.update({"hooks": None})),
            ("hook identity is no string", lambda rules: rules["hooks"][1].update({"id": [{}]})),
            ("actions are no array", lambda rules: rules.update({"article_actions": 5})),
        ):
            with self.subTest(label=label):
                rules = minimal_rules()
                mutate(rules)
                self.assertTrue(self.verify(rules))
                self.assertTrue(verify_article_catalog(CATALOG_PATH, rules))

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

    def test_locked_catalog_has_exact_twelve_v1_definitions_and_closed_schema(self):
        catalog = self.load_catalog()
        self.assertEqual(
            {
                "schema_version",
                "known_capabilities",
                "category_names",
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
        self.assertEqual(12, len(set(LOCKED_DEFINITION_IDS)))
        forward = [
            ("article.prize.equal_hands.v1", "article.prize.deep_chest.v1"),
            ("article.welfare.fixed_claims.v1", "article.welfare.generous_claims.v1"),
            ("article.governance.whole_company.v1", "article.governance.entrenched.v1"),
        ]
        self.assertEqual(
            [pair for source, target in forward for pair in ((source, target), (target, source))],
            [(item["from_definition_id"], item["to_definition_id"]) for item in catalog["amendment_successors"]],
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
        crew_units = {"quartermaster": 3, "officer": 2, "deckhands": 10, "gunners": 7, "artisans": 5}
        for definition_id, reserve, captain, total in (
            ("article.prize.equal_hands.v1", 1000, 4, 37),
            ("article.prize.deep_chest.v1", 2500, 3, 36),
            ("article.prize.captains_risk.v1", 500, 6, 39),
        ):
            with self.subTest(definition_id=definition_id):
                self.assertEqual(
                    {"reserve_basis_points": reserve, "role_share_units": {"captain": captain, **crew_units}},
                    payloads[definition_id],
                )
                roles = [item["role"] for item in self.rules["claimant_roles"]]
                self.assertEqual(total, sum(payloads[definition_id]["role_share_units"][role] for role in roles))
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
        self.assertEqual(
            ("bribe_from_chest", 2, "witnesses_only"),
            tuple(payloads["article.discipline.chest_buys_no_favour.v1"][key] for key in ("action_id", "severity", "visibility_rule")),
        )

    def test_enforcement_is_declared_on_every_definition_and_agrees_with_the_hook(self):
        definitions = self.definitions_by_id()
        self.assertEqual(
            {
                "article.discipline.no_concealed_prize.v1": "conceal_prize",
                "article.discipline.chest_buys_no_favour.v1": "bribe_from_chest",
            },
            {key: item["violation_action"] for key, item in definitions.items() if item["enforcement"] == "breachable"},
        )
        measured = LOCKED_DEFINITION_IDS.index("article.discipline.measured_punishment.v1")
        honest = LOCKED_DEFINITION_IDS.index("article.discipline.no_concealed_prize.v1")
        for label, index, change in (
            ("unknown enforcement", 0, {"enforcement": "best_effort"}),
            ("object enforcement", 0, {"enforcement": {}}),
            ("hard guard with a breach action", measured, {"violation_action": "irreversible_punishment_without_quartermaster_concurrence"}),
            ("breach without an action", honest, {"violation_action": None}),
            ("breach action differs from hook", honest, {"violation_action": "bribe_from_chest"}),
            ("enforcement differs from hook", honest, {"enforcement": "hard_guard", "violation_action": None}),
            ("breach outside the conduct category", 0, {"enforcement": "breachable", "violation_action": "conceal_prize"}),
        ):
            with self.subTest(label=label):
                catalog = self.load_catalog()
                catalog["definitions"][index].update(change)
                self.assert_code(self.verify_catalog_value(catalog), "ARTICLE_ENFORCEMENT_INVALID")

    def test_rejects_duplicate_ids_foreign_hooks_and_untyped_payloads(self):
        for label, code, mutate in (
            ("duplicate definition ID", "ARTICLE_ID_DUPLICATE", lambda items: items[-1].update({"id": items[0]["id"]})),
            ("foreign category hook", "ARTICLE_HOOK_INVALID", lambda items: items[0]["hooks"][0].update({"kind": "conduct.discipline_rule"})),
            ("untyped payload", "ARTICLE_HOOK_INVALID", lambda items: items[0]["hooks"][0].update({"payload": False})),
        ):
            with self.subTest(label=label):
                catalog = self.load_catalog()
                mutate(catalog["definitions"])
                self.assert_code(self.verify_catalog_value(catalog), code)

    def test_display_texts_are_complete_bilingual_and_state_the_payload_numbers(self):
        catalog = self.load_catalog()
        self.assertEqual(CATEGORIES, list(catalog["category_names"]))
        for definition in catalog["definitions"]:
            with self.subTest(definition_id=definition["id"]):
                self.assertEqual({"name", "text", "effect"}, set(definition["display"]))
                for field in ("name", "text", "effect"):
                    self.assertEqual({"tr", "en"}, set(definition["display"][field]))
        for label, index, mutate in (
            ("missing language", 0, lambda display: display["name"].pop("tr")),
            ("empty text", 0, lambda display: display["text"].update({"en": "  "})),
            ("two sentences", 0, lambda display: display["text"].update({"en": "One. Two."})),
            ("no final stop", 0, lambda display: display["text"].update({"en": "One"})),
            ("reserve percent drift", 0, lambda display: display["effect"].update({"en": "Reserve 12%. The captain draws 4 shares."})),
            ("captain share drift", 0, lambda display: display["effect"].update({"tr": "İhtiyat %10. Kaptana 5 pay düşer."})),
            ("injury amount drift", 3, lambda display: display["effect"].update({"tr": "Tedavi 5, iş göremez 15, kalıcı kayıp 40 sekizlik."})),
            ("severity drift", 9, lambda display: display["effect"].update({"en": "If concealment comes out, a breach is written down."})),
            ("text too long", 0, lambda display: display["text"].update({"en": "A" * 141 + "."})),
        ):
            with self.subTest(label=label):
                catalog = self.load_catalog()
                mutate(catalog["definitions"][index]["display"])
                self.assert_code(self.verify_catalog_value(catalog), "ARTICLE_TEXT_INVALID")

    def test_effect_lines_state_the_fairness_and_the_trust_of_other_rules(self):
        effects = {item["id"]: item["display"]["effect"] for item in self.load_catalog()["definitions"]}
        politics = json.loads(POLITICS_PATH.read_text(encoding="utf-8"))
        loss = -next(item for item in politics["facts"] if item["id"] == "fact.article_breached_light")["pillars"]["fairness"]
        bribe = effects["article.discipline.chest_buys_no_favour.v1"]
        self.assertIn(f"Adalet {loss} daha düşer", bribe["tr"])
        self.assertIn(f"{loss} more Fairness lost", bribe["en"])
        trust = self.rules["officer_concurrence"]["agrees_when_trust_at_least"]
        for definition_id, words in (
            ("article.command.council_before_action.v1", f"güveni {trust} veya üstü"),
            ("article.discipline.measured_punishment.v1", f"güveni {trust}'ın altındaysa"),
        ):
            self.assertIn(words, effects[definition_id]["tr"])
            self.assertIn(f"trust in you is {trust} or higher", effects[definition_id]["en"])

    def test_voter_leanings_cover_the_whole_electorate_within_bounds(self):
        for definition in self.load_catalog()["definitions"]:
            self.assertEqual(VOTERS, list(definition["voter_leanings"]))
        for label, mutate in (
            ("missing voter", lambda value: value.pop("crew.rooke")),
            ("captain voter", lambda value: value.update({"captain.player": 1})),
            ("Boolean leaning", lambda value: value.update({"crew.cole": True})),
            ("leaning above range", lambda value: value.update({"crew.cole": 3})),
        ):
            with self.subTest(label=label):
                catalog = self.load_catalog()
                mutate(catalog["definitions"][0]["voter_leanings"])
                self.assertTrue(self.verify_catalog_value(catalog))

    def test_catalog_agrees_with_the_foundation_economy(self):
        economy = json.loads(ECONOMY_PATH.read_text(encoding="utf-8"))
        self.assertEqual([], week3.verify_economy_alignment(economy, self.rules, self.load_catalog()))
        for label, mutate in (
            ("share blocks", lambda item: item["share_blocks"]["claimants"][0].update({"blocks": 11})),
            ("vote divisor", lambda item: item["ship_limits"].update({"crew": 46})),
            ("missing claimant", lambda item: item["share_blocks"]["claimants"].pop()),
            ("captain bounds", lambda item: item["share_blocks"]["captain_blocks_allowed"].update({"max": 5})),
            ("reserve bounds", lambda item: item["reserve"]["allowed_basis_points"].update({"max": 2000})),
            ("baseline reserve", lambda item: item["reserve"].update({"baseline_basis_points": 900})),
            ("baseline injuries", lambda item: item["injury_compensation"]["baseline"].update({"treatment": 6})),
            ("generous injuries", lambda item: item["injury_compensation"]["generous"].update({"treatment": 9})),
            ("concealment action", lambda item: item["concealment"]["exposure"].update({"article_action_id": "hide_prize"})),
            ("wrong container", lambda item: item.update({"share_blocks": []})),
        ):
            with self.subTest(label=label):
                changed = copy.deepcopy(economy)
                mutate(changed)
                self.assert_code(
                    week3.verify_economy_alignment(changed, self.rules, self.load_catalog()), "ARTICLE_ECONOMY_MISMATCH"
                )

    def test_company_can_reach_every_legal_constitution_from_every_other(self):
        """No ballot result may shut the company out of any other legal set."""
        catalog = self.load_catalog()
        rows = self.load_matrix()["classifications"]
        by_category = {
            category: [item["id"] for item in catalog["definitions"] if item["category"] == category]
            for category in CATEGORIES
        }
        lineage = {item["id"]: item["lineage_id"] for item in catalog["definitions"]}
        successors = {(item["from_definition_id"], item["to_definition_id"]) for item in catalog["amendment_successors"]}
        legal = {
            choice
            for choice in itertools.product(*(by_category[category] for category in CATEGORIES))
            if all(rows[left][right] == "compatible" for left, right in itertools.combinations(choice, 2))
        }
        self.assertEqual(42, len(legal))

        def neighbours(choice):
            for index, category in enumerate(CATEGORIES):
                for target in by_category[category]:
                    source = choice[index]
                    if target == source or (lineage[source] == lineage[target] and (source, target) not in successors):
                        continue
                    changed = choice[:index] + (target,) + choice[index + 1 :]
                    if changed in legal:
                        yield changed

        for start in sorted(legal):
            seen, queue = {start}, [start]
            while queue:
                for item in neighbours(queue.pop()):
                    if item not in seen:
                        seen.add(item)
                        queue.append(item)
            self.assertEqual(legal, seen, start)

    def test_rejects_lineage_successor_hook_provider_and_capability_mutations(self):
        mutations = []
        catalog = self.load_catalog()
        catalog["definitions"][3]["lineage_id"] = catalog["definitions"][0]["lineage_id"]
        mutations.append(("cross-category lineage", catalog, "ARTICLE_CATALOG_INVALID"))
        catalog = self.load_catalog()
        catalog["amendment_successors"].pop()
        mutations.append(("undeclared successor", catalog, "ARTICLE_CATALOG_INVALID"))
        catalog = self.load_catalog()
        catalog["definitions"][3]["hooks"][0]["kind"] = "ledger.obligation_priority"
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
            ("capability vocabulary object", lambda catalog: catalog.update({"known_capabilities": [{}]})),
        ):
            with self.subTest(label=label):
                catalog = self.load_catalog()
                mutate(catalog)
                self.assertTrue(self.verify_catalog_value(catalog))

    def test_complete_symmetric_matrix_and_pair_resolution_are_order_independent(self):
        matrix = self.load_matrix()
        definitions = self.definitions_by_id()
        self.assertEqual(
            {"schema_version", "definition_ids", "classifications", "conflict_reasons", "capability_requirements"},
            set(matrix),
        )
        self.assertEqual(LOCKED_DEFINITION_IDS, matrix["definition_ids"])
        self.assertEqual([], matrix["capability_requirements"])
        self.assertEqual(12, len(matrix["classifications"]))
        self.assertEqual(144, sum(len(row) for row in matrix["classifications"].values()))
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
        self.assertEqual(
            "incompatible",
            matrix["classifications"]["article.prize.captains_risk.v1"]["article.command.council_before_action.v1"],
        )
        self.assertEqual([], verify_conflict_matrix(MATRIX_PATH, self.rules, definitions))

        cross_category_pairs = []
        for left_index, left_id in enumerate(LOCKED_DEFINITION_IDS):
            for right_id in LOCKED_DEFINITION_IDS[left_index + 1 :]:
                if definitions[left_id]["category"] != definitions[right_id]["category"]:
                    cross_category_pairs.append((left_id, right_id))
        self.assertEqual(57, len(cross_category_pairs))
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
        matrix["classifications"][LOCKED_DEFINITION_IDS[0]][LOCKED_DEFINITION_IDS[3]] = "incompatible"
        self.assert_code(self.verify_matrix_value(matrix, definitions), "ARTICLE_MATRIX_INVALID")

    def test_every_cross_category_conflict_gives_the_player_a_reason(self):
        definitions = self.definitions_by_id()
        for label, mutate in (
            ("missing reason", lambda matrix: matrix["conflict_reasons"].pop()),
            ("missing language", lambda matrix: matrix["conflict_reasons"][0]["reason"].pop("tr")),
            ("unordered pair", lambda matrix: matrix["conflict_reasons"][0]["pair"].reverse()),
            ("reason for a compatible pair", lambda matrix: matrix["conflict_reasons"][0].update({"pair": [LOCKED_DEFINITION_IDS[0], LOCKED_DEFINITION_IDS[3]]})),
        ):
            with self.subTest(label=label):
                matrix = self.load_matrix()
                mutate(matrix)
                self.assertTrue(self.verify_matrix_value(matrix, definitions))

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
            "fixture.article_adoption.001": (33, 29, 4, "passed"),
            "fixture.article_adoption.002": (31, 19, 12, "passed"),
            "fixture.article_adoption.003": (32, 16, 16, "failed"),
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
        self.assertIsNone(failed_case["expected_events"][0]["article_instance_id"])
        self.assertIsNone(failed_case["expected_after"]["article_proposal"])

    def test_two_thirds_uses_preproposal_governance_and_exact_integer_comparison(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[0])
        case = copy.deepcopy(fixture["cases"][1])
        case["before"]["article_set"]["instances"][2]["article_definition_id"] = "article.governance.entrenched.v1"
        case["before"]["article_set"]["instances"][3]["article_definition_id"] = "article.command.council_before_action.v1"
        submitted_input = case["submitted_inputs"][0]
        payload = submitted_input["payload"]
        exact = {"crew.mercer", "crew.baptiste", "cohort.deckhands", "cohort.gunners"}
        for ballot in payload["ballots"]:
            ballot["choice"] = "yes" if ballot["voter_id"] in exact else "no"

        def totals(event):
            return tuple(event[key] for key in ("eligible_weight", "yes_weight", "no_weight", "majority_rule", "outcome"))

        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual([], diagnostics)
        self.assertEqual((33, 22, 11, "two_thirds_yes", "passed"), totals(events[0]))
        self.assertNotEqual(case["before"]["article_set"]["instances"], after["article_set"]["instances"])

        one_below = {"crew.mercer", "crew.baptiste", "crew.cole", "crew.rooke", "cohort.gunners", "cohort.artisans"}
        for ballot in payload["ballots"]:
            ballot["choice"] = "yes" if ballot["voter_id"] in one_below else "no"
        payload["event_ids"] = payload["event_ids"][:1]
        after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], submitted_input),
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual([], diagnostics)
        self.assertEqual((33, 21, 12, "two_thirds_yes", "failed"), totals(events[0]))
        self.assertEqual(case["before"]["article_set"]["instances"], after["article_set"]["instances"])

    def test_ballot_names_the_revision_that_supplies_its_threshold(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        self.assertEqual(
            case["before"]["article_set"]["revision_id"],
            case["submitted_inputs"][0]["payload"]["electorate"]["article_terms_snapshot_id"],
        )
        for authority in ("politics_projection.foreign", case["submitted_inputs"][0]["payload"]["revision_id"]):
            with self.subTest(authority=authority):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                submitted_input["payload"]["electorate"]["article_terms_snapshot_id"] = authority
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(diagnostics[0].startswith("[ARTICLE_ADOPTION_ID_INVALID]"), diagnostics)
                self.assertIn("role=article_terms_snapshot_id", " ".join(diagnostics))
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)

    def test_ballot_must_match_the_single_unresolved_proposal(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]
        for label, code, change in (
            ("other proposal ID", "ARTICLE_PROPOSAL_MISMATCH", {"proposal_id": "article_proposal.other"}),
            ("other definition", "ARTICLE_PROPOSAL_MISMATCH", {"proposed_definition_id": "article.welfare.generous_claims.v1"}),
            ("not debated to the end", "ARTICLE_ADOPTION_BLOCKED", {"stage": "debated", "captain_position": None}),
            ("no captain position", "ARTICLE_ADOPTION_BLOCKED", {"captain_position": None}),
            ("unknown key", "ARTICLE_ADOPTION_BLOCKED", {"priority": 1}),
        ):
            with self.subTest(label=label):
                before = copy.deepcopy(case["before"])
                before["article_proposal"].update(change)
                after, events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, before, case["submitted_inputs"][0]),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(diagnostics[0].startswith(f"[{code}]"), diagnostics)
                self.assertEqual(before, after)
                self.assertEqual([], events)

    def test_electorate_accounts_for_all_five_named_crew_and_only_the_three_cohorts(self):
        fixture = self.load_fixture(FIXTURE_NAMES_001_004[1])
        case = fixture["cases"][0]

        def forget_rooke(payload):
            electorate = payload["electorate"]
            electorate["named_voters"] = [item for item in electorate["named_voters"] if item["id"] != "crew.rooke"]
            electorate["membership_proof"].remove("crew.rooke")
            electorate["eligible_weight"] -= 2
            payload["ballots"] = [item for item in payload["ballots"] if item["voter_id"] != "crew.rooke"]

        def old_cohort(payload):
            payload["electorate"]["cohorts"][2]["id"] = "cohort.specialists"
            payload["electorate"]["membership_proof"][-1] = "cohort.specialists"
            payload["ballots"][-1]["voter_id"] = "cohort.specialists"

        def forget_gunners(payload):
            electorate = payload["electorate"]
            gunners = electorate["cohorts"].pop(1)
            electorate["membership_proof"].remove("cohort.gunners")
            electorate["eligible_weight"] -= sum(item["weight"] for item in gunners["members"])
            payload["ballots"] = [item for item in payload["ballots"] if item["voter_id"] != "cohort.gunners"]

        for label, mutate in (
            ("forgotten named crew", forget_rooke),
            ("cohort outside the spine", old_cohort),
            ("forgotten cohort", forget_gunners),
        ):
            with self.subTest(label=label):
                submitted_input = copy.deepcopy(case["submitted_inputs"][0])
                mutate(submitted_input["payload"])
                _after, _events, diagnostics = resolve_article_transaction(
                    self.transaction(fixture, case, case["before"], submitted_input),
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertTrue(diagnostics[0].startswith("[ARTICLE_ADOPTION_ELECTORATE_INVALID]"), diagnostics)
        excluded = copy.deepcopy(case["submitted_inputs"][0])
        forget_rooke(excluded["payload"])
        excluded["payload"]["electorate"]["excluded_members"] = [{"id": "crew.rooke", "reason": "dead"}]
        _after, events, diagnostics = resolve_article_transaction(
            self.transaction(fixture, case, case["before"], excluded), self.rules, self.definitions, self.matrix
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(29, events[0]["eligible_weight"])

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
            ("no proposal", lambda before, submitted: before.update({"article_proposal": None})),
            ("Watch moved by the ballot", lambda before, submitted: submitted["payload"].update({"watch": 7})),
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
        before = with_proposal(before, submitted_input)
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
            ("other proposal", lambda item: item["payload"].update({"proposal_id": current_instance_id})),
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
            [{"id": "crew.rooke", "reason": "dead"}],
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
        payload["electorate"]["article_terms_snapshot_id"] = before["article_set"]["revision_id"]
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
                "article_proposal": None,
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

    def draft_from_ballot(self, submitted_input, suffix):
        """The draft that would have opened the proposal a ballot refers to."""
        payload = submitted_input["payload"]
        return {
            "id": f"submitted_input.mutation.draft.{suffix}",
            "command": "draft_article_proposal",
            "payload": {
                "transaction_id": f"article_transaction.mutation.draft.{suffix}",
                "proposal_id": payload["proposal_id"],
                "proposer_id": "captain.player",
                "change_kind": payload["change_kind"],
                "proposed_definition_id": payload["proposed_definition_id"],
                "replaced_article_instance_id": payload.get("replaced_article_instance_id"),
                "expected_revision": payload["expected_revision"],
                "watch": payload["watch"],
                "surface": payload["surface"],
                "port_call_id": payload["port_call_id"],
                "event_ids": [f"article_event.mutation.draft.{suffix}"],
            },
        }

    def position(self, proposal_id, position, suffix):
        return {
            "id": f"submitted_input.mutation.position.{suffix}",
            "command": "take_article_position",
            "payload": {
                "transaction_id": f"article_transaction.mutation.position.{suffix}",
                "proposal_id": proposal_id,
                "position": position,
                "event_ids": [f"article_event.mutation.position.{suffix}"] if position == "withdraw" else [],
            },
        }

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
        task_three_names = FIXTURE_NAMES_001_004 + FIXTURE_NAMES_005_008
        present = sorted(
            path.name
            for path in FIXTURE_DIRECTORY.glob("00[1-8]_*.json")
        )
        self.assertEqual(task_three_names, present)
        fixtures = [self.load_fixture(name) for name in task_three_names]
        self.assertEqual(9, sum(len(fixture["cases"]) for fixture in fixtures))
        self.assertEqual(
            21,
            sum(
                len(case["submitted_inputs"])
                for fixture in fixtures
                for case in fixture["cases"]
            ),
        )
        fixture_008 = fixtures[-1]
        self.assertEqual(1, len(fixture_008["cases"]))
        self.assertEqual(5, len(fixture_008["cases"][0]["submitted_inputs"]))
        self.assertEqual(
            {"article_proposal.008"},
            {
                item["payload"]["proposal_id"]
                for item in fixture_008["cases"][0]["submitted_inputs"]
                if "proposal_id" in item["payload"]
            },
        )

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
                    fixture, case, with_proposal(first_before, first), first, history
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
                second_before = with_proposal(second_before, second)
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
                fixture, case, with_proposal(state, submitted_input), submitted_input, history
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
        state = with_proposal(state, revisit)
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
                    fixture, case, with_proposal(first_before, first), first, history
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
                attempt_before = with_proposal(attempt_before, attempt)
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
                retry_before = with_proposal(retry_before, retry)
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
                    "transaction=article_transaction.001.welfare "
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

    def conflicting_ballot(self):
        """A ballot-ready proposal that conflicts, as only damaged or migrated state could hold it."""
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        ballot = copy.deepcopy(case_input(case, "submitted_input.006.pass_council"))
        ballot["payload"].pop("replaced_article_instance_id")
        ballot["payload"].update(
            {
                "change_kind": "amendment",
                "proposal_id": "article_proposal.006.damaged",
                "proposed_definition_id": "article.governance.entrenched.v1",
            }
        )
        return fixture, case, ballot, with_proposal(case["before"], ballot)

    def test_conflict_at_the_ballot_is_pure_and_leaves_an_exit(self):
        fixture, case, ballot, before = self.conflicting_ballot()
        after, events, diagnostics = self.resolve(fixture, case, before, ballot)
        self.assert_rejection_is_pure(before, after, events, diagnostics, "ARTICLE_SET_CONFLICT")
        self.assertEqual("ballot_ready", after["article_proposal"]["stage"])

        after, events, diagnostics = self.resolve(
            fixture, case, after, self.position("article_proposal.006.damaged", "withdraw", "exit")
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(["ArticleProposalWithdrawn"], [event["kind"] for event in events])
        self.assertIsNone(after["article_proposal"])
        self.assertEqual(before["article_set"], after["article_set"])

        after, _events, diagnostics = self.resolve(
            fixture, case, after, case_input(case, "submitted_input.006.draft_council")
        )
        self.assertEqual([], diagnostics)
        self.assertEqual("article_proposal.006.council", after["article_proposal"]["proposal_id"])

    def test_refused_draft_leaves_no_proposal_and_does_not_lock_voting(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        refused, allowed = case["submitted_inputs"][:2]
        after, events, diagnostics = self.resolve(fixture, case, case["before"], refused)
        self.assert_rejection_is_pure(case["before"], after, events, diagnostics, "ARTICLE_SET_CONFLICT")
        self.assertIsNone(after["article_proposal"])
        after, events, diagnostics = self.resolve(fixture, case, after, allowed)
        self.assertEqual([], diagnostics)
        self.assertEqual(["ArticleProposed"], [event["kind"] for event in events])
        self.assertEqual("debated", after["article_proposal"]["stage"])
        self.assertEqual(case["before"]["article_set"], after["article_set"])

    def test_a_withdrawn_proposal_keeps_the_ports_vote_and_departure_closes_the_open_one(self):
        case = self.load_fixture(FIXTURE_NAMES_005_008[1])["cases"][0]
        withdrawn = [event for event in case["expected_events"] if event["kind"] == "ArticleProposalWithdrawn"]
        self.assertEqual(["captain_withdrew", "port_departure"], [event["reason"] for event in withdrawn])
        self.assertEqual(self.rules["article_event_schema"]["withdrawal_reasons"], week3.WITHDRAWAL_REASONS)
        third = case_input(case, "submitted_input.006.draft_entrenched_third")
        again = case_input(case, "submitted_input.006.draft_entrenched_again")
        self.assertEqual(again["payload"]["port_call_id"], third["payload"]["port_call_id"])
        self.assertTrue(third["expected_acceptance"])
        after = case["expected_after"]
        self.assertIsNone(after["article_proposal"])
        self.assertEqual("at_sea", after["surface"])
        self.assertEqual(2, after["article_set"]["revision"])
        self.assertEqual("port_call.tortuga.006", after["article_set"]["last_resolved_port_call_id"])
        self.assertIsNone(after["article_set"]["category_cooldowns"]["offices_and_votes"])

    def test_every_conflicting_pair_is_reported(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        before = copy.deepcopy(case["before"])
        before["article_set"]["instances"][0]["article_definition_id"] = "article.prize.captains_risk.v1"
        council = copy.deepcopy(case_input(case, "submitted_input.006.draft_council"))
        after, events, diagnostics = self.resolve(fixture, case, before, council)
        self.assert_rejection_is_pure(before, after, events, diagnostics, "ARTICLE_SET_CONFLICT")
        self.assertIn(
            "detail=pair=article.command.council_before_action.v1/article.prize.captains_risk.v1", diagnostics[0]
        )

    def test_only_one_proposal_is_open_and_the_draft_applies_every_ballot_guard(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        council = case_input(case, "submitted_input.006.draft_council")
        opened, _events, diagnostics = self.resolve(fixture, case, case["before"], council)
        self.assertEqual([], diagnostics)
        second = copy.deepcopy(council)
        second["id"] = "submitted_input.second"
        second["payload"].update(
            {
                "transaction_id": "article_transaction.second",
                "proposal_id": "article_proposal.second",
                "event_ids": ["article_event.second"],
            }
        )
        after, events, diagnostics = self.resolve(fixture, case, opened, second)
        self.assert_rejection_is_pure(opened, after, events, diagnostics, "ARTICLE_ADOPTION_BLOCKED")

        for label, code, mutate in (
            ("challenge", "ARTICLE_ADOPTION_BLOCKED", lambda before, item: before.update({"challenge_stage": "active"})),
            ("at sea", "ARTICLE_ADOPTION_INPUT_INVALID", lambda before, item: (before.update({"surface": "at_sea"}), item["payload"].update({"surface": "at_sea"}))),
            ("port used", "ARTICLE_ADOPTION_PORT_LIMIT", lambda before, item: before["article_set"].update({"last_resolved_port_call_id": before["port_call_id"]})),
            ("wrong target", "ARTICLE_ADOPTION_TARGET_INVALID", lambda before, item: item["payload"].update({"replaced_article_instance_id": "article_instance.none"})),
            ("wrong lineage", "ARTICLE_ADOPTION_LINEAGE_INVALID", lambda before, item: item["payload"].update({"change_kind": "amendment", "replaced_article_instance_id": None})),
            ("already in force", "ARTICLE_ADOPTION_LINEAGE_INVALID", lambda before, item: item["payload"].update({"proposed_definition_id": "article.command.captains_danger.v1"})),
            ("cooldown", "ARTICLE_ADOPTION_COOLDOWN", lambda before, item: before["article_set"]["category_cooldowns"].update({"command_and_ship": 4})),
            ("stale revision", "ARTICLE_ADOPTION_INPUT_INVALID", lambda before, item: item["payload"].update({"expected_revision": 2})),
            ("unknown proposer", "ARTICLE_ADOPTION_INPUT_INVALID", lambda before, item: item["payload"].update({"proposer_id": "crew.harrow"})),
        ):
            with self.subTest(label=label):
                before = copy.deepcopy(case["before"])
                submitted = copy.deepcopy(council)
                mutate(before, submitted)
                after, events, diagnostics = self.resolve(fixture, case, before, submitted)
                self.assert_rejection_is_pure(before, after, events, diagnostics, code)

    def test_captain_may_withdraw_only_the_captains_own_proposal(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        council = copy.deepcopy(case_input(case, "submitted_input.006.draft_council"))
        council["payload"]["proposer_id"] = "crew.mercer"
        opened, _events, diagnostics = self.resolve(fixture, case, case["before"], council)
        self.assertEqual([], diagnostics)
        proposal_id = council["payload"]["proposal_id"]
        for position in ("withdraw", "abstain", {}):
            with self.subTest(position=position):
                after, events, diagnostics = self.resolve(
                    fixture, case, opened, self.position(proposal_id, position, "crew")
                )
                self.assert_rejection_is_pure(opened, after, events, diagnostics, "ARTICLE_POSITION_INVALID")
        after, events, diagnostics = self.resolve(fixture, case, opened, self.position(proposal_id, "oppose", "crew"))
        self.assertEqual([], diagnostics)
        self.assertEqual([], events)
        self.assertEqual(("ballot_ready", "oppose"), (after["article_proposal"]["stage"], after["article_proposal"]["captain_position"]))

    def test_a_crew_proposal_the_ballot_can_never_take_lapses_by_itself(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        council = copy.deepcopy(case_input(case, "submitted_input.006.draft_council"))
        council["payload"]["proposer_id"] = "crew.mercer"
        opened, _events, diagnostics = self.resolve(fixture, case, case["before"], council)
        self.assertEqual([], diagnostics)
        proposal_id = council["payload"]["proposal_id"]
        lapse = {
            "id": "submitted_input.lapse",
            "command": "lapse_refused_proposal",
            "payload": {
                "transaction_id": "article_transaction.lapse",
                "proposal_id": proposal_id,
                "event_ids": ["article_event.lapse"],
            },
        }
        after, events, diagnostics = self.resolve(fixture, case, opened, lapse)
        self.assert_rejection_is_pure(opened, after, events, diagnostics, "ARTICLE_POSITION_INVALID")
        for label, corrupt in (
            ("conflicting record", lambda state: state["article_set"]["instances"][0].update({"article_definition_id": "article.prize.captains_risk.v1"})),
            ("broken set in force", lambda state: state["article_set"]["instances"].pop()),
            ("cooldown out of step", lambda state: state["article_set"]["category_cooldowns"].update({"command_and_ship": 99})),
            ("port vote already used", lambda state: state["article_set"].update({"last_resolved_port_call_id": state["port_call_id"]})),
            ("replaced instance is gone", lambda state: state["article_proposal"].update({"replaced_article_instance_id": "article_instance.none"})),
        ):
            with self.subTest(label=label):
                state = copy.deepcopy(opened)
                corrupt(state)
                after, events, diagnostics = self.resolve(fixture, case, state, lapse)
                self.assertEqual([], diagnostics)
                self.assertIsNone(after["article_proposal"])
                self.assertEqual(state["article_set"], after["article_set"])
                self.assertEqual([("ArticleProposalWithdrawn", "ballot_refused")], [(item["kind"], item["reason"]) for item in events])
                self.assertEqual([], week3._event_shape_errors(events, "fixture", "lapse"))
        state = copy.deepcopy(opened)
        state["article_set"]["category_cooldowns"]["command_and_ship"] = 99
        for label, code, mutate in (
            ("another proposal", "ARTICLE_PROPOSAL_MISMATCH", lambda before, item: item["payload"].update({"proposal_id": "article_proposal.none"})),
            ("the captain's own", "ARTICLE_POSITION_INVALID", lambda before, item: before["article_proposal"].update({"proposer_id": "captain.player"})),
            ("nothing open", "ARTICLE_ADOPTION_BLOCKED", lambda before, item: before.update({"article_proposal": None})),
            ("no event", "ARTICLE_ADOPTION_INPUT_INVALID", lambda before, item: item["payload"].update({"event_ids": []})),
        ):
            with self.subTest(label=label):
                before, submitted = copy.deepcopy(state), copy.deepcopy(lapse)
                mutate(before, submitted)
                after, events, diagnostics = self.resolve(fixture, case, before, submitted)
                self.assert_rejection_is_pure(before, after, events, diagnostics, code)

    def test_leaving_port_withdraws_an_unresolved_proposal_and_time_moves_only_at_a_boundary(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[1])
        case = fixture["cases"][0]
        opened, _events, diagnostics = self.resolve(
            fixture, case, case["before"], case_input(case, "submitted_input.006.draft_council")
        )
        self.assertEqual([], diagnostics)
        departure = {
            "id": "submitted_input.departure",
            "command": "enter_article_boundary",
            "payload": {
                "transaction_id": "voyage_transaction.departure",
                "watch": 4,
                "surface": "at_sea",
                "port_call_id": None,
                "event_ids": ["article_event.departure.withdrawn"],
            },
        }
        after, events, diagnostics = self.resolve(fixture, case, opened, departure)
        self.assertEqual([], diagnostics)
        self.assertIsNone(after["article_proposal"])
        self.assertEqual((4, "at_sea", None), (after["watch"], after["surface"], after["port_call_id"]))
        self.assertEqual("port_departure", events[0]["reason"])
        self.assertEqual(opened["article_set"], after["article_set"])

        for label, change in (
            ("Watch runs backwards", {"watch": 2}),
            ("Boolean Watch", {"watch": True}),
            ("port without an ID", {"surface": "port_crew_politics"}),
            ("sea with a port ID", {"port_call_id": "port_call.none"}),
            ("missing withdrawal event", {"event_ids": []}),
        ):
            with self.subTest(label=label):
                malformed = copy.deepcopy(departure)
                malformed["payload"].update(change)
                after, events, diagnostics = self.resolve(fixture, case, opened, malformed)
                self.assertTrue(diagnostics)
                self.assertEqual(opened, after)
                self.assertEqual([], events)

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
        self.assertEqual((31, 23, 8, "passed"), tuple(case["expected_events"][0][key] for key in ("eligible_weight", "yes_weight", "no_weight", "outcome")))

    def test_second_ballot_in_same_port_call_rejects_without_changes(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[2])
        case = fixture["cases"][0]
        after, events, diagnostics = self.resolve(
            fixture, case, case["before"], case["submitted_inputs"][0]
        )
        self.assertEqual([], diagnostics)
        self.assertTrue(events)
        second = copy.deepcopy(case["submitted_inputs"][0])
        self.freshen_ballot_identities(second, "same_port")
        second["payload"]["electorate"]["article_terms_snapshot_id"] = after["article_set"]["revision_id"]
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
        before_second = with_proposal(after, second)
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
            fixture, case, with_proposal(case["before"], failed), failed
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

        second = copy.deepcopy(case["submitted_inputs"][0])
        self.freshen_ballot_identities(second, "failed_port_second")
        second["payload"]["electorate"]["article_terms_snapshot_id"] = after["article_set"]["revision_id"]
        second["payload"].update(
            {
                "expected_revision": after["article_set"]["revision"],
                "revision_id": "article_set_revision.mutation.failed_port_second.003",
            }
        )
        before_second = with_proposal(after, second)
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
        first, *rest = case["submitted_inputs"]
        state, events, diagnostics = self.resolve(fixture, case, case["before"], first)
        self.assert_rejection_is_pure(case["before"], state, events, diagnostics, "ARTICLE_ADOPTION_COOLDOWN")
        for submitted_input in rest:
            state, events, diagnostics = self.resolve(fixture, case, state, submitted_input)
            self.assertEqual([], diagnostics)
            self.assertEqual(submitted_input["expected_event_ids"], [event["event_id"] for event in events])
        self.assertEqual(case["expected_after"], state)
        self.assertEqual(
            case["before"]["article_set"]["revision"] + 1,
            state["article_set"]["revision"],
        )

    def test_ballot_repeats_the_cooldown_guard(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[3])
        case = fixture["cases"][0]
        ballot = copy.deepcopy(case["submitted_inputs"][-1])
        ballot["payload"].update({"watch": 8, "port_call_id": case["before"]["port_call_id"]})
        before = with_proposal(case["before"], ballot)
        after, events, diagnostics = self.resolve(fixture, case, before, ballot)
        self.assert_rejection_is_pure(before, after, events, diagnostics, "ARTICLE_ADOPTION_COOLDOWN")

    def test_boolean_and_malformed_cooldown_inputs_reject_without_traceback_or_mutation(self):
        fixture = self.load_fixture(FIXTURE_NAMES_005_008[3])
        case = fixture["cases"][0]
        second = case["submitted_inputs"][-1]
        ready = with_proposal(case["before"], second)
        ready.update({"watch": 9, "port_call_id": second["payload"]["port_call_id"]})
        _after, _events, diagnostics = self.resolve(fixture, case, ready, second)
        self.assertEqual([], diagnostics)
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
                before = copy.deepcopy(ready)
                submitted_input = copy.deepcopy(second)
                mutate(before, submitted_input)
                after, events, diagnostics = self.resolve(
                    fixture, case, before, submitted_input
                )
                self.assertTrue(diagnostics)
                self.assertEqual(before, after)
                self.assertEqual([], events)


class ArticleIntegrationFixtureTests(unittest.TestCase):
    FIXTURE_NAMES = [
        "009_economy_terms_projection.json",
        "010_politics_terms_projection.json",
        "011_visible_violation_emits_evidence.json",
        "012_locked_snapshot_survives_later_amendment.json",
    ]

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

    def test_exact_file_case_and_input_counts_of_the_repository(self):
        paths = sorted(FIXTURE_DIRECTORY.glob("*.json"))
        fixtures = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
        cases = [case for fixture in fixtures for case in fixture["cases"]]
        inputs = [item for case in cases for item in case["submitted_inputs"]]
        self.assertEqual(15, len(paths))
        self.assertEqual(23, len(cases))
        self.assertEqual(68, len(inputs))
        self.assertEqual(23, len({case["id"] for case in cases}))
        self.assertEqual(68, len({item["id"] for item in inputs}))
        self.assertEqual(
            (55, 13),
            (
                sum(item["expected_acceptance"] is True for item in inputs),
                sum(item["expected_acceptance"] is False for item in inputs),
            ),
        )
        self.assertEqual(
            {
                "submitted_input.004",
                "submitted_input.006",
                "submitted_input.008.watch8",
                "submitted_input.012.reject_amendment_attempt",
                "submitted_input.014.word_counts.captain_cannot_withdraw",
                "submitted_input.014.word_counts.ballot_without_cohorts",
                "submitted_input.014.word_counts.no_lapse_while_it_can_be_voted",
                "submitted_input.014.word_counts.second_proposal_same_port",
                "submitted_input.014.record_refused.ballot",
                "submitted_input.015.nobody_agrees.engage_wary",
                "submitted_input.015.nobody_agrees.pursue_quarry",
                "submitted_input.015.nobody_agrees.signal_quarry",
                "submitted_input.015.quartermaster_refuses.tagged_punishment",
            },
            {
                item["id"]
                for item in inputs
                if item["expected_acceptance"] is False
            },
        )
        self.assertEqual(
            self.FIXTURE_NAMES + FIXTURE_NAMES_013_015,
            [path.name for path in paths[-7:]],
        )

    def test_economy_projection_is_exact_pure_roster_expanded_and_fresh(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[0])
        case = fixture["cases"][0]
        payload = case["submitted_inputs"][0]["payload"]
        snapshot = case["before"]["article_snapshots"][payload["snapshot_id"]]
        context = payload["context"]
        snapshot_before = copy.deepcopy(snapshot)
        context_before = copy.deepcopy(context)
        first, errors = week3.project_economy_terms(snapshot, context)
        second, repeat_errors = week3.project_economy_terms(snapshot, context)
        self.assertEqual([], errors)
        self.assertEqual([], repeat_errors)
        self.assertEqual(payload["expected_projection"], first)
        self.assertEqual(first, second)
        self.assertIsNot(first, second)
        self.assertIsNot(first["claimants"], second["claimants"])
        self.assertEqual(snapshot_before, snapshot)
        self.assertEqual(context_before, context)
        self.assertEqual(
            ["snapshot_id", "source_article_id", "reserve_rule", "claimants", "vote_override"],
            list(first),
        )
        self.assertIsNone(first["vote_override"])
        self.assertEqual(
            context["claimant_roster"],
            [
                {
                    "claimant_id": item["claimant_id"],
                    "destination_account_id": item["destination_account_id"],
                    "role": roster["role"],
                }
                for item, roster in zip(first["claimants"], context["claimant_roster"])
            ],
        )

        for label, mutate in (
            ("no roster inference", lambda value: value.update({"claimant_roster": []})),
            ("unknown role", lambda value: value["claimant_roster"][0].update({"role": "gunner"})),
            ("Mercer as officer", lambda value: value["claimant_roster"][6].update({"role": "officer"})),
            ("invented claimant", lambda value: value["claimant_roster"].append({"claimant_id": "crew.zed", "destination_account_id": "crew.distributed_shares", "role": "officer"})),
            ("Boolean Watch", lambda value: value.update({"captured_watch": True})),
            ("cross-role ID", lambda value: value.update({"legacy_source_article_id": value["legacy_snapshot_id"]})),
        ):
            with self.subTest(label=label):
                malformed = copy.deepcopy(context)
                mutate(malformed)
                projection, diagnostics = week3.project_economy_terms(snapshot, malformed)
                self.assertIsNone(projection)
                self.assertTrue(diagnostics)
                self.assertTrue(all(item.startswith("[") for item in diagnostics))

    def test_economy_projection_pays_the_spine_share_blocks_under_every_prize_article(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[0])
        case = fixture["cases"][0]
        payload = case["submitted_inputs"][0]["payload"]
        source = case["before"]["article_snapshots"][payload["snapshot_id"]]
        for definition_id, reserve, captain, total in (
            ("article.prize.equal_hands.v1", 1000, 4, 37),
            ("article.prize.deep_chest.v1", 2500, 3, 36),
            ("article.prize.captains_risk.v1", 500, 6, 39),
        ):
            with self.subTest(definition_id=definition_id):
                snapshot = self.swap_definition(source, definition_id)
                projection, diagnostics = week3.project_economy_terms(snapshot, payload["context"])
                self.assertEqual([], diagnostics)
                units = {item["claimant_id"]: item["share_units"] for item in projection["claimants"]}
                self.assertEqual(captain, units.pop("captain.player"))
                self.assertEqual(total, sum(units.values()) + captain)
                self.assertEqual(3, units["crew.mercer"])
                self.assertEqual({"kind": "percentage_floor", "basis_points": reserve}, projection["reserve_rule"])
                self.assertLessEqual(captain / total, 0.16)

    def test_named_crew_who_left_are_dropped_and_other_blocks_stay(self):
        payload = self.load_fixture(self.FIXTURE_NAMES[0])["cases"][0]["submitted_inputs"][0]["payload"]
        case = self.load_fixture(self.FIXTURE_NAMES[0])["cases"][0]
        snapshot = case["before"]["article_snapshots"][payload["snapshot_id"]]
        context = copy.deepcopy(payload["context"])
        context["claimant_roster"] = [item for item in context["claimant_roster"] if item["claimant_id"] != "crew.cole"]
        projection, diagnostics = week3.project_economy_terms(snapshot, context)
        self.assertEqual([], diagnostics)
        self.assertEqual(35, sum(item["share_units"] for item in projection["claimants"]))
        for required in ("captain.player", "cohort.gunners"):
            with self.subTest(required=required):
                broken = copy.deepcopy(payload["context"])
                broken["claimant_roster"] = [item for item in broken["claimant_roster"] if item["claimant_id"] != required]
                projection, diagnostics = week3.project_economy_terms(snapshot, broken)
                self.assertIsNone(projection)
                self.assertTrue(diagnostics)

    def test_injury_terms_have_their_own_projection_and_follow_the_welfare_article(self):
        case = self.load_fixture(self.FIXTURE_NAMES[0])["cases"][0]
        payload = case_input(case, "submitted_input.009.project_injury")["payload"]
        snapshot = case["before"]["article_snapshots"][payload["snapshot_id"]]
        projection, diagnostics = week3.project_injury_terms(snapshot, payload["context"])
        self.assertEqual([], diagnostics)
        self.assertEqual(payload["expected_projection"], projection)
        self.assertEqual(["id", "currency", "amount_by_grade"], list(projection))
        generous, diagnostics = week3.project_injury_terms(
            self.swap_definition(snapshot, "article.welfare.generous_claims.v1"), payload["context"]
        )
        self.assertEqual([], diagnostics)
        self.assertEqual({"treatment": 8, "incapacitation": 20, "permanent_loss": 40}, generous["amount_by_grade"])
        for label, mutate in (
            ("foreign snapshot", lambda value: value.update({"article_snapshot_id": "article_snapshot.other"})),
            ("foreign revision", lambda value: value.update({"article_set_revision_id": "article_set_revision.other"})),
            ("Boolean Watch", lambda value: value.update({"captured_watch": True})),
            ("cross-role ID", lambda value: value.update({"boundary_occurrence_id": value["injury_terms_id"]})),
            ("unknown key", lambda value: value.update({"amount": 99})),
        ):
            with self.subTest(label=label):
                context = copy.deepcopy(payload["context"])
                mutate(context)
                projection, diagnostics = week3.project_injury_terms(snapshot, context)
                self.assertIsNone(projection)
                self.assertTrue(diagnostics)

    def swap_definition(self, snapshot, definition_id):
        """Return a legal snapshot in which one category carries another definition."""
        definition = self.definitions[definition_id]
        changed = copy.deepcopy(snapshot)
        for hook in changed["resolved_hooks"]:
            if hook["category"] == definition["category"]:
                hook["article_definition_id"] = definition_id
                hook["payload"] = copy.deepcopy(definition["hooks"][0]["payload"])
                for source in changed["term_sources"]:
                    if source["article_instance_id"] == hook["article_instance_id"]:
                        source["article_definition_id"] = definition_id
        return changed

    def test_politics_projection_has_rule_terms_only_and_explicit_challenge_binding(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[1])
        case = fixture["cases"][0]
        payload = case["submitted_inputs"][0]["payload"]
        snapshot = case["before"]["article_snapshots"][payload["snapshot_id"]]
        projection, errors = week3.project_formal_vote_terms(snapshot, payload["context"])
        self.assertEqual([], errors)
        self.assertEqual(payload["expected_projection"], projection)
        self.assertEqual(["id", "electorate_rule", "majority_rule"], list(projection))
        self.assertEqual("strict_challenger", projection["majority_rule"])
        self.assertNotIn("named_voters", projection)
        self.assertNotIn("cohorts", projection)
        self.assertNotIn("claimants", projection)
        self.assertNotEqual(payload["context"]["legacy_projection_id"], payload["context"]["challenge_id"])

        malformed = copy.deepcopy(payload["context"])
        malformed["challenge_id"] = malformed["legacy_projection_id"]
        projection, diagnostics = week3.project_formal_vote_terms(snapshot, malformed)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)

    def test_economy_lease_is_revalidated_before_division(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        case = fixture["cases"][0]
        registry = week3._ProjectionBindingRegistry()
        opened, events, errors, projection = week3._resolve_integration_transaction(
            fixture["id"], case["before"], case["submitted_inputs"][0], registry, {}
        )
        self.assertEqual([], events)
        self.assertEqual([], errors)
        self.assertIsNotNone(projection)
        account_id = case["submitted_inputs"][0]["payload"]["context"][
            "ledger_account_id"
        ]
        lease = opened["economy_leases"][account_id]
        self.assertEqual(
            {
                "article_snapshot_id",
                "article_set_revision",
                "context",
                "projection",
                "divided",
            },
            set(lease),
        )
        self.assertEqual(case["submitted_inputs"][0]["payload"]["context"], lease["context"])
        division_input = case_input(case, "submitted_input.012.divide_account_a")
        locked_bindings = copy.deepcopy(registry._bindings)
        locked_contexts = copy.deepcopy(registry._contexts)
        for label, mutate in (
            (
                "projection terms",
                lambda item: item["economy_leases"][account_id]["projection"][
                    "reserve_rule"
                ].__setitem__("basis_points", 9999),
            ),
            (
                "snapshot identity",
                lambda item: item["economy_leases"][account_id].__setitem__(
                    "article_snapshot_id", "article_snapshot.foreign"
                ),
            ),
            (
                "Article revision",
                lambda item: item["economy_leases"][account_id].__setitem__(
                    "article_set_revision", 99
                ),
            ),
            (
                "boundary occurrence",
                lambda item: item["economy_leases"][account_id]["context"].__setitem__(
                    "boundary_occurrence_id", "occurrence.forged"
                ),
            ),
            (
                "extra lease field",
                lambda item: item["economy_leases"][account_id].__setitem__(
                    "unexpected", True
                ),
            ),
        ):
            with self.subTest(label=label):
                malformed = copy.deepcopy(opened)
                mutate(malformed)
                after, events, errors, projected = week3._resolve_integration_transaction(
                    fixture["id"], malformed, division_input, registry, {}
                )
                self.assertEqual(malformed, after)
                self.assertEqual([], events)
                self.assertTrue(errors)
                self.assertIsNone(projected)
                self.assertEqual(locked_bindings, registry._bindings)
                self.assertEqual(locked_contexts, registry._contexts)

        divided, events, errors, projected = week3._resolve_integration_transaction(
            fixture["id"], opened, division_input, registry, {}
        )
        self.assertEqual([], events)
        self.assertEqual([], errors)
        self.assertEqual(projection, projected)
        self.assertTrue(divided["economy_leases"][account_id]["divided"])

        malformed_division = copy.deepcopy(division_input)
        malformed_division["payload"]["ledger_account_id"] = []
        after, events, errors, projected = week3._resolve_integration_transaction(
            fixture["id"], opened, malformed_division, registry, {}
        )
        self.assertEqual(opened, after)
        self.assertEqual([], events)
        self.assertTrue(errors)
        self.assertIsNone(projected)
        self.assertEqual(locked_bindings, registry._bindings)
        self.assertEqual(locked_contexts, registry._contexts)

    def test_snapshot_hooks_sources_and_projection_registry_are_closed(self):
        economy = self.load_fixture(self.FIXTURE_NAMES[0])["cases"][0]
        snapshot = next(iter(economy["before"]["article_snapshots"].values()))
        self.assertEqual(
            sorted(snapshot["resolved_hooks"], key=lambda item: (
                CATEGORIES.index(item["category"]), item["article_instance_id"], item["hook_index"]
            )),
            snapshot["resolved_hooks"],
        )
        self.assertEqual(
            sorted(snapshot["term_sources"], key=lambda item: item["semantic_term_id"]),
            snapshot["term_sources"],
        )
        self.assertEqual(
            len(snapshot["term_sources"]),
            len({item["term_source_id"] for item in snapshot["term_sources"]}),
        )
        self.assertEqual(
            len(snapshot["term_sources"]),
            len({item["semantic_term_id"] for item in snapshot["term_sources"]}),
        )
        self.assertEqual([], week3._validate_article_snapshot(snapshot))

        registry = week3._ProjectionBindingRegistry()
        payload = economy["submitted_inputs"][0]["payload"]
        projection, errors = week3.project_economy_terms(snapshot, payload["context"])
        self.assertEqual([], errors)
        self.assertEqual([], registry.bind("economy", projection["snapshot_id"], snapshot, projection, "fixture", "first"))
        self.assertEqual([], registry.bind("economy", projection["snapshot_id"], snapshot, projection, "fixture", "repeat"))
        changed = copy.deepcopy(projection)
        changed["reserve_rule"]["basis_points"] += 1
        self.assertTrue(registry.bind("economy", projection["snapshot_id"], snapshot, changed, "fixture", "content"))
        other_snapshot = copy.deepcopy(snapshot)
        other_snapshot["snapshot_id"] = "article_snapshot.registry.other"
        self.assertTrue(registry.bind("economy", projection["snapshot_id"], other_snapshot, projection, "fixture", "snapshot"))
        self.assertEqual({}, registry._contexts)

    def test_snapshot_rejects_noncanonical_definition_hook_term_and_order_bindings(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        baseline = case_input(fixture["cases"][0], "submitted_input.012.pass_prize_amendment")["payload"][
            "new_snapshot"
        ]

        wrong_payload = copy.deepcopy(baseline)
        reserve_hook = next(
            item
            for item in wrong_payload["resolved_hooks"]
            if item["hook_kind"] == "economy.reserve_rule"
        )
        reserve_hook["payload"] = copy.deepcopy(
            self.definitions["article.prize.equal_hands.v1"]["hooks"][0]["payload"]
        )

        swapped_sources = copy.deepcopy(baseline)
        injury_source = next(
            item
            for item in swapped_sources["term_sources"]
            if item["semantic_term_id"] == "economy.injury_compensation_units"
        )
        adoption_source = next(
            item
            for item in swapped_sources["term_sources"]
            if item["semantic_term_id"] == "politics.adoption_majority_rule"
        )
        injury_binding = {
            key: injury_source[key]
            for key in ("article_instance_id", "article_definition_id", "hook_index")
        }
        adoption_binding = {
            key: adoption_source[key]
            for key in ("article_instance_id", "article_definition_id", "hook_index")
        }
        injury_source.update(adoption_binding)
        adoption_source.update(injury_binding)

        rotated_instances = copy.deepcopy(baseline)
        rotated_instances["ordered_article_instance_ids"] = (
            rotated_instances["ordered_article_instance_ids"][1:]
            + rotated_instances["ordered_article_instance_ids"][:1]
        )

        wrong_index = copy.deepcopy(baseline)
        indexed_hook = wrong_index["resolved_hooks"][0]
        indexed_hook["hook_index"] = 7
        for source in wrong_index["term_sources"]:
            if source["article_instance_id"] == indexed_hook["article_instance_id"]:
                source["hook_index"] = 7

        for label, snapshot in (
            ("definition payload", wrong_payload),
            ("semantic source ownership", swapped_sources),
            ("canonical instance order", rotated_instances),
            ("canonical hook index", wrong_index),
        ):
            with self.subTest(label=label):
                self.assertTrue(week3._validate_article_snapshot(snapshot))

    def test_term_source_identity_is_disjoint_from_full_snapshot_role_surface(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[0])
        baseline = next(iter(fixture["cases"][0]["before"]["article_snapshots"].values()))
        source = baseline["term_sources"][0]
        collisions = {
            "snapshot": baseline["snapshot_id"],
            "Article set": baseline["article_set_id"],
            "Article revision": baseline["article_set_revision_id"],
            "source transaction": baseline["source_transaction_id"],
            "Article instance": baseline["ordered_article_instance_ids"][0],
            "Article definition": baseline["resolved_hooks"][0]["article_definition_id"],
            "semantic term": source["semantic_term_id"],
        }
        for role, identity in collisions.items():
            with self.subTest(role=role):
                malformed = copy.deepcopy(baseline)
                malformed["term_sources"][0]["term_source_id"] = identity
                diagnostics = week3._validate_article_snapshot(malformed)
                self.assertTrue(diagnostics)
                self.assertTrue(
                    any(item.startswith("[ARTICLE_TERM_SOURCE_INVALID]") for item in diagnostics)
                )
                self.assertEqual(identity, malformed["term_sources"][0]["term_source_id"])

    def test_violation_normalization_receipts_visibility_and_idempotency(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        case = fixture["cases"][0]
        payload = case["submitted_inputs"][0]["payload"]
        occurrence = payload["occurrence"]
        fact, errors = week3._normalize_article_violation(occurrence)
        repeat, repeat_errors = week3._normalize_article_violation(occurrence)
        self.assertEqual([], errors)
        self.assertEqual([], repeat_errors)
        self.assertEqual(fact, repeat)
        self.assertIsNot(fact, repeat)
        self.assertEqual(payload["expected_fact"], fact)
        receipts, exposure, receipt_errors = week3._derive_violation_receipts(
            fact, payload["receipt_requests"], payload["captain_id"]
        )
        self.assertEqual([], receipt_errors)
        self.assertEqual(payload["expected_receipts"], receipts)
        self.assertEqual(payload["expected_player_exposure"], exposure)
        self.assertEqual("articles", fact["source_system"])
        self.assertEqual("typed_no_obligation", fact["restitution_demand"]["kind"])
        self.assertTrue(receipts)
        self.assertTrue(
            all(
                receipt["source_id"] == fact["actor_id"]
                for receipt in receipts
                if receipt["channel"] == "direct"
            )
        )
        for forbidden in ("grievance_id", "obligation_id", "challenge_id", "vote_id", "loss_reason"):
            self.assertNotIn(forbidden, fact)

        for visibility, expected_channel, expected_exposure in (
            ("private", "direct", False),
            ("record_only", "record", False),
        ):
            with self.subTest(visibility=visibility):
                mutation = copy.deepcopy(occurrence)
                mutation["visibility_rule"] = visibility
                mutation["actor_id"] = "crew.shaw"
                mutation["witness_ids"] = [mutation["actor_id"]]
                private_fact, diagnostics = week3._normalize_article_violation(mutation)
                self.assertEqual([], diagnostics)
                request = copy.deepcopy(payload["receipt_requests"][:1])
                request[0]["observer_id"] = mutation["actor_id"]
                private_receipts, private_exposure, diagnostics = week3._derive_violation_receipts(
                    private_fact, request, payload["captain_id"]
                )
                self.assertEqual([], diagnostics)
                self.assertEqual(expected_channel, private_receipts[0]["channel"])
                self.assertIs(expected_exposure, private_exposure)

    def test_receipts_go_to_the_witnesses_and_the_player_and_to_nobody_else(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        self.assertEqual(2, len(fixture["cases"]))
        for case, witnesses, visible in (
            (fixture["cases"][0], ["crew.rooke"], [True, True]),
            (fixture["cases"][1], ["crew.mercer", "crew.rooke"], [False, False, True]),
        ):
            payload = case["submitted_inputs"][0]["payload"]
            self.assertEqual("captain.player", payload["occurrence"]["actor_id"])
            self.assertEqual(witnesses, payload["occurrence"]["witness_ids"])
            self.assertEqual(witnesses + ["captain.player"], [item["observer_id"] for item in payload["expected_receipts"]])
            self.assertEqual(visible, [item["player_visible"] for item in payload["expected_receipts"]])
            self.assertEqual(self.rules["violation_fact_schema"]["receipt_required"], list(payload["expected_receipts"][0]))
            for visibility in ("public", "witnesses_only"):
                occurrence = copy.deepcopy(payload["occurrence"])
                occurrence["visibility_rule"] = visibility
                fact, diagnostics = week3._normalize_article_violation(occurrence)
                self.assertEqual([], diagnostics)
                good = payload["receipt_requests"]
                for label, requests, accepted in (
                    ("exact", good, True),
                    ("no receipts", [], False),
                    ("player left out", good[:-1], False),
                    ("witness left out", good[1:], False),
                    ("order changed", list(reversed(good)), False),
                    ("outsider added", good + [{"receipt_id": "observation_receipt.outsider", "observer_id": "crew.cole"}], False),
                ):
                    with self.subTest(case=case["id"], visibility=visibility, label=label):
                        _receipts, exposure, diagnostics = week3._derive_violation_receipts(fact, requests, "captain.player")
                        self.assertIs(accepted, not diagnostics)
                        if accepted:
                            self.assertTrue(exposure)

    def test_witnesses_follow_from_the_action_and_the_crew_still_aboard(self):
        healthy = {person: "healthy" for person in week3.NAMED_CREW}
        for label, status, conceal, bribe in (
            ("everyone aboard", {}, ["crew.rooke"], ["crew.mercer", "crew.rooke"]),
            ("Rooke gravely wounded", {"crew.rooke": "incapacitated"}, ["crew.rooke"], ["crew.mercer", "crew.rooke"]),
            ("Rooke dead", {"crew.rooke": "dead"}, ["crew.mercer"], ["crew.mercer"]),
            ("Rooke missing", {"crew.rooke": "missing"}, ["crew.mercer"], ["crew.mercer"]),
            ("Rooke left the ship", {"crew.rooke": None}, ["crew.mercer"], ["crew.mercer"]),
            ("Rooke is written as departed", {"crew.rooke": "departed"}, ["crew.mercer"], ["crew.mercer"]),
            ("Mercer dead", {"crew.mercer": "dead"}, ["crew.rooke"], ["crew.rooke"]),
            ("both gone", {"crew.mercer": "dead", "crew.rooke": None}, [], []),
        ):
            crew = {person: state for person, state in {**healthy, **status}.items() if state is not None}
            for action_id, expected in (("conceal_prize", conceal), ("bribe_from_chest", bribe)):
                with self.subTest(label=label, action_id=action_id):
                    self.assertEqual((expected, []), week3.derive_violation_witnesses(action_id, crew))
        for action_id, crew in (
            ("ordinary_attack", healthy),
            ([], healthy),
            ("conceal_prize", None),
            ("conceal_prize", {**healthy, "crew.harrow": "healthy"}),
            ("conceal_prize", {**healthy, "crew.rooke": []}),
        ):
            witnesses, diagnostics = week3.derive_violation_witnesses(action_id, crew)
            self.assertIsNone(witnesses)
            self.assertTrue(diagnostics)

    def test_a_breach_with_nobody_left_to_see_it_is_still_recorded(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        case = copy.deepcopy(fixture["cases"][1])
        case["before"]["crew_status"].update({"crew.mercer": "dead", "crew.rooke": "missing"})
        payload = case["submitted_inputs"][0]["payload"]
        payload["occurrence"]["witness_ids"] = payload["expected_fact"]["witness_ids"] = []
        payload["receipt_requests"] = payload["receipt_requests"][-1:]
        payload["expected_receipts"] = payload["expected_receipts"][-1:]
        after, events, diagnostics, fact = week3._resolve_integration_transaction(
            fixture["id"], case["before"], case["submitted_inputs"][0], week3._ProjectionBindingRegistry(), {}
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(["ArticleViolationRecorded"], [event["kind"] for event in events])
        self.assertEqual([], fact["witness_ids"])
        self.assertEqual(["captain.player"], [item["observer_id"] for item in after["observation_receipts_v2"]])

    def test_a_breach_rejects_other_witnesses_actors_subjects_and_missing_evidence(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        case = fixture["cases"][0]
        for label, field, value in (
            ("Mercer named beside Rooke", "witness_ids", ["crew.mercer", "crew.rooke"]),
            ("no witness", "witness_ids", []),
            ("another actor", "actor_id", "crew.shaw"),
            ("another subject", "subject_id", "crew.mercer"),
            ("no evidence", "evidence_ids", []),
        ):
            with self.subTest(label=label):
                submitted = copy.deepcopy(case["submitted_inputs"][0])
                submitted["payload"]["occurrence"][field] = value
                submitted["payload"]["expected_fact"][field] = value
                after, events, diagnostics, fact = week3._resolve_integration_transaction(
                    fixture["id"], case["before"], submitted, week3._ProjectionBindingRegistry(), {}
                )
                self.assertTrue(diagnostics[0].startswith("[ARTICLE_VIOLATION_INVALID]"), diagnostics)
                self.assertEqual(case["before"], after)
                self.assertEqual([], events)
                self.assertIsNone(fact)

    def test_nullable_restitution_union_is_consistent_through_receipt_derivation(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        payload = fixture["cases"][0]["submitted_inputs"][0]["payload"]
        occurrence = copy.deepcopy(payload["occurrence"])
        occurrence["restitution_demand"] = None
        fact, diagnostics = week3._normalize_article_violation(occurrence)
        self.assertEqual([], diagnostics)
        self.assertIsNone(fact["restitution_demand"])
        receipts, exposure, diagnostics = week3._derive_violation_receipts(
            fact, payload["receipt_requests"], payload["captain_id"]
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(len(payload["expected_receipts"]), len(receipts))
        self.assertTrue(exposure)

    def test_violation_watch_must_equal_bool_safe_authoritative_state_watch(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        case = fixture["cases"][0]
        for label, state_watch, occurrence_watch in (
            ("different Watch", 9, 5),
            ("Boolean state Watch", True, 1),
        ):
            with self.subTest(label=label):
                before = copy.deepcopy(case["before"])
                before["watch"] = state_watch
                submitted = copy.deepcopy(case["submitted_inputs"][0])
                submitted["payload"]["occurrence"]["watch"] = occurrence_watch
                submitted["payload"]["expected_fact"]["watch"] = occurrence_watch
                for receipt in submitted["payload"]["expected_receipts"]:
                    receipt["delivery_watch"] = occurrence_watch
                occurrences = {}
                after, events, diagnostics, projection = week3._resolve_integration_transaction(
                    fixture["id"],
                    before,
                    submitted,
                    week3._ProjectionBindingRegistry(),
                    occurrences,
                )
                self.assertEqual(before, after)
                self.assertEqual([], events)
                self.assertTrue(diagnostics)
                self.assertIsNone(projection)
                self.assertEqual({}, occurrences)

    def test_violation_rejects_boolean_numerics_and_malformed_fact_containers(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        payload = fixture["cases"][0]["submitted_inputs"][0]["payload"]
        occurrence = copy.deepcopy(payload["occurrence"])
        occurrence["restitution_demand"]["amount"] = False
        fact, diagnostics = week3._normalize_article_violation(occurrence)
        self.assertIsNone(fact)
        self.assertTrue(diagnostics)

        valid_fact, diagnostics = week3._normalize_article_violation(
            payload["occurrence"]
        )
        self.assertEqual([], diagnostics)
        for label, mutate in (
            ("Boolean Watch", lambda value: value.update({"watch": True})),
            ("null witnesses", lambda value: value.update({"witness_ids": None})),
            ("Boolean severity", lambda value: value.update({"severity": True})),
            ("array visibility", lambda value: value.update({"visibility_rule": []})),
        ):
            with self.subTest(label=label):
                malformed = copy.deepcopy(valid_fact)
                mutate(malformed)
                receipts, exposure, errors = week3._derive_violation_receipts(
                    malformed,
                    payload["receipt_requests"],
                    payload["captain_id"],
                )
                self.assertEqual([], receipts)
                self.assertFalse(exposure)
                self.assertTrue(errors)

    def test_private_receipt_rejects_unhashable_observer_without_traceback(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        payload = fixture["cases"][0]["submitted_inputs"][0]["payload"]
        occurrence = copy.deepcopy(payload["occurrence"])
        occurrence["visibility_rule"] = "private"
        fact, diagnostics = week3._normalize_article_violation(occurrence)
        self.assertEqual([], diagnostics)
        receipts, exposure, diagnostics = week3._derive_violation_receipts(
            fact,
            [{"receipt_id": "receipt.malformed", "observer_id": []}],
            payload["captain_id"],
        )
        self.assertEqual([], receipts)
        self.assertFalse(exposure)
        self.assertTrue(diagnostics)

    def test_violation_occurrence_replay_is_noop_and_rebinding_rejects(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        case = fixture["cases"][0]
        submitted_input = case["submitted_inputs"][0]
        projection_registry = week3._ProjectionBindingRegistry()
        occurrence_registry = {}
        first_after, first_events, first_errors, first_fact = week3._resolve_integration_transaction(
            fixture["id"],
            case["before"],
            submitted_input,
            projection_registry,
            occurrence_registry,
        )
        self.assertEqual([], first_errors)
        self.assertEqual(1, len(first_events))
        self.assertIsNotNone(first_fact)

        second_after, second_events, second_errors, second_fact = week3._resolve_integration_transaction(
            fixture["id"],
            first_after,
            submitted_input,
            projection_registry,
            occurrence_registry,
        )
        self.assertEqual([], second_errors)
        self.assertEqual([], second_events)
        self.assertEqual(first_after, second_after)
        self.assertEqual(first_fact, second_fact)

        rebound = copy.deepcopy(submitted_input)
        rebound["payload"]["occurrence"]["evidence_ids"].append("political_fact.011.prize_concealed.zz_rebound")
        rebound_after, rebound_events, rebound_errors, _fact = week3._resolve_integration_transaction(
            fixture["id"],
            first_after,
            rebound,
            projection_registry,
            occurrence_registry,
        )
        self.assertTrue(rebound_errors)
        self.assertTrue(rebound_errors[0].startswith("[ARTICLE_VIOLATION_ID_INVALID]"))
        self.assertEqual(first_after, rebound_after)
        self.assertEqual([], rebound_events)

    def test_rejected_violation_receipts_do_not_consume_occurrence_identity(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        case = fixture["cases"][0]
        rejected = copy.deepcopy(case["submitted_inputs"][0])
        rejected["payload"]["receipt_requests"][1]["observer_id"] = rejected[
            "payload"
        ]["receipt_requests"][0]["observer_id"]
        registry = week3._ProjectionBindingRegistry()
        occurrences = {}
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"], case["before"], rejected, registry, occurrences
        )
        self.assertEqual(case["before"], after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)
        self.assertEqual({}, occurrences)

        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"],
            case["before"],
            case["submitted_inputs"][0],
            registry,
            occurrences,
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(1, len(events))
        self.assertIsNotNone(projection)

    def test_threshold_command_and_enforcement_boundaries(self):
        self.assertTrue(week3._article_vote_passes("two_thirds_yes", 8, 12))
        self.assertFalse(week3._article_vote_passes("two_thirds_yes", 7, 12))
        self.assertTrue(week3._article_vote_passes("two_thirds_yes", 22, 33))
        self.assertFalse(week3._article_vote_passes("two_thirds_yes", 21, 33))
        self.assertTrue(week3._article_vote_passes("two_thirds_yes", 21, 31))
        self.assertFalse(week3._article_vote_passes("two_thirds_yes", 20, 31))
        self.assertTrue(week3._article_vote_passes("strict_challenger", 17, 32))
        self.assertFalse(week3._article_vote_passes("strict_challenger", 16, 32))
        self.assertFalse(week3._article_vote_passes("captain_decides", 32, 32))
        self.assertTrue(week3._article_vote_passes("strict_yes", 6, 10))
        self.assertFalse(week3._article_vote_passes("strict_yes", 5, 10))

        vote_before = self.load_fixture(self.FIXTURE_NAMES[3])["cases"][1]["before"]
        command_snapshot = vote_before["article_snapshots"]["article_snapshot.012.vote.002"]
        for concurrence, accepted in (("crew.quartermaster", True), (None, False)):
            before = {"watch": 7, "revision": 2, "event_sequence": 0, "rng_cursor": 4}
            after, events, facts, diagnostics = week3._evaluate_authored_action(
                command_snapshot,
                {
                    "action_id": "ordinary_attack",
                    "immediate_danger": False,
                    "eligible_officer_concurrence_id": concurrence,
                },
                before,
            )
            self.assertIs(accepted, not diagnostics)
            if not accepted:
                self.assertEqual(before, after)
                self.assertEqual([], events)
                self.assertEqual([], facts)

        for label, context, accepted in (
            ("danger at hand", {"immediate_danger": True, "eligible_officer_ids": ["crew.mercer"]}, True),
            ("nobody left to ask", {"immediate_danger": False, "eligible_officer_ids": []}, True),
            ("someone refused", {"immediate_danger": False, "eligible_officer_ids": ["crew.mercer"]}, False),
            ("agreement of an outsider", {"immediate_danger": False, "eligible_officer_ids": ["crew.mercer"], "eligible_officer_concurrence_id": "crew.shaw"}, False),
        ):
            with self.subTest(label=label):
                _after, _events, _facts, diagnostics = week3._evaluate_authored_action(
                    command_snapshot, {"action_id": "pursuit", **context}, {"watch": 7}
                )
                self.assertIs(accepted, not diagnostics)

        discipline_snapshot = copy.deepcopy(command_snapshot)
        discipline_hook = next(item for item in discipline_snapshot["resolved_hooks"] if item["hook_kind"] == "conduct.discipline_rule")
        discipline_hook["article_definition_id"] = (
            "article.discipline.measured_punishment.v1"
        )
        discipline_hook["payload"] = copy.deepcopy(
            self.definitions["article.discipline.measured_punishment.v1"]["hooks"][0]["payload"]
        )
        for source in discipline_snapshot["term_sources"]:
            if source["article_instance_id"] == discipline_hook["article_instance_id"]:
                source["article_definition_id"] = discipline_hook[
                    "article_definition_id"
                ]
        before = {"watch": 7, "revision": 2, "event_sequence": 9, "rng_cursor": 4}
        after, events, facts, diagnostics = week3._evaluate_authored_action(
            discipline_snapshot,
            {
                "action_id": "irreversible_punishment_without_quartermaster_concurrence",
                "actor_id": "captain.player",
                "subject_id": "crew.mercer",
            },
            before,
        )
        self.assertTrue(diagnostics)
        self.assertEqual(before, after)
        self.assertEqual([], events)
        self.assertEqual([], facts)
        for consenting, accepted in (("crew.mercer", True), ("crew.shaw", False)):
            _after, _events, facts, diagnostics = week3._evaluate_authored_action(
                discipline_snapshot,
                {"action_id": week3.PUNISHMENT_ACTION, "quartermaster_concurrence_id": consenting},
                before,
            )
            self.assertIs(accepted, not diagnostics)
            self.assertEqual([], facts)

    def test_all_integration_fixtures_replay_and_leases_are_nonretroactive(self):
        for name in self.FIXTURE_NAMES:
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
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        ledger_case, vote_case = fixture["cases"]
        self.assertEqual(
            BASELINE_DEFINITION_IDS,
            [item["article_definition_id"] for item in ledger_case["before"]["article_set"]["instances"]],
        )
        account_a = ledger_case["expected_after"]["economy_leases"]["ledger_account.012.a"]
        account_b = ledger_case["expected_after"]["economy_leases"]["ledger_account.012.b"]
        self.assertEqual(1, account_a["article_set_revision"])
        self.assertEqual(2, account_b["article_set_revision"])
        self.assertEqual(1000, account_a["projection"]["reserve_rule"]["basis_points"])
        self.assertEqual(2500, account_b["projection"]["reserve_rule"]["basis_points"])
        self.assertTrue(account_a["divided"])
        challenge = vote_case["expected_after"]["formal_vote_leases"]["challenge.012"]
        self.assertEqual(2, challenge["article_set_revision"])
        self.assertEqual("resolved", challenge["stage"])
        self.assertEqual("politics_projection.012.revision2", challenge["projection"]["id"])
        self.assertEqual("captain_retained", challenge["outcome"])
        self.assertEqual(3, vote_case["expected_after"]["article_set"]["revision"])
        self.assertEqual(
            "article.governance.entrenched.v1",
            vote_case["expected_after"]["article_set"]["instances"][2]["article_definition_id"],
        )

    def test_open_challenge_reads_its_lease_even_if_live_articles_differ(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        case = fixture["cases"][1]
        live = case["expected_after"]
        registry = week3._ProjectionBindingRegistry()
        state, _events, diagnostics, _projection = week3._resolve_integration_transaction(
            fixture["id"], case["before"], case["submitted_inputs"][0], registry, {}
        )
        self.assertEqual([], diagnostics)
        for key in ("article_set", "article_snapshots", "current_article_snapshot_id"):
            state[key] = copy.deepcopy(live[key])
        for input_id in ("defer_for_combat", "resume_challenge", "lock_and_resolve"):
            state, events, diagnostics, projection = week3._resolve_integration_transaction(
                fixture["id"], state, case_input(case, f"submitted_input.012.{input_id}"), registry, {}
            )
            with self.subTest(input_id=input_id):
                self.assertEqual([], diagnostics)
                self.assertEqual({"article_set_revision.012.vote.002"}, {event["revision_id"] for event in events})
                self.assertEqual("politics_projection.012.revision2", projection["id"])
        self.assertEqual(2, state["formal_vote_leases"]["challenge.012"]["article_set_revision"])

    def test_failed_amendment_also_gets_its_own_snapshot(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        case = fixture["cases"][0]
        amendment = copy.deepcopy(case_input(case, "submitted_input.012.pass_prize_amendment"))
        inner = amendment["payload"]["article_ballot_input"]
        before = copy.deepcopy(case["before"])
        before.update({"watch": 6, "surface": "port_crew_politics", "port_call_id": inner["payload"]["port_call_id"]})
        before = with_proposal(before, inner)
        for ballot in inner["payload"]["ballots"]:
            ballot["choice"] = "no"
        inner["payload"]["event_ids"] = inner["payload"]["event_ids"][:1]
        old = before["article_snapshots"][before["current_article_snapshot_id"]]
        new = amendment["payload"]["new_snapshot"]
        for key in ("ordered_article_instance_ids", "resolved_hooks", "term_sources"):
            new[key] = copy.deepcopy(old[key])
        after, events, diagnostics, _projection = week3._resolve_integration_transaction(
            fixture["id"], before, amendment, week3._ProjectionBindingRegistry(), {}, self.rules, self.definitions, self.matrix
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(["failed"], [event["outcome"] for event in events])
        self.assertEqual(new["snapshot_id"], after["current_article_snapshot_id"])
        self.assertEqual(2, after["article_set"]["revision"])
        self.assertEqual(before["article_set"]["instances"], after["article_set"]["instances"])

    def test_fixture_expected_projections_must_match_recomputed_ordered_bindings(self):
        source = self.load_fixture(self.FIXTURE_NAMES[3])
        mutations = (
            (
                "forged snapshot binding",
                lambda fixture: fixture["cases"][0]["expected_projections"][0].update(
                    {"article_snapshot_id": "article_snapshot.forged"}
                ),
            ),
            (
                "reversed projection order",
                lambda fixture: fixture["cases"][0]["expected_projections"].reverse(),
            ),
            (
                "open projection declaration",
                lambda fixture: fixture["cases"][0]["expected_projections"][0].update(
                    {"unexpected": "self_authored"}
                ),
            ),
        )
        for label, mutate in mutations:
            with self.subTest(label=label):
                fixture = copy.deepcopy(source)
                mutate(fixture)
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "forged_expected_projections.json"
                    path.write_text(json.dumps(fixture), encoding="utf-8")
                    diagnostics = verify_article_fixture(
                        path, self.rules, self.definitions, self.matrix
                    )
                self.assertTrue(
                    any(
                        item.startswith("[ARTICLE_FIXTURE_INVALID]")
                        and "projection" in item
                        for item in diagnostics
                    ),
                    diagnostics,
                )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(
                ROOT / "prototypes" / "articles",
                root / "prototypes" / "articles",
            )
            path = (
                root
                / "prototypes"
                / "articles"
                / "fixtures"
                / self.FIXTURE_NAMES[3]
            )
            fixture = json.loads(path.read_text(encoding="utf-8"))
            fixture["cases"][1]["expected_projections"][0]["projection_id"] = (
                "politics_projection.forged"
            )
            path.write_text(json.dumps(fixture), encoding="utf-8")
            diagnostics = verify_repository(root)
        semantic = [
            item
            for item in diagnostics
            if not item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]")
        ]
        self.assertTrue(
            any(
                item.startswith("[ARTICLE_FIXTURE_INVALID]")
                and "projection" in item
                for item in semantic
            ),
            diagnostics,
        )

    def test_prize_amendment_creates_revision_two_instead_of_selecting_future_state(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        ledger_case = fixture["cases"][0]
        snapshots = ledger_case["before"]["article_snapshots"]
        self.assertEqual(
            ["article_snapshot.012.ledger.001"], sorted(snapshots)
        )
        amendment = case_input(ledger_case, "submitted_input.012.pass_prize_amendment")["payload"]
        self.assertIn("new_snapshot", amendment)
        self.assertIn("article_ballot_input", amendment)
        self.assertEqual(
            "article_snapshot.012.ledger.002",
            amendment["new_snapshot"]["snapshot_id"],
        )

    def test_prize_amendment_reuses_canonical_ballot_and_binds_successor_snapshot(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        case = fixture["cases"][0]
        submitted_input = case_input(case, "submitted_input.012.pass_prize_amendment")
        inner = submitted_input["payload"]["article_ballot_input"]
        ready = copy.deepcopy(case["before"])
        ready.update({"watch": 6, "surface": "port_crew_politics", "port_call_id": inner["payload"]["port_call_id"]})
        ready = with_proposal(ready, inner)
        _after, _events, diagnostics, _projection = week3._resolve_integration_transaction(
            fixture["id"], ready, submitted_input, week3._ProjectionBindingRegistry(), {}, self.rules, self.definitions, self.matrix
        )
        self.assertEqual([], diagnostics)
        for label, mutate in (
            (
                "other Article set",
                lambda before, item: item["payload"]["new_snapshot"].update(
                    {"article_set_id": "article_set.unrelated"}
                ),
            ),
            (
                "foreign transaction",
                lambda before, item: item["payload"]["new_snapshot"].update(
                    {"source_transaction_id": "article_transaction.forged"}
                ),
            ),
            (
                "regressed Watch",
                lambda before, item: item["payload"]["new_snapshot"].update(
                    {"captured_watch": 0}
                ),
            ),
            (
                "ballot omitted",
                lambda before, item: item["payload"]["article_ballot_input"][
                    "payload"
                ].update({"ballots": []}),
            ),
            (
                "proposal not ready",
                lambda before, item: before["article_proposal"].update({"stage": "debated"}),
            ),
        ):
            with self.subTest(label=label):
                before = copy.deepcopy(ready)
                malformed = copy.deepcopy(submitted_input)
                mutate(before, malformed)
                after, events, diagnostics, projection = week3._resolve_integration_transaction(
                    fixture["id"],
                    before,
                    malformed,
                    week3._ProjectionBindingRegistry(),
                    {},
                    self.rules,
                    self.definitions,
                    self.matrix,
                )
                self.assertEqual(before, after)
                self.assertEqual([], events)
                self.assertIsNone(projection)
                self.assertTrue(diagnostics)

    def test_integration_replay_rejects_malformed_commands_and_boolean_state_purely(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        ledger_case, vote_case = fixture["cases"]

        malformed_command = copy.deepcopy(ledger_case["submitted_inputs"][0])
        malformed_command["command"] = []
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"],
            ledger_case["before"],
            malformed_command,
            week3._ProjectionBindingRegistry(),
            {},
        )
        self.assertEqual(ledger_case["before"], after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)

        malformed_revision_before = copy.deepcopy(ledger_case["before"])
        malformed_amendment = copy.deepcopy(case_input(ledger_case, "submitted_input.012.pass_prize_amendment"))
        malformed_amendment["payload"]["new_snapshot"][
            "article_set_revision"
        ] = "2"
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"],
            malformed_revision_before,
            malformed_amendment,
            week3._ProjectionBindingRegistry(),
            {},
            self.rules,
            self.definitions,
            self.matrix,
        )
        self.assertEqual(malformed_revision_before, after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)

        registry = week3._ProjectionBindingRegistry()
        activation = vote_case["submitted_inputs"][0]
        active, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"], vote_case["before"], activation, registry, {}
        )
        self.assertEqual([], diagnostics)
        self.assertEqual([activation["payload"]["event_id"]], [event["event_id"] for event in events])
        self.assertIsNotNone(projection)
        for field, value in (("event_sequence", True), ("event_sequence", week3.MAX_I64), ("watch", True)):
            with self.subTest(activation_field=field, value=value):
                malformed = copy.deepcopy(vote_case["before"])
                malformed[field] = value
                after, events, diagnostics, projection = week3._resolve_integration_transaction(
                    fixture["id"], malformed, activation, week3._ProjectionBindingRegistry(), {}
                )
                self.assertEqual(malformed, after)
                self.assertEqual([], events)
                self.assertIsNone(projection)
                self.assertTrue(diagnostics)
        defer_input = vote_case["submitted_inputs"][2]
        for field in ("event_sequence", "watch"):
            with self.subTest(field=field):
                malformed = copy.deepcopy(active)
                malformed[field] = True
                after, events, diagnostics, projection = week3._resolve_integration_transaction(
                    fixture["id"], malformed, defer_input, registry, {}
                )
                self.assertEqual(malformed, after)
                self.assertEqual([], events)
                self.assertIsNone(projection)
                self.assertTrue(diagnostics)

        malformed_challenge = copy.deepcopy(defer_input)
        malformed_challenge["payload"]["challenge_id"] = []
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"], active, malformed_challenge, registry, {}
        )
        self.assertEqual(active, after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)

    def test_malformed_consumer_containers_do_not_consume_replay_registries(self):
        violation_fixture = self.load_fixture(self.FIXTURE_NAMES[2])
        violation_case = violation_fixture["cases"][0]
        malformed_violation = copy.deepcopy(violation_case["before"])
        malformed_violation["article_violation_occurrences"] = {}
        occurrences = {}
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            violation_fixture["id"],
            malformed_violation,
            violation_case["submitted_inputs"][0],
            week3._ProjectionBindingRegistry(),
            occurrences,
        )
        self.assertEqual(malformed_violation, after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)
        self.assertEqual({}, occurrences)

        economy_fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        economy_case = economy_fixture["cases"][0]
        malformed_economy = copy.deepcopy(economy_case["before"])
        malformed_economy["economy_leases"] = []
        registry = week3._ProjectionBindingRegistry()
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            economy_fixture["id"],
            malformed_economy,
            economy_case["submitted_inputs"][0],
            registry,
            {},
        )
        self.assertEqual(malformed_economy, after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)
        self.assertEqual({}, registry._bindings)
        self.assertEqual({}, registry._contexts)

    def test_formal_challenge_activation_requires_roster(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        vote_case = fixture["cases"][1]
        activation = copy.deepcopy(vote_case["submitted_inputs"][0])
        roster = activation["payload"].pop("pre_lock_roster")
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"],
            vote_case["before"],
            activation,
            week3._ProjectionBindingRegistry(),
            {},
        )
        self.assertEqual(vote_case["before"], after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)

    def test_formal_activation_requires_pending_week_two_challenge_authority(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        case = fixture["cases"][1]
        activation = case["submitted_inputs"][0]
        pending = copy.deepcopy(case["before"])
        pending["challenge_stage"] = "challenge_pending"
        pending["challenge_id"] = activation["payload"]["context"]["challenge_id"]
        registry = week3._ProjectionBindingRegistry()
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"], pending, activation, registry, {}
        )
        self.assertEqual([], diagnostics)
        self.assertEqual(["ChallengeActivated"], [event["kind"] for event in events])
        self.assertEqual(pending["event_sequence"] + 1, events[0]["sequence"])
        self.assertEqual(events[0]["sequence"], after["event_sequence"])
        self.assertIsNotNone(projection)
        self.assertEqual("active", after["challenge_stage"])
        self.assertEqual(pending["challenge_id"], after["challenge_id"])

        for label, mutate in (
            ("missing pending stage", lambda value: value.update({"challenge_stage": None})),
            ("already active", lambda value: value.update({"challenge_stage": "active"})),
            ("foreign challenge", lambda value: value.update({"challenge_id": "challenge.foreign"})),
        ):
            with self.subTest(label=label):
                malformed = copy.deepcopy(pending)
                mutate(malformed)
                rejected_registry = week3._ProjectionBindingRegistry()
                after, events, diagnostics, projection = week3._resolve_integration_transaction(
                    fixture["id"], malformed, activation, rejected_registry, {}
                )
                self.assertEqual(malformed, after)
                self.assertEqual([], events)
                self.assertTrue(diagnostics)
                self.assertIsNone(projection)
                self.assertEqual({}, rejected_registry._bindings)
                self.assertEqual({}, rejected_registry._contexts)

    def test_formal_activation_rejects_preexisting_challenge_lease_before_registry_bind(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        case = fixture["cases"][1]
        activation = copy.deepcopy(case["submitted_inputs"][0])
        before = copy.deepcopy(case["before"])
        challenge_id = activation["payload"]["context"]["challenge_id"]
        before["formal_vote_leases"][challenge_id] = {
            "sentinel": "preexisting_lease"
        }
        registry = week3._ProjectionBindingRegistry()
        bindings_before = copy.deepcopy(registry._bindings)
        contexts_before = copy.deepcopy(registry._contexts)

        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"], before, activation, registry, {}
        )

        self.assertEqual(before, after)
        self.assertEqual([], events)
        self.assertTrue(
            any("formal-vote lease already exists" in item for item in diagnostics),
            diagnostics,
        )
        self.assertIsNone(projection)
        self.assertEqual(bindings_before, registry._bindings)
        self.assertEqual(contexts_before, registry._contexts)

    def test_deposition_sets_two_loss_state_and_fixture_declaration_is_verified(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        case = fixture["cases"][1]
        before = copy.deepcopy(case["before"])
        before["run_loss"] = False
        before["loss_reason"] = None
        registry = week3._ProjectionBindingRegistry()
        active, _events, diagnostics, _projection = week3._resolve_integration_transaction(
            fixture["id"], before, case["submitted_inputs"][0], registry, {}
        )
        self.assertEqual([], diagnostics)
        resolution = copy.deepcopy(case_input(case, "submitted_input.012.lock_and_resolve"))
        for ballot in resolution["payload"]["ballots"]:
            ballot["choice"] = "challenger"
        resolution["payload"]["challenger_weight"] = resolution["payload"][
            "eligible_weight"
        ]
        deposed, events, diagnostics, _projection = week3._resolve_integration_transaction(
            fixture["id"], active, resolution, registry, {}
        )
        self.assertEqual([], diagnostics)
        self.assertEqual("deposed_by_vote", events[-1]["outcome"])
        self.assertIs(True, deposed["run_loss"])
        self.assertEqual("deposed_by_vote", deposed["loss_reason"])

        mismatched_fixture = {
            "schema_version": 1,
            "rules_version": 1,
            "id": "fixture.article_integration.loss_mismatch",
            "purpose": "Reject a false non-loss declaration after deposition.",
            "cases": [
                {
                    "id": "case.article_integration.loss_mismatch",
                    "before": before,
                    "submitted_inputs": [case["submitted_inputs"][0], resolution],
                    "expected_events": events,
                    "expected_after": deposed,
                    "expected_projections": [],
                    "run_loss": False,
                    "loss_reason": None,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "loss_mismatch.json"
            path.write_text(json.dumps(mismatched_fixture), encoding="utf-8")
            diagnostics = verify_article_fixture(
                path, self.rules, self.definitions, self.matrix
            )
        self.assertTrue(
            any("loss declaration differs" in item for item in diagnostics), diagnostics
        )

    def test_fixture_verifier_rejects_unhashable_loss_declarations_without_traceback(self):
        source = self.load_fixture(self.FIXTURE_NAMES[0])
        for field in ("run_loss", "loss_reason"):
            with self.subTest(field=field):
                fixture = copy.deepcopy(source)
                fixture["cases"][0][field] = []
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "malformed_loss.json"
                    path.write_text(json.dumps(fixture), encoding="utf-8")
                    diagnostics = verify_article_fixture(
                        path, self.rules, self.definitions, self.matrix
                    )
                self.assertTrue(diagnostics)
                self.assertTrue(
                    any(item.startswith("[ARTICLE_FIXTURE_INVALID]") for item in diagnostics)
                )

    def test_fixture_verifier_rejects_unhashable_command_without_traceback(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[0])
        case = fixture["cases"][0]
        submitted = case["submitted_inputs"][0]
        submitted["command"] = []
        submitted["expected_acceptance"] = False
        submitted["expected_diagnostics"] = [
            "[ARTICLE_FIXTURE_INVALID] "
            "fixture=fixture.article_integration.009 "
            "transaction=submitted_input.009.project_economy "
            "detail=command discriminator invalid"
        ]
        submitted["expected_event_ids"] = []
        case["expected_events"] = []
        case["expected_after"] = copy.deepcopy(case["before"])
        case["expected_projections"] = []
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "malformed_command.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            diagnostics = verify_article_fixture(
                path, self.rules, self.definitions, self.matrix
            )
        self.assertTrue(diagnostics)
        self.assertTrue(
            any(item.startswith("[ARTICLE_FIXTURE_INVALID]") for item in diagnostics)
        )

    def test_fixture_verifier_rejects_unknown_command_self_authorization(self):
        source_path = FIXTURE_DIRECTORY / "004_ineligible_duplicate_ballot_rejected.json"
        source = json.loads(source_path.read_text(encoding="utf-8"))
        authored_diagnostic = (
            "[ARTICLE_ADOPTION_INPUT_INVALID] "
            "fixture=fixture.article_adoption.004 "
            "transaction=article_transaction.004 detail=unknown command"
        )
        for command in ("unknown_command", ""):
            with self.subTest(command=command):
                fixture = copy.deepcopy(source)
                submitted = fixture["cases"][0]["submitted_inputs"][0]
                submitted["command"] = command
                submitted["expected_diagnostics"] = [authored_diagnostic]
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "unknown_command.json"
                    path.write_text(json.dumps(fixture), encoding="utf-8")
                    diagnostics = verify_article_fixture(
                        path, self.rules, self.definitions, self.matrix
                    )
                self.assertTrue(diagnostics)
                self.assertTrue(
                    any(item.startswith("[ARTICLE_FIXTURE_INVALID]") for item in diagnostics)
                )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(
                ROOT / "prototypes" / "articles",
                root / "prototypes" / "articles",
            )
            path = root / "prototypes" / "articles" / "fixtures" / source_path.name
            fixture = json.loads(path.read_text(encoding="utf-8"))
            submitted = fixture["cases"][0]["submitted_inputs"][0]
            submitted["command"] = "unknown_command"
            submitted["expected_diagnostics"] = [authored_diagnostic]
            path.write_text(json.dumps(fixture), encoding="utf-8")
            diagnostics = verify_repository(root)
        semantic = [
            item
            for item in diagnostics
            if not item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]")
        ]
        self.assertTrue(
            any(item.startswith("[ARTICLE_FIXTURE_INVALID]") for item in semantic),
            diagnostics,
        )

    def test_fixture_root_requires_exact_versions_identity_and_purpose(self):
        source = self.load_fixture(self.FIXTURE_NAMES[0])
        for field, value in (
            ("schema_version", True),
            ("rules_version", True),
            ("id", []),
            ("id", ""),
            ("purpose", []),
        ):
            with self.subTest(field=field, value=value):
                fixture = copy.deepcopy(source)
                fixture[field] = value
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "malformed_root.json"
                    path.write_text(json.dumps(fixture), encoding="utf-8")
                    diagnostics = verify_article_fixture(
                        path, self.rules, self.definitions, self.matrix
                    )
                self.assertTrue(diagnostics)
                self.assertTrue(
                    any(item.startswith("[ARTICLE_FIXTURE_INVALID]") for item in diagnostics)
                )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(
                ROOT / "prototypes" / "articles",
                root / "prototypes" / "articles",
            )
            path = root / "prototypes" / "articles" / "fixtures" / self.FIXTURE_NAMES[0]
            fixture = json.loads(path.read_text(encoding="utf-8"))
            fixture["schema_version"] = True
            path.write_text(json.dumps(fixture), encoding="utf-8")
            diagnostics = verify_repository(root)
        semantic = [
            item
            for item in diagnostics
            if not item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]")
        ]
        self.assertTrue(
            any(item.startswith("[ARTICLE_FIXTURE_INVALID]") for item in semantic),
            diagnostics,
        )

    def test_formal_challenge_lease_derives_ballot_totals_and_is_immutable(self):
        fixture = self.load_fixture(self.FIXTURE_NAMES[3])
        vote_case = fixture["cases"][1]
        activation = copy.deepcopy(vote_case["submitted_inputs"][0])
        roster = copy.deepcopy(activation["payload"]["pre_lock_roster"])
        activation["payload"]["pre_lock_roster"] = copy.deepcopy(roster)
        registry = week3._ProjectionBindingRegistry()
        active, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"],
            vote_case["before"],
            activation,
            registry,
            {},
        )
        self.assertEqual([], diagnostics)
        lease = active["formal_vote_leases"][activation["payload"]["context"]["challenge_id"]]
        self.assertEqual(
            {
                "article_snapshot_id",
                "article_set_revision",
                "context",
                "projection",
                "pre_lock_roster",
                "eligible_weight",
                "stage",
                "outcome",
            },
            set(lease),
        )
        self.assertEqual(activation["payload"]["context"], lease["context"])
        self.assertEqual(roster, lease["pre_lock_roster"])
        self.assertEqual(roster["eligible_weight"], lease["eligible_weight"])
        ballots = case_input(vote_case, "submitted_input.012.lock_and_resolve")["payload"]["ballots"]
        self.assertEqual(roster["membership_proof"], [item["voter_id"] for item in ballots])
        self.assertEqual(
            {"cohort.deckhands", "cohort.gunners", "cohort.artisans"},
            {
                item["voter_id"]
                for item in ballots
                if item["voter_id"].startswith("cohort.")
            },
        )
        self.assertTrue(all("weight" not in item for item in ballots))

        locked_bindings = copy.deepcopy(registry._bindings)
        locked_contexts = copy.deepcopy(registry._contexts)
        lease_mutations = (
            (
                "leased roster Article authority",
                lambda item: item["formal_vote_leases"]["challenge.012"][
                    "pre_lock_roster"
                ].__setitem__(
                    "article_terms_snapshot_id", "politics_projection.foreign"
                ),
            ),
            (
                "leased roster identity",
                lambda item: item["formal_vote_leases"]["challenge.012"][
                    "pre_lock_roster"
                ].__setitem__("id", "challenge.012"),
            ),
            (
                "leased projection identity",
                lambda item: item["formal_vote_leases"]["challenge.012"][
                    "projection"
                ].__setitem__("id", "politics_projection.foreign"),
            ),
            (
                "leased context identity",
                lambda item: item["formal_vote_leases"]["challenge.012"][
                    "context"
                ].__setitem__("legacy_projection_id", "politics_projection.foreign"),
            ),
            (
                "leased boundary occurrence",
                lambda item: item["formal_vote_leases"]["challenge.012"][
                    "context"
                ].__setitem__("boundary_occurrence_id", "occurrence.forged"),
            ),
            (
                "leased context shape",
                lambda item: item["formal_vote_leases"]["challenge.012"][
                    "context"
                ].__setitem__("unexpected", True),
            ),
            (
                "leased snapshot identity",
                lambda item: item["formal_vote_leases"]["challenge.012"].__setitem__(
                    "article_snapshot_id", "article_snapshot.foreign"
                ),
            ),
            (
                "leased extra field",
                lambda item: item["formal_vote_leases"]["challenge.012"].__setitem__(
                    "unexpected", True
                ),
            ),
        )
        defer_input = vote_case["submitted_inputs"][2]
        for label, mutate in lease_mutations:
            with self.subTest(transition="defer", label=label):
                malformed_active = copy.deepcopy(active)
                mutate(malformed_active)
                after, events, errors, projected = week3._resolve_integration_transaction(
                    fixture["id"], malformed_active, defer_input, registry, {}
                )
                self.assertEqual(malformed_active, after)
                self.assertEqual([], events)
                self.assertIsNone(projected)
                self.assertTrue(errors)
                self.assertEqual(locked_bindings, registry._bindings)
                self.assertEqual(locked_contexts, registry._contexts)

        deferred, events, errors, projected = week3._resolve_integration_transaction(
            fixture["id"], active, defer_input, registry, {}
        )
        self.assertEqual([], errors)
        self.assertTrue(events)
        self.assertEqual(lease["projection"], projected)
        resume_input = vote_case["submitted_inputs"][3]
        for label, mutate in lease_mutations:
            with self.subTest(transition="resume", label=label):
                malformed_deferred = copy.deepcopy(deferred)
                mutate(malformed_deferred)
                after, events, errors, projected = week3._resolve_integration_transaction(
                    fixture["id"], malformed_deferred, resume_input, registry, {}
                )
                self.assertEqual(malformed_deferred, after)
                self.assertEqual([], events)
                self.assertIsNone(projected)
                self.assertTrue(errors)
                self.assertEqual(locked_bindings, registry._bindings)
                self.assertEqual(locked_contexts, registry._contexts)

        resolution_input = case_input(vote_case, "submitted_input.012.lock_and_resolve")
        for label, mutate in lease_mutations:
            with self.subTest(label=label):
                malformed_active = copy.deepcopy(active)
                mutate(malformed_active)
                after, events, errors, projected = week3._resolve_integration_transaction(
                    fixture["id"],
                    malformed_active,
                    resolution_input,
                    registry,
                    {},
                )
                self.assertEqual(malformed_active, after)
                self.assertEqual([], events)
                self.assertIsNone(projected)
                self.assertTrue(errors)
                self.assertEqual(locked_bindings, registry._bindings)
                self.assertEqual(locked_contexts, registry._contexts)

        for label, value in (
            ("foreign Article authority", "politics_projection.foreign"),
            ("empty Article authority", ""),
            ("malformed electorate ID", []),
            ("projection/electorate ID collision", "politics_projection.012.revision2"),
            ("challenge/electorate ID collision", "challenge.012"),
        ):
            with self.subTest(label=label):
                malformed = copy.deepcopy(activation)
                if "electorate ID" in label:
                    malformed["payload"]["pre_lock_roster"]["id"] = value
                else:
                    malformed["payload"]["pre_lock_roster"][
                        "article_terms_snapshot_id"
                    ] = value
                after, events, errors, projection = week3._resolve_integration_transaction(
                    fixture["id"],
                    vote_case["before"],
                    malformed,
                    week3._ProjectionBindingRegistry(),
                    {},
                )
                self.assertEqual(vote_case["before"], after)
                self.assertEqual([], events)
                self.assertIsNone(projection)
                self.assertTrue(errors)

        resolution = copy.deepcopy(case_input(vote_case, "submitted_input.012.lock_and_resolve"))
        resolution["payload"]["eligible_weight"] += 1
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"],
            active,
            resolution,
            registry,
            {},
        )
        self.assertEqual(active, after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)

        malformed_ballot = copy.deepcopy(case_input(vote_case, "submitted_input.012.lock_and_resolve"))
        malformed_ballot["payload"]["ballots"][0]["choice"] = []
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"],
            active,
            malformed_ballot,
            registry,
            {},
        )
        self.assertEqual(active, after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        self.assertTrue(diagnostics)


class ArticleRepositoryValidationTests(unittest.TestCase):
    def populate_rules(self, root):
        destination = root / "prototypes" / "articles" / "article-rules.json"
        destination.parent.mkdir(parents=True)
        shutil.copyfile(RULES_PATH, destination)

    def populate_articles(self, root):
        shutil.copytree(
            ROOT / "prototypes" / "articles",
            root / "prototypes" / "articles",
        )

    def test_missing_later_documents_do_not_suppress_available_semantic_diagnostics(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_articles(root)
            path = root / "prototypes" / "articles" / "fixtures" / "009_economy_terms_projection.json"
            fixture = json.loads(path.read_text(encoding="utf-8"))
            fixture["cases"][0]["expected_after"]["watch"] = 99
            path.write_text(json.dumps(fixture), encoding="utf-8")
            errors = verify_repository(root)

        self.assertEqual(
            3,
            sum(item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]") for item in errors),
        )
        self.assertTrue(any(item.startswith("[ARTICLE_FIXTURE_INVALID]") for item in errors))

    def test_available_malformed_matrix_is_validated_alongside_missing_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_articles(root)
            matrix_path = (
                root / "prototypes" / "articles" / "conflict-matrix.json"
            )
            matrix_path.write_text("[]\n", encoding="utf-8")
            errors = verify_repository(root)

        self.assertEqual(
            3,
            sum(
                item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]")
                for item in errors
            ),
        )
        self.assertTrue(
            any(item.startswith("[ARTICLE_MATRIX_INVALID]") for item in errors),
            errors,
        )

    def test_repository_always_rejects_an_extra_duplicate_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_articles(root)
            fixture_directory = root / "prototypes" / "articles" / "fixtures"
            shutil.copyfile(
                fixture_directory / "009_economy_terms_projection.json",
                fixture_directory / "016_duplicate_economy_terms_projection.json",
            )
            errors = verify_repository(root)

        self.assertTrue(
            any(item.startswith("[ARTICLE_REPOSITORY_COUNT_INVALID]") for item in errors),
            errors,
        )

    def test_repository_requires_unique_nonempty_fixture_root_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_articles(root)
            fixture_directory = root / "prototypes" / "articles" / "fixtures"
            duplicate_path = fixture_directory / "010_politics_terms_projection.json"
            fixture = json.loads(duplicate_path.read_text(encoding="utf-8"))
            fixture["id"] = "fixture.article_integration.009"
            duplicate_path.write_text(json.dumps(fixture), encoding="utf-8")
            errors = verify_repository(root)

        self.assertIn(
            "[ARTICLE_REPOSITORY_COUNT_INVALID] fixture=repository "
            "transaction=fixtures "
            "detail=duplicate_fixture_id=fixture.article_integration.009",
            errors,
        )
        self.assertTrue(
            any(
                item.startswith("[ARTICLE_REPOSITORY_COUNT_INVALID]")
                and "15_unique_fixture_ids" in item
                for item in errors
            ),
            errors,
        )

    def test_repository_rejects_one_snapshot_id_for_two_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_articles(root)
            path = root / "prototypes" / "articles" / "fixtures" / "010_politics_terms_projection.json"
            text = path.read_text(encoding="utf-8").replace("article_snapshot.010.001", "article_snapshot.009.001")
            path.write_text(text, encoding="utf-8")
            errors = verify_repository(root)
        self.assertTrue(
            any("snapshot_id=article_snapshot.009.001 has two contents" in item for item in errors), errors
        )

    def test_repository_checks_the_foundation_economy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.populate_articles(root)
            economy = json.loads(ECONOMY_PATH.read_text(encoding="utf-8"))
            economy["share_blocks"]["claimants"][3]["blocks"] = 4
            path = root / "prototypes" / "foundation" / "economy.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(economy), encoding="utf-8")
            errors = verify_repository(root)
        self.assertTrue(any(item.startswith("[ARTICLE_ECONOMY_MISMATCH]") for item in errors), errors)

    def test_malformed_vote_rules_or_leanings_return_diagnostics_without_traceback(self):
        for name, mutate in (
            ("article-rules.json", lambda item: item.update({"ballot_derivation": None})),
            ("article-rules.json", lambda item: item["ballot_derivation"].pop("position_sign")),
            ("article-definitions.json", lambda item: item["definitions"][1].update({"voter_leanings": {}})),
            ("article-definitions.json", lambda item: item["definitions"][0].update({"voter_leanings": None})),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.populate_articles(root)
                path = root / "prototypes" / "articles" / name
                data = json.loads(path.read_text(encoding="utf-8"))
                mutate(data)
                path.write_text(json.dumps(data), encoding="utf-8")
                errors = verify_repository(root)
                self.assertTrue(any("ballots cannot be derived" in item for item in errors), errors)

    def test_malformed_input_returns_diagnostics_from_every_place_that_reads_it(self):
        """Contract 11: a wrong type, a missing field or an unknown category is an error and never a crash."""

        def snapshot(fixture):
            return next(iter(fixture["cases"][0]["before"]["article_snapshots"].values()))

        def crew_case(fixture, mutate):
            for state in (fixture["cases"][1]["before"], fixture["cases"][1]["expected_after"]):
                mutate(state)

        economy, politics = "fixtures/009_economy_terms_projection.json", "fixtures/010_politics_terms_projection.json"
        crew = "fixtures/014_crew_proposal_against_the_captain.json"
        for label, name, mutate in (
            ("catalog vocabulary", "article-rules.json", lambda item: item.update({"hooks": None})),
            ("term source instance is a list", economy, lambda item: snapshot(item)["term_sources"][9].update({"article_instance_id": [[]]})),
            ("term sources are no array", economy, lambda item: snapshot(item).update({"term_sources": 5})),
            ("projection namespace is a list", economy, lambda item: item["cases"][0]["expected_projections"][1].update({"namespace": []})),
            ("resolved hooks are null", politics, lambda item: snapshot(item).update({"resolved_hooks": None})),
            ("no challenge stage", crew, lambda item: crew_case(item, lambda state: state.pop("challenge_stage"))),
            ("no proposal field", crew, lambda item: item["cases"][1]["before"].pop("article_proposal")),
            ("no blocker stages", "article-rules.json", lambda item: item.pop("blocker_stages")),
            ("blocker stages are null", "article-rules.json", lambda item: item.update({"blocker_stages": None})),
            ("unknown category", "article-definitions.json", lambda item: item["definitions"][1].update({"category": "prize_and_common_stocks"})),
            ("category is a list", "article-definitions.json", lambda item: item["definitions"][10].update({"category": [{}]})),
            ("no lineage", "article-definitions.json", lambda item: item["definitions"][1].pop("lineage_id")),
            ("hook of a set is no object", "article-definitions.json", lambda item: item["definitions"][5].update({"hooks": [5]})),
            ("no trust threshold", "article-rules.json", lambda item: item["officer_concurrence"].pop("agrees_when_trust_at_least")),
            ("officer is a list", "article-rules.json", lambda item: item["officer_concurrence"]["eligible_officers"].__setitem__(2, [{}])),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.populate_articles(root)
                path = root / "prototypes" / "articles" / name
                data = json.loads(path.read_text(encoding="utf-8"))
                mutate(data)
                path.write_text(json.dumps(data), encoding="utf-8")
                errors = [item for item in verify_repository(root) if not item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]")]
                self.assertTrue(errors)
                self.assertTrue(all(re.match(r"\[[A-Z_]+\] fixture=", item) for item in errors), errors)

    def test_repository_checks_every_tagged_content_option(self):
        plain = {"id": "leave_him", "requires": [], "effects": []}
        tagged = {"id": "maroon_him", "requires": [], "effects": [], "article_action": week3.PUNISHMENT_ACTION}
        for label, options, accepted in (
            ("tag beside an open option", [plain, tagged], True),
            ("unknown action", [plain, {**tagged, "article_action": "conceal_prize"}], False),
            ("malformed action", [plain, {**tagged, "article_action": []}], False),
            ("only the tagged option is open", [{**plain, "requires": [{"state": "ship.crew"}]}, tagged], False),
            ("the open option can be hidden", [{**plain, "needs_role": "other"}, tagged], False),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                content = Path(directory) / "events_test.json"
                content.write_text(json.dumps({"events": [{"id": "event.test", "options": options}]}), encoding="utf-8")
                (Path(directory) / "half_written.json").write_text("{", encoding="utf-8")
                errors = week3.verify_content_option_tags(Path(directory))
                self.assertIs(accepted, not errors, errors)
                self.assertTrue(all(item.startswith("[ARTICLE_ACTION_INVALID]") for item in errors))
        for section, accepted in (("events", True), ("crew_scenes", True), ("contacts", False), ("petitions", False)):
            with self.subTest(section=section), tempfile.TemporaryDirectory() as directory:
                content = Path(directory) / "content_test.json"
                content.write_text(json.dumps({section: [{"id": "owner.test", "options": [plain, tagged]}]}), encoding="utf-8")
                errors = week3.verify_content_option_tags(Path(directory))
                self.assertIs(accepted, not errors, errors)

    def test_no_contact_order_starts_a_chase_or_a_fight_past_the_council(self):
        voyage = json.loads((ROOT / "prototypes" / "foundation" / "voyage.json").read_text(encoding="utf-8"))
        self.assertEqual([], week3.verify_contact_orders(voyage))
        orders = {item["id"]: index for index, item in enumerate(voyage["contact_flow"]["orders"])}
        for label, mutate in (
            ("shadowing turns into a chase", lambda flow: flow["orders"][orders["shadow"]].update({"quarry": "The chase starts at position 0."})),
            ("signalling a wary ship opens a fight", lambda flow: flow["orders"][orders["signal"]].update({"wary": "Full combat from her start range."})),
            ("a false flag no longer starts a chase", lambda flow: flow["orders"][orders["signal"]].update({"quarry": "She answers and the contact ends."})),
            ("a new order", lambda flow: flow["orders"].append({"id": "board", "quarry": "Closed.", "wary": "Closed.", "hunter": "Closed."})),
            ("a new stance", lambda flow: flow["stances"].append({"id": "asleep"})),
            ("an order without a result", lambda flow: flow["orders"][0].pop("wary")),
            ("no orders", lambda flow: flow.pop("orders")),
            ("order identity is a list", lambda flow: flow["orders"][5].update({"id": []})),
        ):
            with self.subTest(label=label):
                broken = copy.deepcopy(voyage)
                mutate(broken["contact_flow"])
                errors = week3.verify_contact_orders(broken)
                self.assertTrue(errors)
                self.assertTrue(all(item.startswith("[ARTICLE_ACTION_INVALID]") for item in errors))

    def write_neighbours(self, root):
        """A minimal set of neighbouring files that carry out every contract rule."""
        fact = {"op": "fact", "id": week3.BRIBE_FACT, "visibility": "witnesses_only"}
        paid = {"op": "resource", "target": "company.cash", "delta": -6}
        foundation = root / "prototypes" / "foundation"
        (foundation / "content").mkdir(parents=True)
        (root / "tools").mkdir()
        (root / "docs" / "foundation").mkdir(parents=True)
        kinds = ", ".join(f"`{kind}`" for kind in week3.ARTICLE_EVENT_EXTRA_FIELDS)
        (root / "docs" / "foundation" / "07-teknik-temel.md").write_text(
            "| Port | `PortAccountPending` | `SellCargo`, `TakeLoan`, `PayDebt`; `ChooseDivisionStance`, or `FinishPortSales` |\n"
            "| | `PortActionPending` | the captain's port commands, `CommitFinalVoyage` |\n"
            "- **Liman komutları:** `RepairShip`, `AbandonPrize`, `DepartPort`. `SellCargo` and `ChooseDivisionStance` are not in this list.\n"
            f"| Maddeler | {kinds} |\n| `ProposeArticle` | `replaced_article_instance_id?` |\n| `ChooseContactOrder` | `payer?` |\n"
            "| `FinishPortSales` | A | none | M2 |\n",
            encoding="utf-8",
        )
        (foundation / "content" / "SCHEMA.md").write_text("| `article_action` |", encoding="utf-8")
        (root / "tools" / "verify_foundation.py").write_text("OPTIONAL = ['article_action']", encoding="utf-8")
        files = {
            "pressure.json": {"sinks": [
                {"id": "bribe_official", "side_effects": [f"{week3.BRIBE_FACT} when paid from company.cash"]},
                {"id": "silence_witness", "side_effects": []},
            ]},
            "voyage.json": {
                "contact_flow": {
                    "orders": [{"id": "buy_off", "hunter": f"The contact ends. Paid from company.cash it writes {week3.BRIBE_FACT}."}],
                    "always_legal_order": {"quarry": "avoid", "wary": "avoid", "hunter": "engage"},
                },
                "port": {
                    "order": ["Sell cargo and prizes", "Outfitting hold and division stance", "Guaranteed crew scene", "Crew Article proposal", "Captain actions in any order"],
                    "actions": [{"id": "port_action.propose_article", "limit": "one_resolved_ballot_per_port_call"}],
                },
            },
            "economy.json": {"ledger_extension": {
                "payment_order": "Fees, then matured debts, then injury claims.",
                "guards": ["conceal is legal only in an account in which at least one sale or wage is booked.", "conceal emits one fact."],
            }, "share_blocks": {
                "minimum_pool": "current_total_blocks",
                "account_rule": "One account is open. The first prize, cargo or wage opens the account and locks the snapshot. Every prize, cargo and wage goes into it. Unsold cargo opens the next one. Equipment opens none until it is sold. Event money opens none.",
                "dead_or_departed_named_crew": "The claimant is left out of the next account that opens.",
                "incapacitated_named_crew": "A person who is off duty keeps the share in every account.",
            }},
            "run.json": {"settlement": {"steps": [{"id": "divide", "text": f"Make the last division. An account that is already open {week3.OPEN_ACCOUNT_RULE}."}]}},
            "recovery.json": {"states": [{"id": "recovery.arrested", "exits": [{"id": "pay_the_magistrate", "effects": [paid, fact]}]}]},
            "politics.json": {
                "vote": {"named_ineligible": ["dead", "incapacitated"]},
                "facts": [
                    {"id": week3.BRIBE_FACT, "visibility": "witnesses_only"},
                    {"id": "fact.backed_a_smaller_share", "pillars": {"fairness": 1}},
                    {"id": "fact.backed_a_larger_share", "pillars": {"fairness": -2}},
                ],
                "grievances": [{"id": "back_an_amendment", "kept_by_event": {"event": "ArticleBallotResolved", "captain_position": "support"}}],
            },
            "content/events_test.json": {"events": [{"id": "event.test", "options": [
                {"id": "pay", "effects": [paid, fact]},
                {"id": "leave", "effects": []},
                {"id": "maroon_him", "effects": [], week3.CONTENT_OPTION_TAG["field"]: week3.PUNISHMENT_ACTION},
            ]}]},
        }
        for name, value in files.items():
            (foundation / name).write_text(json.dumps(value), encoding="utf-8")
        (root / "prototypes" / "articles").mkdir()
        (root / "prototypes" / "articles" / "article-rules.json").write_text(json.dumps(minimal_rules()), encoding="utf-8")
        return foundation

    def test_neighbour_files_must_carry_out_the_contract(self):
        def lose_fairness(effects):
            effects.append({"op": "pillar", "pillar": "fairness", "delta": -1})

        def account_rule(item, old, new):
            rule = item["share_blocks"]["account_rule"]
            self.assertIn(old, rule)
            item["share_blocks"]["account_rule"] = rule.replace(old, new, 1)

        exit_effects = lambda item: item["states"][0]["exits"][0]["effects"]
        option_effects = lambda item: item["events"][0]["options"][0]["effects"]
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual([], week3.verify_neighbour_files(Path(directory)))
            self.write_neighbours(Path(directory))
            self.assertEqual([], week3.verify_neighbour_files(Path(directory)))
        for name, mutate in (
            ("pressure.json", lambda item: item["sinks"][0].update({"side_effects": []})),
            ("pressure.json", lambda item: item["sinks"][1].update({"side_effects": [week3.BRIBE_FACT]})),
            ("voyage.json", lambda item: item["contact_flow"]["orders"][0].update({"hunter": "The contact ends without a fact."})),
            ("voyage.json", lambda item: item["port"]["order"].pop(3)),
            ("voyage.json", lambda item: item["port"]["order"].pop(0)),
            ("voyage.json", lambda item: item["port"]["order"].insert(4, item["port"]["order"].pop(1))),
            ("voyage.json", lambda item: item["port"]["order"].reverse()),
            ("voyage.json", lambda item: item.pop("port")),
            ("voyage.json", lambda item: item["contact_flow"].update({"always_legal_order": "engage"})),
            ("voyage.json", lambda item: item["contact_flow"]["always_legal_order"].update({"quarry": "engage"})),
            ("voyage.json", lambda item: item["port"]["actions"][0].update({"limit": "once_per_port_call"})),
            ("economy.json", lambda item: item["share_blocks"].update({"minimum_pool": 37})),
            ("economy.json", lambda item: item["share_blocks"].update({"dead_or_departed_named_crew": "The claimant is removed at the next snapshot."})),
            ("economy.json", lambda item: item["share_blocks"].pop("incapacitated_named_crew")),
            ("economy.json", lambda item: item["share_blocks"].pop("account_rule")),
            ("economy.json", lambda item: account_rule(item, "first prize, cargo or wage", "first prize")),
            ("economy.json", lambda item: account_rule(item, "first prize, cargo or wage", "first prize or cargo")),       # the next sentence still names the wage
            ("economy.json", lambda item: account_rule(item, "opens the account and locks the snapshot", "opens the account")),
            ("economy.json", lambda item: account_rule(item, "Equipment opens none until it is sold. ", "")),
            ("economy.json", lambda item: account_rule(item, "Unsold cargo", "Cargo")),
            ("economy.json", lambda item: item["ledger_extension"]["guards"].pop(0)),
            ("economy.json", lambda item: item["ledger_extension"]["guards"].__setitem__(0, "conceal is legal only in an account that contains a completed liquidation.")),
            ("economy.json", lambda item: item.pop("ledger_extension")),
            ("economy.json", lambda item: item["ledger_extension"].update({"payment_order": "Fees, then injury claims, then matured debts."})),
            ("run.json", lambda item: item["settlement"]["steps"][0].update({"text": "Make the last division under the current Articles snapshot."})),
            ("run.json", lambda item: item["settlement"]["steps"].clear()),
            ("recovery.json", lambda item: exit_effects(item).pop(1)),
            ("recovery.json", lambda item: exit_effects(item)[1].update({"visibility": "public"})),
            ("recovery.json", lambda item: lose_fairness(exit_effects(item))),
            ("politics.json", lambda item: item["facts"][0].update({"visibility": "public"})),
            ("politics.json", lambda item: item["facts"].pop()),
            ("politics.json", lambda item: item["facts"][2]["pillars"].update({"fairness": -1})),
            ("politics.json", lambda item: item["facts"][1]["pillars"].update({"courage": 1})),
            ("politics.json", lambda item: item["vote"].update({"named_ineligible": ["dead"]})),
            ("politics.json", lambda item: item["vote"].update({"named_ineligible": ["dead", "incapacitated", "healthy"]})),
            ("politics.json", lambda item: item.pop("vote")),
            ("politics.json", lambda item: item["grievances"][0].update({"kept_by_action": "port_action.propose_article"})),
            ("politics.json", lambda item: item["grievances"][0]["kept_by_event"].pop("captain_position")),
            ("content/events_test.json", lambda item: option_effects(item)[1].update({"visibility": "public"})),
            ("content/events_test.json", lambda item: option_effects(item).pop(0)),
            ("content/events_test.json", lambda item: lose_fairness(option_effects(item))),
            ("content", lambda item: item["events"][0]["options"].pop(2)),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                path = self.write_neighbours(Path(directory)) / name
                path = path / "events_test.json" if path.is_dir() else path
                value = json.loads(path.read_text(encoding="utf-8"))
                mutate(value)
                path.write_text(json.dumps(value), encoding="utf-8")
                errors = week3.verify_neighbour_files(Path(directory))
                self.assertEqual(1, len(errors), errors)
                self.assertIn(f"fixture={Path(name).name} transaction=neighbour", errors[0])
        for name in ("prototypes/foundation/content/SCHEMA.md", "tools/verify_foundation.py"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                self.write_neighbours(Path(directory))
                (Path(directory) / name).write_text("", encoding="utf-8")
                self.assertEqual(1, len(week3.verify_neighbour_files(Path(directory))))
        for label, old, new in (
            ("event the game never lists", "`ArticleProposalWithdrawn`, ", ""),
            ("replaced Article nobody names", "`replaced_article_instance_id?`", ""),
            ("replaced Article an amendment must name too", "`replaced_article_instance_id?`", "`replaced_article_instance_id`"),
            ("bribe nobody pays", "`payer?`", ""),
            ("payer every order must name", "`payer?`", "`payer`"),
            ("command without a rule", "| `ChooseContactOrder`", "| `InvokeArticle` |\n| `ChooseContactOrder`"),
            ("no state that sells and divides first", "| Port | `PortAccountPending` |", "| Port | `SomethingElsePending` |"),
            ("sale after the crew proposal", "`SellCargo`, ", ""),
            ("division after the crew proposal", "`ChooseDivisionStance`, or ", ""),
            ("nothing ends the sale when no account can be divided", ", or `FinishPortSales` |", " |"),
            ("division allowed in both states", "commands, `CommitFinalVoyage`", "commands, `ChooseDivisionStance`, `CommitFinalVoyage`"),
            ("command missing from the command table", "| `FinishPortSales` | A | none | M2 |\n", ""),
            ("no list of the port commands", "- **Liman komutları:**", "- Liman komutları:"),
            ("sale listed again among the port commands", "komutları:** `RepairShip`,", "komutları:** `SellCargo`, `RepairShip`,"),
            ("division listed again among the port commands", "`AbandonPrize`, `DepartPort`.", "`AbandonPrize`, `ChooseDivisionStance`, `DepartPort`."),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as directory:
                self.write_neighbours(Path(directory))
                path = Path(directory) / "docs" / "foundation" / "07-teknik-temel.md"
                text = path.read_text(encoding="utf-8")
                self.assertIn(old, text)
                path.write_text(text.replace(old, new), encoding="utf-8")
                errors = week3.verify_neighbour_files(Path(directory))
                self.assertEqual(1, len(errors), errors)
                self.assertIn("fixture=07-teknik-temel.md transaction=neighbour", errors[0])

    def test_published_package_has_no_semantic_diagnostic(self):
        self.assertEqual(
            [],
            [item for item in verify_repository(ROOT) if not item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]")],
        )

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
        expected.append(
            "[ARTICLE_REPOSITORY_COUNT_INVALID] fixture=repository "
            "transaction=fixtures "
            "detail=expected=15_files/15_unique_fixture_ids/"
            "23_cases/68_inputs/55_accepted/13_rejected"
        )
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
        self.assertIn("M0 Week 3 verification failed: 21 diagnostics", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual("", result.stdout)


class ArticleGateRecordTests(unittest.TestCase):
    """The scorecard and the audit as the verifier reads them. Every mutation runs on a temporary copy."""

    ROWS = [
        "| Game Director | APPROVE | reviewer A | contract |",
        "| Systems/Combat Designer | APPROVE | reviewer B | fixtures |",
        "| Technical Director | APPROVE | reviewer C | data shapes |",
        "| QA | APPROVE | reviewer D | checks |",
        "| Producer | APPROVE | reviewer E | records |",
    ]
    SCORECARD = (
        "# Scorecard\n\n**Gate result:** APPROVE \u2014 the contract is complete.\n\n"
        "## Closure\n\n- [x] First item.\n- [x] Second item.\n\n"
        "## Gate approvals\n\nAll reviewers are AI agents.\n\n"
        "| Role | Verdict | Reviewer identity | Review basis |\n|---|---|---|---|\n" + "\n".join(ROWS) + "\n\n"
        "## Evidence\n\n- [Audit](../playtests/audit.md)\n"
    )
    AUDIT = "# Audit\n\n**10. tur kararı: APPROVE.**\n\n**9. tur kararı: REJECT.**\n\nEarlier rounds ended in **REJECT**.\n"

    def check(self, scorecard=SCORECARD, audit=AUDIT):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, text in ((week3.GATE_SCORECARD, scorecard), (week3.GATE_AUDIT, audit)):
                if text is not None:
                    (root / name).parent.mkdir(parents=True)
                    (root / name).write_text(text, encoding="utf-8")
            errors = week3.verify_gate_record(root)
        self.assertTrue(all(item.startswith("[ARTICLE_REPOSITORY_ARTIFACT_MISSING]") and " transaction=gate " in item for item in errors))
        return errors

    def test_a_filled_record_passes_and_an_absent_one_is_reported_elsewhere(self):
        self.assertEqual([], self.check())
        self.assertEqual([], self.check(scorecard=self.SCORECARD.replace("- [x]", "* [X]")))
        self.assertEqual([], self.check(scorecard=None, audit=None))

    def test_an_unfilled_or_refused_scorecard_fails(self):
        rows = "\n".join(self.ROWS)
        self.assertEqual(sorted(week3.GATE_ROLES), sorted(row.split(" | ")[0][2:] for row in self.ROWS))
        for label, old, new, words in (
            ("placeholder instead of the rows", rows, "@ROWS@", ("placeholder @ROWS@", "approvals are not")),
            ("placeholder in a sentence", "First item.", "First item @DATE@.", ("placeholder @DATE@",)),
            ("work left to do", "First item.", "TODO.", ("placeholder TODO",)),
            ("open box", "- [x] Second", "- [ ] Second", ("box is still open",)),
            ("open box in a deeper list", "- [x] Second", "  * [] Second", ("box is still open",)),
            ("no header", "**Gate result:** APPROVE", "APPROVE", ("Gate result",)),
            ("two headers", "## Closure", "**Gate result:** REJECT\n\n## Closure", ("Gate result",)),
            ("refused header", "**Gate result:** APPROVE", "**Gate result:** REJECT", ("Gate result",)),
            ("conditional header", "**Gate result:** APPROVE", "**Gate result:** APPROVE WITH CONDITIONS", ("Gate result",)),
            ("missing role", self.ROWS[3] + "\n", "", ("approvals are not",)),
            ("role signed twice", self.ROWS[3], self.ROWS[4], ("approvals are not",)),
            ("sixth role", self.ROWS[4], self.ROWS[4] + "\n| UX Lead | APPROVE | reviewer F | screens |", ("approvals are not",)),
            ("misnamed role", "| QA |", "| Quality |", ("approvals are not",)),
            ("one refusal", "| QA | APPROVE |", "| QA | REJECT |", ("approvals are not",)),
            ("conditional approval", "| QA | APPROVE |", "| QA | APPROVE with conditions |", ("approvals are not",)),
            ("approvals under another heading", "## Gate approvals", "## Signatures", ("approvals are not",)),
            ("nobody named", "| reviewer D |", "| |", ("does not name its reviewer",)),
        ):
            with self.subTest(label=label):
                self.assertEqual(1, self.SCORECARD.count(old))
                errors = self.check(scorecard=self.SCORECARD.replace(old, new))
                self.assertEqual(len(words), len(errors), errors)
                for word in words:
                    self.assertTrue(any(word in item and "fixture=m0-week-3-scorecard.md" in item for item in errors), errors)
        for text in ("", "x"):
            self.assertEqual(1, len(self.check(scorecard=text)))

    def test_the_last_round_of_the_audit_must_approve(self):
        for label, text in (
            ("refused", self.AUDIT.replace("10. tur kararı: APPROVE", "10. tur kararı: REJECT")),
            ("conditional", self.AUDIT.replace("10. tur kararı: APPROVE", "10. tur kararı: APPROVE, koşullu")),
            ("a later round refuses", self.AUDIT + "\n**11. tur kararı: REJECT.**\n"),
            ("one round with two verdicts", self.AUDIT + "\n**10. tur kararı: REJECT.**\n"),
            ("no verdict line", self.AUDIT.replace("tur kararı", "tur")),
            ("empty", ""),
        ):
            with self.subTest(label=label):
                errors = self.check(audit=text)
                self.assertEqual(1, len(errors), errors)
                self.assertIn("fixture=m0-week-3-articles-audit.md", errors[0])

    def test_the_real_record_passes_unless_it_is_still_a_marked_draft(self):
        """A draft carries its placeholders and the verifier refuses it. Without them it must pass whole."""
        errors = week3.verify_gate_record(ROOT)
        path = ROOT / week3.GATE_SCORECARD
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        if week3.GATE_PLACEHOLDER.search(text):
            self.assertTrue(any("placeholder" in item for item in errors), errors)
        else:
            self.assertEqual([], errors)
        self.assertEqual(17, len(re.findall(r"^- \[x\] ", text, flags=re.MULTILINE)))    # a criterion may not be dropped

    def test_a_boolean_is_not_a_number(self):
        self.assertTrue(week3._same_json({"a": 1, "b": [0]}, {"b": [0], "a": 1}))
        self.assertFalse(week3._same_json({"a": 1}, {"a": True}))
        self.assertFalse(week3._same_json([0], [False]))

    def test_the_command_line_fails_on_an_open_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / week3.GATE_SCORECARD
            path.parent.mkdir(parents=True)
            path.write_text(self.SCORECARD.replace("- [x] Second", "- [ ] Second"), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "verify_m0_week3.py"), str(root)],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
        self.assertEqual(1, result.returncode)
        self.assertIn("fixture=m0-week-3-scorecard.md transaction=gate detail=line=8 box is still open", result.stderr)


class ArticleContractTextTests(unittest.TestCase):
    """The contract, the rules file and the catalog may not drift apart again."""

    @classmethod
    def setUpClass(cls):
        cls.contract = (ROOT / "docs" / "design" / "articles-contract.md").read_text(encoding="utf-8")
        cls.rules = minimal_rules()
        cls.catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

    def test_contract_lists_every_field_the_rules_require(self):
        required = set(DEFINITION_KEYS_V1)
        for schema in (
            "article_proposal_schema",
            "violation_fact_schema",
            "article_set_snapshot_schema",
            "economy_projection_schema",
            "injury_projection_schema",
            "politics_projection_schema",
            "article_event_schema",
        ):
            required |= set(self.rules[schema]["required"])
        events = self.rules["article_event_schema"]
        for field in ("ballot_required", "proposed_required", "withdrawn_required", "withdrawal_reasons", "violation_required", "kinds"):
            required |= set(events[field])
        required |= set(self.rules["violation_fact_schema"]["receipt_required"])
        required |= {item["semantic_term_id"] for item in self.rules["article_set_snapshot_schema"]["semantic_terms"]}
        required |= {field for item in self.rules["hooks"] for field in item["payload_fields"]}
        required |= {item["reason"] for item in self.rules["player_messages"] if item["reason"] is not None}
        required.add(self.rules["content_option_tag"]["field"])
        required |= set(self.rules["violation_fact_schema"]["witness_unavailable_status"])
        required |= set(week3.ADOPTION_COMMANDS) | set(week3.INTEGRATION_COMMANDS)
        required |= set(self.rules["boundary_surfaces"]) | set(self.rules["visibility_rules"]) | set(self.rules["majority_formulas"])
        required |= {item["action_id"] for item in self.rules["article_actions"]}
        self.assertEqual([], sorted(name for name in required if f"`{name}`" not in self.contract))

    def test_contract_names_every_article_and_category_as_the_game_shows_them(self):
        for definition in self.catalog["definitions"]:
            slug = definition["id"][len("article.") : -len(".v1")]
            with self.subTest(slug=slug):
                self.assertIn(f"`{slug}`", self.contract)
                self.assertIn(definition["display"]["name"]["tr"], self.contract)
        for category, name in self.catalog["category_names"].items():
            self.assertIn(f"| `{category}` | {name['tr']} |", self.contract)

    def test_contract_uses_only_declared_codes_and_existing_fixture_numbers(self):
        codes = set(re.findall(r"`(ARTICLE_[A-Z_]+)`", self.contract))
        self.assertEqual(set(), codes - set(self.rules["diagnostic_precedence"]))
        numbers = re.findall(r"^\| (0[01][0-9]) \|", self.contract, flags=re.MULTILINE)
        self.assertEqual(sorted(path.name[:3] for path in FIXTURE_DIRECTORY.glob("*.json")), numbers)

    def test_contract_states_the_silence_boundary_and_the_fixture_totals(self):
        silence = self.rules["ballot_derivation"]["own_breach_silence_watches"]
        self.assertIn(f"9. vardiyada çiğneyen kaptanın sözü {9 + silence - 1}'te sayılmaz, {9 + silence}'te sayılır", self.contract)
        cases = [case for path in FIXTURE_DIRECTORY.glob("*.json") for case in json.loads(path.read_text(encoding="utf-8"))["cases"]]
        inputs = [item for case in cases for item in case["submitted_inputs"]]
        accepted = sum(item["expected_acceptance"] for item in inputs)
        self.assertIn(f"{len(inputs)} girdi: {accepted} kabul, {len(inputs) - accepted} ret", self.contract)
        self.assertEqual((15, 23), (len(list(FIXTURE_DIRECTORY.glob("*.json"))), len(cases)))
        self.assertIn("On beş dosya, yirmi üç durum", self.contract)

    def test_contract_states_the_vote_numbers_the_rules_hold(self):
        self.assertIn("`maximum_ballots_per_port_call`", self.contract)
        self.assertIn(f"Bölen her zaman {self.rules['ballot_derivation']['cohort_weight']['divisor']}'dir", self.contract)
        self.assertNotIn("InvokeArticle", self.contract)

    def test_contract_and_rules_name_the_same_chase_and_bribe_sources(self):
        self.assertIn("`ChooseContactOrder` `pursue`. Av duruşundaki (`quarry`) gemiye verilen `signal` emri de", self.contract)
        rows = [line for line in self.contract.splitlines() if line.startswith("|")]
        for source in self.rules["bribe_sources"]:
            names = re.findall(r"port_action\.\w+|recovery\.\w+|pay_\w+|buy_off|fact\.\w+", source["source"])
            with self.subTest(source=source["source"]):
                self.assertTrue(names)
                matching = [row for row in rows if all(f"`{name}`" in row for name in names) and "Olgu yazıl" in row]
                self.assertEqual(1, len(matching), matching)
                self.assertIs(source["is_bribe"], "Olgu yazılır" in matching[0])


class ArticleRuleFixtureTests(unittest.TestCase):
    """Fixtures 013 to 015: the two-thirds boundary, a crew proposal against the captain, and the hard guards."""

    @classmethod
    def setUpClass(cls):
        cls.rules = minimal_rules()
        cls.matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
        cls.definitions = {
            item["id"]: item for item in json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["definitions"]
        }

    def fixture(self, index):
        return json.loads((FIXTURE_DIRECTORY / FIXTURE_NAMES_013_015[index]).read_text(encoding="utf-8"))

    def verify(self, fixture):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "fixture.json"
            target.write_text(json.dumps(fixture), encoding="utf-8")
            return verify_article_fixture(target, self.rules, self.definitions, self.matrix)

    def ballot(self, case):
        return next(item for item in case["expected_events"] if item["kind"] == "ArticleBallotResolved")

    def test_the_three_fixtures_replay(self):
        for index in range(3):
            self.assertEqual([], self.verify(self.fixture(index)))

    def test_two_thirds_fixture_separates_the_rule_from_both_neighbours(self):
        short, exact = (self.ballot(case) for case in self.fixture(0)["cases"])
        self.assertEqual((21, 33, "failed"), (short["yes_weight"], short["eligible_weight"], short["outcome"]))
        self.assertEqual((22, 33, "passed"), (exact["yes_weight"], exact["eligible_weight"], exact["outcome"]))
        self.assertTrue(week3._article_vote_passes("strict_yes", 21, 33))
        self.assertFalse(22 * 3 > 33 * 2)

    def test_crew_proposal_fixture_differs_only_in_the_breach(self):
        counts, silenced = self.fixture(1)["cases"][:2]
        for case, breach, result in ((counts, None, (14, 17, "failed")), (silenced, 9, (23, 8, "passed"))):
            basis = case["before"]["ballot_basis"]
            self.assertEqual(breach, basis["last_captain_breach_watch"])
            self.assertEqual(counts["before"]["ballot_basis"]["voter_trust"], basis["voter_trust"])
            ballot = self.ballot(case)
            self.assertEqual("oppose", ballot["captain_position"])
            self.assertEqual(result, (ballot["yes_weight"], ballot["no_weight"], ballot["outcome"]))

    def test_a_wrong_voter_list_never_closes_a_crew_proposal_but_a_refused_record_does(self):
        counts, _silenced, refused = self.fixture(1)["cases"]
        by_name = {item["id"].rsplit(".", 1)[1]: item for item in counts["submitted_inputs"]}
        self.assertIn("[ARTICLE_ADOPTION_ELECTORATE_INVALID]", by_name["ballot_without_cohorts"]["expected_diagnostics"][0])
        self.assertIn("[ARTICLE_POSITION_INVALID]", by_name["no_lapse_while_it_can_be_voted"]["expected_diagnostics"][0])
        self.assertTrue(by_name["ballot"]["expected_acceptance"])

        self.assertEqual("crew.mercer", refused["before"]["article_proposal"]["proposer_id"])
        self.assertEqual(
            ["take_article_position", "resolve_article_ballot", "lapse_refused_proposal", "draft_article_proposal"],
            [item["command"] for item in refused["submitted_inputs"]],
        )
        self.assertIn("[ARTICLE_SET_CONFLICT]", refused["submitted_inputs"][1]["expected_diagnostics"][0])
        lapsed = refused["expected_events"][0]
        self.assertEqual(("ArticleProposalWithdrawn", "ballot_refused"), (lapsed["kind"], lapsed["reason"]))
        # Neither a revision, nor a cooldown, nor the vote of this port is spent.
        self.assertEqual(refused["before"]["article_set"], refused["expected_after"]["article_set"])
        self.assertEqual("captain.player", refused["expected_after"]["article_proposal"]["proposer_id"])

    def test_an_accepted_crew_proposal_must_be_due_and_be_the_one_the_rule_brings(self):
        for label, mutate in (
            ("third port call", lambda state: state["crew_proposal_basis"].update({"port_call_number": 3})),
            ("Fairness -1", lambda state: state["crew_proposal_basis"].update({"fairness": -1})),
            ("two already brought", lambda state: state["crew_proposal_basis"].update({"crew_proposals_so_far": 2})),
            ("no basis", lambda state: state.pop("crew_proposal_basis")),
            ("Boolean basis", lambda state: state["crew_proposal_basis"].update({"port_call_number": True})),
        ):
            with self.subTest(label=label):
                fixture = self.fixture(1)
                case = fixture["cases"][1]
                for state in (case["before"], case["expected_after"]):
                    mutate(state)
                errors = self.verify(fixture)
                self.assertEqual(1, len(errors), errors)
                self.assertIn("crew proposal", errors[0])
        fixture = self.fixture(1)
        case = fixture["cases"][1]
        case["submitted_inputs"][0]["payload"]["proposer_id"] = "crew.cole"
        case["expected_events"][0]["proposer_id"] = "crew.cole"
        self.assertTrue(any("crew proposal differs" in item for item in self.verify(fixture)))

    def test_crew_proposal_is_due_only_inside_every_limit(self):
        state = self.fixture(1)["cases"][0]["before"]
        self.assertTrue(week3.crew_proposal_due(self.rules, state))
        for label, due, mutate in (
            ("fifth port call", True, lambda item: item["crew_proposal_basis"].update({"port_call_number": 5})),
            ("third port call", False, lambda item: item["crew_proposal_basis"].update({"port_call_number": 3})),
            ("Fairness -5", True, lambda item: item["crew_proposal_basis"].update({"fairness": -5})),
            ("Fairness -1", False, lambda item: item["crew_proposal_basis"].update({"fairness": -1})),
            ("one brought before", True, lambda item: item["crew_proposal_basis"].update({"crew_proposals_so_far": 1})),
            ("two brought before", False, lambda item: item["crew_proposal_basis"].update({"crew_proposals_so_far": 2})),
            ("a proposal is open", False, lambda item: item.update({"article_proposal": {}})),
            ("a challenge is open", False, lambda item: item.update({"challenge_stage": "challenge_pending"})),
            ("a challenge is over", True, lambda item: item.update({"challenge_stage": "resolved"})),
            ("the port has voted", False, lambda item: item["article_set"].update({"last_resolved_port_call_id": item["port_call_id"]})),
            ("at sea", False, lambda item: item.update({"surface": "at_sea"})),
        ):
            with self.subTest(label=label):
                changed = copy.deepcopy(state)
                mutate(changed)
                self.assertIs(due, week3.crew_proposal_due(self.rules, changed))

    def test_every_game_command_maps_to_its_action(self):
        def request(command, order=None, stance=None, tag=None):
            return {"game_command": command, "order": order, "contact_stance": stance, "article_action": tag}

        expected = {
            ("engage", "quarry"): "ordinary_attack",
            ("engage", "wary"): "ordinary_attack",
            ("engage", "hunter"): "ordinary_attack",
            ("pursue", "quarry"): "pursuit",
            ("signal", "quarry"): "pursuit",
        }
        for order in week3.CONTACT_ORDERS:
            for stance in week3.CONTACT_STANCES:
                with self.subTest(order=order, stance=stance):
                    self.assertEqual(
                        (expected.get((order, stance)), True),
                        week3.detect_article_action(request("ChooseContactOrder", order, stance)),
                    )
        self.assertEqual(("flagship_change", True), week3.detect_article_action(request("ReplaceFlagship")))
        for command in ("ChooseEventOption", "ChooseDialogueOption"):
            self.assertEqual((None, True), week3.detect_article_action(request(command)))
            self.assertEqual((week3.PUNISHMENT_ACTION, True), week3.detect_article_action(request(command, tag=week3.PUNISHMENT_ACTION)))
        for malformed in (
            None,
            {},
            request("DepartPort"),
            request([]),
            request("ChooseContactOrder", "board", "quarry"),
            request("ChooseContactOrder", "engage", []),
            request("ChooseContactOrder", "engage", "wary", week3.PUNISHMENT_ACTION),
            request("ReplaceFlagship", "engage"),
            request("ReplaceFlagship", tag=week3.PUNISHMENT_ACTION),
            request("ChooseEventOption", tag="conceal_prize"),
            request("ChooseEventOption", tag=[]),
        ):
            with self.subTest(malformed=malformed):
                self.assertEqual((None, False), week3.detect_article_action(malformed))

    def attempt(self, name, input_id, status=None, trust=None, **payload):
        fixture = self.fixture(2)
        case = next(item for item in fixture["cases"] if item["id"].endswith(name))
        before = case["before"]
        before["crew_status"].update(status or {})
        before["crew_trust"].update(trust or {})
        submitted = case_input(case, f"submitted_input.015.{name}.{input_id}")
        submitted["payload"].update(payload)
        after, events, diagnostics, projection = week3._resolve_integration_transaction(
            fixture["id"], before, submitted, week3._ProjectionBindingRegistry(), {}, self.rules, self.definitions, self.matrix
        )
        self.assertEqual(before, after)
        self.assertEqual([], events)
        self.assertIsNone(projection)
        return diagnostics

    def test_one_officer_who_can_answer_and_trusts_the_captain_opens_the_action(self):
        for label, status, trust, agreeing, accepted in (
            ("trust 0 agrees", {}, {"crew.mercer": 0}, ["crew.mercer"], True),
            ("trust -1 refuses", {}, {"crew.mercer": -1}, [], False),
            ("the wounded may answer", {}, {"crew.baptiste": 1}, ["crew.baptiste"], True),
            ("the incapacitated may not", {}, {"crew.rooke": 5}, [], False),
            ("the dead may not", {}, {"crew.cole": 5}, [], False),
            ("the departed may not", {"crew.shaw": "departed"}, {"crew.shaw": 5}, [], False),
            ("nobody left to ask", {person: "missing" for person in week3.NAMED_CREW}, {}, [], True),
        ):
            for input_id in ("pursue_quarry", "signal_quarry", "engage_wary"):
                with self.subTest(label=label, input_id=input_id):
                    diagnostics = self.attempt("nobody_agrees", input_id, status, trust, expected_agreeing_officers=agreeing)
                    self.assertIs(accepted, not diagnostics, diagnostics)
                    if not accepted:
                        self.assertTrue(diagnostics[0].startswith("[ARTICLE_HARD_GUARD]"))
                        self.assertIn("reason=officer_refuses", diagnostics[0])

    def test_measured_punishment_asks_mercer_and_nobody_else(self):
        others = ["crew.shaw", "crew.baptiste", "crew.cole", "crew.rooke"]
        for label, status, trust, agreeing, accepted in (
            ("Mercer at 0", {}, {"crew.mercer": 0}, ["crew.mercer", *others], True),
            ("Mercer at -1", {}, {}, others, False),
            ("Mercer cannot answer", {"crew.mercer": "incapacitated"}, {"crew.mercer": 5}, others, False),
            ("Mercer has left", {"crew.mercer": "departed"}, {"crew.mercer": 5}, others, False),
        ):
            with self.subTest(label=label):
                diagnostics = self.attempt("quartermaster_refuses", "tagged_punishment", status, trust, expected_agreeing_officers=agreeing)
                self.assertIs(accepted, not diagnostics, diagnostics)
                if not accepted:
                    self.assertIn("reason=quartermaster_refuses", diagnostics[0])

    def test_attempt_rejects_a_wrong_or_malformed_declaration(self):
        for label, change in (
            ("another action", {"expected_action_id": None}),
            ("another agreement", {"expected_agreeing_officers": ["crew.mercer"]}),
            ("malformed request", {"request": []}),
            ("unknown snapshot", {"snapshot_id": "article_snapshot.none"}),
        ):
            with self.subTest(label=label):
                diagnostics = self.attempt("nobody_agrees", "signal_quarry", **change)
                self.assertEqual(["ARTICLE_ACTION_INVALID"], [week3._diagnostic_code(item) for item in diagnostics])
        for label, status, trust in (
            ("unknown status", {"crew.shaw": "asleep"}, {}),
            ("unhashable status", {"crew.shaw": []}, {}),
            ("Boolean trust", {}, {"crew.shaw": True}),
            ("unknown person", {"crew.harrow": "healthy"}, {}),
        ):
            with self.subTest(label=label):
                self.assertTrue(self.attempt("nobody_agrees", "signal_quarry", status, trust))

    def test_an_open_challenge_has_already_written_its_warning(self):
        case = json.loads((FIXTURE_DIRECTORY / "012_locked_snapshot_survives_later_amendment.json").read_text(encoding="utf-8"))["cases"][1]
        # Founding 6, one passed ballot 4, one warning. A failed ballot would have written 2, so the floor is 9.
        self.assertEqual(11, case["before"]["event_sequence"])
        self.assertEqual(9, week3._minimum_event_sequence(case["before"]))
        self.assertEqual(8, week3._minimum_event_sequence({**case["before"], "challenge_stage": None}))
        self.assertEqual("ChallengeActivated", case["expected_events"][0]["kind"])


class ArticleBallotDerivationTests(unittest.TestCase):
    """The reference rule that turns leanings, trust and the captain's word into ballots."""

    @classmethod
    def setUpClass(cls):
        cls.rules = minimal_rules()
        cls.definitions = {
            item["id"]: item for item in json.loads(CATALOG_PATH.read_text(encoding="utf-8"))["definitions"]
        }
        cls.politics = json.loads(POLITICS_PATH.read_text(encoding="utf-8"))

    def derive(self, current, proposed, position=None, trust=None, silenced=False):
        full = {voter: 0 for voter in VOTERS}
        full.update(trust or {})
        rows, diagnostics = week3.derive_article_ballots(
            self.rules, self.definitions, current, proposed, full, position, silenced
        )
        self.assertEqual([], diagnostics)
        return rows

    def yes(self, rows):
        return {row["voter_id"] for row in rows if row["choice"] == "yes"}

    def blocks(self, crew):
        named = {key: item["vote_blocks"] for key, item in self.politics["crew"].items()}
        cohorts = {
            key: max(1, -(-item["vote_blocks"] * crew // 48)) for key, item in self.politics["cohorts"].items()
        }
        return {**named, **cohorts}

    def test_vote_blocks_are_the_ones_the_game_uses(self):
        for crew in range(1, 49):
            self.assertEqual(self.blocks(crew), week3.vote_block_weights(crew))

    def test_every_fixture_ballot_follows_from_leanings_trust_and_position(self):
        """The fixture verifier derives each accepted ballot; here the written basis is checked and then broken."""
        accepted = 0
        for path in sorted(FIXTURE_DIRECTORY.glob("*.json")):
            fixture = json.loads(path.read_text(encoding="utf-8"))
            for index, case in enumerate(fixture["cases"]):
                ballots = [
                    item
                    for item in case["submitted_inputs"]
                    if item["command"] in {"resolve_article_ballot", "amend_article_snapshot"} and item["expected_acceptance"]
                ]
                self.assertEqual(bool(ballots), "ballot_basis" in case["before"], case["id"])
                accepted += len(ballots)
                if not ballots:
                    continue
                self.assertEqual(VOTERS, list(case["before"]["ballot_basis"]["voter_trust"]))
                breach = case["before"]["ballot_basis"]["last_captain_breach_watch"]
                silenced = week3.captain_word_silenced(self.rules, breach, case["before"]["watch"])
                for label, mutate in (
                    # Trust moves nobody while the captain's word counts for nothing, so there the breach is taken away.
                    ("his word counts again", lambda item: item.update({"last_captain_breach_watch": None}))
                    if silenced
                    else ("everyone turns", lambda item: item["voter_trust"].update({voter: -5 for voter in VOTERS})),
                    ("fewer hands", lambda item: item.update({"crew_aboard": 1})),
                    ("malformed", lambda item: item.pop("last_captain_breach_watch")),
                ):
                    broken = copy.deepcopy(fixture)
                    for state in ("before", "expected_after"):
                        mutate(broken["cases"][index][state]["ballot_basis"])
                    with self.subTest(case=case["id"], label=label), tempfile.TemporaryDirectory() as directory:
                        target = Path(directory) / path.name
                        target.write_text(json.dumps(broken), encoding="utf-8")
                        errors = verify_article_fixture(
                            target, self.rules, self.definitions, json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
                        )
                        self.assertEqual({"ARTICLE_FIXTURE_INVALID"}, {week3._diagnostic_code(item) for item in errors})
        self.assertEqual(13, accepted)

    def test_the_tied_ballot_stands_on_the_first_watch_the_captains_word_counts_again(self):
        path = FIXTURE_DIRECTORY / FIXTURE_NAMES_001_004[2]
        fixture = json.loads(path.read_text(encoding="utf-8"))
        case = fixture["cases"][0]
        self.assertEqual((6, 12), (case["before"]["ballot_basis"]["last_captain_breach_watch"], case["before"]["watch"]))
        for state in (case["before"], case["expected_after"]):
            state["ballot_basis"]["last_captain_breach_watch"] = 7
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / path.name
            target.write_text(json.dumps(fixture), encoding="utf-8")
            errors = verify_article_fixture(target, self.rules, self.definitions, json.loads(MATRIX_PATH.read_text(encoding="utf-8")))
        self.assertEqual(1, len(errors), errors)
        self.assertIn("ballots differ", errors[0])

    def test_opening_trust_in_the_origin_ballot_is_the_games_opening_trust(self):
        case = json.loads((FIXTURE_DIRECTORY / FIXTURE_NAMES_001_004[0]).read_text(encoding="utf-8"))["cases"][1]
        start = {key: item["trust_start"] for key, item in {**self.politics["crew"], **self.politics["cohorts"]}.items()}
        self.assertEqual(start, case["before"]["ballot_basis"]["voter_trust"])

    def test_the_event_sequence_counts_the_events_a_state_must_already_have(self):
        path = FIXTURE_DIRECTORY / FIXTURE_NAMES_001_004[1]
        fixture = json.loads(path.read_text(encoding="utf-8"))
        case = fixture["cases"][0]
        self.assertEqual(7, case["before"]["event_sequence"])
        self.assertEqual(7, week3._minimum_event_sequence(case["before"]))
        for state in (case["before"], case["expected_after"]):
            state["event_sequence"] -= 1
        for event in case["expected_events"]:
            event["sequence"] -= 1
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / path.name
            target.write_text(json.dumps(fixture), encoding="utf-8")
            errors = verify_article_fixture(target, self.rules, self.definitions, json.loads(MATRIX_PATH.read_text(encoding="utf-8")))
        self.assertEqual(1, len(errors), errors)
        self.assertIn("event sequence starts before", errors[0])

    def test_a_breach_silences_the_captain_for_six_watches_and_not_one_more(self):
        silenced = {watch for watch in range(9, 20) if week3.captain_word_silenced(self.rules, 9, watch)}
        self.assertEqual({9, 10, 11, 12, 13, 14}, silenced)
        self.assertFalse(week3.captain_word_silenced(self.rules, None, 9))
        change = ("article.welfare.fixed_claims.v1", "article.welfare.generous_claims.v1")
        for watch, counted in ((14, False), (15, True)):
            rows = self.derive(*change, "support", {"crew.cole": 2}, silenced=week3.captain_word_silenced(self.rules, 9, watch))
            self.assertIs(counted, "crew.cole" in self.yes(rows))

    def test_the_captains_word_moves_people_by_trust_and_only_when_it_counts(self):
        change = ("article.welfare.fixed_claims.v1", "article.welfare.generous_claims.v1")
        self.assertNotIn("crew.cole", self.yes(self.derive(*change)))
        self.assertIn("crew.cole", self.yes(self.derive(*change, "support", {"crew.cole": 2})))
        self.assertNotIn("crew.cole", self.yes(self.derive(*change, "support", {"crew.cole": 1})))
        self.assertNotIn("crew.cole", self.yes(self.derive(*change, "support", {"crew.cole": -4})))
        self.assertIn("crew.cole", self.yes(self.derive(*change, "oppose", {"crew.cole": -2})))
        self.assertNotIn("crew.cole", self.yes(self.derive(*change, "support", {"crew.cole": 5}, silenced=True)))
        self.assertNotIn("crew.mercer", self.yes(self.derive(*change, "oppose", {"crew.mercer": 2})))

    def test_no_alternative_is_dead_content(self):
        """Every alternative can win from the founding set once the crew trusts the captain."""
        weights = self.blocks(48)
        for definition_id in LOCKED_DEFINITION_IDS:
            if definition_id in BASELINE_DEFINITION_IDS:
                continue
            category = self.definitions[definition_id]["category"]
            founding = BASELINE_DEFINITION_IDS[CATEGORIES.index(category)]
            rows = self.derive(founding, definition_id, "support", {voter: 5 for voter in VOTERS})
            with self.subTest(definition_id=definition_id):
                yes = sum(weights[voter] for voter in self.yes(rows))
                self.assertTrue(week3._article_vote_passes("strict_yes", yes, sum(weights.values())))

    def test_crew_brings_the_article_its_proposer_gains_most_from_and_can_win(self):
        matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
        baseline = json.loads((FIXTURE_DIRECTORY / FIXTURE_NAMES_001_004[1]).read_text(encoding="utf-8"))
        article_set = baseline["cases"][0]["before"]["article_set"]
        weights = self.blocks(41)

        def choose(current=article_set, voters=weights, watch=6):
            return week3.choose_crew_proposal(self.rules, self.definitions, matrix, current, watch, voters)

        council = "article.command.council_before_action.v1"
        self.assertEqual(
            {
                "proposer_id": "crew.mercer",
                "change_kind": "replacement",
                "proposed_definition_id": council,
                "replaced_article_instance_id": article_set["instances"][3]["article_instance_id"],
            },
            choose(),
        )
        without_mercer = {key: value for key, value in weights.items() if key != "crew.mercer"}
        self.assertEqual("crew.baptiste", choose(voters=without_mercer)["proposer_id"])

        cooling = copy.deepcopy(article_set)
        cooling["category_cooldowns"]["command_and_ship"] = 7
        self.assertEqual("article.prize.deep_chest.v1", choose(cooling)["proposed_definition_id"])
        self.assertEqual("amendment", choose(cooling)["change_kind"])
        self.assertIsNone(choose(cooling)["replaced_article_instance_id"])

        without_council = set(self.definitions) - {council}
        self.assertEqual(
            "article.prize.deep_chest.v1",
            week3.choose_crew_proposal(
                self.rules, self.definitions, matrix, article_set, 6, weights, without_council
            )["proposed_definition_id"],
        )

        for category in CATEGORIES:
            cooling["category_cooldowns"][category] = 7
        self.assertIsNone(choose(cooling))
        self.assertEqual(council, choose(cooling, watch=7)["proposed_definition_id"])

    def test_derivation_rejects_malformed_input(self):
        good = {voter: 0 for voter in VOTERS}
        change = ("article.welfare.fixed_claims.v1", "article.welfare.generous_claims.v1")
        for label, arguments in (
            ("different categories", ("article.prize.equal_hands.v1", change[1], good, None, False)),
            ("same Article", (change[0], change[0], good, None, False)),
            ("unknown Article", (change[0], "article.none", good, None, False)),
            ("missing voter", (*change, {}, None, False)),
            ("Boolean trust", (*change, {**good, "crew.cole": True}, None, False)),
            ("trust out of range", (*change, {**good, "crew.cole": 6}, None, False)),
            ("unknown position", (*change, good, "withdraw", False)),
        ):
            with self.subTest(label=label):
                rows, diagnostics = week3.derive_article_ballots(self.rules, self.definitions, *arguments)
                self.assertIsNone(rows)
                self.assertTrue(diagnostics)


if __name__ == "__main__":
    unittest.main()
