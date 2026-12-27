#!/usr/bin/env python3
"""Dependency-free verification for M0 Week 3 Article artifacts."""

from __future__ import annotations

import argparse
import copy
import json
import re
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
    ["ballot_ready", "withdrawn"],
]

UNRESOLVED_STAGES = ["drafted", "debated", "ballot_ready"]
CAPTAIN_ID = "captain.player"
NAMED_CREW = ["crew.baptiste", "crew.cole", "crew.mercer", "crew.rooke", "crew.shaw"]
COHORT_IDS = ["cohort.artisans", "cohort.deckhands", "cohort.gunners"]
VOTER_IDS = [
    "crew.mercer",
    "crew.shaw",
    "crew.baptiste",
    "crew.cole",
    "crew.rooke",
    "cohort.deckhands",
    "cohort.gunners",
    "cohort.artisans",
]

CLAIMANT_ROLES = {
    "captain.player": ("captain", "captain.personal_share"),
    "cohort.artisans": ("artisans", "crew.distributed_shares"),
    "cohort.deckhands": ("deckhands", "crew.distributed_shares"),
    "cohort.gunners": ("gunners", "crew.distributed_shares"),
    "crew.baptiste": ("officer", "crew.distributed_shares"),
    "crew.cole": ("officer", "crew.distributed_shares"),
    "crew.mercer": ("quartermaster", "crew.distributed_shares"),
    "crew.rooke": ("officer", "crew.distributed_shares"),
    "crew.shaw": ("officer", "crew.distributed_shares"),
}
REQUIRED_CLAIMANTS = {CAPTAIN_ID, *COHORT_IDS}
SHARE_ROLES = {"captain", "quartermaster", "officer", "deckhands", "gunners", "artisans"}
FIXED_ROLE_UNITS = {"quartermaster": 3, "officer": 2, "deckhands": 10, "gunners": 7, "artisans": 5}
CAPTAIN_UNITS = {"minimum": 3, "maximum": 6}
RESERVE_POLICY = {"minimum": 500, "maximum": 2500}
INJURY_GRADES = ["treatment", "incapacitation", "permanent_loss"]

MAJORITY_FORMULAS = {
    "strict_yes": {"side": "yes_weight", "side_multiplier": 2, "comparison": "greater_than", "eligible_multiplier": 1},
    "two_thirds_yes": {"side": "yes_weight", "side_multiplier": 3, "comparison": "greater_than_or_equal", "eligible_multiplier": 2},
    "strict_challenger": {"side": "challenger_weight", "side_multiplier": 2, "comparison": "greater_than", "eligible_multiplier": 1},
}

ARTICLE_PROPOSAL_KEYS = {
    "proposal_id",
    "proposer_id",
    "stage",
    "change_kind",
    "proposed_definition_id",
    "replaced_article_instance_id",
    "captain_position",
}

HOOK_OWNERS = {
    "economy.reserve_rule": "prize_and_common_stock",
    "economy.injury_compensation_rule": "welfare_and_compensation",
    "politics.electorate_rule": "offices_and_votes",
    "command.flagship_change_rule": "command_and_ship",
    "conduct.discipline_rule": "conduct_and_discipline",
}

HOOK_PAYLOAD_FIELDS = {
    "economy.reserve_rule": ["reserve_basis_points", "role_share_units"],
    "economy.injury_compensation_rule": ["eligible_injuries", "compensation_units"],
    "politics.electorate_rule": ["electorate_rule", "adoption_majority_rule", "challenge_majority_rule", "adoption_margin"],
    "command.flagship_change_rule": [
        "immediate_danger_authority",
        "ordinary_attack_authority",
        "pursuit_authority",
        "flagship_change_authority",
    ],
    "conduct.discipline_rule": ["action_id", "enforcement", "severity", "visibility_rule", "restitution_demand"],
}

PUNISHMENT_ACTION = "irreversible_punishment_without_quartermaster_concurrence"
QUARTERMASTER_ID = "crew.mercer"
CONTENT_OPTION_TAG = {
    "field": "article_action",
    "where": ["events", "crew_scenes"],
    "required": False,
    "mandatory_on": "every option that carries out a punishment that cannot be undone, such as hanging, marooning or maiming",
    "allowed_values": [PUNISHMENT_ACTION],
    "untagged_always_open_option_required": True,
    "article_offered_when_tagged_options_at_least": 1,
}

# Who learns of a breach first hand. Witnesses are people, not offices.
ACTION_WITNESSES = {
    "conceal_prize": {"pick": "first_available", "candidates": ["crew.rooke", "crew.mercer"]},
    "bribe_from_chest": {"pick": "all_available", "candidates": ["crew.mercer", "crew.rooke"]},
}
CREW_STATUS = {"healthy", "wounded", "incapacitated", "missing", "dead", "departed"}
WITNESS_UNAVAILABLE_STATUS = ["dead", "missing", "departed"]

# How the code recognises each action. The contact table below is the closed form of the first two rows.
ACTION_DETECTION = {
    "ordinary_attack": "ChooseContactOrder order=engage",
    "pursuit": "ChooseContactOrder order=pursue, or order=signal while the contact stance is quarry",
    "flagship_change": "ReplaceFlagship",
    "conceal_prize": "fact.concealment_exposed",
    "bribe_from_chest": "fact.bribe_from_chest",
    PUNISHMENT_ACTION: "content option whose article_action is this ID",
}
CONTACT_ORDERS = ["avoid", "shadow", "signal", "pursue", "engage", "buy_off"]
CONTACT_STANCES = ["quarry", "wary", "hunter"]
CONTACT_ORDER_ACTIONS = {
    ("engage", "quarry"): "ordinary_attack",
    ("engage", "wary"): "ordinary_attack",
    ("engage", "hunter"): "ordinary_attack",
    ("pursue", "quarry"): "pursuit",
    ("signal", "quarry"): "pursuit",
}
ALWAYS_LEGAL_ORDER = {"quarry": "avoid", "wary": "avoid", "hunter": "engage"}
ACTION_REQUEST_KEYS = {"game_command", "order", "contact_stance", "article_action"}
BRIBE_FACT = "fact.bribe_from_chest"
# run.json, the last division of a settlement. Contract 9.1: an Article that passes later never changes an open account.
OPEN_ACCOUNT_RULE = "keeps the Articles snapshot it locked"
# Contract 5.3: the crew looks at Fairness after the division, so the sale and the division have a waiting state of their own.
PORT_ACCOUNT_STATE = "PortAccountPending"
PORT_ACCOUNT_COMMANDS = ["SellCargo", "ChooseDivisionStance", "FinishPortSales"]
# The line of 07 that lists what PortActionPending accepts, and what it may never list again.
PORT_COMMAND_LINE = "- **Liman komutları:**"
CLOSED_AFTER_CREW_PROPOSAL = ("SellCargo", "ChooseDivisionStance")
# Contract 9.1: the sentence that opens an account names all of these itself, because the sentences behind it repeat the words;
# the rest of the rule says what happens to goods left over, to found equipment, and what never opens one.
ACCOUNT_OPENING = "first prize"
ACCOUNT_OPENING_WORDS = ("cargo", "wage", "snapshot")
ACCOUNT_RULE_WORDS = ("unsold", "equipment", "event")
# Contract 9.1: a wage opens an account, so a purse can be hidden from a wage as well as from a sale.
CONCEAL_GUARD = "conceal is legal only"
CONCEAL_GUARD_INCOME = "sale or wage"
# Contract 9.1 and the economy contract: the order at the account table before the reserve.
PAYMENT_ORDER_WORDS = ("fees", "debt", "claim")
# Contract 6.2: the fact that carries each price of the captain's word.
POSITION_FACTS = {"support_own_loss": "fact.backed_a_smaller_share", "support_own_gain": "fact.backed_a_larger_share"}
PORT_ORDER_BEFORE_ACTIONS = ("sell cargo", "division stance", "crew scene", "article proposal", "captain actions")
BRIBE_SOURCES = [
    {"source": "port_action.bribe_official", "paid_by": "UsePortService payer", "is_bribe": True},
    {"source": "ChooseContactOrder order=buy_off", "paid_by": "ChooseContactOrder payer", "is_bribe": True},
    {"source": "recovery.arrested pay_the_magistrate", "paid_by": "company", "is_bribe": True},
    {"source": f"content option that carries {BRIBE_FACT}", "paid_by": "company", "is_bribe": True},
    {"source": "port_action.silence_witness", "paid_by": "UsePortService payer", "is_bribe": False},
]
CREW_PROPOSAL_TEXT = {
    "checked_at": "once per port call, after the guaranteed crew scene and Rooke's silence check behind it have ended, and before the captain's port actions open",
    "port_call_count": "the stay in the first port before the first voyage is port call 1; the origin is not a port call",
    "run_count": "ArticleProposed events of this run whose proposer_id is a named crew member",
}
CREW_PROPOSAL_BASIS_KEYS = {"port_call_number", "fairness", "crew_proposals_so_far"}

# prototypes/foundation/politics.json holds these blocks; the tests compare the two.
VOTE_BLOCKS = {
    "crew.mercer": 3,
    "crew.shaw": 2,
    "crew.baptiste": 2,
    "crew.cole": 2,
    "crew.rooke": 2,
    "cohort.deckhands": 10,
    "cohort.gunners": 7,
    "cohort.artisans": 5,
}
SHIP_CREW_LIMIT = 48
COHORT_WEIGHT = {
    "formula": "max(1, ceil(vote_blocks * crew_aboard / divisor))",
    "divisor": SHIP_CREW_LIMIT,
    "divisor_note": "the base value of ship_limits.crew in economy.json; equipment and a change of flagship never move it",
}
POSITION_PRICE_APPLIED_AT = "after the ballot is counted; a refused ballot costs nothing"
BALLOT_BASIS_KEYS = {"crew_aboard", "voter_trust", "last_captain_breach_watch"}

ARTICLE_EVENT_FIELDS = ["event_id", "sequence", "watch", "revision_id", "article_instance_id", "kind", "transaction_id"]
ARTICLE_EVENT_EXTRA_FIELDS: Dict[str, List[str]] = {
    "ArticleSetFounded": [],
    "ArticleProposed": ["proposal_id", "proposer_id", "change_kind", "proposed_definition_id"],
    "ArticleProposalWithdrawn": ["proposal_id", "reason"],
    "ArticleBallotResolved": [
        "proposal_id",
        "vote_id",
        "proposed_definition_id",
        "captain_position",
        "eligible_weight",
        "yes_weight",
        "no_weight",
        "majority_rule",
        "outcome",
    ],
    "ArticleInstanceAdopted": [],
    "ArticleSetChanged": [],
    "ArticleViolationRecorded": ["fact_instance_id"],
}
WITHDRAWAL_REASONS = ["captain_withdrew", "port_departure", "ballot_refused"]
VIOLATION_FIXED_VALUES = {
    "schema_version": 2,
    "semantic_fact_id": "ArticleViolationRecorded",
    "source_system": "articles",
    "source_sequence": None,
    "actor_id": CAPTAIN_ID,
}
RECEIPT_FIELDS = [
    "id",
    "fact_instance_id",
    "observer_id",
    "channel",
    "delivery_watch",
    "source_id",
    "source_receipt_id",
    "player_visible",
    "fidelity",
    "claim",
    "canonical_evidence",
]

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
    "catalog_files",
    "categories",
    "proposal_lifecycle",
    "article_proposal_schema",
    "surfaces",
    "boundary_surfaces",
    "change_kinds",
    "stances",
    "ballots",
    "majority_rules",
    "majority_formulas",
    "adoption_threshold_source",
    "ballot_derivation",
    "position_effects",
    "crew_proposals",
    "cooldown_completed_watches",
    "maximum_ballots_per_port_call",
    "blocker_stages",
    "integer_bounds",
    "share_policy",
    "claimant_roles",
    "electorate_identities",
    "hooks",
    "enforcement_modes",
    "visibility_rules",
    "officer_concurrence",
    "article_actions",
    "bribe_sources",
    "content_option_tag",
    "article_event_schema",
    "violation_fact_schema",
    "article_set_snapshot_schema",
    "economy_projection_schema",
    "injury_projection_schema",
    "politics_projection_schema",
    "player_messages",
    "diagnostic_precedence",
    "rng",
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
    "ARTICLE_TEXT_INVALID",
    "ARTICLE_ECONOMY_MISMATCH",
    "ARTICLE_CONFLICT_MATRIX_INVALID",
    "ARTICLE_SET_INVALID",
    "ARTICLE_SET_INCOMPLETE",
    "ARTICLE_HOOK_COLLISION",
    "ARTICLE_CAPABILITY_UNSATISFIED",
    "ARTICLE_ADOPTION_INPUT_INVALID",
    "ARTICLE_ADOPTION_ID_INVALID",
    "ARTICLE_ADOPTION_SET_INVALID",
    "ARTICLE_ADOPTION_BLOCKED",
    "ARTICLE_ADOPTION_PORT_LIMIT",
    "ARTICLE_ADOPTION_TARGET_INVALID",
    "ARTICLE_ADOPTION_LINEAGE_INVALID",
    "ARTICLE_PROPOSAL_MISMATCH",
    "ARTICLE_POSITION_INVALID",
    "ARTICLE_ADOPTION_COOLDOWN",
    "ARTICLE_SET_CONFLICT",
    "ARTICLE_ADOPTION_ELECTORATE_INVALID",
    "ARTICLE_SNAPSHOT_INVALID",
    "ARTICLE_TERM_SOURCE_INVALID",
    "ARTICLE_PROJECTION_CONTEXT_INVALID",
    "ARTICLE_PROJECTION_ID_INVALID",
    "ARTICLE_PROJECTION_BINDING_INVALID",
    "ARTICLE_PROJECTION_SOURCE_INVALID",
    "ARTICLE_PROJECTION_ROSTER_INVALID",
    "ARTICLE_PROJECTION_MISMATCH",
    "ARTICLE_ELECTORATE_INVALID",
    "ARTICLE_VIOLATION_INVALID",
    "ARTICLE_VIOLATION_ID_INVALID",
    "ARTICLE_VIOLATION_MISMATCH",
    "ARTICLE_RECEIPT_INVALID",
    "ARTICLE_ACTION_INVALID",
    "ARTICLE_HARD_GUARD",
    "ARTICLE_INTEGRATION_INVALID",
    "ARTICLE_FIXTURE_INVALID",
    "ARTICLE_REPOSITORY_ARTIFACT_MISSING",
    "ARTICLE_REPOSITORY_COUNT_INVALID",
]

LATER_REPOSITORY_ARTIFACTS = [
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

# The two records that close the gate, and the five roles that sign it.
GATE_AUDIT = "docs/playtests/m0-week-3-articles-audit.md"
GATE_SCORECARD = "docs/production/m0-week-3-scorecard.md"
GATE_ROLES = ["Game Director", "Systems/Combat Designer", "Technical Director", "QA", "Producer"]
GATE_PLACEHOLDER = re.compile(r"@[A-Za-z0-9_]+@|\b(?:TBD|TODO)\b")
GATE_OPEN_BOX = re.compile(r"\s*(?:[-*+]|[0-9]+[.)])\s+\[\s*\](?!\()")
# The verdict is the whole word: it ends the line or a stop or a dash follows. "APPROVE WITH CONDITIONS" is not one.
GATE_APPROVED = re.compile(r"APPROVE\s*(?:$|[.\u2014\u2013-])")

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

# A company may always vote its way back, so every amendment has a return pair.
AMENDMENT_SUCCESSORS = [
    {"from_definition_id": source, "to_definition_id": target}
    for left, right in (
        ("article.prize.equal_hands.v1", "article.prize.deep_chest.v1"),
        ("article.welfare.fixed_claims.v1", "article.welfare.generous_claims.v1"),
        ("article.governance.whole_company.v1", "article.governance.entrenched.v1"),
    )
    for source, target in ((left, right), (right, left))
]

CROSS_CATEGORY_CONFLICTS = [
    ["article.command.captains_danger.v1", "article.governance.entrenched.v1"],
    ["article.command.council_before_action.v1", "article.prize.captains_risk.v1"],
]

CATALOG_ROOT_KEYS = {
    "schema_version",
    "known_capabilities",
    "category_names",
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
    "enforcement",
    "violation_action",
    "capabilities_provided",
    "capabilities_required",
    "display",
    "voter_leanings",
    "hooks",
}

DISPLAY_LENGTHS = {"name": 30, "text": 140, "effect": 130}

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
    "article.prize.captains_risk.v1": ("article.lineage.captains_risk", "prize_and_common_stock", "economy.reserve_rule"),
    "article.welfare.fixed_claims.v1": ("article.lineage.welfare_claims", "welfare_and_compensation", "economy.injury_compensation_rule"),
    "article.welfare.generous_claims.v1": ("article.lineage.welfare_claims", "welfare_and_compensation", "economy.injury_compensation_rule"),
    "article.governance.whole_company.v1": ("article.lineage.company_governance", "offices_and_votes", "politics.electorate_rule"),
    "article.governance.entrenched.v1": ("article.lineage.company_governance", "offices_and_votes", "politics.electorate_rule"),
    "article.command.captains_danger.v1": ("article.lineage.captain_command", "command_and_ship", "command.flagship_change_rule"),
    "article.command.council_before_action.v1": ("article.lineage.council_command", "command_and_ship", "command.flagship_change_rule"),
    "article.discipline.no_concealed_prize.v1": ("article.lineage.prize_honesty", "conduct_and_discipline", "conduct.discipline_rule"),
    "article.discipline.measured_punishment.v1": ("article.lineage.measured_discipline", "conduct_and_discipline", "conduct.discipline_rule"),
    "article.discipline.chest_buys_no_favour.v1": ("article.lineage.chest_honesty", "conduct_and_discipline", "conduct.discipline_rule"),
}

EXPECTED_HOOK_PAYLOADS = {
    "article.prize.equal_hands.v1": {"reserve_basis_points": 1000, "role_share_units": {"captain": 4, **FIXED_ROLE_UNITS}},
    "article.prize.deep_chest.v1": {"reserve_basis_points": 2500, "role_share_units": {"captain": 3, **FIXED_ROLE_UNITS}},
    "article.prize.captains_risk.v1": {"reserve_basis_points": 500, "role_share_units": {"captain": 6, **FIXED_ROLE_UNITS}},
    "article.welfare.fixed_claims.v1": {"eligible_injuries": ["treatment", "incapacitation", "permanent_loss"], "compensation_units": [5, 15, 30]},
    "article.welfare.generous_claims.v1": {"eligible_injuries": ["treatment", "incapacitation", "permanent_loss"], "compensation_units": [8, 20, 40]},
    "article.governance.whole_company.v1": {"electorate_rule": "eligible_named_and_cohort_members", "adoption_majority_rule": "strict_yes", "challenge_majority_rule": "strict_challenger", "adoption_margin": None},
    "article.governance.entrenched.v1": {"electorate_rule": "eligible_named_and_cohort_members", "adoption_majority_rule": "two_thirds_yes", "challenge_majority_rule": "strict_challenger", "adoption_margin": None},
    "article.command.captains_danger.v1": {"immediate_danger_authority": "captain", "ordinary_attack_authority": "captain", "pursuit_authority": "captain", "flagship_change_authority": "captain"},
    "article.command.council_before_action.v1": {"immediate_danger_authority": "captain", "ordinary_attack_authority": "eligible_officer_concurrence", "pursuit_authority": "eligible_officer_concurrence", "flagship_change_authority": "eligible_officer_concurrence"},
    "article.discipline.no_concealed_prize.v1": {"action_id": "conceal_prize", "enforcement": "breachable", "severity": 3, "visibility_rule": "public", "restitution_demand": "typed_no_obligation"},
    "article.discipline.measured_punishment.v1": {"action_id": "irreversible_punishment_without_quartermaster_concurrence", "enforcement": "hard_guard", "severity": None, "visibility_rule": None, "restitution_demand": None},
    "article.discipline.chest_buys_no_favour.v1": {"action_id": "bribe_from_chest", "enforcement": "breachable", "severity": 2, "visibility_rule": "witnesses_only", "restitution_demand": "typed_no_obligation"},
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

SEMANTIC_TERM_FIELDS = {
    "command.flagship_change_authority": ["flagship_change_authority"],
    "command.immediate_danger_authority": ["immediate_danger_authority"],
    "command.ordinary_attack_authority": ["ordinary_attack_authority"],
    "command.pursuit_authority": ["pursuit_authority"],
    "conduct.discipline_enforcement": HOOK_PAYLOAD_FIELDS["conduct.discipline_rule"],
    "economy.claimant_role_share_units": ["role_share_units"],
    "economy.injury_compensation_units": ["compensation_units"],
    "economy.injury_eligible_injuries": ["eligible_injuries"],
    "economy.reserve_basis_points": ["reserve_basis_points"],
    "politics.adoption_electorate_rule": ["electorate_rule"],
    "politics.adoption_majority_rule": ["adoption_majority_rule"],
    "politics.challenge_electorate_rule": ["electorate_rule"],
    "politics.challenge_majority_rule": ["challenge_majority_rule"],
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

INJURY_CONTEXT_KEYS = {
    "schema_version",
    "injury_terms_id",
    "boundary_occurrence_id",
    "captured_watch",
    "article_snapshot_id",
    "article_set_revision_id",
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
    return f"[{code}] fixture=article-rules transaction=rules detail={detail}"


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
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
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


def _same_json(left: Any, right: Any) -> bool:
    """Equal as JSON: Python holds True == 1, the contract (section 11) does not."""
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def _items(value: Any) -> List[Any]:
    """The items of a JSON array, or nothing when the value is of another type."""
    return value if isinstance(value, list) else []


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
        if not _closed_keys(hook, {"id", "owner_category", "payload_fields"}, "ARTICLE_HOOK_INVALID", path, errors):
            continue
        hook_id = hook["id"]
        owner = hook["owner_category"]
        if not _nonempty_string(hook_id) or hook_id not in HOOK_OWNERS or HOOK_OWNERS.get(hook_id) != owner:
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path} unknown hook or owner"))
            continue
        if hook["payload_fields"] != HOOK_PAYLOAD_FIELDS[hook_id]:
            errors.append(_diagnostic("ARTICLE_HOOK_INVALID", f"path={path}.payload_fields closed list differs"))
        if hook_id in found:
            errors.append(_diagnostic("ARTICLE_ID_DUPLICATE", f"path={path}.id id={hook_id}"))
        found[hook_id] = owner
    if found != HOOK_OWNERS:
        errors.append(_diagnostic("ARTICLE_HOOK_INVALID", "path=$.hooks closed hook ownership differs"))
    return found


def _bilingual(value: Any) -> bool:
    return (
        isinstance(value, dict)
        and set(value) == {"tr", "en"}
        and all(isinstance(text, str) and text.strip() == text and text for text in value.values())
    )


def _integer(value: Any, minimum: int, maximum: int) -> bool:
    return type(value) is int and minimum <= value <= maximum


def _validate_schemas(rules: Dict[str, Any], errors: List[str]) -> None:
    """Compare every closed shape and rule-bearing block with the locked value."""
    expected: Dict[str, Any] = {
        "catalog_files": {
            "definitions": "article-definitions.json",
            "conflict_matrix": "conflict-matrix.json",
        },
        "article_proposal_schema": {
            "state_key": "article_proposal",
            "required": [
                "proposal_id",
                "proposer_id",
                "stage",
                "change_kind",
                "proposed_definition_id",
                "replaced_article_instance_id",
                "captain_position",
            ],
            "unresolved_stages": UNRESOLVED_STAGES,
            "maximum_unresolved": 1,
            "complete_set_validated_at": ["draft", "ballot"],
            "lapses_at": "port_departure",
        },
        "majority_formulas": MAJORITY_FORMULAS,
        "adoption_threshold_source": {
            "article_ballot": "adoption_majority_rule of the offices_and_votes Article in the revision named by the electorate",
            "captaincy_challenge": "majority_rule of the leased politics projection",
            "adoption_margin": None,
        },
        "share_policy": {
            "unit": "one share unit is one share block of prototypes/foundation/economy.json",
            "fixed_role_units": FIXED_ROLE_UNITS,
            "captain_units": CAPTAIN_UNITS,
            "reserve_basis_points": RESERVE_POLICY,
        },
        "claimant_roles": [
            {"claimant_id": claimant, "role": role, "destination_account_id": destination}
            for claimant, (role, destination) in CLAIMANT_ROLES.items()
        ],
        "electorate_identities": {
            "named_voters": NAMED_CREW,
            "cohorts": COHORT_IDS,
            "excluded_reasons": ["dead", "missing", "incapacitated", "ineligible"],
            "captain_votes": False,
        },
        "article_event_schema": {
            "required": ARTICLE_EVENT_FIELDS,
            "kinds": list(ARTICLE_EVENT_EXTRA_FIELDS),
            "ballot_required": ARTICLE_EVENT_EXTRA_FIELDS["ArticleBallotResolved"],
            "proposed_required": ARTICLE_EVENT_EXTRA_FIELDS["ArticleProposed"],
            "withdrawn_required": ARTICLE_EVENT_EXTRA_FIELDS["ArticleProposalWithdrawn"],
            "withdrawal_reasons": WITHDRAWAL_REASONS,
            "violation_required": ARTICLE_EVENT_EXTRA_FIELDS["ArticleViolationRecorded"],
        },
        "violation_fact_schema": {
            "event": "ArticleViolationRecorded",
            "record": "PoliticalFactInstanceV2",
            "required": [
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
            ],
            "fixed_values": VIOLATION_FIXED_VALUES,
            "witness_unavailable_status": WITNESS_UNAVAILABLE_STATUS,
            "receipt_observers": ["witness_ids", CAPTAIN_ID],
            "receipt_required": RECEIPT_FIELDS,
        },
        "bribe_sources": BRIBE_SOURCES,
        "content_option_tag": CONTENT_OPTION_TAG,
        "article_set_snapshot_schema": {
            "name": "ArticleSetSnapshotV1",
            "required": [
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
            ],
            "resolved_hook_required": [
                "article_instance_id",
                "article_definition_id",
                "category",
                "hook_kind",
                "hook_index",
                "payload",
            ],
            "term_source_required": [
                "term_source_id",
                "semantic_term_id",
                "article_instance_id",
                "article_definition_id",
                "hook_index",
            ],
            "semantic_terms": [
                {"semantic_term_id": term, "hook_kind": SEMANTIC_TERM_HOOKS[term], "payload_fields": fields}
                for term, fields in sorted(SEMANTIC_TERM_FIELDS.items())
            ],
            "payload_fields_without_term": ["adoption_margin"],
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
            "reserve_rule_kind": "percentage_floor",
            "reserve_formula": "floor(company.cash immediately before mandatory_reserve * basis_points / 10000)",
            "vote_override": None,
        },
        "injury_projection_schema": {
            "required": ["id", "currency", "amount_by_grade"],
            "grades": INJURY_GRADES,
            "currency": "piece_of_eight",
            "boundary": "combat aftermath, or the event effect that causes the injury",
            "locked_as": "original_amount of the injury_claim obligation",
        },
        "politics_projection_schema": {"required": ["id", "electorate_rule", "majority_rule"]},
    }
    for key, value in expected.items():
        actual = rules.get(key)
        # Comparing serialized text keeps true apart from 1 and false apart from 0.
        if json.dumps(actual, sort_keys=True) != json.dumps(value, sort_keys=True):
            errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", f"path=$.{key} closed schema differs"))


def _officer_rule_valid(officers: Any) -> bool:
    listed = officers.get("eligible_officers") if isinstance(officers, dict) else None
    return (
        isinstance(officers, dict)
        and set(officers)
        == {
            "rule_class",
            "eligible_officers",
            "excluded_status",
            "agrees_when_trust_at_least",
            "immediate_danger",
            "no_eligible_officer",
            "quartermaster_punishment_consent",
        }
        and isinstance(listed, list)
        and all(isinstance(value, str) for value in listed)
        and sorted(listed) == NAMED_CREW
        and officers.get("excluded_status") == ["dead", "missing", "departed", "incapacitated"]
        and _integer(officers.get("agrees_when_trust_at_least"), -5, 5)
        and officers.get("no_eligible_officer") == "captain_decides"
        and _nonempty_string(officers.get("immediate_danger"))
        and _nonempty_string(officers.get("quartermaster_punishment_consent"))
    )


def _validate_vote_tuning(rules: Dict[str, Any], errors: List[str]) -> None:
    """Type and bound the tunable numbers that turn opinions into ballots."""
    derivation = rules.get("ballot_derivation")
    steps = derivation.get("trust_step_by_absolute_trust") if isinstance(derivation, dict) else None
    leaning = derivation.get("leaning_range") if isinstance(derivation, dict) else None
    if (
        not isinstance(derivation, dict)
        or set(derivation)
        != {
            "rule_class",
            "score",
            "leaning_range",
            "trust_step_by_absolute_trust",
            "trust_step_sign",
            "position_sign",
            "yes_at_least",
            "own_breach_silence_watches",
            "own_breach_watch",
            "own_breach_silenced_while",
            "cohort_weight",
            "weights_source",
            "random",
        }
        or not isinstance(leaning, dict)
        or set(leaning) != {"minimum", "maximum"}
        or not _integer(leaning.get("minimum"), -5, 0)
        or not _integer(leaning.get("maximum"), 0, 5)
        or not isinstance(steps, dict)
        or set(steps) != {"0", "1", "2", "3", "4", "5"}
        or any(not _integer(value, 0, 5) for value in steps.values())
        or [steps[key] for key in sorted(steps)] != sorted(steps.values())
        or derivation.get("trust_step_sign") != "the step takes the sign of the trust value, so distrust gives a negative step"
        or derivation.get("position_sign") != {"support": 1, "oppose": -1}
        or not _integer(derivation.get("yes_at_least"), 1, 5)
        or not _integer(derivation.get("own_breach_silence_watches"), 0, 24)
        or derivation.get("own_breach_watch") != "watch of the captain's latest ArticleViolationRecorded"
        or derivation.get("own_breach_silenced_while") != "watch < own_breach_watch + own_breach_silence_watches"
        # Serialized text keeps true apart from 1.
        or json.dumps(derivation.get("cohort_weight"), sort_keys=True) != json.dumps(COHORT_WEIGHT, sort_keys=True)
        or derivation.get("random") is not None
    ):
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.ballot_derivation typed deterministic rule differs"))

    proposals = rules.get("crew_proposals")
    order = proposals.get("proposer_order") if isinstance(proposals, dict) else None
    if (
        not isinstance(proposals, dict)
        or set(proposals)
        != {
            "rule_class",
            "first_port_call",
            "maximum_per_run",
            "fairness_at_most",
            "proposer_order",
            "proposer_leaning_gain_at_least",
            "must_pass_forecast_without_captain",
            *CREW_PROPOSAL_TEXT,
        }
        or any(proposals.get(key) != text for key, text in CREW_PROPOSAL_TEXT.items())
        or not _integer(proposals.get("first_port_call"), 1, 24)
        or not _integer(proposals.get("maximum_per_run"), 0, 24)
        or not _integer(proposals.get("fairness_at_most"), -5, 5)
        or not _integer(proposals.get("proposer_leaning_gain_at_least"), 1, 5)
        or not isinstance(order, list)
        or any(not isinstance(value, str) for value in order)
        or sorted(order) != NAMED_CREW
        or proposals.get("must_pass_forecast_without_captain") is not True
    ):
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.crew_proposals typed rule differs"))

    effects = rules.get("position_effects")
    if (
        not isinstance(effects, dict)
        or set(effects) != {"rule_class", "applied_at", *POSITION_FACTS, "oppose_crew_proposal"}
        or effects["applied_at"] != POSITION_PRICE_APPLIED_AT
        or any(
            not isinstance(effects[name], dict)
            or set(effects[name]) != {"when", "pillar", "delta"}
            or effects[name]["pillar"] != "fairness"
            or not _integer(effects[name]["delta"], low, high)
            # Drawing less may never cost Fairness, drawing more may never earn it.
            for name, low, high in (("support_own_loss", 0, 5), ("support_own_gain", -5, 0))
        )
        or not isinstance(effects["oppose_crew_proposal"], dict)
        or set(effects["oppose_crew_proposal"]) != {"when", "trust", "delta"}
        or effects["oppose_crew_proposal"]["trust"] != "proposer"
        or not _integer(effects["oppose_crew_proposal"]["delta"], -5, 5)
    ):
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.position_effects typed rule differs"))

    if not _officer_rule_valid(rules.get("officer_concurrence")):
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.officer_concurrence typed rule differs"))


def _validate_actions_and_messages(rules: Dict[str, Any], errors: List[str]) -> None:
    actions = rules.get("article_actions")
    seen: Set[str] = set()
    if not isinstance(actions, list) or not actions:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.article_actions expected=nonempty_array"))
        actions = []
    for index, action in enumerate(actions):
        path = f"$.article_actions[{index}]"
        if not _closed_keys(
            action, {"action_id", "hook_kind", "detected_by", "witnesses", "evidence"}, "ARTICLE_SCHEMA_INVALID", path, errors
        ):
            continue
        action_id = action["action_id"]
        if (
            not _nonempty_string(action_id)
            or action_id in seen
            or not _closed_string(action["hook_kind"], {"command.flagship_change_rule", "conduct.discipline_rule"})
            or action["detected_by"] != ACTION_DETECTION.get(action_id)
        ):
            errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", f"path={path} action entry invalid or repeated"))
            continue
        seen.add(action_id)
        witnesses = ACTION_WITNESSES.get(action_id)
        if action["witnesses"] != witnesses:
            errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", f"path={path}.witnesses closed witness rule differs"))
        if _nonempty_string(action["evidence"]) is not (witnesses is not None) or witnesses is None and action["evidence"] is not None:
            errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", f"path={path}.evidence only a breachable action names its evidence"))
    for missing in sorted(set(ACTION_DETECTION) - seen):
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", f"path=$.article_actions action={missing} missing"))

    messages = rules.get("player_messages")
    message_ids: Set[str] = set()
    message_triggers: Set[Tuple[Any, Any]] = set()
    if not isinstance(messages, list) or not messages:
        errors.append(_diagnostic("ARTICLE_TEXT_INVALID", "path=$.player_messages expected=nonempty_array"))
        messages = []
    for index, message in enumerate(messages):
        path = f"$.player_messages[{index}]"
        if not _closed_keys(message, {"id", "code", "reason", "variables", "text"}, "ARTICLE_TEXT_INVALID", path, errors):
            continue
        names = message["variables"]
        code = message["code"]
        reason = message["reason"]
        if (
            not _nonempty_string(message["id"])
            or message["id"] in message_ids
            or code is not None
            and not _closed_string(code, set(DIAGNOSTIC_PRECEDENCE))
            or reason is not None
            and not _nonempty_string(reason)
            or code is not None
            and any(seen_code == code and (reason is None or seen_reason in (None, reason)) for seen_code, seen_reason in message_triggers)
            or not isinstance(names, list)
            or any(not _nonempty_string(name) for name in names)
            or not _bilingual(message["text"])
            or any(set(re.findall(r"{([^}]*)}", text)) != set(names) for text in message["text"].values())
        ):
            errors.append(_diagnostic("ARTICLE_TEXT_INVALID", f"path={path} message invalid repeated or untranslated"))
            continue
        message_ids.add(message["id"])
        message_triggers.add((code, reason))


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
        "boundary_surfaces": ["origin", "port_crew_politics", "at_sea"],
        "change_kinds": ["adoption", "amendment", "replacement"],
        "stances": ["support", "oppose", "withdraw"],
        "ballots": ["yes", "no"],
        "majority_rules": ["strict_yes", "two_thirds_yes"],
        "blocker_stages": ["challenge_pending", "active", "deferred_for_combat", "electorate_locked"],
        "enforcement_modes": ["hard_guard", "breachable"],
        "visibility_rules": ["public", "witnesses_only", "record_only", "private"],
    }
    for key, expected in vocabularies.items():
        if rules.get(key) != expected:
            code = "ARTICLE_ENFORCEMENT_INVALID" if key == "enforcement_modes" else "ARTICLE_VOCABULARY_INVALID"
            errors.append(_diagnostic(code, f"path=$.{key} closed vocabulary differs"))

    cooldown = rules.get("cooldown_completed_watches")
    if type(cooldown) is not int or cooldown != 3:
        errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", "path=$.cooldown_completed_watches expected=integer_3"))
    # The state remembers one resolved port call, so it can count no further than one.
    ballots = rules.get("maximum_ballots_per_port_call")
    if type(ballots) is not int or ballots != 1:
        errors.append(_diagnostic("ARTICLE_INTEGER_INVALID", "path=$.maximum_ballots_per_port_call expected=integer_1"))
    _validate_bounds(rules.get("integer_bounds"), errors)
    _validate_hooks(rules.get("hooks"), errors)
    _validate_schemas(rules, errors)
    _validate_vote_tuning(rules, errors)
    _validate_actions_and_messages(rules, errors)
    if rules.get("diagnostic_precedence") != DIAGNOSTIC_PRECEDENCE:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.diagnostic_precedence closed order differs"))
    if rules.get("rng", "missing") is not None:
        errors.append(_diagnostic("ARTICLE_SCHEMA_INVALID", "path=$.rng expected=null"))
    return _sort_diagnostics(errors)


def _artifact_diagnostic(code: str, fixture_id: str, transaction_id: str, detail: str) -> str:
    return f"[{code}] fixture={fixture_id} transaction={transaction_id} detail={detail}"


def _artifact_sort(diagnostics: Iterable[str]) -> List[str]:
    return _sort_diagnostics(diagnostics)


def _hook_payload_shape_valid(hook_kind: str, payload: Any) -> bool:
    if not isinstance(payload, dict) or hook_kind not in HOOK_PAYLOAD_FIELDS or set(payload) != set(HOOK_PAYLOAD_FIELDS[hook_kind]):
        return False
    if hook_kind == "economy.reserve_rule":
        reserve = payload.get("reserve_basis_points")
        units = payload.get("role_share_units")
        return (
            type(reserve) is int
            and 0 <= reserve <= 10000
            and isinstance(units, dict)
            and set(units) == SHARE_ROLES
            and all(type(value) is int and 0 <= value <= 256 for value in units.values())
        )
    if hook_kind == "economy.injury_compensation_rule":
        return (
            payload.get("eligible_injuries") == ["treatment", "incapacitation", "permanent_loss"]
            and isinstance(payload.get("compensation_units"), list)
            and len(payload["compensation_units"]) == 3
            and all(type(value) is int and 0 <= value <= 256 for value in payload["compensation_units"])
        )
    if hook_kind == "politics.electorate_rule":
        return (
            payload.get("electorate_rule") == "eligible_named_and_cohort_members"
            and _closed_string(
                payload.get("adoption_majority_rule"),
                {"strict_yes", "two_thirds_yes"},
            )
            and payload.get("challenge_majority_rule") == "strict_challenger"
            and payload.get("adoption_margin") is None
        )
    if hook_kind == "command.flagship_change_rule":
        return (
            payload.get("immediate_danger_authority") == "captain"
            and all(
                _closed_string(
                    payload.get(key),
                    {"captain", "eligible_officer_concurrence"},
                )
                for key in ("ordinary_attack_authority", "pursuit_authority", "flagship_change_authority")
            )
        )
    if hook_kind == "conduct.discipline_rule":
        if not _closed_string(
            payload.get("enforcement"),
            {"hard_guard", "breachable"},
        ):
            return False
        if payload["enforcement"] == "breachable":
            return (
                _nonempty_string(payload.get("action_id"))
                and type(payload.get("severity")) is int
                and 1 <= payload["severity"] <= 5
                and _closed_string(
                    payload.get("visibility_rule"),
                    {"public", "witnesses_only", "record_only", "private"},
                )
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


def _enforcement_error(definition: Dict[str, Any]) -> Optional[str]:
    """Return why a definition's enforcement is wrong, or None when it is right.

    Only a conduct Article can be broken. Every other category states how the game
    computes something, so there is no act that would break it.
    """
    enforcement = definition.get("enforcement")
    action = definition.get("violation_action")
    if not _closed_string(enforcement, {"hard_guard", "breachable"}):
        return "enforcement must be hard_guard or breachable"
    if enforcement == "hard_guard" and action is not None:
        return "hard_guard cannot author a violation action"
    if enforcement == "breachable" and not _nonempty_string(action):
        return "breachable needs a named violation action"
    hooks = definition.get("hooks")
    hook = hooks[0] if isinstance(hooks, list) and len(hooks) == 1 and isinstance(hooks[0], dict) else {}
    payload = hook.get("payload")
    if definition.get("category") != "conduct_and_discipline":
        return "only a conduct Article is breachable" if enforcement == "breachable" else None
    if isinstance(payload, dict) and (
        payload.get("enforcement") != enforcement
        or enforcement == "breachable"
        and payload.get("action_id") != action
    ):
        return "enforcement or violation action differs from the conduct hook"
    return None


def _display_numbers(definition: Dict[str, Any], rules: Dict[str, Any]) -> Dict[str, List[str]]:
    """Numbers a player must find in the effect line, per language."""
    hook = definition["hooks"][0]
    payload = hook["payload"]
    if hook["kind"] == "economy.reserve_rule":
        percent = payload["reserve_basis_points"] / 100
        shown = str(int(percent)) if percent == int(percent) else str(percent)
        units = payload["role_share_units"]
        # The total shrinks when a named crew member is gone, so the card states only the fixed units.
        return {
            "tr": [f"%{shown}", f"{units['captain']} pay"],
            "en": [f"{shown}%", f"{units['captain']} shares"],
        }
    if hook["kind"] == "economy.injury_compensation_rule":
        amounts = [str(value) for value in payload["compensation_units"]]
        return {"tr": amounts, "en": amounts}
    if hook["kind"] == "conduct.discipline_rule" and payload["enforcement"] == "breachable":
        severity = payload["severity"]
        derivation = rules.get("ballot_derivation")
        silence = derivation.get("own_breach_silence_watches") if isinstance(derivation, dict) else None
        return {
            "tr": [f"{severity} şiddetinde", f"{silence} vardiya"],
            "en": [f"severity {severity}", f"{silence} Watches"],
        }
    return {"tr": [], "en": []}


def _display_errors(definition: Dict[str, Any], rules: Dict[str, Any]) -> List[str]:
    display = definition.get("display")
    if not isinstance(display, dict) or set(display) != set(DISPLAY_LENGTHS):
        return ["display needs exactly name, text and effect"]
    errors = [f"{field} must be complete in tr and en" for field in DISPLAY_LENGTHS if not _bilingual(display[field])]
    if errors:
        return errors
    for field, limit in DISPLAY_LENGTHS.items():
        for language, text in display[field].items():
            if len(text) > limit:
                errors.append(f"{field}.{language} is longer than {limit} characters")
    for language, text in display["text"].items():
        if not text.endswith(".") or text.count(".") != 1 or any(mark in text for mark in "!?\n"):
            errors.append(f"text.{language} must be one plain sentence")
    for language, numbers in _display_numbers(definition, rules).items():
        words = display["effect"][language]
        for number in numbers:
            if re.search(r"(?<![0-9])" + re.escape(number) + r"(?![0-9])", words) is None:
                errors.append(f"effect.{language} does not state {number!r}")
    return errors


def _leaning_error(value: Any, rules: Dict[str, Any]) -> Optional[str]:
    derivation = rules.get("ballot_derivation")
    bounds = derivation.get("leaning_range") if isinstance(derivation, dict) else None
    low, high = (bounds.get("minimum"), bounds.get("maximum")) if isinstance(bounds, dict) else (None, None)
    if type(low) is not int or type(high) is not int:
        return "leaning range missing from the rules"
    if not isinstance(value, dict) or list(value) != VOTER_IDS:
        return "voter leanings must list the eight voters in order"
    if any(not _integer(item, low, high) for item in value.values()):
        return "voter leaning outside the rules range"
    return None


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
    """Validate the only Article catalog: twelve locked definitions with their texts."""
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
    category_names = catalog.get("category_names")
    if (
        not isinstance(category_names, dict)
        or list(category_names) != CATEGORIES
        or any(not _bilingual(value) for value in category_names.values())
    ):
        diagnostics.append(_artifact_diagnostic("ARTICLE_TEXT_INVALID", fixture_id, transaction_id, "category names differ or lack a language"))
    if catalog.get("baseline_definition_ids") != BASELINE_DEFINITION_IDS:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "baseline definition IDs differ"))
    if catalog.get("amendment_successors") != AMENDMENT_SUCCESSORS:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "closed directional successors differ"))

    definitions = catalog.get("definitions")
    if not isinstance(definitions, list):
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "definitions must be array"))
        return _artifact_sort(diagnostics)
    definition_ids = [item.get("id") for item in definitions if isinstance(item, dict)]
    if definition_ids != LOCKED_DEFINITION_IDS:
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "locked definition IDs or order differ"))
    for duplicate in sorted(_duplicates(definition_ids)):
        diagnostics.append(_artifact_diagnostic("ARTICLE_ID_DUPLICATE", fixture_id, transaction_id, f"definition_id={duplicate}"))
    known_actions = {
        action.get("action_id")
        for action in _items(rules.get("article_actions"))
        if isinstance(action, dict)
        and action.get("hook_kind") == "conduct.discipline_rule"
        and isinstance(action.get("action_id"), str)
    }
    lineage_categories: Dict[str, Set[str]] = {}
    category_counts = {category: 0 for category in CATEGORIES}
    hook_owners = {
        hook["id"]: hook.get("owner_category")
        for hook in _items(rules.get("hooks"))
        if isinstance(hook, dict) and _nonempty_string(hook.get("id"))
    }
    known_capability_set = {value for value in _items(known_capabilities) if isinstance(value, str)}
    for index, definition in enumerate(definitions):
        path_detail = f"definitions[{index}]"
        if not isinstance(definition, dict) or set(definition) != ARTICLE_DEFINITION_KEYS:
            diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} closed keys differ"))
            continue
        definition_id = definition.get("id")
        metadata = EXPECTED_DEFINITION_METADATA.get(definition_id) if isinstance(definition_id, str) else None
        if metadata is None:
            diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} unknown definition"))
            continue
        enforcement_error = _enforcement_error(definition)
        if enforcement_error is not None:
            diagnostics.append(_artifact_diagnostic("ARTICLE_ENFORCEMENT_INVALID", fixture_id, transaction_id, f"{path_detail} {enforcement_error}"))
        leaning_error = _leaning_error(definition.get("voter_leanings"), rules)
        if leaning_error is not None:
            diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} {leaning_error}"))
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
        else:
            if hook_kind == "conduct.discipline_rule" and hook["payload"]["action_id"] not in known_actions:
                diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, f"{path_detail} action is absent from article_actions"))
            for text_error in _display_errors(definition, rules):
                diagnostics.append(_artifact_diagnostic("ARTICLE_TEXT_INVALID", fixture_id, transaction_id, f"{path_detail} {text_error}"))
    if any(not 2 <= count <= 3 for count in category_counts.values()) or len(definitions) != len(LOCKED_DEFINITION_IDS):
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "expected a founding Article and one or two alternatives per category"))
    if any(len(categories) != 1 for categories in lineage_categories.values()):
        diagnostics.append(_artifact_diagnostic("ARTICLE_CATALOG_INVALID", fixture_id, transaction_id, "lineage reused across categories"))
    return _artifact_sort(diagnostics)


MATRIX_KEYS = {
    "schema_version",
    "definition_ids",
    "classifications",
    "conflict_reasons",
    "capability_requirements",
}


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
    if not isinstance(matrix, dict) or set(matrix) != MATRIX_KEYS:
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
            elif sorted((row_id, column_id)) in CROSS_CATEGORY_CONFLICTS:
                expected = "incompatible"
            else:
                expected = "compatible"
            if cell != expected:
                diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, f"cell={row_id}/{column_id} expected={expected}"))
            reverse = rows.get(column_id)
            if isinstance(reverse, dict) and reverse.get(row_id) != cell:
                diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, f"cell={row_id}/{column_id} asymmetric"))
    reasons = matrix.get("conflict_reasons")
    pairs = [item.get("pair") for item in reasons if isinstance(item, dict)] if isinstance(reasons, list) else []
    if (
        not isinstance(reasons, list)
        or any(not isinstance(item, dict) or set(item) != {"pair", "reason"} for item in reasons)
        or any(not isinstance(pair, list) for pair in pairs)
        or sorted(json.dumps(pair) for pair in pairs) != sorted(json.dumps(pair) for pair in CROSS_CATEGORY_CONFLICTS)
    ):
        diagnostics.append(_artifact_diagnostic("ARTICLE_MATRIX_INVALID", fixture_id, transaction_id, "conflict_reasons must cover each cross-category conflict once, IDs ascending"))
    else:
        for item in reasons:
            if not _bilingual(item["reason"]):
                diagnostics.append(_artifact_diagnostic("ARTICLE_TEXT_INVALID", fixture_id, transaction_id, f"pair={'/'.join(item['pair'])} reason lacks a language"))
    return _artifact_sort(diagnostics)


def verify_economy_alignment(economy: Any, rules: Any, catalog: Any) -> List[str]:
    """Prove that the Article catalog and the foundation economy state the same numbers."""

    def fail(detail: str) -> List[str]:
        return [_artifact_diagnostic("ARTICLE_ECONOMY_MISMATCH", "foundation-economy", "alignment", detail)]

    try:
        definitions = {item["id"]: item for item in catalog["definitions"]}
        policy = rules["share_policy"]
        blocks = economy["share_blocks"]
        reserve = economy["reserve"]
        injuries = economy["injury_compensation"]
        baseline_prize = definitions["article.prize.equal_hands.v1"]["hooks"][0]["payload"]
        claimants = {
            item["claimant_id"]: (item["blocks"], item["destination"]) for item in blocks["claimants"]
        }
        expected_claimants = {
            item["claimant_id"]: (baseline_prize["role_share_units"][item["role"]], item["destination_account_id"])
            for item in rules["claimant_roles"]
        }
        action_id = economy["concealment"]["exposure"]["article_action_id"]
        checks = [
            ("claimant share blocks", claimants, expected_claimants),
            ("cohort vote divisor", economy["ship_limits"]["crew"], SHIP_CREW_LIMIT),
            (
                "captain block bounds",
                (blocks["captain_blocks_allowed"]["min"], blocks["captain_blocks_allowed"]["max"]),
                (policy["captain_units"]["minimum"], policy["captain_units"]["maximum"]),
            ),
            (
                "reserve bounds",
                (reserve["allowed_basis_points"]["min"], reserve["allowed_basis_points"]["max"]),
                (policy["reserve_basis_points"]["minimum"], policy["reserve_basis_points"]["maximum"]),
            ),
            ("baseline reserve", reserve["baseline_basis_points"], baseline_prize["reserve_basis_points"]),
            (
                "conceal_prize action",
                action_id,
                definitions["article.discipline.no_concealed_prize.v1"]["violation_action"],
            ),
        ]
        for name, definition_id in (
            ("baseline", "article.welfare.fixed_claims.v1"),
            ("generous", "article.welfare.generous_claims.v1"),
        ):
            payload = definitions[definition_id]["hooks"][0]["payload"]
            checks.append(
                (
                    f"{name} injury amounts",
                    injuries[name],
                    dict(zip(payload["eligible_injuries"], payload["compensation_units"])),
                )
            )
        diagnostics: List[str] = []
        for name, actual, expected in checks:
            if actual != expected:
                diagnostics.extend(fail(f"{name} differ economy={actual!r} articles={expected!r}"))
        for definition in definitions.values():
            if definition["category"] != "prize_and_common_stock":
                continue
            payload = definition["hooks"][0]["payload"]
            units = payload["role_share_units"]
            if (
                {role: value for role, value in units.items() if role != "captain"} != policy["fixed_role_units"]
                or not policy["captain_units"]["minimum"] <= units["captain"] <= policy["captain_units"]["maximum"]
                or not policy["reserve_basis_points"]["minimum"]
                <= payload["reserve_basis_points"]
                <= policy["reserve_basis_points"]["maximum"]
            ):
                diagnostics.extend(fail(f"definition={definition['id']} leaves the share policy"))
        return _artifact_sort(diagnostics)
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        return fail(f"unreadable structure {type(exc).__name__}")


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
    forbidden_term_source_ids = {
        value
        for value in (
            snapshot.get("snapshot_id"),
            snapshot.get("article_set_id"),
            snapshot.get("article_set_revision_id"),
            snapshot.get("source_transaction_id"),
            *instance_ids,
            *(
                hook.get("article_definition_id")
                for hook in hooks
                if isinstance(hook, dict)
            ),
            *(
                source.get("semantic_term_id")
                for source in sources
                if isinstance(source, dict)
            ),
        )
        if _nonempty_string(value)
    }
    for source in sources:
        if not isinstance(source, dict) or set(source) != TERM_SOURCE_KEYS:
            errors.append(_projection_diagnostic("ARTICLE_TERM_SOURCE_INVALID", identity, "term source closed keys differ"))
            continue
        source_id = source.get("term_source_id")
        semantic_id = source.get("semantic_term_id")
        hook_index = source.get("hook_index")
        instance_id = source.get("article_instance_id")
        hook = hook_lookup.get((instance_id, hook_index)) if type(hook_index) is int and _nonempty_string(instance_id) else None
        if (
            not _nonempty_string(source_id)
            or source_id in forbidden_term_source_ids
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
        for hook in _items(snapshot.get("resolved_hooks"))
        if isinstance(hook, dict) and hook.get("hook_kind") == hook_kind
    ]
    return matches[0] if len(matches) == 1 else None


def _snapshot_has_sources(snapshot: Dict[str, Any], semantic_terms: Set[str], hook: Dict[str, Any]) -> bool:
    sources = [
        item
        for item in _items(snapshot.get("term_sources"))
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
            or claimant_id not in CLAIMANT_ROLES
            or CLAIMANT_ROLES[claimant_id] != (role, destination)
        ):
            errors.append(_projection_diagnostic("ARTICLE_PROJECTION_ROSTER_INVALID", identity, f"claimant={claimant_id} malformed duplicate unordered or role/destination mismatch"))
        if _nonempty_string(claimant_id):
            claimant_ids.add(claimant_id)
            previous_id = claimant_id
    if roster and not REQUIRED_CLAIMANTS <= claimant_ids:
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_ROSTER_INVALID", identity, "captain and the three cohorts are always claimants"))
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


def project_injury_terms(
    snapshot: Dict[str, Any], context: Dict[str, Any]
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Compile the welfare Article into the amount one injury claim is opened with.

    The five-key economy projection stays untouched. Economy copies the amount into
    original_amount of the Week 2 injury_claim obligation, which is what locks it.
    """
    errors = _validate_article_snapshot(snapshot)
    snapshot_value = snapshot if isinstance(snapshot, dict) else {}
    identity = context.get("injury_terms_id") if isinstance(context, dict) else "injury-projection"
    if not isinstance(context, dict) or set(context) != INJURY_CONTEXT_KEYS:
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_CONTEXT_INVALID", identity, "closed InjuryProjectionContextV1 keys differ"))
        return None, _artifact_sort(errors)
    errors.extend(
        _context_identity_errors(
            [
                (role, context.get(role))
                for role in ("injury_terms_id", "boundary_occurrence_id", "article_snapshot_id", "article_set_revision_id")
            ],
            identity,
        )
    )
    if (
        type(context.get("schema_version")) is not int
        or context.get("schema_version") != 1
        or not _integer(context.get("captured_watch"), 0, MAX_I64)
        or context.get("captured_watch") != snapshot_value.get("captured_watch")
        or context.get("article_snapshot_id") != snapshot_value.get("snapshot_id")
        or context.get("article_set_revision_id") != snapshot_value.get("article_set_revision_id")
    ):
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_BINDING_INVALID", identity, "snapshot revision boundary or Watch binding differs"))
    hook = _snapshot_hook(snapshot_value, "economy.injury_compensation_rule")
    source_terms = {"economy.injury_eligible_injuries", "economy.injury_compensation_units"}
    if hook is None or not _snapshot_has_sources(snapshot_value, source_terms, hook):
        errors.append(_projection_diagnostic("ARTICLE_PROJECTION_SOURCE_INVALID", identity, "welfare writer or term source missing"))
    if errors:
        return None, _artifact_sort(errors)
    payload = hook["payload"]
    return {
        "id": context["injury_terms_id"],
        "currency": "piece_of_eight",
        "amount_by_grade": dict(zip(payload["eligible_injuries"], payload["compensation_units"])),
    }, []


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
        if namespace not in {"economy", "injury", "politics"} or not _nonempty_string(projection_id):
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
        if namespace not in {"economy", "injury", "politics"} or not _nonempty_string(projection_id):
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


def _article_vote_passes(majority_rule: Any, side_weight: Any, eligible_weight: Any) -> bool:
    """Apply one closed majority formula in whole numbers; nothing is rounded."""
    if (
        type(side_weight) is not int
        or type(eligible_weight) is not int
        or not 0 <= side_weight <= eligible_weight <= 256
        or not isinstance(majority_rule, str)
        or majority_rule not in MAJORITY_FORMULAS
    ):
        return False
    formula = MAJORITY_FORMULAS[majority_rule]
    left = side_weight * formula["side_multiplier"]
    right = eligible_weight * formula["eligible_multiplier"]
    return left > right if formula["comparison"] == "greater_than" else left >= right


def captain_word_silenced(rules: Dict[str, Any], last_breach_watch: Optional[int], watch: int) -> bool:
    """A breach at Watch w silences the captain while watch < w + 6, like a category cooldown."""
    return last_breach_watch is not None and watch < last_breach_watch + rules["ballot_derivation"]["own_breach_silence_watches"]


def vote_block_weights(crew_aboard: int) -> Dict[str, int]:
    """Named voters keep their blocks; a cohort shrinks with the crew and never drops below 1."""
    return {
        voter: blocks if voter in NAMED_CREW else max(1, -(-blocks * crew_aboard // SHIP_CREW_LIMIT))
        for voter, blocks in VOTE_BLOCKS.items()
    }


def derive_article_ballots(
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    current_definition_id: Any,
    proposed_definition_id: Any,
    trust: Any,
    captain_position: Any,
    captain_silenced: bool,
) -> Tuple[Optional[List[Dict[str, Any]]], List[str]]:
    """Reference rule: turn leanings, trust and the captain's word into yes or no.

    captain_position is None before the captain has spoken. captain_silenced is true
    while the captain's own recent breach makes that word count for nothing.
    """

    def fail(detail: str) -> Tuple[None, List[str]]:
        return None, [_artifact_diagnostic("ARTICLE_ADOPTION_INPUT_INVALID", "article-ballots", "derive", detail)]

    rule = rules["ballot_derivation"]
    if not _nonempty_string(current_definition_id) or not _nonempty_string(proposed_definition_id):
        return fail("definition identity invalid")
    current = definitions.get(current_definition_id)
    proposed = definitions.get(proposed_definition_id)
    if (
        current is None
        or proposed is None
        or current_definition_id == proposed_definition_id
        or current["category"] != proposed["category"]
    ):
        return fail("two different definitions of one category required")
    if (
        not isinstance(trust, dict)
        or set(trust) != set(VOTER_IDS)
        or any(not _integer(value, -5, 5) for value in trust.values())
    ):
        return fail("trust must list the eight voters from -5 to 5")
    if captain_position is not None and not _closed_string(captain_position, set(rule["position_sign"])):
        return fail("captain position invalid")
    rows: List[Dict[str, Any]] = []
    for voter_id in VOTER_IDS:
        change = proposed["voter_leanings"][voter_id] - current["voter_leanings"][voter_id]
        effect = 0
        if captain_position is not None and not captain_silenced:
            step = rule["trust_step_by_absolute_trust"][str(abs(trust[voter_id]))]
            effect = rule["position_sign"][captain_position] * (step if trust[voter_id] > 0 else -step)
        score = change + effect
        rows.append(
            {
                "voter_id": voter_id,
                "leaning_change": change,
                "captain_effect": effect,
                "score": score,
                "choice": "yes" if score >= rule["yes_at_least"] else "no",
            }
        )
    return rows, []


def crew_proposal_due(rules: Dict[str, Any], state: Dict[str, Any]) -> bool:
    """Reference rule: is a crew proposal looked for at all in this port call?

    Asked once per port call, after the guaranteed crew scene and before the captain's port
    actions. By then decay, the division stance and the scene have already moved Fairness.
    """
    rule = rules["crew_proposals"]
    basis = state["crew_proposal_basis"]
    return (
        state["surface"] == "port_crew_politics"
        and basis["port_call_number"] >= rule["first_port_call"]
        and basis["fairness"] <= rule["fairness_at_most"]
        and basis["crew_proposals_so_far"] < rule["maximum_per_run"]
        and state["article_proposal"] is None
        and state["challenge_stage"] not in _items(rules.get("blocker_stages"))
        and state["article_set"]["last_resolved_port_call_id"] != state["port_call_id"]
    )


def choose_crew_proposal(
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
    article_set: Dict[str, Any],
    watch: int,
    weights: Dict[str, int],
    offered: Optional[Iterable[str]] = None,
) -> Optional[Dict[str, Any]]:
    """Reference rule: what the crew would bring to the table, or None.

    crew_proposal_due has already checked the port call, the run limit, the Fairness pillar
    and the blockers. weights lists the eligible voters with their blocks. A crew member
    brings only a change that is legal now and passes before the captain has spoken.
    offered lists the Articles open in this run; None means the whole catalog.
    """
    rule = rules["crew_proposals"]
    open_ids = set(definitions) if offered is None else set(offered)
    in_force = {item["category"]: item for item in article_set["instances"]}
    governance = definitions[in_force["offices_and_votes"]["article_definition_id"]]
    majority_rule = governance["hooks"][0]["payload"]["adoption_majority_rule"]
    legal: List[Tuple[Dict[str, Any], Dict[str, int]]] = []
    for definition_id, definition in definitions.items():
        current = in_force.get(definition["category"]) if _nonempty_string(definition.get("category")) else None
        if current is None:
            continue
        current_id = current["article_definition_id"]
        if definition_id == current_id or definition_id not in open_ids:
            continue
        same_lineage = definitions[current_id]["lineage_id"] == definition.get("lineage_id")
        change = {
            "change_kind": "amendment" if same_lineage else "replacement",
            "proposed_definition_id": definition_id,
            "replaced_article_instance_id": None if same_lineage else current["article_instance_id"],
        }
        proposed, diagnostics = _check_article_change(
            article_set, change["change_kind"], definition_id, change["replaced_article_instance_id"],
            watch, rules, definitions, "crew-proposal", "choose",
        )
        if diagnostics or proposed is None:
            continue
        if _cooldown_diagnostic(article_set, definition["category"], watch, "crew-proposal", "choose"):
            continue
        _prospective, diagnostics = _resolve_prospective_set(
            article_set, proposed, "article_set_revision.prospective", "article_instance.prospective",
            watch, definitions, matrix, "crew-proposal", "choose",
        )
        rows, row_diagnostics = derive_article_ballots(
            rules, definitions, current_id, definition_id, {voter: 0 for voter in VOTER_IDS}, None, False
        )
        if diagnostics or row_diagnostics or rows is None:
            continue
        yes_weight = sum(weights.get(row["voter_id"], 0) for row in rows if row["choice"] == "yes")
        if _article_vote_passes(majority_rule, yes_weight, sum(weights.values())):
            legal.append((change, {row["voter_id"]: row["leaning_change"] for row in rows}))
    for proposer_id in rule["proposer_order"]:
        gains = [gain[proposer_id] for _change, gain in legal]
        if proposer_id not in weights or not gains or max(gains) < rule["proposer_leaning_gain_at_least"]:
            continue
        # Equal gains fall to the first definition in catalog order.
        return {"proposer_id": proposer_id, **legal[gains.index(max(gains))][0]}
    return None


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


def _valid_restitution_demand(value: Any) -> bool:
    """Closed nullable evidence-only restitution union shared by fact consumers."""
    return value is None or (
        isinstance(value, dict)
        and set(value) == {"kind", "currency", "amount"}
        and value.get("kind") == "typed_no_obligation"
        and value.get("currency") == "piece_of_eight"
        and type(value.get("amount")) is int
        and value.get("amount") == 0
    )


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
    if not _valid_restitution_demand(restitution):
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


def derive_violation_witnesses(action_id: Any, crew_status: Any) -> Tuple[Optional[List[str]], List[str]]:
    """Reference rule: who saw this breach. crew_status lists the named crew still in the company.

    Someone who has left the ship is absent from crew_status. The gravely wounded still count:
    they are aboard, and the ledger or the key is still theirs. Nobody left means an empty list.
    """
    rule = ACTION_WITNESSES.get(action_id) if isinstance(action_id, str) else None
    if (
        rule is None
        or not isinstance(crew_status, dict)
        or any(person not in NAMED_CREW for person in crew_status)
        or any(not _closed_string(status, CREW_STATUS) for status in crew_status.values())
    ):
        return None, [_artifact_diagnostic("ARTICLE_VIOLATION_INVALID", str(action_id), "witnesses", "action has no witness rule or crew status invalid")]
    available = [
        person
        for person in rule["candidates"]
        if person in crew_status and crew_status[person] not in WITNESS_UNAVAILABLE_STATUS
    ]
    return sorted(available[:1] if rule["pick"] == "first_available" else available), []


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
        and _valid_restitution_demand(restitution)
    )
    if not fact_valid:
        return [], False, [_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", "PoliticalFactInstanceV2 invalid")]
    if not _nonempty_string(captain_id) or not isinstance(receipt_requests, list):
        return [], False, [_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", "captain or receipt requests invalid")]
    receipt_ids: Set[str] = set()
    observer_ids: Set[str] = set()
    receipts: List[Dict[str, Any]] = []
    visibility = fact["visibility_rule"]
    # Everyone hears of a public breach through the fact itself. A receipt is first-hand
    # evidence, so only the witnesses hold one, and the player who did it.
    evidence_holders = fact["witness_ids"] + [person for person in (captain_id,) if person not in fact["witness_ids"]]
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
            visibility in {"public", "witnesses_only"} and observer_id in evidence_holders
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
    if visibility in {"public", "witnesses_only"} and [item["observer_id"] for item in receipts] != evidence_holders:
        errors.append(_artifact_diagnostic("ARTICLE_RECEIPT_INVALID", str(identity), "receipts", "one receipt for each witness in order and then the player, nobody else"))
    return copy.deepcopy(receipts), any(item["player_visible"] for item in receipts), _artifact_sort(errors)


def detect_article_action(request: Any) -> Tuple[Optional[str], bool]:
    """Reference rule: which Article action a game command is. Returns (action or None, request is well formed)."""
    if not isinstance(request, dict) or set(request) != ACTION_REQUEST_KEYS:
        return None, False
    command, order, stance, tag = (request[key] for key in ("game_command", "order", "contact_stance", "article_action"))
    if command == "ChooseContactOrder":
        valid = _closed_string(order, set(CONTACT_ORDERS)) and _closed_string(stance, set(CONTACT_STANCES)) and tag is None
        return (CONTACT_ORDER_ACTIONS.get((order, stance)) if valid else None), valid
    if order is not None or stance is not None:
        return None, False
    if command == "ReplaceFlagship":
        return ("flagship_change", True) if tag is None else (None, False)
    if _closed_string(command, {"ChooseEventOption", "ChooseDialogueOption"}):
        return (tag, True) if tag is None or tag == PUNISHMENT_ACTION else (None, False)
    return None, False


def agreeing_officers(rules: Dict[str, Any], crew_status: Dict[str, str], crew_trust: Dict[str, int]) -> Tuple[List[str], List[str]]:
    """Reference rule: who can be asked, and who of them agrees. One agreeing officer opens the action."""
    rule = rules["officer_concurrence"]
    able = [
        person for person in rule["eligible_officers"]
        if person in crew_status and crew_status[person] not in rule["excluded_status"]
    ]
    return able, [person for person in able if crew_trust[person] >= rule["agrees_when_trust_at_least"]]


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
        concurrence = context.get("eligible_officer_concurrence_id")
        officers = context.get("eligible_officer_ids")
        nobody_to_ask = isinstance(officers, list) and not officers
        agreed = _nonempty_string(concurrence) and (not isinstance(officers, list) or concurrence in officers)
        if (
            context.get("immediate_danger") is not True
            and authority == "eligible_officer_concurrence"
            and not nobody_to_ask
            and not agreed
        ):
            return before, [], [], [_projection_diagnostic("ARTICLE_HARD_GUARD", action_id, "eligible officer concurrence required")]
        return before, [], [], []
    if discipline_hook is not None and action_id == discipline_hook["payload"].get("action_id"):
        if discipline_hook["payload"].get("enforcement") == "hard_guard":
            if context.get("quartermaster_concurrence_id") == QUARTERMASTER_ID:
                return before, [], [], []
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
    if not isinstance(matrix, dict) or set(matrix) != MATRIX_KEYS:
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
    pending_proposal_id: Any = None,
) -> List[str]:
    """Require fresh IDs. Only the pending proposal's own ID may already exist."""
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
        if value in existing and not (role == "proposal_id" and value == pending_proposal_id):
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
            or voter["id"] not in NAMED_CREW
        ):
            return None
        member_ids.add(voter["id"])
        proof.append(voter["id"])
        weights[voter["id"]] = voter["weight"]
    cohort_ids: Set[str] = set()
    for cohort in cohorts:
        if not isinstance(cohort, dict) or set(cohort) != {"id", "members"} or not _closed_string(cohort.get("id"), set(COHORT_IDS)) or cohort["id"] in cohort_ids or not isinstance(cohort.get("members"), list) or not cohort["members"]:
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
    # Every person is accounted for, and a cohort always votes with a weight of at least 1.
    if not set(NAMED_CREW) <= member_ids | excluded_ids or cohort_ids != set(COHORT_IDS):
        return None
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
    """Collect identities that remain consumed after any accepted transaction.

    A draft and a stated position name a proposal without consuming its ID; the ballot,
    the withdrawal or the lapse consumes it. The electorate names an existing revision, so that
    reference is checked against state and never consumed.
    """
    if not isinstance(submitted_input, dict):
        return []
    payload = submitted_input.get("payload")
    if not isinstance(payload, dict):
        return [("adoption_input_id", submitted_input.get("id"))]
    identities: List[Tuple[str, Any]] = [
        ("adoption_input_id", submitted_input.get("id")),
        ("transaction_id", payload.get("transaction_id")),
    ]
    command = submitted_input.get("command")
    if command in {"found_article_set", "resolve_article_ballot"}:
        identities.append(("new_revision_id", payload.get("revision_id")))
    if command == "take_article_position" and payload.get("position") == "withdraw" or command == "lapse_refused_proposal":
        identities.append(("proposal_id", payload.get("proposal_id")))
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
    checked = list(identities)
    if (
        isinstance(submitted_input, dict)
        and submitted_input.get("command") == "draft_article_proposal"
        and isinstance(payload, dict)
    ):
        checked.append(("proposal_id", payload.get("proposal_id")))
    identity_diagnostics = [
        _artifact_diagnostic(
            "ARTICLE_ADOPTION_ID_INVALID",
            fixture_id,
            transaction_id,
            f"role={role} identity already resolved",
        )
        for role, value in checked
        if isinstance(value, str) and value in history.resolved_identity_values
    ]
    if identity_diagnostics:
        return copy.deepcopy(before), [], _artifact_sort(identity_diagnostics)

    if (
        isinstance(submitted_input, dict)
        and _closed_string(
            submitted_input.get("command"), {"draft_article_proposal", "resolve_article_ballot"}
        )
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


def _valid_proposal(value: Any) -> bool:
    """Validate the single unresolved proposal held in state."""
    return (
        isinstance(value, dict)
        and set(value) == ARTICLE_PROPOSAL_KEYS
        and _nonempty_string(value.get("proposal_id"))
        and _closed_string(value.get("proposer_id"), {CAPTAIN_ID, *NAMED_CREW})
        and _closed_string(value.get("stage"), set(UNRESOLVED_STAGES))
        and _closed_string(value.get("change_kind"), {"amendment", "replacement"})
        and _nonempty_string(value.get("proposed_definition_id"))
        and (
            _nonempty_string(value.get("replaced_article_instance_id"))
            if value.get("change_kind") == "replacement"
            else value.get("replaced_article_instance_id") is None
        )
        and (
            _closed_string(value.get("captain_position"), {"support", "oppose"})
            if value.get("stage") == "ballot_ready"
            else value.get("captain_position") is None
        )
    )


def _check_article_moment(
    before: Dict[str, Any],
    payload: Dict[str, Any],
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
) -> Tuple[Optional[Dict[str, Any]], Optional[Tuple[str, str]]]:
    """Guards shared by the draft and the ballot. Returns the canonical current set."""
    current_set = before.get("article_set")
    if (
        not isinstance(current_set, dict)
        or type(payload.get("expected_revision")) is not int
        or type(current_set.get("revision")) is not int
        or not 0 <= current_set["revision"] < MAX_I64
        or payload.get("expected_revision") != current_set.get("revision")
        or not _integer(payload.get("watch"), 0, MAX_I64)
        or type(before.get("watch")) is not int
        or before["watch"] != payload["watch"]
        or payload.get("surface") != before.get("surface")
        or not _closed_string(payload.get("surface"), {"origin", "port_crew_politics"})
    ):
        return None, ("ARTICLE_ADOPTION_INPUT_INVALID", "revision surface or Watch mismatch")
    resolved, diagnostics = resolve_article_set(current_set, definitions, matrix)
    if diagnostics or resolved is None:
        return None, ("ARTICLE_ADOPTION_SET_INVALID", "current complete set invalid")
    current_set = resolved["article_set"]
    challenge_stage = before.get("challenge_stage")
    if challenge_stage is not None and not isinstance(challenge_stage, str) or not {"challenge_stage", "article_proposal"} <= set(before):
        return None, ("ARTICLE_ADOPTION_INPUT_INVALID", "challenge stage or open proposal missing or invalid")
    if challenge_stage in _items(rules.get("blocker_stages")):
        return None, ("ARTICLE_ADOPTION_BLOCKED", "captaincy challenge blocks Article change")
    port_call_id = payload.get("port_call_id")
    if payload["surface"] == "origin":
        if port_call_id is not None or before.get("port_call_id") is not None:
            return None, ("ARTICLE_ADOPTION_INPUT_INVALID", "origin cannot bind a port call")
    elif not _nonempty_string(port_call_id) or port_call_id != before.get("port_call_id"):
        return None, ("ARTICLE_ADOPTION_BLOCKED", "port call missing or mismatched")
    elif current_set.get("last_resolved_port_call_id") == port_call_id:
        return None, ("ARTICLE_ADOPTION_PORT_LIMIT", "one Article ballot already resolved in port call")
    return current_set, None


def _check_article_change(
    current_set: Dict[str, Any],
    change_kind: Any,
    proposed_id: Any,
    target_instance_id: Any,
    watch: int,
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    fixture_id: str,
    transaction_id: str,
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Check kind, target, lineage and cooldown of one proposed change."""

    def fail(code: str, detail: str) -> Tuple[None, List[str]]:
        return None, [_artifact_diagnostic(code, fixture_id, transaction_id, detail)]

    if not _nonempty_string(proposed_id):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "proposal definition identity invalid")
    proposed = definitions.get(proposed_id)
    proposed_diagnostics = _validate_consumed_definition(proposed_id, proposed, fixture_id, transaction_id)
    if proposed_diagnostics:
        return None, _artifact_sort(proposed_diagnostics)
    if not _closed_string(change_kind, {"amendment", "replacement"}):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "proposal definition or kind invalid")
    current_instance = next(
        (item for item in current_set["instances"] if item["category"] == proposed["category"]), None
    )
    if current_instance is None:
        return fail("ARTICLE_ADOPTION_SET_INVALID", "proposed category is not occupied")
    current_definition_id = current_instance["article_definition_id"]
    current_definition = definitions[current_definition_id]
    if change_kind == "amendment":
        successor_pairs = {(item["from_definition_id"], item["to_definition_id"]) for item in AMENDMENT_SUCCESSORS}
        if (
            current_definition.get("lineage_id") != proposed.get("lineage_id")
            or (current_definition_id, proposed_id) not in successor_pairs
        ):
            return fail("ARTICLE_ADOPTION_LINEAGE_INVALID", "amendment must name a declared same-lineage successor")
    else:
        if not _nonempty_string(target_instance_id) or target_instance_id != current_instance["article_instance_id"]:
            return fail("ARTICLE_ADOPTION_TARGET_INVALID", "replacement target is not the active same-category instance")
        if current_definition.get("lineage_id") == proposed.get("lineage_id"):
            return fail("ARTICLE_ADOPTION_LINEAGE_INVALID", "replacement must change lineage")
    cooldown_watches = rules.get("cooldown_completed_watches")
    if type(cooldown_watches) is not int or watch > MAX_I64 - cooldown_watches:
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "Watch invalid")
    return proposed, []


def _cooldown_diagnostic(
    current_set: Dict[str, Any], category: str, watch: int, fixture_id: str, transaction_id: str
) -> List[str]:
    cooldown = current_set["category_cooldowns"].get(category)
    if type(cooldown) is int and watch < cooldown:
        return [_artifact_diagnostic("ARTICLE_ADOPTION_COOLDOWN", fixture_id, transaction_id, f"category cooldown active until Watch {cooldown}")]
    return []


def _resolve_prospective_set(
    current_set: Dict[str, Any],
    proposed: Dict[str, Any],
    revision_id: str,
    article_instance_id: str,
    watch: int,
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
    fixture_id: str,
    transaction_id: str,
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Build and validate all five Articles as they would stand after the change."""
    prospective = copy.deepcopy(current_set)
    prospective["revision"] = current_set["revision"] + 1
    prospective["revision_id"] = revision_id
    prospective["instances"] = [
        {
            "article_instance_id": article_instance_id,
            "article_definition_id": proposed["id"],
            "definition_version": proposed["definition_version"],
            "category": proposed["category"],
            "adopted_watch": watch,
            "adoption_transaction_id": transaction_id,
        }
        if item["category"] == proposed["category"]
        else copy.deepcopy(item)
        for item in current_set["instances"]
    ]
    resolved, set_diagnostics = resolve_article_set(prospective, definitions, matrix)
    if resolved is not None and not set_diagnostics:
        return resolved["article_set"], []
    conflicts = [
        _artifact_diagnostic("ARTICLE_SET_CONFLICT", fixture_id, transaction_id, diagnostic.split(" detail=", 1)[-1])
        for diagnostic in set_diagnostics
        if _diagnostic_code(diagnostic) == "ARTICLE_SET_CONFLICT"
    ]
    return None, _artifact_sort(conflicts) or [
        _artifact_diagnostic("ARTICLE_ADOPTION_SET_INVALID", fixture_id, transaction_id, "prospective complete set invalid")
    ]


def _event_ids_valid(event_ids: Any, count: int) -> bool:
    return (
        isinstance(event_ids, list)
        and len(event_ids) == count
        and all(_nonempty_string(value) for value in event_ids)
        and len(set(event_ids)) == count
    )


def _withdrawal_event(
    proposal: Dict[str, Any], event_id: str, sequence: int, watch: int, revision_id: Any, transaction_id: str, reason: str
) -> Dict[str, Any]:
    event = _event(event_id, sequence, watch, revision_id, None, "ArticleProposalWithdrawn", transaction_id)
    event.update({"proposal_id": proposal["proposal_id"], "reason": reason})
    return event


def _draft_article_proposal(
    before: Dict[str, Any],
    submitted_input: Dict[str, Any],
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
    fixture_id: str,
    transaction_id: str,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
    """Open one proposal. A change that could not take effect is refused here."""
    payload = submitted_input["payload"]

    def fail(code: str, detail: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
        return _state_failure(before, fixture_id, transaction_id, code, detail)

    if set(payload) != {
        "transaction_id", "proposal_id", "proposer_id", "change_kind", "proposed_definition_id",
        "replaced_article_instance_id", "expected_revision", "watch", "surface", "port_call_id", "event_ids",
    } or not _closed_string(payload.get("proposer_id"), {CAPTAIN_ID, *NAMED_CREW}):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "draft payload closed keys or proposer differ")
    event_ids = payload["event_ids"]
    identity_diagnostics = _validate_new_identities(
        before,
        [
            ("adoption_input_id", submitted_input.get("id")),
            ("transaction_id", payload["transaction_id"]),
            ("proposal_id", payload["proposal_id"]),
            *((f"event_id[{index}]", value) for index, value in enumerate(event_ids if isinstance(event_ids, list) else [])),
        ],
        fixture_id,
        transaction_id,
    )
    if identity_diagnostics:
        return copy.deepcopy(before), [], identity_diagnostics
    current_set, failure = _check_article_moment(before, payload, rules, definitions, matrix)
    if failure is not None or current_set is None:
        return fail(*(failure or ("ARTICLE_ADOPTION_SET_INVALID", "current complete set invalid")))
    if before.get("article_proposal") is not None:
        return fail("ARTICLE_ADOPTION_BLOCKED", "another proposal is unresolved")
    watch = payload["watch"]
    proposed, diagnostics = _check_article_change(
        current_set, payload["change_kind"], payload["proposed_definition_id"], payload["replaced_article_instance_id"],
        watch, rules, definitions, fixture_id, transaction_id,
    )
    if diagnostics or proposed is None:
        return copy.deepcopy(before), [], diagnostics
    if payload["change_kind"] == "amendment" and payload["replaced_article_instance_id"] is not None:
        return fail("ARTICLE_ADOPTION_TARGET_INVALID", "amendment names no replaced instance")
    diagnostics = _cooldown_diagnostic(current_set, proposed["category"], watch, fixture_id, transaction_id)
    if diagnostics:
        return copy.deepcopy(before), [], diagnostics
    _prospective, diagnostics = _resolve_prospective_set(
        current_set, proposed, "article_set_revision.prospective", "article_instance.prospective",
        watch, definitions, matrix, fixture_id, transaction_id,
    )
    if diagnostics:
        return copy.deepcopy(before), [], diagnostics
    sequence = before.get("event_sequence")
    if not _integer(sequence, 0, MAX_I64 - 1) or not _event_ids_valid(event_ids, 1):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "draft event identity invalid")
    after = copy.deepcopy(before)
    # Positions are computed, so drafting and debating resolve in this one transaction.
    after["article_proposal"] = {
        "proposal_id": payload["proposal_id"],
        "proposer_id": payload["proposer_id"],
        "stage": "debated",
        "change_kind": payload["change_kind"],
        "proposed_definition_id": payload["proposed_definition_id"],
        "replaced_article_instance_id": payload["replaced_article_instance_id"],
        "captain_position": None,
    }
    after["event_sequence"] = sequence + 1
    event = _event(event_ids[0], sequence + 1, watch, current_set["revision_id"], None, "ArticleProposed", transaction_id)
    event.update({key: payload[key] for key in ("proposal_id", "proposer_id", "change_kind", "proposed_definition_id")})
    return after, [event], []


def _take_article_position(
    before: Dict[str, Any], submitted_input: Dict[str, Any], fixture_id: str, transaction_id: str
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
    """Record the captain's word, or withdraw the captain's own proposal."""
    payload = submitted_input["payload"]

    def fail(code: str, detail: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
        return _state_failure(before, fixture_id, transaction_id, code, detail)

    if set(payload) != {"transaction_id", "proposal_id", "position", "event_ids"}:
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "position payload closed keys differ")
    proposal = before.get("article_proposal")
    if not _valid_proposal(proposal):
        return fail("ARTICLE_ADOPTION_BLOCKED", "no unresolved proposal")
    if payload["proposal_id"] != proposal["proposal_id"]:
        return fail("ARTICLE_PROPOSAL_MISMATCH", "position names another proposal")
    position = payload["position"]
    if not _closed_string(position, {"support", "oppose", "withdraw"}):
        return fail("ARTICLE_POSITION_INVALID", "position must be support oppose or withdraw")
    if position == "withdraw" and proposal["proposer_id"] != CAPTAIN_ID:
        return fail("ARTICLE_POSITION_INVALID", "only the captain's own proposal can be withdrawn by the captain")
    if position != "withdraw" and proposal["stage"] != "debated":
        return fail("ARTICLE_POSITION_INVALID", "the captain has already spoken")
    event_ids = payload["event_ids"]
    identity_diagnostics = _validate_new_identities(
        before,
        [
            ("adoption_input_id", submitted_input.get("id")),
            ("transaction_id", payload["transaction_id"]),
            *((f"event_id[{index}]", value) for index, value in enumerate(event_ids if isinstance(event_ids, list) else [])),
        ],
        fixture_id,
        transaction_id,
    )
    if identity_diagnostics:
        return copy.deepcopy(before), [], identity_diagnostics
    sequence = before.get("event_sequence")
    watch = before.get("watch")
    article_set = before.get("article_set")
    if (
        not _event_ids_valid(event_ids, 1 if position == "withdraw" else 0)
        or not _integer(sequence, 0, MAX_I64 - 1)
        or not _integer(watch, 0, MAX_I64)
        or not isinstance(article_set, dict)
    ):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "position event identity or state invalid")
    after = copy.deepcopy(before)
    if position != "withdraw":
        after["article_proposal"].update({"stage": "ballot_ready", "captain_position": position})
        return after, [], []
    after["article_proposal"] = None
    after["event_sequence"] = sequence + 1
    return after, [
        _withdrawal_event(proposal, event_ids[0], sequence + 1, watch, article_set.get("revision_id"), transaction_id, "captain_withdrew")
    ], []


def _lapse_refused_proposal(
    before: Dict[str, Any],
    submitted_input: Dict[str, Any],
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
    fixture_id: str,
    transaction_id: str,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
    """The system closes a crew proposal that a corrupt record keeps from ever reaching the ballot.

    It repeats every ballot guard that reads the stored record. The electorate is computed from
    the politics state at the ballot and is no part of that record.
    """
    payload = submitted_input["payload"]

    def fail(code: str, detail: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
        return _state_failure(before, fixture_id, transaction_id, code, detail)

    if set(payload) != {"transaction_id", "proposal_id", "event_ids"}:
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "lapse payload closed keys differ")
    proposal = before.get("article_proposal")
    if not _valid_proposal(proposal):
        return fail("ARTICLE_ADOPTION_BLOCKED", "no unresolved proposal")
    if payload["proposal_id"] != proposal["proposal_id"]:
        return fail("ARTICLE_PROPOSAL_MISMATCH", "lapse names another proposal")
    if proposal["proposer_id"] == CAPTAIN_ID:
        return fail("ARTICLE_POSITION_INVALID", "the captain withdraws the captain's own proposal")
    event_ids = payload["event_ids"]
    identity_diagnostics = _validate_new_identities(
        before,
        [
            ("adoption_input_id", submitted_input.get("id")),
            ("transaction_id", payload["transaction_id"]),
            *((f"event_id[{index}]", value) for index, value in enumerate(event_ids if isinstance(event_ids, list) else [])),
        ],
        fixture_id,
        transaction_id,
    )
    if identity_diagnostics:
        return copy.deepcopy(before), [], identity_diagnostics
    sequence = before.get("event_sequence")
    watch = before.get("watch")
    article_set = before.get("article_set")
    if (
        not _event_ids_valid(event_ids, 1)
        or not _integer(sequence, 0, MAX_I64 - 1)
        or not _integer(watch, 0, MAX_I64)
        or not isinstance(article_set, dict)
    ):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "lapse event identity or state invalid")
    moment = {
        "expected_revision": article_set.get("revision"),
        "watch": watch,
        "surface": before.get("surface"),
        "port_call_id": before.get("port_call_id"),
    }
    current_set, failure = _check_article_moment(before, moment, rules, definitions, matrix)
    if failure is None and current_set is not None:
        proposed, diagnostics = _check_article_change(
            current_set, proposal["change_kind"], proposal["proposed_definition_id"],
            proposal["replaced_article_instance_id"], watch, rules, definitions, fixture_id, transaction_id,
        )
        if proposed is not None and not diagnostics:
            diagnostics = _cooldown_diagnostic(current_set, proposed["category"], watch, fixture_id, transaction_id)
        if proposed is not None and not diagnostics:
            _prospective, diagnostics = _resolve_prospective_set(
                current_set, proposed, "article_set_revision.prospective", "article_instance.prospective",
                watch, definitions, matrix, fixture_id, transaction_id,
            )
        if not diagnostics:
            return fail("ARTICLE_POSITION_INVALID", "the proposal can still go to the ballot")
    after = copy.deepcopy(before)
    after["article_proposal"] = None
    after["event_sequence"] = sequence + 1
    return after, [
        _withdrawal_event(proposal, event_ids[0], sequence + 1, watch, article_set.get("revision_id"), transaction_id, "ballot_refused")
    ], []


def _enter_article_boundary(
    before: Dict[str, Any], submitted_input: Dict[str, Any], fixture_id: str, transaction_id: str
) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
    """Voyage tells Articles where and when it is. Leaving a port ends an open proposal."""
    payload = submitted_input["payload"]

    def fail(code: str, detail: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[str]]:
        return _state_failure(before, fixture_id, transaction_id, code, detail)

    if set(payload) != {"transaction_id", "watch", "surface", "port_call_id", "event_ids"}:
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "boundary payload closed keys differ")
    watch = payload["watch"]
    surface = payload["surface"]
    port_call_id = payload["port_call_id"]
    sequence = before.get("event_sequence")
    if (
        not _integer(before.get("watch"), 0, MAX_I64)
        or not _integer(watch, before["watch"], MAX_I64)
        or not _closed_string(surface, {"origin", "port_crew_politics", "at_sea"})
        or (surface == "port_crew_politics") != _nonempty_string(port_call_id)
        or surface != "port_crew_politics"
        and port_call_id is not None
        or not _integer(sequence, 0, MAX_I64 - 1)
        or not isinstance(before.get("article_set"), dict)
    ):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "boundary Watch surface or port call invalid")
    proposal = before.get("article_proposal")
    if proposal is not None and not _valid_proposal(proposal):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "unresolved proposal malformed")
    lapses = proposal is not None and (
        surface != before.get("surface") or port_call_id != before.get("port_call_id")
    )
    event_ids = payload["event_ids"]
    if not _event_ids_valid(event_ids, 1 if lapses else 0):
        return fail("ARTICLE_ADOPTION_INPUT_INVALID", "boundary event identity differs from lapsed proposals")
    identity_diagnostics = _validate_new_identities(
        before,
        [
            ("adoption_input_id", submitted_input.get("id")),
            ("transaction_id", payload["transaction_id"]),
            *((f"event_id[{index}]", value) for index, value in enumerate(event_ids)),
        ],
        fixture_id,
        transaction_id,
    )
    if identity_diagnostics:
        return copy.deepcopy(before), [], identity_diagnostics
    after = copy.deepcopy(before)
    after.update({"watch": watch, "surface": surface, "port_call_id": port_call_id})
    if not lapses:
        return after, [], []
    after["article_proposal"] = None
    after["event_sequence"] = sequence + 1
    return after, [
        _withdrawal_event(proposal, event_ids[0], sequence + 1, before["watch"], before["article_set"].get("revision_id"), transaction_id, "port_departure")
    ], []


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
    if command == "draft_article_proposal":
        return _draft_article_proposal(before, submitted_input, rules, definitions, matrix, fixture_id, transaction_id)
    if command == "take_article_position":
        return _take_article_position(before, submitted_input, fixture_id, transaction_id)
    if command == "enter_article_boundary":
        return _enter_article_boundary(before, submitted_input, fixture_id, transaction_id)
    if command == "lapse_refused_proposal":
        return _lapse_refused_proposal(before, submitted_input, rules, definitions, matrix, fixture_id, transaction_id)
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
    proposal = before.get("article_proposal")
    identity_diagnostics = _validate_new_identities(
        before,
        ballot_identities,
        fixture_id,
        transaction_id,
        proposal.get("proposal_id") if isinstance(proposal, dict) else None,
    )
    current_revision_id = before["article_set"].get("revision_id") if isinstance(before.get("article_set"), dict) else None
    authority = electorate.get("article_terms_snapshot_id") if isinstance(electorate, dict) else None
    if not _nonempty_string(authority) or authority != current_revision_id:
        identity_diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_ADOPTION_ID_INVALID",
                fixture_id,
                transaction_id,
                "role=article_terms_snapshot_id does not name the revision in force before the ballot",
            )
        )
    if identity_diagnostics:
        return copy.deepcopy(before), [], _artifact_sort(identity_diagnostics)
    current_set, failure = _check_article_moment(before, payload, rules, definitions, matrix)
    if failure is not None or current_set is None:
        return _state_failure(before, fixture_id, transaction_id, *(failure or ("ARTICLE_ADOPTION_SET_INVALID", "current complete set invalid")))
    if not _valid_proposal(proposal) or proposal["stage"] != "ballot_ready":
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_BLOCKED", "no proposal is ready for the ballot")
    watch = payload["watch"]
    proposed_id = payload.get("proposed_definition_id")
    proposed, change_diagnostics = _check_article_change(
        current_set, change_kind, proposed_id, payload.get("replaced_article_instance_id"),
        watch, rules, definitions, fixture_id, transaction_id,
    )
    if change_diagnostics or proposed is None:
        return copy.deepcopy(before), [], change_diagnostics
    if (
        payload["proposal_id"],
        change_kind,
        proposed_id,
        payload.get("replaced_article_instance_id"),
    ) != (
        proposal["proposal_id"],
        proposal["change_kind"],
        proposal["proposed_definition_id"],
        proposal["replaced_article_instance_id"],
    ):
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_PROPOSAL_MISMATCH", "ballot differs from the unresolved proposal")
    cooldown_diagnostics = _cooldown_diagnostic(current_set, proposed["category"], watch, fixture_id, transaction_id)
    if cooldown_diagnostics:
        return copy.deepcopy(before), [], cooldown_diagnostics
    prospective, set_diagnostics = _resolve_prospective_set(
        current_set, proposed, payload["revision_id"], payload["article_instance_id"],
        watch, definitions, matrix, fixture_id, transaction_id,
    )
    if set_diagnostics or prospective is None:
        return copy.deepcopy(before), [], set_diagnostics
    electorate_result = _derive_electorate(payload.get("electorate"), payload.get("ballots"))
    if electorate_result is None:
        return _state_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_ELECTORATE_INVALID", "invalid accepted pre-vote electorate")
    _weights, eligible_weight, yes_weight, no_weight = electorate_result
    # The threshold is the one in force before this ballot, never the proposed one.
    governance = next(item for item in current_set["instances"] if item["category"] == "offices_and_votes")
    majority_rule = definitions[governance["article_definition_id"]]["hooks"][0]["payload"]["adoption_majority_rule"]
    passed = _article_vote_passes(majority_rule, yes_weight, eligible_weight)
    outcome = "passed" if passed else "failed"
    committed_set = prospective if passed else copy.deepcopy(current_set)
    committed_set["revision"] = current_set["revision"] + 1
    committed_set["revision_id"] = payload["revision_id"]
    committed_set["category_cooldowns"][proposed["category"]] = watch + rules["cooldown_completed_watches"]
    if payload.get("surface") == "port_crew_politics":
        committed_set["last_resolved_port_call_id"] = payload.get("port_call_id")
    after = copy.deepcopy(before)
    after["article_set"] = committed_set
    after["article_proposal"] = None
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
    # A failed ballot creates no Article instance, so its event names none.
    ballot_event = _event(event_ids[0], sequence + 1, watch, payload["revision_id"], payload["article_instance_id"] if passed else None, "ArticleBallotResolved", transaction_id)
    ballot_event.update({
        "proposal_id": payload["proposal_id"],
        "vote_id": payload["vote_id"],
        "proposed_definition_id": proposed_id,
        "captain_position": proposal["captain_position"],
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
    "project_injury_terms",
    "project_formal_vote_terms",
    "record_article_violation",
    "attempt_article_action",
    "open_economy_account",
    "amend_article_snapshot",
    "divide_economy_account",
    "activate_formal_challenge",
    "defer_formal_challenge",
    "resume_formal_challenge",
    "lock_and_resolve_formal_challenge",
}
ADOPTION_COMMANDS = {
    "found_article_set",
    "draft_article_proposal",
    "take_article_position",
    "enter_article_boundary",
    "lapse_refused_proposal",
    "resolve_article_ballot",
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
        if not isinstance(instance, dict) or not isinstance(hooks, list) or len(hooks) != 1 or not isinstance(hooks[0], dict):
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
    history: Optional[_ArticleReplayHistory] = None,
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

    if command in {"project_economy_terms", "project_injury_terms", "project_formal_vote_terms"}:
        if set(payload) != {"transaction_id", "snapshot_id", "context", "expected_projection"} or not isinstance(snapshot, dict):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_CONTEXT_INVALID", "projection payload or snapshot invalid")
        if command == "project_economy_terms":
            projection, errors = project_economy_terms(snapshot, payload["context"])
            namespace = "economy"
            projection_id = projection.get("snapshot_id") if isinstance(projection, dict) else None
        elif command == "project_injury_terms":
            projection, errors = project_injury_terms(snapshot, payload["context"])
            namespace = "injury"
            projection_id = projection.get("id") if isinstance(projection, dict) else None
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
            or type(before.get("watch")) is not int
            or type(occurrence.get("watch")) is not int
            or occurrence.get("watch") != before.get("watch")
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
        witnesses, witness_errors = derive_violation_witnesses(fact["action_id"], before.get("crew_status"))
        if witness_errors or witnesses != fact["witness_ids"]:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_INVALID", "witness_ids differ from the witness rule of the action")
        if (
            fact["actor_id"] != CAPTAIN_ID
            or payload.get("captain_id") != CAPTAIN_ID
            or fact["subject_id"] != snapshot["article_set_id"]
            or not fact["evidence_ids"]
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_VIOLATION_INVALID", "actor subject or evidence differs from the breach rule")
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

    if command == "attempt_article_action":
        if (
            set(payload) != {"transaction_id", "snapshot_id", "request", "expected_action_id", "expected_agreeing_officers"}
            or not isinstance(snapshot, dict)
            or not isinstance(rules, dict)
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ACTION_INVALID", "action payload or snapshot invalid")
        status = before.get("crew_status")
        trust = before.get("crew_trust")
        if (
            not isinstance(status, dict)
            or not isinstance(trust, dict)
            or sorted(status) != NAMED_CREW
            or sorted(trust) != NAMED_CREW
            or any(not _closed_string(value, CREW_STATUS) for value in status.values())
            or any(not _integer(value, -5, 5) for value in trust.values())
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ACTION_INVALID", "crew status or trust must list the five named crew")
        if not _officer_rule_valid(rules.get("officer_concurrence")):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ACTION_INVALID", "officer_concurrence rule invalid")
        action_id, valid = detect_article_action(payload["request"])
        able, agreeing = agreeing_officers(rules, status, trust)
        if not valid or action_id != payload["expected_action_id"] or agreeing != payload["expected_agreeing_officers"]:
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ACTION_INVALID", "request, detected action or agreeing officers differ")
        if action_id is None:
            return after, [], [], None
        _state, _events, _facts, guard_errors = _evaluate_authored_action(
            snapshot,
            {
                "action_id": action_id,
                "immediate_danger": payload["request"]["contact_stance"] == "hunter",
                "eligible_officer_ids": able,
                "eligible_officer_concurrence_id": agreeing[0] if agreeing else None,
                "quartermaster_concurrence_id": QUARTERMASTER_ID if QUARTERMASTER_ID in agreeing else None,
            },
            before,
        )
        if any(_diagnostic_code(item) == "ARTICLE_HARD_GUARD" for item in guard_errors):
            reason = "quartermaster_refuses" if action_id == PUNISHMENT_ACTION else "officer_refuses"
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_HARD_GUARD", f"action={action_id} reason={reason}")
        return after, [], guard_errors, None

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
        if ballot_input.get("command") != "resolve_article_ballot":
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_ADOPTION_INPUT_INVALID", "only a canonical ballot can change the snapshot")
        ballot_after, events, ballot_errors = _resolve_article_transaction_for_replay(
            {
                "fixture_id": fixture_id,
                "before": before,
                "submitted_input": ballot_input,
            },
            rules,
            definitions,
            matrix,
            history if history is not None else _ArticleReplayHistory(before),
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
        ):
            target_errors.append(_artifact_diagnostic("ARTICLE_SNAPSHOT_INVALID", fixture_id, transaction_id, "successor snapshot transaction Watch or identity differ"))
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
        if (
            set(payload) != {"transaction_id", "snapshot_id", "context", "pre_lock_roster", "expected_projection", "event_id"}
            or not isinstance(snapshot, dict)
            or not _nonempty_string(payload.get("event_id"))
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_CONTEXT_INVALID", "challenge activation payload invalid")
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
        if challenge_id in before["formal_vote_leases"]:
            return _integration_failure(
                before,
                fixture_id,
                transaction_id,
                "ARTICLE_INTEGRATION_INVALID",
                "formal-vote lease already exists",
            )
        if (
            before.get("challenge_stage") != "challenge_pending"
            or before.get("challenge_id") != challenge_id
        ):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGRATION_INVALID", "pending Week 2 challenge authority differs")
        if projection != payload.get("expected_projection"):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_PROJECTION_MISMATCH", "challenge projection differs")
        sequence = before.get("event_sequence")
        if not _integer(sequence, 0, MAX_I64 - 1) or not _integer(before.get("watch"), 0, MAX_I64):
            return _integration_failure(before, fixture_id, transaction_id, "ARTICLE_INTEGER_INVALID", "activation sequence or Watch invalid")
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
        after["event_sequence"] = sequence + 1
        event = _integration_event(
            payload["event_id"], sequence + 1, before["watch"], snapshot["article_set_revision_id"],
            None, "ChallengeActivated", transaction_id, challenge_id=challenge_id,
        )
        return after, [event], [], projection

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
            or before.get("run_loss") is not False
            or before.get("loss_reason") is not None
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
        outcome = (
            "deposed_by_vote"
            if _article_vote_passes(locked_projection["majority_rule"], challenger, eligible)
            else "captain_retained"
        )
        lease["stage"] = "resolved"
        lease["outcome"] = outcome
        after["challenge_stage"] = "resolved"
        after["run_loss"] = outcome == "deposed_by_vote"
        after["loss_reason"] = "deposed_by_vote" if after["run_loss"] else None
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


def _event_shape_errors(events: List[Dict[str, Any]], fixture_id: str, transaction_id: str) -> List[str]:
    """Every Article event carries exactly the fields its kind declares."""
    errors = []
    for event in events:
        extra = ARTICLE_EVENT_EXTRA_FIELDS.get(event.get("kind"))
        if extra is None:
            continue  # Challenge events belong to the politics contract.
        if set(event) != set(ARTICLE_EVENT_FIELDS) | set(extra) or (
            event["kind"] == "ArticleProposalWithdrawn" and event["reason"] not in WITHDRAWAL_REASONS
        ):
            errors.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, f"event={event.get('event_id')} fields differ from its kind"))
    return errors


def _minimum_event_sequence(state: Any) -> int:
    """Events the history of this state must already have written.

    6 to found, 2 for each later ballot, 1 for an open proposal, 1 for a breach, 1 for the warning of an open challenge.
    """
    if not isinstance(state, dict):
        return 0
    article_set = state.get("article_set")
    if isinstance(article_set, dict):
        revisions = [article_set.get("revision")]
    else:
        snapshots = state.get("article_snapshots")
        revisions = [item.get("article_set_revision") for item in snapshots.values() if isinstance(item, dict)] if isinstance(snapshots, dict) else []
    revision = max((value for value in revisions if type(value) is int), default=0)
    basis = state.get("ballot_basis")
    breached = isinstance(basis, dict) and basis.get("last_captain_breach_watch") is not None
    warned = _closed_string(state.get("challenge_stage"), {"challenge_pending", "active", "deferred_for_combat", "electorate_locked"})
    return 0 if revision < 1 else 6 + 2 * (revision - 1) + (state.get("article_proposal") is not None) + breached + warned


def _ballot_basis_errors(
    state: Any,
    ballot: Any,
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    fixture_id: str,
    transaction_id: str,
) -> List[str]:
    """An accepted ballot must follow from the trust, crew and last breach written in the fixture."""

    def fail(detail: str) -> List[str]:
        return [_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, detail)]

    basis = state.get("ballot_basis") if isinstance(state, dict) else None
    last_breach = basis.get("last_captain_breach_watch") if isinstance(basis, dict) else None
    if (
        not isinstance(basis, dict)
        or set(basis) != BALLOT_BASIS_KEYS
        or not _integer(basis.get("crew_aboard"), 1, SHIP_CREW_LIMIT)
        or last_breach is not None
        and not _integer(last_breach, 0, state["watch"])
    ):
        return fail("ballot basis missing or malformed")
    proposed_id = ballot["proposed_definition_id"]
    current_id = next(
        item["article_definition_id"]
        for item in state["article_set"]["instances"]
        if item["category"] == definitions[proposed_id]["category"]
    )
    tuning_errors: List[str] = []
    _validate_vote_tuning(rules, tuning_errors)
    if tuning_errors or any(_leaning_error(definitions[item]["voter_leanings"], rules) for item in (current_id, proposed_id)):
        return fail("vote rules or voter leanings invalid, so the ballots cannot be derived")
    rows, errors = derive_article_ballots(
        rules, definitions, current_id, proposed_id, basis["voter_trust"],
        state["article_proposal"]["captain_position"], captain_word_silenced(rules, last_breach, state["watch"]),
    )
    if errors or rows is None:
        return fail("ballot basis trust malformed")
    electorate = ballot["electorate"]
    weights = {voter["id"]: voter["weight"] for voter in electorate["named_voters"]}
    weights.update({cohort["id"]: sum(member["weight"] for member in cohort["members"]) for cohort in electorate["cohorts"]})
    blocks = vote_block_weights(basis["crew_aboard"])
    if any(blocks[voter] != weight for voter, weight in weights.items()):
        return fail("ballot weights differ from the crew aboard")
    if {item["voter_id"]: item["choice"] for item in ballot["ballots"]} != {
        row["voter_id"]: row["choice"] for row in rows if row["voter_id"] in weights
    }:
        return fail("ballots differ from leanings, trust and the captain's word")
    return []


def _crew_proposal_errors(
    state: Any,
    payload: Dict[str, Any],
    rules: Dict[str, Any],
    definitions: Dict[str, Dict[str, Any]],
    matrix: Dict[str, Any],
    fixture_id: str,
    transaction_id: str,
) -> List[str]:
    """An accepted crew proposal must be the one the rule itself brings, at a port call where it is due."""

    def fail(detail: str) -> List[str]:
        return [_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, detail)]

    basis = state.get("crew_proposal_basis") if isinstance(state, dict) else None
    crew = state["ballot_basis"].get("crew_aboard") if isinstance(state, dict) and isinstance(state.get("ballot_basis"), dict) else None
    tuning_errors: List[str] = []
    _validate_vote_tuning(rules, tuning_errors)
    if tuning_errors or any(_leaning_error(item.get("voter_leanings"), rules) for item in definitions.values()):
        return fail("vote rules or voter leanings invalid, so the crew proposal cannot be derived")
    if (
        not isinstance(basis, dict)
        or set(basis) != CREW_PROPOSAL_BASIS_KEYS
        or not _integer(basis.get("port_call_number"), 1, MAX_I64)
        or not _integer(basis.get("fairness"), -5, 5)
        or not _integer(basis.get("crew_proposals_so_far"), 0, MAX_I64)
        or not _integer(crew, 1, SHIP_CREW_LIMIT)
    ):
        return fail("crew proposal basis missing or malformed")
    if not crew_proposal_due(rules, state):
        return fail("no crew proposal is due at this port call")
    chosen = choose_crew_proposal(rules, definitions, matrix, state["article_set"], state["watch"], vote_block_weights(crew))
    if chosen is None or any(payload[key] != value for key, value in chosen.items()):
        return fail("crew proposal differs from the one the rule brings")
    return []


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
    if (
        not isinstance(fixture, dict)
        or set(fixture) != {"schema_version", "rules_version", "id", "purpose", "cases"}
        or type(fixture.get("schema_version")) is not int
        or fixture.get("schema_version") != 1
        or type(fixture.get("rules_version")) is not int
        or fixture.get("rules_version") != 1
        or not _nonempty_string(fixture.get("id"))
        or not _nonempty_string(fixture.get("purpose"))
        or not isinstance(fixture.get("cases"), list)
        or not fixture["cases"]
    ):
        return [_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", str(Path(path).name), "fixture", "closed fixture root invalid")]
    fixture_id = fixture.get("id", str(Path(path).name))
    for case in fixture["cases"]:
        if not isinstance(case, dict) or set(case) != {"id", "before", "submitted_inputs", "expected_events", "expected_after", "expected_projections", "run_loss", "loss_reason"}:
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, "case", "closed case keys differ"))
            continue
        declared_loss = (case.get("run_loss"), case.get("loss_reason"))
        declaration_valid = (
            case.get("run_loss") is False
            and case.get("loss_reason") is None
        ) or (
            case.get("run_loss") is True
            and case.get("loss_reason") == "deposed_by_vote"
        )
        if not declaration_valid or not isinstance(case.get("expected_projections"), list):
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "closed loss declaration or projection container differs"))
        expected_projections = case.get("expected_projections")
        if isinstance(expected_projections, list):
            for declaration in expected_projections:
                if (
                    not isinstance(declaration, dict)
                    or set(declaration)
                    != {"namespace", "projection_id", "article_snapshot_id"}
                    or not _closed_string(declaration.get("namespace"), {"economy", "injury", "politics", "politics_fact_v2"})
                    or not _nonempty_string(declaration.get("projection_id"))
                    or not _nonempty_string(declaration.get("article_snapshot_id"))
                ):
                    diagnostics.append(
                        _artifact_diagnostic(
                            "ARTICLE_FIXTURE_INVALID",
                            fixture_id,
                            case.get("id", "case"),
                            "projection declaration schema invalid",
                        )
                    )
        before = copy.deepcopy(case.get("before"))
        start = before.get("event_sequence") if isinstance(before, dict) else None
        if type(start) is int and start < _minimum_event_sequence(before):
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "event sequence starts before the events this state needs"))
        history = _ArticleReplayHistory(before)
        emitted: List[Dict[str, Any]] = []
        actual_projections: List[Dict[str, str]] = []
        inputs = case.get("submitted_inputs")
        if not isinstance(inputs, list) or not inputs:
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "submitted_inputs must be nonempty"))
            continue
        for submitted_input in inputs:
            if not isinstance(submitted_input, dict) or set(submitted_input) != {"id", "command", "payload", "expected_acceptance", "expected_diagnostics", "expected_event_ids"}:
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, "input", "closed input keys differ"))
                continue
            command = submitted_input.get("command")
            if not isinstance(command, str):
                diagnostics.append(
                    _artifact_diagnostic(
                        "ARTICLE_FIXTURE_INVALID",
                        fixture_id,
                        submitted_input.get("id", "input"),
                        "command discriminator invalid",
                    )
                )
                continue
            if command not in INTEGRATION_COMMANDS and command not in ADOPTION_COMMANDS:
                diagnostics.append(
                    _artifact_diagnostic(
                        "ARTICLE_FIXTURE_INVALID",
                        fixture_id,
                        submitted_input.get("id", "input"),
                        "command discriminator invalid",
                    )
                )
                continue
            input_payload = submitted_input.get("payload")
            if command in INTEGRATION_COMMANDS:
                after, events, actual_errors, projection = _resolve_integration_transaction(
                    fixture_id,
                    before,
                    submitted_input,
                    projection_registry,
                    occurrence_registry,
                    rules,
                    definitions,
                    matrix,
                    history,
                )
                if not actual_errors and isinstance(projection, dict):
                    if command in {"project_economy_terms", "open_economy_account"}:
                        actual_projections.append(
                            {
                                "namespace": "economy",
                                "projection_id": projection.get("snapshot_id"),
                                "article_snapshot_id": input_payload.get("snapshot_id"),
                            }
                        )
                    elif command == "project_injury_terms":
                        actual_projections.append(
                            {
                                "namespace": "injury",
                                "projection_id": projection.get("id"),
                                "article_snapshot_id": input_payload.get("snapshot_id"),
                            }
                        )
                    elif command in {
                        "project_formal_vote_terms",
                        "activate_formal_challenge",
                    }:
                        actual_projections.append(
                            {
                                "namespace": "politics",
                                "projection_id": projection.get("id"),
                                "article_snapshot_id": input_payload.get("snapshot_id"),
                            }
                        )
                    elif command == "record_article_violation":
                        actual_projections.append(
                            {
                                "namespace": "politics_fact_v2",
                                "projection_id": projection.get("id"),
                                "article_snapshot_id": input_payload.get("snapshot_id"),
                            }
                        )
            else:
                after, events, actual_errors = _resolve_article_transaction_for_replay(
                    {"fixture_id": fixture_id, "case_id": case.get("id"), "before": before, "submitted_input": submitted_input},
                    rules,
                    definitions,
                    matrix,
                    history,
                )
            transaction_id = input_payload.get("transaction_id", submitted_input.get("id", "input")) if isinstance(input_payload, dict) else submitted_input.get("id", "input")
            if actual_errors != submitted_input.get("expected_diagnostics"):
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, "diagnostics differ"))
            if (not actual_errors) is not submitted_input.get("expected_acceptance"):
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, "acceptance differs"))
            if [event.get("event_id") for event in events] != submitted_input.get("expected_event_ids"):
                diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, transaction_id, "event partition differs"))
            diagnostics.extend(_event_shape_errors(events, fixture_id, transaction_id))
            if not actual_errors and command in {"resolve_article_ballot", "amend_article_snapshot"}:
                ballot = input_payload["article_ballot_input"]["payload"] if command == "amend_article_snapshot" else input_payload
                diagnostics.extend(_ballot_basis_errors(before, ballot, rules, definitions, fixture_id, transaction_id))
            if not actual_errors and command == "draft_article_proposal" and input_payload["proposer_id"] != CAPTAIN_ID:
                diagnostics.extend(_crew_proposal_errors(before, input_payload, rules, definitions, matrix, fixture_id, transaction_id))
            emitted.extend(events)
            before = after
        if not _same_json(emitted, case.get("expected_events")):
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "full events differ"))
        if not _same_json(before, case.get("expected_after")):
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "full after state differs"))
        if actual_projections != expected_projections:
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "projection declarations differ"))
        actual_loss = (
            before.get("run_loss", False) if isinstance(before, dict) else None,
            before.get("loss_reason") if isinstance(before, dict) else None,
        )
        if actual_loss != declared_loss:
            diagnostics.append(_artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_id, case.get("id", "case"), "loss declaration differs from resolved state"))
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


def _collect_snapshots(value: Any) -> Iterable[Dict[str, Any]]:
    if isinstance(value, dict):
        if set(value) == ARTICLE_SNAPSHOT_KEYS:
            yield value
        for child in value.values():
            yield from _collect_snapshots(child)
    elif isinstance(value, list):
        for child in value:
            yield from _collect_snapshots(child)


def _option_lists(value: Any) -> Iterable[Tuple[Any, List[Any]]]:
    if isinstance(value, dict):
        if isinstance(value.get("options"), list):
            yield value.get("id"), value["options"]
        for child in value.values():
            yield from _option_lists(child)
    elif isinstance(value, list):
        for child in value:
            yield from _option_lists(child)


def verify_content_option_tags(directory: Path) -> List[str]:
    """Check every article_action in the game content. verify_foundation.py owns all other content rules."""
    field = CONTENT_OPTION_TAG["field"]
    diagnostics: List[str] = []
    for path in sorted(Path(directory).glob("*.json")):
        content, errors = load_json(path)
        if errors:
            continue
        if isinstance(content, dict):
            for section in sorted(set(content) - set(CONTENT_OPTION_TAG["where"])):
                for owner_id, options in _option_lists(content[section]):
                    if any(isinstance(item, dict) and field in item for item in options):
                        diagnostics.append(_artifact_diagnostic("ARTICLE_ACTION_INVALID", path.name, str(owner_id), f"{field} belongs only to events and crew_scenes"))
        for owner_id, options in _option_lists(content):
            tagged = [item for item in options if isinstance(item, dict) and field in item]
            if not tagged:
                continue
            for option in tagged:
                if not _closed_string(option[field], set(CONTENT_OPTION_TAG["allowed_values"])):
                    diagnostics.append(_artifact_diagnostic("ARTICLE_ACTION_INVALID", path.name, str(owner_id), f"option={option.get('id')} {field} is not an allowed action"))
            if not any(
                isinstance(item, dict) and field not in item and item.get("requires") == [] and "needs_role" not in item
                for item in options
            ):
                diagnostics.append(_artifact_diagnostic("ARTICLE_ACTION_INVALID", path.name, str(owner_id), f"no always-open option is left once {field} closes"))
    return diagnostics


def verify_contact_orders(voyage: Any) -> List[str]:
    """Every order that starts a chase or a fight with a ship that is not hunting us must be an Article action.

    voyage.json owns the orders. A new order, or a new way to start a chase, fails here until
    CONTACT_ORDER_ACTIONS names it; otherwise it would slip past Council Before Action.
    """

    def fail(detail: str) -> str:
        return _artifact_diagnostic("ARTICLE_ACTION_INVALID", "voyage.json", "contact_flow", detail)

    flow = voyage.get("contact_flow") if isinstance(voyage, dict) else None
    orders = flow.get("orders") if isinstance(flow, dict) else None
    stances = flow.get("stances") if isinstance(flow, dict) else None
    if not isinstance(orders, list) or not isinstance(stances, list) or any(not isinstance(item, dict) for item in orders + stances):
        return [fail("orders or stances missing")]
    errors: List[str] = []
    if [item.get("id") for item in orders] != CONTACT_ORDERS or [item.get("id") for item in stances] != CONTACT_STANCES:
        errors.append(fail("orders or stances differ from the ones the Article rule knows"))
    for order in orders:
        for stance in ("quarry", "wary"):
            text = order.get(stance)
            if not isinstance(text, str):
                errors.append(fail(f"order={order.get('id')} stance={stance} has no result"))
                continue
            starts = re.search(r"chase starts|short chase|full combat", text, flags=re.IGNORECASE) is not None
            if starts != ((str(order.get("id")), stance) in CONTACT_ORDER_ACTIONS):
                errors.append(fail(f"order={order.get('id')} stance={stance} starts a chase or a fight without an Article action, or names one without starting it"))
    return errors


def _find_entry(value: Any, identity: str) -> Dict[str, Any]:
    """The first object with this id anywhere below value, or an empty object."""
    if isinstance(value, dict):
        if value.get("id") == identity:
            return value
        value = list(value.values())
    for child in value if isinstance(value, list) else []:
        found = _find_entry(child, identity)
        if found:
            return found
    return {}


def _position_prices(path: Path) -> Dict[str, Any]:
    """The Fairness prices of the captain's word in article-rules.json, or nothing when the file is absent or broken."""
    rules, errors = load_json(path) if path.is_file() else (None, [])
    effects = rules.get("position_effects") if isinstance(rules, dict) and not errors else None
    return {name: effects[name].get("delta") for name in POSITION_FACTS if isinstance(effects, dict) and isinstance(effects.get(name), dict)}


def verify_neighbour_files(root: Path) -> List[str]:
    """Contract rules that other files must carry out. Each file is read only when it exists.

    main reports these beside the package's own diagnostics. verify_repository leaves them out,
    because the package cannot repair files it does not own.
    """
    foundation = Path(root) / "prototypes" / "foundation"
    gaps: List[str] = []

    def gap(name: str, detail: str) -> None:
        gaps.append(_artifact_diagnostic("ARTICLE_ACTION_INVALID", name, "neighbour", detail))

    field = CONTENT_OPTION_TAG["field"]
    for path in (foundation / "content" / "SCHEMA.md", Path(root) / "tools" / "verify_foundation.py"):
        if path.is_file() and field not in path.read_text(encoding="utf-8"):
            gap(path.name, f"does not know the option field {field}, so Measured Punishment can never be offered")

    commands = Path(root) / "docs" / "foundation" / "07-teknik-temel.md"
    if commands.is_file():
        rows = [line for line in commands.read_text(encoding="utf-8").splitlines() if line.startswith("|")]
        for start, names in (
            ("| Maddeler |", list(ARTICLE_EVENT_EXTRA_FIELDS)),
            # The question mark is the table's sign for a parameter that not every use of the command carries.
            ("| `ProposeArticle` |", ["replaced_article_instance_id?"]),
            ("| `ChooseContactOrder` |", ["payer?"]),
        ):
            text = " ".join(row for row in rows if row.startswith(start))
            for name in names:
                if f"`{name}`" not in text:
                    gap(commands.name, f"row {start} lacks {name}")
        if not any(row.startswith("| `FinishPortSales` |") for row in rows):
            gap(commands.name, "the command table lacks FinishPortSales, which ends the sale when no account can be divided")
        # The table of waiting decisions: phase, decision, the commands it accepts.
        accepts = {cells[1].strip().strip("`"): cells[2] for cells in (row.strip("|").split("|") for row in rows) if len(cells) == 3}
        if PORT_ACCOUNT_STATE not in accepts:
            gap(commands.name, f"no state {PORT_ACCOUNT_STATE}: the sale and the division must come before the crew scene and the crew Article proposal")
        else:
            for name in PORT_ACCOUNT_COMMANDS:
                if f"`{name}`" not in accepts[PORT_ACCOUNT_STATE]:
                    gap(commands.name, f"state {PORT_ACCOUNT_STATE} does not accept {name}")
        if "`ChooseDivisionStance`" in accepts.get("PortActionPending", ""):
            gap(commands.name, "state PortActionPending still accepts ChooseDivisionStance, after the crew Article proposal")
        lists = [line for line in commands.read_text(encoding="utf-8").splitlines() if line.startswith(PORT_COMMAND_LINE)]
        if not lists:
            gap(commands.name, f"no line starts with {PORT_COMMAND_LINE}, so nobody can see what PortActionPending accepts")
        for line in lists:
            # The first sentence is the list. The sentences behind it may name what is not in it.
            listed = line[len(PORT_COMMAND_LINE):].split(".")[0]
            for name in CLOSED_AFTER_CREW_PROPOSAL:
                if f"`{name}`" in listed:
                    gap(commands.name, f"the port commands list {name}, which would reopen the account after the crew Article proposal")
        if any("`InvokeArticle`" in row for row in rows):
            gap(commands.name, "InvokeArticle is still a command, but no Article defines anything to invoke")

    loaded: Dict[str, Any] = {}
    for name in ("pressure", "economy", "run", "voyage", "recovery", "politics"):
        path = foundation / f"{name}.json"
        if path.is_file():
            loaded[name], errors = load_json(path)
            gaps.extend(errors)
    if "pressure" in loaded:
        for identity, writes in (("bribe_official", True), ("silence_witness", False)):
            effects = _find_entry(loaded["pressure"], identity).get("side_effects")
            if not isinstance(effects, list) or any(BRIBE_FACT in str(item) for item in effects) is not writes:
                gap("pressure.json", f"sink={identity} {'must' if writes else 'must not'} write {BRIBE_FACT}")
    if "economy" in loaded:
        shares = loaded["economy"].get("share_blocks") if isinstance(loaded["economy"], dict) else None
        if not isinstance(shares, dict) or shares.get("minimum_pool") != "current_total_blocks":
            gap("economy.json", "share_blocks.minimum_pool must be current_total_blocks, because the total changes with the prize Article and the crew")
        # Contract 3.1: the dead leave the next account, the incapacitated keep their share.
        for name, words in (("dead_or_departed_named_crew", "next account"), ("incapacitated_named_crew", "keeps the share")):
            if words not in str(shares.get(name) if isinstance(shares, dict) else None):
                gap("economy.json", f"share_blocks.{name} must say: {words}")
        # Contract 9.1: income without a prize opens an account too, and goods left after a division open the next one.
        rule = str(shares.get("account_rule") if isinstance(shares, dict) else "").lower()
        opening = next((sentence for sentence in rule.split(".") if ACCOUNT_OPENING in sentence), "")
        missing = [word for word in ACCOUNT_OPENING_WORDS if word not in opening] + [word for word in ACCOUNT_RULE_WORDS if word not in rule]
        if missing or not opening:
            gap("economy.json", f"share_blocks.account_rule must say what opens an account; it does not name: {', '.join(missing or [ACCOUNT_OPENING])}")
        extension = loaded["economy"].get("ledger_extension") if isinstance(loaded["economy"], dict) else None
        order = str(extension.get("payment_order") if isinstance(extension, dict) else "").lower()
        places = [order.find(word) for word in PAYMENT_ORDER_WORDS]
        if -1 in places or places != sorted(places):
            gap("economy.json", "ledger_extension.payment_order must be: fees, matured debts, injury or wound claims")
        guards = extension.get("guards") if isinstance(extension, dict) else None
        guard = next((str(item) for item in guards if str(item).startswith(CONCEAL_GUARD)), "") if isinstance(guards, list) else ""
        if isinstance(extension, dict) and CONCEAL_GUARD_INCOME not in guard:
            gap("economy.json", f"ledger_extension.guards must open conceal for an account with a {CONCEAL_GUARD_INCOME}, as division_stances does")
    if "run" in loaded:
        settlement = loaded["run"].get("settlement") if isinstance(loaded["run"], dict) else None
        text = str(_find_entry(settlement, "divide").get("text"))
        if OPEN_ACCOUNT_RULE not in text or "current" in text:
            gap("run.json", "settlement step=divide must say that an open account keeps the Articles snapshot it locked")
    if "voyage" in loaded:
        text = str(_find_entry(loaded["voyage"], "buy_off").get("hunter"))
        if BRIBE_FACT not in text or "without a fact" in text:
            gap("voyage.json", f"order=buy_off stance=hunter does not write {BRIBE_FACT} when company.cash pays")
        port = loaded["voyage"].get("port") if isinstance(loaded["voyage"], dict) else None
        steps = port.get("order") if isinstance(port, dict) else None
        names = [str(item).lower() for item in steps] if isinstance(steps, list) else []
        places = [[index for index, name in enumerate(names) if word in name] for word in PORT_ORDER_BEFORE_ACTIONS]
        if any(len(found) != 1 for found in places) or places != sorted(places):
            gap("voyage.json", "port.order must be: sale, division stance, crew scene, crew Article proposal, captain actions")
        flow = loaded["voyage"].get("contact_flow") if isinstance(loaded["voyage"], dict) else None
        legal = flow.get("always_legal_order") if isinstance(flow, dict) else None
        if not isinstance(legal, dict) or any(legal.get(stance) != order for stance, order in ALWAYS_LEGAL_ORDER.items()):
            gap("voyage.json", "contact_flow.always_legal_order must be avoid for quarry and wary and engage for hunter")
        action = _find_entry(loaded["voyage"], "port_action.propose_article")
        if action and "ballot" not in str(action.get("limit")):
            gap("voyage.json", "port_action.propose_article.limit must count resolved ballots, because a withdrawn proposal keeps the vote of the port")
    if "recovery" in loaded:
        effects = _find_entry(loaded["recovery"], "pay_the_magistrate").get("effects")
        effects = [item for item in effects if isinstance(item, dict)] if isinstance(effects, list) else []
        facts = [item for item in effects if item.get("op") == "fact" and item.get("id") == BRIBE_FACT]
        if not facts:
            gap("recovery.json", f"exit=pay_the_magistrate does not write {BRIBE_FACT}")
        if any(item.get("visibility") != "witnesses_only" for item in facts):
            gap("recovery.json", f"exit=pay_the_magistrate writes {BRIBE_FACT} with another visibility than witnesses_only")
        if any(item.get("op") == "pillar" and item.get("pillar") == "fairness" for item in effects):
            gap("recovery.json", f"exit=pay_the_magistrate lowers Fairness beside {BRIBE_FACT}, which already does")
    if "politics" in loaded:
        vote = loaded["politics"].get("vote") if isinstance(loaded["politics"], dict) else None
        barred = vote.get("named_ineligible") if isinstance(vote, dict) else None
        barred = {str(item) for item in barred} if isinstance(barred, list) else set()
        # 1.0 sets only these two states; the contract also knows missing. Contract 6.1.
        if not {"dead", "incapacitated"} <= barred <= EXCLUDED_MEMBER_REASONS:
            gap("politics.json", "vote.named_ineligible must bar the same named crew as an Article ballot: dead and incapacitated")
        if _find_entry(loaded["politics"], BRIBE_FACT).get("visibility") != "witnesses_only":
            gap("politics.json", f"{BRIBE_FACT} must be witnesses_only like the breach it leads to")
        prices = _position_prices(Path(root) / "prototypes" / "articles" / "article-rules.json")
        for name, fact_id in POSITION_FACTS.items():
            pillars = _find_entry(loaded["politics"], fact_id).get("pillars")
            if not isinstance(pillars, dict) or set(pillars) != {"fairness"} or pillars["fairness"] != prices.get(name, pillars["fairness"]):
                gap("politics.json", f"{fact_id} must carry the Fairness of position_effects.{name} and nothing else")
        promise = _find_entry(loaded["politics"], "back_an_amendment")
        if promise.get("kept_by_event") != {"event": "ArticleBallotResolved", "captain_position": "support"} or promise.get("kept_by_action"):
            gap("politics.json", "back_an_amendment must be kept by a resolved Article ballot in which the captain's position was support")
    content_paths = sorted((foundation / "content").glob("*.json"))
    tagged_options = 0
    for path in content_paths:
        content, errors = load_json(path)
        for owner_id, options in _option_lists(content) if not errors else []:
            for option in options:
                tagged_options += isinstance(option, dict) and field in option
                effects = option.get("effects") if isinstance(option, dict) else None
                effects = [item for item in effects if isinstance(item, dict)] if isinstance(effects, list) else []
                facts = [item for item in effects if item.get("op") == "fact" and item.get("id") == BRIBE_FACT]
                if not facts:
                    continue
                where = f"owner={owner_id} option={option.get('id')}"
                if any(item.get("visibility") != "witnesses_only" for item in facts):
                    gap(path.name, f"{where} writes {BRIBE_FACT} with another visibility than witnesses_only")
                if not any(item.get("target") == "company.cash" and _integer(item.get("delta"), MIN_I64, -1) for item in effects):
                    gap(path.name, f"{where} writes {BRIBE_FACT} without paying from company.cash")
                if any(item.get("op") == "pillar" and item.get("pillar") == "fairness" for item in effects):
                    gap(path.name, f"{where} lowers Fairness beside {BRIBE_FACT}, which already does")
    if content_paths and not tagged_options:
        gap("content", f"no option carries {field}, so Measured Punishment can never be offered")
    return _sort_diagnostics(gaps)


def _gate_approval_rows(text: str) -> List[List[str]]:
    """The rows of the table under "Gate approvals", without its two heading lines."""
    section = re.split(r"^#+[ \t]+Gate approvals[ \t]*$", text, maxsplit=1, flags=re.MULTILINE)
    lines = re.split(r"^#", section[1], maxsplit=1, flags=re.MULTILINE)[0].splitlines() if len(section) == 2 else []
    rows = [line.strip() for line in lines if line.strip().startswith("|")]
    return [[cell.strip() for cell in row[1:].rstrip("|").split("|")] for row in rows[2:]]


def verify_gate_record(root: Path) -> List[str]:
    """Read the scorecard and the audit: an unfilled, open or refused gate record may not pass as an approval.

    main reports these beside the package's own diagnostics. verify_repository leaves them out,
    because the package is complete before its reviewers have signed. An absent file is reported there.
    """
    gaps: List[str] = []

    def gap(name: str, detail: str) -> None:
        gaps.append(_artifact_diagnostic("ARTICLE_REPOSITORY_ARTIFACT_MISSING", Path(name).name, "gate", detail))

    path = Path(root) / GATE_SCORECARD
    if path.is_file():
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), start=1):
            for marker in GATE_PLACEHOLDER.findall(line):
                gap(GATE_SCORECARD, f"line={number} placeholder {marker} was never filled in")
            if GATE_OPEN_BOX.match(line):
                gap(GATE_SCORECARD, f"line={number} box is still open")
        results = re.findall(r"^\*\*Gate result:\*\*[ \t]*(.*)$", text, flags=re.MULTILINE)
        if len(results) != 1 or not GATE_APPROVED.match(results[0]):
            gap(GATE_SCORECARD, "exactly one line must state: **Gate result:** APPROVE")
        else:
            rows = _gate_approval_rows(text)
            if sorted(row[:2] for row in rows) != sorted([role, "APPROVE"] for role in GATE_ROLES):
                gap(GATE_SCORECARD, f"the header says APPROVE, but the approvals are not one APPROVE each from: {', '.join(GATE_ROLES)}")
            elif any(len(row) < 4 or not all(row) for row in rows):
                gap(GATE_SCORECARD, "an approval does not name its reviewer or its basis")
    path = Path(root) / GATE_AUDIT
    if path.is_file():
        text = path.read_text(encoding="utf-8", errors="replace")
        verdicts = re.findall(r"^\*\*([0-9]+)\. tur kararı:[ \t]*([^*\n]*)", text, flags=re.MULTILINE)
        latest = max((int(number) for number, _verdict in verdicts), default=None)
        if latest is None or not all(GATE_APPROVED.match(verdict) for number, verdict in verdicts if int(number) == latest):
            gap(GATE_AUDIT, f"the verdict line of the last round must state APPROVE, round={latest}")
    return _sort_diagnostics(gaps)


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
    rules, rule_load_errors = load_json(rules_path)
    diagnostics.extend(rule_load_errors)
    catalog: Any = None
    matrix: Any = None
    matrix_load_errors: List[str] = []
    if catalog_path.is_file():
        catalog, catalog_load_errors = load_json(catalog_path)
        diagnostics.extend(catalog_load_errors)
    if matrix_path.is_file():
        matrix, matrix_load_errors = load_json(matrix_path)
        diagnostics.extend(matrix_load_errors)
    if isinstance(rules, dict) and catalog_path.is_file():
        diagnostics.extend(verify_article_catalog(catalog_path, rules))
    if isinstance(catalog, dict) and isinstance(catalog.get("definitions"), list):
        definitions = {
            item.get("id"): item
            for item in catalog["definitions"]
            if isinstance(item, dict) and _nonempty_string(item.get("id"))
        }
    else:
        definitions = {}
    if matrix_path.is_file() and not matrix_load_errors:
        diagnostics.extend(
            verify_conflict_matrix(
                matrix_path,
                rules if isinstance(rules, dict) else {},
                definitions,
            )
        )
    economy_path = root / "prototypes" / "foundation" / "economy.json"
    if economy_path.is_file() and isinstance(rules, dict) and definitions:
        economy, economy_load_errors = load_json(economy_path)
        diagnostics.extend(economy_load_errors)
        if not economy_load_errors:
            diagnostics.extend(verify_economy_alignment(economy, rules, catalog))
    voyage_path = root / "prototypes" / "foundation" / "voyage.json"
    if voyage_path.is_file():
        voyage, voyage_load_errors = load_json(voyage_path)
        diagnostics.extend(voyage_load_errors or verify_contact_orders(voyage))
    diagnostics.extend(verify_content_option_tags(root / "prototypes" / "foundation" / "content"))
    replay_ready = isinstance(rules, dict) and isinstance(matrix, dict) and bool(definitions)

    projection_registry = _ProjectionBindingRegistry()
    occurrence_registry: Dict[str, Dict[str, Any]] = {}
    fixture_paths = sorted((root / "prototypes" / "articles" / "fixtures").glob("*.json"))
    repository_fixture_ids: List[Any] = []
    repository_case_ids: List[Any] = []
    repository_input_ids: List[Any] = []
    accepted_count = 0
    rejected_count = 0
    known_snapshots: Dict[str, Dict[str, Any]] = {}
    for fixture_path in fixture_paths:
        fixture, fixture_load_errors = load_json(fixture_path)
        diagnostics.extend(fixture_load_errors)
        for snapshot in _collect_snapshots(fixture):
            snapshot_id = snapshot.get("snapshot_id")
            if not _nonempty_string(snapshot_id):
                continue
            if known_snapshots.setdefault(snapshot_id, snapshot) != snapshot:
                diagnostics.append(
                    _artifact_diagnostic("ARTICLE_FIXTURE_INVALID", fixture_path.name, "snapshots", f"snapshot_id={snapshot_id} has two contents")
                )
        if replay_ready and not fixture_load_errors:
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
        if not isinstance(fixture, dict):
            continue
        repository_fixture_ids.append(fixture.get("id"))
        if not isinstance(fixture.get("cases"), list):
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
    valid_fixture_ids = [
        value for value in repository_fixture_ids if _nonempty_string(value)
    ]
    duplicate_fixture_ids = sorted(
        {
            value
            for value in valid_fixture_ids
            if valid_fixture_ids.count(value) > 1
        }
    )
    for duplicate_fixture_id in duplicate_fixture_ids:
        diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_REPOSITORY_COUNT_INVALID",
                "repository",
                "fixtures",
                f"duplicate_fixture_id={duplicate_fixture_id}",
            )
        )
    if (
        len(fixture_paths) != 15
        or len(set(valid_fixture_ids)) != 15
        or len(repository_case_ids) != 23
        or len(repository_input_ids) != 68
        or len(set(value for value in repository_case_ids if _nonempty_string(value))) != 23
        or len(set(value for value in repository_input_ids if _nonempty_string(value))) != 68
        or (accepted_count, rejected_count) != (55, 13)
    ):
        diagnostics.append(
            _artifact_diagnostic(
                "ARTICLE_REPOSITORY_COUNT_INVALID",
                "repository",
                "fixtures",
                "expected=15_files/15_unique_fixture_ids/23_cases/68_inputs/55_accepted/13_rejected",
            )
        )
    return _sort_diagnostics(diagnostics)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    diagnostics = verify_repository(args.root) + verify_neighbour_files(args.root) + verify_gate_record(args.root)
    if diagnostics:
        for diagnostic in diagnostics:
            print(diagnostic, file=sys.stderr)
        print(f"M0 Week 3 verification failed: {len(diagnostics)} diagnostics", file=sys.stderr)
        return 1
    print(
        "M0 Week 3 verification passed: 12 Article definitions, 15 fixture files, 23 cases, "
        "68 submitted inputs (55 accepted, 13 rejected)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
