#!/usr/bin/env python3
"""Dependency-free verification for M0 Week 2 design artifacts."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, MutableMapping, Optional, Sequence, Set, Tuple


MIN_I64 = -(2**63)
MAX_I64 = 2**63 - 1


def _diagnostic(code: str, fixture: str, transaction: str, detail: str) -> str:
    return f"[{code}] fixture={fixture} transaction={transaction} {detail}"


def _load_json(path: Path) -> Tuple[Optional[Any], List[str]]:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle), []
    except (OSError, json.JSONDecodeError) as exc:
        return None, [f"[JSON_INVALID] path={path} {exc}"]


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _integer_errors(
    value: Any,
    fixture_id: str,
    transaction_id: str,
    path: str = "$",
) -> List[str]:
    errors: List[str] = []
    if isinstance(value, bool):
        return errors
    if isinstance(value, float):
        errors.append(
            _diagnostic(
                "NON_INTEGER_NUMBER", fixture_id, transaction_id, f"path={path} value={value!r}"
            )
        )
    elif isinstance(value, int) and not MIN_I64 <= value <= MAX_I64:
        errors.append(
            _diagnostic(
                "INTEGER_OVERFLOW", fixture_id, transaction_id, f"path={path} value={value}"
            )
        )
    elif isinstance(value, dict):
        for key, child in value.items():
            errors.extend(_integer_errors(child, fixture_id, transaction_id, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            errors.extend(_integer_errors(child, fixture_id, transaction_id, f"{path}[{index}]"))
    return errors


def _closed_keys(
    value: Any,
    required: Set[str],
    optional: Set[str],
    errors: List[str],
    fixture_id: str,
    transaction_id: str,
    path: str,
) -> bool:
    if not isinstance(value, dict):
        errors.append(_diagnostic("TYPE_INVALID", fixture_id, transaction_id, f"path={path} expected=object"))
        return False
    missing = sorted(required - set(value))
    unknown = sorted(set(value) - required - optional)
    for key in missing:
        errors.append(_diagnostic("KEY_MISSING", fixture_id, transaction_id, f"path={path}.{key}"))
    for key in unknown:
        errors.append(_diagnostic("KEY_UNKNOWN", fixture_id, transaction_id, f"path={path}.{key}"))
    return not missing and not unknown


def _duplicates(values: Iterable[Any]) -> Set[Any]:
    seen: Set[Any] = set()
    duplicate: Set[Any] = set()
    for value in values:
        if not isinstance(value, str) or not value:
            continue
        if value in seen:
            duplicate.add(value)
        else:
            seen.add(value)
    return duplicate


def _stable_id(
    value: Any,
    errors: List[str],
    fixture_id: str,
    transaction_id: str,
    path: str,
) -> Optional[str]:
    if not isinstance(value, str) or not value:
        errors.append(
            _diagnostic(
                "STABLE_ID_INVALID",
                fixture_id,
                transaction_id,
                f"path={path} expected=nonempty_string",
            )
        )
        return None
    return value


def _structurally_equal(left: Any, right: Any) -> bool:
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(
            _structurally_equal(left[key], right[key]) for key in left
        )
    if isinstance(left, list):
        return len(left) == len(right) and all(
            _structurally_equal(left_item, right_item)
            for left_item, right_item in zip(left, right)
        )
    return left == right


def _stable_sort_key(item: Any) -> str:
    if not isinstance(item, dict):
        return ""
    value = item.get("id")
    return value if isinstance(value, str) and value else ""


def _validate_clearing_values(
    value: Any,
    errors: List[str],
    fixture_id: str,
    transaction_id: str,
    path: str,
) -> Dict[str, int]:
    if not isinstance(value, dict):
        errors.append(
            _diagnostic("CLEARING_IN_FLIGHT_INVALID", fixture_id, transaction_id, f"path={path}")
        )
        return {}
    for account_id, balance in value.items():
        if not _is_int(balance) or not MIN_I64 <= balance <= MAX_I64:
            errors.append(
                _diagnostic(
                    "CLEARING_IN_FLIGHT_INVALID",
                    fixture_id,
                    transaction_id,
                    f"path={path}.{account_id}",
                )
            )
    return copy.deepcopy(value)


RULE_KEYS = {
    "rules_version",
    "currency",
    "integer_bounds",
    "stages",
    "transaction_kinds",
    "aftermath_kinds",
    "asset_kinds",
    "asset_statuses",
    "live_asset_statuses",
    "consumed_asset_statuses",
    "capacity_semantics",
    "obligation_kinds",
    "obligation_priorities",
    "maturity_order",
    "accounts",
    "account_asset_kind_mapping",
    "account_obligation_kind_mapping",
    "legal_stage_kind_accounts",
    "article_snapshot_schema",
    "liquidation_quote_schema",
    "asset_lot_schema",
    "obligation_schema",
    "division_rule",
    "loss_reasons",
}


REQUIRED_ACCOUNTS = {
    "external.prize_origin",
    "external.port_fees",
    "external.market_variance",
    "external.sea_loss",
    "external.enemy_concession",
    "external.creditor",
    "ship.usable_supplies",
    "ship.installed_equipment",
    "ship.carried_cargo",
    "ship.carried_prize",
    "company.cash",
    "company.debt_obligation",
    "company.common_reserve",
    "company.distributable_pool",
    "crew.injury_compensation",
    "crew.distributed_shares",
    "captain.personal_share",
    "company.rounding_remainder",
}


FIXED_STAGES = [
    "gross_source",
    "retain_usable",
    "carry_cargo",
    "liquidate",
    "fees_and_debts",
    "injury_compensation",
    "mandatory_reserve",
    "fund_distributable",
    "divide_shares",
    "close_settlement",
]


FIXED_TRANSACTION_KINDS = {
    "source",
    "transfer",
    "revalue",
    "expense",
    "reserve",
    "division",
    "loss",
    "debt_create",
    "debt_repay",
    "settlement",
}


def verify_ledger_rules(path: Path) -> List[str]:
    """Load and validate the closed prototype ledger vocabulary."""
    path = Path(path)
    rules, errors = _load_json(path)
    if errors:
        return errors
    assert rules is not None
    fixture_id = "ledger-rules"
    tx_id = "rules"
    if not isinstance(rules, dict):
        return [_diagnostic("RULES_TYPE_INVALID", fixture_id, tx_id, "root must be object")]
    errors.extend(_integer_errors(rules, fixture_id, tx_id))
    _closed_keys(rules, RULE_KEYS, set(), errors, fixture_id, tx_id, "$",)
    if not _is_int(rules.get("rules_version")) or rules.get("rules_version") != 1:
        errors.append(_diagnostic("RULES_VERSION_INVALID", fixture_id, tx_id, "expected=1"))
    if rules.get("currency") != "piece_of_eight":
        errors.append(_diagnostic("CURRENCY_INVALID", fixture_id, tx_id, "expected=piece_of_eight"))
    if rules.get("integer_bounds") != {"minimum": MIN_I64, "maximum": MAX_I64}:
        errors.append(_diagnostic("INTEGER_BOUNDS_INVALID", fixture_id, tx_id, "expected=signed-64-bit"))
    if rules.get("stages") != FIXED_STAGES:
        errors.append(_diagnostic("STAGES_INVALID", fixture_id, tx_id, "closed stage order differs"))
    if set(rules.get("transaction_kinds", [])) != FIXED_TRANSACTION_KINDS:
        errors.append(_diagnostic("TRANSACTION_KINDS_INVALID", fixture_id, tx_id, "closed vocabulary differs"))
    if rules.get("aftermath_kinds") != ["PrizeSecured", "InventoryTransferred", "CompanyDebtChanged"]:
        errors.append(_diagnostic("AFTERMATH_KINDS_INVALID", fixture_id, tx_id, "closed vocabulary differs"))

    accounts = rules.get("accounts", {})
    if not isinstance(accounts, dict):
        errors.append(_diagnostic("ACCOUNTS_INVALID", fixture_id, tx_id, "accounts must be object"))
        accounts = {}
    missing_accounts = sorted(REQUIRED_ACCOUNTS - set(accounts))
    for account_id in missing_accounts:
        errors.append(_diagnostic("ACCOUNT_MISSING", fixture_id, tx_id, f"account={account_id}"))
    for account_id, account in accounts.items():
        _closed_keys(
            account,
            {"scope", "class", "normal_balance", "allow_negative", "persisted", "redistributable"},
            set(),
            errors,
            fixture_id,
            tx_id,
            f"$.accounts.{account_id}",
        )
        if isinstance(account, dict):
            if account.get("scope") not in {"external", "ship", "company", "crew", "personal"}:
                errors.append(_diagnostic("ACCOUNT_SCOPE_INVALID", fixture_id, tx_id, f"account={account_id}"))
            if account.get("class") not in {"asset", "obligation", "clearing", "personal", "external"}:
                errors.append(_diagnostic("ACCOUNT_CLASS_INVALID", fixture_id, tx_id, f"account={account_id}"))
            if account.get("normal_balance") not in {"debit", "credit", "either"}:
                errors.append(_diagnostic("NORMAL_BALANCE_INVALID", fixture_id, tx_id, f"account={account_id}"))
            for flag in ("allow_negative", "persisted", "redistributable"):
                if not isinstance(account.get(flag), bool):
                    errors.append(_diagnostic("ACCOUNT_FLAG_INVALID", fixture_id, tx_id, f"account={account_id} flag={flag}"))
            if account.get("redistributable") and not (
                account.get("scope") == "company" and account.get("class") == "asset"
            ):
                errors.append(_diagnostic("REDISTRIBUTABLE_ACCOUNT_INVALID", fixture_id, tx_id, f"account={account_id}"))

    expected_external = {
        "external.prize_origin",
        "external.port_fees",
        "external.market_variance",
        "external.sea_loss",
        "external.enemy_concession",
        "external.creditor",
    }
    for account_id in expected_external:
        account = accounts.get(account_id, {})
        if account.get("scope") != "external" or account.get("class") != "external" or account.get("normal_balance") != "either":
            errors.append(_diagnostic("EXTERNAL_ACCOUNT_INVALID", fixture_id, tx_id, f"account={account_id}"))
    for account_id in {"ship.carried_cargo", "ship.carried_prize", "company.cash"}:
        if accounts.get(account_id, {}).get("redistributable") is not True:
            errors.append(_diagnostic("REDISTRIBUTABLE_ACCOUNT_INVALID", fixture_id, tx_id, f"account={account_id}"))
    for account_id in {"captain.personal_share", "crew.distributed_shares"}:
        account = accounts.get(account_id, {})
        if account.get("scope") != "personal" or account.get("class") != "personal" or account.get("redistributable"):
            errors.append(_diagnostic("PERSONAL_ACCOUNT_INVALID", fixture_id, tx_id, f"account={account_id}"))
    for account_id in {"company.distributable_pool", "company.rounding_remainder"}:
        account = accounts.get(account_id, {})
        if account.get("class") != "clearing" or account.get("persisted"):
            errors.append(_diagnostic("CLEARING_ACCOUNT_INVALID", fixture_id, tx_id, f"account={account_id}"))
    for account_id in {"company.debt_obligation", "crew.injury_compensation"}:
        account = accounts.get(account_id, {})
        if account.get("class") != "obligation" or account.get("normal_balance") != "credit" or account.get("allow_negative") is not True:
            errors.append(_diagnostic("OBLIGATION_ACCOUNT_INVALID", fixture_id, tx_id, f"account={account_id}"))

    if rules.get("asset_kinds") != ["supplies", "equipment", "cargo", "prize_vessel", "coin", "valuables"]:
        errors.append(_diagnostic("ASSET_KINDS_INVALID", fixture_id, tx_id, "closed vocabulary differs"))
    if set(rules.get("live_asset_statuses", [])) != {"held", "installed"}:
        errors.append(_diagnostic("ASSET_LIVE_STATUSES_INVALID", fixture_id, tx_id, "closed vocabulary differs"))
    if set(rules.get("consumed_asset_statuses", [])) != {"liquidated", "lost", "forfeited", "divided", "consumed"}:
        errors.append(_diagnostic("ASSET_TERMINAL_STATUSES_INVALID", fixture_id, tx_id, "closed vocabulary differs"))
    if set(rules.get("asset_statuses", [])) != set(rules.get("live_asset_statuses", [])) | set(rules.get("consumed_asset_statuses", [])):
        errors.append(_diagnostic("ASSET_STATUSES_INVALID", fixture_id, tx_id, "live and terminal partition differs"))
    if rules.get("obligation_priorities") != {"injury_claim": 10, "debt": 20}:
        errors.append(_diagnostic("OBLIGATION_PRIORITIES_INVALID", fixture_id, tx_id, "closed priorities differ"))
    if rules.get("maturity_order") != ["matured", "future"]:
        errors.append(_diagnostic("OBLIGATION_MATURITY_INVALID", fixture_id, tx_id, "closed order differs"))
    expected_asset_mapping = {
        "ship.usable_supplies": ["supplies"],
        "ship.installed_equipment": ["equipment"],
        "ship.carried_cargo": ["cargo", "coin", "valuables"],
        "ship.carried_prize": ["prize_vessel"],
    }
    if rules.get("account_asset_kind_mapping") != expected_asset_mapping:
        errors.append(_diagnostic("ASSET_ACCOUNT_MAPPING_INVALID", fixture_id, tx_id, "closed mapping differs"))
    expected_obligation_mapping = {
        "company.debt_obligation": ["debt"],
        "crew.injury_compensation": ["injury_claim"],
    }
    if rules.get("account_obligation_kind_mapping") != expected_obligation_mapping:
        errors.append(_diagnostic("OBLIGATION_ACCOUNT_MAPPING_INVALID", fixture_id, tx_id, "closed mapping differs"))

    matrix = rules.get("legal_stage_kind_accounts", {})
    if set(matrix) != set(FIXED_STAGES):
        errors.append(_diagnostic("LEGAL_MATRIX_INVALID", fixture_id, tx_id, "every and only closed stage required"))
    for stage, kind_map in matrix.items() if isinstance(matrix, dict) else []:
        if not isinstance(kind_map, dict) or not kind_map:
            errors.append(_diagnostic("LEGAL_MATRIX_INVALID", fixture_id, tx_id, f"stage={stage}"))
            continue
        for kind, allowed in kind_map.items():
            if kind not in FIXED_TRANSACTION_KINDS:
                errors.append(_diagnostic("LEGAL_MATRIX_KIND_INVALID", fixture_id, tx_id, f"stage={stage} kind={kind}"))
            if not isinstance(allowed, list) or any(account not in accounts for account in allowed):
                errors.append(_diagnostic("LEGAL_MATRIX_ACCOUNT_INVALID", fixture_id, tx_id, f"stage={stage} kind={kind}"))

    snapshot_schema = rules.get("article_snapshot_schema", {})
    if snapshot_schema.get("reference_binding") != "exact_structural_equality" or snapshot_schema.get("hash_algorithm", "missing") is not None:
        errors.append(_diagnostic("ARTICLE_BINDING_INVALID", fixture_id, tx_id, "exact structure and null hash required"))
    if snapshot_schema.get("basis_points_bounds") != {"minimum": 0, "maximum": 10000}:
        errors.append(_diagnostic("ARTICLE_RESERVE_RULE_INVALID", fixture_id, tx_id, "basis-point bounds differ"))
    quote_schema = rules.get("liquidation_quote_schema", {})
    if not {"prize_crew", "tow"}.issubset(set(quote_schema.get("forbidden_cost_kinds", []))):
        errors.append(_diagnostic("QUOTE_COST_BOUNDARY_INVALID", fixture_id, tx_id, "prize_crew and tow must be forbidden"))
    if rules.get("division_rule", {}).get("remainder_destination") != "company.common_reserve":
        errors.append(_diagnostic("DIVISION_RULE_INVALID", fixture_id, tx_id, "remainder must close to common reserve"))
    if rules.get("capacity_semantics") != {
        "limit_field": "capacity_limit",
        "usage_field": "capacity_units",
        "live_statuses": ["held", "installed"],
        "equality_allowed": True,
        "overflow_rejects_before_mutation": True,
    }:
        errors.append(_diagnostic("CAPACITY_SEMANTICS_INVALID", fixture_id, tx_id, "closed semantics differ"))
    if rules.get("loss_reasons") != ["sunk_in_combat", "deposed_by_vote"]:
        errors.append(_diagnostic("LOSS_VOCABULARY_INVALID", fixture_id, tx_id, "exactly two loss reasons required"))
    return sorted(set(errors))


ROOT_REQUIRED = {
    "schema_version",
    "rules_version",
    "id",
    "purpose",
    "opening_state",
    "article_terms_snapshot",
    "normalized_aftermath_inputs",
    "transactions",
    "facts",
    "expected_closing_state",
    "run_loss",
    "loss_reason",
    "audit_explanation",
}
ROOT_OPTIONAL = {"liquidation_quotes", "article_terms_references"}
STATE_REQUIRED = {"accounts", "asset_lots", "obligations", "in_flight_clearing"}
TX_REQUIRED = {"id", "stage", "kind", "reason_fact_instance_id", "postings"}
TX_OPTIONAL = {
    "emitted_fact_instance_ids",
    "asset_mutations",
    "obligation_mutations",
    "liquidation_quote_id",
    "article_terms_snapshot",
    "division",
    "no_op",
    "expected_in_flight_clearing",
}


def _validate_article_snapshot(
    snapshot: Any, rules: Mapping[str, Any], errors: List[str], fixture_id: str, tx_id: str, path: str
) -> None:
    schema = rules.get("article_snapshot_schema", {})
    required = set(schema.get("required_keys", []))
    if not _closed_keys(snapshot, required, set(), errors, fixture_id, tx_id, path):
        return
    _stable_id(snapshot.get("snapshot_id"), errors, fixture_id, tx_id, f"{path}.snapshot_id")
    _stable_id(snapshot.get("source_article_id"), errors, fixture_id, tx_id, f"{path}.source_article_id")
    reserve = snapshot.get("reserve_rule")
    if (
        not isinstance(reserve, dict)
        or not isinstance(reserve.get("kind"), str)
        or reserve.get("kind") not in set(schema.get("reserve_kinds", []))
    ):
        errors.append(_diagnostic("ARTICLE_RESERVE_RULE_INVALID", fixture_id, tx_id, f"path={path}.reserve_rule"))
    else:
        expected_keys = (
            {"kind", "amount"}
            if reserve.get("kind") == "fixed"
            else {"kind", "basis_points"}
        )
        value_field = "amount" if reserve.get("kind") == "fixed" else "basis_points"
        amount = reserve.get(value_field)
        basis_points_bounds = schema.get(
            "basis_points_bounds", {"minimum": 0, "maximum": 10000}
        )
        if (
            set(reserve) != expected_keys
            or not _is_int(amount)
            or amount < basis_points_bounds.get("minimum", 0)
            or (
                value_field == "basis_points"
                and amount > basis_points_bounds.get("maximum", 10000)
            )
        ):
            errors.append(
                _diagnostic(
                    "ARTICLE_RESERVE_RULE_INVALID",
                    fixture_id,
                    tx_id,
                    f"path={path}.reserve_rule",
                )
            )
    claimants = snapshot.get("claimants")
    if not isinstance(claimants, list):
        errors.append(_diagnostic("ARTICLE_CLAIMANTS_INVALID", fixture_id, tx_id, f"path={path}.claimants"))
        return
    claimant_ids: List[Any] = []
    for index, claimant in enumerate(claimants):
        claimant_path = f"{path}.claimants[{index}]"
        _closed_keys(claimant, {"claimant_id", "destination_account_id", "share_units"}, set(), errors, fixture_id, tx_id, claimant_path)
        if isinstance(claimant, dict):
            claimant_id = _stable_id(
                claimant.get("claimant_id"), errors, fixture_id, tx_id, f"{claimant_path}.claimant_id"
            )
            claimant_ids.append(claimant_id)
            destination_id = _stable_id(
                claimant.get("destination_account_id"),
                errors,
                fixture_id,
                tx_id,
                f"{claimant_path}.destination_account_id",
            )
            if destination_id is None:
                pass
            elif destination_id not in rules.get("accounts", {}):
                errors.append(_diagnostic("ARTICLE_DESTINATION_INVALID", fixture_id, tx_id, f"path={claimant_path}"))
            elif destination_id not in {
                "crew.distributed_shares",
                "captain.personal_share",
            }:
                errors.append(
                    _diagnostic(
                        "ARTICLE_DESTINATION_INVALID",
                        fixture_id,
                        tx_id,
                        f"path={claimant_path}",
                    )
                )
            if not _is_int(claimant.get("share_units")) or claimant.get("share_units", -1) < 0:
                errors.append(_diagnostic("NONNEGATIVE_INTEGER_REQUIRED", fixture_id, tx_id, f"path={claimant_path}.share_units"))
    for duplicate in sorted(_duplicates(claimant_ids), key=str):
        errors.append(_diagnostic("DUPLICATE_ID", fixture_id, tx_id, f"namespace=claimant id={duplicate}"))


def _validate_lot(
    lot: Any, rules: Mapping[str, Any], errors: List[str], fixture_id: str, tx_id: str, path: str
) -> bool:
    schema = rules.get("asset_lot_schema", {})
    if not _closed_keys(lot, set(schema.get("required_keys", [])), set(schema.get("optional_keys", [])), errors, fixture_id, tx_id, path):
        return False
    if not isinstance(lot.get("kind"), str) or lot.get("kind") not in set(rules.get("asset_kinds", [])):
        errors.append(_diagnostic("ASSET_KIND_INVALID", fixture_id, tx_id, f"path={path}.kind"))
    if not isinstance(lot.get("status"), str) or lot.get("status") not in set(rules.get("asset_statuses", [])):
        errors.append(_diagnostic("ASSET_STATUS_INVALID", fixture_id, tx_id, f"path={path}.status"))
    account_mapping = rules.get("account_asset_kind_mapping", {})
    _stable_id(lot.get("id"), errors, fixture_id, tx_id, f"{path}.id")
    _stable_id(lot.get("source_prize_id"), errors, fixture_id, tx_id, f"{path}.source_prize_id")
    _stable_id(
        lot.get("source_fact_instance_id"),
        errors,
        fixture_id,
        tx_id,
        f"{path}.source_fact_instance_id",
    )
    holder = lot.get("holder_account_id")
    holder_id = _stable_id(
        holder, errors, fixture_id, tx_id, f"{path}.holder_account_id"
    )
    if (
        holder_id is None
        or holder_id not in account_mapping
        or lot.get("kind") not in account_mapping.get(holder_id, [])
    ):
        errors.append(_diagnostic("ASSET_HOLDER_INVALID", fixture_id, tx_id, f"path={path} holder={holder}"))
    for field in ("quantity", "capacity_units", "appraised_value"):
        if not _is_int(lot.get(field)) or lot.get(field, -1) < 0:
            errors.append(_diagnostic("NONNEGATIVE_INTEGER_REQUIRED", fixture_id, tx_id, f"path={path}.{field}"))
    metadata = lot.get("metadata")
    if metadata is not None:
        lot_kind = lot.get("kind")
        allowed = set(
            schema.get("metadata_keys_by_kind", {}).get(lot_kind, [])
            if isinstance(lot_kind, str)
            else []
        )
        if not isinstance(metadata, dict) or set(metadata) - allowed:
            errors.append(_diagnostic("ASSET_METADATA_INVALID", fixture_id, tx_id, f"path={path}.metadata"))
    return True


def _validate_obligation(
    obligation: Any, rules: Mapping[str, Any], errors: List[str], fixture_id: str, tx_id: str, path: str
) -> bool:
    schema = rules.get("obligation_schema", {})
    if not _closed_keys(obligation, set(schema.get("required_keys", [])), set(), errors, fixture_id, tx_id, path):
        return False
    kind = obligation.get("kind")
    _stable_id(obligation.get("id"), errors, fixture_id, tx_id, f"{path}.id")
    _stable_id(obligation.get("claimant_id"), errors, fixture_id, tx_id, f"{path}.claimant_id")
    _stable_id(
        obligation.get("source_fact_instance_id"),
        errors,
        fixture_id,
        tx_id,
        f"{path}.source_fact_instance_id",
    )
    if not isinstance(kind, str) or kind not in set(rules.get("obligation_kinds", [])):
        errors.append(_diagnostic("OBLIGATION_KIND_INVALID", fixture_id, tx_id, f"path={path}.kind"))
    expected_priority = (
        rules.get("obligation_priorities", {}).get(kind)
        if isinstance(kind, str)
        else None
    )
    if obligation.get("priority") != expected_priority:
        errors.append(_diagnostic("OBLIGATION_PRIORITY_INVALID", fixture_id, tx_id, f"path={path}.priority"))
    if not isinstance(obligation.get("maturity"), str) or obligation.get("maturity") not in set(rules.get("maturity_order", [])):
        errors.append(_diagnostic("OBLIGATION_MATURITY_INVALID", fixture_id, tx_id, f"path={path}.maturity"))
    if not isinstance(obligation.get("mandatory"), bool):
        errors.append(_diagnostic("OBLIGATION_MANDATORY_INVALID", fixture_id, tx_id, f"path={path}.mandatory"))
    for field in ("original_amount", "paid_amount", "remaining_amount"):
        if not _is_int(obligation.get(field)) or obligation.get(field, -1) < 0:
            errors.append(_diagnostic("NONNEGATIVE_INTEGER_REQUIRED", fixture_id, tx_id, f"path={path}.{field}"))
    if all(_is_int(obligation.get(field)) for field in ("original_amount", "paid_amount", "remaining_amount")):
        if obligation["paid_amount"] + obligation["remaining_amount"] != obligation["original_amount"]:
            errors.append(_diagnostic("OBLIGATION_ARITHMETIC_INVALID", fixture_id, tx_id, f"path={path}"))
    return True


def _live_capacity(lots: Mapping[str, Mapping[str, Any]], rules: Mapping[str, Any]) -> int:
    live = set(rules.get("live_asset_statuses", []))
    return sum(lot.get("capacity_units", 0) for lot in lots.values() if lot.get("status") in live and _is_int(lot.get("capacity_units")))


def _account_state_errors(
    accounts: Mapping[str, Any],
    lots: Mapping[str, Mapping[str, Any]],
    obligations: Mapping[str, Mapping[str, Any]],
    in_flight: Mapping[str, Any],
    rules: Mapping[str, Any],
    fixture_id: str,
    tx_id: str,
) -> List[str]:
    errors: List[str] = []
    definitions = rules.get("accounts", {})
    for account_id, balance in accounts.items():
        definition = definitions.get(account_id)
        if definition is None:
            errors.append(_diagnostic("ACCOUNT_UNKNOWN", fixture_id, tx_id, f"account={account_id}"))
            continue
        if not _is_int(balance):
            errors.append(_diagnostic("ACCOUNT_BALANCE_INVALID", fixture_id, tx_id, f"account={account_id}"))
            continue
        normal = definition.get("normal_balance")
        account_class = definition.get("class")
        if account_class != "external":
            if normal == "debit" and balance < 0:
                errors.append(_diagnostic("NEGATIVE_BALANCE", fixture_id, tx_id, f"account={account_id} balance={balance}"))
            if normal == "credit" and balance > 0:
                errors.append(_diagnostic("NORMAL_BALANCE", fixture_id, tx_id, f"account={account_id} balance={balance}"))
            if balance < 0 and not definition.get("allow_negative"):
                errors.append(_diagnostic("NEGATIVE_BALANCE", fixture_id, tx_id, f"account={account_id} balance={balance}"))

    for account_id, kinds in rules.get("account_asset_kind_mapping", {}).items():
        expected = sum(
            lot.get("appraised_value", 0)
            if _is_int(lot.get("appraised_value"))
            else 0
            for lot in lots.values()
            if lot.get("holder_account_id") == account_id
            and lot.get("kind") in kinds
            and lot.get("status") in set(rules.get("live_asset_statuses", []))
        )
        if not MIN_I64 <= expected <= MAX_I64:
            errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, tx_id, f"asset backing account={account_id}"))
        if accounts.get(account_id, 0) != expected:
            errors.append(_diagnostic("ASSET_BACKING_MISMATCH", fixture_id, tx_id, f"account={account_id} ledger={accounts.get(account_id, 0)} lots={expected}"))

    for account_id, kinds in rules.get("account_obligation_kind_mapping", {}).items():
        remaining = sum(
            obligation.get("remaining_amount", 0)
            if _is_int(obligation.get("remaining_amount"))
            else 0
            for obligation in obligations.values()
            if obligation.get("kind") in kinds
        )
        if not MIN_I64 <= remaining <= MAX_I64:
            errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, tx_id, f"obligation backing account={account_id}"))
        if accounts.get(account_id, 0) != -remaining:
            errors.append(_diagnostic("OBLIGATION_BACKING_MISMATCH", fixture_id, tx_id, f"account={account_id} ledger={accounts.get(account_id, 0)} obligations={remaining}"))

    for account_id, definition in definitions.items():
        if definition.get("class") == "clearing":
            declared = in_flight.get(account_id, 0)
            if accounts.get(account_id, 0) != declared:
                errors.append(_diagnostic("CLEARING_IN_FLIGHT_MISMATCH", fixture_id, tx_id, f"account={account_id} ledger={accounts.get(account_id, 0)} declared={declared}"))
    return errors


def _apply_asset_mutations(
    mutations: Any,
    lots: MutableMapping[str, Dict[str, Any]],
    consumed_ids: Set[str],
    transaction_kind: Any,
    rules: Mapping[str, Any],
    errors: List[str],
    fixture_id: str,
    tx_id: str,
) -> None:
    if mutations is None:
        return
    if not isinstance(mutations, list):
        errors.append(_diagnostic("ASSET_MUTATIONS_INVALID", fixture_id, tx_id, "expected=list"))
        return
    for index, mutation in enumerate(mutations):
        path = f"$.transactions[{tx_id}].asset_mutations[{index}]"
        if not isinstance(mutation, dict) or not isinstance(mutation.get("op"), str) or mutation.get("op") not in {"create", "transfer", "revalue", "extract", "consume"}:
            errors.append(_diagnostic("ASSET_MUTATION_INVALID", fixture_id, tx_id, f"path={path}"))
            continue
        op = mutation["op"]
        if op == "create":
            if set(mutation) != {"op", "lot"} or not _validate_lot(mutation.get("lot"), rules, errors, fixture_id, tx_id, f"{path}.lot"):
                continue
            lot = copy.deepcopy(mutation["lot"])
            lot_id = _stable_id(lot.get("id"), errors, fixture_id, tx_id, f"{path}.lot.id")
            if lot_id is None:
                continue
            if not isinstance(lot.get("status"), str) or lot.get("status") not in set(rules.get("live_asset_statuses", [])):
                errors.append(
                    _diagnostic(
                        "ASSET_TERMINALIZATION_UNAUTHORIZED",
                        fixture_id,
                        tx_id,
                        f"op=create lot={lot_id} status={lot.get('status')}",
                    )
                )
                continue
            if lot_id in lots or lot_id in consumed_ids:
                errors.append(_diagnostic("ASSET_RECREATED", fixture_id, tx_id, f"lot={lot_id}"))
            else:
                lots[lot_id] = lot
            continue
        lot_id = _stable_id(
            mutation.get("lot_id"), errors, fixture_id, tx_id, f"{path}.lot_id"
        )
        if lot_id is None:
            continue
        if lot_id in consumed_ids or lot_id not in lots:
            errors.append(_diagnostic("ASSET_REUSED", fixture_id, tx_id, f"lot={lot_id}"))
            continue
        lot = lots[lot_id]
        if lot.get("status") not in set(rules.get("live_asset_statuses", [])):
            errors.append(_diagnostic("ASSET_REUSED", fixture_id, tx_id, f"lot={lot_id}"))
            continue
        if op == "transfer":
            if set(mutation) != {"op", "lot_id", "holder_account_id", "status"}:
                errors.append(_diagnostic("ASSET_MUTATION_KEYS_INVALID", fixture_id, tx_id, f"lot={lot_id}"))
                continue
            if not isinstance(mutation.get("status"), str) or mutation.get("status") not in set(rules.get("live_asset_statuses", [])):
                errors.append(
                    _diagnostic(
                        "ASSET_TERMINALIZATION_UNAUTHORIZED",
                        fixture_id,
                        tx_id,
                        f"op=transfer lot={lot_id} status={mutation.get('status')}",
                    )
                )
                continue
            lot["holder_account_id"] = mutation["holder_account_id"]
            lot["status"] = mutation["status"]
            _validate_lot(lot, rules, errors, fixture_id, tx_id, path)
        elif op == "revalue":
            if transaction_kind != "revalue":
                errors.append(
                    _diagnostic(
                        "REVALUE_KIND_REQUIRED",
                        fixture_id,
                        tx_id,
                        f"lot={lot_id} kind={transaction_kind}",
                    )
                )
                continue
            if set(mutation) != {"op", "lot_id", "new_appraised_value"} or not _is_int(mutation.get("new_appraised_value")) or mutation.get("new_appraised_value", -1) < 0:
                errors.append(_diagnostic("ASSET_REVALUE_INVALID", fixture_id, tx_id, f"lot={lot_id}"))
                continue
            lot["appraised_value"] = mutation["new_appraised_value"]
        elif op == "extract":
            if set(mutation) != {"op", "lot_id", "residual_appraised_value", "extracted_lot"}:
                errors.append(_diagnostic("ASSET_EXTRACT_INVALID", fixture_id, tx_id, f"lot={lot_id}"))
                continue
            residual = mutation.get("residual_appraised_value")
            extracted = mutation.get("extracted_lot")
            if not _is_int(residual) or residual < 0 or not _validate_lot(extracted, rules, errors, fixture_id, tx_id, f"{path}.extracted_lot"):
                continue
            if not isinstance(extracted.get("status"), str) or extracted.get("status") not in set(rules.get("live_asset_statuses", [])):
                errors.append(
                    _diagnostic(
                        "ASSET_TERMINALIZATION_UNAUTHORIZED",
                        fixture_id,
                        tx_id,
                        f"op=extract lot={extracted.get('id')} status={extracted.get('status')}",
                    )
                )
                continue
            if residual + extracted.get("appraised_value", 0) != lot.get("appraised_value"):
                errors.append(_diagnostic("ASSET_RESIDUAL_MISMATCH", fixture_id, tx_id, f"lot={lot_id}"))
                continue
            extracted_id = extracted.get("id")
            if _stable_id(extracted_id, errors, fixture_id, tx_id, f"{path}.extracted_lot.id") is None:
                continue
            if extracted_id in lots or extracted_id in consumed_ids:
                errors.append(_diagnostic("ASSET_RECREATED", fixture_id, tx_id, f"lot={extracted_id}"))
                continue
            lot["appraised_value"] = residual
            lots[extracted_id] = copy.deepcopy(extracted)
        elif op == "consume":
            if set(mutation) != {"op", "lot_id", "final_status"} or not isinstance(mutation.get("final_status"), str) or mutation.get("final_status") not in set(rules.get("consumed_asset_statuses", [])):
                errors.append(_diagnostic("ASSET_CONSUME_INVALID", fixture_id, tx_id, f"lot={lot_id}"))
                continue
            lot["status"] = mutation["final_status"]
            lot["appraised_value"] = 0
            lot["capacity_units"] = 0
            consumed_ids.add(lot_id)


def _apply_obligation_mutations(
    mutations: Any,
    obligations: MutableMapping[str, Dict[str, Any]],
    rules: Mapping[str, Any],
    errors: List[str],
    fixture_id: str,
    tx_id: str,
) -> None:
    if mutations is None:
        return
    if not isinstance(mutations, list):
        errors.append(_diagnostic("OBLIGATION_MUTATIONS_INVALID", fixture_id, tx_id, "expected=list"))
        return
    for index, mutation in enumerate(mutations):
        path = f"$.transactions[{tx_id}].obligation_mutations[{index}]"
        if not isinstance(mutation, dict) or not isinstance(mutation.get("op"), str) or mutation.get("op") not in {"create", "repay"}:
            errors.append(_diagnostic("OBLIGATION_MUTATION_INVALID", fixture_id, tx_id, f"path={path}"))
            continue
        if mutation["op"] == "create":
            if set(mutation) != {"op", "obligation"} or not _validate_obligation(mutation.get("obligation"), rules, errors, fixture_id, tx_id, f"{path}.obligation"):
                continue
            obligation = copy.deepcopy(mutation["obligation"])
            obligation_id = _stable_id(
                obligation.get("id"), errors, fixture_id, tx_id, f"{path}.obligation.id"
            )
            if obligation_id is None:
                continue
            if obligation_id in obligations:
                errors.append(_diagnostic("DUPLICATE_ID", fixture_id, tx_id, f"namespace=obligation id={obligation.get('id')}"))
            else:
                obligations[obligation_id] = obligation
            continue
        if set(mutation) != {"op", "obligation_id", "amount"} or not _is_int(mutation.get("amount")) or mutation.get("amount", 0) <= 0:
            errors.append(_diagnostic("OBLIGATION_REPAY_INVALID", fixture_id, tx_id, f"path={path}"))
            continue
        obligation_id = _stable_id(
            mutation.get("obligation_id"),
            errors,
            fixture_id,
            tx_id,
            f"{path}.obligation_id",
        )
        if obligation_id is None:
            continue
        obligation = obligations.get(obligation_id)
        if (
            obligation is None
            or not _is_int(obligation.get("remaining_amount"))
            or not _is_int(obligation.get("paid_amount"))
            or mutation["amount"] > obligation.get("remaining_amount", 0)
        ):
            errors.append(_diagnostic("OBLIGATION_REPAY_INVALID", fixture_id, tx_id, f"obligation={obligation_id}"))
            continue
        matured = [
            item
            for item in obligations.values()
            if item.get("maturity") == "matured"
            and _is_int(item.get("remaining_amount"))
            and item.get("remaining_amount", 0) > 0
        ]
        if any(
            not _is_int(item.get("priority"))
            or not isinstance(item.get("id"), str)
            or not item.get("id")
            for item in matured
        ):
            errors.append(
                _diagnostic(
                    "OBLIGATION_PRIORITY_INVALID",
                    fixture_id,
                    tx_id,
                    "matured obligations require integer priority and stable ID",
                )
            )
            continue
        matured.sort(key=lambda item: (item.get("priority"), item.get("id")))
        if matured and matured[0].get("id") != obligation_id:
            errors.append(_diagnostic("OBLIGATION_ORDER_INVALID", fixture_id, tx_id, f"expected={matured[0].get('id')} actual={obligation_id}"))
            continue
        obligation["paid_amount"] += mutation["amount"]
        obligation["remaining_amount"] -= mutation["amount"]


def _validate_quotes(
    quotes: Any, rules: Mapping[str, Any], errors: List[str], fixture_id: str
) -> Dict[str, Mapping[str, Any]]:
    if quotes is None:
        return {}
    if not isinstance(quotes, list):
        errors.append(_diagnostic("QUOTES_INVALID", fixture_id, "opening", "expected=list"))
        return {}
    result: Dict[str, Mapping[str, Any]] = {}
    schema = rules.get("liquidation_quote_schema", {})
    required = set(schema.get("required_keys", []))
    for index, quote in enumerate(quotes):
        path = f"$.liquidation_quotes[{index}]"
        if not _closed_keys(quote, required, set(), errors, fixture_id, "opening", path):
            continue
        quote_id = _stable_id(
            quote.get("quote_id"), errors, fixture_id, "opening", f"{path}.quote_id"
        )
        _stable_id(
            quote.get("asset_lot_id"), errors, fixture_id, "opening", f"{path}.asset_lot_id"
        )
        _stable_id(quote.get("port_id"), errors, fixture_id, "opening", f"{path}.port_id")
        _stable_id(
            quote.get("context_id"), errors, fixture_id, "opening", f"{path}.context_id"
        )
        if quote_id is None:
            continue
        if quote_id in result:
            errors.append(_diagnostic("DUPLICATE_ID", fixture_id, "opening", f"namespace=quote id={quote_id}"))
        else:
            result[quote_id] = quote
        items = quote.get("revaluation_items")
        if not isinstance(items, list):
            errors.append(_diagnostic("QUOTE_ITEMS_INVALID", fixture_id, "opening", f"quote={quote_id}"))
            continue
        total = quote.get("carrying_appraisal")
        if not _is_int(total) or total < 0:
            errors.append(_diagnostic("QUOTE_ARITHMETIC_INVALID", fixture_id, "opening", f"quote={quote_id}"))
            continue
        gross = quote.get("gross_cash_proceeds")
        if not _is_int(gross) or gross < 0:
            errors.append(
                _diagnostic(
                    "QUOTE_ARITHMETIC_INVALID",
                    fixture_id,
                    "opening",
                    f"quote={quote_id} gross_cash_proceeds must be nonnegative integer",
                )
            )
        for item_index, item in enumerate(items):
            if not isinstance(item, dict) or set(item) != {"kind", "amount", "source_id"} or not _is_int(item.get("amount")):
                errors.append(_diagnostic("QUOTE_ITEM_INVALID", fixture_id, "opening", f"quote={quote_id} item={item_index}"))
                continue
            _stable_id(
                item.get("source_id"),
                errors,
                fixture_id,
                "opening",
                f"{path}.revaluation_items[{item_index}].source_id",
            )
            if not isinstance(item.get("kind"), str):
                errors.append(_diagnostic("QUOTE_ITEM_KIND_INVALID", fixture_id, "opening", f"quote={quote_id} kind={item.get('kind')}"))
            elif item.get("kind") in set(schema.get("forbidden_cost_kinds", [])):
                errors.append(_diagnostic("QUOTE_CONTAINS_POST_SALE_COST", fixture_id, "opening", f"quote={quote_id} kind={item.get('kind')}"))
            elif item.get("kind") not in set(schema.get("revaluation_item_kinds", [])):
                errors.append(_diagnostic("QUOTE_ITEM_KIND_INVALID", fixture_id, "opening", f"quote={quote_id} kind={item.get('kind')}"))
            total += item["amount"]
            if not MIN_I64 <= total <= MAX_I64:
                errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, "opening", f"quote={quote_id} item={item_index}"))
        if quote.get("gross_cash_proceeds") != total:
            errors.append(_diagnostic("QUOTE_ARITHMETIC_INVALID", fixture_id, "opening", f"quote={quote_id} computed={total}"))
        if not isinstance(quote.get("rounding_rule"), str) or quote.get("rounding_rule") not in set(schema.get("rounding_rules", [])):
            errors.append(_diagnostic("QUOTE_ROUNDING_INVALID", fixture_id, "opening", f"quote={quote_id}"))
        provenance = quote.get("provenance")
        provenance_keys = set(schema.get("provenance_required_keys", []))
        if (
            not isinstance(provenance, dict)
            or set(provenance) != provenance_keys
            or any(not isinstance(provenance.get(key), str) or not provenance.get(key) for key in provenance_keys)
        ):
            errors.append(_diagnostic("QUOTE_PROVENANCE_INVALID", fixture_id, "opening", f"quote={quote_id}"))
    return result


LOCKED_ECONOMY_VALUES = {
    "prototype.economy.fixture.001_basic_cash_prize": {
        "postings": {"source": {"company.cash": 120}, "fee": {"company.cash": -12}, "reserve": {"company.common_reserve": 18}, "fund": {"company.distributable_pool": 90}},
        "gross_fact_value": 120,
        "division": (90, 12, 7, 6, 70, 14),
        "closing": {"company.common_reserve": 24, "crew.distributed_shares": 70, "captain.personal_share": 14},
    },
    "prototype.economy.fixture.002_retain_supplies_equipment": {
        "postings": {"source": {"ship.carried_prize": 100}, "retain_supplies": {"ship.usable_supplies": 20}, "retain_equipment": {"ship.installed_equipment": 10}, "liquidate": {"company.cash": 70}, "fee": {"company.cash": -7}, "reserve": {"company.common_reserve": 7}, "fund": {"company.distributable_pool": 56}},
        "division": (56, 8, 7, 0, 42, 14),
        "closing": {"ship.usable_supplies": 20, "ship.installed_equipment": 10},
    },
    "prototype.economy.fixture.003_fees_and_debt": {
        "postings": {"source": {"company.cash": 150}, "fee": {"company.cash": -15}, "debt_repay": {"company.cash": -30}, "reserve": {"company.common_reserve": 21}, "fund": {"company.distributable_pool": 84}},
        "division": (84, 12, 7, 0, 70, 14),
        "opening": {"company.debt_obligation": -30},
        "closing": {"company.debt_obligation": 0},
    },
    "prototype.economy.fixture.004_injury_compensation": {
        "postings": {"source": {"company.cash": 120}, "fee": {"company.cash": -12}, "injury_repay": {"company.cash": -18}, "reserve": {"company.common_reserve": 18}, "fund": {"company.distributable_pool": 72}},
        "division": (72, 12, 6, 0, 60, 12),
        "opening": {"crew.injury_compensation": -18},
        "closing": {"crew.injury_compensation": 0},
    },
    "prototype.economy.fixture.005_mandatory_reserve": {
        "postings": {"source": {"company.cash": 50}, "fee": {"company.cash": -5}, "partial_debt_repay": {"company.cash": -45}},
        "opening": {"company.debt_obligation": -60},
        "closing": {"company.debt_obligation": -15, "company.cash": 0},
        "reserve_target": 14,
        "blocked": True,
    },
    "prototype.economy.fixture.006_weighted_officer_shares": {
        "postings": {"source": {"company.cash": 160}, "fee": {"company.cash": -16}, "reserve": {"company.common_reserve": 11}, "fund": {"company.distributable_pool": 133}},
        "division": (133, 26, 5, 3, 110, 20),
        "claimants": (
            ("crew.ordinary", "crew.distributed_shares", 16),
            ("officer.quartermaster", "crew.distributed_shares", 3),
            ("officer.gunner", "crew.distributed_shares", 3),
            ("captain.player", "captain.personal_share", 4),
        ),
        "closing": {"company.common_reserve": 14},
    },
    "prototype.economy.fixture.007_prize_vessel_liquidation_risk": {
        "postings": {"source": {"ship.carried_prize": 200}, "retain_supplies": {"ship.usable_supplies": 20}, "liquidate": {"company.cash": 160}, "prize_crew_tow": {"company.cash": -20}, "fee": {"company.cash": -16}, "reserve": {"company.common_reserve": 24}, "fund": {"company.distributable_pool": 100}},
        "division": (100, 10, 10, 0, 80, 20),
        "closing": {"ship.usable_supplies": 20},
        "quote": ("context.007.combat_prize_sale", 180, (('market', -12), ('risk', -8)), 160),
    },
    "prototype.economy.fixture.008_cargo_lost_at_sea": {
        "postings": {"source": {"ship.carried_cargo": 80}, "loss": {"external.sea_loss": 80}},
        "closing": {"ship.carried_cargo": 0, "external.sea_loss": 80},
        "blocked": True,
    },
    "prototype.economy.fixture.009_player_surrender_concession": {
        "postings": {"forfeit_prize": {"external.enemy_concession": 7}, "forfeit_cargo": {"external.enemy_concession": 5}, "create_debt": {"company.debt_obligation": -20}},
        "opening": {"ship.carried_prize": 7, "ship.carried_cargo": 5, "company.debt_obligation": -3},
        "closing": {"ship.carried_prize": 0, "ship.carried_cargo": 0, "company.debt_obligation": -23},
        "blocked": True,
    },
    "prototype.economy.fixture.010_final_settlement_rounding": {
        "postings": {"source": {"company.cash": 101}, "fee": {"company.cash": -11}, "reserve": {"company.common_reserve": 7}, "fund": {"company.distributable_pool": 83}, "close": {"company.cash": 0, "company.distributable_pool": 0}},
        "division": (83, 7, 11, 6, 55, 22),
        "opening": {"captain.personal_share": 50},
        "closing": {"captain.personal_share": 72, "company.common_reserve": 13},
    },
}


def _event_objects(value: Any) -> Iterable[Mapping[str, Any]]:
    if isinstance(value, dict):
        if set(value) >= {"seq", "step", "type", "data"}:
            yield value
        for child in value.values():
            yield from _event_objects(child)
    elif isinstance(value, list):
        for child in value:
            yield from _event_objects(child)


def _source_provenance_errors(
    fixture: Mapping[str, Any], fixture_id: str
) -> List[str]:
    """Bind normalized aftermath, source facts, journal value, and asset provenance."""
    errors: List[str] = []
    facts = fixture.get("facts", [])
    facts = facts if isinstance(facts, list) else []
    aftermath = fixture.get("normalized_aftermath_inputs", [])
    aftermath = aftermath if isinstance(aftermath, list) else []
    transactions = fixture.get("transactions", [])
    transactions = transactions if isinstance(transactions, list) else []

    fact_by_instance = {
        fact.get("fact_instance_id"): fact
        for fact in facts
        if isinstance(fact, dict)
        and isinstance(fact.get("fact_instance_id"), str)
    }
    aftermath_by_instance = {
        record.get("fact_instance_id"): record
        for record in aftermath
        if isinstance(record, dict)
        and isinstance(record.get("fact_instance_id"), str)
    }
    normalized_fact_ids = set(aftermath_by_instance)

    all_lots: Dict[str, Mapping[str, Any]] = {}
    opening = fixture.get("opening_state", {})
    opening_lots = opening.get("asset_lots", []) if isinstance(opening, dict) else []
    for lot in opening_lots if isinstance(opening_lots, list) else []:
        if isinstance(lot, dict) and isinstance(lot.get("id"), str):
            all_lots[lot["id"]] = lot
            if lot.get("source_fact_instance_id") not in normalized_fact_ids:
                errors.append(
                    _diagnostic(
                        "SOURCE_PROVENANCE_MISMATCH",
                        fixture_id,
                        "opening",
                        f"lot={lot.get('id')} source fact is not normalized aftermath",
                    )
                )

    for transaction in transactions:
        if not isinstance(transaction, dict):
            continue
        tx_id = str(transaction.get("id", "unknown"))
        reason = transaction.get("reason_fact_instance_id")
        mutations = transaction.get("asset_mutations", [])
        mutations = mutations if isinstance(mutations, list) else []
        created_value = 0
        created_count = 0
        for mutation in mutations:
            if not isinstance(mutation, dict):
                continue
            op = mutation.get("op")
            candidate = (
                mutation.get("lot")
                if op == "create"
                else mutation.get("extracted_lot")
                if op == "extract"
                else None
            )
            if not isinstance(candidate, dict):
                continue
            lot_id = candidate.get("id")
            if isinstance(lot_id, str):
                all_lots[lot_id] = candidate
            source_fact = candidate.get("source_fact_instance_id")
            if source_fact != reason or source_fact not in normalized_fact_ids:
                errors.append(
                    _diagnostic(
                        "SOURCE_PROVENANCE_MISMATCH",
                        fixture_id,
                        tx_id,
                        f"lot={lot_id} source_fact={source_fact} reason={reason}",
                    )
                )
            if op == "create" and _is_int(candidate.get("appraised_value")):
                created_count += 1
                created_value += candidate["appraised_value"]

        if transaction.get("stage") != "gross_source" or transaction.get("kind") != "source":
            continue
        source_fact = fact_by_instance.get(reason)
        normalized = aftermath_by_instance.get(reason)
        if source_fact is None or normalized is None:
            errors.append(
                _diagnostic(
                    "SOURCE_PROVENANCE_MISMATCH",
                    fixture_id,
                    tx_id,
                    f"reason={reason} must resolve to fact and normalized aftermath",
                )
            )
            continue
        if (
            source_fact.get("fact_id") in {"PrizeSecured", "InventoryTransferred"}
            and normalized.get("kind") != source_fact.get("fact_id")
        ):
            errors.append(
                _diagnostic(
                    "SOURCE_PROVENANCE_MISMATCH",
                    fixture_id,
                    tx_id,
                    f"fact kind={source_fact.get('fact_id')} aftermath kind={normalized.get('kind')}",
                )
            )
        posting_gross = -sum(
            posting.get("delta", 0)
            for posting in transaction.get("postings", [])
            if isinstance(posting, dict)
            and posting.get("account_id") == "external.prize_origin"
            and _is_int(posting.get("delta"))
        )
        payload = source_fact.get("payload", {})
        payload = payload if isinstance(payload, dict) else {}
        source_value = next(
            (
                payload[key]
                for key in ("gross_value", "cargo_value", "amount", "value")
                if key in payload and _is_int(payload[key])
            ),
            None,
        )
        if source_value != posting_gross:
            errors.append(
                _diagnostic(
                    "SOURCE_PROVENANCE_MISMATCH",
                    fixture_id,
                    tx_id,
                    f"source value={source_value} gross posting={posting_gross}",
                )
            )
        if created_count and created_value != posting_gross:
            errors.append(
                _diagnostic(
                    "SOURCE_PROVENANCE_MISMATCH",
                    fixture_id,
                    tx_id,
                    f"created asset value={created_value} gross posting={posting_gross}",
                )
            )
        combat_provenance = payload.get("combat_provenance")
        if (
            combat_provenance is not None
            and combat_provenance != normalized.get("source_event_id")
        ):
            errors.append(
                _diagnostic(
                    "SOURCE_PROVENANCE_MISMATCH",
                    fixture_id,
                    tx_id,
                    f"combat provenance={combat_provenance} normalized source={normalized.get('source_event_id')}",
                )
            )

    quotes = fixture.get("liquidation_quotes", [])
    for quote in quotes if isinstance(quotes, list) else []:
        if not isinstance(quote, dict):
            continue
        provenance = quote.get("provenance", {})
        source_fact = (
            provenance.get("source_fact_instance_id")
            if isinstance(provenance, dict)
            else None
        )
        quoted_lot = all_lots.get(quote.get("asset_lot_id"))
        if (
            source_fact not in normalized_fact_ids
            or quoted_lot is None
            or quoted_lot.get("source_fact_instance_id") != source_fact
        ):
            errors.append(
                _diagnostic(
                    "SOURCE_PROVENANCE_MISMATCH",
                    fixture_id,
                    "opening",
                    f"quote={quote.get('quote_id')} source_fact={source_fact}",
                )
            )
    return errors


def _locked_fixture_errors(fixture: Mapping[str, Any], fixture_id: str) -> List[str]:
    expected = LOCKED_ECONOMY_VALUES.get(fixture_id)
    if expected is None:
        return []
    errors: List[str] = []
    transactions = fixture.get("transactions", [])
    transactions = transactions if isinstance(transactions, list) else []
    by_suffix = {}
    for transaction in transactions:
        if isinstance(transaction, dict) and isinstance(transaction.get("id"), str):
            by_suffix[transaction["id"].rsplit(".", 1)[-1]] = transaction
    for suffix, account_deltas in expected.get("postings", {}).items():
        transaction = by_suffix.get(suffix)
        actual: Dict[str, int] = {}
        for posting in transaction.get("postings", []) if isinstance(transaction, dict) else []:
            if isinstance(posting, dict) and isinstance(posting.get("account_id"), str) and _is_int(posting.get("delta")):
                actual[posting["account_id"]] = actual.get(posting["account_id"], 0) + posting["delta"]
        if any(actual.get(account_id) != delta for account_id, delta in account_deltas.items()):
            errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, str(transaction.get("id", suffix)) if isinstance(transaction, dict) else suffix, f"locked postings={account_deltas}"))
    for state_name, root_key in (("opening", "opening_state"), ("closing", "expected_closing_state")):
        state = fixture.get(root_key, {})
        accounts = state.get("accounts", {}) if isinstance(state, dict) else {}
        for account_id, value in expected.get(state_name, {}).items():
            if accounts.get(account_id, 0) != value:
                errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, state_name, f"account={account_id} expected={value}"))
    gross_fact_value = expected.get("gross_fact_value")
    if gross_fact_value is not None:
        facts = fixture.get("facts", [])
        source_facts = [
            fact
            for fact in facts
            if isinstance(fact, dict) and fact.get("fact_id") == "PrizeSecured"
        ] if isinstance(facts, list) else []
        actual_gross = (
            source_facts[0].get("payload", {}).get("gross_value")
            if len(source_facts) == 1
            and isinstance(source_facts[0].get("payload"), dict)
            else None
        )
        if actual_gross != gross_fact_value:
            errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, "opening", f"gross fact={actual_gross} expected={gross_fact_value}"))
    reserve_target = expected.get("reserve_target")
    if reserve_target is not None:
        snapshot = fixture.get("article_terms_snapshot", {})
        reserve_rule = snapshot.get("reserve_rule", {}) if isinstance(snapshot, dict) else {}
        if reserve_rule.get("kind") != "fixed" or reserve_rule.get("amount") != reserve_target:
            errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, "opening", f"reserve target={reserve_rule.get('amount')} expected={reserve_target}"))
    locked_claimants = expected.get("claimants")
    if locked_claimants is not None:
        snapshot = fixture.get("article_terms_snapshot", {})
        claimants = snapshot.get("claimants", []) if isinstance(snapshot, dict) else []
        actual_claimants = tuple(
            (
                claimant.get("claimant_id"),
                claimant.get("destination_account_id"),
                claimant.get("share_units"),
            )
            for claimant in claimants
            if isinstance(claimant, dict)
        ) if isinstance(claimants, list) else ()
        if actual_claimants != locked_claimants:
            errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, "opening", f"claimants={actual_claimants} expected={locked_claimants}"))
    division_expected = expected.get("division")
    if division_expected is not None:
        division_tx = by_suffix.get("division", {})
        division = division_tx.get("division", {}) if isinstance(division_tx, dict) else {}
        allocations = division.get("allocations", []) if isinstance(division, dict) else []
        crew = sum(item.get("amount", 0) for item in allocations if isinstance(item, dict) and item.get("destination_account_id") == "crew.distributed_shares" and _is_int(item.get("amount")))
        captain = sum(item.get("amount", 0) for item in allocations if isinstance(item, dict) and item.get("destination_account_id") == "captain.personal_share" and _is_int(item.get("amount")))
        actual = (division.get("distributable_pool"), division.get("total_share_units"), division.get("unit_value"), division.get("remainder"), crew, captain)
        if actual != division_expected:
            errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, str(division_tx.get("id", "division")) if isinstance(division_tx, dict) else "division", f"division={actual} expected={division_expected}"))
    if expected.get("blocked") and any(isinstance(tx, dict) and tx.get("kind") in {"reserve", "division", "settlement"} for tx in transactions):
        errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, "closing", "blocked fixture cannot reserve or divide"))
    quote_expected = expected.get("quote")
    if quote_expected is not None:
        quotes = fixture.get("liquidation_quotes", [])
        quote = quotes[0] if isinstance(quotes, list) and len(quotes) == 1 and isinstance(quotes[0], dict) else {}
        items = quote.get("revaluation_items", [])
        actual_quote = (quote.get("context_id"), quote.get("carrying_appraisal"), tuple((item.get("kind"), item.get("amount")) for item in items if isinstance(item, dict)), quote.get("gross_cash_proceeds"))
        if actual_quote != quote_expected:
            errors.append(_diagnostic("LOCKED_FIXTURE_MISMATCH", fixture_id, "opening", f"quote={actual_quote} expected={quote_expected}"))
    if fixture_id.endswith("009_player_surrender_concession"):
        combat_path = _repository_root() / "prototypes/combat/fixtures/003_player_surrender.json"
        combat, combat_errors = _load_json(combat_path)
        source_events = {event.get("seq"): event for event in _event_objects(combat)} if not combat_errors else {}
        required_sequences = [27, 28, 29]
        bridge = fixture.get("normalized_aftermath_inputs", [])
        if not isinstance(bridge, list) or len(bridge) != 3:
            errors.append(_diagnostic("COMBAT_BRIDGE_MISMATCH", fixture_id, "opening", "three normalized material events required"))
        else:
            for index, sequence in enumerate(required_sequences):
                record = bridge[index]
                if not isinstance(record, dict) or record.get("source_fixture_id") != "prototypes/combat/fixtures/003_player_surrender.json" or not _structurally_equal(record.get("source_event"), source_events.get(sequence)):
                    errors.append(_diagnostic("COMBAT_BRIDGE_MISMATCH", fixture_id, "opening", f"index={index} sequence={sequence}"))
        outcome_facts = [
            fact for fact in fixture.get("facts", [])
            if isinstance(fact, dict)
            and fact.get("fact_id") == "OutcomeSelected"
        ] if isinstance(fixture.get("facts"), list) else []
        if (
            len(outcome_facts) != 1
            or outcome_facts[0].get("payload", {}).get("outcome") != "player_surrender"
            or not _structurally_equal(
                outcome_facts[0].get("payload", {}).get("source_event"),
                source_events.get(33),
            )
        ):
            errors.append(_diagnostic("COMBAT_BRIDGE_MISMATCH", fixture_id, "opening", "OutcomeSelected seq=33 differs"))
        if fixture.get("run_loss") is not False or fixture.get("loss_reason") is not None:
            errors.append(_diagnostic("COMBAT_BRIDGE_MISMATCH", fixture_id, "closing", "player_surrender is not a run loss"))
    return errors


def verify_ledger_fixture(path: Path, rules: Mapping[str, Any]) -> List[str]:
    """Recompute one ledger fixture without mutating caller data or external state."""
    path = Path(path)
    fixture, load_errors = _load_json(path)
    if load_errors:
        return load_errors
    if not isinstance(fixture, dict):
        return [_diagnostic("FIXTURE_TYPE_INVALID", path.stem, "opening", "root must be object")]
    raw_fixture_id = fixture.get("id")
    fixture_id = raw_fixture_id if isinstance(raw_fixture_id, str) and raw_fixture_id else path.stem
    errors: List[str] = []
    _closed_keys(fixture, ROOT_REQUIRED, ROOT_OPTIONAL, errors, fixture_id, "opening", "$",)
    errors.extend(_integer_errors(fixture, fixture_id, "opening"))
    _stable_id(raw_fixture_id, errors, fixture_id, "opening", "$.id")
    if not _is_int(fixture.get("schema_version")) or fixture.get("schema_version") != 1:
        errors.append(_diagnostic("SCHEMA_VERSION_INVALID", fixture_id, "opening", "expected=1"))
    if (
        not _is_int(fixture.get("rules_version"))
        or fixture.get("rules_version") != rules.get("rules_version")
    ):
        errors.append(_diagnostic("RULES_VERSION_MISMATCH", fixture_id, "opening", f"expected={rules.get('rules_version')}"))
    _validate_article_snapshot(fixture.get("article_terms_snapshot"), rules, errors, fixture_id, "opening", "$.article_terms_snapshot")

    references = fixture.get("article_terms_references", [])
    if not isinstance(references, list):
        errors.append(_diagnostic("ARTICLE_REFERENCES_INVALID", fixture_id, "opening", "expected=list"))
    else:
        for index, reference in enumerate(references):
            if not _structurally_equal(reference, fixture.get("article_terms_snapshot")):
                errors.append(_diagnostic("ARTICLE_SNAPSHOT_MISMATCH", fixture_id, "opening", f"reference={index}"))

    opening = fixture.get("opening_state")
    if not _closed_keys(opening, STATE_REQUIRED | {"capacity_limit"}, set(), errors, fixture_id, "opening", "$.opening_state"):
        opening = {}
    closing = fixture.get("expected_closing_state")
    if not _closed_keys(closing, STATE_REQUIRED | {"live_capacity_units"}, set(), errors, fixture_id, "closing", "$.expected_closing_state"):
        closing = {}
    capacity_limit = opening.get("capacity_limit")
    if not _is_int(capacity_limit) or capacity_limit < 0:
        errors.append(_diagnostic("CAPACITY_LIMIT_INVALID", fixture_id, "opening", f"value={capacity_limit!r}"))
        capacity_limit = 0

    accounts: Dict[str, Any] = copy.deepcopy(opening.get("accounts", {})) if isinstance(opening.get("accounts"), dict) else {}
    for account_id in rules.get("accounts", {}):
        accounts.setdefault(account_id, 0)
    lots: Dict[str, Dict[str, Any]] = {}
    opening_lots = opening.get("asset_lots", [])
    if not isinstance(opening_lots, list):
        errors.append(_diagnostic("ASSET_LOTS_INVALID", fixture_id, "opening", "expected=list"))
    else:
        for index, lot in enumerate(opening_lots):
            if _validate_lot(lot, rules, errors, fixture_id, "opening", f"$.opening_state.asset_lots[{index}]"):
                lot_id = _stable_id(
                    lot.get("id"),
                    errors,
                    fixture_id,
                    "opening",
                    f"$.opening_state.asset_lots[{index}].id",
                )
                if lot_id is None:
                    continue
                if lot_id in lots:
                    errors.append(_diagnostic("DUPLICATE_ID", fixture_id, "opening", f"namespace=asset_lot id={lot_id}"))
                else:
                    lots[lot_id] = copy.deepcopy(lot)
    consumed_ids = {lot_id for lot_id, lot in lots.items() if lot.get("status") in set(rules.get("consumed_asset_statuses", []))}

    obligations: Dict[str, Dict[str, Any]] = {}
    opening_obligations = opening.get("obligations", [])
    if not isinstance(opening_obligations, list):
        errors.append(_diagnostic("OBLIGATIONS_INVALID", fixture_id, "opening", "expected=list"))
    else:
        for index, obligation in enumerate(opening_obligations):
            if _validate_obligation(obligation, rules, errors, fixture_id, "opening", f"$.opening_state.obligations[{index}]"):
                obligation_id = _stable_id(
                    obligation.get("id"),
                    errors,
                    fixture_id,
                    "opening",
                    f"$.opening_state.obligations[{index}].id",
                )
                if obligation_id is None:
                    continue
                if obligation_id in obligations:
                    errors.append(_diagnostic("DUPLICATE_ID", fixture_id, "opening", f"namespace=obligation id={obligation_id}"))
                else:
                    obligations[obligation_id] = copy.deepcopy(obligation)
    in_flight = _validate_clearing_values(
        opening.get("in_flight_clearing", {}),
        errors,
        fixture_id,
        "opening",
        "$.opening_state.in_flight_clearing",
    )
    errors.extend(_account_state_errors(accounts, lots, obligations, in_flight, rules, fixture_id, "opening"))
    opening_capacity = _live_capacity(lots, rules)
    if opening_capacity > MAX_I64:
        errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, "opening", f"capacity={opening_capacity}"))
    if opening_capacity > capacity_limit:
        errors.append(_diagnostic("CAPACITY_EXCEEDED", fixture_id, "opening", f"used={opening_capacity} limit={capacity_limit}"))

    facts = fixture.get("facts", [])
    fact_ids: Set[str] = set()
    if not isinstance(facts, list):
        errors.append(_diagnostic("FACTS_INVALID", fixture_id, "opening", "expected=list"))
        facts = []
    for index, fact in enumerate(facts):
        if not isinstance(fact, dict) or set(fact) != {"fact_instance_id", "fact_id", "source_transaction_id", "visible", "payload"}:
            errors.append(_diagnostic("FACT_INVALID", fixture_id, "opening", f"index={index}"))
            continue
        instance_id = _stable_id(
            fact.get("fact_instance_id"),
            errors,
            fixture_id,
            str(fact.get("source_transaction_id", "opening")),
            f"$.facts[{index}].fact_instance_id",
        )
        _stable_id(
            fact.get("fact_id"),
            errors,
            fixture_id,
            str(fact.get("source_transaction_id", "opening")),
            f"$.facts[{index}].fact_id",
        )
        _stable_id(
            fact.get("source_transaction_id"),
            errors,
            fixture_id,
            str(fact.get("source_transaction_id", "opening")),
            f"$.facts[{index}].source_transaction_id",
        )
        if instance_id is None:
            continue
        if instance_id in fact_ids:
            errors.append(_diagnostic("DUPLICATE_ID", fixture_id, fact.get("source_transaction_id", "opening"), f"namespace=fact_instance id={instance_id}"))
        fact_ids.add(instance_id)
        if not isinstance(fact.get("visible"), bool):
            errors.append(_diagnostic("FACT_VISIBILITY_INVALID", fixture_id, fact.get("source_transaction_id", "opening"), f"id={instance_id}"))

    aftermath_ids: Set[str] = set()
    aftermath_fact_ids: Set[str] = set()
    aftermath = fixture.get("normalized_aftermath_inputs", [])
    if not isinstance(aftermath, list):
        errors.append(_diagnostic("AFTERMATH_INVALID", fixture_id, "opening", "expected=list"))
        aftermath = []
    aftermath_required = {
        "id", "kind", "source_system", "source_event_id", "fact_instance_id"
    }
    bridge_optional = {"source_fixture_id", "source_event"}
    for index, record in enumerate(aftermath):
        if (
            not isinstance(record, dict)
            or not aftermath_required.issubset(record)
            or set(record) - aftermath_required - bridge_optional
            or (("source_fixture_id" in record) != ("source_event" in record))
        ):
            errors.append(_diagnostic("AFTERMATH_INVALID", fixture_id, "opening", f"index={index}"))
            continue
        record_id = _stable_id(
            record.get("id"), errors, fixture_id, "opening", f"$.normalized_aftermath_inputs[{index}].id"
        )
        record_fact_id = _stable_id(
            record.get("fact_instance_id"),
            errors,
            fixture_id,
            "opening",
            f"$.normalized_aftermath_inputs[{index}].fact_instance_id",
        )
        _stable_id(
            record.get("source_system"),
            errors,
            fixture_id,
            "opening",
            f"$.normalized_aftermath_inputs[{index}].source_system",
        )
        _stable_id(
            record.get("source_event_id"),
            errors,
            fixture_id,
            "opening",
            f"$.normalized_aftermath_inputs[{index}].source_event_id",
        )
        if not isinstance(record.get("kind"), str) or record.get("kind") not in set(rules.get("aftermath_kinds", [])):
            errors.append(_diagnostic("AFTERMATH_KIND_INVALID", fixture_id, "opening", f"index={index}"))
        if record_id is not None and record_id in aftermath_ids:
            errors.append(_diagnostic("DUPLICATE_ID", fixture_id, "opening", f"namespace=aftermath id={record.get('id')}"))
        if record_fact_id is not None and record_fact_id in aftermath_fact_ids:
            errors.append(_diagnostic("DUPLICATE_ID", fixture_id, "opening", f"namespace=aftermath_fact id={record.get('fact_instance_id')}"))
        if record_id is not None:
            aftermath_ids.add(record_id)
        if record_fact_id is not None:
            aftermath_fact_ids.add(record_fact_id)

        if "source_fixture_id" in record:
            source_fixture_id = record.get("source_fixture_id")
            source_event = record.get("source_event")
            if (
                fixture_id
                != "prototype.economy.fixture.009_player_surrender_concession"
                or
                source_fixture_id
                != "prototypes/combat/fixtures/003_player_surrender.json"
                or not isinstance(source_event, dict)
            ):
                errors.append(
                    _diagnostic(
                        "COMBAT_BRIDGE_MISMATCH",
                        fixture_id,
                        "opening",
                        f"index={index}",
                    )
                )

    quotes = _validate_quotes(fixture.get("liquidation_quotes"), rules, errors, fixture_id)
    transactions = fixture.get("transactions", [])
    if not isinstance(transactions, list):
        errors.append(_diagnostic("TRANSACTIONS_INVALID", fixture_id, "opening", "expected=list"))
        transactions = []
    transaction_ids = [
        transaction.get("id")
        for transaction in transactions
        if isinstance(transaction, dict)
        and isinstance(transaction.get("id"), str)
        and transaction.get("id")
    ]
    duplicate_transactions = _duplicates(transaction_ids)
    transaction_id_set = set(transaction_ids)
    for fact in facts:
        if (
            isinstance(fact, dict)
            and isinstance(fact.get("source_transaction_id"), str)
            and fact.get("source_transaction_id") not in transaction_id_set
        ):
            errors.append(
                _diagnostic(
                    "FACT_SOURCE_UNKNOWN",
                    fixture_id,
                    str(fact.get("source_transaction_id", "opening")),
                    f"fact_instance_id={fact.get('fact_instance_id')}",
                )
            )
    stage_indexes = {stage: index for index, stage in enumerate(rules.get("stages", []))}
    prior_stage = -1
    emitted_across_transactions: Set[str] = set()
    reserve_required: Optional[int] = None
    reserve_funded = 0
    reserve_seen = False

    for index, transaction in enumerate(transactions):
        raw_tx_id = transaction.get("id") if isinstance(transaction, dict) else None
        tx_id = raw_tx_id if isinstance(raw_tx_id, str) and raw_tx_id else f"index:{index}"
        _stable_id(raw_tx_id, errors, fixture_id, str(tx_id), f"$.transactions[{index}].id")
        if tx_id in duplicate_transactions:
            errors.append(_diagnostic("DUPLICATE_ID", fixture_id, str(tx_id), f"namespace=transaction id={tx_id}"))
        if not _closed_keys(transaction, TX_REQUIRED, TX_OPTIONAL, errors, fixture_id, str(tx_id), f"$.transactions[{index}]"):
            continue
        errors.extend(_integer_errors(transaction, fixture_id, str(tx_id), f"$.transactions[{index}]"))
        stage = transaction.get("stage")
        kind = transaction.get("kind")
        if not isinstance(stage, str) or stage not in stage_indexes:
            errors.append(_diagnostic("STAGE_INVALID", fixture_id, str(tx_id), f"stage={stage}"))
        else:
            if stage_indexes[stage] < prior_stage:
                errors.append(_diagnostic("STAGE_ORDER_INVALID", fixture_id, str(tx_id), f"stage={stage}"))
            prior_stage = max(prior_stage, stage_indexes[stage])
            if (
                reserve_required is None
                and stage_indexes[stage] >= stage_indexes["mandatory_reserve"]
            ):
                snapshot_for_terms = fixture.get("article_terms_snapshot")
                reserve_rule = (
                    snapshot_for_terms.get("reserve_rule", {})
                    if isinstance(snapshot_for_terms, dict)
                    else {}
                )
                if reserve_rule.get("kind") == "fixed" and _is_int(
                    reserve_rule.get("amount")
                ):
                    reserve_required = reserve_rule["amount"]
                elif reserve_rule.get("kind") == "percentage_floor" and _is_int(
                    reserve_rule.get("basis_points")
                ):
                    cash_value = accounts.get("company.cash", 0)
                    reserve_base = max(cash_value, 0) if _is_int(cash_value) else 0
                    basis_points = reserve_rule["basis_points"]
                    reserve_required = (
                        (reserve_base // 10000) * basis_points
                        + ((reserve_base % 10000) * basis_points) // 10000
                    )
        if not isinstance(kind, str) or kind not in set(rules.get("transaction_kinds", [])):
            errors.append(_diagnostic("TRANSACTION_KIND_INVALID", fixture_id, str(tx_id), f"kind={kind}"))
        allowed_accounts = (
            set(rules.get("legal_stage_kind_accounts", {}).get(stage, {}).get(kind, []))
            if isinstance(stage, str) and isinstance(kind, str)
            else set()
        )
        if not allowed_accounts:
            errors.append(_diagnostic("STAGE_KIND_ILLEGAL", fixture_id, str(tx_id), f"stage={stage} kind={kind}"))

        reason = _stable_id(
            transaction.get("reason_fact_instance_id"),
            errors,
            fixture_id,
            str(tx_id),
            f"$.transactions[{index}].reason_fact_instance_id",
        )
        if reason is not None and reason not in fact_ids | aftermath_fact_ids:
            errors.append(_diagnostic("REASON_FACT_UNKNOWN", fixture_id, str(tx_id), f"fact_instance_id={reason}"))
        postings = transaction.get("postings")
        if not isinstance(postings, list) or not postings:
            errors.append(_diagnostic("POSTINGS_INVALID", fixture_id, str(tx_id), "postings must be nonempty list"))
            postings = []
        posting_sum = 0
        all_zero = True
        for posting_index, posting in enumerate(postings):
            if not isinstance(posting, dict) or set(posting) != {"account_id", "delta", "currency"}:
                errors.append(_diagnostic("POSTING_INVALID", fixture_id, str(tx_id), f"index={posting_index}"))
                continue
            account_id = posting.get("account_id")
            delta = posting.get("delta")
            valid_account_id = _stable_id(
                account_id,
                errors,
                fixture_id,
                str(tx_id),
                f"$.transactions[{index}].postings[{posting_index}].account_id",
            )
            if posting.get("currency") != rules.get("currency"):
                errors.append(_diagnostic("CURRENCY_INVALID", fixture_id, str(tx_id), f"account={account_id}"))
            if valid_account_id is None:
                pass
            elif valid_account_id not in rules.get("accounts", {}):
                errors.append(_diagnostic("ACCOUNT_UNKNOWN", fixture_id, str(tx_id), f"account={account_id}"))
            elif valid_account_id not in allowed_accounts:
                errors.append(_diagnostic("ACCOUNT_STAGE_ILLEGAL", fixture_id, str(tx_id), f"stage={stage} kind={kind} account={account_id}"))
            if not _is_int(delta) or not MIN_I64 <= delta <= MAX_I64:
                errors.append(_diagnostic("POSTING_DELTA_INVALID", fixture_id, str(tx_id), f"account={account_id}"))
                continue
            posting_sum += delta
            if not MIN_I64 <= posting_sum <= MAX_I64:
                errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, str(tx_id), "posting sum overflow"))
            all_zero = all_zero and delta == 0
        if posting_sum != 0:
            errors.append(_diagnostic("POSTINGS_UNBALANCED", fixture_id, str(tx_id), f"sum={posting_sum}"))
        if all_zero and transaction.get("no_op") is not True:
            errors.append(_diagnostic("NO_OP_NOT_EXPLICIT", fixture_id, str(tx_id), "zero transaction requires no_op=true"))
        if not all_zero and "no_op" in transaction:
            errors.append(_diagnostic("NO_OP_INVALID", fixture_id, str(tx_id), "nonzero transaction cannot declare no_op"))

        emitted = transaction.get("emitted_fact_instance_ids", [])
        if not isinstance(emitted, list):
            errors.append(_diagnostic("EMITTED_FACTS_INVALID", fixture_id, str(tx_id), "expected=list"))
            emitted = []
        for emitted_id in emitted:
            emitted_id = _stable_id(
                emitted_id,
                errors,
                fixture_id,
                str(tx_id),
                f"$.transactions[{index}].emitted_fact_instance_ids",
            )
            if emitted_id is None:
                continue
            matching = [
                fact
                for fact in facts
                if isinstance(fact, dict)
                and fact.get("fact_instance_id") == emitted_id
                and fact.get("source_transaction_id") == tx_id
            ]
            if len(matching) != 1:
                errors.append(_diagnostic("EMITTED_FACT_UNKNOWN", fixture_id, str(tx_id), f"fact_instance_id={emitted_id}"))
            if emitted_id in emitted_across_transactions:
                errors.append(_diagnostic("DUPLICATE_ID", fixture_id, str(tx_id), f"namespace=emitted_fact id={emitted_id}"))
            emitted_across_transactions.add(emitted_id)

        if kind == "reserve":
            reserve_seen = True
            snapshot_matches = _structurally_equal(
                transaction.get("article_terms_snapshot"),
                fixture.get("article_terms_snapshot"),
            )
            cash_delta = sum(
                posting.get("delta", 0)
                for posting in postings
                if isinstance(posting, dict)
                and posting.get("account_id") == "company.cash"
                and _is_int(posting.get("delta"))
            )
            reserve_delta = sum(
                posting.get("delta", 0)
                for posting in postings
                if isinstance(posting, dict)
                and posting.get("account_id") == "company.common_reserve"
                and _is_int(posting.get("delta"))
            )
            if (
                not snapshot_matches
                or reserve_delta < 0
                or cash_delta != -reserve_delta
            ):
                errors.append(
                    _diagnostic(
                        "RESERVE_POSTINGS_INVALID",
                        fixture_id,
                        str(tx_id),
                        f"cash_delta={cash_delta} reserve_delta={reserve_delta}",
                    )
                )
            else:
                reserve_funded += reserve_delta

        if stage in {
            "fund_distributable",
            "divide_shares",
            "close_settlement",
        }:
            if reserve_required and not reserve_seen:
                errors.append(
                    _diagnostic(
                        "RESERVE_REQUIRED",
                        fixture_id,
                        str(tx_id),
                        f"required={reserve_required}",
                    )
                )
            elif reserve_required is not None and reserve_funded != reserve_required:
                errors.append(
                    _diagnostic(
                        "RESERVE_UNDERFUNDED",
                        fixture_id,
                        str(tx_id),
                        f"required={reserve_required} funded={reserve_funded}",
                    )
                )

        staged_accounts = copy.deepcopy(accounts)
        staged_lots = copy.deepcopy(lots)
        staged_obligations = copy.deepcopy(obligations)
        staged_consumed = set(consumed_ids)
        for posting in postings:
            if (
                isinstance(posting, dict)
                and isinstance(posting.get("account_id"), str)
                and posting.get("account_id") in staged_accounts
                and _is_int(posting.get("delta"))
            ):
                before = staged_accounts[posting["account_id"]]
                after = before + posting["delta"] if _is_int(before) else before
                if _is_int(after) and not MIN_I64 <= after <= MAX_I64:
                    errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, str(tx_id), f"account={posting['account_id']}"))
                else:
                    staged_accounts[posting["account_id"]] = after
        lot_value_before = sum(
            lot.get("appraised_value", 0)
            if _is_int(lot.get("appraised_value"))
            else 0
            for lot in lots.values()
            if lot.get("status") in set(rules.get("live_asset_statuses", []))
        )
        _apply_asset_mutations(
            transaction.get("asset_mutations"),
            staged_lots,
            staged_consumed,
            kind,
            rules,
            errors,
            fixture_id,
            str(tx_id),
        )
        _apply_obligation_mutations(transaction.get("obligation_mutations"), staged_obligations, rules, errors, fixture_id, str(tx_id))

        if kind == "revalue":
            market_delta = sum(
                posting.get("delta", 0)
                for posting in postings
                if isinstance(posting, dict)
                and posting.get("account_id") == "external.market_variance"
                and _is_int(posting.get("delta"))
            )
            lot_value_after = sum(
                lot.get("appraised_value", 0)
                if _is_int(lot.get("appraised_value"))
                else 0
                for lot in staged_lots.values()
                if lot.get("status") in set(rules.get("live_asset_statuses", []))
            )
            lot_delta = lot_value_after - lot_value_before
            mutations = transaction.get("asset_mutations")
            if (
                not isinstance(mutations, list)
                or not mutations
                or any(mutation.get("op") != "revalue" for mutation in mutations if isinstance(mutation, dict))
                or lot_delta == 0
                or market_delta != -lot_delta
            ):
                errors.append(_diagnostic("REVALUE_PAIR_MISSING", fixture_id, str(tx_id), f"lot_delta={lot_delta} market_delta={market_delta}"))
        posting_deltas: Dict[str, int] = {}
        for posting in postings:
            if (
                isinstance(posting, dict)
                and isinstance(posting.get("account_id"), str)
                and _is_int(posting.get("delta"))
            ):
                account_id = posting.get("account_id")
                posting_deltas[account_id] = posting_deltas.get(account_id, 0) + posting["delta"]
        consume_mutations = [
            mutation
            for mutation in transaction.get("asset_mutations", [])
            if isinstance(mutation, dict) and mutation.get("op") == "consume"
        ] if isinstance(transaction.get("asset_mutations", []), list) else []
        if consume_mutations:
            liquidation_consumption = (
                stage == "liquidate"
                and kind == "transfer"
                and len(consume_mutations) == 1
                and consume_mutations[0].get("final_status") == "liquidated"
            )
            disposal_consumption = (
                kind == "loss"
                and len(consume_mutations) == 1
                and isinstance(consume_mutations[0].get("final_status"), str)
                and consume_mutations[0].get("final_status")
                in {"lost", "forfeited"}
            )
            if not liquidation_consumption and not disposal_consumption:
                errors.append(
                    _diagnostic(
                        "ASSET_CONSUMPTION_UNAUTHORIZED",
                        fixture_id,
                        str(tx_id),
                        f"stage={stage} kind={kind}",
                    )
                )

        raw_quote_id = transaction.get("liquidation_quote_id")
        quote_id = None
        if raw_quote_id is not None:
            quote_id = _stable_id(
                raw_quote_id,
                errors,
                fixture_id,
                str(tx_id),
                f"$.transactions[{index}].liquidation_quote_id",
            )
        if stage == "liquidate" and kind == "transfer":
            if quote_id is None:
                errors.append(
                    _diagnostic(
                        "LIQUIDATION_QUOTE_REQUIRED",
                        fixture_id,
                        str(tx_id),
                        "liquidation transfer requires quote",
                    )
                )
            else:
                quote = quotes.get(quote_id)
                if quote is None:
                    errors.append(_diagnostic("QUOTE_REFERENCE_INVALID", fixture_id, str(tx_id), f"quote={quote_id}"))
                else:
                    lot_id = quote.get("asset_lot_id")
                    lot = lots.get(lot_id) if isinstance(lot_id, str) else None
                    consume_matches = [
                        mutation
                        for mutation in consume_mutations
                        if mutation.get("lot_id") == lot_id
                        and mutation.get("final_status") == "liquidated"
                    ]
                    if (
                        lot is None
                        or lot.get("status") != "held"
                        or lot.get("appraised_value") != quote.get("carrying_appraisal")
                        or len(consume_mutations) != 1
                        or len(consume_matches) != 1
                    ):
                        errors.append(
                            _diagnostic(
                                "LIQUIDATION_LOT_MISMATCH",
                                fixture_id,
                                str(tx_id),
                                f"quote={quote_id} lot={lot_id}",
                            )
                        )
                    else:
                        carrying = quote["carrying_appraisal"]
                        gross = quote["gross_cash_proceeds"]
                        if not _is_int(carrying) or not _is_int(gross):
                            errors.append(
                                _diagnostic(
                                    "LIQUIDATION_POSTINGS_MISMATCH",
                                    fixture_id,
                                    str(tx_id),
                                    "quote amounts must be integers",
                                )
                            )
                        else:
                            expected_liquidation_deltas = {
                                lot["holder_account_id"]: -carrying,
                                "company.cash": gross,
                                "external.market_variance": carrying - gross,
                            }
                            if any(
                                posting_deltas.get(account_id, 0) != expected_delta
                                for account_id, expected_delta in expected_liquidation_deltas.items()
                            ):
                                errors.append(
                                    _diagnostic(
                                        "LIQUIDATION_POSTINGS_MISMATCH",
                                        fixture_id,
                                        str(tx_id),
                                        f"expected={expected_liquidation_deltas} actual={posting_deltas}",
                                    )
                                )
        elif quote_id is not None:
            errors.append(_diagnostic("QUOTE_REFERENCE_INVALID", fixture_id, str(tx_id), f"quote={quote_id}"))

        if kind == "loss":
            if len(consume_mutations) != 1:
                errors.append(
                    _diagnostic(
                        "DISPOSAL_MISMATCH",
                        fixture_id,
                        str(tx_id),
                        "loss requires exactly one consume mutation",
                    )
                )
            else:
                consume = consume_mutations[0]
                lot_id = consume.get("lot_id")
                lot = lots.get(lot_id) if isinstance(lot_id, str) else None
                status = consume.get("final_status")
                counterparty = {
                    "lost": "external.sea_loss",
                    "forfeited": "external.enemy_concession",
                }.get(status) if isinstance(status, str) else None
                if lot is None or lot.get("status") != "held" or counterparty is None:
                    errors.append(
                        _diagnostic(
                            "DISPOSAL_MISMATCH",
                            fixture_id,
                            str(tx_id),
                            f"lot={lot_id} status={status}",
                        )
                    )
                else:
                    carrying = lot["appraised_value"]
                    if not _is_int(carrying):
                        errors.append(
                            _diagnostic(
                                "DISPOSAL_MISMATCH",
                                fixture_id,
                                str(tx_id),
                                f"lot={lot_id} carrying value must be integer",
                            )
                        )
                        carrying = 0
                    expected_disposal_deltas = {
                        lot["holder_account_id"]: -carrying,
                        counterparty: carrying,
                    }
                    other_counterparty = (
                        "external.enemy_concession"
                        if counterparty == "external.sea_loss"
                        else "external.sea_loss"
                    )
                    if (
                        any(
                            posting_deltas.get(account_id, 0) != expected_delta
                            for account_id, expected_delta in expected_disposal_deltas.items()
                        )
                        or posting_deltas.get(other_counterparty, 0) != 0
                    ):
                        errors.append(
                            _diagnostic(
                                "DISPOSAL_MISMATCH",
                                fixture_id,
                                str(tx_id),
                                f"expected={expected_disposal_deltas} actual={posting_deltas}",
                            )
                        )

        transaction_snapshot = transaction.get("article_terms_snapshot")
        if transaction_snapshot is not None and not _structurally_equal(
            transaction_snapshot, fixture.get("article_terms_snapshot")
        ):
            errors.append(_diagnostic("ARTICLE_SNAPSHOT_MISMATCH", fixture_id, str(tx_id), "transaction snapshot differs"))
        if kind == "division":
            division = transaction.get("division")
            if not _structurally_equal(
                transaction_snapshot, fixture.get("article_terms_snapshot")
            ) or not isinstance(division, dict):
                errors.append(_diagnostic("DIVISION_INPUT_INVALID", fixture_id, str(tx_id), "snapshot and division audit required"))
            else:
                required = {"distributable_pool", "total_share_units", "unit_value", "allocations", "remainder"}
                _closed_keys(division, required, set(), errors, fixture_id, str(tx_id), f"$.transactions[{index}].division")
                claimant_records = transaction_snapshot.get("claimants", [])
                claimant_units_valid = (
                    isinstance(claimant_records, list)
                    and all(
                        isinstance(claimant, dict)
                        and isinstance(claimant.get("claimant_id"), str)
                        and bool(claimant.get("claimant_id"))
                        and isinstance(
                            claimant.get("destination_account_id"), str
                        )
                        and bool(claimant.get("destination_account_id"))
                        and _is_int(claimant.get("share_units"))
                        and claimant.get("share_units") >= 0
                        for claimant in claimant_records
                    )
                )
                total_units = (
                    sum(claimant["share_units"] for claimant in claimant_records)
                    if claimant_units_valid
                    else 0
                )
                pool = division.get("distributable_pool")
                live_pool = accounts.get("company.distributable_pool", 0)
                if _is_int(pool) and pool != live_pool:
                    errors.append(
                        _diagnostic(
                            "DIVISION_POOL_NOT_FULL",
                            fixture_id,
                            str(tx_id),
                            f"declared={pool} live={live_pool}",
                        )
                    )
                audit_integer_fields = (
                    "distributable_pool",
                    "total_share_units",
                    "unit_value",
                    "remainder",
                )
                if not claimant_units_valid:
                    errors.append(
                        _diagnostic(
                            "DIVISION_ARITHMETIC_INVALID",
                            fixture_id,
                            str(tx_id),
                            "claimant share units must be nonnegative integers",
                        )
                    )
                elif any(
                    not _is_int(division.get(field))
                    for field in audit_integer_fields
                ):
                    errors.append(_diagnostic("DIVISION_ARITHMETIC_INVALID", fixture_id, str(tx_id), "audit fields must be integers"))
                elif total_units > MAX_I64:
                    errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, str(tx_id), f"total_share_units={total_units}"))
                elif total_units == 0:
                    errors.append(_diagnostic("DIVISION_ZERO_UNITS", fixture_id, str(tx_id), "total_share_units=0"))
                elif division.get("total_share_units") != total_units or not _is_int(pool):
                    errors.append(_diagnostic("DIVISION_ARITHMETIC_INVALID", fixture_id, str(tx_id), "pool or units differ"))
                else:
                    unit_value = pool // total_units
                    allocations = [
                        {
                            "claimant_id": claimant["claimant_id"],
                            "destination_account_id": claimant["destination_account_id"],
                            "share_units": claimant["share_units"],
                            "amount": unit_value * claimant["share_units"],
                        }
                        for claimant in claimant_records
                    ]
                    if any(item["amount"] > MAX_I64 for item in allocations):
                        errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, str(tx_id), "claimant allocation overflow"))
                    remainder = pool - sum(item["amount"] for item in allocations)
                    if not MIN_I64 <= remainder <= MAX_I64:
                        errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, str(tx_id), f"remainder={remainder}"))
                    if (
                        division.get("unit_value") != unit_value
                        or not _structurally_equal(
                            division.get("allocations"), allocations
                        )
                        or division.get("remainder") != remainder
                    ):
                        errors.append(_diagnostic("DIVISION_ARITHMETIC_INVALID", fixture_id, str(tx_id), f"unit_value={unit_value} remainder={remainder}"))
                    expected_recipient_deltas: Dict[str, int] = {}
                    for allocation in allocations:
                        destination = allocation["destination_account_id"]
                        expected_recipient_deltas[destination] = (
                            expected_recipient_deltas.get(destination, 0)
                            + allocation["amount"]
                        )
                    actual_deltas: Dict[str, int] = {}
                    for posting in postings:
                        if (
                            isinstance(posting, dict)
                            and isinstance(posting.get("account_id"), str)
                            and _is_int(posting.get("delta"))
                        ):
                            account_id = posting.get("account_id")
                            actual_deltas[account_id] = actual_deltas.get(account_id, 0) + posting["delta"]
                    expected_deltas = {
                        "company.distributable_pool": -pool,
                        "company.common_reserve": remainder,
                        "crew.distributed_shares": 0,
                        "captain.personal_share": 0,
                        **expected_recipient_deltas,
                    }
                    for account_id, expected_delta in expected_deltas.items():
                        if actual_deltas.get(account_id, 0) != expected_delta:
                            errors.append(
                                _diagnostic(
                                    "DIVISION_POSTINGS_MISMATCH",
                                    fixture_id,
                                    str(tx_id),
                                    f"account={account_id} expected={expected_delta} actual={actual_deltas.get(account_id, 0)}",
                                )
                            )
                    rounding_positive = sum(
                        posting.get("delta", 0)
                        for posting in postings
                        if isinstance(posting, dict)
                        and posting.get("account_id") == "company.rounding_remainder"
                        and _is_int(posting.get("delta"))
                        and posting["delta"] > 0
                    )
                    rounding_negative = sum(
                        posting.get("delta", 0)
                        for posting in postings
                        if isinstance(posting, dict)
                        and posting.get("account_id") == "company.rounding_remainder"
                        and _is_int(posting.get("delta"))
                        and posting["delta"] < 0
                    )
                    if (
                        actual_deltas.get("company.rounding_remainder", 0) != 0
                        or rounding_positive != remainder
                        or rounding_negative != -remainder
                    ):
                        errors.append(
                            _diagnostic(
                                "DIVISION_REMAINDER_PATH_INVALID",
                                fixture_id,
                                str(tx_id),
                                f"remainder={remainder} positive={rounding_positive} negative={rounding_negative}",
                            )
                        )
            emitted_set = {
                emitted_id
                for emitted_id in emitted
                if isinstance(emitted_id, str) and emitted_id
            }
            division_facts = [
                fact
                for fact in facts
                if isinstance(fact, dict)
                and fact.get("fact_instance_id") in emitted_set
                and fact.get("fact_id")
                == rules.get("division_rule", {}).get("completed_fact_id")
                and fact.get("visible") is True
            ]
            if len(division_facts) != 1:
                errors.append(_diagnostic("DIVISION_FACT_MISSING", fixture_id, str(tx_id), "one visible CompanyDivisionCompleted fact required"))
            elif isinstance(division, dict) and isinstance(transaction_snapshot, dict):
                captain_delta = sum(
                    posting.get("delta", 0)
                    for posting in postings
                    if isinstance(posting, dict)
                    and posting.get("account_id") == "captain.personal_share"
                    and _is_int(posting.get("delta"))
                )
                expected_payload = {
                    "distributable_pool": division.get("distributable_pool"),
                    "article_snapshot_id": transaction_snapshot.get("snapshot_id"),
                    "claimants": division.get("allocations"),
                    "total_share_units": division.get("total_share_units"),
                    "unit_value": division.get("unit_value"),
                    "remainder": division.get("remainder"),
                    "captain_share_delta": captain_delta,
                }
                if not _structurally_equal(
                    division_facts[0].get("payload"), expected_payload
                ):
                    errors.append(_diagnostic("DIVISION_FACT_MISMATCH", fixture_id, str(tx_id), "payload differs from recomputed division"))
        if kind in {"reserve", "division", "settlement"} or stage == "fund_distributable":
            captain_out = sum(posting.get("delta", 0) for posting in postings if isinstance(posting, dict) and posting.get("account_id") == "captain.personal_share" and _is_int(posting.get("delta")) and posting.get("delta") < 0)
            if captain_out < 0:
                errors.append(_diagnostic("CAPTAIN_SHARE_REDISTRIBUTED", fixture_id, str(tx_id), f"delta={captain_out}"))
            unpaid = [
                obligation
                for obligation in staged_obligations.values()
                if obligation.get("mandatory")
                and obligation.get("maturity") == "matured"
                and _is_int(obligation.get("remaining_amount"))
                and obligation.get("remaining_amount", 0) > 0
            ]
            if unpaid:
                errors.append(_diagnostic("MANDATORY_OBLIGATION_UNPAID", fixture_id, str(tx_id), f"obligation={sorted(item['id'] for item in unpaid)[0]}"))

        staged_in_flight = _validate_clearing_values(
            transaction.get("expected_in_flight_clearing", in_flight),
            errors,
            fixture_id,
            str(tx_id),
            f"$.transactions[{index}].expected_in_flight_clearing",
        )
        errors.extend(_account_state_errors(staged_accounts, staged_lots, staged_obligations, staged_in_flight, rules, fixture_id, str(tx_id)))
        capacity = _live_capacity(staged_lots, rules)
        if capacity > MAX_I64:
            errors.append(_diagnostic("INTEGER_OVERFLOW", fixture_id, str(tx_id), f"capacity={capacity}"))
        if capacity > capacity_limit:
            errors.append(_diagnostic("CAPACITY_EXCEEDED", fixture_id, str(tx_id), f"used={capacity} limit={capacity_limit}"))
        else:
            accounts = staged_accounts
            lots = staged_lots
            obligations = staged_obligations
            consumed_ids = staged_consumed
            in_flight = copy.deepcopy(staged_in_flight)

    expected_accounts = closing.get("accounts", {})
    if isinstance(expected_accounts, dict):
        for account_id, balance in expected_accounts.items():
            if not _is_int(balance) or not MIN_I64 <= balance <= MAX_I64:
                errors.append(
                    _diagnostic(
                        "CLOSING_ACCOUNT_BALANCE_INVALID",
                        fixture_id,
                        "closing",
                        f"account={account_id}",
                    )
                )
        normalized_expected = {account_id: 0 for account_id in rules.get("accounts", {})}
        normalized_expected.update(expected_accounts)
        if not _structurally_equal(accounts, normalized_expected):
            errors.append(_diagnostic("CLOSING_ACCOUNTS_MISMATCH", fixture_id, "closing", f"computed={accounts} expected={normalized_expected}"))
    else:
        errors.append(_diagnostic("CLOSING_ACCOUNTS_INVALID", fixture_id, "closing", "expected object"))
    expected_lots = closing.get("asset_lots", [])
    if isinstance(expected_lots, list):
        for lot_index, lot in enumerate(expected_lots):
            _validate_lot(
                lot,
                rules,
                errors,
                fixture_id,
                "closing",
                f"$.expected_closing_state.asset_lots[{lot_index}]",
            )
        if not _structurally_equal(
            sorted(lots.values(), key=_stable_sort_key),
            sorted(
                expected_lots,
                key=_stable_sort_key,
            ),
        ):
            errors.append(_diagnostic("CLOSING_ASSETS_MISMATCH", fixture_id, "closing", "asset lots differ"))
    else:
        errors.append(
            _diagnostic("CLOSING_ASSETS_INVALID", fixture_id, "closing", "expected array")
        )
    expected_obligations = closing.get("obligations", [])
    if isinstance(expected_obligations, list):
        for obligation_index, obligation in enumerate(expected_obligations):
            _validate_obligation(
                obligation,
                rules,
                errors,
                fixture_id,
                "closing",
                f"$.expected_closing_state.obligations[{obligation_index}]",
            )
        if not _structurally_equal(
            sorted(obligations.values(), key=_stable_sort_key),
            sorted(
                expected_obligations,
                key=_stable_sort_key,
            ),
        ):
            errors.append(_diagnostic("CLOSING_OBLIGATIONS_MISMATCH", fixture_id, "closing", "obligations differ"))
    else:
        errors.append(
            _diagnostic(
                "CLOSING_OBLIGATIONS_INVALID", fixture_id, "closing", "expected array"
            )
        )
    closing_in_flight = _validate_clearing_values(
        closing.get("in_flight_clearing"),
        errors,
        fixture_id,
        "closing",
        "$.expected_closing_state.in_flight_clearing",
    )
    if not _structurally_equal(closing_in_flight, in_flight):
        errors.append(_diagnostic("CLOSING_CLEARING_MISMATCH", fixture_id, "closing", f"computed={in_flight}"))
    if not _is_int(closing.get("live_capacity_units")):
        errors.append(
            _diagnostic(
                "CLOSING_CAPACITY_INVALID",
                fixture_id,
                "closing",
                "live_capacity_units must be integer",
            )
        )
    elif closing.get("live_capacity_units") != _live_capacity(lots, rules):
        errors.append(_diagnostic("CLOSING_CAPACITY_MISMATCH", fixture_id, "closing", f"computed={_live_capacity(lots, rules)}"))
    for account_id, definition in rules.get("accounts", {}).items():
        if definition.get("class") == "clearing" and accounts.get(account_id, 0) != 0:
            errors.append(_diagnostic("CLEARING_NOT_ZERO", fixture_id, "closing", f"account={account_id} balance={accounts.get(account_id)}"))

    run_loss = fixture.get("run_loss")
    loss_reason = fixture.get("loss_reason")
    if not isinstance(run_loss, bool):
        errors.append(_diagnostic("LOSS_SCHEMA_INVALID", fixture_id, "closing", "run_loss must be boolean"))
    elif run_loss != (loss_reason is not None):
        errors.append(_diagnostic("LOSS_SCHEMA_INVALID", fixture_id, "closing", "reason nullability differs from run_loss"))
    if loss_reason is not None and (
        not isinstance(loss_reason, str)
        or loss_reason not in set(rules.get("loss_reasons", []))
    ):
        errors.append(_diagnostic("LOSS_REASON_INVALID", fixture_id, "closing", f"reason={loss_reason}"))
    errors.extend(_source_provenance_errors(fixture, fixture_id))
    errors.extend(_locked_fixture_errors(fixture, fixture_id))
    return sorted(set(errors))


POLITICS_RULE_KEYS = {
    "rules_version", "integer_bounds", "watch_bounds", "fact_instance_schema",
    "observation_receipt_schema", "belief_schema", "relationship_schema",
    "legitimacy_schema", "promise_schema", "grievance_schema", "intent_schema",
    "pending_politics_schema", "challenge_schema", "electorate_schema",
    "appraisal_rules", "contribution_schema", "score_thresholds", "margin_rule",
    "ballot_rule", "forecast_rule", "resolution_rule", "combat_deferral_rule",
    "explanation_schema", "loss_rule", "local_fact_definitions", "normalization_rules",
}

POLITICS_COMMON_KEYS = {
    "schema_version", "rules_version", "id", "purpose", "fact_instances",
    "observation_receipts", "beliefs", "relationships", "legitimacy", "promises",
    "grievances", "intents", "pending_politics", "challenge", "explanation",
    "run_loss", "loss_reason",
}

POLITICS_GOLDEN_KEYS = {
    "content_version", "initial_state", "accepted_input", "ordered_events",
    "appraisal_outputs", "grievance_candidate", "cohort_influence",
    "pending_outcome", "expected_end_state", "emitted_fact_ids", "emitted_facts",
}

POLITICS_STATE_FIELDS = (
    "fact_instances", "observation_receipts", "beliefs", "relationships",
    "legitimacy", "promises", "grievances", "intents", "pending_politics",
    "challenge", "electorate", "contributions", "margins", "ballots",
    "forecast", "resolution", "run_loss", "loss_reason",
)

LOCKED_GRIEVANCE_OUTCOMES = {
    "prototype.politics.grievance.001_injury_compensation_resolved": (2, "resolved", None, [2], ["forming", "presented", "resolved"]),
    "prototype.politics.grievance.002_broken_promise_escalates": (3, "petition_pending", "crew_politics_petition", [2, 3], ["forming", "petition_pending"]),
    "prototype.politics.grievance.003_retreat_shared_petition": (3, "petition_pending", "crew_politics_petition", [2, 3], ["forming", "petition_pending"]),
    "prototype.politics.grievance.004_articles_violation_challenge": (4, "escalated", "captaincy_challenge", [3, 4], ["forming", "presented", "escalated"]),
    "prototype.politics.grievance.005_rumor_without_evidence_rejected": (None, None, None, [], []),
}

EXPECTED_LOCKED_VOTE_BASES = {
    "prototype.politics.vote.001_clear_captain_victory": {"crew.mercer": 4, "crew.baptiste": 3, "cohort.deckhands": 3, "crew.shaw": -3},
    "prototype.politics.vote.002_clear_deposition": {"crew.mercer": -4, "crew.baptiste": -3, "cohort.deckhands": -3, "crew.shaw": -5},
    "prototype.politics.vote.003_marginal_seeded_vote": {"crew.mercer": 2, "crew.shaw": 0, "cohort.deckhands": -1, "cohort.specialists": 2},
    "prototype.politics.vote.004_articles_coalition_vote": {"crew.mercer": -4, "crew.rooke": -3, "cohort.deckhands": -3, "crew.baptiste": -1, "cohort.gunners": 3, "cohort.specialists": 3},
    "prototype.politics.vote.005_combat_deferred_vote": {},
}

LOCKED_VOTE_RESULTS = {
    "prototype.politics.vote.001_clear_captain_victory": (12, 1, "captain", {"captain_min": 12, "captain_max": 12, "challenger_min": 1, "challenger_max": 1}, []),
    "prototype.politics.vote.002_clear_deposition": (0, 13, "challenger", {"captain_min": 0, "captain_max": 0, "challenger_min": 13, "challenger_max": 13}, []),
    "prototype.politics.vote.003_marginal_seeded_vote": (5, 4, "captain", {"captain_min": 0, "captain_max": 9, "challenger_min": 0, "challenger_max": 9}, [-1, 1, 0, -1]),
    "prototype.politics.vote.004_articles_coalition_vote": (11, 11, "captain", {"captain_min": 11, "captain_max": 12, "challenger_min": 10, "challenger_max": 11}, [-1]),
    "prototype.politics.vote.005_combat_deferred_vote": (None, None, None, None, []),
}

LOCKED_GRIEVANCE_FILENAMES = {
    "001_injury_compensation_resolved.json": "prototype.politics.grievance.001_injury_compensation_resolved",
    "002_broken_promise_escalates.json": "prototype.politics.grievance.002_broken_promise_escalates",
    "003_retreat_shared_petition.json": "prototype.politics.grievance.003_retreat_shared_petition",
    "004_articles_violation_challenge.json": "prototype.politics.grievance.004_articles_violation_challenge",
    "005_rumor_without_evidence_rejected.json": "prototype.politics.grievance.005_rumor_without_evidence_rejected",
}

LOCKED_VOTE_FILENAMES = {
    "001_clear_captain_victory.json": "prototype.politics.vote.001_clear_captain_victory",
    "002_clear_deposition.json": "prototype.politics.vote.002_clear_deposition",
    "003_marginal_seeded_vote.json": "prototype.politics.vote.003_marginal_seeded_vote",
    "004_articles_coalition_vote.json": "prototype.politics.vote.004_articles_coalition_vote",
    "005_combat_deferred_vote.json": "prototype.politics.vote.005_combat_deferred_vote",
}

LOCKED_GOLDEN_EVENTS = {
    "prototype.politics.grievance.001_injury_compensation_resolved": [("g001.event.1", 1, 4, "GrievanceFormed"), ("g001.event.2", 2, 4, "GrievancePresented"), ("g001.event.3", 3, 4, "GrievanceResolved")],
    "prototype.politics.grievance.002_broken_promise_escalates": [("g002.event.1", 1, 6, "PromiseBreached"), ("g002.event.2", 2, 6, "GrievanceSeverityRaised"), ("g002.event.3", 3, 6, "PetitionScheduled")],
    "prototype.politics.grievance.003_retreat_shared_petition": [("g003.event.1", 1, 4, "ReceiptDelivered"), ("g003.event.2", 2, 4, "SharedGrievanceFormed"), ("g003.event.3", 3, 4, "PetitionScheduled")],
    "prototype.politics.grievance.004_articles_violation_challenge": [("g004.event.1", 1, 4, "GrievanceFormed"), ("g004.event.2", 2, 4, "GrievancePresented"), ("g004.event.3", 3, 5, "GrievanceEscalated"), ("g004.event.4", 4, 5, "ChallengeScheduled")],
    "prototype.politics.grievance.005_rumor_without_evidence_rejected": [("g005.event.1", 1, 5, "RumorReceiptDelivered"), ("g005.event.2", 2, 5, "BeliefUpdated"), ("g005.event.3", 3, 5, "GrievanceCandidateRejected")],
    "prototype.politics.vote.001_clear_captain_victory": [("v001.event.1", 1, 6, "ElectorateLocked"), ("v001.event.2", 2, 6, "BallotsResolved"), ("v001.event.3", 3, 6, "CaptainRetained")],
    "prototype.politics.vote.002_clear_deposition": [("v002.event.1", 1, 6, "ElectorateLocked"), ("v002.event.2", 2, 6, "BallotsResolved"), ("v002.event.3", 3, 6, "CaptainDeposed")],
    "prototype.politics.vote.003_marginal_seeded_vote": [("v003.event.1", 1, 6, "ElectorateLocked"), ("v003.event.2", 2, 6, "MarginsConsumed"), ("v003.event.3", 3, 6, "CaptainRetained")],
    "prototype.politics.vote.004_articles_coalition_vote": [("v004.event.1", 1, 6, "ElectorateLocked"), ("v004.event.2", 2, 6, "MarginConsumed"), ("v004.event.3", 3, 6, "TieRetainsCaptain")],
    "prototype.politics.vote.005_combat_deferred_vote": [("v005.event.1", 1, 5, "CombatDangerChecked"), ("v005.event.2", 2, 5, "ChallengeDeferred"), ("v005.event.3", 3, 5, "ResumeScheduled")],
}

LOCKED_ACCEPTED_INPUTS = {
    "prototype.politics.grievance.001_injury_compensation_resolved": {"kind": "economy_fact_delivery", "watch": 4, "accepted": True},
    "prototype.politics.grievance.002_broken_promise_escalates": {"kind": "promise_deadline_tick", "watch": 6, "accepted": True},
    "prototype.politics.grievance.003_retreat_shared_petition": {"kind": "combat_occurrence_delivery", "watch": 4, "accepted": True},
    "prototype.politics.grievance.004_articles_violation_challenge": {"kind": "article_violation_evidence", "watch": 5, "accepted": True},
    "prototype.politics.grievance.005_rumor_without_evidence_rejected": {"kind": "rumor_delivery", "watch": 5, "accepted": True},
    "prototype.politics.vote.001_clear_captain_victory": {"kind": "resolve_formal_vote", "watch": 6, "accepted": True},
    "prototype.politics.vote.002_clear_deposition": {"kind": "resolve_formal_vote", "watch": 6, "accepted": True},
    "prototype.politics.vote.003_marginal_seeded_vote": {"kind": "resolve_formal_vote", "watch": 6, "accepted": True},
    "prototype.politics.vote.004_articles_coalition_vote": {"kind": "resolve_formal_vote", "watch": 6, "accepted": True},
    "prototype.politics.vote.005_combat_deferred_vote": {"kind": "resolve_formal_vote", "watch": 5, "accepted": True},
}

POLITICS_VOTE_KEYS = {
    "electorate", "contributions", "margins", "ballots", "forecast", "resolution",
}

POLITICS_RULES_V1_SHA256 = "e1a3197f186a8df562bf8d46ef4fbcba47ea64ad05b6a083e5da228594ff5a5d"

ECONOMY_NORMALIZATION_FIELDS = {
    "id", "semantic_fact_id", "source_system", "source_event_id",
    "source_sequence", "watch", "actor_id", "subject_id", "severity",
    "interpretation", "visibility_rule", "witness_ids", "causation_id",
}

ECONOMY_NORMALIZATION_RULE_KEYS = {
    "id", "normalization_version", "source_collection", "source_fixture",
    "source_fixture_id", "source_fact_instance_id", "source_event_type",
    "source_event_predicate", "field_rules", "authoritative_input",
}

REQUIRED_ECONOMY_NORMALIZATIONS = {
    "prototype.economy.fact.001.source",
    "prototype.economy.fact.001.division",
    "prototype.economy.fact.004.injury_claim",
    "prototype.economy.fact.004.compensation_paid",
}


def _pdiag(code: str, fixture_id: str, item_id: str, detail: str) -> str:
    return _diagnostic(code, fixture_id, item_id, detail)


def _closed_array_field_errors(
    value: Mapping[str, Any],
    fields: Iterable[str],
    errors: List[str],
    fixture_id: str,
    item_id: str,
) -> None:
    for field in fields:
        if not isinstance(value.get(field), list):
            errors.append(_pdiag("ARRAY_FIELD_INVALID", fixture_id, item_id, f"field={field} expected=array"))


def verify_politics_rules(path: Path) -> List[str]:
    rules, errors = _load_json(path)
    if errors:
        return errors
    if not isinstance(rules, dict):
        return [f"[POLITICS_RULES_INVALID] path={path} expected=object"]
    actual = set(rules)
    for key in sorted(POLITICS_RULE_KEYS - actual):
        errors.append(f"[POLITICS_RULE_KEY_MISSING] path=$.{key}")
    for key in sorted(actual - POLITICS_RULE_KEYS):
        errors.append(f"[POLITICS_RULE_KEY_UNKNOWN] path=$.{key}")
    canonical = json.dumps(rules, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if hashlib.sha256(canonical).hexdigest() != POLITICS_RULES_V1_SHA256:
        errors.append("[POLITICS_RULES_V1_MISMATCH] fixture=<rules> transaction=rules version-1 rules are not the locked contract")
    locked = [
        (rules.get("rules_version") == 1, "rules_version"),
        (rules.get("score_thresholds") == {"definite_captain_minimum": 3, "definite_challenger_maximum": -3, "marginal_minimum": -2, "marginal_maximum": 2}, "score_thresholds"),
        (isinstance(rules.get("margin_rule"), dict) and rules["margin_rule"].get("minimum") == -1 and rules["margin_rule"].get("maximum") == 1, "margin_rule"),
        (isinstance(rules.get("ballot_rule"), dict) and rules["ballot_rule"].get("marginal_captain_minimum") == 1 and rules["ballot_rule"].get("abstention") is False, "ballot_rule"),
        (isinstance(rules.get("resolution_rule"), dict) and rules["resolution_rule"].get("majority") == "strict_challenger" and rules["resolution_rule"].get("tie") == "captain_retained", "resolution_rule"),
        (rules.get("relationship_schema", {}).get("bounds") == {"minimum": -5, "maximum": 5}, "relationship_schema.bounds"),
        (rules.get("relationship_schema", {}).get("debt_positive_means") == "captain_owes_member" and rules.get("relationship_schema", {}).get("debt_negative_means") == "member_owes_captain", "relationship_schema.debt_direction"),
        (rules.get("belief_schema", {}).get("confidence") == {"minimum": 0, "maximum": 100}, "belief_schema.confidence"),
        (rules.get("legitimacy_schema", {}).get("bounds") == {"minimum": -5, "maximum": 5}, "legitimacy_schema.bounds"),
        (rules.get("contribution_schema", {}).get("bounds") == {"minimum": -5, "maximum": 5}, "contribution_schema.bounds"),
        (rules.get("electorate_schema", {}).get("member_weight") == {"minimum": 1, "maximum": 64} and rules.get("electorate_schema", {}).get("total_weight") == {"minimum": 1, "maximum": 256}, "electorate_schema.weight_bounds"),
        (rules.get("ballot_rule", {}).get("base_accumulator") == "signed_64_reject_overflow_then_clamp" and rules.get("ballot_rule", {}).get("base_score") == {"minimum": -20, "maximum": 20} and rules.get("ballot_rule", {}).get("weight") == {"minimum": 1, "maximum": 64}, "ballot_rule.numeric_bounds"),
        (rules.get("belief_schema", {}).get("rumor_update_rule") == {"id": "belief.rumor.fidelity", "formula": "bounded_fidelity", "minimum": 0, "maximum": 100}, "belief_schema.rumor_update_rule"),
        (next((rule for rule in rules.get("appraisal_rules", []) if isinstance(rule, dict) and rule.get("id") == "appraisal.relationship_trust"), None) == {"id": "appraisal.relationship_trust", "priority": 30, "source_layer": "relationship", "predicate": "captain_target", "voter_predicate": "relationship_source", "value_formula": "trust", "visibility": "crew_private", "repeat_stack_key": "rule_source_ballot", "clamp": {"minimum": -5, "maximum": 5}}, "appraisal.relationship_trust"),
    ]
    for valid, name in locked:
        if not valid:
            errors.append(f"[POLITICS_RULE_LOCK_INVALID] path=$.{name}")
    rule_ids = [rule.get("id") for rule in rules.get("appraisal_rules", []) if isinstance(rule, dict)]
    if len(rule_ids) != len(set(rule_ids)) or not rule_ids:
        errors.append("[APPRAISAL_RULES_INVALID] path=$.appraisal_rules")
    for index, rule in enumerate(rules.get("appraisal_rules", [])):
        if not isinstance(rule, dict):
            continue
        value = rule.get("value")
        clamp = rule.get("clamp")
        if (
            clamp != {"minimum": -5, "maximum": 5}
            or value is not None and (not _is_int(value) or not -5 <= value <= 5)
        ):
            errors.append(f"[APPRAISAL_RULE_BOUNDS_INVALID] path=$.appraisal_rules[{index}]")
    normalization = rules.get("normalization_rules")
    if not isinstance(normalization, list) or not any(
        isinstance(rule, dict)
        and rule.get("source_fixture") == "prototypes/combat/fixtures/002_player_escape.json"
        and rule.get("source_event_type") == "OutcomeSelected"
        and rule.get("source_event_predicate") == {"outcome": "player_escape"}
        and isinstance(rule.get("derived_fact"), dict)
        and rule["derived_fact"].get("semantic_fact_id") == "AftermathRetreatRecorded"
        for rule in normalization
    ):
        errors.append("[NORMALIZATION_RULE_INVALID] path=$.normalization_rules")
    economy_ids: Set[str] = set()
    for index, rule in enumerate(normalization if isinstance(normalization, list) else []):
        if not isinstance(rule, dict) or rule.get("source_collection") != "economy_emitted_facts":
            continue
        field_rules = rule.get("field_rules")
        source_fact_id = rule.get("source_fact_instance_id")
        structurally_valid = (
            set(rule) == ECONOMY_NORMALIZATION_RULE_KEYS
            and rule.get("normalization_version") == 1
            and rule.get("authoritative_input") == "economy_emitted_fact"
            and isinstance(source_fact_id, str)
            and isinstance(rule.get("source_event_predicate"), dict)
            and isinstance(field_rules, dict)
            and set(field_rules) == ECONOMY_NORMALIZATION_FIELDS
            and all(
                isinstance(spec, dict)
                and set(spec) in ({"source"}, {"constant"}, {"source", "map"})
                for spec in field_rules.values()
            )
            and field_rules.get("actor_id") == {"constant": "captain.player"}
            and field_rules.get("watch") == {"constant": 4}
            and field_rules.get("source_system") == {"constant": "economy"}
            and field_rules.get("id") == {"source": "fact_instance_id"}
            and field_rules.get("semantic_fact_id") == {"source": "fact_id"}
            and field_rules.get("source_event_id") == {"source": "fact_instance_id"}
            and field_rules.get("source_sequence") == {"source": "transaction_sequence"}
            and field_rules.get("causation_id") == {"source": "source_transaction_id"}
        )
        if not structurally_valid or source_fact_id in economy_ids:
            errors.append(f"[NORMALIZATION_RULE_INVALID] path=$.normalization_rules[{index}]")
        if isinstance(source_fact_id, str):
            economy_ids.add(source_fact_id)
    if economy_ids != REQUIRED_ECONOMY_NORMALIZATIONS:
        errors.append("[NORMALIZATION_RULE_INVALID] path=$.normalization_rules economy coverage differs from locked consumed occurrences")
    return sorted(set(errors))


def _economy_normalization_value(
    spec: Mapping[str, Any], event: Mapping[str, Any]
) -> Any:
    if "constant" in spec:
        return copy.deepcopy(spec["constant"])
    source_name = spec.get("source")
    payload = event.get("payload") if isinstance(event.get("payload"), dict) else {}
    source_values = {
        "fact_instance_id": event.get("fact_instance_id"),
        "fact_id": event.get("fact_id"),
        "transaction_sequence": event.get("seq"),
        "visible": event.get("visible"),
        "source_transaction_id": event.get("source_transaction_id"),
        "payload.claimant_id": payload.get("claimant_id"),
    }
    value = source_values.get(source_name)
    mapping = spec.get("map")
    if isinstance(mapping, dict):
        key = "true" if value is True else "false" if value is False else str(value)
        return copy.deepcopy(mapping.get(key))
    return copy.deepcopy(value)


def build_politics_source_catalog(
    root: Path, rules: Mapping[str, Any]
) -> Tuple[Dict[str, Mapping[str, Any]], List[str]]:
    """Derive trusted normalized occurrences from ordered repository sources."""
    catalog: Dict[str, Mapping[str, Any]] = {}
    errors: List[str] = []
    for rule in rules.get("normalization_rules", []):
        if not isinstance(rule, dict):
            errors.append("[NORMALIZATION_RULE_INVALID] fixture=<catalog> transaction=rule expected object")
            continue
        if rule.get("source_collection") == "economy_emitted_facts":
            field_rules = rule.get("field_rules")
            if (
                not isinstance(field_rules, dict)
                or set(field_rules) != ECONOMY_NORMALIZATION_FIELDS
                or any(not isinstance(spec, Mapping) for spec in field_rules.values())
            ):
                errors.append(
                    f"[NORMALIZATION_RULE_INVALID] fixture=<catalog> transaction={rule.get('id')} field rules must be closed mappings"
                )
                continue
        source_path = root / str(rule.get("source_fixture", ""))
        source, load_errors = _load_json(source_path)
        errors.extend(load_errors)
        if not isinstance(source, dict):
            continue
        if source.get("id") != rule.get("source_fixture_id"):
            errors.append(f"[NORMALIZATION_SOURCE_MISMATCH] fixture={source_path} transaction=fixture source fixture ID differs")
            continue
        matches: List[Mapping[str, Any]] = []
        collection = rule.get("source_collection")
        if collection == "combat_ordered_events":
            for turn in source.get("turns", []) if isinstance(source.get("turns"), list) else []:
                for event in turn.get("expected_events", []) if isinstance(turn, dict) and isinstance(turn.get("expected_events"), list) else []:
                    if not isinstance(event, dict) or event.get("type") != rule.get("source_event_type"):
                        continue
                    data = event.get("data")
                    predicate = rule.get("source_event_predicate")
                    if isinstance(data, dict) and isinstance(predicate, dict) and all(data.get(key) == value for key, value in predicate.items()):
                        matches.append(event)
        elif collection == "economy_emitted_facts":
            transaction_order = {
                transaction.get("id"): index
                for index, transaction in enumerate(source.get("transactions", []), start=1)
                if isinstance(transaction, dict)
            }
            for event in source.get("facts", []) if isinstance(source.get("facts"), list) else []:
                payload = event.get("payload") if isinstance(event, dict) else None
                predicate = rule.get("source_event_predicate")
                if (
                    isinstance(event, dict)
                    and event.get("fact_instance_id") == rule.get("source_fact_instance_id")
                    and event.get("fact_id") == rule.get("source_event_type")
                    and isinstance(payload, dict)
                    and isinstance(predicate, dict)
                    and all(payload.get(key) == value for key, value in predicate.items())
                ):
                    normalized_event = copy.deepcopy(event)
                    normalized_event["seq"] = transaction_order.get(event.get("source_transaction_id"))
                    matches.append(normalized_event)
        else:
            errors.append(f"[NORMALIZATION_RULE_INVALID] fixture={source_path} transaction={rule.get('id')} unknown source collection")
            continue
        if collection == "economy_emitted_facts":
            field_rules = rule.get("field_rules")
            derived = {
                field: _economy_normalization_value(spec, matches[0])
                for field, spec in field_rules.items()
            } if len(matches) == 1 and isinstance(field_rules, dict) else None
        else:
            derived = rule.get("derived_fact")
        if len(matches) != 1 or not isinstance(derived, dict):
            errors.append(f"[NORMALIZATION_SOURCE_MISMATCH] fixture={source_path} transaction={rule.get('id')} expected exactly one ordered occurrence")
            continue
        event = matches[0]
        if collection == "combat_ordered_events":
            expected_event_id = f"{source.get('id')}.event.{event.get('seq')}"
            expected_causation_id = expected_event_id
        else:
            expected_event_id = event.get("fact_instance_id")
            expected_causation_id = event.get("source_transaction_id")
        if (
            set(derived) != ECONOMY_NORMALIZATION_FIELDS
            or derived.get("source_sequence") != event.get("seq")
            or derived.get("source_event_id") != expected_event_id
            or derived.get("causation_id") != expected_causation_id
        ):
            errors.append(f"[NORMALIZATION_SOURCE_MISMATCH] fixture={source_path} transaction={rule.get('id')} derived provenance differs from ordered occurrence")
            continue
        fact_id = derived.get("id")
        if not isinstance(fact_id, str) or fact_id in catalog:
            errors.append(f"[NORMALIZATION_FACT_ID_INVALID] fixture={source_path} transaction={rule.get('id')} duplicate or invalid fact ID")
            continue
        catalog[fact_id] = copy.deepcopy(derived)
    # Economy facts become political authority only through a closed normalization
    # rule.  Repository politics fixtures declare the consumed set; an omitted rule
    # is therefore a deterministic catalog error instead of an invitation to invent
    # Watch, actor, severity, subject, or prose defaults in the validator.
    consumed_economy_ids: Set[str] = set()
    politics_root = root / "prototypes" / "politics"
    for fixture_path in sorted(politics_root.glob("*-fixtures/*.json")):
        fixture, load_errors = _load_json(fixture_path)
        errors.extend(load_errors)
        if not isinstance(fixture, dict):
            continue
        consumed_economy_ids.update(
            fact.get("id")
            for fact in fixture.get("fact_instances", [])
            if isinstance(fact, dict)
            and fact.get("source_system") == "economy"
            and isinstance(fact.get("id"), str)
        )
    for fact_id in sorted(consumed_economy_ids - set(catalog)):
        errors.append(
            f"[ECONOMY_NORMALIZATION_MISSING] fixture=<catalog> transaction={fact_id} consumed economy occurrence has no matching rule"
        )

    # Ordered combat FactEmitted occurrences are also admissible catalog sources.
    combat_directory = root / "prototypes" / "combat" / "fixtures"
    for source_path in sorted(combat_directory.glob("*.json")):
        source, load_errors = _load_json(source_path)
        errors.extend(load_errors)
        if not isinstance(source, dict):
            continue
        for turn in source.get("turns", []) if isinstance(source.get("turns"), list) else []:
            if not isinstance(turn, dict):
                continue
            for event in turn.get("expected_events", []) if isinstance(turn.get("expected_events"), list) else []:
                if not isinstance(event, dict) or event.get("type") != "FactEmitted":
                    continue
                data = event.get("data") if isinstance(event.get("data"), dict) else {}
                occurrence_id = event.get("instance_id") or data.get("fact_instance_id") or f"{source.get('id')}.fact.{event.get('seq')}"
                if not isinstance(occurrence_id, str) or occurrence_id in catalog:
                    errors.append(f"[NORMALIZATION_FACT_ID_INVALID] fixture={source_path} transaction={event.get('seq')} duplicate or invalid fact ID")
                    continue
                catalog[occurrence_id] = {
                    "id": occurrence_id,
                    "semantic_fact_id": data.get("fact_id"),
                    "source_system": "combat",
                    "source_event_id": f"{source.get('id')}.event.{event.get('seq')}",
                    "source_sequence": event.get("seq"),
                    "watch": turn.get("turn", 0),
                    "actor_id": data.get("actor"),
                    "subject_id": data.get("subject"),
                    "severity": data.get("severity"),
                    "interpretation": str(data.get("interpretation")),
                    "visibility_rule": "public",
                    "witness_ids": [],
                    "causation_id": f"{source.get('id')}.event.{event.get('seq')}",
                }
    return catalog, sorted(set(errors))


def _catalog_by_id(source_catalog: Any) -> Dict[str, Mapping[str, Any]]:
    if isinstance(source_catalog, Mapping):
        return {
            key: value for key, value in source_catalog.items()
            if isinstance(key, str) and isinstance(value, Mapping)
        }
    if isinstance(source_catalog, Sequence) and not isinstance(source_catalog, (str, bytes)):
        return {
            item.get("id"): item for item in source_catalog
            if isinstance(item, Mapping) and isinstance(item.get("id"), str)
        }
    return {}


def _transition_errors(
    history: Any,
    allowed: Set[str],
    fixture_id: str,
    item_id: str,
    code: str,
    initial_state: str,
) -> List[str]:
    errors: List[str] = []
    if not isinstance(history, list) or not history:
        return [_pdiag(code, fixture_id, item_id, "history must be nonempty array")]
    previous_to: Optional[str] = None
    previous_watch: Optional[int] = None
    for index, entry in enumerate(history):
        if not isinstance(entry, dict):
            errors.append(_pdiag(code, fixture_id, item_id, f"history[{index}] expected object"))
            continue
        source, target, watch = entry.get("from"), entry.get("to"), entry.get("watch")
        if index == 0:
            if source is not None or target != initial_state:
                errors.append(_pdiag(code, fixture_id, item_id, f"initial transition must be null>{initial_state}"))
        else:
            if source != previous_to or f"{source}>{target}" not in allowed:
                errors.append(_pdiag(code, fixture_id, item_id, f"illegal transition {source}>{target}"))
        if not _is_int(watch) or watch < 0 or (previous_watch is not None and watch < previous_watch):
            errors.append(_pdiag(code, fixture_id, item_id, "history Watch must be monotonic nonnegative integer"))
        previous_to = target if isinstance(target, str) else None
        previous_watch = watch if _is_int(watch) else previous_watch
    return errors


def _canonical_politics_state(fixture: Mapping[str, Any]) -> Dict[str, Any]:
    defaults: Dict[str, Any] = {
        "fact_instances": [], "observation_receipts": [], "beliefs": [],
        "relationships": [], "legitimacy": {}, "promises": [], "grievances": [],
        "intents": [], "pending_politics": [], "challenge": None,
        "electorate": None, "contributions": [], "margins": [], "ballots": [],
        "forecast": None, "resolution": None, "run_loss": False, "loss_reason": None,
    }
    return {
        field: copy.deepcopy(fixture.get(field, defaults[field]))
        for field in POLITICS_STATE_FIELDS
    }


def _expected_initial_politics_state(fixture: Mapping[str, Any], fixture_id: str) -> Dict[str, Any]:
    initial = _canonical_politics_state(fixture)
    golden = fixture.get("golden") if isinstance(fixture.get("golden"), dict) else {}
    emitted_ids = set(golden.get("emitted_fact_ids", [])) if isinstance(golden.get("emitted_fact_ids"), list) else set()
    initial["fact_instances"] = [
        fact for fact in initial["fact_instances"]
        if isinstance(fact, dict) and fact.get("id") not in emitted_ids
    ]
    if fixture_id.startswith("prototype.politics.vote."):
        challenge = initial.get("challenge")
        if isinstance(challenge, dict):
            challenge["stage"] = "active"
            challenge["combat_danger"] = False
            challenge["history"] = [
                event for event in challenge.get("history", [])
                if isinstance(event, dict) and event.get("to") in {"warning", "organizing", "challenge_pending", "active"}
            ]
        initial.update({
            "electorate": None, "contributions": [], "margins": [], "ballots": [],
            "forecast": None, "resolution": None, "run_loss": False, "loss_reason": None,
        })
        if fixture_id.endswith("005_combat_deferred_vote"):
            initial["pending_politics"] = []
        return initial

    if fixture_id.endswith("001_injury_compensation_resolved"):
        initial["observation_receipts"] = [
            receipt for receipt in initial["observation_receipts"]
            if isinstance(receipt, dict) and receipt.get("id") == "receipt.g001.claim.mercer"
        ]
        grievance = initial["grievances"][0]
        grievance["evidence_receipt_ids"] = ["receipt.g001.claim.mercer"]
        grievance["stage"] = "forming"
        grievance["history"] = grievance["history"][:1]
    elif fixture_id.endswith("002_broken_promise_escalates"):
        initial["observation_receipts"] = [
            receipt for receipt in initial["observation_receipts"]
            if isinstance(receipt, dict) and receipt.get("id") == "receipt.g002.promise.mercer"
        ]
        promise = initial["promises"][0]
        promise["stage"] = "active"
        promise["breach_fact_instance_id"] = None
        promise["history"] = promise["history"][:2]
        grievance = initial["grievances"][0]
        grievance.update({
            "severity": 2,
            "stage": "forming",
            "evidence_receipt_ids": ["receipt.g002.promise.mercer"],
            "history": grievance["history"][:1],
        })
        initial["pending_politics"] = []
    elif fixture_id.endswith("003_retreat_shared_petition"):
        initial["observation_receipts"] = [
            receipt for receipt in initial["observation_receipts"]
            if isinstance(receipt, dict) and receipt.get("id") == "receipt.g003.retreat.anne"
        ]
        initial["grievances"] = []
        initial["intents"] = []
        initial["pending_politics"] = []
    elif fixture_id.endswith("004_articles_violation_challenge"):
        grievance = initial["grievances"][0]
        grievance["severity"] = 3
        grievance["stage"] = "forming"
        grievance["history"] = grievance["history"][:1]
        initial["intents"] = []
        initial["pending_politics"] = []
    elif fixture_id.endswith("005_rumor_without_evidence_rejected"):
        initial["observation_receipts"] = []
        belief = initial["beliefs"][0]
        belief.update({
            "confidence": 0,
            "stance": "uncertain",
            "supporting_receipt_ids": [],
            "audit": {"before_confidence": 0, "after_confidence": 0},
        })
    return initial


def _electorate_from_accepted_input(
    fixture: Mapping[str, Any], accepted: Mapping[str, Any]
) -> Optional[Dict[str, Any]]:
    roster = accepted.get("pre_lock_roster")
    challenge = fixture.get("challenge")
    if not isinstance(roster, dict) or not isinstance(challenge, dict):
        return None
    if set(roster) != {
        "article_terms_snapshot_id", "named_voters", "cohorts",
        "excluded_members", "membership_order",
    }:
        return None
    named = roster.get("named_voters")
    cohorts = roster.get("cohorts")
    excluded = roster.get("excluded_members")
    order = roster.get("membership_order")
    if not all(isinstance(value, list) for value in (named, cohorts, excluded, order)):
        return None
    members = [*named]
    for cohort in cohorts:
        if not isinstance(cohort, dict) or not isinstance(cohort.get("members"), list):
            return None
        members.extend(cohort["members"])
    eligible_ids = [
        member.get("id") for member in members
        if isinstance(member, dict)
        and member.get("status") == "active"
        and member.get("article_eligible") is True
        and _is_int(member.get("weight"))
    ]
    if len(eligible_ids) != len(members) or set(order) != set(eligible_ids) or len(order) != len(eligible_ids):
        return None
    suffix = challenge.get("id", "").removeprefix("challenge.")
    return {
        "id": f"electorate.{suffix}",
        "article_terms_snapshot_id": roster.get("article_terms_snapshot_id"),
        "named_voters": copy.deepcopy(named),
        "cohorts": copy.deepcopy(cohorts),
        "excluded_members": copy.deepcopy(excluded),
        "eligible_weight": sum(member["weight"] for member in members),
        "membership_proof": copy.deepcopy(order),
    }


def _margins_from_accepted_input(accepted: Mapping[str, Any]) -> Optional[List[Dict[str, Any]]]:
    stream = accepted.get("margin_stream")
    if stream is None:
        return []
    if not isinstance(stream, dict) or set(stream) != {"name", "cursor", "draws"}:
        return None
    name, cursor, draws = stream.get("name"), stream.get("cursor"), stream.get("draws")
    if not isinstance(name, str) or not _is_int(cursor) or not isinstance(draws, list):
        return None
    result: List[Dict[str, Any]] = []
    for order, draw in enumerate(draws):
        if not isinstance(draw, dict) or set(draw) != {"id", "ballot_id", "value"}:
            return None
        result.append({
            "id": draw.get("id"),
            "stream": name,
            "ballot_id": draw.get("ballot_id"),
            "value": draw.get("value"),
            "order": order,
            "before_cursor": cursor + order,
            "after_cursor": cursor + order + 1,
        })
    return result


def _golden_authority_errors(fixture: Mapping[str, Any], fixture_id: str) -> List[str]:
    errors: List[str] = []
    golden = fixture.get("golden")
    if not isinstance(golden, dict):
        return errors
    expected_events = LOCKED_GOLDEN_EVENTS.get(fixture_id)
    events = golden.get("ordered_events")
    authored_events = [
        (event.get("id"), event.get("seq"), event.get("watch"), event.get("type"))
        for event in events
        if isinstance(event, dict)
    ] if isinstance(events, list) else []
    if expected_events is not None and authored_events != expected_events:
        errors.append(_pdiag("ORDERED_EVENTS_INVALID", fixture_id, "golden", "event IDs, sequences, Watches, and types must match the accepted transition"))
    if fixture_id.startswith("prototype.politics.vote."):
        electorate = fixture.get("electorate")
        derived_cohort_influence = [
            member.get("id")
            for cohort in electorate.get("cohorts", [])
            for member in cohort.get("members", [])
            if isinstance(cohort, dict) and isinstance(member, dict)
        ] if isinstance(electorate, dict) else []
    else:
        grievances = fixture.get("grievances") if isinstance(fixture.get("grievances"), list) else []
        derived_cohort_influence = list(grievances[0].get("supporter_ids", [])) if grievances and isinstance(grievances[0], dict) else []
        if fixture_id.endswith("003_retreat_shared_petition") and grievances:
            derived_cohort_influence.insert(0, grievances[0].get("owner_id"))
    if golden.get("cohort_influence") != derived_cohort_influence:
        errors.append(_pdiag("COHORT_INFLUENCE_MISMATCH", fixture_id, "golden", "cohort influence differs from locked sources"))
    pending = fixture.get("pending_politics") if isinstance(fixture.get("pending_politics"), list) else []
    pending_result_by_kind = {
        "petition": "crew_politics_petition",
        "challenge": "captaincy_challenge",
        "challenge_resume": "next_eligible_boundary",
    }
    derived_pending_result = next(
        (pending_result_by_kind[item.get("kind")] for item in pending if isinstance(item, dict) and item.get("kind") in pending_result_by_kind),
        None,
    )
    derived_pending_outcome = {"result": derived_pending_result} if derived_pending_result is not None else None
    if golden.get("pending_outcome") != derived_pending_outcome:
        errors.append(_pdiag("PENDING_OUTCOME_MISMATCH", fixture_id, "golden", "pending outcome differs from recomputed transition"))
    accepted = golden.get("accepted_input")
    accepted_base = LOCKED_ACCEPTED_INPUTS.get(fixture_id)
    if (
        not isinstance(accepted, dict)
        or not isinstance(accepted_base, dict)
        or any(accepted.get(key) != value for key, value in accepted_base.items())
    ):
        errors.append(_pdiag("ACCEPTED_INPUT_INVALID", fixture_id, "golden", "accepted input kind, Watch, and acceptance differ"))
    elif isinstance(accepted, dict):
        expected_keys = set(accepted_base)
        if fixture_id.endswith("002_broken_promise_escalates"):
            expected_keys.update({"promise_id", "deadline_watch"})
        elif fixture_id.endswith("005_rumor_without_evidence_rejected"):
            expected_keys.update({"named_crew_ids", "rumor_receipt"})
        elif fixture_id.endswith("005_combat_deferred_vote"):
            expected_keys.update({"challenge_id", "immediate_combat_danger", "resume_boundary"})
        elif fixture_id in EXPECTED_LOCKED_VOTE_BASES:
            expected_keys.update({"challenge_id", "pre_lock_roster"})
            if fixture.get("margins"):
                expected_keys.add("margin_stream")
        if set(accepted) != expected_keys:
            errors.append(_pdiag("ACCEPTED_INPUT_INVALID", fixture_id, "golden", "accepted input payload must use exact closed fields"))

    if isinstance(accepted, dict) and fixture_id.endswith("002_broken_promise_escalates"):
        initial_promises = golden.get("initial_state", {}).get("promises", []) if isinstance(golden.get("initial_state"), dict) else []
        promise = initial_promises[0] if initial_promises and isinstance(initial_promises[0], dict) else {}
        if (
            accepted.get("promise_id") != promise.get("id")
            or accepted.get("deadline_watch") != promise.get("deadline_watch")
        ):
            errors.append(_pdiag("DEADLINE_INPUT_MISMATCH", fixture_id, "golden", "deadline tick must identify the active promise and deadline"))
    if isinstance(accepted, dict) and fixture_id.endswith("005_rumor_without_evidence_rejected"):
        receipts = fixture.get("observation_receipts")
        rumor = receipts[0] if isinstance(receipts, list) and len(receipts) == 1 else None
        named_crew_ids = accepted.get("named_crew_ids")
        if (
            not isinstance(rumor, dict)
            or accepted.get("rumor_receipt") != rumor
            or not isinstance(named_crew_ids, list)
            or rumor.get("source_id") not in named_crew_ids
            or rumor.get("source_id") == "captain.player"
        ):
            errors.append(_pdiag("RUMOR_INPUT_MISMATCH", fixture_id, "golden", "accepted rumor must bind the complete receipt and a named crew source"))
    if isinstance(accepted, dict) and fixture_id in EXPECTED_LOCKED_VOTE_BASES and not fixture_id.endswith("005_combat_deferred_vote"):
        derived_electorate = _electorate_from_accepted_input(fixture, accepted)
        challenge = fixture.get("challenge")
        if (
            not isinstance(challenge, dict)
            or accepted.get("challenge_id") != challenge.get("id")
            or derived_electorate is None
            or not _structurally_equal(derived_electorate, fixture.get("electorate"))
        ):
            errors.append(_pdiag("ELECTORATE_INPUT_MISMATCH", fixture_id, "golden", "locked electorate must derive from complete pre-lock roster input"))
        derived_margins = _margins_from_accepted_input(accepted)
        ballots = fixture.get("ballots") if isinstance(fixture.get("ballots"), list) else []
        marginal_ballot_ids = [
            ballot.get("id") for ballot in ballots
            if isinstance(ballot, dict) and ballot.get("classification") == "marginal"
        ]
        draw_ballot_ids = [margin.get("ballot_id") for margin in derived_margins] if isinstance(derived_margins, list) else None
        if (
            derived_margins is None
            or not _structurally_equal(derived_margins, fixture.get("margins"))
            or draw_ballot_ids != marginal_ballot_ids
        ):
            errors.append(_pdiag("MARGIN_INPUT_MISMATCH", fixture_id, "golden", "margins must derive from named stream draws in stable marginal-ballot order"))
    if isinstance(accepted, dict) and fixture_id.endswith("005_combat_deferred_vote"):
        resume = accepted.get("resume_boundary")
        expected_pending = [{
            "id": "pending.v005.resume",
            "source_id": fixture.get("challenge", {}).get("id") if isinstance(fixture.get("challenge"), dict) else None,
            "kind": "challenge_resume",
            "created_watch": accepted.get("watch"),
            "earliest_watch": resume.get("earliest_watch") if isinstance(resume, dict) else None,
            "priority": resume.get("priority") if isinstance(resume, dict) else None,
        }]
        if (
            accepted.get("immediate_combat_danger") is not True
            or accepted.get("challenge_id") != expected_pending[0]["source_id"]
            or not isinstance(resume, dict)
            or set(resume) != {"earliest_watch", "priority"}
            or fixture.get("challenge", {}).get("combat_danger") is not True
            or not _structurally_equal(expected_pending, fixture.get("pending_politics"))
        ):
            errors.append(_pdiag("COMBAT_DANGER_INPUT_INVALID", fixture_id, "golden", "deferral and resume schedule must derive from immediate combat danger input"))

    initial = golden.get("initial_state")
    if not isinstance(initial, dict) or set(initial) != set(POLITICS_STATE_FIELDS):
        errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "complete initial canonical state required"))
    else:
        if not _structurally_equal(initial, _expected_initial_politics_state(fixture, fixture_id)):
            errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "initial state differs from the reverse-derived pre-input state"))
        if fixture_id.startswith("prototype.politics.vote."):
            challenge = initial.get("challenge")
            post_vote_empty = (
                initial.get("electorate") is None
                and initial.get("contributions") == []
                and initial.get("margins") == []
                and initial.get("ballots") == []
                and initial.get("forecast") is None
                and initial.get("resolution") is None
                and initial.get("run_loss") is False
                and initial.get("loss_reason") is None
            )
            if not isinstance(challenge, dict) or challenge.get("stage") != "active" or challenge.get("combat_danger") is not False or not post_vote_empty:
                errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "vote input must begin at active pre-lock state"))
            if fixture_id.endswith("005_combat_deferred_vote") and initial.get("pending_politics") != []:
                errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "deferral input cannot begin with a resume record"))
        elif fixture_id.endswith("001_injury_compensation_resolved"):
            grievances = initial.get("grievances")
            if not isinstance(grievances, list) or len(grievances) != 1 or grievances[0].get("stage") != "forming" or grievances[0].get("severity") != 2:
                errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "injury grievance must begin forming at severity 2"))
        elif fixture_id.endswith("002_broken_promise_escalates"):
            promises, grievances = initial.get("promises"), initial.get("grievances")
            if not isinstance(promises, list) or not promises or promises[0].get("stage") != "active" or not isinstance(grievances, list) or not grievances or grievances[0].get("stage") != "forming" or grievances[0].get("severity") != 2 or initial.get("pending_politics") != []:
                errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "promise case initial state differs"))
            elif (
                len(grievances[0].get("history", [])) >= len(fixture.get("grievances", [{}])[0].get("history", []))
                or grievances[0].get("history") != fixture.get("grievances", [{}])[0].get("history", [])[:len(grievances[0].get("history", []))]
            ):
                errors.append(_pdiag("GOLDEN_HISTORY_PREFIX_INVALID", fixture_id, "golden", "deadline escalation must append to complete grievance history"))
        elif fixture_id.endswith("003_retreat_shared_petition"):
            if initial.get("grievances") != [] or initial.get("intents") != [] or initial.get("pending_politics") != [] or len(initial.get("observation_receipts", [])) != 1:
                errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "retreat delivery must begin before shared receipts and grievance"))
        elif fixture_id.endswith("004_articles_violation_challenge"):
            grievances = initial.get("grievances")
            if not isinstance(grievances, list) or not grievances or grievances[0].get("stage") != "forming" or grievances[0].get("severity") != 3 or initial.get("pending_politics") != []:
                errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "Article grievance must begin forming at severity 3"))
        elif fixture_id.endswith("005_rumor_without_evidence_rejected"):
            beliefs = initial.get("beliefs")
            if initial.get("observation_receipts") != [] or not isinstance(beliefs, list) or not beliefs or beliefs[0].get("confidence") != 0:
                errors.append(_pdiag("GOLDEN_INITIAL_STATE_MISMATCH", fixture_id, "golden", "rumor case must begin before receipt at zero confidence"))

    expected_end = golden.get("expected_end_state")
    if not isinstance(expected_end, dict) or set(expected_end) != set(POLITICS_STATE_FIELDS) or not _structurally_equal(expected_end, _canonical_politics_state(fixture)):
        errors.append(_pdiag("GOLDEN_END_STATE_MISMATCH", fixture_id, "golden", "expected end state must equal complete recomputed canonical state"))
    return errors


def _politics_common_errors(
    fixture: Any,
    rules: Mapping[str, Any],
    source_catalog: Any,
    vote: bool,
) -> Tuple[List[str], Dict[str, Mapping[str, Any]], Dict[str, Mapping[str, Any]]]:
    errors: List[str] = []
    if not isinstance(fixture, dict):
        return ["[POLITICS_FIXTURE_INVALID] expected=object"], {}, {}
    fixture_id = fixture.get("id") if isinstance(fixture.get("id"), str) else "<unknown>"
    required = POLITICS_COMMON_KEYS | (POLITICS_VOTE_KEYS if vote else set())
    _closed_keys(fixture, required, {"golden"}, errors, fixture_id, "fixture", "$")
    if fixture.get("schema_version") != 1 or fixture.get("rules_version") != 1:
        errors.append(_pdiag("POLITICS_VERSION_INVALID", fixture_id, "fixture", "schema_version and rules_version must equal 1"))
    errors.extend(_integer_errors(fixture, fixture_id, "fixture"))

    if fixture_id in LOCKED_GRIEVANCE_OUTCOMES or fixture_id in EXPECTED_LOCKED_VOTE_BASES:
        golden = fixture.get("golden")
        if not isinstance(golden, dict) or set(golden) != POLITICS_GOLDEN_KEYS:
            errors.append(_pdiag("GOLDEN_RECORD_INVALID", fixture_id, "golden", "complete closed golden record required"))
        else:
            events = golden.get("ordered_events")
            if (
                not isinstance(events, list)
                or [event.get("seq") for event in events if isinstance(event, dict)] != list(range(1, len(events) + 1))
                or any(not isinstance(event, dict) or set(event) != {"id", "seq", "watch", "type"} for event in events)
            ):
                errors.append(_pdiag("ORDERED_EVENTS_INVALID", fixture_id, "golden", "events must use contiguous one-based sequence"))
            accepted = golden.get("accepted_input")
            if not isinstance(accepted, dict) or accepted.get("accepted") is not True or not _is_int(accepted.get("watch")):
                errors.append(_pdiag("ACCEPTED_INPUT_INVALID", fixture_id, "golden", "accepted input and Watch required"))
            for field in ("initial_state", "expected_end_state"):
                if not isinstance(golden.get(field), dict):
                    errors.append(_pdiag("GOLDEN_STATE_INVALID", fixture_id, "golden", f"field={field}"))
            for field in ("appraisal_outputs", "cohort_influence", "emitted_fact_ids"):
                if not isinstance(golden.get(field), list):
                    errors.append(_pdiag("GOLDEN_RECORD_INVALID", fixture_id, "golden", f"field={field} expected=array"))
            if not isinstance(golden.get("emitted_facts"), list):
                errors.append(_pdiag("GOLDEN_RECORD_INVALID", fixture_id, "golden", "field=emitted_facts expected=array"))
        errors.extend(_golden_authority_errors(fixture, fixture_id))

    facts_value = fixture.get("fact_instances")
    facts: Dict[str, Mapping[str, Any]] = {}
    fact_required = set(rules.get("fact_instance_schema", {}).get("required", []))
    if not isinstance(facts_value, list):
        errors.append(_pdiag("FACT_INSTANCES_INVALID", fixture_id, "facts", "expected array"))
    else:
        for index, fact in enumerate(facts_value):
            item = fact.get("id", f"fact[{index}]") if isinstance(fact, dict) else f"fact[{index}]"
            if not isinstance(fact, dict):
                errors.append(_pdiag("FACT_INSTANCE_INVALID", fixture_id, str(item), "expected object"))
                continue
            _closed_keys(fact, fact_required, set(), errors, fixture_id, str(item), f"$.fact_instances[{index}]")
            _closed_array_field_errors(fact, ["witness_ids"], errors, fixture_id, str(item))
            fact_id = fact.get("id")
            if not isinstance(fact_id, str) or not fact_id or fact_id in facts:
                errors.append(_pdiag("FACT_INSTANCE_ID_DUPLICATE", fixture_id, str(item), "instance IDs must be unique"))
            else:
                facts[fact_id] = fact
            if fact.get("source_system") not in rules.get("fact_instance_schema", {}).get("source_systems", []):
                errors.append(_pdiag("FACT_SOURCE_INVALID", fixture_id, str(item), "unknown source system"))
            if not _is_int(fact.get("source_sequence")) or fact.get("source_sequence", -1) < 0:
                errors.append(_pdiag("FACT_SEQUENCE_INVALID", fixture_id, str(item), "source_sequence must be nonnegative integer"))
            if not _is_int(fact.get("watch")) or fact.get("watch", -1) < 0:
                errors.append(_pdiag("WATCH_INVALID", fixture_id, str(item), "Watch must be nonnegative integer"))
            if not _is_int(fact.get("severity")) or not 1 <= fact.get("severity", 0) <= 5:
                errors.append(_pdiag("FACT_SEVERITY_INVALID", fixture_id, str(item), "severity must be 1..5"))
            if fact.get("source_system") == "politics":
                definition = next(
                    (
                        candidate for candidate in rules.get("local_fact_definitions", [])
                        if isinstance(candidate, dict)
                        and candidate.get("semantic_fact_id") == fact.get("semantic_fact_id")
                    ),
                    None,
                )
                if (
                    definition is None
                    or fact.get("severity") != definition.get("severity")
                    or fact.get("visibility_rule") != definition.get("visibility_rule")
                ):
                    errors.append(_pdiag("LOCAL_FACT_DEFINITION_MISMATCH", fixture_id, str(item), "local fact must match closed definition"))
    catalog = _catalog_by_id(source_catalog)
    for fact_id, fact in facts.items():
        if fact.get("source_system") != "politics" and (
            fact_id not in catalog or not _structurally_equal(fact, catalog[fact_id])
        ):
            errors.append(_pdiag("SOURCE_CATALOG_MISMATCH", fixture_id, fact_id, "fact occurrence must resolve exactly"))
    golden = fixture.get("golden") if isinstance(fixture.get("golden"), dict) else None
    if golden is not None:
        emitted_ids = golden.get("emitted_fact_ids")
        emitted_facts = golden.get("emitted_facts")
        authored_ids = [item.get("id") for item in emitted_facts if isinstance(item, dict)] if isinstance(emitted_facts, list) else []
        if (
            not isinstance(emitted_ids, list)
            or not isinstance(emitted_facts, list)
            or emitted_ids != authored_ids
            or any(fact_id not in facts or not _structurally_equal(facts[fact_id], emitted) for fact_id, emitted in zip(authored_ids, emitted_facts))
        ):
            errors.append(_pdiag("EMITTED_FACT_BINDING_INVALID", fixture_id, "golden", "emitted IDs and complete occurrences must bind canonical fact instances"))

    receipts_value = fixture.get("observation_receipts")
    receipts: Dict[str, Mapping[str, Any]] = {}
    pairs: Set[Tuple[Any, Any]] = set()
    receipt_required = set(rules.get("observation_receipt_schema", {}).get("required", []))
    if not isinstance(receipts_value, list):
        errors.append(_pdiag("RECEIPTS_INVALID", fixture_id, "receipts", "expected array"))
    else:
        for index, receipt in enumerate(receipts_value):
            item = receipt.get("id", f"receipt[{index}]") if isinstance(receipt, dict) else f"receipt[{index}]"
            if not isinstance(receipt, dict):
                errors.append(_pdiag("RECEIPT_INVALID", fixture_id, str(item), "expected object"))
                continue
            _closed_keys(receipt, receipt_required, set(), errors, fixture_id, str(item), f"$.observation_receipts[{index}]")
            receipt_id = receipt.get("id")
            if not isinstance(receipt_id, str) or not receipt_id or receipt_id in receipts:
                errors.append(_pdiag("RECEIPT_ID_DUPLICATE", fixture_id, str(item), "receipt IDs must be unique"))
            else:
                receipts[receipt_id] = receipt
            pair = (receipt.get("fact_instance_id"), receipt.get("observer_id"))
            if pair in pairs:
                errors.append(_pdiag("RECEIPT_PAIR_DUPLICATE", fixture_id, str(item), f"pair={pair}"))
            pairs.add(pair)
            if receipt.get("fact_instance_id") not in facts:
                errors.append(_pdiag("RECEIPT_FACT_UNKNOWN", fixture_id, str(item), "unknown fact occurrence"))
            channel = receipt.get("channel")
            if channel not in rules.get("observation_receipt_schema", {}).get("channels", []):
                errors.append(_pdiag("RECEIPT_CHANNEL_INVALID", fixture_id, str(item), f"channel={channel}"))
            fact = facts.get(receipt.get("fact_instance_id"))
            channel_rule = rules.get("observation_receipt_schema", {}).get("channel_rules", {}).get(channel, {})
            if isinstance(fact, Mapping):
                named_ids: Set[Any] = {
                    candidate
                    for source_fact in facts.values()
                    for candidate in [source_fact.get("actor_id"), source_fact.get("subject_id"), *source_fact.get("witness_ids", [])]
                    if isinstance(candidate, str) and candidate
                }
                for source_grievance in fixture.get("grievances", []) if isinstance(fixture.get("grievances"), list) else []:
                    if isinstance(source_grievance, dict):
                        named_ids.update([source_grievance.get("owner_id"), source_grievance.get("target_id")])
                        named_ids.update(source_grievance.get("supporter_ids", []))
                accepted_input = golden.get("accepted_input") if isinstance(golden, dict) else None
                if isinstance(accepted_input, dict) and isinstance(accepted_input.get("named_crew_ids"), list):
                    named_ids.update(accepted_input["named_crew_ids"])
                electorate = fixture.get("electorate")
                if isinstance(electorate, dict):
                    named_ids.update(
                        member.get("id") for member in electorate.get("named_voters", [])
                        if isinstance(member, dict)
                    )
                    for cohort in electorate.get("cohorts", []) if isinstance(electorate.get("cohorts"), list) else []:
                        if isinstance(cohort, dict):
                            named_ids.update(
                                member.get("id") for member in cohort.get("members", [])
                                if isinstance(member, dict)
                            )
                observer_eligible = (
                    fact.get("visibility_rule") == "public" and receipt.get("observer_id") in named_ids
                    or fact.get("visibility_rule") == "witnesses_only" and receipt.get("observer_id") in fact.get("witness_ids", [])
                    or fact.get("visibility_rule") == "record_only" and channel == "record"
                    or fact.get("visibility_rule") == "private" and receipt.get("observer_id") in (fact.get("actor_id"), fact.get("subject_id"))
                )
                if channel == "report":
                    # A valid prior named-crew receipt is the propagation authority;
                    # the recipient must resolve to a named voter/cohort record.
                    observer_eligible = receipt.get("observer_id") in named_ids
                elif channel == "rumor":
                    observer_eligible = receipt.get("observer_id") in named_ids
                if not observer_eligible:
                    errors.append(_pdiag("RECEIPT_OBSERVER_INELIGIBLE", fixture_id, str(item), "occurrence visibility does not admit observer"))
                player_exposed = (
                    fact.get("visibility_rule") == "public"
                    or receipt.get("observer_id") == "captain.player"
                )
                if receipt.get("player_visible") is not player_exposed:
                    errors.append(_pdiag("RECEIPT_PLAYER_EXPOSURE_INVALID", fixture_id, str(item), "player exposure must derive independently from visibility rule and observer"))
                if not _is_int(receipt.get("delivery_watch")) or receipt.get("delivery_watch", -1) < fact.get("watch", 0):
                    errors.append(_pdiag("RECEIPT_DELIVERY_INVALID", fixture_id, str(item), "delivery cannot precede occurrence Watch"))
                source_kind = channel_rule.get("source")
                if source_kind == "fact_actor" and receipt.get("source_id") != fact.get("actor_id"):
                    errors.append(_pdiag("RECEIPT_SOURCE_INVALID", fixture_id, str(item), "direct source must be occurrence actor"))
                if source_kind == "source_event" and receipt.get("source_id") != fact.get("source_event_id"):
                    errors.append(_pdiag("RECEIPT_SOURCE_INVALID", fixture_id, str(item), "record source must be occurrence event"))
                if source_kind == "named_crew":
                    if receipt.get("source_id") not in named_ids:
                        errors.append(_pdiag("RECEIPT_SOURCE_INVALID", fixture_id, str(item), "report/rumor source must be named crew"))
                provenance = channel_rule.get("provenance")
                source_receipt_id = receipt.get("source_receipt_id")
                if provenance == "prior_source_receipt":
                    source_receipt = receipts.get(source_receipt_id)
                    if (
                        not isinstance(source_receipt_id, str)
                        or source_receipt_id == receipt_id
                        or not isinstance(source_receipt, Mapping)
                        or source_receipt.get("fact_instance_id") != receipt.get("fact_instance_id")
                        or source_receipt.get("observer_id") != receipt.get("source_id")
                        or source_receipt.get("canonical_evidence") is not True
                        or not _is_int(source_receipt.get("delivery_watch"))
                        or not _is_int(receipt.get("delivery_watch"))
                        or source_receipt.get("delivery_watch") >= receipt.get("delivery_watch")
                    ):
                        errors.append(_pdiag("REPORT_PROVENANCE_INVALID", fixture_id, str(item), "reporter requires an earlier canonical receipt for the same occurrence"))
                elif provenance in ("none", "typed_claim") and source_receipt_id is not None:
                    errors.append(_pdiag("RECEIPT_PROVENANCE_INVALID", fixture_id, str(item), "channel does not accept a source receipt"))
            fidelity = receipt.get("fidelity")
            if not _is_int(fidelity) or not channel_rule.get("fidelity_minimum", 1) <= fidelity <= channel_rule.get("fidelity_maximum", 0):
                errors.append(_pdiag("RECEIPT_FIDELITY_INVALID", fixture_id, str(item), "fidelity differs from channel rule"))
            if receipt.get("canonical_evidence") is not channel_rule.get("canonical_evidence"):
                errors.append(_pdiag("RECEIPT_CANONICAL_STATUS_INVALID", fixture_id, str(item), "canonical status differs from channel rule"))
            if channel == "rumor":
                if not isinstance(receipt.get("claim"), dict):
                    errors.append(_pdiag("RUMOR_CLAIM_INVALID", fixture_id, str(item), "typed claim required"))
                if receipt.get("canonical_evidence") is not False:
                    errors.append(_pdiag("RUMOR_EVIDENCE_INVALID", fixture_id, str(item), "rumor cannot be canonical"))
            elif receipt.get("claim") is not None:
                errors.append(_pdiag("RECEIPT_CLAIM_INVALID", fixture_id, str(item), "claims belong only to rumor"))

    legitimacy = fixture.get("legitimacy")
    if not isinstance(legitimacy, dict) or set(legitimacy) != {"fairness", "fortune", "courage", "seamanship", "overall_confidence"}:
        errors.append(_pdiag("LEGITIMACY_INVALID", fixture_id, "legitimacy", "four pillars plus projection required"))
    else:
        legitimacy_bounds = rules.get("legitimacy_schema", {}).get("bounds", {})
        pillars = rules.get("legitimacy_schema", {}).get("pillars", [])
        if any(
            not _is_int(legitimacy.get(pillar))
            or not legitimacy_bounds.get("minimum", 1) <= legitimacy.get(pillar, 999) <= legitimacy_bounds.get("maximum", 0)
            for pillar in pillars
        ):
            errors.append(_pdiag("LEGITIMACY_BOUNDS_INVALID", fixture_id, "legitimacy", "each canonical pillar must be integer -5..5"))
        if not _is_int(legitimacy.get("overall_confidence")):
            errors.append(_pdiag("LEGITIMACY_PROJECTION_INVALID", fixture_id, "legitimacy", "overall confidence is a noncanonical integer projection"))

    beliefs = fixture.get("beliefs")
    belief_required = set(rules.get("belief_schema", {}).get("required", []))
    if not isinstance(beliefs, list):
        errors.append(_pdiag("BELIEFS_INVALID", fixture_id, "beliefs", "expected array"))
    else:
        for belief in beliefs:
            if not isinstance(belief, dict):
                errors.append(_pdiag("BELIEF_INVALID", fixture_id, "belief", "expected object"))
                continue
            item = str(belief.get("id", "belief"))
            _closed_keys(belief, belief_required, set(), errors, fixture_id, item, "$.beliefs[]")
            _closed_array_field_errors(belief, ["supporting_receipt_ids", "contradicting_receipt_ids"], errors, fixture_id, item)
            proposition = belief.get("proposition")
            if not isinstance(proposition, dict) or proposition.get("proposition_type") not in rules.get("belief_schema", {}).get("proposition_types", []):
                errors.append(_pdiag("BELIEF_PROPOSITION_INVALID", fixture_id, item, "typed proposition required"))
            confidence_bounds = rules.get("belief_schema", {}).get("confidence", {})
            if (
                not _is_int(belief.get("confidence"))
                or not confidence_bounds.get("minimum", 1) <= belief.get("confidence", 999) <= confidence_bounds.get("maximum", 0)
            ):
                errors.append(_pdiag("BELIEF_CONFIDENCE_INVALID", fixture_id, item, "confidence must be integer 0..100"))
            if belief.get("stance") not in rules.get("belief_schema", {}).get("stances", []):
                errors.append(_pdiag("BELIEF_STANCE_INVALID", fixture_id, item, "unknown stance"))
            evidence_ids = list(belief.get("supporting_receipt_ids", [])) + list(belief.get("contradicting_receipt_ids", [])) if isinstance(belief.get("supporting_receipt_ids"), list) and isinstance(belief.get("contradicting_receipt_ids"), list) else []
            if any(receipt_id not in receipts for receipt_id in evidence_ids):
                errors.append(_pdiag("BELIEF_RECEIPT_UNKNOWN", fixture_id, item, "belief references unknown receipt"))
            audit = belief.get("audit")
            if not isinstance(audit, dict) or set(audit) != {"before_confidence", "after_confidence"} or audit.get("after_confidence") != belief.get("confidence"):
                errors.append(_pdiag("BELIEF_AUDIT_INVALID", fixture_id, item, "before/after audit required"))
            if belief.get("update_rule_id") == "belief.rumor.fidelity":
                supporting = belief.get("supporting_receipt_ids")
                source_receipt = receipts.get(supporting[0]) if isinstance(supporting, list) and len(supporting) == 1 else None
                formula = rules.get("belief_schema", {}).get("rumor_update_rule")
                if (
                    formula != {
                        "id": "belief.rumor.fidelity",
                        "formula": "bounded_fidelity",
                        "minimum": 0,
                        "maximum": 100,
                    }
                    or not isinstance(source_receipt, Mapping)
                    or source_receipt.get("channel") != "rumor"
                    or belief.get("proposition") != source_receipt.get("claim")
                    or not _is_int(source_receipt.get("fidelity"))
                    or belief.get("confidence") != max(0, min(100, source_receipt.get("fidelity")))
                    or not isinstance(audit, dict)
                    or audit.get("after_confidence") != belief.get("confidence")
                ):
                    errors.append(_pdiag("BELIEF_CONFIDENCE_FORMULA_MISMATCH", fixture_id, item, "rumor belief confidence must equal bounded receipt fidelity"))

    relationships = fixture.get("relationships")
    relationship_required = set(rules.get("relationship_schema", {}).get("required", []))
    relationship_bounds = rules.get("relationship_schema", {}).get("bounds", {"minimum": -5, "maximum": 5})
    relationship_pairs: Set[Tuple[Any, Any]] = set()
    if not isinstance(relationships, list):
        errors.append(_pdiag("RELATIONSHIPS_INVALID", fixture_id, "relationships", "expected array"))
    else:
        for relationship in relationships:
            if not isinstance(relationship, dict):
                errors.append(_pdiag("RELATIONSHIP_INVALID", fixture_id, "relationship", "expected object"))
                continue
            item = str(relationship.get("id", "relationship"))
            _closed_keys(relationship, relationship_required, set(), errors, fixture_id, item, "$.relationships[]")
            pair = (relationship.get("from_id"), relationship.get("to_id"))
            if pair[0] == pair[1] or pair in relationship_pairs:
                errors.append(_pdiag("RELATIONSHIP_DIRECTION_INVALID", fixture_id, item, f"directed pair={pair}"))
            relationship_pairs.add(pair)
            for field in ("trust", "debt", "fear", "closeness"):
                if (
                    not _is_int(relationship.get(field))
                    or not relationship_bounds.get("minimum", 1) <= relationship.get(field, 999) <= relationship_bounds.get("maximum", 0)
                ):
                    errors.append(_pdiag("RELATIONSHIP_BOUNDS_INVALID", fixture_id, item, f"field={field}"))

    pending = fixture.get("pending_politics")
    pending_by_id: Dict[str, Mapping[str, Any]] = {}
    pending_required = set(rules.get("pending_politics_schema", {}).get("required", []))
    pending_authorities: Dict[str, Tuple[str, Mapping[str, Any]]] = {}
    for collection_name, authority_type in (
        ("promises", "promise"),
        ("grievances", "grievance"),
        ("intents", "intent"),
    ):
        for authority in fixture.get(collection_name) if isinstance(fixture.get(collection_name), list) else []:
            authority_id = authority.get("id") if isinstance(authority, dict) else None
            if isinstance(authority_id, str):
                if authority_id in pending_authorities:
                    errors.append(_pdiag("PENDING_AUTHORITY_AMBIGUOUS", fixture_id, authority_id, "authority ID reused across politics source kinds"))
                else:
                    pending_authorities[authority_id] = (authority_type, authority)
    if isinstance(fixture.get("challenge"), dict) and isinstance(fixture["challenge"].get("id"), str):
        challenge_id = fixture["challenge"]["id"]
        if challenge_id in pending_authorities:
            errors.append(_pdiag("PENDING_AUTHORITY_AMBIGUOUS", fixture_id, challenge_id, "authority ID reused across politics source kinds"))
        else:
            pending_authorities[challenge_id] = ("challenge", fixture["challenge"])
    if not isinstance(pending, list):
        errors.append(_pdiag("PENDING_POLITICS_INVALID", fixture_id, "pending", "expected array"))
    else:
        expected_pending_order: List[Tuple[Any, Any, Any]] = []
        for outcome in pending:
            if not isinstance(outcome, dict):
                errors.append(_pdiag("PENDING_POLITICS_INVALID", fixture_id, "pending", "expected object"))
                continue
            item = str(outcome.get("id", "pending"))
            _closed_keys(outcome, pending_required, set(), errors, fixture_id, item, "$.pending_politics[]")
            outcome_id = outcome.get("id")
            if not isinstance(outcome_id, str) or outcome_id in pending_by_id:
                errors.append(_pdiag("PENDING_ID_DUPLICATE", fixture_id, item, "stable pending ID duplicated"))
            else:
                pending_by_id[outcome_id] = outcome
            if outcome.get("kind") not in rules.get("pending_politics_schema", {}).get("kinds", []):
                errors.append(_pdiag("PENDING_KIND_INVALID", fixture_id, item, "unknown kind"))
            priority = outcome.get("priority")
            priority_bounds = rules.get("pending_politics_schema", {}).get("priority", {})
            if not _is_int(priority) or not priority_bounds.get("minimum", 1) <= priority <= priority_bounds.get("maximum", 0):
                errors.append(_pdiag("PENDING_PRIORITY_INVALID", fixture_id, item, "priority must be a bounded integer"))
            source_authority = pending_authorities.get(outcome.get("source_id"))
            compatibility = rules.get("pending_politics_schema", {}).get("source_kind_compatibility", {}).get(outcome.get("kind"), {})
            if source_authority is None:
                errors.append(_pdiag("PENDING_SOURCE_INVALID", fixture_id, item, "source must resolve to promise, grievance, intent, or challenge authority"))
            else:
                authority_type, authority = source_authority
                if (
                    authority_type not in compatibility.get("authority_types", [])
                    or authority_type == "intent"
                    and authority.get("kind") not in compatibility.get("intent_kinds", [])
                ):
                    errors.append(_pdiag("PENDING_SOURCE_KIND_INVALID", fixture_id, item, f"pending kind={outcome.get('kind')} incompatible with source type={authority_type}"))
            if not _is_int(outcome.get("created_watch")) or not _is_int(outcome.get("earliest_watch")) or outcome.get("earliest_watch", -1) < outcome.get("created_watch", 0):
                errors.append(_pdiag("PENDING_WATCH_INVALID", fixture_id, item, "earliest Watch precedes creation"))
            expected_pending_order.append((outcome.get("earliest_watch"), outcome.get("priority"), outcome_id))
        if expected_pending_order != sorted(expected_pending_order, key=lambda value: (value[0] if _is_int(value[0]) else MAX_I64, value[1] if _is_int(value[1]) else MAX_I64, value[2] if isinstance(value[2], str) else "")):
            errors.append(_pdiag("PENDING_ORDER_INVALID", fixture_id, "pending", "order is earliest Watch, priority, stable ID"))

    intents = fixture.get("intents")
    intent_required = set(rules.get("intent_schema", {}).get("required", []))
    if not isinstance(intents, list):
        errors.append(_pdiag("INTENTS_INVALID", fixture_id, "intents", "expected array"))
    else:
        intent_ids: Set[str] = set()
        intent_by_id: Dict[str, Mapping[str, Any]] = {}
        for intent in intents:
            if not isinstance(intent, dict):
                errors.append(_pdiag("INTENT_INVALID", fixture_id, "intent", "expected object"))
                continue
            item = str(intent.get("id", "intent"))
            _closed_keys(intent, intent_required, set(), errors, fixture_id, item, "$.intents[]")
            intent_id = intent.get("id")
            if not isinstance(intent_id, str) or not intent_id or intent_id in intent_ids:
                errors.append(_pdiag("INTENT_ID_INVALID", fixture_id, item, "intent stable ID must be unique and nonempty"))
            else:
                intent_ids.add(intent_id)
                intent_by_id[intent_id] = intent
            if intent.get("kind") not in rules.get("intent_schema", {}).get("kinds", []):
                errors.append(_pdiag("INTENT_KIND_INVALID", fixture_id, item, "unknown intent"))
            if not _is_int(intent.get("created_watch")) or intent.get("created_watch", -1) < 0:
                errors.append(_pdiag("INTENT_WATCH_INVALID", fixture_id, item, "created Watch must be nonnegative integer"))
            scheduled = intent.get("scheduled_pending_id")
            if scheduled is not None and scheduled not in pending_by_id:
                errors.append(_pdiag("INTENT_SCHEDULE_INVALID", fixture_id, item, "scheduled pending result unknown"))
            elif scheduled is not None:
                scheduled_outcome = pending_by_id[scheduled]
                if (
                    scheduled_outcome.get("source_id") != intent_id
                    or not _is_int(intent.get("created_watch"))
                    or not _is_int(scheduled_outcome.get("created_watch"))
                    or intent.get("created_watch") > scheduled_outcome.get("created_watch")
                ):
                    errors.append(_pdiag("INTENT_SCHEDULE_INVALID", fixture_id, item, "intent must precede and authorize scheduled pending outcome"))
        for pending_id, outcome in pending_by_id.items():
            source_intent = intent_by_id.get(outcome.get("source_id"))
            if source_intent is not None and source_intent.get("scheduled_pending_id") != pending_id:
                errors.append(_pdiag("INTENT_SCHEDULE_INVALID", fixture_id, str(source_intent.get("id")), "pending outcome and source intent must reference each other"))

    promise_transitions = set(rules.get("promise_schema", {}).get("transitions", []))
    if not isinstance(fixture.get("promises"), list):
        errors.append(_pdiag("PROMISES_INVALID", fixture_id, "promises", "expected array"))
    promises_by_id: Dict[str, Mapping[str, Any]] = {}
    claimed_breach_fact_ids: Set[str] = set()
    for promise in fixture.get("promises", []) if isinstance(fixture.get("promises"), list) else []:
        if not isinstance(promise, dict):
            errors.append(_pdiag("PROMISE_INVALID", fixture_id, "promise", "expected object"))
            continue
        item = str(promise.get("id", "promise"))
        if isinstance(promise.get("id"), str):
            if promise["id"] in promises_by_id:
                errors.append(_pdiag("PROMISE_ID_DUPLICATE", fixture_id, item, "promise ID duplicated"))
            else:
                promises_by_id[promise["id"]] = promise
        _closed_keys(promise, set(rules.get("promise_schema", {}).get("required", [])), set(), errors, fixture_id, item, "$.promises[]")
        _closed_array_field_errors(promise, ["evidence_receipt_ids", "history"], errors, fixture_id, item)
        errors.extend(_transition_errors(promise.get("history"), promise_transitions, fixture_id, item, "PROMISE_TRANSITION_INVALID", "offered"))
        history = promise.get("history")
        if isinstance(history, list) and history and promise.get("stage") != history[-1].get("to"):
            errors.append(_pdiag("PROMISE_TRANSITION_INVALID", fixture_id, item, "stage must match history"))
        if not _is_int(promise.get("created_watch")) or not _is_int(promise.get("deadline_watch")) or promise.get("deadline_watch", -1) < promise.get("created_watch", 0):
            errors.append(_pdiag("PROMISE_DEADLINE_INVALID", fixture_id, item, "deadline precedes creation"))
        if promise.get("stage") == "breached":
            breach_fact_id = promise.get("breach_fact_instance_id")
            breach_fact = facts.get(breach_fact_id)
            breach_events = [
                event for event in promise.get("history", [])
                if isinstance(event, dict)
                and event.get("from") == "active"
                and event.get("to") == "breached"
                and event.get("fact_instance_id") == breach_fact_id
            ] if isinstance(promise.get("history"), list) else []
            definition = next(
                (
                    candidate for candidate in rules.get("local_fact_definitions", [])
                    if isinstance(candidate, dict)
                    and candidate.get("semantic_fact_id") == "PromiseBreached"
                ),
                {},
            )
            event = breach_events[0] if len(breach_events) == 1 else None
            event_keys_valid = isinstance(event, dict) and set(event) == set(definition.get("history_event_required", []))
            exact_binding = (
                isinstance(breach_fact_id, str)
                and isinstance(breach_fact, Mapping)
                and breach_fact.get("semantic_fact_id") == "PromiseBreached"
                and breach_fact.get("source_system") == "politics"
                and event_keys_valid
                and breach_fact.get("source_event_id") == event.get("id")
                and breach_fact.get("source_sequence") == event.get("seq")
                and breach_fact.get("watch") == promise.get("deadline_watch") == event.get("watch")
                and breach_fact.get("actor_id") == promise.get("owner_id") == event.get("actor_id")
                and breach_fact.get("subject_id") == promise.get("beneficiary_id") == event.get("subject_id")
                and breach_fact.get("causation_id") == promise.get("id")
                and breach_fact.get("id") == event.get("fact_instance_id")
                and breach_fact_id not in claimed_breach_fact_ids
            )
            if not exact_binding:
                errors.append(_pdiag("PROMISE_BREACH_CAUSATION_INVALID", fixture_id, item, "breach must bind exactly one deadline history occurrence"))
            if isinstance(breach_fact_id, str):
                claimed_breach_fact_ids.add(breach_fact_id)
        elif promise.get("breach_fact_instance_id") is not None:
            errors.append(_pdiag("PROMISE_BREACH_CAUSATION_INVALID", fixture_id, item, "non-breached promise cannot claim breach fact"))
        if any(receipt_id not in receipts for receipt_id in promise.get("evidence_receipt_ids", []) if isinstance(receipt_id, str)):
            errors.append(_pdiag("PROMISE_EVIDENCE_UNKNOWN", fixture_id, item, "unknown evidence receipt"))
    for fact_id, fact in facts.items():
        if fact.get("semantic_fact_id") == "PromiseBreached" and fact.get("source_system") == "politics":
            reverse_matches = [
                promise for promise in promises_by_id.values()
                if promise.get("id") == fact.get("causation_id")
                and promise.get("breach_fact_instance_id") == fact_id
            ]
            if len(reverse_matches) != 1:
                errors.append(_pdiag("PROMISE_BREACH_CAUSATION_INVALID", fixture_id, fact_id, "local breach occurrence must be claimed by exactly one promise"))

    grievance_transitions = set(rules.get("grievance_schema", {}).get("transitions", []))
    if not isinstance(fixture.get("grievances"), list):
        errors.append(_pdiag("GRIEVANCES_INVALID", fixture_id, "grievances", "expected array"))
    merge_keys: Set[Any] = set()
    grievances_by_id: Dict[str, Mapping[str, Any]] = {}
    for grievance in fixture.get("grievances", []) if isinstance(fixture.get("grievances"), list) else []:
        if not isinstance(grievance, dict):
            errors.append(_pdiag("GRIEVANCE_INVALID", fixture_id, "grievance", "expected object"))
            continue
        item = str(grievance.get("id", "grievance"))
        if isinstance(grievance.get("id"), str):
            grievances_by_id[grievance["id"]] = grievance
        _closed_keys(grievance, set(rules.get("grievance_schema", {}).get("required", [])), set(), errors, fixture_id, item, "$.grievances[]")
        _closed_array_field_errors(grievance, ["evidence_receipt_ids", "supporter_ids", "resolution_paths", "history"], errors, fixture_id, item)
        if not _is_int(grievance.get("severity")) or not 1 <= grievance.get("severity", 0) <= 5:
            errors.append(_pdiag("GRIEVANCE_SEVERITY_INVALID", fixture_id, item, "severity must be 1..5"))
        if grievance.get("stage") not in rules.get("grievance_schema", {}).get("stages", []):
            errors.append(_pdiag("GRIEVANCE_STAGE_INVALID", fixture_id, item, "stage is a closed string lifecycle"))
        errors.extend(_transition_errors(grievance.get("history"), grievance_transitions, fixture_id, item, "GRIEVANCE_TRANSITION_INVALID", "forming"))
        history = grievance.get("history")
        if isinstance(history, list) and history and grievance.get("stage") != history[-1].get("to"):
            errors.append(_pdiag("GRIEVANCE_TRANSITION_INVALID", fixture_id, item, "stage must match history"))
        if not _is_int(grievance.get("created_watch")) or not _is_int(grievance.get("deadline_watch")) or grievance.get("deadline_watch", -1) < grievance.get("created_watch", 0):
            errors.append(_pdiag("GRIEVANCE_DEADLINE_INVALID", fixture_id, item, "deadline precedes creation"))
        merge_key = grievance.get("repeat_merge_key")
        if not isinstance(merge_key, str) or not merge_key:
            errors.append(_pdiag("GRIEVANCE_MERGE_KEY_INVALID", fixture_id, item, "repeat merge key required"))
        elif merge_key in merge_keys:
            errors.append(_pdiag("GRIEVANCE_REPEAT_UNMERGED", fixture_id, item, "duplicate merge key must be one grievance history"))
        merge_keys.add(merge_key)
        for receipt_id in grievance.get("evidence_receipt_ids", []) if isinstance(grievance.get("evidence_receipt_ids"), list) else []:
            receipt = receipts.get(receipt_id)
            if receipt is None:
                errors.append(_pdiag("GRIEVANCE_EVIDENCE_UNKNOWN", fixture_id, item, f"receipt={receipt_id}"))
            elif receipt.get("channel") == "rumor" or receipt.get("canonical_evidence") is not True:
                errors.append(_pdiag("RUMOR_EVIDENCE_INVALID", fixture_id, item, f"receipt={receipt_id}"))

    for fact_id, fact in facts.items():
        if fact.get("source_system") != "politics":
            continue
        if fact.get("semantic_fact_id") == "PromiseBreached":
            promise = promises_by_id.get(fact.get("causation_id"))
            if promise is None or promise.get("stage") != "breached" or promise.get("breach_fact_instance_id") != fact_id:
                errors.append(_pdiag("LOCAL_FACT_CAUSATION_INVALID", fixture_id, fact_id, "promise breach must resolve to breached promise"))
        elif fact.get("semantic_fact_id") == "GrievanceEscalated":
            grievance = grievances_by_id.get(fact.get("causation_id"))
            escalation_events = [
                event for event in grievance.get("history", [])
                if isinstance(event, dict)
                and event.get("to") == "escalated"
                and event.get("fact_instance_id") == fact_id
            ] if isinstance(grievance, Mapping) else []
            definition = next(
                (
                    candidate for candidate in rules.get("local_fact_definitions", [])
                    if isinstance(candidate, dict)
                    and candidate.get("semantic_fact_id") == "GrievanceEscalated"
                ),
                {},
            )
            event = escalation_events[0] if len(escalation_events) == 1 else None
            event_keys_valid = isinstance(event, dict) and set(event) == set(definition.get("history_event_required", []))
            occurrence_matches = event_keys_valid and (
                fact.get("source_event_id") == event.get("id")
                and fact.get("source_sequence") == event.get("seq")
                and fact.get("watch") == event.get("watch")
                and fact.get("actor_id") == grievance.get("owner_id") == event.get("actor_id")
                and fact.get("subject_id") == grievance.get("target_id") == event.get("subject_id")
                and fact.get("causation_id") == grievance.get("id")
                and fact.get("id") == event.get("fact_instance_id")
            )
            if grievance is None or grievance.get("stage") != "escalated" or not occurrence_matches:
                errors.append(_pdiag("LOCAL_FACT_CAUSATION_INVALID", fixture_id, fact_id, "escalation fact must resolve to escalated grievance"))

    challenge = fixture.get("challenge")
    if challenge is not None:
        if not isinstance(challenge, dict):
            errors.append(_pdiag("CHALLENGE_INVALID", fixture_id, "challenge", "expected object or null"))
        else:
            _closed_keys(challenge, set(rules.get("challenge_schema", {}).get("required", [])), set(), errors, fixture_id, str(challenge.get("id", "challenge")), "$.challenge")
            snapshot_id = challenge.get("article_terms_snapshot_id")
            snapshot = challenge.get("article_terms_snapshot")
            snapshot_required = set(rules.get("challenge_schema", {}).get("article_terms_snapshot_required", []))
            if not isinstance(snapshot_id, str) or not snapshot_id or not isinstance(snapshot, dict):
                errors.append(_pdiag("ARTICLE_SNAPSHOT_INVALID", fixture_id, str(challenge.get("id", "challenge")), "nonempty Article snapshot ID and content required"))
            else:
                _closed_keys(snapshot, snapshot_required, set(), errors, fixture_id, snapshot_id, "$.challenge.article_terms_snapshot")
                if (
                    snapshot.get("id") != snapshot_id
                    or snapshot.get("electorate_rule") != rules.get("challenge_schema", {}).get("electorate_rule")
                    or snapshot.get("majority_rule") != rules.get("challenge_schema", {}).get("majority_rule")
                ):
                    errors.append(_pdiag("ARTICLE_SNAPSHOT_INVALID", fixture_id, snapshot_id, "snapshot content differs from locked Article authority"))
            errors.extend(_transition_errors(challenge.get("history"), set(rules.get("challenge_schema", {}).get("transitions", [])), fixture_id, str(challenge.get("id", "challenge")), "CHALLENGE_TRANSITION_INVALID", "warning"))
            history = challenge.get("history")
            if isinstance(history, list) and history and challenge.get("stage") != history[-1].get("to"):
                errors.append(_pdiag("CHALLENGE_TRANSITION_INVALID", fixture_id, str(challenge.get("id", "challenge")), "stage must match history"))

    explanation = fixture.get("explanation")
    required_explanation = set(rules.get("explanation_schema", {}).get("required", []))
    if not isinstance(explanation, dict):
        errors.append(_pdiag("EXPLANATION_INVALID", fixture_id, "explanation", "expected object"))
    else:
        _closed_keys(explanation, required_explanation, set(), errors, fixture_id, "explanation", "$.explanation")
        _closed_array_field_errors(explanation, ["visible_source_ids", "contribution_lines", "deadline_lines", "electorate_exclusions", "margin_provenance"], errors, fixture_id, "explanation")
        if explanation.get("template_fallback") is not True:
            errors.append(_pdiag("EXPLANATION_FALLBACK_INVALID", fixture_id, "explanation", "template fallback required"))
        expected_visible = sorted(
            receipt_id for receipt_id, receipt in receipts.items()
            if receipt.get("player_visible") is True and receipt.get("canonical_evidence") is True
        )
        expected_deadlines = sorted(
            [
                {
                    "grievance_id": grievance.get("id"),
                    "deadline_watch": grievance.get("deadline_watch"),
                    "resolution_paths": grievance.get("resolution_paths"),
                }
                for grievance in fixture.get("grievances", [])
                if isinstance(grievance, dict)
            ],
            key=lambda line: str(line.get("grievance_id")),
        )
        if explanation.get("visible_source_ids") != expected_visible or explanation.get("deadline_lines") != expected_deadlines:
            errors.append(_pdiag("EXPLANATION_PROVENANCE_INVALID", fixture_id, "explanation", "visible sources and grievance deadline paths must be recomputed"))
        if not vote and (
            explanation.get("contribution_lines") != []
            or explanation.get("forecast") is not None
            or explanation.get("electorate_exclusions") != []
            or explanation.get("margin_provenance") != []
            or explanation.get("resolution_line") is not None
        ):
            errors.append(_pdiag("EXPLANATION_PROVENANCE_INVALID", fixture_id, "explanation", "grievance-only explanation cannot project vote state"))
    return errors, facts, receipts


def _politics_loss_errors(fixture: Mapping[str, Any], fixture_id: str, losing_vote: bool) -> List[str]:
    expected = (True, "deposed_by_vote") if losing_vote else (False, None)
    actual = (fixture.get("run_loss"), fixture.get("loss_reason"))
    if actual != expected:
        return [_pdiag("POLITICS_LOSS_INVALID", fixture_id, "loss", f"expected={expected} actual={actual}")]
    return []


def verify_grievance_fixture(path: Path, rules: Mapping[str, Any], source_catalog: Any) -> List[str]:
    fixture, errors = _load_json(path)
    if errors:
        return errors
    common, _, _ = _politics_common_errors(fixture, rules, source_catalog, vote=False)
    errors.extend(common)
    if isinstance(fixture, dict):
        fixture_id = fixture.get("id") if isinstance(fixture.get("id"), str) else "<unknown>"
        expected_id = LOCKED_GRIEVANCE_FILENAMES.get(Path(path).name)
        if expected_id is not None and fixture_id != expected_id:
            errors.append(_pdiag("POLITICS_FIXTURE_ID_INVALID", fixture_id, "fixture", f"expected={expected_id}"))
        if fixture.get("challenge") is not None:
            errors.append(_pdiag("GRIEVANCE_CHALLENGE_INVALID", fixture_id, "challenge", "grievance fixture cannot resolve a challenge"))
        locked = LOCKED_GRIEVANCE_OUTCOMES.get(fixture_id)
        if locked is not None:
            severity, stage, scheduled, severity_path, stage_path = locked
            grievances = fixture.get("grievances") if isinstance(fixture.get("grievances"), list) else []
            current = grievances[0] if len(grievances) == 1 and isinstance(grievances[0], dict) else None
            golden = fixture.get("golden") if isinstance(fixture.get("golden"), dict) else {}
            actual_pending = golden.get("pending_outcome")
            actual_scheduled = actual_pending.get("result") if isinstance(actual_pending, dict) else None
            if (
                (severity is None and grievances != [])
                or (severity is not None and (current is None or current.get("severity") != severity or current.get("stage") != stage))
                or actual_scheduled != scheduled
                or golden.get("appraisal_outputs") != severity_path
                or golden.get("grievance_candidate") != {"severity_path": severity_path, "stage_path": stage_path}
            ):
                errors.append(_pdiag("LOCKED_GRIEVANCE_OUTCOME_MISMATCH", fixture_id, "golden", "locked grievance matrix differs"))
        errors.extend(_politics_loss_errors(fixture, fixture_id, False))
    return sorted(set(errors))


def verify_vote_fixture(path: Path, rules: Mapping[str, Any], source_catalog: Any) -> List[str]:
    fixture, errors = _load_json(path)
    if errors:
        return errors
    common, facts, _ = _politics_common_errors(fixture, rules, source_catalog, vote=True)
    errors.extend(common)
    if not isinstance(fixture, dict):
        return sorted(set(errors))
    fixture_id = fixture.get("id") if isinstance(fixture.get("id"), str) else "<unknown>"
    expected_id = LOCKED_VOTE_FILENAMES.get(Path(path).name)
    if expected_id is not None and fixture_id != expected_id:
        errors.append(_pdiag("POLITICS_FIXTURE_ID_INVALID", fixture_id, "fixture", f"expected={expected_id}"))
    locked_result = LOCKED_VOTE_RESULTS.get(fixture_id)
    challenge = fixture.get("challenge")
    deferred = isinstance(challenge, dict) and challenge.get("stage") == "deferred_for_combat"
    if deferred:
        if challenge.get("combat_danger") is not True:
            errors.append(_pdiag("COMBAT_DEFER_INVALID", fixture_id, "challenge", "defer requires immediate danger"))
        forbidden = {
            "electorate": fixture.get("electorate"),
            "contributions": fixture.get("contributions"),
            "margins": fixture.get("margins"),
            "ballots": fixture.get("ballots"),
            "forecast": fixture.get("forecast"),
            "resolution": fixture.get("resolution"),
        }
        if forbidden != {"electorate": None, "contributions": [], "margins": [], "ballots": [], "forecast": None, "resolution": None}:
            errors.append(_pdiag("COMBAT_DEFER_CONSUMPTION_INVALID", fixture_id, "challenge", "defer must precede lock and consume nothing"))
        expected_resume = [{
            "id": "pending.v005.resume",
            "source_id": challenge.get("id"),
            "kind": "challenge_resume",
            "created_watch": 5,
            "earliest_watch": 6,
            "priority": 10,
        }]
        if locked_result is not None and fixture.get("pending_politics") != expected_resume:
            errors.append(_pdiag("COMBAT_DEFER_SCHEDULE_INVALID", fixture_id, "challenge", "exact next-eligible challenge_resume record required"))
        golden = fixture.get("golden") if isinstance(fixture.get("golden"), dict) else {}
        if locked_result is not None and (
            locked_result != (None, None, None, None, [])
            or not fixture.get("grievances")
            or golden.get("pending_outcome") != {"result": "next_eligible_boundary"}
        ):
            errors.append(_pdiag("LOCKED_VOTE_OUTCOME_MISMATCH", fixture_id, "golden", "combat deferral matrix differs"))
        errors.extend(_politics_loss_errors(fixture, fixture_id, False))
        return sorted(set(errors))
    if not isinstance(challenge, dict) or challenge.get("stage") != "resolved" or challenge.get("combat_danger") is not False:
        errors.append(_pdiag("FORMAL_CHALLENGE_INVALID", fixture_id, "challenge", "vote requires resolved formal challenge"))

    electorate = fixture.get("electorate")
    eligible: Dict[str, int] = {}
    if not isinstance(electorate, dict):
        errors.append(_pdiag("ELECTORATE_INVALID", fixture_id, "electorate", "locked snapshot required"))
    else:
        _closed_keys(electorate, set(rules.get("electorate_schema", {}).get("required", [])), set(), errors, fixture_id, "electorate", "$.electorate")
        _closed_array_field_errors(electorate, ["named_voters", "cohorts", "excluded_members", "membership_proof"], errors, fixture_id, "electorate")
        if (
            not isinstance(electorate.get("article_terms_snapshot_id"), str)
            or not electorate.get("article_terms_snapshot_id")
            or not isinstance(challenge, dict)
            or electorate.get("article_terms_snapshot_id") != challenge.get("article_terms_snapshot_id")
        ):
            errors.append(_pdiag("ARTICLE_SNAPSHOT_INVALID", fixture_id, "electorate", "locked electorate requires matching nonempty Article authority"))
        named_ids: Set[str] = set()
        member_required = set(rules.get("electorate_schema", {}).get("member_required", []))
        for member in electorate.get("named_voters", []) if isinstance(electorate.get("named_voters"), list) else []:
            if not isinstance(member, dict):
                errors.append(_pdiag("ELECTORATE_MEMBER_INVALID", fixture_id, "named", "expected object"))
                continue
            member_id = member.get("id")
            _closed_keys(member, member_required, set(), errors, fixture_id, str(member_id), "$.electorate.named_voters[]")
            if not isinstance(member_id, str) or member_id in named_ids:
                errors.append(_pdiag("ELECTORATE_MEMBER_DUPLICATE", fixture_id, str(member_id), "named voter duplicated"))
            named_ids.add(member_id)
            if member.get("status") not in rules.get("electorate_schema", {}).get("eligible_statuses", []) or member.get("article_eligible") is not True:
                errors.append(_pdiag("ELECTORATE_MEMBER_INELIGIBLE", fixture_id, str(member_id), "member must be active and Article-eligible"))
            member_weight_bounds = rules.get("electorate_schema", {}).get("member_weight", {})
            if not _is_int(member.get("weight")) or not member_weight_bounds.get("minimum", 1) <= member.get("weight", 0) <= member_weight_bounds.get("maximum", 0):
                errors.append(_pdiag("ELECTORATE_WEIGHT_INVALID", fixture_id, str(member_id), "weight must be integer 1..64"))
            elif isinstance(member_id, str) and member_id not in eligible:
                eligible[member_id] = member["weight"]
        cohort_ids: Set[str] = set()
        for cohort in electorate.get("cohorts", []) if isinstance(electorate.get("cohorts"), list) else []:
            if not isinstance(cohort, dict):
                errors.append(_pdiag("ELECTORATE_COHORT_INVALID", fixture_id, "cohort", "expected object"))
                continue
            _closed_keys(cohort, set(rules.get("electorate_schema", {}).get("cohort_required", [])), set(), errors, fixture_id, str(cohort.get("id")), "$.electorate.cohorts[]")
            members = cohort.get("members")
            if not isinstance(members, list) or cohort.get("eligible_count") != len(members):
                errors.append(_pdiag("ELECTORATE_COHORT_COUNT_INVALID", fixture_id, str(cohort.get("id")), "eligible_count must equal named members"))
                continue
            for member in members:
                if not isinstance(member, dict):
                    errors.append(_pdiag("ELECTORATE_MEMBER_INVALID", fixture_id, str(cohort.get("id")), "cohort member must be object"))
                    continue
                member_id = member.get("id")
                _closed_keys(member, member_required, set(), errors, fixture_id, str(member_id), "$.electorate.cohorts[].members[]")
                if member_id in named_ids or member_id in cohort_ids:
                    errors.append(_pdiag("ELECTORATE_MEMBERSHIP_OVERLAP", fixture_id, str(member_id), "membership must be disjoint"))
                cohort_ids.add(member_id)
                if member.get("status") not in rules.get("electorate_schema", {}).get("eligible_statuses", []) or member.get("article_eligible") is not True:
                    errors.append(_pdiag("ELECTORATE_MEMBER_INELIGIBLE", fixture_id, str(member_id), "cohort member must be active and Article-eligible"))
                weight = member.get("weight")
                member_weight_bounds = rules.get("electorate_schema", {}).get("member_weight", {})
                if not _is_int(weight) or not member_weight_bounds.get("minimum", 1) <= weight <= member_weight_bounds.get("maximum", 0):
                    errors.append(_pdiag("ELECTORATE_WEIGHT_INVALID", fixture_id, str(member_id), "weight must be integer 1..64"))
                elif isinstance(member_id, str) and member_id not in eligible:
                    eligible[member_id] = weight
        excluded_ids: Set[str] = set()
        for excluded in electorate.get("excluded_members", []) if isinstance(electorate.get("excluded_members"), list) else []:
            if not isinstance(excluded, dict):
                errors.append(_pdiag("ELECTORATE_EXCLUSION_INVALID", fixture_id, "excluded", "expected object"))
                continue
            excluded_id = excluded.get("id")
            _closed_keys(excluded, set(rules.get("electorate_schema", {}).get("excluded_member_required", [])), set(), errors, fixture_id, str(excluded_id), "$.electorate.excluded_members[]")
            if excluded_id in excluded_ids or excluded_id in eligible or excluded.get("reason") not in rules.get("electorate_schema", {}).get("excluded_statuses", []):
                errors.append(_pdiag("ELECTORATE_EXCLUSION_INVALID", fixture_id, str(excluded_id), "exclusion must be unique, ineligible, and disjoint"))
            excluded_ids.add(excluded_id)
        membership_proof = electorate.get("membership_proof", [])
        if not isinstance(membership_proof, list) or set(membership_proof) != set(eligible) or len(membership_proof) != len(eligible):
            errors.append(_pdiag("ELECTORATE_MEMBERSHIP_PROOF_INVALID", fixture_id, "electorate", "proof must list each eligible member once"))
        computed_weight = sum(eligible.values())
        total_weight_bounds = rules.get("electorate_schema", {}).get("total_weight", {})
        if not total_weight_bounds.get("minimum", 1) <= computed_weight <= total_weight_bounds.get("maximum", 0) or not _is_int(electorate.get("eligible_weight")) or not total_weight_bounds.get("minimum", 1) <= electorate.get("eligible_weight", 0) <= total_weight_bounds.get("maximum", 0):
            errors.append(_pdiag("ELECTORATE_WEIGHT_INVALID", fixture_id, "electorate", "total weight must be integer 1..256"))
        if electorate.get("eligible_weight") != computed_weight:
            errors.append(_pdiag("ELECTORATE_WEIGHT_MISMATCH", fixture_id, "electorate", f"computed={computed_weight}"))

    contributions_value = fixture.get("contributions")
    if not isinstance(contributions_value, list):
        errors.append(_pdiag("CONTRIBUTIONS_INVALID", fixture_id, "contributions", "expected array"))
    contributions = contributions_value if isinstance(contributions_value, list) else []
    rule_by_id = {rule.get("id"): rule for rule in rules.get("appraisal_rules", []) if isinstance(rule, dict)}
    grievance_by_id = {
        item.get("id"): item for item in fixture.get("grievances", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    relationship_by_id = {
        item.get("id"): item for item in fixture.get("relationships", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    expected_contributions: Set[Tuple[Any, Any, Any]] = set()
    for ballot in fixture.get("ballots", []) if isinstance(fixture.get("ballots"), list) else []:
        if not isinstance(ballot, dict):
            continue
        voter_id, ballot_id = ballot.get("voter_id"), ballot.get("id")
        for rule in rule_by_id.values():
            if rule.get("source_layer") == "fact":
                for source_id, fact in facts.items():
                    observed = any(
                        receipt.get("observer_id") == voter_id
                        and receipt.get("fact_instance_id") == source_id
                        and receipt.get("canonical_evidence") is True
                        for receipt in fixture.get("observation_receipts", [])
                        if isinstance(receipt, dict)
                    )
                    if rule.get("predicate") in ("any", fact.get("semantic_fact_id")) and rule.get("voter_predicate") == "canonical_observer" and observed:
                        expected_contributions.add((ballot_id, rule.get("id"), source_id))
            elif rule.get("source_layer") == "grievance":
                for source_id, grievance in grievance_by_id.items():
                    if rule.get("predicate") == "any" and rule.get("voter_predicate") == "supporter" and voter_id in grievance.get("supporter_ids", []):
                        expected_contributions.add((ballot_id, rule.get("id"), source_id))
            elif rule.get("source_layer") == "relationship":
                captain_id = challenge.get("captain_id") if isinstance(challenge, dict) else None
                for source_id, relationship in relationship_by_id.items():
                    if (
                        rule.get("predicate") == "captain_target"
                        and rule.get("voter_predicate") == "relationship_source"
                        and relationship.get("from_id") == voter_id
                        and relationship.get("to_id") == captain_id
                    ):
                        expected_contributions.add((ballot_id, rule.get("id"), source_id))
    sums: Dict[str, int] = {}
    contribution_ids: Set[Any] = set()
    stack_keys: Set[Tuple[Any, Any]] = set()
    grievance_ids = set(grievance_by_id)
    authored_contribution_tuples: List[Tuple[Any, Any, Any]] = []
    for contribution in contributions:
        if not isinstance(contribution, dict):
            errors.append(_pdiag("CONTRIBUTION_INVALID", fixture_id, "contribution", "expected object"))
            continue
        item = str(contribution.get("id", "contribution"))
        _closed_keys(contribution, set(rules.get("contribution_schema", {}).get("required", [])), set(), errors, fixture_id, item, "$.contributions[]")
        if contribution.get("id") in contribution_ids:
            errors.append(_pdiag("CONTRIBUTION_ID_DUPLICATE", fixture_id, item, "duplicate contribution"))
        contribution_ids.add(contribution.get("id"))
        rule = rule_by_id.get(contribution.get("rule_id"))
        if rule is None:
            errors.append(_pdiag("APPRAISAL_RULE_UNKNOWN", fixture_id, item, "unknown appraisal rule"))
            continue
        source_id = contribution.get("source_id")
        authored_contribution_tuples.append((contribution.get("ballot_id"), contribution.get("rule_id"), source_id))
        applicable = False
        if rule.get("source_layer") == "fact" and source_id in facts:
            applicable = rule.get("predicate") in ("any", facts[source_id].get("semantic_fact_id"))
        elif rule.get("source_layer") == "grievance" and source_id in grievance_ids:
            applicable = rule.get("predicate") == "any"
        elif rule.get("source_layer") == "relationship" and source_id in relationship_by_id:
            relationship = relationship_by_id[source_id]
            ballot = next(
                (candidate for candidate in fixture.get("ballots", []) if isinstance(candidate, dict) and candidate.get("id") == contribution.get("ballot_id")),
                {},
            )
            applicable = (
                rule.get("predicate") == "captain_target"
                and rule.get("voter_predicate") == "relationship_source"
                and relationship.get("from_id") == ballot.get("voter_id")
                and isinstance(challenge, dict)
                and relationship.get("to_id") == challenge.get("captain_id")
            )
        if not applicable:
            errors.append(_pdiag("APPRAISAL_RULE_INAPPLICABLE", fixture_id, item, f"source={source_id}"))
        expected_value = rule.get("value")
        if rule.get("value_formula") == "trust" and source_id in relationship_by_id:
            expected_value = relationship_by_id[source_id].get("trust")
        clamp = rule.get("clamp", {})
        if _is_int(expected_value):
            expected_value = max(clamp.get("minimum", expected_value), min(clamp.get("maximum", expected_value), expected_value))
        if contribution.get("value") != expected_value:
            errors.append(_pdiag("CONTRIBUTION_VALUE_MISMATCH", fixture_id, item, f"expected={expected_value}"))
        expected_repeat_key = f"{contribution.get('rule_id')}:{source_id}:{contribution.get('ballot_id')}"
        if contribution.get("repeat_stack_key") != expected_repeat_key:
            errors.append(_pdiag("CONTRIBUTION_REPEAT_KEY_MISMATCH", fixture_id, item, f"expected={expected_repeat_key}"))
        key = (contribution.get("ballot_id"), contribution.get("repeat_stack_key"))
        if key in stack_keys:
            errors.append(_pdiag("CONTRIBUTION_STACK_DUPLICATE", fixture_id, item, f"key={key}"))
        stack_keys.add(key)
        contribution_bounds = rules.get("contribution_schema", {}).get("bounds", {})
        if (
            not _is_int(contribution.get("value"))
            or not contribution_bounds.get("minimum", 1) <= contribution.get("value", 999) <= contribution_bounds.get("maximum", 0)
        ):
            errors.append(_pdiag("CONTRIBUTION_BOUNDS_INVALID", fixture_id, item, "each contribution must be integer -5..5"))
        if _is_int(contribution.get("value")):
            ballot_id = contribution.get("ballot_id")
            prior = sums.get(ballot_id, 0)
            raw_total = prior + contribution["value"]
            if raw_total < MIN_I64 or raw_total > MAX_I64:
                errors.append(_pdiag("BALLOT_BASE_OVERFLOW", fixture_id, str(ballot_id), "signed-64 accumulation overflowed before clamp"))
            sums[ballot_id] = raw_total
    if set(authored_contribution_tuples) != expected_contributions or len(authored_contribution_tuples) != len(expected_contributions):
        errors.append(_pdiag("CONTRIBUTION_SET_MISMATCH", fixture_id, "contributions", f"expected={sorted(str(value) for value in expected_contributions)}"))
    contribution_order = [
        (rule_by_id.get(item.get("rule_id"), {}).get("priority"), item.get("rule_id"), item.get("id"))
        for item in contributions if isinstance(item, dict)
    ]
    if contribution_order != sorted(contribution_order, key=lambda value: (value[0] if _is_int(value[0]) else MAX_I64, str(value[1]), str(value[2]))):
        errors.append(_pdiag("CONTRIBUTION_ORDER_INVALID", fixture_id, "contributions", "stable priority/rule/ID order required"))

    margins_value = fixture.get("margins")
    if not isinstance(margins_value, list):
        errors.append(_pdiag("MARGINS_INVALID", fixture_id, "margins", "expected array"))
    margins = margins_value if isinstance(margins_value, list) else []
    margin_by_id: Dict[str, Mapping[str, Any]] = {}
    margin_valid = True
    for index, margin in enumerate(margins):
        if not isinstance(margin, dict):
            margin_valid = False
            continue
        margin_id = margin.get("id")
        _closed_keys(margin, set(rules.get("margin_rule", {}).get("required", [])), set(), errors, fixture_id, str(margin_id), "$.margins[]")
        if not isinstance(margin_id, str) or margin_id in margin_by_id:
            margin_valid = False
        else:
            margin_by_id[margin_id] = margin
        if margin.get("stream") != rules.get("margin_rule", {}).get("stream") or margin.get("order") != index or margin.get("before_cursor") != index or margin.get("after_cursor") != index + 1:
            margin_valid = False
        if not _is_int(margin.get("value")) or not -1 <= margin.get("value", 99) <= 1:
            errors.append(_pdiag("MARGIN_VALUE_INVALID", fixture_id, str(margin_id), "margin must be integer -1..1"))
    if not margin_valid:
        errors.append(_pdiag("MARGIN_PROVENANCE_INVALID", fixture_id, "margins", "IDs and cursor provenance must be unique and ordered"))

    ballots_value = fixture.get("ballots")
    if not isinstance(ballots_value, list):
        errors.append(_pdiag("BALLOTS_INVALID", fixture_id, "ballots", "expected array"))
    ballots = ballots_value if isinstance(ballots_value, list) else []
    consumed: Set[str] = set()
    counts = {"definite_captain": 0, "definite_challenger": 0, "marginal": 0}
    captain_weight = challenger_weight = ballot_weight = 0
    marginal_ballot_ids: List[str] = []
    ballot_ids: Set[Any] = set()
    ballot_voters: Set[Any] = set()
    for ballot in ballots:
        if not isinstance(ballot, dict):
            errors.append(_pdiag("BALLOT_INVALID", fixture_id, "ballot", "expected object"))
            continue
        item = str(ballot.get("id", "ballot"))
        _closed_keys(ballot, set(rules.get("ballot_rule", {}).get("required", [])), set(), errors, fixture_id, item, "$.ballots[]")
        voter_id, weight = ballot.get("voter_id"), ballot.get("weight")
        if ballot.get("id") in ballot_ids:
            errors.append(_pdiag("BALLOT_ID_DUPLICATE", fixture_id, item, "ballot stable ID duplicated"))
        ballot_ids.add(ballot.get("id"))
        if voter_id in ballot_voters:
            errors.append(_pdiag("BALLOT_VOTER_DUPLICATE", fixture_id, item, f"voter={voter_id}"))
        ballot_voters.add(voter_id)
        if voter_id not in eligible or weight != eligible.get(voter_id):
            errors.append(_pdiag("BALLOT_ELIGIBILITY_INVALID", fixture_id, item, f"voter={voter_id}"))
        if _is_int(weight):
            ballot_weight += weight
        raw_base = sums.get(ballot.get("id"), 0)
        base_bounds = rules.get("ballot_rule", {}).get("base_score", {})
        base = max(base_bounds.get("minimum", raw_base), min(base_bounds.get("maximum", raw_base), raw_base))
        if ballot.get("base_score") != base:
            errors.append(_pdiag("CONTRIBUTION_TOTAL_MISMATCH", fixture_id, item, f"computed={base}"))
        classification = "definite_captain" if base >= 3 else "definite_challenger" if base <= -3 else "marginal"
        if ballot.get("classification") != classification:
            errors.append(_pdiag("BALLOT_CLASSIFICATION_INVALID", fixture_id, item, f"expected={classification}"))
        margin_id = ballot.get("margin_id")
        final = base
        if classification == "marginal":
            marginal_ballot_ids.append(item)
            margin = margin_by_id.get(margin_id)
            if margin is None or margin.get("ballot_id") != ballot.get("id"):
                errors.append(_pdiag("MARGINAL_MARGIN_REQUIRED", fixture_id, item, "exactly one matching margin required"))
            else:
                consumed.add(margin_id)
                if _is_int(margin.get("value")):
                    final += margin["value"]
        elif margin_id is not None:
            errors.append(_pdiag("NON_MARGINAL_MARGIN_INVALID", fixture_id, item, "definite ballot cannot consume margin"))
        if ballot.get("final_score") != final:
            errors.append(_pdiag("BALLOT_FINAL_SCORE_INVALID", fixture_id, item, f"computed={final}"))
        choice = "captain" if (classification == "definite_captain" or classification == "marginal" and final >= 1) else "challenger"
        if ballot.get("choice") != choice:
            errors.append(_pdiag("BALLOT_CHOICE_INVALID", fixture_id, item, f"expected={choice}"))
        if _is_int(weight):
            counts[classification] += weight
            if choice == "captain":
                captain_weight += weight
            else:
                challenger_weight += weight
    if set(margin_by_id) != consumed or [margin_by_id[mid].get("ballot_id") for mid in margin_by_id] != sorted(marginal_ballot_ids):
        errors.append(_pdiag("MARGIN_PROVENANCE_INVALID", fixture_id, "margins", "one margin per marginal ballot in stable ballot-ID order"))
    if isinstance(electorate, dict) and ballot_weight != electorate.get("eligible_weight"):
        errors.append(_pdiag("BALLOT_WEIGHT_MISMATCH", fixture_id, "ballots", f"computed={ballot_weight}"))
    missing_voters = set(eligible) - ballot_voters
    extra_voters = ballot_voters - set(eligible)
    if missing_voters:
        errors.append(_pdiag("BALLOT_VOTER_MISSING", fixture_id, "ballots", f"voters={sorted(missing_voters)}"))
    if extra_voters:
        errors.append(_pdiag("BALLOT_ELIGIBILITY_INVALID", fixture_id, "ballots", f"unexpected voters={sorted(str(value) for value in extra_voters)}"))

    expected_forecast = {"captain_min": counts["definite_captain"], "captain_max": counts["definite_captain"] + counts["marginal"], "challenger_min": counts["definite_challenger"], "challenger_max": counts["definite_challenger"] + counts["marginal"]}
    if isinstance(fixture.get("forecast"), dict):
        _closed_keys(fixture["forecast"], set(rules.get("forecast_rule", {}).get("required", [])), set(), errors, fixture_id, "forecast", "$.forecast")
    if fixture.get("forecast") != expected_forecast:
        errors.append(_pdiag("FORECAST_MISMATCH", fixture_id, "forecast", f"computed={expected_forecast}"))
    resolution = fixture.get("resolution")
    losing_vote = False
    if not isinstance(resolution, dict):
        errors.append(_pdiag("VOTE_RESOLUTION_INVALID", fixture_id, "resolution", "expected object"))
    else:
        _closed_keys(resolution, set(rules.get("resolution_rule", {}).get("required", [])), set(), errors, fixture_id, "resolution", "$.resolution")
        completed = resolution.get("completed_formal_vote") is True
        if not completed:
            errors.append(_pdiag("VOTE_RESOLUTION_INVALID", fixture_id, "resolution", "non-deferred vote must be a completed formal vote"))
        expected_winner = "challenger" if challenger_weight > captain_weight else "captain"
        if resolution != {"captain_weight": captain_weight, "challenger_weight": challenger_weight, "winner": expected_winner, "tie_policy": "captain_retained", "completed_formal_vote": resolution.get("completed_formal_vote")}:
            errors.append(_pdiag("VOTE_RESOLUTION_INVALID", fixture_id, "resolution", f"expected winner={expected_winner} totals={captain_weight}/{challenger_weight}"))
        losing_vote = completed and expected_winner == "challenger"
    explanation = fixture.get("explanation")
    if isinstance(explanation, dict):
        expected_exclusions = electorate.get("excluded_members", []) if isinstance(electorate, dict) else []
        expected_resolution_line = None
        if isinstance(resolution, dict):
            expected_resolution_line = "deposed_by_vote" if losing_vote else "captain_retained"
        if (
            explanation.get("forecast") != fixture.get("forecast")
            or explanation.get("contribution_lines") != [item.get("id") for item in contributions if isinstance(item, dict)]
            or explanation.get("margin_provenance") != [margin.get("id") for margin in margins if isinstance(margin, dict)]
            or explanation.get("electorate_exclusions") != expected_exclusions
            or explanation.get("resolution_line") != expected_resolution_line
        ):
            errors.append(_pdiag("EXPLANATION_PROVENANCE_INVALID", fixture_id, "explanation", "derived lines must cover contributions, forecast, and margins"))
    if locked_result is not None:
        expected_captain, expected_challenger, expected_winner, expected_forecast, expected_margins = locked_result
        authored_margins = [margin.get("value") for margin in margins if isinstance(margin, dict)]
        authored_bases = {
            ballot.get("voter_id"): ballot.get("base_score")
            for ballot in ballots if isinstance(ballot, dict)
        }
        ballot_id_by_voter = {
            ballot.get("voter_id"): ballot.get("id")
            for ballot in ballots if isinstance(ballot, dict)
        }
        derived_appraisal_outputs = [
            sums.get(ballot_id_by_voter.get(voter_id), 0)
            for voter_id in EXPECTED_LOCKED_VOTE_BASES.get(fixture_id, {})
        ]
        golden = fixture.get("golden") if isinstance(fixture.get("golden"), dict) else {}
        if golden.get("appraisal_outputs") != derived_appraisal_outputs:
            errors.append(_pdiag("APPRAISAL_OUTPUT_MISMATCH", fixture_id, "golden", "appraisal outputs must recompute from source-derived contributions"))
        if (
            authored_bases != EXPECTED_LOCKED_VOTE_BASES.get(fixture_id, {})
            or fixture.get("forecast") != expected_forecast
            or not isinstance(resolution, dict)
            or resolution.get("captain_weight") != expected_captain
            or resolution.get("challenger_weight") != expected_challenger
            or resolution.get("winner") != expected_winner
            or authored_margins != expected_margins
        ):
            errors.append(_pdiag("LOCKED_VOTE_OUTCOME_MISMATCH", fixture_id, "resolution", "locked ballot matrix differs"))
        emitted = golden.get("emitted_facts")
        final_event = golden.get("ordered_events", [])[-1] if isinstance(golden.get("ordered_events"), list) and golden.get("ordered_events") else {}
        expected_semantic = "CaptainDeposedByVote" if losing_vote else "CaptaincyVoteResolved"
        vote_number = fixture_id.rsplit(".", 1)[-1].split("_", 1)[0]
        expected_fact_id = f"politics.fact.v{vote_number}.deposed_by_vote" if losing_vote else f"politics.fact.v{vote_number}.captain_retained"
        vote_fact = emitted[0] if isinstance(emitted, list) and len(emitted) == 1 and isinstance(emitted[0], dict) else None
        if (
            not isinstance(vote_fact, dict)
            or vote_fact.get("id") != expected_fact_id
            or vote_fact.get("semantic_fact_id") != expected_semantic
            or vote_fact.get("source_event_id") != final_event.get("id")
            or vote_fact.get("source_sequence") != final_event.get("seq")
            or vote_fact.get("watch") != final_event.get("watch")
            or vote_fact.get("actor_id") != challenge.get("challenger_id")
            or vote_fact.get("subject_id") != challenge.get("captain_id")
            or vote_fact.get("causation_id") != challenge.get("id")
            or vote_fact.get("severity") != (5 if losing_vote else 3)
        ):
            errors.append(_pdiag("EMITTED_FACT_BINDING_INVALID", fixture_id, "resolution", "vote fact must bind final event, challenge, result, and loss"))
    errors.extend(_politics_loss_errors(fixture, fixture_id, losing_vote))
    return sorted(set(errors))


def _repository_root() -> Path:
    return Path(__file__).resolve().parents[1]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=_repository_root())
    args = parser.parse_args(argv)
    root = args.root.resolve()
    rules_path = root / "prototypes" / "economy" / "ledger-rules.json"
    diagnostics = verify_ledger_rules(rules_path)
    economy_paths = sorted((root / "prototypes" / "economy" / "fixtures").glob("*.json"))
    rules, load_errors = _load_json(rules_path)
    diagnostics.extend(load_errors)
    if isinstance(rules, dict):
        for fixture_path in economy_paths:
            diagnostics.extend(verify_ledger_fixture(fixture_path, rules))
    politics_rules_path = root / "prototypes" / "politics" / "politics-rules.json"
    politics_rule_errors = verify_politics_rules(politics_rules_path)
    diagnostics.extend(politics_rule_errors)
    politics_rules, politics_load_errors = _load_json(politics_rules_path)
    diagnostics.extend(politics_load_errors)
    politics_directories = (
        root / "prototypes" / "politics" / "grievance-fixtures",
        root / "prototypes" / "politics" / "vote-fixtures",
    )
    expected_politics_names = {
        "grievance-fixtures": {
            "001_injury_compensation_resolved.json", "002_broken_promise_escalates.json",
            "003_retreat_shared_petition.json", "004_articles_violation_challenge.json",
            "005_rumor_without_evidence_rejected.json",
        },
        "vote-fixtures": {
            "001_clear_captain_victory.json", "002_clear_deposition.json",
            "003_marginal_seeded_vote.json", "004_articles_coalition_vote.json",
            "005_combat_deferred_vote.json",
        },
    }
    politics_paths = [
        path for directory in politics_directories if directory.exists()
        for path in sorted(directory.glob("*.json"))
    ]
    politics_count = len(politics_paths)
    grievance_count = sum(path.parent.name == "grievance-fixtures" for path in politics_paths)
    vote_count = sum(path.parent.name == "vote-fixtures" for path in politics_paths)
    for directory in politics_directories:
        actual = {path.name for path in directory.glob("*.json")} if directory.exists() else set()
        if actual != expected_politics_names[directory.name]:
            diagnostics.append(f"[POLITICS_FIXTURE_SET_INVALID] fixture={directory} transaction=discovery exact five-file set required")
    source_catalog: Dict[str, Mapping[str, Any]] = {}
    if isinstance(politics_rules, dict) and not politics_rule_errors and not politics_load_errors:
        source_catalog, catalog_errors = build_politics_source_catalog(root, politics_rules)
        diagnostics.extend(catalog_errors)
        for fixture_path in politics_paths:
            if fixture_path.parent.name == "grievance-fixtures":
                diagnostics.extend(verify_grievance_fixture(fixture_path, politics_rules, source_catalog))
            else:
                diagnostics.extend(verify_vote_fixture(fixture_path, politics_rules, source_catalog))
    diagnostics = sorted(set(diagnostics))
    if diagnostics:
        print(
            f"M0 Week 2 verification failed: {len(economy_paths)} economy fixtures, {politics_count} politics fixtures, {len(diagnostics)} diagnostics"
        )
        for diagnostic in diagnostics:
            print(diagnostic, file=sys.stderr)
        return 1
    print(f"M0 Week 2 verification passed: {len(economy_paths)} economy fixtures, {grievance_count} grievance fixtures, {vote_count} vote fixtures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
