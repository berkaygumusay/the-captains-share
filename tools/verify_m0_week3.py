#!/usr/bin/env python3
"""Dependency-free verification for M0 Week 3 Article artifacts."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


MIN_I64 = -(2**63)
MAX_I64 = 2**63 - 1

CATEGORIES = [
    "prize_and_common_stock",
    "welfare_and_compensation",
    "offices_and_votes",
    "command_and_ship",
    "conduct_and_discipline",
]

PHASES = [
    "eligible",
    "drafted",
    "debated",
    "ballot_ready",
    "passed",
    "failed",
    "withdrawn",
]

TRANSITIONS = [
    ["eligible", "drafted"],
    ["drafted", "debated"],
    ["drafted", "withdrawn"],
    ["debated", "ballot_ready"],
    ["debated", "withdrawn"],
    ["ballot_ready", "passed"],
    ["ballot_ready", "failed"],
]

HOOK_OWNERS = {
    "economy.reserve_rule": "prize_and_common_stock",
    "economy.injury_compensation_rule": "welfare_and_compensation",
    "politics.electorate_rule": "offices_and_votes",
    "command.flagship_change_rule": "command_and_ship",
    "conduct.discipline_rule": "conduct_and_discipline",
}

INTEGER_BOUNDS = {
    "signed_64": {"minimum": MIN_I64, "maximum": MAX_I64},
    "weight": {"minimum": 1, "maximum": 64},
    "electorate": {"minimum": 1, "maximum": 256},
    "share_units": {"minimum": 0, "maximum": 256},
    "basis_points": {"minimum": 0, "maximum": 10000},
    "severity": {"minimum": 1, "maximum": 5},
    "watch_and_revision": {"minimum": 0, "maximum": MAX_I64},
}

TOP_LEVEL_KEYS = {
    "schema_version",
    "rules_version",
    "categories",
    "proposal_lifecycle",
    "surfaces",
    "change_kinds",
    "stances",
    "ballots",
    "majority_rules",
    "cooldown_completed_watches",
    "blocker_stages",
    "integer_bounds",
    "hooks",
    "enforcement_modes",
    "article_event_schema",
    "violation_fact_schema",
    "article_set_snapshot_schema",
    "economy_projection_schema",
    "politics_projection_schema",
    "diagnostic_precedence",
    "definitions",
    "conflict_matrix",
    "rng",
}

DEFINITION_KEYS = {
    "id",
    "category",
    "lineage_id",
    "title",
    "bootstrap",
    "hook_id",
    "hook_value",
    "enforcement",
    "violation_action",
    "visibility_rule",
}

DIAGNOSTIC_PRECEDENCE = [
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
]

LATER_REPOSITORY_ARTIFACTS = [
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

AMENDMENT_SUCCESSORS = [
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
]

CATALOG_ROOT_KEYS = {
    "schema_version",
    "known_capabilities",
    "baseline_definition_ids",
    "amendment_successors",
    "definitions",
}

ARTICLE_DEFINITION_KEYS = {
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

ARTICLE_SET_KEYS = {
    "schema_version",
    "article_set_id",
    "revision",
    "revision_id",
    "instances",
    "category_cooldowns",
    "last_resolved_port_call_id",
}

ARTICLE_INSTANCE_KEYS = {
    "article_instance_id",
    "article_definition_id",
    "definition_version",
    "category",
    "adopted_watch",
    "adoption_transaction_id",
}

EXPECTED_DEFINITION_METADATA = {
    "article.prize.equal_hands.v1": ("article.lineage.prize_distribution", "prize_and_common_stock", "economy.reserve_rule"),
    "article.prize.deep_chest.v1": ("article.lineage.prize_distribution", "prize_and_common_stock", "economy.reserve_rule"),
    "article.welfare.fixed_claims.v1": ("article.lineage.welfare_claims", "welfare_and_compensation", "economy.injury_compensation_rule"),
    "article.welfare.generous_claims.v1": ("article.lineage.welfare_claims", "welfare_and_compensation", "economy.injury_compensation_rule"),
    "article.governance.whole_company.v1": ("article.lineage.company_governance", "offices_and_votes", "politics.electorate_rule"),
    "article.governance.entrenched.v1": ("article.lineage.company_governance", "offices_and_votes", "politics.electorate_rule"),
    "article.command.captains_danger.v1": ("article.lineage.captain_command", "command_and_ship", "command.flagship_change_rule"),
    "article.command.council_before_action.v1": ("article.lineage.council_command", "command_and_ship", "command.flagship_change_rule"),
    "article.discipline.no_concealed_prize.v1": ("article.lineage.prize_honesty", "conduct_and_discipline", "conduct.discipline_rule"),
    "article.discipline.measured_punishment.v1": ("article.lineage.measured_discipline", "conduct_and_discipline", "conduct.discipline_rule"),
}

EXPECTED_HOOK_PAYLOADS = {
    "article.prize.equal_hands.v1": {"reserve_basis_points": 1000, "role_share_units": {"ordinary": 2, "captain": 4, "quartermaster": 4, "other_officer": 3}},
    "article.prize.deep_chest.v1": {"reserve_basis_points": 2500, "role_share_units": {"ordinary": 2, "captain": 3, "quartermaster": 3, "other_officer": 3}},
    "article.welfare.fixed_claims.v1": {"eligible_injuries": ["treatment", "incapacitation", "permanent_loss"], "compensation_units": [5, 15, 30]},
    "article.welfare.generous_claims.v1": {"eligible_injuries": ["treatment", "incapacitation", "permanent_loss"], "compensation_units": [8, 20, 40]},
    "article.governance.whole_company.v1": {"electorate_rule": "eligible_named_and_cohort_members", "adoption_majority_rule": "strict_yes", "challenge_majority_rule": "strict_challenger", "adoption_margin": None},
    "article.governance.entrenched.v1": {"electorate_rule": "eligible_named_and_cohort_members", "adoption_majority_rule": "two_thirds_yes", "challenge_majority_rule": "strict_challenger", "adoption_margin": None},
    "article.command.captains_danger.v1": {"immediate_danger_authority": "captain", "ordinary_attack_authority": "captain", "pursuit_authority": "captain", "flagship_change_authority": "captain"},
    "article.command.council_before_action.v1": {"immediate_danger_authority": "captain", "ordinary_attack_authority": "eligible_officer_concurrence", "pursuit_authority": "eligible_officer_concurrence", "flagship_change_authority": "eligible_officer_concurrence"},
    "article.discipline.no_concealed_prize.v1": {"action_id": "conceal_prize", "enforcement": "breachable", "severity": 3, "visibility_rule": "public", "restitution_demand": "typed_no_obligation"},
    "article.discipline.measured_punishment.v1": {"action_id": "irreversible_punishment_without_quartermaster_concurrence", "enforcement": "hard_guard", "severity": None, "visibility_rule": None, "restitution_demand": None},
}

KNOWN_CAPABILITIES = {"eligible_officer_concurrence"}
EXCLUDED_MEMBER_REASONS = {"dead", "missing", "incapacitated", "ineligible"}

ARTICLE_SNAPSHOT_KEYS = {
    "schema_version",
    "snapshot_id",
    "article_set_id",
    "article_set_revision",
    "article_set_revision_id",
    "captured_watch",
    "source_transaction_id",
    "ordered_article_instance_ids",
    "resolved_hooks",
    "term_sources",
}

RESOLVED_HOOK_KEYS = {
    "article_instance_id",
    "article_definition_id",
    "category",
    "hook_kind",
    "hook_index",
    "payload",
}

TERM_SOURCE_KEYS = {
    "term_source_id",
    "semantic_term_id",
    "article_instance_id",
    "article_definition_id",
    "hook_index",
}

REQUIRED_SEMANTIC_TERMS = {
    "command.flagship_change_authority",
    "command.immediate_danger_authority",
    "command.ordinary_attack_authority",
    "command.pursuit_authority",
    "conduct.discipline_enforcement",
    "economy.claimant_role_share_units",
    "economy.injury_compensation_units",
    "economy.injury_eligible_injuries",
    "economy.reserve_basis_points",
    "politics.adoption_electorate_rule",
    "politics.adoption_majority_rule",
    "politics.challenge_electorate_rule",
    "politics.challenge_majority_rule",
}

SEMANTIC_TERM_HOOKS = {
    "economy.reserve_basis_points": "economy.reserve_rule",
    "economy.claimant_role_share_units": "economy.reserve_rule",
    "economy.injury_eligible_injuries": "economy.injury_compensation_rule",
    "economy.injury_compensation_units": "economy.injury_compensation_rule",
    "politics.adoption_electorate_rule": "politics.electorate_rule",
    "politics.adoption_majority_rule": "politics.electorate_rule",
    "politics.challenge_electorate_rule": "politics.electorate_rule",
    "politics.challenge_majority_rule": "politics.electorate_rule",
    "command.immediate_danger_authority": "command.flagship_change_rule",
    "command.ordinary_attack_authority": "command.flagship_change_rule",
    "command.pursuit_authority": "command.flagship_change_rule",
    "command.flagship_change_authority": "command.flagship_change_rule",
    "conduct.discipline_enforcement": "conduct.discipline_rule",
}

ECONOMY_CONTEXT_KEYS = {
    "schema_version",
    "legacy_snapshot_id",
    "legacy_source_article_id",
    "boundary_occurrence_id",
    "ledger_account_id",
    "captured_watch",
    "article_snapshot_id",
    "article_set_revision_id",
    "claimant_roster",
}

POLITICS_CONTEXT_KEYS = {
    "schema_version",
    "legacy_projection_id",
    "boundary_occurrence_id",
    "challenge_id",
    "captured_watch",
    "article_snapshot_id",
    "article_set_revision_id",
}

ARTICLE_VIOLATION_OCCURRENCE_KEYS = {
    "schema_version",
    "source_system",
    "occurrence_id",
    "article_definition_id",
    "article_instance_id",
    "article_set_revision_id",
    "hook_kind",
    "action_id",
    "actor_id",
    "subject_id",
    "watch",
    "severity",
    "visibility_rule",
    "witness_ids",
    "evidence_ids",
    "causation_id",
    "restitution_demand",
}

POLITICAL_FACT_V2_KEYS = {
    "schema_version",
    "id",
    "semantic_fact_id",
    "source_system",
    "source_event_id",
    "source_sequence",
    "watch",
    "actor_id",
    "subject_id",
    "severity",
    "interpretation",
    "visibility_rule",
    "witness_ids",
    "causation_id",
    "article_definition_id",
    "article_instance_id",
    "article_set_revision_id",
    "hook_kind",
    "action_id",
    "evidence_ids",
    "restitution_demand",
}


def _diagnostic(code: str, detail: str) -> str:
    return f"[{code}] fixture=article-rules transaction=rules {detail}"


def _diagnostic_code(diagnostic: str) -> str:
    if diagnostic.startswith("[") and "]" in diagnostic:
        return diagnostic[1 : diagnostic.index("]")]
    return ""


def _sort_diagnostics(diagnostics: Iterable[str]) -> List[str]:
    precedence = {code: index for index, code in enumerate(DIAGNOSTIC_PRECEDENCE)}
    return sorted(
        set(diagnostics),
        key=lambda diagnostic: (
            precedence.get(_diagnostic_code(diagnostic), len(precedence)),
            diagnostic,
        ),
    )


def load_json(path: Path) -> Tuple[Optional[Any], List[str]]:
    """Load JSON without allowing malformed input to escape as a traceback."""
    path = Path(path)
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle), []
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return None, [_diagnostic("JSON_INVALID", f"path={path} {exc}")]


def _closed_keys(
    value: Any,
    required: Set[str],
    code: str,
    path: str,
    errors: List[str],
) -> bool:
    if not isinstance(value, dict):
        errors.append(_diagnostic(code, f"path={path} expected=object"))
        return False
    for key in sorted(required - set(value)):
        errors.append(_diagnostic(code, f"path={path}.{key} missing"))
    for key in sorted(set(value) - required):
        errors.append(_diagnostic(code, f"path={path}.{key} unknown"))
    return set(value) == required


def _nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value)


def _closed_string(value: Any, allowed: Set[str]) -> bool:
    return isinstance(value, str) and value in allowed


def _duplicates(values: Iterable[Any]) -> Set[str]:
    seen: Set[str] = set()
    duplicates: Set[str] = set()
    for value in values:
        if not _nonempty_string(value):
            continue
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return duplicates


def _validate_lifecycle(value: Any, errors: List[str]) -> None:
    if not _closed_keys(
        value,
        {"phases", "transitions"},
        "ARTICLE_LIFECYCLE_INVALID",
        "$.proposal_lifecycle",
        errors,
    ):
        return
    if value["phases"] != PHASES:
        errors.append(
            _diagnostic("ARTICLE_LIFECYCLE_INVALID", "path=$.proposal_lifecycle.phases closed order differs")
        )
    if value["transitions"] != TRANSITIONS:
        errors.append(
            _diagnostic("ARTICLE_LIFECYCLE_INVALID", "path=$.proposal_lifecycle.transitions closed graph differs")
        )


def _validate_bounds(value: Any, errors: List[str]) -> None:
    if not isinstance(value, dict):
        errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", "path=$.integer_bounds expected=object"))
        return
    if set(value) != set(INTEGER_BOUNDS):
        errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", "path=$.integer_bounds closed keys differ"))
    for name, expected in INTEGER_BOUNDS.items():
        actual = value.get(name)
        if not isinstance(actual, dict) or set(actual) != {"minimum", "maximum"}:
            errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", f"path=$.integer_bounds.{name} expected=closed_bounds"))
            continue
        if any(type(actual.get(key)) is not int for key in ("minimum", "maximum")):
            errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", f"path=$.integer_bounds.{name} expected=integer"))
        elif actual != expected:
            errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", f"path=$.integer_bounds.{name} bounds differ"))


def _validate_hooks(value: Any, errors: List[str]) -> Dict[str, str]:
    if not isinstance(value, list):
        errors.append(_diagnostic("ARTICLE_HOOK_INVALID", "path=$.hooks expected=array"))
        return {}
    found: Dict[str, str] = {}
    for index, hook in enumerate(value):
        path = f"$.hooks[{index}]"
        if not _closed_keys(hook, {"id", "owner_category"}, "ARTICLE_HOOK_INVALID", path, errors):
            continue
        hook_id = hook["id"]
        owner = hook["owner_category"]
        if not _nonempty_string(hook_id) or hook_id not in HOOK_OWNERS or HOOK_OWNERS.get(hook_id) != owner:
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} unknown hook or owner"))
            continue
        if hook_id in found:
            errors.append(_diagnostic("ARTICLE_ID_DUPLICATE", f"path={path}.id id={hook_id}"))
        found[hook_id] = owner
    if found != HOOK_OWNERS:
        errors.append(_diagnostic("ARTICLE_HOOK_INVALID", "path=$.hooks closed hook ownership differs"))
    return found


def _validate_hook_value(hook_id: Any, value: Any, path: str, errors: List[str]) -> None:
    if not isinstance(value, dict):
        errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} expected=typed_object"))
        return
    if hook_id == "economy.reserve_rule":
        if set(value) != {"kind", "basis_points"} or value.get("kind") != "basis_points":
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} reserve rule shape differs"))
        basis_points = value.get("basis_points")
        if type(basis_points) is not int or not 0 <= basis_points <= 10000:
            errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", f"path={path}.basis_points expected=0..10000"))
    elif hook_id == "economy.injury_compensation_rule":
        if set(value) != {"kind", "severity_units"} or value.get("kind") != "severity_table":
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} injury rule shape differs"))
        units = value.get("severity_units")
        if not isinstance(units, list) or len(units) != 5:
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path}.severity_units expected=five_item_array"))
        elif any(type(unit) is not int or not 0 <= unit <= 256 for unit in units):
            errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", f"path={path}.severity_units expected=integers_0..256"))
    elif hook_id == "politics.electorate_rule":
        if set(value) != {"electorate_rule", "majority_rule"}:
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} politics rule shape differs"))
        if value.get("electorate_rule") != "eligible_named_and_cohort_members":
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path}.electorate_rule closed value differs"))
        if value.get("majority_rule") not in ("strict_yes", "two_thirds_yes"):
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path}.majority_rule closed value differs"))
    elif hook_id == "command.flagship_change_rule":
        if set(value) not in ({"kind", "surface"}, {"kind", "surface", "port_only"}):
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} command rule shape differs"))
        if value.get("kind") != "company_vote" or value.get("surface") != "port_crew_politics":
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} command rule closed values differ"))
        if "port_only" in value and not isinstance(value["port_only"], bool):
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path}.port_only expected=boolean"))
    elif hook_id == "conduct.discipline_rule":
        if set(value) != {"prohibition"} or not _nonempty_string(value.get("prohibition")):
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} discipline rule shape differs"))
    else:
        errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} has no typed hook authority"))


def _validate_schemas(rules: Dict[str, Any], errors: List[str]) -> None:
    event = rules.get("article_event_schema")
    event_required = [
        "event_id",
        "sequence",
        "watch",
        "revision_id",
        "article_instance_id",
        "kind",
        "transaction_id",
    ]
    if not isinstance(event, dict) or event != {"required": event_required}:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.article_event_schema closed schema differs"))

    fact = rules.get("violation_fact_schema")
    fact_required = [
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
    ]
    if not isinstance(fact, dict) or fact != {
        "event": "ArticleViolationRecorded",
        "required": fact_required,
    }:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.violation_fact_schema closed schema differs"))

    snapshot = rules.get("article_set_snapshot_schema")
    if not isinstance(snapshot, dict) or snapshot != {
        "name": "ArticleSetSnapshotV1",
        "required": ["snapshot_id", "revision_id", "ordered_articles"],
        "article_required": ["article_instance_id", "definition_id", "category"],
        "reference_binding": "exact_structural_equality",
        "hash_algorithm": None,
    }:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.article_set_snapshot_schema closed schema differs"))

    economy = rules.get("economy_projection_schema")
    if not isinstance(economy, dict) or economy != {
        "required": [
            "snapshot_id",
            "source_article_id",
            "reserve_rule",
            "claimants",
            "vote_override",
        ],
        "vote_override": None,
    }:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.economy_projection_schema closed schema differs"))

    politics = rules.get("politics_projection_schema")
    if not isinstance(politics, dict) or politics != {
        "required": ["id", "electorate_rule", "majority_rule"]
    }:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.politics_projection_schema closed schema differs"))


def _validate_definitions(
    value: Any,
    hook_owners: Dict[str, str],
    errors: List[str],
) -> List[str]:
    if not isinstance(value, list):
        errors.append(_diagnostic("ARTICLE_CATALOG_INVALID", "path=$.definitions expected=array"))
        return []
    ids = [definition.get("id") for definition in value if isinstance(definition, dict)]
    for duplicate in sorted(_duplicates(ids)):
        errors.append(_diagnostic("ARTICLE_ID_DUPLICATE", f"path=$.definitions id={duplicate}"))
    counts = {category: 0 for category in CATEGORIES}
    bootstrap_counts = {category: 0 for category in CATEGORIES}
    for index, definition in enumerate(value):
        path = f"$.definitions[{index}]"
        if not _closed_keys(definition, DEFINITION_KEYS, "ARTICLE_CATALOG_INVALID", path, errors):
            continue
        for key in ("id", "lineage_id", "title", "hook_id"):
            if not _nonempty_string(definition[key]):
                errors.append(_diagnostic("ARTICLE_CATALOG_INVALID", f"path={path}.{key} expected=nonempty_string"))
        category = definition["category"]
        if category not in CATEGORIES:
            errors.append(_diagnostic("ARTICLE_CATEGORY_INVALID", f"path={path}.category value={category!r}"))
        else:
            counts[category] += 1
            if definition["bootstrap"] is True:
                bootstrap_counts[category] += 1
        if not isinstance(definition["bootstrap"], bool):
            errors.append(_diagnostic("ARTICLE_CATALOG_INVALID", f"path={path}.bootstrap expected=boolean"))
        hook_id = definition["hook_id"]
        if not _nonempty_string(hook_id) or hook_id not in hook_owners or hook_owners.get(hook_id) != category:
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path}.hook_id foreign or unknown hook"))
        _validate_hook_value(hook_id, definition["hook_value"], f"{path}.hook_value", errors)
        enforcement = definition["enforcement"]
        if not isinstance(enforcement, str) or enforcement not in {"hard_guard", "breachable"}:
            errors.append(_diagnostic("ARTICLE_ENFORCEMENT_INVALID", f"path={path}.enforcement value={enforcement!r}"))
        elif enforcement == "hard_guard":
            if definition["violation_action"] is not None or definition["visibility_rule"] is not None:
                errors.append(_diagnostic("ARTICLE_ENFORCEMENT_INVALID", f"path={path} hard_guard cannot author breach"))
        elif not _nonempty_string(definition["violation_action"]) or not _nonempty_string(definition["visibility_rule"]):
            errors.append(_diagnostic("ARTICLE_ENFORCEMENT_INVALID", f"path={path} breach metadata required"))
    if len(value) != 10 or counts != {category: 2 for category in CATEGORIES}:
        errors.append(_diagnostic("ARTICLE_CATALOG_INVALID", "path=$.definitions expected=ten_two_per_category"))
    if bootstrap_counts != {category: 1 for category in CATEGORIES}:
        errors.append(_diagnostic("ARTICLE_CATALOG_INVALID", "path=$.definitions expected=one_bootstrap_per_category"))
    return [value for value in ids if _nonempty_string(value)]


def _validate_matrix(value: Any, definition_ids: List[str], errors: List[str]) -> None:
    if not isinstance(value, dict) or set(value) != set(definition_ids):
        errors.append(_diagnostic("ARTICLE_MATRIX_INVALID", "path=$.conflict_matrix row IDs differ"))
        return
    for row_id in definition_ids:
        row = value.get(row_id)
        if not isinstance(row, dict) or set(row) != set(definition_ids):
            errors.append(_diagnostic("ARTICLE_MATRIX_INVALID", f"path=$.conflict_matrix.{row_id} column IDs differ"))
            continue
        for column_id in definition_ids:
            expected_values = {"self"} if row_id == column_id else {"compatible", "incompatible"}
            cell = row[column_id]
            if not isinstance(cell, str) or cell not in expected_values:
                errors.append(_diagnostic("ARTICLE_MATRIX_INVALID", f"path=$.conflict_matrix.{row_id}.{column_id} value={cell!r}"))
            reverse = value.get(column_id)
            if isinstance(reverse, dict) and reverse.get(row_id) != row[column_id]:
                errors.append(_diagnostic("ARTICLE_MATRIX_INVALID", f"path=$.conflict_matrix.{row_id}.{column_id} asymmetric"))


def verify_article_rules(path: Path) -> List[str]:
    """Validate the closed M0 Article vocabulary and return sorted diagnostics."""
    rules, errors = load_json(Path(path))
    if errors:
        return _sort_diagnostics(errors)
    if not isinstance(rules, dict):
        return [_diagnostic("ARTICLE_RULES_TYPE_INVALID", "path=$ expected=object")]

    missing = TOP_LEVEL_KEYS - set(rules)
    unknown = set(rules) - TOP_LEVEL_KEYS
    for key in sorted(unknown):
        errors.append(_diagnostic("ARTICLE_KEY_INVALID", f"path=$.{key} unknown"))
    for key in sorted(missing):
        code = "ARTICLE_SCHEMA_INVALID" if key.endswith("_schema") else "ARTICLE_KEY_INVALID"
        errors.append(_diagnostic(code, f"path=$.{key} missing"))

    if type(rules.get("schema_version")) is not int or type(rules.get("rules_version")) is not int:
        errors.append(_diagnostic("ARTICLE_RULES_VERSION_MISMATCH", "schema_version and rules_version must be integers equal to 1"))
    elif rules["schema_version"] != 1 or rules["rules_version"] != 1:
        errors.append(_diagnostic("ARTICLE_RULES_VERSION_MISMATCH", "expected schema_version=1 rules_version=1"))

    if rules.get("categories") != CATEGORIES:
        errors.append(_diagnostic("ARTICLE_CATEGORY_INVALID", "path=$.categories closed canonical order differs"))
    _validate_lifecycle(rules.get("proposal_lifecycle"), errors)

    vocabularies = {
        "surfaces": ["origin", "port_crew_politics"],
        "change_kinds": ["adoption", "amendment", "replacement"],
        "stances": ["support", "oppose", "propose_amendment"],
        "ballots": ["yes", "no"],
        "majority_rules": ["strict_yes", "two_thirds_yes"],
        "blocker_stages": ["challenge_pending", "active", "deferred_for_combat", "electorate_locked"],
        "enforcement_modes": ["hard_guard", "breachable"],
    }
    for key, expected in vocabularies.items():
        if rules.get(key) != expected:
            code = "ARTICLE_ENFORCEMENT_INVALID" if key == "enforcement_modes" else "ARTICLE_VOCABULARY_INVALID"
            errors.append(_diagnostic(code, f"path=$.{key} closed vocabulary differs"))

    cooldown = rules.get("cooldown_completed_watches")
    if type(cooldown) is not int or cooldown != 3:
        errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", "path=$.cooldown_completed_watches expected=integer_3"))
    _validate_bounds(rules.get("integer_bounds"), errors)
    hook_owners = _validate_hooks(rules.get("hooks"), errors)
    _validate_schemas(rules, errors)
    if rules.get("diagnostic_precedence") != DIAGNOSTIC_PRECEDENCE:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.diagnostic_precedence closed order differs"))
    definition_ids = _validate_definitions(rules.get("definitions"), hook_owners, errors)
    _validate_matrix(rules.get("conflict_matrix"), definition_ids, errors)
    if rules.get("rng", "missing") is not None:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.rng expected=null"))
    return _sort_diagnostics(errors)


def _artifact_diagnostic(code: str, fixture_id: str, transaction_id: str, detail: str) -> str:
    return f"[{code}] fixture={fixture_id} transaction={transaction_id} detail={detail}"


def _artifact_sort(diagnostics: Iterable[str]) -> List[str]:
    return sorted(set(diagnostics))


def _hook_payload_shape_valid(hook_kind: str, payload: Any) -> bool:
    if not isinstance(payload, dict):
        return False
    if hook_kind == "economy.reserve_rule":
        if set(payload) != {"reserve_basis_points", "role_share_units"}:
            return False
        reserve = payload.get("reserve_basis_points")
        units = payload.get("role_share_units")
        return (
            type(reserve) is int
            and 0 <= reserve <= 10000
            and isinstance(units, dict)
            and set(units) == {"ordinary", "captain", "quartermaster", "other_officer"}
            and all(type(value) is int and 0 <= value <= 256 for value in units.values())
        )
    if hook_kind == "economy.injury_compensation_rule":
        return (
            set(payload) == {"eligible_injuries", "compensation_units"}
            and payload.get("eligible_injuries") == ["treatment", "incapacitation", "permanent_loss"]
            and isinstance(payload.get("compensation_units"), list)
            and len(payload["compensation_units"]) == 3
            and all(type(value) is int and 0 <= value <= 256 for value in payload["compensation_units"])
        )
    if hook_kind == "politics.electorate_rule":
        return (
            set(payload) == {
                "electorate_rule",
                "adoption_majority_rule",
                "challenge_majority_rule",
                "adoption_margin",
            }
            and payload.get("electorate_rule") == "eligible_named_and_cohort_members"
            and _closed_string(
                payload.get("adoption_majority_rule"),
                {"strict_yes", "two_thirds_yes"},
            )
            and payload.get("challenge_majority_rule") == "strict_challenger"
            and payload.get("adoption_margin") is None
        )
    if hook_kind == "command.flagship_change_rule":
        return (
            set(payload) == {
                "immediate_danger_authority",
                "ordinary_attack_authority",
                "pursuit_authority",
                "flagship_change_authority",
            }
            and payload.get("immediate_danger_authority") == "captain"
            and all(
                _closed_string(
                    payload.get(key),
                    {"captain", "eligible_officer_concurrence"},
                )
                for key in ("ordinary_attack_authority", "pursuit_authority", "flagship_change_authority")
            )
        )
    if hook_kind == "conduct.discipline_rule":
        expected_keys = {"action_id", "enforcement", "severity", "visibility_rule", "restitution_demand"}
        if set(payload) != expected_keys or not _closed_string(
            payload.get("enforcement"),
            {"hard_guard", "breachable"},
        ):
            return False
        if payload["enforcement"] == "breachable":
            return (
                _nonempty_string(payload.get("action_id"))
                and type(payload.get("severity")) is int
                and 1 <= payload["severity"] <= 5
                and _nonempty_string(payload.get("visibility_rule"))
                and payload.get("restitution_demand") == "typed_no_obligation"
            )
        return (
            _nonempty_string(payload.get("action_id"))
            and payload.get("severity") is None
            and payload.get("visibility_rule") is None
            and payload.get("restitution_demand") is None
        )
    return False


def _catalog_hook_valid(definition_id: str, hook_kind: str, payload: Any) -> bool:
    metadata = EXPECTED_DEFINITION_METADATA.get(definition_id)
    return (
        metadata is not None
        and hook_kind == metadata[2]
        and _hook_payload_shape_valid(hook_kind, payload)
        and payload == EXPECTED_HOOK_PAYLOADS.get(definition_id)
    )


def _validate_consumed_definition(
    definition_id: str,
    definition: Any,
    fixture_id: str,
    transaction_id: str,
) -> List[str]:
    """Validate a resolver-consumed definition before aggregating or copying it."""
    diagnostics: List[str] = []
    if not isinstance(definition, dict) or set(definition) != ARTICLE_DEFINITION_KEYS:
        return [
            _artifact_diagnostic(
                "ARTICLE_CATALOG_INVALID",
                fixture_id,
                transaction_id,
                f"definition={definition_id} closed schema invalid",
            )
        ]
    metadata = EXPECTED_DEFINITION_METADATA.get(definition_id)
    if metadata is None:
        return [
            _artifact_diagnostic(
                "ARTICLE_CATALOG_INVALID",
                fixture_id,
                transaction_id,
                f"definition={definition_id} unknown",
            )
        ]
    lineage_id, category, expected_hook_kind = metadata
    if (
        definition.get("id") != definition_id
        or type(definition.get("schema_version")) is not int
        or definition.get("schema_version") != 1
        or type(definition.get("definition_version")) is not int
        or definition.get("definition_version") != 1
        or definition.get("lineage_id") != lineage_id
        or definition.get("category") != category
        or definition.get("historical_posture") != "fictional_composite"
    ):
        diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_CATALOG_INVALID",
                fixture_id,
                transaction_id,
                f"definition={definition_id} locked metadata invalid",
            )
        )
    for key in ("capabilities_provided", "capabilities_required"):
        capabilities = definition.get(key)
        if (
            not isinstance(capabilities, list)
            or any(not isinstance(value, str) for value in capabilities)
            or len(capabilities) != len(set(capabilities))
            or capabilities != sorted(capabilities)
            or any(value not in KNOWN_CAPABILITIES for value in capabilities)
        ):
            diagnostics.append(
                _artifact_diagnostic(
                    "ARTICLE_CATALOG_INVALID",
                    fixture_id,
                    transaction_id,
                    f"definition={definition_id} {key} invalid",
                )
            )
    hooks = definition.get("hooks")
    if not isinstance(hooks, list) or len(hooks) != 1:
        diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_HOOK_INVALID",
                fixture_id,
                transaction_id,
                f"definition={definition_id} singleton hook invalid",
            )
        )
        return diagnostics
    hook = hooks[0]
    if not isinstance(hook, dict) or set(hook) != {"kind", "payload"}:
        diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_HOOK_INVALID",
                fixture_id,
                transaction_id,
                f"definition={definition_id} typed hook invalid",
            )
        )
        return diagnostics
    hook_kind = hook.get("kind")
    if (
        hook_kind != expected_hook_kind
        or HOOK_OWNERS.get(hook_kind) != category
        or not _catalog_hook_valid(definition_id, hook_kind, hook.get("payload"))
    ):
        diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_HOOK_INVALID",
                fixture_id,
                transaction_id,
                f"definition={definition_id} hook kind or typed payload invalid",
            )
        )
    return diagnostics


def verify_article_catalog(path: Path, rules: Dict[str, Any]) -> List[str]:
    """Validate the separate locked ten-definition Article catalog."""
    catalog, diagnostics = load_json(Path(path))
    if diagnostics:
        return diagnostics
    fixture_id = "article-definitions"
    transaction_id = "catalog"
    if not isinstance(catalog, dict):
        return [_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "root must be object")]
    if set(catalog) != CATALOG_ROOT_KEYS:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "closed root keys differ"))
    if type(catalog.get("schema_version")) is not int or catalog.get("schema_version") != 1:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "schema_version must equal 1"))
    known_capabilities = catalog.get("known_capabilities")
    if known_capabilities != ["eligible_officer_concurrence"]:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "known capability vocabulary differs"))
    if catalog.get("baseline_definition_ids") != BASELINE_DEFINITION_IDS:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "baseline definition IDs differ"))
    if catalog.get("amendment_successors") != AMENDMENT_SUCCESSORS:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "closed directional successors differ"))

    definitions = catalog.get("definitions")
    if not isinstance(definitions, list):
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "definitions must be array"))
        return _artifact_sort(diagnostics)
    definition_ids = [item.get("id") for item in definitions if isinstance(item, dict)]
    if definition_ids != LOCKED_DEFINITION_IDS or len(set(value for value in definition_ids if isinstance(value, str))) != 10:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "locked definition IDs or order differ"))
    lineage_categories: Dict[str, Set[str]] = {}
    category_counts = {category: 0 for category in CATEGORIES}
    hook_owners = {hook.get("id"): hook.get("owner_category") for hook in rules.get("hooks", []) if isinstance(hook, dict)}
    known_capability_set = set(known_capabilities) if isinstance(known_capabilities, list) else set()
    for index, definition in enumerate(definitions):
        path_detail = f"definitions[{index}]"
        if not isinstance(definition, dict) or set(definition) != ARTICLE_DEFINITION_KEYS:
            diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} closed keys differ"))
            continue
        definition_id = definition.get("id")
        metadata = EXPECTED_DEFINITION_METADATA.get(definition_id)
        if metadata is None:
            diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} unknown definition"))
            continue
        lineage_id, category, expected_hook = metadata
        if (
            type(definition.get("schema_version")) is not int
            or definition.get("schema_version") != 1
            or type(definition.get("definition_version")) is not int
            or definition.get("definition_version") != 1
            or definition.get("historical_posture") != "fictional_composite"
            or definition.get("lineage_id") != lineage_id
            or definition.get("category") != category
        ):
            diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} locked metadata differs"))
        category_counts[category] += 1
        actual_lineage = definition.get("lineage_id")
        if isinstance(actual_lineage, str):
            actual_category = definition.get("category")
            if isinstance(actual_category, str):
                lineage_categories.setdefault(actual_lineage, set()).add(actual_category)
        for capability_key in ("capabilities_provided", "capabilities_required"):
            capabilities = definition.get(capability_key)
            if (
                not isinstance(capabilities, list)
                or any(not isinstance(value, str) for value in capabilities)
                or len(capabilities) != len(set(capabilities))
                or capabilities != sorted(capabilities)
                or any(value not in known_capability_set for value in capabilities)
            ):
                diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail}.{capability_key} invalid"))
        hooks = definition.get("hooks")
        if not isinstance(hooks, list) or len(hooks) != 1:
            diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_INVALID", fixture_id, transaction_id, f"{path_detail} must provide one singleton hook"))
            continue
        hook = hooks[0]
        if not isinstance(hook, dict) or set(hook) != {"kind", "payload"}:
            diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_INVALID", fixture_id, transaction_id, f"{path_detail}.hooks[0] closed tagged union differs"))
            continue
        hook_kind = hook.get("kind")
        if hook_kind != expected_hook or hook_owners.get(hook_kind) != category:
            diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_INVALID", fixture_id, transaction_id, f"{path_detail} foreign or unknown hook"))
        elif not _hook_payload_shape_valid(hook_kind, hook.get("payload")):
            diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_INVALID", fixture_id, transaction_id, f"{path_detail} typed hook payload invalid"))
        elif not _catalog_hook_valid(definition_id, hook_kind, hook.get("payload")):
            diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} locked prototype payload differs"))
    if category_counts != {category: 2 for category in CATEGORIES}:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "expected two definitions per category"))
    if any(len(categories) != 1 for categories in lineage_categories.values()):
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "lineage reused across categories"))
    return _artifact_sort(diagnostics)


def verify_conflict_matrix(
    path: Path,
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
) -> List[str]:
    """Validate the complete symmetric prototype conflict matrix."""
    del rules
    matrix, diagnostics = load_json(Path(path))
    if diagnostics:
        return diagnostics
    fixture_id = "conflict-matrix"
    transaction_id = "matrix"
    if not isinstance(matrix, dict) or set(matrix) != {"schema_version", "definition_ids", "classifications", "capability_requirements"}:
        return [_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, "closed root keys differ")]
    if type(matrix.get("schema_version")) is not int or matrix.get("schema_version") != 1:
        diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, "schema_version must equal 1"))
    if matrix.get("definition_ids") != LOCKED_DEFINITION_IDS or set(definitions) != set(LOCKED_DEFINITION_IDS):
        diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, "definition axes differ"))
    if matrix.get("capability_requirements") != []:
        diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, "capability requirements differ"))
    rows = matrix.get("classifications")
    if not isinstance(rows, dict) or list(rows) != LOCKED_DEFINITION_IDS:
        diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, "row IDs or order differ"))
        return _artifact_sort(diagnostics)
    for row_id in LOCKED_DEFINITION_IDS:
        row = rows.get(row_id)
        if not isinstance(row, dict) or list(row) != LOCKED_DEFINITION_IDS:
            diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, f"row={row_id} column IDs or order differ"))
            continue
        for column_id in LOCKED_DEFINITION_IDS:
            cell = row.get(column_id)
            if row_id == column_id:
                expected = "self"
            elif definitions.get(row_id, {}).get("category") == definitions.get(column_id, {}).get("category"):
                expected = "incompatible"
            elif {row_id, column_id} == {"article.governance.entrenched.v1", "article.command.captains_danger.v1"}:
                expected = "incompatible"
            else:
                expected = "compatible"
            if cell != expected:
                diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, f"cell={row_id}/{column_id} expected={expected}"))
            reverse = rows.get(column_id)
            if isinstance(reverse, dict) and reverse.get(row_id) != cell:
                diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, f"cell={row_id}/{column_id} asymmetric"))
    return _artifact_sort(diagnostics)


def resolve_article_set(
    article_set: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Resolve a complete five-Article set atomically, or return no partial result."""
    diagnostics: List[str] = []
    fixture_id = "article-set"
    transaction_id = "resolve"
    if not isinstance(article_set, dict) or set(article_set) != ARTICLE_SET_KEYS:
        return None, [_artifact_diagnostic("ARTICLE_SET_INVALID", fixture_id, transaction_id, "closed ArticleSetRevisionV1 keys differ")]
    if (
        type(article_set.get("schema_version")) is not int
        or article_set.get("schema_version") != 1
        or type(article_set.get("revision")) is not int
        or not 0 <= article_set["revision"] <= MAX_I64
    ):
        diagnostics.append(_artifact_diagnostic("ARTICLE_INTEGER_INVALID", fixture_id, transaction_id, "schema version or revision outside bounds"))
    if not _nonempty_string(article_set.get("article_set_id")) or not _nonempty_string(article_set.get("revision_id")):
        diagnostics.append(_artifact_diagnostic("ARTICLE_SET_INVALID", fixture_id, transaction_id, "Article-set identity invalid"))
    cooldowns = article_set.get("category_cooldowns")
    if not isinstance(cooldowns, dict) or set(cooldowns) != set(CATEGORIES):
        diagnostics.append(_artifact_diagnostic("ARTICLE_SET_INVALID", fixture_id, transaction_id, "category cooldown keys differ"))
    else:
        for category, cooldown in cooldowns.items():
            if cooldown is not None and (type(cooldown) is not int or not 0 <= cooldown <= MAX_I64):
                diagnostics.append(_artifact_diagnostic("ARTICLE_INTEGER_INVALID", fixture_id, transaction_id, f"cooldown outside bounds category={category}"))
    if article_set.get("last_resolved_port_call_id") is not None and not _nonempty_string(article_set.get("last_resolved_port_call_id")):
        diagnostics.append(_artifact_diagnostic("ARTICLE_SET_INVALID", fixture_id, transaction_id, "last resolved port-call identity invalid"))
    instances = article_set.get("instances")
    if not isinstance(instances, list) or len(instances) != 5:
        return None, [_artifact_diagnostic("ARTICLE_SET_INCOMPLETE", fixture_id, transaction_id, "exactly five instances required")]
    if not isinstance(definitions, dict):
        return None, [
            _artifact_diagnostic(
                "ARTICLE_CATALOG_INVALID",
                fixture_id,
                transaction_id,
                "definition lookup must be object",
            )
        ]

    consumed_definition_ids: Set[str] = set()
    for instance in instances:
        if not isinstance(instance, dict) or set(instance) != ARTICLE_INSTANCE_KEYS:
            diagnostics.append(
                _artifact_diagnostic(
                    "ARTICLE_SET_INVALID",
                    fixture_id,
                    transaction_id,
                    "instance closed keys differ",
                )
            )
            continue
        definition_id = instance.get("article_definition_id")
        if not _nonempty_string(definition_id):
            diagnostics.append(
                _artifact_diagnostic(
                    "ARTICLE_SET_INVALID",
                    fixture_id,
                    transaction_id,
                    "instance definition identity invalid",
                )
            )
            continue
        consumed_definition_ids.add(definition_id)
    for definition_id in sorted(consumed_definition_ids):
        diagnostics.extend(
            _validate_consumed_definition(
                definition_id,
                definitions.get(definition_id),
                fixture_id,
                transaction_id,
            )
        )
    if diagnostics:
        return None, _artifact_sort(diagnostics)

    by_category: Dict[str, Dict[str, Any]] = {}
    providers: Dict[str, str] = {}
    instance_ids: Set[str] = set()
    provided_capabilities: Set[str] = set()
    required_capabilities: Set[str] = set()
    selected_ids: List[str] = []
    for instance in instances:
        if not isinstance(instance, dict) or set(instance) != ARTICLE_INSTANCE_KEYS:
            diagnostics.append(_artifact_diagnostic("ARTICLE_SET_INVALID", fixture_id, transaction_id, "instance closed keys differ"))
            continue
        if (
            not _nonempty_string(instance.get("article_instance_id"))
            or not _nonempty_string(instance.get("adoption_transaction_id"))
            or type(instance.get("adopted_watch")) is not int
            or not 0 <= instance["adopted_watch"] <= MAX_I64
        ):
            diagnostics.append(_artifact_diagnostic("ARTICLE_INTEGER_INVALID", fixture_id, transaction_id, "instance identity or adopted Watch invalid"))
        instance_id = instance.get("article_instance_id")
        if isinstance(instance_id, str):
            if instance_id in instance_ids:
                diagnostics.append(_artifact_diagnostic("ARTICLE_ID_DUPLICATE", fixture_id, transaction_id, f"article_instance_id={instance_id}"))
            instance_ids.add(instance_id)
        definition_id = instance.get("article_definition_id")
        definition = definitions.get(definition_id)
        category = instance.get("category")
        if (
            definition is None
            or type(instance.get("definition_version")) is not int
            or instance.get("definition_version") != definition.get("definition_version")
            or category != definition.get("category")
            or category not in CATEGORIES
        ):
            diagnostics.append(_artifact_diagnostic("ARTICLE_SET_INVALID", fixture_id, transaction_id, f"definition/category/version mismatch id={definition_id}"))
            continue
        if category in by_category:
            diagnostics.append(_artifact_diagnostic("ARTICLE_SET_INCOMPLETE", fixture_id, transaction_id, f"duplicate category={category}"))
        by_category[category] = instance
        selected_ids.append(definition_id)
        provided_capabilities.update(definition.get("capabilities_provided", []))
        required_capabilities.update(definition.get("capabilities_required", []))
        definition_hooks = definition.get("hooks")
        if not isinstance(definition_hooks, list) or len(definition_hooks) != 1:
            diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_INVALID", fixture_id, transaction_id, f"definition={definition_id} must provide one hook"))
            definition_hooks = []
        for hook in definition_hooks:
            hook_kind = hook.get("kind") if isinstance(hook, dict) else None
            if not isinstance(hook_kind, str) or HOOK_OWNERS.get(hook_kind) != category:
                diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_INVALID", fixture_id, transaction_id, f"definition={definition_id} foreign or unknown hook"))
            elif hook_kind in providers:
                diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_COLLISION", fixture_id, transaction_id, f"hook={hook_kind}"))
            else:
                providers[hook_kind] = definition_id
    if set(by_category) != set(CATEGORIES):
        diagnostics.append(_artifact_diagnostic("ARTICLE_SET_INCOMPLETE", fixture_id, transaction_id, "one instance per category required"))
    if set(providers) != set(HOOK_OWNERS):
        diagnostics.append(_artifact_diagnostic("ARTICLE_HOOK_INVALID", fixture_id, transaction_id, "exactly one owned singleton hook per category required"))
    missing_capabilities = sorted(required_capabilities - provided_capabilities)
    for capability in missing_capabilities:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CAPABILITY_UNSATISFIED", fixture_id, transaction_id, f"capability={capability}"))
    rows = matrix.get("classifications") if isinstance(matrix, dict) else None
    if not isinstance(rows, dict):
        diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, "matrix classifications missing"))
    else:
        for left_index, left_id in enumerate(sorted(selected_ids)):
            for right_id in sorted(selected_ids)[left_index + 1 :]:
                left_row = rows.get(left_id)
                right_row = rows.get(right_id)
                left_cell = left_row.get(right_id) if isinstance(left_row, dict) else None
                right_cell = right_row.get(left_id) if isinstance(right_row, dict) else None
                if not _closed_string(left_cell, {"compatible", "incompatible"}) or right_cell != left_cell:
                    diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, f"pair={left_id}/{right_id} missing invalid or asymmetric"))
                elif left_cell == "incompatible":
                    diagnostics.append(_artifact_diagnostic("ARTICLE_SET_CONFLICT", fixture_id, transaction_id, f"pair={left_id}/{right_id}"))
    if diagnostics:
        return None, _artifact_sort(diagnostics)
    ordered_instances = [copy.deepcopy(by_category[category]) for category in CATEGORIES]
    resolved_hooks = []
    for instance in ordered_instances:
        definition = definitions[instance["article_definition_id"]]
        for hook_index, hook in enumerate(definition["hooks"]):
            resolved_hooks.append(
                {
                    "article_instance_id": instance["article_instance_id"],
                    "article_definition_id": definition["id"],
                    "category": definition["category"],
                    "hook_kind": hook["kind"],
                    "hook_index": hook_index,
                    "payload": copy.deepcopy(hook["payload"]),
                }
            )
    canonical_set = copy.deepcopy(article_set)
    canonical_set["instances"] = ordered_instances
    return {"article_set": canonical_set, "resolved_hooks": resolved_hooks}, []


def _projection_diagnostic(code: str, identity: Any, detail: str) -> str:
    fixture_id = identity if _nonempty_string(identity) else "projection"
    return _artifact_diagnostic(code, fixture_id, "project", detail)


def _validate_article_snapshot(snapshot: Any) -> List[str]:
    """Validate the exact authored ArticleSetSnapshotV1 projection boundary."""
    identity = snapshot.get("snapshot_id") if isinstance(snapshot, dict) else "snapshot"
    errors: List[str] = []
    if not isinstance(snapshot, dict) or set(snapshot) != ARTICLE_SNAPSHOT_KEYS:
        return [_projection_diagnostic("ARTICLE_SNAPSHOT_INVALID", identity, "closed snapshot keys differ")]
    if (
        type(snapshot.get("schema_version")) is not int
        or snapshot.get("schema_version") != 1
        or type(snapshot.get("article_set_revision")) is not int
        or not 0 <= snapshot["article_set_revision"] <= MAX_I64
        or type(snapshot.get("captured_watch")) is not int
        or not 0 <= snapshot["captured_watch"] <= MAX_I64
    ):
        errors.append(_projection_diagnostic("ARTICLE_INTEGER_INVALID", identity, "snapshot version revision or Watch invalid"))
    for key in (
        "snapshot_id",
        "article_set_id",
        "article_set_revision_id",
        "source_transaction_id",
    ):
        if not _nonempty_string(snapshot.get(key)):
            errors.append(_projection_diagnostic("ARTICLE_SNAPSHOT_INVALID", identity, f"field={key} identity invalid"))
    instance_ids = snapshot.get("ordered_article_instance_ids")
    if (
        not isinstance(instance_ids, list)
        or len(instance_ids) != 5
        or any(not _nonempty_string(value) for value in instance_ids)
        or len(set(instance_ids)) != 5
    ):
        errors.append(_projection_diagnostic("ARTICLE_SNAPSHOT_INVALID", identity, "ordered Article instance IDs invalid"))
        instance_ids = []

    hooks = snapshot.get("resolved_hooks")
    hook_lookup: Dict[Tuple[str, int], Dict[str, Any]] = {}
    if not isinstance(hooks, list) or len(hooks) != 5:
        errors.append(_projection_diagnostic("ARTICLE_HOOK_INVALID", identity, "exactly five resolved hooks required"))
        hooks = []
    expected_hook_order = sorted(
        hooks,
        key=lambda item: (
            CATEGORIES.index(item.get("category"))
            if isinstance(item, dict) and item.get("category") in CATEGORIES
            else len(CATEGORIES),
            item.get("article_instance_id", "")
            if isinstance(item, dict) and isinstance(item.get("article_instance_id"), str)
            else "",
            item.get("hook_index", MAX_I64) if isinstance(item, dict) and type(item.get("hook_index")) is int else MAX_I64,
        ),
    )
    if hooks != expected_hook_order:
        errors.append(_projection_diagnostic("ARTICLE_HOOK_INVALID", identity, "resolved hook order differs"))
    if instance_ids and [
        hook.get("article_instance_id") if isinstance(hook, dict) else None
        for hook in hooks
    ] != instance_ids:
        errors.append(_projection_diagnostic("ARTICLE_SNAPSHOT_INVALID", identity, "ordered Article instance IDs differ from canonical hook order"))
    seen_hook_kinds: Set[str] = set()
    for hook in hooks:
        if not isinstance(hook, dict) or set(hook) != RESOLVED_HOOK_KEYS:
            errors.append(_projection_diagnostic("ARTICLE_HOOK_INVALID", identity, "resolved hook closed keys differ"))
            continue
        instance_id = hook.get("article_instance_id")
        definition_id = hook.get("article_definition_id")
        category = hook.get("category")
        hook_kind = hook.get("hook_kind")
        hook_index = hook.get("hook_index")
        if (
            not _nonempty_string(instance_id)
            or instance_id not in instance_ids
            or not _nonempty_string(definition_id)
            or category not in CATEGORIES
            or not isinstance(hook_kind, str)
            or HOOK_OWNERS.get(hook_kind) != category
            or type(hook_index) is not int
            or hook_index != 0
            or EXPECTED_DEFINITION_METADATA.get(definition_id, (None, None, None))[1] != category
            or not _catalog_hook_valid(definition_id, hook_kind, hook.get("payload"))
        ):
            errors.append(_projection_diagnostic("ARTICLE_HOOK_INVALID", identity, f"hook={hook_kind} typed binding invalid"))
            continue
        if hook_kind in seen_hook_kinds:
            errors.append(_projection_diagnostic("ARTICLE_HOOK_COLLISION", identity, f"hook={hook_kind}"))
        seen_hook_kinds.add(hook_kind)
        hook_lookup[(instance_id, hook_index)] = hook
    if seen_hook_kinds != set(HOOK_OWNERS):
        errors.append(_projection_diagnostic("ARTICLE_HOOK_INVALID", identity, "zero or multiple active writers"))

    sources = snapshot.get("term_sources")
    if not isinstance(sources, list):
        errors.append(_projection_diagnostic("ARTICLE_TERM_SOURCE_INVALID", identity, "term sources must be array"))
        sources = []
    if sources != sorted(
        sources,
        key=lambda item: item.get("semantic_term_id", "")
        if isinstance(item, dict) and isinstance(item.get("semantic_term_id"), str)
        else "",
    ):
        errors.append(_projection_diagnostic("ARTICLE_TERM_SOURCE_INVALID", identity, "term source order differs"))
    source_ids: Set[str] = set()
    semantic_ids: Set[str] = set()
    for source in sources:
        if not isinstance(source, dict) or set(source) != TERM_SOURCE_KEYS:
            errors.append(_projection_diagnostic("ARTICLE_TERM_SOURCE_INVALID", identity, "term source closed keys differ"))
            continue
        source_id = source.get("term_source_id")
        semantic_id = source.get("semantic_term_id")
        hook_index = source.get("hook_index")
        hook = hook_lookup.get((source.get("article_instance_id"), hook_index)) if type(hook_index) is int else None
        if (
            not _nonempty_string(source_id)
            or not _nonempty_string(semantic_id)
            or type(hook_index) is not int
            or hook_index < 0
            or hook is None
            or source.get("article_definition_id") != hook.get("article_definition_id")
            or hook.get("hook_kind") != SEMANTIC_TERM_HOOKS.get(semantic_id)
        ):
            errors.append(_projection_diagnostic("ARTICLE_TERM_SOURCE_INVALID", identity, f"term={semantic_id} binding invalid"))
            continue
        if source_id in source_ids or semantic_id in semantic_ids:
            errors.append(_projection_diagnostic("ARTICLE_TERM_SOURCE_INVALID", identity, f"term={semantic_id} duplicate identity or term"))
        source_ids.add(source_id)
        semantic_ids.add(semantic_id)
    if semantic_ids != REQUIRED_SEMANTIC_TERMS:
        errors.append(_projection_diagnostic("ARTICLE_TERM_SOURCE_INVALID", identity, "required semantic term coverage differs"))
    return _artifact_sort(errors)


def _snapshot_hook(snapshot: Dict[str, Any], hook_kind: str) -> Optional[Dict[str, Any]]:
    matches = [
        hook
        for hook in snapshot.get("resolved_hooks", [])
        if isinstance(hook, dict) and hook.get("hook_kind") == hook_kind
    ]
    return matches[0] if len(matches) == 1 else None


def _snapshot_has_sources(snapshot: Dict[str, Any], semantic_terms: Set[str], hook: Dict[str, Any]) -> bool:
    sources = [
        item
        for item in snapshot.get("term_sources", [])
        if isinstance(item, dict)
        and isinstance(item.get("semantic_term_id"), str)
        and item.get("semantic_term_id") in semantic_terms
    ]
    return (
        len(sources) == len(semantic_terms)
        and {item.get("semantic_term_id") for item in sources} == semantic_terms
        and all(
            item.get("article_instance_id") == hook.get("article_instance_id")
            and item.get("article_definition_id") == hook.get("article_definition_id")
            and item.get("hook_index") == hook.get("hook_index")
            for item in sources
        )
    )


def _context_identity_errors(
    values: List[Tuple[str, Any]], fixture_id: Any
) -> List[str]:
    errors: List[str] = []
    seen: Dict[str, str] = {}
    for role, value in values:
        if not _nonempty_string(value):
            errors.append(_projection_diagnostic("ARTICLE_PROJECTION_CONTEXT_INVALID", fixture_id, f"role={role} identity invalid"))
        elif value in seen:
            errors.append(_projection_diagnostic("ARTICLE_PROJECTION_ID_INVALID", fixture_id, f"roles={seen[value]}/{role} reuse one opaque ID"))
        else:
            seen[value] = role
    return errors


def project_economy_terms(
    snapshot: Dict[str, Any], context: Dict[str, Any]
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Compile one canonical Article snapshot into the locked Week 2 economy shape."""
    errors = _validate_article_snapshot(snapshot)
    snapshot_value = snapshot if isinstance(snapshot, dict) else {}
    identity = context.get("legacy_snapshot_id") if isinstance(context, dict) else "economy-projection"
    if not isinstance(context, dict) or set(context) != ECONOMY_CONTEXT_KEYS:
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_CONTEXT_INVALID", identity, "closed EconomyProjectionContextV1 keys differ"))
        return None, _artifact_sort(errors)
    errors.extend(
        _context_identity_errors(
            [
                ("legacy_snapshot_id", context.get("legacy_snapshot_id")),
                ("legacy_source_article_id", context.get("legacy_source_article_id")),
                ("boundary_occurrence_id", context.get("boundary_occurrence_id")),
                ("ledger_account_id", context.get("ledger_account_id")),
                ("article_snapshot_id", context.get("article_snapshot_id")),
                ("article_set_revision_id", context.get("article_set_revision_id")),
            ],
            identity,
        )
    )
    if (
        type(context.get("schema_version")) is not int
        or context.get("schema_version") != 1
        or type(context.get("captured_watch")) is not int
        or not 0 <= context["captured_watch"] <= MAX_I64
        or context.get("captured_watch") != snapshot_value.get("captured_watch")
        or context.get("article_snapshot_id") != snapshot_value.get("snapshot_id")
        or context.get("article_set_revision_id") != snapshot_value.get("article_set_revision_id")
    ):
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_BINDING_INVALID", identity, "snapshot revision boundary or Watch binding differs"))
    hook = _snapshot_hook(snapshot_value, "economy.reserve_rule")
    source_terms = {"economy.reserve_basis_points", "economy.claimant_role_share_units"}
    if hook is None or not _snapshot_has_sources(snapshot_value, source_terms, hook):
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_SOURCE_INVALID", identity, "economy writer or term source missing"))
    roster = context.get("claimant_roster")
    if not isinstance(roster, list) or not roster:
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_ROSTER_INVALID", identity, "claimant roster must be nonempty ordered array"))
        roster = []
    claimant_ids: Set[str] = set()
    previous_id: Optional[str] = None
    for claimant in roster:
        if not isinstance(claimant, dict) or set(claimant) != {"claimant_id", "destination_account_id", "role"}:
            errors.append(_projection_diagnostic("ARTICLE_PROJECTION_ROSTER_INVALID", identity, "claimant closed keys differ"))
            continue
        claimant_id = claimant.get("claimant_id")
        destination = claimant.get("destination_account_id")
        role = claimant.get("role")
        if (
            not _nonempty_string(claimant_id)
            or claimant_id in claimant_ids
            or previous_id is not None and claimant_id <= previous_id
            or not isinstance(role, str)
            or role not in {"ordinary", "captain", "quartermaster", "other_officer"}
            or not isinstance(destination, str)
            or destination not in {"crew.distributed_shares", "captain.personal_share"}
            or (role == "captain") != (destination == "captain.personal_share")
        ):
            errors.append(_projection_diagnostic("ARTICLE_PROJECTION_ROSTER_INVALID", identity, f"claimant={claimant_id} malformed duplicate unordered or role/destination mismatch"))
        if _nonempty_string(claimant_id):
            claimant_ids.add(claimant_id)
            previous_id = claimant_id
    payload = hook.get("payload") if isinstance(hook, dict) else None
    role_units = payload.get("role_share_units") if isinstance(payload, dict) else None
    if not isinstance(role_units, dict):
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_SOURCE_INVALID", identity, "role units missing"))
    if errors:
        return None, _artifact_sort(errors)
    projection = {
        "snapshot_id": context["legacy_snapshot_id"],
        "source_article_id": context["legacy_source_article_id"],
        "reserve_rule": {
            "kind": "percentage_floor",
            "basis_points": payload["reserve_basis_points"],
        },
        "claimants": [
            {
                "claimant_id": claimant["claimant_id"],
                "destination_account_id": claimant["destination_account_id"],
                "share_units": role_units[claimant["role"]],
            }
            for claimant in roster
        ],
        "vote_override": None,
    }
    return copy.deepcopy(projection), []


def project_formal_vote_terms(
    snapshot: Dict[str, Any], context: Dict[str, Any]
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Compile one canonical Article snapshot into the locked Week 2 politics shape."""
    errors = _validate_article_snapshot(snapshot)
    snapshot_value = snapshot if isinstance(snapshot, dict) else {}
    identity = context.get("legacy_projection_id") if isinstance(context, dict) else "politics-projection"
    if not isinstance(context, dict) or set(context) != POLITICS_CONTEXT_KEYS:
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_CONTEXT_INVALID", identity, "closed FormalVoteProjectionContextV1 keys differ"))
        return None, _artifact_sort(errors)
    errors.extend(
        _context_identity_errors(
            [
                ("legacy_projection_id", context.get("legacy_projection_id")),
                ("boundary_occurrence_id", context.get("boundary_occurrence_id")),
                ("challenge_id", context.get("challenge_id")),
                ("article_snapshot_id", context.get("article_snapshot_id")),
                ("article_set_revision_id", context.get("article_set_revision_id")),
            ],
            identity,
        )
    )
    if (
        type(context.get("schema_version")) is not int
        or context.get("schema_version") != 1
        or type(context.get("captured_watch")) is not int
        or not 0 <= context["captured_watch"] <= MAX_I64
        or context.get("captured_watch") != snapshot_value.get("captured_watch")
        or context.get("article_snapshot_id") != snapshot_value.get("snapshot_id")
        or context.get("article_set_revision_id") != snapshot_value.get("article_set_revision_id")
    ):
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_BINDING_INVALID", identity, "snapshot revision challenge boundary or Watch binding differs"))
    hook = _snapshot_hook(snapshot_value, "politics.electorate_rule")
    source_terms = {"politics.challenge_electorate_rule", "politics.challenge_majority_rule"}
    if hook is None or not _snapshot_has_sources(snapshot_value, source_terms, hook):
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_SOURCE_INVALID", identity, "politics writer or term source missing"))
    payload = hook.get("payload") if isinstance(hook, dict) else None
    if errors:
        return None, _artifact_sort(errors)
    projection = {
        "id": context["legacy_projection_id"],
        "electorate_rule": payload["electorate_rule"],
        "majority_rule": payload["challenge_majority_rule"],
    }
    return copy.deepcopy(projection), []


class _ProjectionBindingRegistry:
    """Cross-call bindings owned by ordered replay, never by public adapters."""

    def __init__(self) -> None:
        self._bindings: Dict[Tuple[str, str], Tuple[Dict[str, Any], Dict[str, Any]]] = {}
        self._contexts: Dict[Tuple[str, str], Dict[str, Any]] = {}

    def bind(
        self,
        namespace: str,
        projection_id: Any,
        snapshot: Any,
        projection: Any,
        fixture_id: str,
        transaction_id: str,
        authority_context: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        if namespace not in {"economy", "politics"} or not _nonempty_string(projection_id):
            return [_artifact_diagnostic("ARTICLE_PROJECTION_ID_INVALID", fixture_id, transaction_id, "namespace or projection ID invalid")]
        key = (namespace, projection_id)
        value = (copy.deepcopy(snapshot), copy.deepcopy(projection))
        previous = self._bindings.get(key)
        if previous is not None and previous != value:
            return [_artifact_diagnostic("ARTICLE_PROJECTION_BINDING_INVALID", fixture_id, transaction_id, f"namespace={namespace} projection_id={projection_id} rebound")]
        if authority_context is not None:
            if not isinstance(authority_context, dict):
                return [_artifact_diagnostic("ARTICLE_PROJECTION_BINDING_INVALID", fixture_id, transaction_id, f"namespace={namespace} projection_id={projection_id} authority context invalid")]
            previous_context = self._contexts.get(key)
            if previous_context is not None and previous_context != authority_context:
                return [_artifact_diagnostic("ARTICLE_PROJECTION_BINDING_INVALID", fixture_id, transaction_id, f"namespace={namespace} projection_id={projection_id} authority context rebound")]
        self._bindings[key] = value
        if authority_context is not None:
            self._contexts[key] = copy.deepcopy(authority_context)
        return []

    def validate_existing(
        self,
        namespace: str,
        projection_id: Any,
        snapshot: Any,
        projection: Any,
        fixture_id: str,
        transaction_id: str,
        authority_context: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        """Validate an activation-time binding without creating a new binding."""
        if namespace not in {"economy", "politics"} or not _nonempty_string(projection_id):
            return [_artifact_diagnostic("ARTICLE_PROJECTION_ID_INVALID", fixture_id, transaction_id, "namespace or projection ID invalid")]
        key = (namespace, projection_id)
        expected = self._bindings.get(key)
        actual = (copy.deepcopy(snapshot), copy.deepcopy(projection))
        context_differs = (
            authority_context is not None
            and self._contexts.get(key) != authority_context
        )
        if expected is None or expected != actual or context_differs:
            return [_artifact_diagnostic("ARTICLE_PROJECTION_BINDING_INVALID", fixture_id, transaction_id, f"namespace={namespace} projection_id={projection_id} is not the locked activation binding")]
        return []


def _article_vote_passes(majority_rule: Any, yes_weight: Any, eligible_weight: Any) -> bool:
    if (
        type(yes_weight) is not int
        or type(eligible_weight) is not int
        or not 0 <= yes_weight <= eligible_weight <= 256
    ):
        return False
    if majority_rule == "strict_yes":
        return yes_weight > eligible_weight - yes_weight
    if majority_rule == "two_thirds_yes":
        return yes_weight * 3 >= eligible_weight * 2
    return False


def _validate_pre_lock_roster(
    roster: Any,
    fixture_id: str,
    transaction_id: str,
    expected_terms_id: Optional[str] = None,
    forbidden_identity_values: Optional[Iterable[Any]] = None,
) -> List[str]:
    """Reuse the canonical weighted named/cohort membership proof."""
    if not isinstance(roster, dict):
        return [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "closed pre-lock roster keys differ")]
    if (
        not _nonempty_string(roster.get("id"))
        or not _nonempty_string(roster.get("article_terms_snapshot_id"))
        or expected_terms_id is not None
        and roster.get("article_terms_snapshot_id") != expected_terms_id
    ):
        return [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "electorate identity or Article authority differs")]
    if any(
        roster.get("id") == value
        for value in (forbidden_identity_values or [])
        if _nonempty_string(value)
    ):
        return [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "electorate identity collides with a bound authority role")]
    proof = roster.get("membership_proof")
    if not isinstance(proof, list):
        return [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "membership proof missing")]
    synthetic_ballots = [
        {
            "id": f"roster_validation_ballot.{index}",
            "voter_id": voter_id,
            "choice": "yes",
        }
        for index, voter_id in enumerate(proof)
    ]
    if _derive_electorate(roster, synthetic_ballots) is None:
        return [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "weighted membership disjointness proof or eligible weight differs")]
    return []


def _validate_economy_lease(
    lease: Dict[str, Any],
    snapshots: Dict[str, Any],
    account_id: Any,
    registry: _ProjectionBindingRegistry,
    fixture_id: str,
    transaction_id: str,
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Recompute the immutable account terms before the division boundary."""
    expected_lease_keys = {
        "article_snapshot_id",
        "article_set_revision",
        "context",
        "projection",
        "divided",
    }
    snapshot_id = lease.get("article_snapshot_id")
    snapshot = snapshots.get(snapshot_id) if _nonempty_string(snapshot_id) else None
    context = lease.get("context")
    errors: List[str] = []
    projection: Optional[Dict[str, Any]] = None
    if set(lease) != expected_lease_keys or not isinstance(snapshot, dict):
        errors.append(
            _artifact_diagnostic(
                "ARTICLE_PROJECTION_BINDING_INVALID",
                fixture_id,
                transaction_id,
                "economy lease shape or locked snapshot differs",
            )
        )
    else:
        projection, projection_errors = project_economy_terms(snapshot, context)
        errors.extend(projection_errors)
        if (
            projection is None
            or projection != lease.get("projection")
            or not isinstance(context, dict)
            or context.get("ledger_account_id") != account_id
        ):
            errors.append(
                _artifact_diagnostic(
                    "ARTICLE_PROJECTION_BINDING_INVALID",
                    fixture_id,
                    transaction_id,
                    "economy lease projection or account authority differs",
                )
            )
        if lease.get("article_set_revision") != snapshot.get("article_set_revision"):
            errors.append(
                _artifact_diagnostic(
                    "ARTICLE_PROJECTION_BINDING_INVALID",
                    fixture_id,
                    transaction_id,
                    "economy lease Article revision differs",
                )
            )
        if projection is not None:
            errors.extend(
                registry.validate_existing(
                    "economy",
                    projection.get("snapshot_id"),
                    snapshot,
                    projection,
                    fixture_id,
                    transaction_id,
                    context,
                )
            )
    return projection, _artifact_sort(errors)


def _validate_formal_vote_lease(
    lease: Dict[str, Any],
    snapshots: Dict[str, Any],
    challenge_id: str,
    registry: _ProjectionBindingRegistry,
    fixture_id: str,
    transaction_id: str,
) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]], List[str]]:
    """Recompute and validate immutable authority for every leased transition."""
    expected_lease_keys = {
        "article_snapshot_id",
        "article_set_revision",
        "context",
        "projection",
        "pre_lock_roster",
        "eligible_weight",
        "stage",
        "outcome",
    }
    snapshot_id = lease.get("article_snapshot_id")
    snapshot = snapshots.get(snapshot_id) if _nonempty_string(snapshot_id) else None
    context = lease.get("context")
    errors: List[str] = []
    projection: Optional[Dict[str, Any]] = None
    if set(lease) != expected_lease_keys or not isinstance(snapshot, dict):
        errors.append(
            _artifact_diagnostic(
                "ARTICLE_PROJECTION_BINDING_INVALID",
                fixture_id,
                transaction_id,
                "formal-vote lease shape or locked snapshot differs",
            )
        )
    else:
        projection, projection_errors = project_formal_vote_terms(snapshot, context)
        errors.extend(projection_errors)
        authority_differs = (
            not isinstance(context, dict)
            or context.get("challenge_id") != challenge_id
        )
        if (
            projection is None
            or projection != lease.get("projection")
            or authority_differs
        ):
            errors.append(
                _artifact_diagnostic(
                    "ARTICLE_PROJECTION_BINDING_INVALID",
                    fixture_id,
                    transaction_id,
                    "formal-vote lease projection or challenge authority differs",
                )
            )
        if lease.get("article_set_revision") != snapshot.get("article_set_revision"):
            errors.append(
                _artifact_diagnostic(
                    "ARTICLE_PROJECTION_BINDING_INVALID",
                    fixture_id,
                    transaction_id,
                    "formal-vote lease Article revision differs",
                )
            )
        if projection is not None:
            errors.extend(
                registry.validate_existing(
                    "politics",
                    projection.get("id"),
                    snapshot,
                    projection,
                    fixture_id,
                    transaction_id,
                    context,
                )
            )
    roster = lease.get("pre_lock_roster")
    errors.extend(
        _validate_pre_lock_roster(
            roster,
            fixture_id,
            transaction_id,
            projection.get("id") if isinstance(projection, dict) else None,
            list(context.values()) + [transaction_id]
            if isinstance(context, dict)
            else [transaction_id],
        )
    )
    if (
        not isinstance(roster, dict)
        or type(lease.get("eligible_weight")) is not int
        or lease.get("eligible_weight") != roster.get("eligible_weight")
        or (
            lease.get("stage") != "resolved"
            and lease.get("outcome") is not None
        )
    ):
        errors.append(
            _artifact_diagnostic(
                "ARTICLE_ELECTORATE_INVALID",
                fixture_id,
                transaction_id,
                "formal-vote lease electorate weight or outcome differs",
            )
        )
    return snapshot, projection, _artifact_sort(errors)


def _derive_formal_ballot_totals(
    ballots: Any,
    roster: Dict[str, Any],
    fixture_id: str,
    transaction_id: str,
) -> Tuple[Optional[Tuple[int, int]], List[str]]:
    if not isinstance(ballots, list) or not ballots:
        return None, [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "formal ballots must be a nonempty array")]
    canonical_ballots: List[Dict[str, Any]] = []
    for ballot in ballots:
        if not isinstance(ballot, dict) or set(ballot) != {"id", "voter_id", "choice"}:
            return None, [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "formal ballot closed keys differ")]
        choice = ballot.get("choice")
        if (
            not _nonempty_string(ballot.get("id"))
            or not _nonempty_string(ballot.get("voter_id"))
            or not isinstance(choice, str)
            or choice not in {"captain", "challenger"}
        ):
            return None, [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, f"ballot voter={ballot.get('voter_id')} invalid")]
        canonical_ballots.append(
            {
                "id": ballot["id"],
                "voter_id": ballot["voter_id"],
                "choice": "yes" if choice == "challenger" else "no",
            }
        )
    if [item.get("voter_id") for item in ballots] != roster.get("membership_proof"):
        return None, [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "formal ballot order differs from membership proof")]
    result = _derive_electorate(roster, canonical_ballots)
    if result is None:
        return None, [_artifact_diagnostic("ARTICLE_ELECTORATE_INVALID", fixture_id, transaction_id, "formal ballots differ from weighted roster proof")]
    _weights, eligible_weight, challenger_weight, _captain_weight = result
    return (eligible_weight, challenger_weight), []


def _normalize_article_violation(
    occurrence: Any,
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Closed Week 3 V1 occurrence to PoliticalFactInstanceV2 overlay."""
    identity = occurrence.get("occurrence_id") if isinstance(occurrence, dict) else "violation"
    errors: List[str] = []
    if not isinstance(occurrence, dict) or set(occurrence) != ARTICLE_VIOLATION_OCCURRENCE_KEYS:
        return None, [_artifact_diagnostic("ARTICLE_VIOLATION_INVALID", str(identity), "normalize", "closed ArticleViolationOccurrenceV1 keys differ")]
    for key in (
        "occurrence_id",
        "article_definition_id",
        "article_instance_id",
        "article_set_revision_id",
        "hook_kind",
        "action_id",
        "actor_id",
        "subject_id",
        "causation_id",
    ):
        if not _nonempty_string(occurrence.get(key)):
            errors.append(_artifact_diagnostic("ARTICLE_VIOLATION_INVALID", str(identity), "normalize", f"field={key} identity invalid"))
    if (
        type(occurrence.get("schema_version")) is not int
        or occurrence.get("schema_version") != 1
        or occurrence.get("source_system") != "articles"
        or occurrence.get("hook_kind") != "conduct.discipline_rule"
        or type(occurrence.get("watch")) is not int
        or not 0 <= occurrence["watch"] <= MAX_I64
        or type(occurrence.get("severity")) is not int
        or not 1 <= occurrence["severity"] <= 5
        or not isinstance(occurrence.get("visibility_rule"), str)
        or occurrence.get("visibility_rule") not in {"public", "witnesses_only", "record_only", "private"}
    ):
        errors.append(_artifact_diagnostic("ARTICLE_VIOLATION_INVALID", str(identity), "normalize", "version source hook numeric or visibility value invalid"))
    witness_ids = occurrence.get("witness_ids")
    evidence_ids = occurrence.get("evidence_ids")
    for field, values in (("witness_ids", witness_ids), ("evidence_ids", evidence_ids)):
        if (
            not isinstance(values, list)
            or any(not _nonempty_string(value) for value in values)
            or len(values) != len(set(values))
            or values != sorted(values)
        ):
            errors.append(_artifact_diagnostic("ARTICLE_VIOLATION_INVALID", str(identity), "normalize", f"field={field} unique ordered IDs required"))
    restitution = occurrence.get("restitution_demand")
    if restitution is not None and (
        not isinstance(restitution, dict)
        or set(restitution) != {"kind", "currency", "amount"}
        or restitution.get("kind") != "typed_no_obligation"
        or restitution.get("currency") != "piece_of_eight"
        or type(restitution.get("amount")) is not int
        or restitution.get("amount") != 0
    ):
        errors.append(_artifact_diagnostic("ARTICLE_VIOLATION_INVALID", str(identity), "normalize", "restitution demand is not the evidence-only typed value"))
    if errors:
        return None, _artifact_sort(errors)
    fact = {
        "schema_version": 2,
        "id": occurrence["occurrence_id"],
        "semantic_fact_id": "ArticleViolationRecorded",
        "source_system": "articles",
        "source_event_id": occurrence["causation_id"],
        "source_sequence": None,
        "watch": occurrence["watch"],
        "actor_id": occurrence["actor_id"],
        "subject_id": occurrence["subject_id"],
        "severity": occurrence["severity"],
        "interpretation": occurrence["action_id"],
        "visibility_rule": occurrence["visibility_rule"],
        "witness_ids": copy.deepcopy(occurrence["witness_ids"]),
        "causation_id": occurrence["causation_id"],
        "article_definition_id": occurrence["article_definition_id"],
        "article_instance_id": occurrence["article_instance_id"],
        "article_set_revision_id": occurrence["article_set_revision_id"],
        "hook_kind": occurrence["hook_kind"],
        "action_id": occurrence["action_id"],
        "evidence_ids": copy.deepcopy(occurrence["evidence_ids"]),
        "restitution_demand": copy.deepcopy(occurrence["restitution_demand"]),
    }
    if set(fact) != POLITICAL_FACT_V2_KEYS:
        return None, [_artifact_diagnostic("ARTICLE_VIOLATION_INVALID", str(identity), "normalize", "PoliticalFactInstanceV2 keys differ")]
    return copy.deepcopy(fact), []


def _derive_violation_receipts(
    fact: Any, receipt_requests: Any, captain_id: Any
) -> Tuple[List[Dict[str, Any]], bool, List[str]]:
    """Validate V2 observation receipts separately from normalization."""
    identity = fact.get("id") if isinstance(fact, dict) else "violation"
    errors: List[str] = []
    fact_lists_valid = all(
        isinstance(fact.get(field), list)
        and all(_nonempty_string(value) for value in fact[field])
        and fact[field] == sorted(fact[field])
        and len(fact[field]) == len(set(fact[field]))
        for field in ("witness_ids", "evidence_ids")
    ) if isinstance(fact, dict) else False
    restitution = fact.get("restitution_demand") if isinstance(fact, dict) else None
    fact_valid = (
        isinstance(fact, dict)
        and set(fact) == POLITICAL_FACT_V2_KEYS
        and fact.get("schema_version") == 2
        and type(fact.get("schema_version")) is int
        and fact.get("semantic_fact_id") == "ArticleViolationRecorded"
        and fact.get("source_system") == "articles"
        and fact.get("source_sequence") is None
        and type(fact.get("watch")) is int
        and 0 <= fact.get("watch", -1) <= MAX_I64
        and type(fact.get("severity")) is int
        and 1 <= fact.get("severity", 0) <= 5
        and isinstance(fact.get("visibility_rule"), str)
        and fact.get("visibility_rule") in {"public", "witnesses_only", "record_only", "private"}
        and all(
            _nonempty_string(fact.get(field))
            for field in (
                "id", "source_event_id", "actor_id", "subject_id", "interpretation",
                "causation_id", "article_definition_id", "article_instance_id",
                "article_set_revision_id", "hook_kind", "action_id",
            )
        )
        and fact.get("hook_kind") == "conduct.discipline_rule"
        and fact.get("interpretation") == fact.get("action_id")
        and fact_lists_valid
        and isinstance(restitution, dict)
        and set(restitution) == {"kind", "currency", "amount"}
        and restitution.get("kind") == "typed_no_obligation"
        and restitution.get("currency") == "piece_of_eight"
        and type(restitution.get("amount")) is int
        and restitution.get("amount") == 0
    )
    if not fact_valid:
        return [], False, [_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", "PoliticalFactInstanceV2 invalid")]
    if not _nonempty_string(captain_id) or not isinstance(receipt_requests, list):
        return [], False, [_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", "captain or receipt requests invalid")]
    receipt_ids: Set[str] = set()
    observer_ids: Set[str] = set()
    receipts: List[Dict[str, Any]] = []
    visibility = fact["visibility_rule"]
    for request in receipt_requests:
        if not isinstance(request, dict) or set(request) != {"receipt_id", "observer_id"}:
            errors.append(_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", "receipt request closed keys differ"))
            continue
        receipt_id = request.get("receipt_id")
        observer_id = request.get("observer_id")
        if (
            not _nonempty_string(receipt_id)
            or not _nonempty_string(observer_id)
            or receipt_id in receipt_ids
            or observer_id in observer_ids
        ):
            errors.append(_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", f"receipt={receipt_id} duplicate or malformed"))
            continue
        eligible = (
            visibility == "public"
            or visibility == "witnesses_only" and observer_id in fact["witness_ids"]
            or visibility == "private" and observer_id in {fact["actor_id"], fact["subject_id"]}
            or visibility == "record_only"
        )
        if not eligible:
            errors.append(_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", f"receipt={receipt_id} duplicate malformed or observer ineligible"))
            continue
        channel = "record" if visibility == "record_only" else "direct"
        player_visible = visibility == "public" or observer_id == captain_id
        receipts.append(
            {
                "id": receipt_id,
                "fact_instance_id": fact["id"],
                "observer_id": observer_id,
                "channel": channel,
                "delivery_watch": fact["watch"],
                "source_id": fact["source_event_id"] if channel == "record" else fact["actor_id"],
                "source_receipt_id": None,
                "player_visible": player_visible,
                "fidelity": 100,
                "claim": {
                    "semantic_fact_id": fact["semantic_fact_id"],
                    "action_id": fact["action_id"],
                },
                "canonical_evidence": True,
            }
        )
        receipt_ids.add(receipt_id)
        observer_ids.add(observer_id)
    return copy.deepcopy(receipts), any(item["player_visible"] for item in receipts), _artifact_sort(errors)


def _evaluate_authored_action(
    snapshot: Dict[str, Any], context: Dict[str, Any], state: Dict[str, Any]
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    """Evaluate the two runtime hook families without directly mutating consumers."""
    before = copy.deepcopy(state)
    snapshot_errors = _validate_article_snapshot(snapshot)
    if snapshot_errors or not isinstance(context, dict):
        return before, [], [], snapshot_errors or [_projection_diagnostic("ARTICLE_ACTION_INVALID", "action", "context must be object")]
    action_id = context.get("action_id")
    command_hook = _snapshot_hook(snapshot, "command.flagship_change_rule")
    discipline_hook = _snapshot_hook(snapshot, "conduct.discipline_rule")
    authority_field = {
        "ordinary_attack": "ordinary_attack_authority",
        "pursuit": "pursuit_authority",
        "flagship_change": "flagship_change_authority",
    }.get(action_id)
    if authority_field is not None and command_hook is not None:
        authority = command_hook["payload"].get(authority_field)
        if (
            context.get("immediate_danger") is not True
            and authority == "eligible_officer_concurrence"
            and not _nonempty_string(context.get("eligible_officer_concurrence_id"))
        ):
            return before, [], [], [_projection_diagnostic("ARTICLE_HARD_GUARD", action_id, "eligible officer concurrence required")]
        return before, [], [], []
    if discipline_hook is not None and action_id == discipline_hook["payload"].get("action_id"):
        if discipline_hook["payload"].get("enforcement") == "hard_guard":
            return before, [], [], [_projection_diagnostic("ARTICLE_HARD_GUARD", action_id, "authored action rejected")]
        occurrence = context.get("occurrence")
        fact, diagnostics = _normalize_article_violation(occurrence)
        return before, [], [fact] if fact is not None else [], diagnostics
    return before, [], [], []


def _state_failure(before: Dict[str, Any], fixture_id: str, transaction_id: str, code: str, detail: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
    return copy.deepcopy(before), [], [_artifact_diagnostic(code, fixture_id, transaction_id, detail)]


def _validate_transaction_matrix(
    matrix: Any,
    definitions: Dict[str, Dict[str, Any]],
    fixture_id: str,
    transaction_id: str,
) -> List[str]:
    """Validate the complete matrix before inspecting a transaction's selected set."""
    diagnostics: List[str] = []
    if not isinstance(matrix, dict) or set(matrix) != {
        "schema_version",
        "definition_ids",
        "classifications",
        "capability_requirements",
    }:
        return [
            _artifact_diagnostic(
                "ARTICLE_CONFLICT_MATRIX_INVALID",
                fixture_id,
                transaction_id,
                "closed matrix root invalid",
            )
        ]
    definition_ids = matrix.get("definition_ids")
    rows = matrix.get("classifications")
    definition_axes_valid = (
        isinstance(definition_ids, list)
        and len(definition_ids) == len(LOCKED_DEFINITION_IDS)
        and all(isinstance(value, str) for value in definition_ids)
        and len(set(definition_ids)) == len(LOCKED_DEFINITION_IDS)
        and set(definition_ids) == set(LOCKED_DEFINITION_IDS)
    )
    definitions_lookup_valid = (
        isinstance(definitions, dict)
        and set(definitions) == set(LOCKED_DEFINITION_IDS)
    )
    if (
        type(matrix.get("schema_version")) is not int
        or matrix.get("schema_version") != 1
        or not definition_axes_valid
        or matrix.get("capability_requirements") != []
        or not isinstance(rows, dict)
        or set(rows) != set(LOCKED_DEFINITION_IDS)
        or not definitions_lookup_valid
    ):
        diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_CONFLICT_MATRIX_INVALID",
                fixture_id,
                transaction_id,
                "complete matrix axes invalid",
            )
        )
        return diagnostics
    for row_id in sorted(LOCKED_DEFINITION_IDS):
        row = rows.get(row_id)
        if not isinstance(row, dict) or set(row) != set(LOCKED_DEFINITION_IDS):
            diagnostics.append(
                _artifact_diagnostic(
                    "ARTICLE_CONFLICT_MATRIX_INVALID",
                    fixture_id,
                    transaction_id,
                    f"row={row_id} incomplete",
                )
            )
            continue
        for column_id in sorted(LOCKED_DEFINITION_IDS):
            cell = row.get(column_id)
            reverse = rows.get(column_id)
            reverse_cell = reverse.get(row_id) if isinstance(reverse, dict) else None
            allowed = {"self"} if row_id == column_id else {"compatible", "incompatible"}
            if not isinstance(cell, str) or cell not in allowed or reverse_cell != cell:
                diagnostics.append(
                    _artifact_diagnostic(
                        "ARTICLE_CONFLICT_MATRIX_INVALID",
                        fixture_id,
                        transaction_id,
                        f"pair={row_id}/{column_id} invalid or asymmetric",
                    )
                )
    return _artifact_sort(diagnostics)


def _collect_existing_identity_values(value: Any) -> Set[str]:
    identities: Set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            if (key == "id" or key.endswith("_id")) and isinstance(child, str):
                identities.add(child)
            identities.update(_collect_existing_identity_values(child))
    elif isinstance(value, list):
        for child in value:
            identities.update(_collect_existing_identity_values(child))
    return identities


def _validate_new_identities(
    before: Dict[str, Any],
    identities: List[Tuple[str, Any]],
    fixture_id: str,
    transaction_id: str,
) -> List[str]:
    diagnostics: List[str] = []
    existing = _collect_existing_identity_values(before)
    seen: Dict[str, str] = {}
    for role, value in identities:
        if not _nonempty_string(value):
            diagnostics.append(
                _artifact_diagnostic(
                    "ARTICLE_ADOPTION_ID_INVALID",
                    fixture_id,
                    transaction_id,
                    f"role={role} expected nonempty string",
                )
            )
            continue
        if value in existing:
            diagnostics.append(
                _artifact_diagnostic(
                    "ARTICLE_ADOPTION_ID_INVALID",
                    fixture_id,
                    transaction_id,
                    f"role={role} identity already exists",
                )
            )
        prior_role = seen.get(value)
        if prior_role is not None:
            diagnostics.append(
                _artifact_diagnostic(
                    "ARTICLE_ADOPTION_ID_INVALID",
                    fixture_id,
                    transaction_id,
                    f"roles={prior_role}/{role} identity collision",
                )
            )
        else:
            seen[value] = role
    return _artifact_sort(diagnostics)


def _event(event_id: str, sequence: int, watch: int, revision_id: str, article_instance_id: Optional[str], kind: str, transaction_id: str) -> Dict[str, Any]:
    return {
        "event_id": event_id,
        "sequence": sequence,
        "watch": watch,
        "revision_id": revision_id,
        "article_instance_id": article_instance_id,
        "kind": kind,
        "transaction_id": transaction_id,
    }


def _derive_electorate(electorate: Any, ballots: Any) -> Optional[Tuple[Dict[str, int], int, int, int]]:
    if not isinstance(electorate, dict) or set(electorate) != {
        "id", "article_terms_snapshot_id", "named_voters", "cohorts", "excluded_members", "eligible_weight", "membership_proof"
    }:
        return None
    named = electorate.get("named_voters")
    cohorts = electorate.get("cohorts")
    excluded = electorate.get("excluded_members")
    if not isinstance(named, list) or not isinstance(cohorts, list) or not isinstance(excluded, list) or not isinstance(ballots, list):
        return None
    weights: Dict[str, int] = {}
    member_ids: Set[str] = set()
    proof: List[str] = []
    for voter in named:
        if (
            not isinstance(voter, dict)
            or set(voter) != {"id", "status", "article_eligible", "weight"}
            or not _nonempty_string(voter.get("id"))
            or voter.get("status") != "active"
            or voter.get("article_eligible") is not True
            or type(voter.get("weight")) is not int
            or not 1 <= voter["weight"] <= 64
            or voter["id"] in member_ids
        ):
            return None
        member_ids.add(voter["id"])
        proof.append(voter["id"])
        weights[voter["id"]] = voter["weight"]
    cohort_ids: Set[str] = set()
    for cohort in cohorts:
        if not isinstance(cohort, dict) or set(cohort) != {"id", "members"} or not _nonempty_string(cohort.get("id")) or cohort["id"] in cohort_ids or not isinstance(cohort.get("members"), list) or not cohort["members"]:
            return None
        cohort_ids.add(cohort["id"])
        cohort_weight = 0
        for member in cohort["members"]:
            if (
                not isinstance(member, dict)
                or set(member) != {"id", "status", "article_eligible", "weight"}
                or not _nonempty_string(member.get("id"))
                or member.get("status") != "active"
                or member.get("article_eligible") is not True
                or type(member.get("weight")) is not int
                or not 1 <= member["weight"] <= 64
                or member["id"] in member_ids
            ):
                return None
            member_ids.add(member["id"])
            cohort_weight += member["weight"]
        weights[cohort["id"]] = cohort_weight
        proof.append(cohort["id"])
    excluded_ids: Set[str] = set()
    for member in excluded:
        if (
            not isinstance(member, dict)
            or set(member) != {"id", "reason"}
            or not _nonempty_string(member.get("id"))
            or not _closed_string(member.get("reason"), EXCLUDED_MEMBER_REASONS)
            or member["id"] in excluded_ids
            or member["id"] in member_ids
        ):
            return None
        excluded_ids.add(member["id"])
    eligible_weight = sum(weights.values())
    if type(electorate.get("eligible_weight")) is not int or electorate["eligible_weight"] != eligible_weight or not 1 <= eligible_weight <= 256 or electorate.get("membership_proof") != proof:
        return None
    choices: Dict[str, str] = {}
    ballot_ids: Set[str] = set()
    for ballot in ballots:
        if (
            not isinstance(ballot, dict)
            or set(ballot) != {"id", "voter_id", "choice"}
            or not _nonempty_string(ballot.get("id"))
            or ballot["id"] in ballot_ids
            or not _nonempty_string(ballot.get("voter_id"))
            or ballot.get("voter_id") not in weights
            or not _closed_string(ballot.get("choice"), {"yes", "no"})
            or ballot["voter_id"] in choices
        ):
            return None
        ballot_ids.add(ballot["id"])
        choices[ballot["voter_id"]] = ballot["choice"]
    if set(choices) != set(weights) or any(isinstance(ballot, dict) and ballot.get("voter_id") in excluded_ids for ballot in ballots):
        return None
    yes_weight = sum(weights[voter_id] for voter_id, choice in choices.items() if choice == "yes")
    no_weight = sum(weights[voter_id] for voter_id, choice in choices.items() if choice == "no")
    return weights, eligible_weight, yes_weight, no_weight


class _ArticleReplayHistory:
    """History owned by one ordered fixture-case replay, never by the pure resolver."""

    def __init__(self, initial_state: Any):
        self.resolved_identity_values: Set[str] = set()
        self.resolved_port_call_ids: Set[str] = set()
        if isinstance(initial_state, dict):
            article_set = initial_state.get("article_set")
            if isinstance(article_set, dict):
                port_call_id = article_set.get("last_resolved_port_call_id")
                if _nonempty_string(port_call_id):
                    self.resolved_port_call_ids.add(port_call_id)


def _replay_identity_roles(submitted_input: Any) -> List[Tuple[str, Any]]:
    """Collect identities that remain consumed after any accepted transaction."""
    if not isinstance(submitted_input, dict):
        return []
    payload = submitted_input.get("payload")
    if not isinstance(payload, dict):
        return [("adoption_input_id", submitted_input.get("id"))]
    identities: List[Tuple[str, Any]] = [
        ("adoption_input_id", submitted_input.get("id")),
        ("transaction_id", payload.get("transaction_id")),
        ("new_revision_id", payload.get("revision_id")),
    ]
    command = submitted_input.get("command")
    if command == "found_article_set":
        article_instance_ids = payload.get("article_instance_ids")
        if isinstance(article_instance_ids, list):
            identities.extend(
                (f"new_article_instance_id[{index}]", value)
                for index, value in enumerate(article_instance_ids)
            )
    elif command == "resolve_article_ballot":
        electorate = payload.get("electorate")
        identities.extend(
            [
                ("proposal_id", payload.get("proposal_id")),
                ("vote_id", payload.get("vote_id")),
                (
                    "electorate_snapshot_id",
                    electorate.get("id") if isinstance(electorate, dict) else None,
                ),
                (
                    "article_terms_snapshot_id",
                    electorate.get("article_terms_snapshot_id")
                    if isinstance(electorate, dict)
                    else None,
                ),
                ("new_article_instance_id", payload.get("article_instance_id")),
            ]
        )
        ballots = payload.get("ballots")
        if isinstance(ballots, list):
            identities.extend(
                (
                    f"ballot_id[{index}]",
                    ballot.get("id") if isinstance(ballot, dict) else None,
                )
                for index, ballot in enumerate(ballots)
            )
    event_ids = payload.get("event_ids")
    if isinstance(event_ids, list):
        identities.extend(
            (f"event_id[{index}]", value) for index, value in enumerate(event_ids)
        )
    return identities


def _resolve_article_transaction_for_replay(
    fixture: Dict[str, Any],
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
    history: _ArticleReplayHistory,
) -> Tuple[Optional[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    """Apply history gates around the stateless public transaction resolver."""
    before = fixture.get("before") if isinstance(fixture, dict) else None
    submitted_input = fixture.get("submitted_input") if isinstance(fixture, dict) else None
    fixture_id = fixture.get("fixture_id", "unknown") if isinstance(fixture, dict) else "unknown"
    payload = submitted_input.get("payload") if isinstance(submitted_input, dict) else None
    transaction_id = (
        payload.get("transaction_id", submitted_input.get("id", "unknown"))
        if isinstance(payload, dict)
        else submitted_input.get("id", "unknown")
        if isinstance(submitted_input, dict)
        else "unknown"
    )
    identities = _replay_identity_roles(submitted_input)
    identity_diagnostics = [
        _artifact_diagnostic(
            "ARTICLE_ADOPTION_ID_INVALID",
            fixture_id,
            transaction_id,
            f"role={role} identity already resolved",
        )
        for role, value in identities
        if isinstance(value, str) and value in history.resolved_identity_values
    ]
    if identity_diagnostics:
        return copy.deepcopy(before), [], _artifact_sort(identity_diagnostics)

    if (
        isinstance(submitted_input, dict)
        and submitted_input.get("command") == "resolve_article_ballot"
        and isinstance(payload, dict)
        and payload.get("surface") == "port_crew_politics"
        and _nonempty_string(payload.get("port_call_id"))
        and payload["port_call_id"] in history.resolved_port_call_ids
    ):
        return _state_failure(
            before,
            fixture_id,
            transaction_id,
            "ARTICLE_ADOPTION_PORT_LIMIT",
            "one Article ballot already resolved in port call history",
        )

    after, events, diagnostics = resolve_article_transaction(
        fixture, rules, definitions, matrix
    )
    if diagnostics:
        return after, events, diagnostics

    history.resolved_identity_values.update(
        value for _role, value in identities if _nonempty_string(value)
    )
    if (
        isinstance(submitted_input, dict)
        and submitted_input.get("command") == "resolve_article_ballot"
        and isinstance(payload, dict)
        and payload.get("surface") == "port_crew_politics"
        and _nonempty_string(payload.get("port_call_id"))
    ):
        history.resolved_port_call_ids.add(payload["port_call_id"])
    return after, events, []


def resolve_article_transaction(
    fixture: Dict[str, Any],
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
) -> Tuple[Optional[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    """Resolve one founding or ballot input against a copied authoritative state."""
    if not isinstance(fixture, dict):
        return None, [], [_artifact_diagnostic("ARTICLE_ADOPTION_INPUT_INVALID", "unknown", "unknown", "transaction root must be object")]
    fixture_id = fixture.get("fixture_id", "unknown")
    before = fixture.get("before")
    submitted_input = fixture.get("submitted_input")
    if not isinstance(before, dict) or not isinstance(submitted_input, dict):
        return copy.deepcopy(before), [], [_artifact_diagnostic("ARTICLE_ADOPTION_INPUT_INVALID", fixture_id, "unknown", "before or submitted input invalid")]
    payload = submitted_input.get("payload")
    transaction_id = payload.get("transaction_id", submitted_input.get("id", "unknown")) if isinstance(payload, dict) else submitted_input.get("id", "unknown")
    command = submitted_input.get("command")
    if not isinstance(payload, dict):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "payload must be object")
    matrix_diagnostics = _validate_transaction_matrix(
        matrix,
        definitions,
        fixture_id,
        transaction_id,
    )
    if matrix_diagnostics:
        return copy.deepcopy(before), [], matrix_diagnostics
    if command == "found_article_set":
        required = {"transaction_id", "article_set_id", "revision_id", "article_instance_ids", "event_ids"}
        before_set = before.get("article_set")
        if set(payload) != required or before.get("surface") != "origin" or not isinstance(before_set, dict) or before_set.get("revision") != 0 or before_set.get("instances") != [] or not isinstance(payload.get("article_instance_ids"), list) or len(payload["article_instance_ids"]) != 5:
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "founding input invalid")
        if (
            not _nonempty_string(payload.get("article_set_id"))
            or payload.get("article_set_id") != before_set.get("article_set_id")
        ):
            return _state_failure(
                before,
                fixture_id,
                transaction_id,
                "ARTICLE_ADOPTION_ID_INVALID",
                "founding Article-set identity invalid",
            )
        founding_identities: List[Tuple[str, Any]] = [
            ("adoption_input_id", submitted_input.get("id")),
            ("transaction_id", payload.get("transaction_id")),
            ("new_revision_id", payload.get("revision_id")),
        ]
        founding_identities.extend(
            (f"new_article_instance_id[{index}]", value)
            for index, value in enumerate(payload.get("article_instance_ids", []))
        )
        event_ids = payload.get("event_ids")
        if isinstance(event_ids, list):
            founding_identities.extend(
                (f"event_id[{index}]", value) for index, value in enumerate(event_ids)
            )
        identity_diagnostics = _validate_new_identities(
            before,
            founding_identities,
            fixture_id,
            transaction_id,
        )
        if identity_diagnostics:
            return copy.deepcopy(before), [], identity_diagnostics
        watch = before.get("watch")
        sequence = before.get("event_sequence")
        if type(watch) is not int or not 0 <= watch <= MAX_I64 or type(sequence) is not int or not 0 <= sequence <= MAX_I64 - 6:
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "watch invalid")
        instances = []
        for index, definition_id in enumerate(BASELINE_DEFINITION_IDS):
            instances.append({
                "article_instance_id": payload["article_instance_ids"][index],
                "article_definition_id": definition_id,
                "definition_version": 1,
                "category": CATEGORIES[index],
                "adopted_watch": watch,
                "adoption_transaction_id": transaction_id,
            })
        article_set = {
            "schema_version": 1,
            "article_set_id": payload["article_set_id"],
            "revision": 1,
            "revision_id": payload["revision_id"],
            "instances": instances,
            "category_cooldowns": {category: None for category in CATEGORIES},
            "last_resolved_port_call_id": None,
        }
        resolved, diagnostics = resolve_article_set(article_set, definitions, matrix)
        if diagnostics or resolved is None:
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_SET_INVALID", "founding complete set invalid")
        after = copy.deepcopy(before)
        after["article_set"] = resolved["article_set"]
        events = []
        event_ids = payload.get("event_ids", [])
        if not isinstance(event_ids, list) or len(event_ids) != 6 or any(not _nonempty_string(value) for value in event_ids) or len(set(event_ids)) != 6:
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "founding event identities invalid")
        for index, instance in enumerate(instances):
            events.append(_event(event_ids[index], sequence + index + 1, watch, payload["revision_id"], instance["article_instance_id"], "ArticleInstanceAdopted", transaction_id))
        events.append(_event(event_ids[5], sequence + 6, watch, payload["revision_id"], None, "ArticleSetFounded", transaction_id))
        after["event_sequence"] = sequence + 6
        return after, events, []
    if command != "resolve_article_ballot":
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "unknown command")

    required = {
        "transaction_id", "proposal_id", "vote_id", "revision_id", "expected_revision", "change_kind",
        "proposed_definition_id", "article_instance_id", "watch", "surface", "port_call_id", "electorate", "ballots", "event_ids"
    }
    change_kind = payload.get("change_kind")
    replacement_required = required | {"replaced_article_instance_id"}
    if change_kind == "replacement" and "replaced_article_instance_id" not in payload:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_TARGET_INVALID", "replacement target is required")
    expected_keys = replacement_required if change_kind == "replacement" else required
    if set(payload) != expected_keys:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "ballot payload closed keys differ")
    electorate = payload.get("electorate")
    ballots = payload.get("ballots")
    ballot_identities: List[Tuple[str, Any]] = [
        ("adoption_input_id", submitted_input.get("id")),
        ("transaction_id", payload.get("transaction_id")),
        ("proposal_id", payload.get("proposal_id")),
        ("vote_id", payload.get("vote_id")),
        ("electorate_snapshot_id", electorate.get("id") if isinstance(electorate, dict) else None),
        (
            "article_terms_snapshot_id",
            electorate.get("article_terms_snapshot_id") if isinstance(electorate, dict) else None,
        ),
        ("new_revision_id", payload.get("revision_id")),
        ("new_article_instance_id", payload.get("article_instance_id")),
    ]
    event_ids = payload.get("event_ids")
    if isinstance(event_ids, list):
        ballot_identities.extend(
            (f"event_id[{index}]", value) for index, value in enumerate(event_ids)
        )
    if isinstance(ballots, list):
        ballot_identities.extend(
            (f"ballot_id[{index}]", ballot.get("id") if isinstance(ballot, dict) else None)
            for index, ballot in enumerate(ballots)
        )
    identity_diagnostics = _validate_new_identities(
        before,
        ballot_identities,
        fixture_id,
        transaction_id,
    )
    if identity_diagnostics:
        return copy.deepcopy(before), [], identity_diagnostics
    current_set = before.get("article_set")
    if (
        not isinstance(current_set, dict)
        or type(payload.get("expected_revision")) is not int
        or type(current_set.get("revision")) is not int
        or not 0 <= current_set["revision"] < MAX_I64
        or payload.get("expected_revision") != current_set.get("revision")
        or type(payload.get("watch")) is not int
        or type(before.get("watch")) is not int
        or not 0 <= before["watch"] <= payload["watch"] <= MAX_I64
        or payload.get("surface") != before.get("surface")
        or not _closed_string(payload.get("surface"), {"origin", "port_crew_politics"})
    ):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "revision surface or Watch mismatch")
    current_resolved, current_diagnostics = resolve_article_set(current_set, definitions, matrix)
    if current_diagnostics or current_resolved is None:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_SET_INVALID", "current complete set invalid")
    current_set = current_resolved["article_set"]
    challenge_stage = before.get("challenge_stage")
    if challenge_stage is not None and not isinstance(challenge_stage, str):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "challenge stage invalid")
    if before.get("proposal_stage") != "ballot_ready" or challenge_stage in rules.get("blocker_stages", []):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_BLOCKED", "proposal or challenge blocks ballot")
    port_call_id = payload.get("port_call_id")
    if payload["surface"] == "origin":
        if port_call_id is not None or before.get("port_call_id") is not None:
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "origin ballot cannot bind a port call")
    elif current_set.get("last_resolved_port_call_id") == port_call_id:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_PORT_LIMIT", "one Article ballot already resolved in port call")
    elif (
        not _nonempty_string(port_call_id)
        or (
            payload["watch"] == before["watch"]
            and port_call_id != before.get("port_call_id")
        )
    ):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_BLOCKED", "port call missing mismatched or already resolved")
    proposed_id = payload.get("proposed_definition_id")
    if not _nonempty_string(proposed_id):
        return _state_failure(
            before,
            fixture_id,
            transaction_id,
            "ARTICLE_ADOPTION_INPUT_INVALID",
            "proposal definition identity invalid",
        )
    proposed = definitions.get(proposed_id)
    proposed_diagnostics = _validate_consumed_definition(
        proposed_id,
        proposed,
        fixture_id,
        transaction_id,
    )
    if proposed_diagnostics:
        return copy.deepcopy(before), [], _artifact_sort(proposed_diagnostics)
    if not _closed_string(change_kind, {"amendment", "replacement"}):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "proposal definition or kind invalid")
    current_instances = current_set.get("instances", [])
    current_by_category = {item.get("category"): item for item in current_instances if isinstance(item, dict)}
    current_instance = current_by_category.get(proposed.get("category"))
    if current_instance is None:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_SET_INVALID", "proposed category is not occupied")
    current_definition_id = current_instance.get("article_definition_id")
    successor_pairs = {(item["from_definition_id"], item["to_definition_id"]) for item in AMENDMENT_SUCCESSORS}
    current_definition = definitions.get(current_definition_id)
    if current_definition is None:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_SET_INVALID", "current definition missing")
    if change_kind == "amendment":
        if (
            current_definition.get("lineage_id") != proposed.get("lineage_id")
            or (current_definition_id, proposed_id) not in successor_pairs
        ):
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_LINEAGE_INVALID", "amendment must name a declared same-lineage successor")
    else:
        target_instance_id = payload.get("replaced_article_instance_id")
        if (
            not _nonempty_string(target_instance_id)
            or target_instance_id != current_instance.get("article_instance_id")
        ):
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_TARGET_INVALID", "replacement target is not the active same-category instance")
        if current_definition.get("lineage_id") == proposed.get("lineage_id"):
            return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_LINEAGE_INVALID", "replacement must change lineage")
    watch = payload["watch"]
    cooldown_watches = rules.get("cooldown_completed_watches")
    if type(watch) is not int or type(cooldown_watches) is not int or watch < 0 or watch > MAX_I64 - cooldown_watches:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "Watch invalid")
    cooldowns = current_set.get("category_cooldowns")
    if not isinstance(cooldowns, dict):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_SET_INVALID", "category cooldowns invalid")
    cooldown = cooldowns.get(proposed["category"])
    if type(cooldown) is int and watch < cooldown:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_COOLDOWN", "category cooldown active")

    prospective = copy.deepcopy(current_set)
    prospective["revision"] = current_set["revision"] + 1
    prospective["revision_id"] = payload["revision_id"]
    replacement_instance = {
        "article_instance_id": payload["article_instance_id"],
        "article_definition_id": proposed_id,
        "definition_version": proposed["definition_version"],
        "category": proposed["category"],
        "adopted_watch": watch,
        "adoption_transaction_id": transaction_id,
    }
    prospective["instances"] = [replacement_instance if item.get("category") == proposed["category"] else copy.deepcopy(item) for item in current_instances]
    resolved, set_diagnostics = resolve_article_set(prospective, definitions, matrix)
    if set_diagnostics or resolved is None:
        conflicts = [
            diagnostic
            for diagnostic in set_diagnostics
            if _diagnostic_code(diagnostic) == "ARTICLE_SET_CONFLICT"
        ]
        if conflicts:
            detail = conflicts[0].split(" detail=", 1)[-1]
            return _state_failure(
                before,
                fixture_id,
                transaction_id,
                "ARTICLE_SET_CONFLICT",
                detail,
            )
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_SET_INVALID", "prospective complete set invalid")
    electorate_result = _derive_electorate(payload.get("electorate"), payload.get("ballots"))
    if electorate_result is None:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_ELECTORATE_INVALID", "invalid accepted pre-vote electorate")
    _weights, eligible_weight, yes_weight, no_weight = electorate_result
    governance_instance = current_by_category.get("offices_and_votes")
    governance_definition = definitions.get(governance_instance.get("article_definition_id")) if governance_instance else None
    governance_hooks = governance_definition.get("hooks", []) if governance_definition else []
    if not governance_hooks:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_SET_INVALID", "pre-proposal governance hook missing")
    majority_rule = governance_hooks[0].get("payload", {}).get("adoption_majority_rule")
    if majority_rule == "strict_yes":
        passed = yes_weight > no_weight
    elif majority_rule == "two_thirds_yes":
        passed = yes_weight * 3 >= eligible_weight * 2
    else:
        return _state_failure(
            before,
            fixture_id,
            transaction_id,
            "ARTICLE_ADOPTION_SET_INVALID",
            "pre-proposal governance majority invalid",
        )
    outcome = "passed" if passed else "failed"
    committed_set = resolved["article_set"] if passed else copy.deepcopy(current_set)
    committed_set["revision"] = current_set["revision"] + 1
    committed_set["revision_id"] = payload["revision_id"]
    committed_set["category_cooldowns"][proposed["category"]] = watch + rules["cooldown_completed_watches"]
    if payload.get("surface") == "port_crew_politics":
        committed_set["last_resolved_port_call_id"] = payload.get("port_call_id")
    after = copy.deepcopy(before)
    after["article_set"] = committed_set
    after["watch"] = watch
    if payload.get("surface") == "port_crew_politics":
        after["port_call_id"] = payload.get("port_call_id")
    after["proposal_stage"] = None
    sequence = before.get("event_sequence")
    event_ids = payload.get("event_ids", [])
    expected_event_count = 3 if passed else 1
    if (
        type(sequence) is not int
        or not 0 <= sequence <= MAX_I64 - expected_event_count
        or not isinstance(event_ids, list)
        or len(event_ids) != expected_event_count
        or any(not _nonempty_string(value) for value in event_ids)
        or len(set(event_ids)) != expected_event_count
    ):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "ballot event identities invalid")
    ballot_event = _event(event_ids[0], sequence + 1, watch, payload["revision_id"], payload["article_instance_id"], "ArticleBallotResolved", transaction_id)
    ballot_event.update({
        "proposal_id": payload["proposal_id"],
        "vote_id": payload["vote_id"],
        "eligible_weight": eligible_weight,
        "yes_weight": yes_weight,
        "no_weight": no_weight,
        "majority_rule": majority_rule,
        "outcome": outcome,
    })
    events = [ballot_event]
    if passed:
        events.append(_event(event_ids[1], sequence + 2, watch, payload["revision_id"], payload["article_instance_id"], "ArticleInstanceAdopted", transaction_id))
        events.append(_event(event_ids[2], sequence + 3, watch, payload["revision_id"], payload["article_instance_id"], "ArticleSetChanged", transaction_id))
    after["event_sequence"] = sequence + len(events)
    return after, events, []


INTEGRATION_COMMANDS = {
    "project_economy_terms",
    "project_formal_vote_terms",
    "record_article_violation",
    "open_economy_account",
    "amend_article_snapshot",
    "divide_economy_account",
    "activate_formal_challenge",
    "attempt_article_amendment",
    "defer_formal_challenge",
    "resume_formal_challenge",
    "lock_and_resolve_formal_challenge",
}


def _integration_failure(
    before: Any, fixture_id: str, transaction_id: str, code: str, detail: str
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str], Optional[Dict[str, Any]]]:
    state = copy.deepcopy(before) if isinstance(before, dict) else {}
    return state, [], [_artifact_diagnostic(code, fixture_id, transaction_id, detail)], None


def _integration_event(
    event_id: str,
    sequence: int,
    watch: int,
    revision_id: str,
    article_instance_id: Optional[str],
    kind: str,
    transaction_id: str,
    **extra: Any,
) -> Dict[str, Any]:
    event = _event(
        event_id,
        sequence,
        watch,
        revision_id,
        article_instance_id,
        kind,
        transaction_id,
    )
    event.update(copy.deepcopy(extra))
    return event


def _snapshot_matches_article_set(
    snapshot: Any,
    article_set: Any,
    definitions: Any,
    fixture_id: str,
    transaction_id: str,
) -> List[str]:
    errors = _validate_article_snapshot(snapshot)
    if not isinstance(snapshot, dict) or not isinstance(article_set, dict) or not isinstance(definitions, dict):
        errors.append(_artifact_diagnostic("ARTICLE_SNAPSHOT_INVALID", fixture_id, transaction_id, "snapshot Article-set binding inputs invalid"))
        return _artifact_sort(errors)
    instances = article_set.get("instances")
    if not isinstance(instances, list):
        errors.append(_artifact_diagnostic("ARTICLE_SNAPSHOT_INVALID", fixture_id, transaction_id, "Article-set instances invalid"))
        return _artifact_sort(errors)
    expected_hooks: List[Dict[str, Any]] = []
    for instance in instances:
        definition_id = instance.get("article_definition_id") if isinstance(instance, dict) else None
        definition = definitions.get(definition_id) if _nonempty_string(definition_id) else None
        hooks = definition.get("hooks") if isinstance(definition, dict) else None
        if not isinstance(instance, dict) or not isinstance(hooks, list) or len(hooks) != 1:
            errors.append(_artifact_diagnostic("ARTICLE_SNAPSHOT_INVALID", fixture_id, transaction_id, "Article-set definition hook missing"))
            continue
        expected_hooks.append(
            {
                "article_instance_id": instance.get("article_instance_id"),
                "article_definition_id": definition_id,
                "category": instance.get("category"),
                "hook_kind": hooks[0].get("kind"),
                "hook_index": 0,
                "payload": copy.deepcopy(hooks[0].get("payload")),
            }
        )
    if (
        snapshot.get("article_set_id") != article_set.get("article_set_id")
        or snapshot.get("article_set_revision") != article_set.get("revision")
        or snapshot.get("article_set_revision_id") != article_set.get("revision_id")
        or snapshot.get("ordered_article_instance_ids")
        != [item.get("article_instance_id") for item in instances if isinstance(item, dict)]
        or snapshot.get("resolved_hooks") != expected_hooks
    ):
        errors.append(_artifact_diagnostic("ARTICLE_SNAPSHOT_INVALID", fixture_id, transaction_id, "snapshot differs from canonical Article-set state"))
    return _artifact_sort(errors)


def _resolve_integration_transaction(
    fixture_id: str,
    before: Any,
    submitted_input: Any,
    registry: _ProjectionBindingRegistry,
    occurrence_registry: Dict[str, Dict[str, Any]],
    rules: Optional[Dict[str, Any]] = None,
    definitions: Optional[Dict[str, Dict[str, Any]]] = None,
    matrix: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str], Optional[Dict[str, Any]]]:
    if not isinstance(before, dict) or not isinstance(submitted_input, dict):
        return _integration_failure(before, fixture_id, "input", "ARTICLE_INTEGRATION_INVALID", "state or input must be object")
    payload = submitted_input.get("payload")
    transaction_id = payload.get("transaction_id", submitted_input.get("id", "input")) if isinstance(payload, dict) else submitted_input.get("id", "input")
    command_value = submitted_input.get("command")
    if (
        set(submitted_input) != {"id", "command", "payload", "expected_acceptance", "expected_diagnostics", "expected_event_ids"}
        or not _nonempty_string(submitted_input.get("id"))
        or not isinstance(command_value, str)
        or command_value not in INTEGRATION_COMMANDS
        or not isinstance(payload, dict)
        or not _nonempty_string(transaction_id)
    ):
        return _integration_failure(before, fixture_id, str(transaction_id), "ARTICLE_INTEGRATION_INVALID", "closed integration input invalid")
    snapshots = before.get("article_snapshots")
    if not isinstance(snapshots, dict):
        return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_SNAPSHOT_INVALID", "snapshot registry missing")
    command = command_value
    snapshot_id = payload.get("snapshot_id")
    snapshot = snapshots.get(snapshot_id) if _nonempty_string(snapshot_id) else None
    after = copy.deepcopy(before)

    if command in {"project_economy_terms", "project_formal_vote_terms"}:
        if set(payload) != {"transaction_id", "snapshot_id", "context", "expected_projection"} or not isinstance(snapshot, dict):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_CONTEXT_INVALID", "projection payload or snapshot invalid")
        if command == "project_economy_terms":
            projection, errors = project_economy_terms(snapshot, payload["context"])
            namespace = "economy"
            projection_id = projection.get("snapshot_id") if isinstance(projection, dict) else None
        else:
            projection, errors = project_formal_vote_terms(snapshot, payload["context"])
            namespace = "politics"
            projection_id = projection.get("id") if isinstance(projection, dict) else None
            errors.extend(
                _validate_pre_lock_roster(
                    before.get("pre_lock_roster"), fixture_id, transaction_id,
                    projection.get("id") if isinstance(projection, dict) else None,
                    list(payload.get("context", {}).values()) + [transaction_id]
                    if isinstance(payload.get("context"), dict)
                    else [transaction_id],
                )
            )
            if before.get("article_adoption_vote_resolver") != "separate_deterministic_yes_no":
                errors.append(
                    _artifact_diagnostic(
                        "ARTICLE_ELECTORATE_INVALID",
                        fixture_id,
                        transaction_id,
                        "Article adoption vote authority is not separate yes/no",
                    )
                )
        if errors or projection is None:
            return copy.deepcopy(before), [], errors, None
        if projection != payload.get("expected_projection"):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_MISMATCH", "authored expected projection differs")
        binding_errors = registry.bind(
            namespace,
            projection_id,
            snapshot,
            projection,
            fixture_id,
            transaction_id,
            payload["context"],
        )
        if binding_errors:
            return copy.deepcopy(before), [], binding_errors, None
        return after, [], [], projection

    if command == "record_article_violation":
        expected_keys = {
            "transaction_id", "snapshot_id", "occurrence", "receipt_requests", "captain_id",
            "event_id", "expected_fact", "expected_receipts", "expected_player_exposure",
        }
        if set(payload) != expected_keys or not isinstance(snapshot, dict):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_INVALID", "violation payload or snapshot invalid")
        violation_lists = (
            "article_violation_occurrences",
            "political_facts_v2",
            "observation_receipts_v2",
            "player_exposure_fact_ids",
        )
        if any(not isinstance(before.get(key), list) for key in violation_lists):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_INVALID", "violation state containers invalid")
        snapshot_errors = _validate_article_snapshot(snapshot)
        if snapshot_errors:
            return copy.deepcopy(before), [], snapshot_errors, None
        discipline = _snapshot_hook(snapshot, "conduct.discipline_rule")
        occurrence = payload.get("occurrence")
        if (
            not isinstance(discipline, dict)
            or discipline["payload"].get("enforcement") != "breachable"
            or not isinstance(occurrence, dict)
            or occurrence.get("action_id") != discipline["payload"].get("action_id")
            or occurrence.get("severity") != discipline["payload"].get("severity")
            or occurrence.get("visibility_rule") != discipline["payload"].get("visibility_rule")
            or occurrence.get("article_instance_id") != discipline.get("article_instance_id")
            or occurrence.get("article_definition_id") != discipline.get("article_definition_id")
            or occurrence.get("article_set_revision_id") != snapshot.get("article_set_revision_id")
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_INVALID", "occurrence does not bind the active breach writer")
        fact, errors = _normalize_article_violation(occurrence)
        if errors or fact is None:
            return copy.deepcopy(before), [], errors, None
        previous = occurrence_registry.get(fact["id"])
        if previous is not None and previous != occurrence:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_ID_INVALID", "occurrence ID rebound to different content")
        if previous is not None:
            return copy.deepcopy(before), [], [], copy.deepcopy(fact)
        receipts, exposure, receipt_errors = _derive_violation_receipts(
            fact, payload.get("receipt_requests"), payload.get("captain_id")
        )
        if receipt_errors:
            return copy.deepcopy(before), [], receipt_errors, None
        if (
            fact != payload.get("expected_fact")
            or receipts != payload.get("expected_receipts")
            or exposure is not payload.get("expected_player_exposure")
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_MISMATCH", "normalized fact receipt or exposure differs")
        sequence = before.get("event_sequence")
        if type(sequence) is not int or not 0 <= sequence < MAX_I64 or not _nonempty_string(payload.get("event_id")):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_INVALID", "event sequence or ID invalid")
        event = _integration_event(
            payload["event_id"], sequence + 1, occurrence["watch"], snapshot["article_set_revision_id"],
            occurrence["article_instance_id"], "ArticleViolationRecorded", transaction_id,
            fact_instance_id=fact["id"],
        )
        occurrence_registry[fact["id"]] = copy.deepcopy(occurrence)
        after["article_violation_occurrences"].append(copy.deepcopy(occurrence))
        after["political_facts_v2"].append(copy.deepcopy(fact))
        after["observation_receipts_v2"].extend(copy.deepcopy(receipts))
        if exposure:
            after["player_exposure_fact_ids"].append(fact["id"])
        after["event_sequence"] = sequence + 1
        return after, [event], [], fact

    if command == "open_economy_account":
        if set(payload) != {"transaction_id", "snapshot_id", "context", "expected_projection"} or not isinstance(snapshot, dict):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_CONTEXT_INVALID", "open-account payload invalid")
        projection, errors = project_economy_terms(snapshot, payload["context"])
        if errors or projection is None:
            return copy.deepcopy(before), [], errors, None
        account_id = payload["context"].get("ledger_account_id")
        economy_leases = before.get("economy_leases")
        if not isinstance(economy_leases, dict):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "economy lease container invalid")
        if projection != payload.get("expected_projection") or account_id in economy_leases:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_MISMATCH", "account projection differs or lease exists")
        binding_errors = registry.bind(
            "economy",
            projection["snapshot_id"],
            snapshot,
            projection,
            fixture_id,
            transaction_id,
            payload["context"],
        )
        if binding_errors:
            return copy.deepcopy(before), [], binding_errors, None
        after["economy_leases"][account_id] = {
            "article_snapshot_id": snapshot["snapshot_id"],
            "article_set_revision": snapshot["article_set_revision"],
            "context": copy.deepcopy(payload["context"]),
            "projection": copy.deepcopy(projection),
            "divided": False,
        }
        return after, [], [], projection

    if command == "amend_article_snapshot":
        if set(payload) != {"transaction_id", "new_snapshot", "article_ballot_input"}:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "amendment payload keys differ")
        challenge_stage = before.get("challenge_stage")
        if isinstance(challenge_stage, str) and challenge_stage in {"challenge_pending", "active", "deferred_for_combat", "electorate_locked"}:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_BLOCKED", "active challenge blocks Article amendment")
        current_id = before.get("current_article_snapshot_id")
        current = snapshots.get(current_id) if _nonempty_string(current_id) else None
        target = payload.get("new_snapshot")
        ballot_input = payload.get("article_ballot_input")
        if (
            not isinstance(rules, dict)
            or not isinstance(definitions, dict)
            or not isinstance(matrix, dict)
            or not isinstance(current, dict)
            or not isinstance(target, dict)
            or not isinstance(ballot_input, dict)
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "canonical amendment dependencies invalid")
        ballot_payload = ballot_input.get("payload")
        if not isinstance(ballot_payload, dict) or ballot_payload.get("transaction_id") != transaction_id:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "canonical ballot transaction binding differs")
        current_errors = _snapshot_matches_article_set(
            current,
            before.get("article_set"),
            definitions,
            fixture_id,
            transaction_id,
        )
        if current_errors:
            return copy.deepcopy(before), [], current_errors, None
        ballot_after, events, ballot_errors = resolve_article_transaction(
            {
                "fixture_id": fixture_id,
                "before": before,
                "submitted_input": ballot_input,
            },
            rules,
            definitions,
            matrix,
        )
        if ballot_errors or not isinstance(ballot_after, dict):
            return copy.deepcopy(before), [], ballot_errors or [_artifact_diagnostic("ARTICLE_ADOPTION_INPUT_INVALID", fixture_id, transaction_id, "canonical ballot did not produce state")], None
        target_errors = _snapshot_matches_article_set(
            target,
            ballot_after.get("article_set"),
            definitions,
            fixture_id,
            transaction_id,
        )
        target_id = target.get("snapshot_id")
        if (
            target.get("source_transaction_id") != transaction_id
            or target.get("captured_watch") != ballot_after.get("watch")
            or not _nonempty_string(target_id)
            or target_id in snapshots
            or [event.get("kind") for event in events]
            != ["ArticleBallotResolved", "ArticleInstanceAdopted", "ArticleSetChanged"]
            or events[0].get("outcome") != "passed"
        ):
            target_errors.append(_artifact_diagnostic("ARTICLE_SNAPSHOT_INVALID", fixture_id, transaction_id, "successor snapshot transaction Watch identity or passed events differ"))
        if target_errors:
            return copy.deepcopy(before), [], _artifact_sort(target_errors), None
        ballot_after["article_snapshots"][target_id] = copy.deepcopy(target)
        ballot_after["current_article_snapshot_id"] = target_id
        return ballot_after, events, [], None

    if command == "divide_economy_account":
        if set(payload) != {"transaction_id", "ledger_account_id"}:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "division payload keys differ")
        account_id = payload.get("ledger_account_id")
        if not _nonempty_string(account_id):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "ledger account identity invalid")
        lease = after.get("economy_leases", {}).get(account_id) if isinstance(after.get("economy_leases"), dict) else None
        if not isinstance(lease, dict) or lease.get("divided") is not False:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "open undivided account lease required")
        locked_projection, lease_errors = _validate_economy_lease(
            lease, snapshots, account_id, registry, fixture_id, transaction_id
        )
        if lease_errors:
            return copy.deepcopy(before), [], lease_errors, None
        lease["divided"] = True
        return after, [], [], copy.deepcopy(locked_projection)

    if command == "activate_formal_challenge":
        if set(payload) != {"transaction_id", "snapshot_id", "context", "pre_lock_roster", "expected_projection"} or not isinstance(snapshot, dict):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_CONTEXT_INVALID", "challenge activation payload invalid")
        if before.get("challenge_stage") is not None:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "challenge already active")
        if not isinstance(before.get("formal_vote_leases"), dict):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "formal-vote lease container invalid")
        projection, errors = project_formal_vote_terms(snapshot, payload["context"])
        errors.extend(
            _validate_pre_lock_roster(
                payload.get("pre_lock_roster"), fixture_id, transaction_id,
                projection.get("id") if isinstance(projection, dict) else None,
                list(payload.get("context", {}).values()) + [transaction_id]
                if isinstance(payload.get("context"), dict)
                else [transaction_id],
            )
        )
        if errors or projection is None:
            return copy.deepcopy(before), [], errors, None
        challenge_id = payload["context"].get("challenge_id")
        if projection != payload.get("expected_projection"):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_MISMATCH", "challenge projection differs")
        binding_errors = registry.bind(
            "politics",
            projection["id"],
            snapshot,
            projection,
            fixture_id,
            transaction_id,
            payload["context"],
        )
        if binding_errors:
            return copy.deepcopy(before), [], binding_errors, None
        after["formal_vote_leases"][challenge_id] = {
            "article_snapshot_id": snapshot["snapshot_id"],
            "article_set_revision": snapshot["article_set_revision"],
            "context": copy.deepcopy(payload["context"]),
            "projection": copy.deepcopy(projection),
            "pre_lock_roster": copy.deepcopy(payload["pre_lock_roster"]),
            "eligible_weight": payload["pre_lock_roster"]["eligible_weight"],
            "stage": "active",
            "outcome": None,
        }
        after["challenge_stage"] = "active"
        return after, [], [], projection

    if command == "attempt_article_amendment":
        if set(payload) != {"transaction_id"}:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "attempt payload keys differ")
        if before.get("challenge_stage") in {"challenge_pending", "active", "deferred_for_combat", "electorate_locked"}:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_BLOCKED", "active challenge blocks Article amendment")
        return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "fixture attempt expected an active challenge")

    challenge_id = payload.get("challenge_id")
    leases = after.get("formal_vote_leases")
    if not _nonempty_string(challenge_id):
        return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "formal challenge identity invalid")
    lease = leases.get(challenge_id) if isinstance(leases, dict) else None
    if not isinstance(lease, dict):
        return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "formal-vote lease missing")
    locked_snapshot, locked_projection, lease_errors = _validate_formal_vote_lease(
        lease, snapshots, challenge_id, registry, fixture_id, transaction_id
    )
    if lease_errors:
        return copy.deepcopy(before), [], lease_errors, None
    if command in {"defer_formal_challenge", "resume_formal_challenge"}:
        if set(payload) != {"transaction_id", "challenge_id", "event_id"} or not _nonempty_string(payload.get("event_id")):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "challenge transition payload invalid")
        expected_stage = "active" if command == "defer_formal_challenge" else "deferred_for_combat"
        target_stage = "deferred_for_combat" if command == "defer_formal_challenge" else "active"
        if lease.get("stage") != expected_stage or before.get("challenge_stage") != expected_stage:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "challenge transition source stage invalid")
        lease["stage"] = target_stage
        after["challenge_stage"] = target_stage
        sequence = before.get("event_sequence")
        watch = before.get("watch")
        if (
            type(sequence) is not int
            or not 0 <= sequence < MAX_I64
            or type(watch) is not int
            or not 0 <= watch <= MAX_I64
            or locked_snapshot is None
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGER_INVALID", "challenge transition sequence Watch or snapshot invalid")
        event = _integration_event(payload["event_id"], sequence + 1, before["watch"], locked_snapshot["article_set_revision_id"], None, "ChallengeDeferredForCombat" if target_stage == "deferred_for_combat" else "ChallengeResumed", transaction_id, challenge_id=challenge_id)
        after["event_sequence"] = sequence + 1
        return after, [event], [], copy.deepcopy(locked_projection)
    if command == "lock_and_resolve_formal_challenge":
        if set(payload) != {"transaction_id", "challenge_id", "event_ids", "ballots", "eligible_weight", "challenger_weight"}:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "resolution payload keys differ")
        event_ids = payload.get("event_ids")
        eligible = payload.get("eligible_weight")
        challenger = payload.get("challenger_weight")
        roster = lease.get("pre_lock_roster")
        totals, ballot_errors = _derive_formal_ballot_totals(
            payload.get("ballots"), roster, fixture_id, transaction_id
        )
        electorate_errors = _artifact_sort(ballot_errors)
        if (
            lease.get("stage") != "active"
            or before.get("challenge_stage") != "active"
            or not isinstance(event_ids, list)
            or len(event_ids) != 2
            or any(not _nonempty_string(value) for value in event_ids)
            or type(eligible) is not int
            or type(challenger) is not int
            or not 1 <= eligible <= 256
            or not 0 <= challenger <= eligible
            or electorate_errors
            or totals != (eligible, challenger)
            or lease.get("eligible_weight") != eligible
        ):
            if electorate_errors:
                return copy.deepcopy(before), [], electorate_errors, None
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ELECTORATE_INVALID", "resolution stage IDs or derived electorate totals invalid")
        outcome = "deposed_by_vote" if challenger > eligible - challenger else "captain_retained"
        lease["stage"] = "resolved"
        lease["outcome"] = outcome
        after["challenge_stage"] = "resolved"
        sequence = before.get("event_sequence")
        watch = before.get("watch")
        snapshot = locked_snapshot
        snapshot_errors = _validate_article_snapshot(snapshot)
        if (
            type(sequence) is not int
            or not 0 <= sequence <= MAX_I64 - 2
            or type(watch) is not int
            or not 0 <= watch <= MAX_I64
            or snapshot_errors
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGER_INVALID", "resolution sequence Watch or snapshot invalid")
        events = [
            _integration_event(event_ids[0], sequence + 1, before["watch"], snapshot["article_set_revision_id"], None, "ChallengeElectorateLocked", transaction_id, challenge_id=challenge_id, eligible_weight=eligible),
            _integration_event(event_ids[1], sequence + 2, before["watch"], snapshot["article_set_revision_id"], None, "ChallengeResolved", transaction_id, challenge_id=challenge_id, challenger_weight=challenger, outcome=outcome),
        ]
        after["event_sequence"] = sequence + 2
        return after, events, [], copy.deepcopy(locked_projection)
    return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "unknown integration command")


def _verify_article_fixture_with_registries(
    path: Path,
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
    projection_registry: _ProjectionBindingRegistry,
    occurrence_registry: Dict[str, Dict[str, Any]],
) -> List[str]:
    """Replay a fixture and compare authoritative events and full resulting state."""
    fixture, diagnostics = load_json(Path(path))
    if diagnostics:
        return diagnostics
    if not isinstance(fixture, dict) or set(fixture) != {"schema_version", "rules_version", "id", "purpose", "cases"} or fixture.get("schema_version") != 1 or fixture.get("rules_version") != 1 or not isinstance(fixture.get("cases"), list) or not fixture["cases"]:
        return [_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", str(Path(path).name), "fixture", "closed fixture root invalid")]
    fixture_id = fixture.get("id", str(Path(path).name))
    for case in fixture["cases"]:
        if not isinstance(case, dict) or set(case) != {"id", "before", "submitted_inputs", "expected_events", "expected_after", "expected_projections", "run_loss", "loss_reason"}:
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, "case", "closed case keys differ"))
            continue
        if case.get("run_loss") is not False or case.get("loss_reason") is not None or not isinstance(case.get("expected_projections"), list):
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "non-loss or projection container differs"))
        before = copy.deepcopy(case.get("before"))
        history = _ArticleReplayHistory(before)
        emitted: List[Dict[str, Any]] = []
        inputs = case.get("submitted_inputs")
        if not isinstance(inputs, list) or not inputs:
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "submitted_inputs must be nonempty"))
            continue
        for submitted_input in inputs:
            if not isinstance(submitted_input, dict) or set(submitted_input) != {"id", "command", "payload", "expected_acceptance", "expected_diagnostics", "expected_event_ids"}:
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, "input", "closed input keys differ"))
                continue
            if submitted_input.get("command") in INTEGRATION_COMMANDS:
                after, events, actual_errors, _projection = _resolve_integration_transaction(
                    fixture_id,
                    before,
                    submitted_input,
                    projection_registry,
                    occurrence_registry,
                    rules,
                    definitions,
                    matrix,
                )
            else:
                after, events, actual_errors = _resolve_article_transaction_for_replay(
                    {"fixture_id": fixture_id, "case_id": case.get("id"), "before": before, "submitted_input": submitted_input},
                    rules,
                    definitions,
                    matrix,
                    history,
                )
            input_payload = submitted_input.get("payload")
            transaction_id = input_payload.get("transaction_id", submitted_input.get("id", "input")) if isinstance(input_payload, dict) else submitted_input.get("id", "input")
            if actual_errors != submitted_input.get("expected_diagnostics"):
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, "diagnostics differ"))
            if (not actual_errors) is not submitted_input.get("expected_acceptance"):
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, "acceptance differs"))
            if [event.get("event_id") for event in events] != submitted_input.get("expected_event_ids"):
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, "event partition differs"))
            emitted.extend(events)
            before = after
        if emitted != case.get("expected_events"):
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "full events differ"))
        if before != case.get("expected_after"):
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "full after state differs"))
    return _artifact_sort(diagnostics)


def verify_article_fixture(
    path: Path,
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
) -> List[str]:
    """Verify one fixture with call-local replay registries and no adapter state."""
    return _verify_article_fixture_with_registries(
        path,
        rules,
        definitions,
        matrix,
        _ProjectionBindingRegistry(),
        {},
    )


def verify_repository(root: Path) -> List[str]:
    """Verify available Week 3 artifacts while diagnosing absent inputs safely."""
    root = Path(root)
    rules_path = root / "prototypes" / "articles" / "article-rules.json"
    diagnostics = verify_article_rules(rules_path)
    for relative_path in LATER_REPOSITORY_ARTIFACTS:
        if not (root / relative_path).is_file():
            diagnostics.append(
                "[ARTICLE_REPOSITORY_ARTIFACT_MISSING] fixture=repository "
                f"transaction=load detail=path={relative_path}"
            )
    catalog_path = root / "prototypes" / "articles" / "article-definitions.json"
    matrix_path = root / "prototypes" / "articles" / "conflict-matrix.json"
    if not diagnostics and catalog_path.is_file() and matrix_path.is_file():
        rules, load_errors = load_json(rules_path)
        catalog, catalog_load_errors = load_json(catalog_path)
        matrix, matrix_load_errors = load_json(matrix_path)
        diagnostics.extend(load_errors + catalog_load_errors + matrix_load_errors)
        if isinstance(rules, dict):
            diagnostics.extend(verify_article_catalog(catalog_path, rules))
        if isinstance(catalog, dict) and isinstance(catalog.get("definitions"), list):
            definitions = {
                item.get("id"): item
                for item in catalog["definitions"]
                if isinstance(item, dict) and _nonempty_string(item.get("id"))
            }
        else:
            definitions = {}
        if isinstance(rules, dict) and isinstance(matrix, dict):
            diagnostics.extend(verify_conflict_matrix(matrix_path, rules, definitions))
            projection_registry = _ProjectionBindingRegistry()
            occurrence_registry: Dict[str, Dict[str, Any]] = {}
            fixture_paths = sorted((root / "prototypes" / "articles" / "fixtures").glob("*.json"))
            repository_case_ids: List[Any] = []
            repository_input_ids: List[Any] = []
            accepted_count = 0
            rejected_count = 0
            for fixture_path in fixture_paths:
                diagnostics.extend(
                    _verify_article_fixture_with_registries(
                        fixture_path,
                        rules,
                        definitions,
                        matrix,
                        projection_registry,
                        occurrence_registry,
                    )
                )
                fixture, fixture_load_errors = load_json(fixture_path)
                diagnostics.extend(fixture_load_errors)
                if not isinstance(fixture, dict) or not isinstance(fixture.get("cases"), list):
                    continue
                for case in fixture["cases"]:
                    if not isinstance(case, dict):
                        continue
                    repository_case_ids.append(case.get("id"))
                    inputs = case.get("submitted_inputs")
                    if not isinstance(inputs, list):
                        continue
                    for item in inputs:
                        if not isinstance(item, dict):
                            continue
                        repository_input_ids.append(item.get("id"))
                        if item.get("expected_acceptance") is True:
                            accepted_count += 1
                        elif item.get("expected_acceptance") is False:
                            rejected_count += 1
            if len(fixture_paths) == 12 and (
                len(repository_case_ids) != 14
                or len(repository_input_ids) != 22
                or len(set(value for value in repository_case_ids if _nonempty_string(value))) != 14
                or len(set(value for value in repository_input_ids if _nonempty_string(value))) != 22
                or (accepted_count, rejected_count) != (18, 4)
            ):
                diagnostics.append(
                    _artifact_diagnostic(
                        "ARTICLE_REPOSITORY_COUNT_INVALID",
                        "repository",
                        "fixtures",
                        "expected=12_files/14_cases/22_inputs/18_accepted/4_rejected",
                    )
                )
    return _sort_diagnostics(diagnostics)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    diagnostics = verify_repository(args.root)
    if diagnostics:
        for diagnostic in diagnostics:
            print(diagnostic, file=sys.stderr)
        print(f"M0 Week 3 verification failed: {len(diagnostics)} diagnostics", file=sys.stderr)
        return 1
    print("M0 Week 3 Article rules verification passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
