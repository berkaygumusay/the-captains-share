#!/usr/bin/env python3
"""Dependency-free verification for M0 Week 3 Article artifacts."""

from __future__ import annotations

import argparse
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
