import copy
import csv
import io
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.verify_m0_week2 import (
    build_politics_source_catalog,
    verify_grievance_fixture,
    verify_ledger_fixture,
    verify_ledger_rules,
    verify_politics_rules,
    verify_vote_fixture,
)


ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / "prototypes" / "economy" / "ledger-rules.json"
ECONOMY_FIXTURES_PATH = ROOT / "prototypes" / "economy" / "fixtures"
POLITICS_RULES_PATH = ROOT / "prototypes" / "politics" / "politics-rules.json"
GRIEVANCE_FIXTURES_PATH = ROOT / "prototypes" / "politics" / "grievance-fixtures"
VOTE_FIXTURES_PATH = ROOT / "prototypes" / "politics" / "vote-fixtures"
EXPECTED_GRIEVANCE_FIXTURES = {
    "001_injury_compensation_resolved.json": "prototype.politics.grievance.001_injury_compensation_resolved",
    "002_broken_promise_escalates.json": "prototype.politics.grievance.002_broken_promise_escalates",
    "003_retreat_shared_petition.json": "prototype.politics.grievance.003_retreat_shared_petition",
    "004_articles_violation_challenge.json": "prototype.politics.grievance.004_articles_violation_challenge",
    "005_rumor_without_evidence_rejected.json": "prototype.politics.grievance.005_rumor_without_evidence_rejected",
}
EXPECTED_VOTE_FIXTURES = {
    "001_clear_captain_victory.json": "prototype.politics.vote.001_clear_captain_victory",
    "002_clear_deposition.json": "prototype.politics.vote.002_clear_deposition",
    "003_marginal_seeded_vote.json": "prototype.politics.vote.003_marginal_seeded_vote",
    "004_articles_coalition_vote.json": "prototype.politics.vote.004_articles_coalition_vote",
    "005_combat_deferred_vote.json": "prototype.politics.vote.005_combat_deferred_vote",
}
EXPECTED_ECONOMY_FIXTURES = {
    "001_basic_cash_prize.json": "prototype.economy.fixture.001_basic_cash_prize",
    "002_retain_supplies_equipment.json": "prototype.economy.fixture.002_retain_supplies_equipment",
    "003_fees_and_debt.json": "prototype.economy.fixture.003_fees_and_debt",
    "004_injury_compensation.json": "prototype.economy.fixture.004_injury_compensation",
    "005_mandatory_reserve.json": "prototype.economy.fixture.005_mandatory_reserve",
    "006_weighted_officer_shares.json": "prototype.economy.fixture.006_weighted_officer_shares",
    "007_prize_vessel_liquidation_risk.json": "prototype.economy.fixture.007_prize_vessel_liquidation_risk",
    "008_cargo_lost_at_sea.json": "prototype.economy.fixture.008_cargo_lost_at_sea",
    "009_player_surrender_concession.json": "prototype.economy.fixture.009_player_surrender_concession",
    "010_final_settlement_rounding.json": "prototype.economy.fixture.010_final_settlement_rounding",
}


class LedgerValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))
        rule_errors = verify_ledger_rules(RULES_PATH)
        if rule_errors:
            raise AssertionError("ledger rules invalid:\n" + "\n".join(rule_errors))

    def fixture(self):
        return {
            "schema_version": 1,
            "rules_version": 1,
            "id": "test.fixture.minimal_transfer",
            "purpose": "Exercise one balanced gross-source transfer.",
            "opening_state": {
                "capacity_limit": 0,
                "accounts": {
                    "external.prize_origin": 0,
                    "company.cash": 0,
                },
                "asset_lots": [],
                "obligations": [],
                "in_flight_clearing": {},
            },
            "article_terms_snapshot": {
                "snapshot_id": "snapshot.test.basic",
                "source_article_id": "article.test.basic",
                "reserve_rule": {"kind": "fixed", "amount": 0},
                "claimants": [
                    {
                        "claimant_id": "captain.test",
                        "destination_account_id": "captain.personal_share",
                        "share_units": 1,
                    }
                ],
                "vote_override": None,
            },
            "normalized_aftermath_inputs": [
                {
                    "id": "aftermath.test.prize",
                    "kind": "PrizeSecured",
                    "source_system": "test",
                    "source_event_id": "test.event.prize",
                    "fact_instance_id": "fact.test.prize",
                }
            ],
            "transactions": [
                {
                    "id": "tx.test.source",
                    "stage": "gross_source",
                    "kind": "source",
                    "reason_fact_instance_id": "fact.test.prize",
                    "postings": [
                        {
                            "account_id": "company.cash",
                            "delta": 100,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "external.prize_origin",
                            "delta": -100,
                            "currency": "piece_of_eight",
                        },
                    ],
                }
            ],
            "facts": [
                {
                    "fact_instance_id": "fact.test.prize",
                    "fact_id": "PrizeSecured",
                    "source_transaction_id": "tx.test.source",
                    "visible": True,
                    "payload": {"amount": 100},
                }
            ],
            "expected_closing_state": {
                "accounts": {
                    "external.prize_origin": -100,
                    "company.cash": 100,
                },
                "asset_lots": [],
                "obligations": [],
                "in_flight_clearing": {},
                "live_capacity_units": 0,
            },
            "run_loss": False,
            "loss_reason": None,
            "audit_explanation": "A cash prize enters through an explicit external counterparty.",
        }

    def verify(self, fixture):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            return verify_ledger_fixture(path, self.rules)

    def add_fact(self, fixture, instance_id, fact_id, transaction_id, payload=None):
        fixture["facts"].append(
            {
                "fact_instance_id": instance_id,
                "fact_id": fact_id,
                "source_transaction_id": transaction_id,
                "visible": True,
                "payload": payload or {},
            }
        )

    def division_fixture(self):
        fixture = self.fixture()
        fixture["id"] = "test.fixture.division"
        snapshot = {
            "snapshot_id": "snapshot.test.division",
            "source_article_id": "article.test.division",
            "reserve_rule": {"kind": "fixed", "amount": 8},
            "claimants": [
                {
                    "claimant_id": "crew.test",
                    "destination_account_id": "crew.distributed_shares",
                    "share_units": 3,
                },
                {
                    "claimant_id": "captain.test",
                    "destination_account_id": "captain.personal_share",
                    "share_units": 2,
                },
            ],
            "vote_override": None,
        }
        fixture["article_terms_snapshot"] = snapshot
        fixture["transactions"].extend(
            [
                {
                    "id": "tx.test.reserve",
                    "stage": "mandatory_reserve",
                    "kind": "reserve",
                    "reason_fact_instance_id": "fact.test.prize",
                    "article_terms_snapshot": copy.deepcopy(snapshot),
                    "postings": [
                        {
                            "account_id": "company.cash",
                            "delta": -8,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "company.common_reserve",
                            "delta": 8,
                            "currency": "piece_of_eight",
                        },
                    ],
                },
                {
                    "id": "tx.test.fund",
                    "stage": "fund_distributable",
                    "kind": "transfer",
                    "reason_fact_instance_id": "fact.test.prize",
                    "postings": [
                        {
                            "account_id": "company.cash",
                            "delta": -92,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "company.distributable_pool",
                            "delta": 92,
                            "currency": "piece_of_eight",
                        },
                    ],
                    "expected_in_flight_clearing": {
                        "company.distributable_pool": 92
                    },
                },
                {
                    "id": "tx.test.division",
                    "stage": "divide_shares",
                    "kind": "division",
                    "reason_fact_instance_id": "fact.test.prize",
                    "article_terms_snapshot": copy.deepcopy(snapshot),
                    "postings": [
                        {
                            "account_id": "company.distributable_pool",
                            "delta": -92,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "crew.distributed_shares",
                            "delta": 54,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "captain.personal_share",
                            "delta": 36,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "company.rounding_remainder",
                            "delta": 2,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "company.rounding_remainder",
                            "delta": -2,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "company.common_reserve",
                            "delta": 2,
                            "currency": "piece_of_eight",
                        },
                    ],
                    "emitted_fact_instance_ids": ["fact.test.division"],
                    "division": {
                        "distributable_pool": 92,
                        "total_share_units": 5,
                        "unit_value": 18,
                        "allocations": [
                            {
                                "claimant_id": "crew.test",
                                "destination_account_id": "crew.distributed_shares",
                                "share_units": 3,
                                "amount": 54,
                            },
                            {
                                "claimant_id": "captain.test",
                                "destination_account_id": "captain.personal_share",
                                "share_units": 2,
                                "amount": 36,
                            },
                        ],
                        "remainder": 2,
                    },
                    "expected_in_flight_clearing": {},
                },
            ]
        )
        self.add_fact(
            fixture,
            "fact.test.division",
            "CompanyDivisionCompleted",
            "tx.test.division",
            {
                "distributable_pool": 92,
                "article_snapshot_id": "snapshot.test.division",
                "claimants": copy.deepcopy(
                    fixture["transactions"][-1]["division"]["allocations"]
                ),
                "total_share_units": 5,
                "unit_value": 18,
                "remainder": 2,
                "captain_share_delta": 36,
            },
        )
        fixture["expected_closing_state"]["accounts"] = {
            "external.prize_origin": -100,
            "company.cash": 0,
            "company.common_reserve": 10,
            "company.distributable_pool": 0,
            "company.rounding_remainder": 0,
            "crew.distributed_shares": 54,
            "captain.personal_share": 36,
        }
        return fixture

    def liquidation_fixture(self):
        fixture = self.fixture()
        fixture["id"] = "test.fixture.liquidation"
        lot = {
            "id": "lot.test.cargo",
            "kind": "cargo",
            "holder_account_id": "ship.carried_cargo",
            "status": "held",
            "quantity": 1,
            "capacity_units": 1,
            "appraised_value": 100,
            "source_prize_id": "prize.test",
            "source_fact_instance_id": "fact.test.prize",
            "metadata": {"cargo_id": "cargo.test"},
        }
        fixture["opening_state"] = {
            "capacity_limit": 1,
            "accounts": {"ship.carried_cargo": 100},
            "asset_lots": [copy.deepcopy(lot)],
            "obligations": [],
            "in_flight_clearing": {},
        }
        fixture["transactions"] = [
            {
                "id": "tx.test.liquidate",
                "stage": "liquidate",
                "kind": "transfer",
                "reason_fact_instance_id": "fact.test.prize",
                "liquidation_quote_id": "quote.test.cargo",
                "postings": [
                    {
                        "account_id": "ship.carried_cargo",
                        "delta": -100,
                        "currency": "piece_of_eight",
                    },
                    {
                        "account_id": "company.cash",
                        "delta": 80,
                        "currency": "piece_of_eight",
                    },
                    {
                        "account_id": "external.market_variance",
                        "delta": 20,
                        "currency": "piece_of_eight",
                    },
                ],
                "asset_mutations": [
                    {
                        "op": "consume",
                        "lot_id": "lot.test.cargo",
                        "final_status": "liquidated",
                    }
                ],
            }
        ]
        fixture["facts"][0]["source_transaction_id"] = "tx.test.liquidate"
        fixture["liquidation_quotes"] = [
            {
                "quote_id": "quote.test.cargo",
                "asset_lot_id": "lot.test.cargo",
                "port_id": "port.test",
                "context_id": "context.test",
                "carrying_appraisal": 100,
                "revaluation_items": [
                    {"kind": "market", "amount": -20, "source_id": "market.test"}
                ],
                "gross_cash_proceeds": 80,
                "provenance": {
                    "source_content_id": "content.test.quote",
                    "source_fact_instance_id": "fact.test.prize",
                },
                "rounding_rule": "integer_exact",
            }
        ]
        closed_lot = copy.deepcopy(lot)
        closed_lot.update(
            {"status": "liquidated", "capacity_units": 0, "appraised_value": 0}
        )
        fixture["expected_closing_state"] = {
            "accounts": {
                "ship.carried_cargo": 0,
                "company.cash": 80,
                "external.market_variance": 20,
            },
            "asset_lots": [closed_lot],
            "obligations": [],
            "in_flight_clearing": {},
            "live_capacity_units": 0,
        }
        return fixture

    def loss_fixture(self):
        fixture = self.liquidation_fixture()
        fixture["id"] = "test.fixture.loss"
        fixture.pop("liquidation_quotes")
        transaction = fixture["transactions"][0]
        transaction.update(
            {
                "id": "tx.test.loss",
                "stage": "carry_cargo",
                "kind": "loss",
                "postings": [
                    {
                        "account_id": "ship.carried_cargo",
                        "delta": -100,
                        "currency": "piece_of_eight",
                    },
                    {
                        "account_id": "external.sea_loss",
                        "delta": 100,
                        "currency": "piece_of_eight",
                    },
                ],
                "asset_mutations": [
                    {
                        "op": "consume",
                        "lot_id": "lot.test.cargo",
                        "final_status": "lost",
                    }
                ],
            }
        )
        transaction.pop("liquidation_quote_id")
        fixture["facts"][0]["source_transaction_id"] = "tx.test.loss"
        fixture["expected_closing_state"]["accounts"] = {
            "ship.carried_cargo": 0,
            "external.sea_loss": 100,
        }
        fixture["expected_closing_state"]["asset_lots"][0]["status"] = "lost"
        return fixture

    def assert_has_prefix(self, errors, code, fixture_id, transaction_id):
        prefix = f"[{code}] fixture={fixture_id} transaction={transaction_id}"
        self.assertTrue(
            any(error.startswith(prefix) for error in errors),
            f"missing diagnostic prefix {prefix!r} in {errors!r}",
        )

    def test_unbalanced_transaction_is_rejected(self):
        fixture = self.fixture()
        fixture["transactions"][0]["postings"][1]["delta"] = -99

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "POSTINGS_UNBALANCED", fixture["id"], "tx.test.source"
        )

    def test_negative_internal_asset_closing_balance_is_rejected(self):
        fixture = self.fixture()
        fixture["transactions"][0]["postings"][0]["delta"] = -100
        fixture["transactions"][0]["postings"][1]["delta"] = 100
        fixture["expected_closing_state"]["accounts"]["company.cash"] = -100
        fixture["expected_closing_state"]["accounts"]["external.prize_origin"] = 100

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "NEGATIVE_BALANCE", fixture["id"], "tx.test.source"
        )

    def test_duplicate_stable_ids_are_rejected(self):
        fixture = self.fixture()
        duplicate = copy.deepcopy(fixture["transactions"][0])
        duplicate["postings"] = [
            {
                "account_id": "company.cash",
                "delta": 0,
                "currency": "piece_of_eight",
            },
            {
                "account_id": "external.prize_origin",
                "delta": 0,
                "currency": "piece_of_eight",
            },
        ]
        fixture["transactions"].append(duplicate)

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "DUPLICATE_ID", fixture["id"], "tx.test.source"
        )

    def test_minimal_balanced_transfer_passes(self):
        self.assertEqual([], self.verify(self.fixture()))

    def test_division_allocations_must_match_claimant_postings(self):
        fixture = self.division_fixture()
        division = fixture["transactions"][-1]
        division["postings"][1]["delta"] = 55
        division["postings"][2]["delta"] = 35
        fixture["expected_closing_state"]["accounts"]["crew.distributed_shares"] = 55
        fixture["expected_closing_state"]["accounts"]["captain.personal_share"] = 35
        fixture["facts"][-1]["payload"]["captain_share_delta"] = 35

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "DIVISION_POSTINGS_MISMATCH", fixture["id"], "tx.test.division"
        )

    def test_division_remainder_must_transit_rounding_account(self):
        fixture = self.division_fixture()
        division = fixture["transactions"][-1]
        division["postings"] = [
            posting
            for posting in division["postings"]
            if posting["account_id"] != "company.rounding_remainder"
        ]

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "DIVISION_REMAINDER_PATH_INVALID", fixture["id"], "tx.test.division"
        )

    def test_balanced_division_with_transient_remainder_passes(self):
        self.assertEqual([], self.verify(self.division_fixture()))

    def test_liquidation_requires_quote(self):
        fixture = self.liquidation_fixture()
        fixture["transactions"][0].pop("liquidation_quote_id")

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "LIQUIDATION_QUOTE_REQUIRED", fixture["id"], "tx.test.liquidate"
        )

    def test_liquidation_quote_must_match_postings_and_consumed_lot(self):
        fixture = self.liquidation_fixture()
        fixture["transactions"][0]["postings"][1]["delta"] = 79
        fixture["transactions"][0]["postings"][2]["delta"] = 21
        fixture["expected_closing_state"]["accounts"]["company.cash"] = 79
        fixture["expected_closing_state"]["accounts"]["external.market_variance"] = 21

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "LIQUIDATION_POSTINGS_MISMATCH", fixture["id"], "tx.test.liquidate"
        )

    def test_bound_liquidation_passes(self):
        self.assertEqual([], self.verify(self.liquidation_fixture()))

    def test_loss_status_must_match_external_counterparty(self):
        fixture = self.loss_fixture()
        fixture["transactions"][0]["asset_mutations"][0][
            "final_status"
        ] = "forfeited"
        fixture["expected_closing_state"]["asset_lots"][0]["status"] = "forfeited"

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "DISPOSAL_MISMATCH", fixture["id"], "tx.test.loss"
        )

    def test_bound_sea_loss_passes(self):
        self.assertEqual([], self.verify(self.loss_fixture()))

    def test_fixed_reserve_underfunding_before_division_is_rejected(self):
        fixture = self.division_fixture()
        reserve = fixture["transactions"][1]
        reserve["postings"][0]["delta"] = -7
        reserve["postings"][1]["delta"] = 7
        fixture["transactions"][2]["postings"][0]["delta"] = -92
        fixture["expected_closing_state"]["accounts"]["company.cash"] = 1
        fixture["expected_closing_state"]["accounts"]["company.common_reserve"] = 9

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "RESERVE_UNDERFUNDED", fixture["id"], "tx.test.division"
        )

    def test_omitted_mandatory_reserve_before_division_is_rejected(self):
        fixture = self.division_fixture()
        fixture["transactions"].pop(1)
        fixture["expected_closing_state"]["accounts"]["company.cash"] = 8
        fixture["expected_closing_state"]["accounts"]["company.common_reserve"] = 2

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "RESERVE_REQUIRED", fixture["id"], "tx.test.division"
        )

    def test_reserve_kind_and_value_field_must_match(self):
        fixture = self.fixture()
        fixture["article_terms_snapshot"]["reserve_rule"] = {
            "kind": "percentage_floor",
            "amount": 8,
        }

        errors = self.verify(fixture)

        self.assertTrue(
            any(error.startswith("[ARTICLE_RESERVE_RULE_INVALID]") for error in errors),
            errors,
        )

    def test_boolean_versions_are_rejected_as_non_integers(self):
        fixture = self.fixture()
        fixture["schema_version"] = True
        fixture["rules_version"] = True

        errors = self.verify(fixture)

        self.assertTrue(any(error.startswith("[SCHEMA_VERSION_INVALID]") for error in errors), errors)
        self.assertTrue(any(error.startswith("[RULES_VERSION_MISMATCH]") for error in errors), errors)

    def test_malformed_stable_id_returns_diagnostic_instead_of_raising(self):
        fixture = self.fixture()
        fixture["transactions"][0]["id"] = []

        errors = self.verify(fixture)

        self.assertTrue(any(error.startswith("[STABLE_ID_INVALID]") for error in errors), errors)

    def test_wrong_closing_collection_types_are_rejected(self):
        fixture = self.fixture()
        fixture["expected_closing_state"]["asset_lots"] = {}
        fixture["expected_closing_state"]["obligations"] = {}

        errors = self.verify(fixture)

        self.assertTrue(any(error.startswith("[CLOSING_ASSETS_INVALID]") for error in errors), errors)
        self.assertTrue(any(error.startswith("[CLOSING_OBLIGATIONS_INVALID]") for error in errors), errors)

    def test_division_must_consume_full_live_distributable_pool(self):
        fixture = self.division_fixture()
        transaction = fixture["transactions"][-1]
        transaction["division"].update(
            {"distributable_pool": 90, "unit_value": 18, "remainder": 0}
        )
        transaction["postings"] = [
            {
                "account_id": "company.distributable_pool",
                "delta": -90,
                "currency": "piece_of_eight",
            },
            {
                "account_id": "crew.distributed_shares",
                "delta": 54,
                "currency": "piece_of_eight",
            },
            {
                "account_id": "captain.personal_share",
                "delta": 36,
                "currency": "piece_of_eight",
            },
        ]
        transaction["expected_in_flight_clearing"] = {
            "company.distributable_pool": 2
        }
        fixture["facts"][-1]["payload"].update(
            {"distributable_pool": 90, "remainder": 0}
        )
        fixture["expected_closing_state"]["accounts"][
            "company.distributable_pool"
        ] = 2
        fixture["expected_closing_state"]["accounts"]["company.common_reserve"] = 8
        fixture["expected_closing_state"]["in_flight_clearing"] = {
            "company.distributable_pool": 2
        }

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "DIVISION_POOL_NOT_FULL", fixture["id"], "tx.test.division"
        )

    def test_asset_consumption_requires_authorized_transaction_semantics(self):
        fixture = self.liquidation_fixture()
        transaction = fixture["transactions"][0]
        transaction["kind"] = "revalue"
        transaction.pop("liquidation_quote_id")
        transaction["asset_mutations"][0]["final_status"] = "consumed"
        transaction["postings"] = [
            {
                "account_id": "ship.carried_cargo",
                "delta": -100,
                "currency": "piece_of_eight",
            },
            {
                "account_id": "external.market_variance",
                "delta": 100,
                "currency": "piece_of_eight",
            },
        ]
        fixture.pop("liquidation_quotes")
        fixture["expected_closing_state"]["accounts"] = {
            "ship.carried_cargo": 0,
            "external.market_variance": 100,
        }
        fixture["expected_closing_state"]["asset_lots"][0]["status"] = "consumed"

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors,
            "ASSET_CONSUMPTION_UNAUTHORIZED",
            fixture["id"],
            "tx.test.liquidate",
        )

    def test_reserve_is_required_before_funding_pool_without_division(self):
        fixture = self.division_fixture()
        fixture["transactions"].pop()
        fixture["transactions"].pop(1)
        fixture["facts"].pop()
        fixture["expected_closing_state"]["accounts"] = {
            "external.prize_origin": -100,
            "company.cash": 8,
            "company.distributable_pool": 92,
        }
        fixture["expected_closing_state"]["in_flight_clearing"] = {
            "company.distributable_pool": 92
        }

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors, "RESERVE_REQUIRED", fixture["id"], "tx.test.fund"
        )

    def test_boolean_quote_and_allocation_numbers_are_rejected(self):
        liquidation = self.liquidation_fixture()
        quote = liquidation["liquidation_quotes"][0]
        quote["carrying_appraisal"] = 1
        quote["revaluation_items"][0]["amount"] = 0
        quote["gross_cash_proceeds"] = True
        liquidation["opening_state"]["accounts"]["ship.carried_cargo"] = 1
        liquidation["opening_state"]["asset_lots"][0]["appraised_value"] = 1
        liquidation["transactions"][0]["postings"][0]["delta"] = -1
        liquidation["transactions"][0]["postings"][1]["delta"] = 1
        liquidation["transactions"][0]["postings"][2]["delta"] = 0
        liquidation["expected_closing_state"]["accounts"]["company.cash"] = 1
        liquidation["expected_closing_state"]["accounts"][
            "external.market_variance"
        ] = 0

        quote_errors = self.verify(liquidation)

        self.assertTrue(
            any(error.startswith("[QUOTE_ARITHMETIC_INVALID]") for error in quote_errors),
            quote_errors,
        )

        division = self.division_fixture()
        division["transactions"][-1]["division"]["allocations"][0][
            "amount"
        ] = True

        division_errors = self.verify(division)

        self.assertTrue(
            any(error.startswith("[DIVISION_ARITHMETIC_INVALID]") for error in division_errors),
            division_errors,
        )

    def test_malformed_claimant_units_return_diagnostics_without_raising(self):
        fixture = self.division_fixture()
        fixture["article_terms_snapshot"]["claimants"][0]["share_units"] = []
        fixture["transactions"][1]["article_terms_snapshot"] = copy.deepcopy(
            fixture["article_terms_snapshot"]
        )
        fixture["transactions"][-1]["article_terms_snapshot"] = copy.deepcopy(
            fixture["article_terms_snapshot"]
        )

        errors = self.verify(fixture)

        self.assertTrue(
            any(error.startswith("[NONNEGATIVE_INTEGER_REQUIRED]") for error in errors),
            errors,
        )

    def test_malformed_obligation_priority_returns_diagnostics_without_raising(self):
        fixture = self.fixture()
        fixture["opening_state"]["accounts"]["company.debt_obligation"] = -20
        fixture["opening_state"]["obligations"] = [
            {
                "id": "obligation.test.a",
                "kind": "debt",
                "claimant_id": "creditor.test.a",
                "priority": [],
                "maturity": "matured",
                "mandatory": True,
                "original_amount": 10,
                "paid_amount": 0,
                "remaining_amount": 10,
                "source_fact_instance_id": "fact.test.prize",
            },
            {
                "id": "obligation.test.b",
                "kind": "debt",
                "claimant_id": "creditor.test.b",
                "priority": 20,
                "maturity": "matured",
                "mandatory": True,
                "original_amount": 10,
                "paid_amount": 0,
                "remaining_amount": 10,
                "source_fact_instance_id": "fact.test.prize",
            },
        ]
        fixture["transactions"].append(
            {
                "id": "tx.test.repay",
                "stage": "fees_and_debts",
                "kind": "debt_repay",
                "reason_fact_instance_id": "fact.test.prize",
                "postings": [
                    {
                        "account_id": "company.cash",
                        "delta": -5,
                        "currency": "piece_of_eight",
                    },
                    {
                        "account_id": "company.debt_obligation",
                        "delta": 5,
                        "currency": "piece_of_eight",
                    },
                ],
                "obligation_mutations": [
                    {
                        "op": "repay",
                        "obligation_id": "obligation.test.a",
                        "amount": 5,
                    }
                ],
            }
        )

        errors = self.verify(fixture)

        self.assertTrue(
            any(error.startswith("[OBLIGATION_PRIORITY_INVALID]") for error in errors),
            errors,
        )

    def test_malformed_obligation_amount_returns_diagnostics_without_raising(self):
        fixture = self.fixture()
        fixture["opening_state"]["accounts"]["company.debt_obligation"] = 0
        fixture["opening_state"]["obligations"] = [
            {
                "id": "obligation.test.bad_amount",
                "kind": "debt",
                "claimant_id": "creditor.test",
                "priority": 20,
                "maturity": "matured",
                "mandatory": True,
                "original_amount": 10,
                "paid_amount": 0,
                "remaining_amount": [],
                "source_fact_instance_id": "fact.test.prize",
            }
        ]

        errors = self.verify(fixture)

        self.assertTrue(
            any(error.startswith("[NONNEGATIVE_INTEGER_REQUIRED]") for error in errors),
            errors,
        )

    def test_ordinary_transfer_cannot_terminalize_asset_lot(self):
        fixture = self.liquidation_fixture()
        transaction = fixture["transactions"][0]
        transaction["stage"] = "carry_cargo"
        transaction.pop("liquidation_quote_id")
        transaction["postings"] = [
            {
                "account_id": "ship.carried_cargo",
                "delta": 0,
                "currency": "piece_of_eight",
            },
            {
                "account_id": "ship.carried_prize",
                "delta": 0,
                "currency": "piece_of_eight",
            },
        ]
        transaction["no_op"] = True
        transaction["asset_mutations"] = [
            {
                "op": "transfer",
                "lot_id": "lot.test.cargo",
                "holder_account_id": "ship.carried_cargo",
                "status": "lost",
            }
        ]
        fixture.pop("liquidation_quotes")
        fixture["expected_closing_state"]["accounts"] = {
            "ship.carried_cargo": 100
        }
        fixture["expected_closing_state"]["asset_lots"][0]["status"] = "lost"
        fixture["expected_closing_state"]["asset_lots"][0]["appraised_value"] = 100
        fixture["expected_closing_state"]["asset_lots"][0]["capacity_units"] = 1
        fixture["expected_closing_state"]["live_capacity_units"] = 0

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors,
            "ASSET_TERMINALIZATION_UNAUTHORIZED",
            fixture["id"],
            "tx.test.liquidate",
        )

    def test_malformed_claimant_destination_id_returns_diagnostic(self):
        fixture = self.division_fixture()
        fixture["article_terms_snapshot"]["claimants"][0][
            "destination_account_id"
        ] = []
        fixture["transactions"][1]["article_terms_snapshot"] = copy.deepcopy(
            fixture["article_terms_snapshot"]
        )
        fixture["transactions"][-1]["article_terms_snapshot"] = copy.deepcopy(
            fixture["article_terms_snapshot"]
        )

        errors = self.verify(fixture)

        self.assertTrue(
            any(error.startswith("[STABLE_ID_INVALID]") for error in errors), errors
        )

    def test_malformed_expected_closing_lot_ids_return_diagnostics(self):
        fixture = self.liquidation_fixture()
        first = fixture["expected_closing_state"]["asset_lots"][0]
        first["id"] = []
        second = copy.deepcopy(first)
        second["id"] = {}
        fixture["expected_closing_state"]["asset_lots"].append(second)

        errors = self.verify(fixture)

        self.assertTrue(
            any(error.startswith("[STABLE_ID_INVALID]") for error in errors), errors
        )

    def test_malformed_expected_closing_obligation_ids_return_diagnostics(self):
        fixture = self.fixture()
        obligation = {
            "id": [],
            "kind": "debt",
            "claimant_id": "creditor.test",
            "priority": 20,
            "maturity": "future",
            "mandatory": False,
            "original_amount": 0,
            "paid_amount": 0,
            "remaining_amount": 0,
            "source_fact_instance_id": "fact.test.prize",
        }
        second = copy.deepcopy(obligation)
        second["id"] = {}
        fixture["expected_closing_state"]["obligations"] = [obligation, second]

        errors = self.verify(fixture)

        self.assertTrue(
            any(error.startswith("[STABLE_ID_INVALID]") for error in errors), errors
        )

    def test_revalue_mutation_requires_revalue_transaction_kind(self):
        fixture = self.liquidation_fixture()
        fixture["id"] = "test.fixture.cross_kind_revalue"
        fixture.pop("liquidation_quotes")
        fixture["transactions"] = [
            {
                "id": "tx.test.source_revalue",
                "stage": "gross_source",
                "kind": "source",
                "reason_fact_instance_id": "fact.test.prize",
                "postings": [
                    {
                        "account_id": "ship.carried_cargo",
                        "delta": 10,
                        "currency": "piece_of_eight",
                    },
                    {
                        "account_id": "external.prize_origin",
                        "delta": -10,
                        "currency": "piece_of_eight",
                    },
                ],
                "asset_mutations": [
                    {
                        "op": "revalue",
                        "lot_id": "lot.test.cargo",
                        "new_appraised_value": 110,
                    }
                ],
            }
        ]
        fixture["facts"][0]["source_transaction_id"] = "tx.test.source_revalue"
        expected_lot = copy.deepcopy(fixture["opening_state"]["asset_lots"][0])
        expected_lot["appraised_value"] = 110
        fixture["expected_closing_state"] = {
            "accounts": {
                "ship.carried_cargo": 110,
                "external.prize_origin": -10,
            },
            "asset_lots": [expected_lot],
            "obligations": [],
            "in_flight_clearing": {},
            "live_capacity_units": 1,
        }

        errors = self.verify(fixture)

        self.assert_has_prefix(
            errors,
            "REVALUE_KIND_REQUIRED",
            fixture["id"],
            "tx.test.source_revalue",
        )


class EconomyFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))

    def test_repository_contains_exactly_the_ten_locked_fixtures(self):
        actual = {
            path.name for path in ECONOMY_FIXTURES_PATH.glob("*.json")
        }

        self.assertEqual(set(EXPECTED_ECONOMY_FIXTURES), actual)

    def test_repository_fixtures_use_locked_ids_and_validate(self):
        for filename, expected_id in EXPECTED_ECONOMY_FIXTURES.items():
            with self.subTest(filename=filename):
                path = ECONOMY_FIXTURES_PATH / filename
                fixture = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(expected_id, fixture.get("id"))
                self.assertEqual(1, fixture.get("schema_version"))
                self.assertEqual(1, fixture.get("rules_version"))
                self.assertNotIn("fixture_version", fixture)
                self.assertEqual([], verify_ledger_fixture(path, self.rules))

    def verify_mutation(self, filename, mutate):
        fixture = json.loads(
            (ECONOMY_FIXTURES_PATH / filename).read_text(encoding="utf-8")
        )
        mutate(fixture)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / filename
            path.write_text(json.dumps(fixture), encoding="utf-8")
            return verify_ledger_fixture(path, self.rules)

    def assert_mutation_code(self, filename, code, mutate):
        errors = self.verify_mutation(filename, mutate)
        self.assertTrue(
            any(error.startswith(f"[{code}]") for error in errors), errors
        )

    def test_locked_gross_value_cannot_be_mutated_with_matching_closing_state(self):
        def mutate(fixture):
            fixture["transactions"][0]["postings"][0]["delta"] = 121
            fixture["transactions"][0]["postings"][1]["delta"] = -121
            fixture["transactions"][1]["postings"][0]["delta"] = -13
            fixture["transactions"][1]["postings"][1]["delta"] = 13
            fixture["expected_closing_state"]["accounts"][
                "external.prize_origin"
            ] = -121
            fixture["expected_closing_state"]["accounts"]["external.port_fees"] = 13

        self.assert_mutation_code(
            "001_basic_cash_prize.json", "LOCKED_FIXTURE_MISMATCH", mutate
        )

    def test_locked_quote_context_cannot_change(self):
        self.assert_mutation_code(
            "007_prize_vessel_liquidation_risk.json",
            "LOCKED_FIXTURE_MISMATCH",
            lambda fixture: fixture["liquidation_quotes"][0].update(
                {"context_id": "context.wrong"}
            ),
        )

    def test_surrender_bridge_payload_must_equal_combat_fixture_event(self):
        def mutate(fixture):
            fixture["normalized_aftermath_inputs"][0]["source_event"]["data"][
                "value"
            ] = 8

        self.assert_mutation_code(
            "009_player_surrender_concession.json", "COMBAT_BRIDGE_MISMATCH", mutate
        )

    def test_final_settlement_preserves_locked_opening_captain_share(self):
        def mutate(fixture):
            fixture["opening_state"]["accounts"]["captain.personal_share"] = 49
            fixture["expected_closing_state"]["accounts"][
                "captain.personal_share"
            ] = 71

        self.assert_mutation_code(
            "010_final_settlement_rounding.json",
            "LOCKED_FIXTURE_MISMATCH",
            mutate,
        )

    def test_weighted_officer_units_are_individually_locked(self):
        def mutate(fixture):
            fixture["article_terms_snapshot"]["claimants"][0]["share_units"] = 15
            fixture["article_terms_snapshot"]["claimants"][1]["share_units"] = 4
            for transaction in fixture["transactions"]:
                if "article_terms_snapshot" in transaction:
                    transaction["article_terms_snapshot"] = copy.deepcopy(
                        fixture["article_terms_snapshot"]
                    )
                if transaction.get("kind") == "division":
                    transaction["division"]["allocations"][0]["share_units"] = 15
                    transaction["division"]["allocations"][0]["amount"] = 75
                    transaction["division"]["allocations"][1]["share_units"] = 4
                    transaction["division"]["allocations"][1]["amount"] = 20
            fixture["facts"][-1]["payload"]["claimants"] = copy.deepcopy(
                fixture["transactions"][-1]["division"]["allocations"]
            )

        self.assert_mutation_code(
            "006_weighted_officer_shares.json",
            "LOCKED_FIXTURE_MISMATCH",
            mutate,
        )

    def test_basic_cash_prize_fact_gross_value_is_bound_to_locked_source(self):
        self.assert_mutation_code(
            "001_basic_cash_prize.json",
            "LOCKED_FIXTURE_MISMATCH",
            lambda fixture: fixture["facts"][0]["payload"].update(
                {"gross_value": 121}
            ),
        )

    def test_blocked_fixture_reserve_target_is_locked_while_unfunded(self):
        self.assert_mutation_code(
            "005_mandatory_reserve.json",
            "LOCKED_FIXTURE_MISMATCH",
            lambda fixture: fixture["article_terms_snapshot"][
                "reserve_rule"
            ].update({"amount": 15}),
        )

    def test_retained_asset_source_fact_gross_reconciles_to_journal(self):
        self.assert_mutation_code(
            "002_retain_supplies_equipment.json",
            "SOURCE_PROVENANCE_MISMATCH",
            lambda fixture: fixture["facts"][0]["payload"].update(
                {"gross_value": 999}
            ),
        )

    def test_prize_vessel_combat_provenance_resolves_to_normalized_source(self):
        self.assert_mutation_code(
            "007_prize_vessel_liquidation_risk.json",
            "SOURCE_PROVENANCE_MISMATCH",
            lambda fixture: fixture["facts"][0]["payload"].update(
                {"combat_provenance": "prototype.combat.fixture.003_player_surrender"}
            ),
        )

    def test_source_provenance_covers_asset_and_quote_boundaries(self):
        cases = [
            (
                "created lot",
                "002_retain_supplies_equipment.json",
                lambda fixture: fixture["transactions"][0]["asset_mutations"][0][
                    "lot"
                ].update({"source_fact_instance_id": "fact.unrelated"}),
            ),
            (
                "extracted lot",
                "002_retain_supplies_equipment.json",
                lambda fixture: fixture["transactions"][1]["asset_mutations"][0][
                    "extracted_lot"
                ].update({"source_fact_instance_id": "fact.unrelated"}),
            ),
            (
                "cargo source value",
                "008_cargo_lost_at_sea.json",
                lambda fixture: fixture["facts"][0]["payload"].update(
                    {"cargo_value": 81}
                ),
            ),
            (
                "quote provenance",
                "007_prize_vessel_liquidation_risk.json",
                lambda fixture: fixture["liquidation_quotes"][0][
                    "provenance"
                ].update({"source_fact_instance_id": "fact.unrelated"}),
            ),
        ]
        for label, filename, mutate in cases:
            with self.subTest(label=label):
                self.assert_mutation_code(
                    filename, "SOURCE_PROVENANCE_MISMATCH", mutate
                )


class PoliticsValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads(POLITICS_RULES_PATH.read_text(encoding="utf-8"))
        errors = verify_politics_rules(POLITICS_RULES_PATH)
        if errors:
            raise AssertionError("politics rules invalid:\n" + "\n".join(errors))

    def fact(self, instance_id="fact.1", semantic_id="AftermathRetreatRecorded"):
        return {
            "id": instance_id,
            "semantic_fact_id": semantic_id,
            "source_system": "combat",
            "source_event_id": "event.1",
            "source_sequence": 1,
            "watch": 3,
            "actor_id": "captain.player",
            "subject_id": "ship.player",
            "severity": 3,
            "interpretation": "The captain ordered a retreat.",
            "visibility_rule": "witnesses_only",
            "witness_ids": ["crew.anne", "crew.bob"],
            "causation_id": "cause.1",
        }

    def receipt(self, fact_id="fact.1", observer_id="crew.anne", channel="direct"):
        return {
            "id": f"receipt.{fact_id}.{observer_id}",
            "fact_instance_id": fact_id,
            "observer_id": observer_id,
            "channel": channel,
            "delivery_watch": 3,
            "source_id": "captain.player",
            "source_receipt_id": None,
            "player_visible": False,
            "fidelity": 100,
            "claim": None if channel != "rumor" else {
                "proposition_type": "conduct",
                "subject_id": "captain.player",
                "predicate": "retreated",
                "object": True,
            },
            "canonical_evidence": channel != "rumor",
        }

    def grievance_fixture(self):
        return {
            "schema_version": 1,
            "rules_version": 1,
            "id": "politics.grievance.test",
            "purpose": "Validate grievance evidence and lifecycle.",
            "fact_instances": [self.fact()],
            "observation_receipts": [self.receipt()],
            "beliefs": [],
            "relationships": [],
            "legitimacy": {
                "fairness": 0,
                "fortune": 0,
                "courage": 0,
                "seamanship": 0,
                "overall_confidence": 0,
            },
            "promises": [],
            "grievances": [{
                "id": "grievance.1",
                "definition_id": "grievance.captain_retreat",
                "owner_id": "crew.anne",
                "target_id": "captain.player",
                "evidence_receipt_ids": ["receipt.fact.1.crew.anne"],
                "demand": "Explain the retreat.",
                "severity": 3,
                "stage": "presented",
                "created_watch": 3,
                "deadline_watch": 5,
                "supporter_ids": ["crew.bob"],
                "repeat_merge_key": "captain_retreat:captain.player",
                "resolution_paths": ["answered", "withdrawn", "escalated"],
                "history": [
                    {"from": None, "to": "forming", "watch": 3, "fact_instance_id": "fact.1"},
                    {"from": "forming", "to": "petition_pending", "watch": 3, "fact_instance_id": "fact.1"},
                    {"from": "petition_pending", "to": "presented", "watch": 3, "fact_instance_id": "fact.1"},
                ],
            }],
            "intents": [],
            "pending_politics": [],
            "challenge": None,
            "explanation": {
                "visible_source_ids": [],
                "contribution_lines": [],
                "deadline_lines": [{
                    "grievance_id": "grievance.1",
                    "deadline_watch": 5,
                    "resolution_paths": ["answered", "withdrawn", "escalated"],
                }],
                "forecast": None,
                "electorate_exclusions": [],
                "margin_provenance": [],
                "resolution_line": None,
                "template_fallback": True,
            },
            "run_loss": False,
            "loss_reason": None,
        }

    def vote_fixture(self):
        fixture = self.grievance_fixture()
        fixture["id"] = "politics.vote.test"
        fixture["challenge"] = {
            "id": "challenge.1",
            "challenger_id": "crew.anne",
            "captain_id": "captain.player",
            "stage": "resolved",
            "article_terms_snapshot_id": "articles.1",
            "article_terms_snapshot": {
                "id": "articles.1",
                "electorate_rule": "eligible_named_and_cohort_members",
                "majority_rule": "strict_challenger",
            },
            "history": [
                {"from": None, "to": "warning", "watch": 4},
                {"from": "warning", "to": "organizing", "watch": 4},
                {"from": "organizing", "to": "challenge_pending", "watch": 5},
                {"from": "challenge_pending", "to": "active", "watch": 5},
                {"from": "active", "to": "electorate_locked", "watch": 5},
                {"from": "electorate_locked", "to": "resolved", "watch": 5},
            ],
            "combat_danger": False,
        }
        fixture["electorate"] = {
            "id": "electorate.1",
            "article_terms_snapshot_id": "articles.1",
            "named_voters": [
                {"id": "crew.anne", "status": "active", "article_eligible": True, "weight": 1},
                {"id": "crew.bob", "status": "active", "article_eligible": True, "weight": 1},
            ],
            "cohorts": [],
            "excluded_members": [],
            "eligible_weight": 2,
            "membership_proof": ["crew.anne", "crew.bob"],
        }
        fixture["contributions"] = [
            {"id": "contribution.anne.base", "ballot_id": "ballot.anne", "rule_id": "appraisal.courage", "source_id": "fact.1", "value": 3, "repeat_stack_key": "appraisal.courage:fact.1:ballot.anne"},
            {"id": "contribution.bob.base", "ballot_id": "ballot.bob", "rule_id": "appraisal.grievance", "source_id": "grievance.1", "value": -3, "repeat_stack_key": "appraisal.grievance:grievance.1:ballot.bob"},
        ]
        fixture["margins"] = []
        fixture["ballots"] = [
            {"id": "ballot.anne", "voter_id": "crew.anne", "weight": 1, "base_score": 3, "classification": "definite_captain", "margin_id": None, "final_score": 3, "choice": "captain"},
            {"id": "ballot.bob", "voter_id": "crew.bob", "weight": 1, "base_score": -3, "classification": "definite_challenger", "margin_id": None, "final_score": -3, "choice": "challenger"},
        ]
        fixture["forecast"] = {"captain_min": 1, "captain_max": 1, "challenger_min": 1, "challenger_max": 1}
        fixture["resolution"] = {"captain_weight": 1, "challenger_weight": 1, "winner": "captain", "tie_policy": "captain_retained", "completed_formal_vote": True}
        fixture["explanation"]["contribution_lines"] = ["contribution.anne.base", "contribution.bob.base"]
        fixture["explanation"]["forecast"] = copy.deepcopy(fixture["forecast"])
        fixture["explanation"]["resolution_line"] = "captain_retained"
        return fixture

    def verify_grievance(self, fixture, source_catalog=None):
        source_catalog = source_catalog or {fact["id"]: fact for fact in fixture["fact_instances"]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            return verify_grievance_fixture(path, self.rules, source_catalog)

    def verify_vote(self, fixture, source_catalog=None, rules=None):
        source_catalog = source_catalog or {fact["id"]: fact for fact in fixture["fact_instances"]}
        rules = rules or self.rules
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            return verify_vote_fixture(path, rules, source_catalog)

    def assert_code(self, errors, code):
        self.assertTrue(any(error.startswith(f"[{code}]") for error in errors), errors)

    def test_occurrence_identity_and_receipt_pair_uniqueness(self):
        fixture = self.grievance_fixture()
        fixture["fact_instances"].append(self.fact("fact.2"))
        fixture["observation_receipts"].append(self.receipt("fact.2"))
        self.assertEqual([], self.verify_grievance(fixture))
        fixture["observation_receipts"].append(copy.deepcopy(fixture["observation_receipts"][0]))
        self.assert_code(self.verify_grievance(fixture), "RECEIPT_PAIR_DUPLICATE")

    def test_rumor_cannot_be_canonical_grievance_evidence(self):
        fixture = self.grievance_fixture()
        fixture["observation_receipts"][0] = self.receipt(channel="rumor")
        self.assert_code(self.verify_grievance(fixture), "RUMOR_EVIDENCE_INVALID")

    def test_severity_is_not_a_lifecycle_stage_and_transitions_are_closed(self):
        fixture = self.grievance_fixture()
        fixture["grievances"][0]["stage"] = 3
        self.assert_code(self.verify_grievance(fixture), "GRIEVANCE_STAGE_INVALID")
        fixture = self.grievance_fixture()
        fixture["grievances"][0]["history"][1]["to"] = "resolved"
        self.assert_code(self.verify_grievance(fixture), "GRIEVANCE_TRANSITION_INVALID")
        fixture = self.grievance_fixture()
        fixture["promises"] = [{"id": "promise.1", "owner_id": "captain.player", "beneficiary_id": "crew.anne", "demand": "Pay arrears", "effect": "Trust rises", "created_watch": 3, "deadline_watch": 5, "evidence_receipt_ids": ["receipt.fact.1.crew.anne"], "stage": "fulfilled", "breach_fact_instance_id": None, "history": [{"from": None, "to": "offered", "watch": 3}, {"from": "offered", "to": "fulfilled", "watch": 4}]}]
        self.assert_code(self.verify_grievance(fixture), "PROMISE_TRANSITION_INVALID")

    def test_illegal_challenge_transition_rejects(self):
        fixture = self.vote_fixture()
        fixture["challenge"]["history"][1]["to"] = "active"
        self.assert_code(self.verify_vote(fixture), "CHALLENGE_TRANSITION_INVALID")

    def test_forged_contribution_total_rejects(self):
        fixture = self.vote_fixture()
        fixture["ballots"][0]["base_score"] = 4
        fixture["ballots"][0]["final_score"] = 4
        self.assert_code(self.verify_vote(fixture), "CONTRIBUTION_TOTAL_MISMATCH")

    def test_locked_politics_numeric_bounds_reject(self):
        fixture = self.grievance_fixture()
        fixture["beliefs"] = [{
            "id": "belief.negative",
            "observer_id": "crew.anne",
            "proposition": {"proposition_type": "conduct", "subject_id": "captain.player", "value": "unfair"},
            "confidence": -1,
            "stance": "rejects",
            "supporting_receipt_ids": ["receipt.fact.1.crew.anne"],
            "contradicting_receipt_ids": [],
            "update_rule_id": "belief.direct",
            "audit": {"before_confidence": 0, "after_confidence": -1},
        }]
        self.assert_code(self.verify_grievance(fixture), "BELIEF_CONFIDENCE_INVALID")

        for pillar, value in (("fairness", 6), ("seamanship", -6)):
            fixture = self.grievance_fixture()
            fixture["legitimacy"][pillar] = value
            self.assert_code(self.verify_grievance(fixture), "LEGITIMACY_BOUNDS_INVALID")

    def test_ballot_base_clamps_after_ordered_contribution_sum(self):
        fixture = self.vote_fixture()
        rules = copy.deepcopy(self.rules)
        additions = []
        for offset in range(4):
            rule_id = f"appraisal.clamp.{offset}"
            rules["appraisal_rules"].append({
                "id": rule_id,
                "priority": 11 + offset,
                "source_layer": "fact",
                "predicate": "AftermathRetreatRecorded",
                "voter_predicate": "canonical_observer",
                "value": 5,
                "visibility": "canonical_visible",
                "repeat_stack_key": "rule_source_ballot",
                "clamp": {"minimum": -5, "maximum": 5},
            })
            additions.append({
                "id": f"contribution.anne.clamp.{offset}",
                "ballot_id": "ballot.anne",
                "rule_id": rule_id,
                "source_id": "fact.1",
                "value": 5,
                "repeat_stack_key": f"{rule_id}:fact.1:ballot.anne",
            })
        fixture["contributions"][1:1] = additions
        fixture["ballots"][0].update({"base_score": 20, "final_score": 20})
        fixture["explanation"]["contribution_lines"] = [item["id"] for item in fixture["contributions"]]
        self.assertEqual([], self.verify_vote(fixture, rules=rules))

    def test_ballot_base_rejects_signed_64_overflow_before_clamp(self):
        fixture = self.vote_fixture()
        rules = copy.deepcopy(self.rules)
        overflow_rules = [
            ("appraisal.overflow.max", 11, 9223372036854775807),
            ("appraisal.overflow.one", 12, 1),
        ]
        additions = []
        for rule_id, priority, value in overflow_rules:
            rules["appraisal_rules"].append({
                "id": rule_id,
                "priority": priority,
                "source_layer": "fact",
                "predicate": "AftermathRetreatRecorded",
                "voter_predicate": "canonical_observer",
                "value": value,
                "visibility": "canonical_visible",
                "repeat_stack_key": "rule_source_ballot",
                "clamp": {"minimum": -9223372036854775808, "maximum": 9223372036854775807},
            })
            additions.append({
                "id": f"contribution.anne.{priority}",
                "ballot_id": "ballot.anne",
                "rule_id": rule_id,
                "source_id": "fact.1",
                "value": value,
                "repeat_stack_key": f"{rule_id}:fact.1:ballot.anne",
            })
        fixture["contributions"][1:1] = additions
        self.assert_code(self.verify_vote(fixture, rules=rules), "BALLOT_BASE_OVERFLOW")

    def test_economy_occurrences_require_closed_normalization_rules(self):
        rules = copy.deepcopy(self.rules)
        matching = [
            rule for rule in rules["normalization_rules"]
            if rule.get("source_fact_instance_id") == "prototype.economy.fact.004.injury_claim"
        ]
        self.assertTrue(matching, "injury claim normalization must be explicit")
        rules["normalization_rules"].remove(matching[0])
        catalog, errors = build_politics_source_catalog(ROOT, rules)
        self.assertNotIn("prototype.economy.fact.004.injury_claim", catalog)
        self.assertTrue(any(error.startswith("[ECONOMY_NORMALIZATION_MISSING]") for error in errors), errors)

    def test_normalization_mapping_mutation_rejects(self):
        mutated = copy.deepcopy(self.rules)
        matching = [
            rule for rule in mutated["normalization_rules"]
            if rule.get("source_fact_instance_id") == "prototype.economy.fact.004.injury_claim"
        ]
        self.assertTrue(matching, "injury claim normalization must be explicit")
        matching[0]["field_rules"]["actor_id"] = {"constant": "crew.forged"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "politics-rules.json"
            path.write_text(json.dumps(mutated), encoding="utf-8")
            self.assert_code(verify_politics_rules(path), "NORMALIZATION_RULE_INVALID")

    def test_catalog_rejects_malformed_normalization_field_spec_without_raising(self):
        mutated = copy.deepcopy(self.rules)
        injury_rule = next(
            rule for rule in mutated["normalization_rules"]
            if rule.get("source_fact_instance_id") == "prototype.economy.fact.004.injury_claim"
        )
        injury_rule["field_rules"]["actor_id"] = "not-a-mapping"
        catalog, errors = build_politics_source_catalog(ROOT, mutated)
        self.assertNotIn("prototype.economy.fact.004.injury_claim", catalog)
        self.assert_code(errors, "NORMALIZATION_RULE_INVALID")

    def test_cli_reports_malformed_normalization_without_traceback(self):
        mutated = copy.deepcopy(self.rules)
        injury_rule = next(
            rule for rule in mutated["normalization_rules"]
            if rule.get("source_fact_instance_id") == "prototype.economy.fact.004.injury_claim"
        )
        injury_rule["field_rules"]["actor_id"] = "not-a-mapping"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prototypes = root / "prototypes"
            prototypes.mkdir()
            (prototypes / "economy").symlink_to(ROOT / "prototypes" / "economy", target_is_directory=True)
            (prototypes / "combat").symlink_to(ROOT / "prototypes" / "combat", target_is_directory=True)
            politics = prototypes / "politics"
            politics.mkdir()
            (politics / "politics-rules.json").write_text(json.dumps(mutated), encoding="utf-8")
            (politics / "grievance-fixtures").symlink_to(GRIEVANCE_FIXTURES_PATH, target_is_directory=True)
            (politics / "vote-fixtures").symlink_to(VOTE_FIXTURES_PATH, target_is_directory=True)
            result = subprocess.run(
                ["python3", "tools/verify_m0_week2.py", "--root", str(root)],
                cwd=ROOT,
                text=True,
                capture_output=True,
            )
        output = result.stdout + result.stderr
        self.assertNotEqual(0, result.returncode, output)
        self.assertIn("[NORMALIZATION_RULE_INVALID]", output)
        self.assertNotIn("Traceback", output)

    def test_duplicate_ineligible_and_overlapping_electorate_members_reject(self):
        fixture = self.vote_fixture()
        fixture["electorate"]["named_voters"].append(copy.deepcopy(fixture["electorate"]["named_voters"][0]))
        self.assert_code(self.verify_vote(fixture), "ELECTORATE_MEMBER_DUPLICATE")
        fixture = self.vote_fixture()
        fixture["electorate"]["named_voters"][0]["status"] = "dead"
        self.assert_code(self.verify_vote(fixture), "ELECTORATE_MEMBER_INELIGIBLE")
        fixture = self.vote_fixture()
        fixture["electorate"]["cohorts"] = [{"id": "cohort.deck", "eligible_count": 1, "members": [{"id": "crew.anne", "status": "active", "article_eligible": True, "weight": 1}]}]
        self.assert_code(self.verify_vote(fixture), "ELECTORATE_MEMBERSHIP_OVERLAP")

    def test_margin_is_bounded_ordered_single_use_and_marginal_only(self):
        fixture = self.vote_fixture()
        fixture["margins"] = [{"id": "margin.1", "stream": "fixture", "ballot_id": "ballot.anne", "value": 1, "order": 0, "before_cursor": 0, "after_cursor": 1}]
        fixture["ballots"][0]["margin_id"] = "margin.1"
        fixture["ballots"][0]["final_score"] = 4
        self.assert_code(self.verify_vote(fixture), "NON_MARGINAL_MARGIN_INVALID")
        fixture = self.vote_fixture()
        fixture["ballots"][0].update({"base_score": 0, "classification": "marginal", "margin_id": "margin.1", "final_score": 2, "choice": "captain"})
        fixture["contributions"][0]["value"] = 0
        fixture["margins"] = [{"id": "margin.1", "stream": "fixture", "ballot_id": "ballot.anne", "value": 2, "order": 0, "before_cursor": 0, "after_cursor": 1}]
        self.assert_code(self.verify_vote(fixture), "MARGIN_VALUE_INVALID")
        fixture["margins"][0]["value"] = 1
        fixture["margins"].append({"id": "margin.1", "stream": "fixture", "ballot_id": "ballot.bob", "value": 0, "order": 2, "before_cursor": 0, "after_cursor": 1})
        self.assert_code(self.verify_vote(fixture), "MARGIN_PROVENANCE_INVALID")

    def test_tie_preserves_captain_and_cannot_depose(self):
        fixture = self.vote_fixture()
        self.assertEqual([], self.verify_vote(fixture))
        fixture["resolution"]["winner"] = "challenger"
        fixture["run_loss"] = True
        fixture["loss_reason"] = "deposed_by_vote"
        self.assert_code(self.verify_vote(fixture), "VOTE_RESOLUTION_INVALID")

    def test_combat_danger_defers_without_lock_ballots_or_margin(self):
        fixture = self.vote_fixture()
        fixture["challenge"]["stage"] = "deferred_for_combat"
        fixture["challenge"]["combat_danger"] = True
        fixture["challenge"]["history"] = fixture["challenge"]["history"][:4] + [{"from": "active", "to": "deferred_for_combat", "watch": 5}]
        fixture["electorate"] = None
        fixture["contributions"] = []
        fixture["margins"] = []
        fixture["ballots"] = []
        fixture["forecast"] = None
        fixture["resolution"] = None
        fixture["explanation"]["contribution_lines"] = []
        fixture["explanation"]["forecast"] = None
        fixture["explanation"]["resolution_line"] = None
        self.assertEqual([], self.verify_vote(fixture))
        fixture["margins"] = [{"id": "margin.1", "stream": "fixture", "ballot_id": "ballot.anne", "value": 0, "order": 0, "before_cursor": 0, "after_cursor": 1}]
        self.assert_code(self.verify_vote(fixture), "COMBAT_DEFER_CONSUMPTION_INVALID")

    def test_deposition_requires_completed_losing_formal_vote(self):
        fixture = self.grievance_fixture()
        fixture["run_loss"] = True
        fixture["loss_reason"] = "deposed_by_vote"
        self.assert_code(self.verify_grievance(fixture), "POLITICS_LOSS_INVALID")
        fixture = self.vote_fixture()
        fixture["resolution"].update({"captain_weight": 0, "challenger_weight": 2, "winner": "challenger", "completed_formal_vote": False})
        fixture["ballots"][0].update({"base_score": -3, "classification": "definite_challenger", "final_score": -3, "choice": "challenger"})
        fixture["contributions"][0]["value"] = -3
        fixture["forecast"] = {"captain_min": 0, "captain_max": 0, "challenger_min": 2, "challenger_max": 2}
        fixture["explanation"]["forecast"] = copy.deepcopy(fixture["forecast"])
        fixture["run_loss"] = True
        fixture["loss_reason"] = "deposed_by_vote"
        self.assert_code(self.verify_vote(fixture), "POLITICS_LOSS_INVALID")

    def test_repository_catalog_derives_combat_002_retreat_from_ordered_event(self):
        catalog, errors = build_politics_source_catalog(ROOT, self.rules)
        self.assertEqual([], errors)
        fact = catalog["prototype.politics.fact.combat.002.player_escape"]
        self.assertEqual("AftermathRetreatRecorded", fact["semantic_fact_id"])
        self.assertEqual(55, fact["source_sequence"])
        fixture = self.grievance_fixture()
        fixture["fact_instances"] = [copy.deepcopy(fact)]
        fixture["observation_receipts"][0]["fact_instance_id"] = fact["id"]
        fixture["observation_receipts"][0]["id"] = "receipt.retreat.anne"
        fixture["observation_receipts"][0]["source_id"] = fact["actor_id"]
        fixture["observation_receipts"][0]["delivery_watch"] = fact["watch"]
        fixture["grievances"][0]["evidence_receipt_ids"] = ["receipt.retreat.anne"]
        fixture["grievances"][0]["history"][0]["fact_instance_id"] = fact["id"]
        fixture["explanation"]["visible_source_ids"] = []
        self.assertEqual([], self.verify_grievance(fixture, catalog))
        fixture["fact_instances"][0]["source_sequence"] = 54
        self.assert_code(self.verify_grievance(fixture, catalog), "SOURCE_CATALOG_MISMATCH")
        fixture["fact_instances"][0] = copy.deepcopy(fact)
        fixture["fact_instances"][0]["source_event_id"] = "forged.event"
        self.assert_code(self.verify_grievance(fixture, catalog), "SOURCE_CATALOG_MISMATCH")

    def test_lifecycle_histories_require_exact_initial_states_and_full_vote_path(self):
        fixture = self.vote_fixture()
        fixture["challenge"]["history"] = [{"from": None, "to": "resolved", "watch": 5}]
        self.assert_code(self.verify_vote(fixture), "CHALLENGE_TRANSITION_INVALID")
        fixture = self.grievance_fixture()
        fixture["grievances"][0]["history"] = [{"from": None, "to": "presented", "watch": 3, "fact_instance_id": "fact.1"}]
        self.assert_code(self.verify_grievance(fixture), "GRIEVANCE_TRANSITION_INVALID")

    def test_ballots_are_unique_complete_and_cohort_members_are_eligible(self):
        fixture = self.vote_fixture()
        fixture["ballots"][1]["id"] = "ballot.anne"
        self.assert_code(self.verify_vote(fixture), "BALLOT_ID_DUPLICATE")
        fixture = self.vote_fixture()
        fixture["ballots"][1]["voter_id"] = "crew.anne"
        self.assert_code(self.verify_vote(fixture), "BALLOT_VOTER_DUPLICATE")
        fixture = self.vote_fixture()
        fixture["ballots"] = fixture["ballots"][:1]
        fixture["contributions"] = fixture["contributions"][:1]
        self.assert_code(self.verify_vote(fixture), "BALLOT_VOTER_MISSING")
        fixture = self.vote_fixture()
        fixture["electorate"]["cohorts"] = [{
            "id": "cohort.deck",
            "eligible_count": 1,
            "members": [{"id": "crew.cara", "status": "dead", "article_eligible": True, "weight": 1}],
        }]
        fixture["electorate"]["membership_proof"].append("crew.cara")
        fixture["electorate"]["eligible_weight"] = 3
        self.assert_code(self.verify_vote(fixture), "ELECTORATE_MEMBER_INELIGIBLE")

    def test_appraisal_set_and_repeat_keys_are_derived(self):
        fixture = self.vote_fixture()
        fixture["contributions"].pop()
        self.assert_code(self.verify_vote(fixture), "CONTRIBUTION_SET_MISMATCH")
        fixture = self.vote_fixture()
        invented = copy.deepcopy(fixture["contributions"][0])
        invented["id"] = "contribution.invented"
        fixture["contributions"].append(invented)
        self.assert_code(self.verify_vote(fixture), "CONTRIBUTION_SET_MISMATCH")
        fixture = self.vote_fixture()
        fixture["contributions"][0]["repeat_stack_key"] = "authored.escape"
        self.assert_code(self.verify_vote(fixture), "CONTRIBUTION_REPEAT_KEY_MISMATCH")

    def test_relationship_trust_appraisal_is_source_derived(self):
        fixture = self.vote_fixture()
        fixture["relationships"] = [{
            "id": "relationship.anne.captain",
            "from_id": "crew.anne",
            "to_id": "captain.player",
            "trust": 4,
            "debt": 0,
            "fear": 0,
            "closeness": 0,
        }]
        contribution = {
            "id": "contribution.anne.relationship",
            "ballot_id": "ballot.anne",
            "rule_id": "appraisal.relationship_trust",
            "source_id": "relationship.anne.captain",
            "value": 4,
            "repeat_stack_key": "appraisal.relationship_trust:relationship.anne.captain:ballot.anne",
        }
        fixture["contributions"].append(contribution)
        fixture["ballots"][0].update({"base_score": 7, "final_score": 7})
        fixture["explanation"]["contribution_lines"].append(contribution["id"])
        self.assertEqual([], self.verify_vote(fixture))
        contribution["value"] = 3
        self.assert_code(self.verify_vote(fixture), "CONTRIBUTION_VALUE_MISMATCH")
        contribution["value"] = 5
        fixture["relationships"][0]["trust"] = 6
        fixture["ballots"][0].update({"base_score": 8, "final_score": 8})
        self.assert_code(self.verify_vote(fixture), "RELATIONSHIP_BOUNDS_INVALID")

    def test_rules_file_is_fully_locked(self):
        mutated = copy.deepcopy(self.rules)
        mutated["observation_receipt_schema"]["channels"].append("gossip")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "politics-rules.json"
            path.write_text(json.dumps(mutated), encoding="utf-8")
            self.assert_code(verify_politics_rules(path), "POLITICS_RULES_V1_MISMATCH")

    def test_receipt_legality_is_derived_from_occurrence_visibility(self):
        fixture = self.grievance_fixture()
        fixture["observation_receipts"][0]["observer_id"] = "crew.stranger"
        self.assert_code(self.verify_grievance(fixture), "RECEIPT_OBSERVER_INELIGIBLE")
        fixture = self.grievance_fixture()
        fixture["observation_receipts"][0]["delivery_watch"] = 2
        self.assert_code(self.verify_grievance(fixture), "RECEIPT_DELIVERY_INVALID")
        fixture = self.grievance_fixture()
        fixture["observation_receipts"][0]["fidelity"] = 99
        self.assert_code(self.verify_grievance(fixture), "RECEIPT_FIDELITY_INVALID")

    def test_explanation_is_a_complete_recomputed_projection(self):
        fixture = self.vote_fixture()
        fixture["explanation"]["visible_source_ids"] = ["receipt.fact.1.crew.anne"]
        self.assert_code(self.verify_vote(fixture), "EXPLANATION_PROVENANCE_INVALID")
        fixture = self.vote_fixture()
        fixture["explanation"]["deadline_lines"][0]["deadline_watch"] = 99
        self.assert_code(self.verify_vote(fixture), "EXPLANATION_PROVENANCE_INVALID")
        fixture = self.vote_fixture()
        fixture["electorate"]["excluded_members"] = [{"id": "crew.cara", "reason": "missing"}]
        self.assert_code(self.verify_vote(fixture), "EXPLANATION_PROVENANCE_INVALID")

    def test_formal_vote_requires_nonempty_article_snapshot_authority(self):
        fixture = self.vote_fixture()
        fixture["challenge"]["article_terms_snapshot_id"] = ""
        fixture["electorate"]["article_terms_snapshot_id"] = ""
        self.assert_code(self.verify_vote(fixture), "ARTICLE_SNAPSHOT_INVALID")
        fixture = self.vote_fixture()
        fixture["challenge"]["article_terms_snapshot_id"] = None
        fixture["electorate"]["article_terms_snapshot_id"] = None
        self.assert_code(self.verify_vote(fixture), "ARTICLE_SNAPSHOT_INVALID")

    def test_private_crew_receipt_is_eligible_without_player_exposure(self):
        fixture = self.grievance_fixture()
        fixture["fact_instances"][0].update({
            "actor_id": "crew.cara",
            "witness_ids": ["crew.anne"],
        })
        fixture["observation_receipts"][0].update({
            "source_id": "crew.cara",
            "player_visible": False,
        })
        fixture["explanation"]["visible_source_ids"] = []
        self.assertEqual([], self.verify_grievance(fixture))
        fixture["observation_receipts"][0]["observer_id"] = "crew.stranger"
        self.assert_code(self.verify_grievance(fixture), "RECEIPT_OBSERVER_INELIGIBLE")

    def test_local_escalation_fact_binds_exact_history_occurrence(self):
        fixture = self.grievance_fixture()
        grievance = fixture["grievances"][0]
        grievance["stage"] = "escalated"
        grievance["history"].append({
            "id": "history.grievance.1.escalated",
            "seq": 4,
            "from": "presented",
            "to": "escalated",
            "watch": 4,
            "actor_id": "crew.anne",
            "subject_id": "captain.player",
            "fact_instance_id": "fact.local.escalated",
        })
        fixture["fact_instances"].append({
            "id": "fact.local.escalated",
            "semantic_fact_id": "GrievanceEscalated",
            "source_system": "politics",
            "source_event_id": "history.grievance.1.escalated",
            "source_sequence": 4,
            "watch": 4,
            "actor_id": "crew.anne",
            "subject_id": "captain.player",
            "severity": 4,
            "interpretation": "The grievance escalated.",
            "visibility_rule": "public",
            "witness_ids": [],
            "causation_id": "grievance.1",
        })
        self.assertEqual([], self.verify_grievance(fixture))
        fixture["fact_instances"][-1]["source_sequence"] = 5
        self.assert_code(self.verify_grievance(fixture), "LOCAL_FACT_CAUSATION_INVALID")

    def test_closed_array_containers_reject_objects(self):
        fixture = self.grievance_fixture()
        fixture["promises"] = {}
        self.assert_code(self.verify_grievance(fixture), "PROMISES_INVALID")
        fixture = self.grievance_fixture()
        fixture["grievances"] = {}
        self.assert_code(self.verify_grievance(fixture), "GRIEVANCES_INVALID")
        fixture = self.vote_fixture()
        fixture["contributions"] = {}
        self.assert_code(self.verify_vote(fixture), "CONTRIBUTIONS_INVALID")
        fixture = self.vote_fixture()
        fixture["margins"] = {}
        self.assert_code(self.verify_vote(fixture), "MARGINS_INVALID")

    def test_courage_appraisal_applies_to_normalized_retreat_fact(self):
        catalog, errors = build_politics_source_catalog(ROOT, self.rules)
        self.assertEqual([], errors)
        fact = copy.deepcopy(catalog["prototype.politics.fact.combat.002.player_escape"])
        fixture = self.vote_fixture()
        fixture["fact_instances"] = [fact]
        receipt = fixture["observation_receipts"][0]
        receipt.update({
            "id": "receipt.retreat.anne",
            "fact_instance_id": fact["id"],
            "delivery_watch": fact["watch"],
            "source_id": fact["actor_id"],
        })
        fixture["grievances"][0]["evidence_receipt_ids"] = [receipt["id"]]
        fixture["grievances"][0]["history"][0]["fact_instance_id"] = fact["id"]
        contribution = fixture["contributions"][0]
        contribution["source_id"] = fact["id"]
        contribution["repeat_stack_key"] = f"appraisal.courage:{fact['id']}:ballot.anne"
        fixture["explanation"]["visible_source_ids"] = []
        self.assertEqual([], self.verify_vote(fixture, catalog))

    def test_breached_promise_binds_exactly_one_local_history_occurrence(self):
        fixture = self.grievance_fixture()
        fixture["promises"] = [{
            "id": "promise.1",
            "owner_id": "captain.player",
            "beneficiary_id": "crew.anne",
            "demand": "Pay arrears.",
            "effect": "Restore trust.",
            "created_watch": 3,
            "deadline_watch": 5,
            "evidence_receipt_ids": ["receipt.fact.1.crew.anne"],
            "stage": "breached",
            "breach_fact_instance_id": "fact.local.promise_breached",
            "history": [
                {"from": None, "to": "offered", "watch": 3},
                {"from": "offered", "to": "active", "watch": 3},
                {
                    "id": "history.promise.1.breached",
                    "seq": 3,
                    "from": "active",
                    "to": "breached",
                    "watch": 5,
                    "actor_id": "captain.player",
                    "subject_id": "crew.anne",
                    "fact_instance_id": "fact.local.promise_breached",
                },
            ],
        }]
        fixture["fact_instances"].append({
            "id": "fact.local.promise_breached",
            "semantic_fact_id": "PromiseBreached",
            "source_system": "politics",
            "source_event_id": "history.promise.1.breached",
            "source_sequence": 3,
            "watch": 5,
            "actor_id": "captain.player",
            "subject_id": "crew.anne",
            "severity": 3,
            "interpretation": "The promise deadline passed.",
            "visibility_rule": "public",
            "witness_ids": [],
            "causation_id": "promise.1",
        })
        self.assertEqual([], self.verify_grievance(fixture))
        fixture["promises"][0]["breach_fact_instance_id"] = "fact.1"
        self.assert_code(self.verify_grievance(fixture), "PROMISE_BREACH_CAUSATION_INVALID")
        fixture["promises"][0]["breach_fact_instance_id"] = "fact.local.promise_breached"
        fixture["fact_instances"][-1]["source_sequence"] = 4
        self.assert_code(self.verify_grievance(fixture), "PROMISE_BREACH_CAUSATION_INVALID")

    def test_report_requires_prior_reporter_receipt_and_can_reach_nonwitness(self):
        fixture = self.grievance_fixture()
        fixture["observation_receipts"][0]["source_receipt_id"] = None
        report = {
            "id": "receipt.fact.1.crew.bob",
            "fact_instance_id": "fact.1",
            "observer_id": "crew.bob",
            "channel": "report",
            "delivery_watch": 4,
            "source_id": "crew.anne",
            "source_receipt_id": "receipt.fact.1.crew.anne",
            "player_visible": False,
            "fidelity": 90,
            "claim": None,
            "canonical_evidence": True,
        }
        fixture["fact_instances"][0]["witness_ids"] = ["crew.anne"]
        fixture["observation_receipts"].append(report)
        self.assertEqual([], self.verify_grievance(fixture))
        report["source_receipt_id"] = "receipt.missing"
        self.assert_code(self.verify_grievance(fixture), "REPORT_PROVENANCE_INVALID")
        report["source_receipt_id"] = "receipt.fact.1.crew.anne"
        fixture["observation_receipts"][0]["delivery_watch"] = 4
        self.assert_code(self.verify_grievance(fixture), "REPORT_PROVENANCE_INVALID")

    def test_pending_and_intent_scheduling_are_bounded_and_authorized(self):
        fixture = self.grievance_fixture()
        fixture["intents"] = [{
            "id": "intent.1",
            "actor_id": "crew.anne",
            "kind": "raise_petition",
            "created_watch": 3,
            "scheduled_pending_id": "pending.1",
        }]
        fixture["pending_politics"] = [{
            "id": "pending.1",
            "source_id": "intent.1",
            "kind": "petition",
            "created_watch": 3,
            "earliest_watch": 4,
            "priority": 10,
        }]
        self.assertEqual([], self.verify_grievance(fixture))
        fixture["pending_politics"][0]["priority"] = "high"
        self.assert_code(self.verify_grievance(fixture), "PENDING_PRIORITY_INVALID")
        fixture["pending_politics"][0]["priority"] = 10
        fixture["pending_politics"][0]["source_id"] = "unknown"
        self.assert_code(self.verify_grievance(fixture), "PENDING_SOURCE_INVALID")
        fixture["pending_politics"][0]["source_id"] = "intent.1"
        fixture["intents"][0]["created_watch"] = 5
        self.assert_code(self.verify_grievance(fixture), "INTENT_SCHEDULE_INVALID")

    def test_pending_source_kind_compatibility_includes_promises(self):
        fixture = self.grievance_fixture()
        fixture["promises"] = [{
            "id": "promise.1",
            "owner_id": "captain.player",
            "beneficiary_id": "crew.anne",
            "demand": "Pay arrears.",
            "effect": "Restore trust.",
            "created_watch": 3,
            "deadline_watch": 5,
            "evidence_receipt_ids": ["receipt.fact.1.crew.anne"],
            "stage": "active",
            "breach_fact_instance_id": None,
            "history": [
                {"from": None, "to": "offered", "watch": 3},
                {"from": "offered", "to": "active", "watch": 3},
            ],
        }]
        fixture["pending_politics"] = [{
            "id": "pending.promise.1",
            "source_id": "promise.1",
            "kind": "promise_deadline",
            "created_watch": 3,
            "earliest_watch": 5,
            "priority": 10,
        }]
        self.assertEqual([], self.verify_grievance(fixture))
        fixture["pending_politics"][0]["source_id"] = "grievance.1"
        self.assert_code(self.verify_grievance(fixture), "PENDING_SOURCE_KIND_INVALID")
        fixture["pending_politics"][0]["source_id"] = "intent.1"
        fixture["intents"] = [{
            "id": "intent.1",
            "actor_id": "crew.anne",
            "kind": "raise_petition",
            "created_watch": 3,
            "scheduled_pending_id": "pending.promise.1",
        }]
        self.assert_code(self.verify_grievance(fixture), "PENDING_SOURCE_KIND_INVALID")

    def test_call_challenge_intent_can_schedule_challenge_but_not_vote(self):
        fixture = self.grievance_fixture()
        fixture["intents"] = [{
            "id": "intent.challenge.1",
            "actor_id": "crew.anne",
            "kind": "call_challenge",
            "created_watch": 4,
            "scheduled_pending_id": "pending.challenge.1",
        }]
        fixture["pending_politics"] = [{
            "id": "pending.challenge.1",
            "source_id": "intent.challenge.1",
            "kind": "challenge",
            "created_watch": 4,
            "earliest_watch": 5,
            "priority": 10,
        }]
        self.assertEqual([], self.verify_grievance(fixture))
        fixture["intents"][0]["kind"] = "organize_support"
        self.assert_code(self.verify_grievance(fixture), "PENDING_SOURCE_KIND_INVALID")
        fixture["intents"][0]["kind"] = "call_challenge"
        fixture["pending_politics"][0]["kind"] = "vote"
        self.assert_code(self.verify_grievance(fixture), "PENDING_SOURCE_KIND_INVALID")


class PoliticsFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads(POLITICS_RULES_PATH.read_text(encoding="utf-8"))
        cls.catalog, errors = build_politics_source_catalog(ROOT, cls.rules)
        if errors:
            raise AssertionError("politics source catalog invalid:\n" + "\n".join(errors))

    def load(self, directory, filename):
        return json.loads((directory / filename).read_text(encoding="utf-8"))

    def verify_mutation(self, directory, filename, mutate):
        fixture = self.load(directory, filename)
        mutate(fixture)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / filename
            path.write_text(json.dumps(fixture), encoding="utf-8")
            verifier = verify_vote_fixture if directory == VOTE_FIXTURES_PATH else verify_grievance_fixture
            return verifier(path, self.rules, self.catalog)

    def assert_mutation_code(self, directory, filename, code, mutate):
        errors = self.verify_mutation(directory, filename, mutate)
        self.assertTrue(any(error.startswith(f"[{code}]") for error in errors), errors)

    def test_exact_repository_fixture_sets_and_ids(self):
        grievance_paths = sorted(GRIEVANCE_FIXTURES_PATH.glob("*.json"))
        vote_paths = sorted(VOTE_FIXTURES_PATH.glob("*.json"))
        self.assertEqual(set(EXPECTED_GRIEVANCE_FIXTURES), {path.name for path in grievance_paths})
        self.assertEqual(set(EXPECTED_VOTE_FIXTURES), {path.name for path in vote_paths})
        for path in grievance_paths:
            fixture = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(EXPECTED_GRIEVANCE_FIXTURES[path.name], fixture["id"])
            self.assertEqual([], verify_grievance_fixture(path, self.rules, self.catalog))
        for path in vote_paths:
            fixture = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(EXPECTED_VOTE_FIXTURES[path.name], fixture["id"])
            self.assertEqual([], verify_vote_fixture(path, self.rules, self.catalog))

    def test_grievance_mutations_have_stable_rejections(self):
        def forge_rumor_evidence(fixture):
            fixture["grievances"].append({
                "id": "grievance.forged.rumor",
                "definition_id": "grievance.forged",
                "owner_id": "crew.mercer",
                "target_id": "captain.player",
                "evidence_receipt_ids": ["receipt.g005.rumor.mercer"],
                "demand": "Act on rumor.",
                "severity": 2,
                "stage": "forming",
                "created_watch": 5,
                "deadline_watch": 6,
                "supporter_ids": [],
                "repeat_merge_key": "forged:rumor",
                "resolution_paths": ["withdrawn"],
                "history": [{"from": None, "to": "forming", "watch": 5, "fact_instance_id": "prototype.economy.fact.004.injury_claim"}],
            })

        cases = [
            ("duplicate receipt", "003_retreat_shared_petition.json", "RECEIPT_PAIR_DUPLICATE", lambda f: f["observation_receipts"].append(copy.deepcopy(f["observation_receipts"][0]))),
            ("forged rumor evidence", "005_rumor_without_evidence_rejected.json", "RUMOR_EVIDENCE_INVALID", forge_rumor_evidence),
            ("promise transition", "002_broken_promise_escalates.json", "PROMISE_TRANSITION_INVALID", lambda f: f["promises"][0]["history"][1].update({"to": "fulfilled"})),
            ("grievance transition", "004_articles_violation_challenge.json", "GRIEVANCE_TRANSITION_INVALID", lambda f: f["grievances"][0]["history"][1].update({"to": "resolved"})),
            ("stale scheduling", "003_retreat_shared_petition.json", "INTENT_SCHEDULE_INVALID", lambda f: f["intents"][0].update({"created_watch": 99})),
            ("early deposition", "001_injury_compensation_resolved.json", "POLITICS_LOSS_INVALID", lambda f: f.update({"run_loss": True, "loss_reason": "deposed_by_vote"})),
            ("third loss", "004_articles_violation_challenge.json", "POLITICS_LOSS_INVALID", lambda f: f.update({"run_loss": True, "loss_reason": "mutiny"})),
        ]
        for label, filename, code, mutate in cases:
            with self.subTest(label=label):
                self.assert_mutation_code(GRIEVANCE_FIXTURES_PATH, filename, code, mutate)

    def test_vote_mutations_have_stable_rejections(self):
        def duplicate_member(fixture):
            fixture["electorate"]["named_voters"].append(copy.deepcopy(fixture["electorate"]["named_voters"][0]))

        def reuse_margin(fixture):
            fixture["margins"].append(copy.deepcopy(fixture["margins"][0]))

        cases = [
            ("missing appraisal rule", "001_clear_captain_victory.json", "APPRAISAL_RULE_UNKNOWN", lambda f: f["contributions"][0].update({"rule_id": "appraisal.missing"})),
            ("forged contribution", "002_clear_deposition.json", "CONTRIBUTION_VALUE_MISMATCH", lambda f: f["contributions"][0].update({"value": -2})),
            ("challenge transition", "001_clear_captain_victory.json", "CHALLENGE_TRANSITION_INVALID", lambda f: f["challenge"]["history"][1].update({"to": "active"})),
            ("duplicate electorate", "001_clear_captain_victory.json", "ELECTORATE_MEMBER_DUPLICATE", duplicate_member),
            ("ineligible electorate", "001_clear_captain_victory.json", "ELECTORATE_MEMBER_INELIGIBLE", lambda f: f["electorate"]["named_voters"][0].update({"status": "dead"})),
            ("member weight", "001_clear_captain_victory.json", "ELECTORATE_WEIGHT_INVALID", lambda f: f["electorate"]["named_voters"][0].update({"weight": 65})),
            ("total overflow", "004_articles_coalition_vote.json", "ELECTORATE_WEIGHT_INVALID", lambda f: f["electorate"].update({"eligible_weight": 257})),
            ("incorrect forecast", "003_marginal_seeded_vote.json", "FORECAST_MISMATCH", lambda f: f["forecast"].update({"captain_max": 8})),
            ("illegal margin", "003_marginal_seeded_vote.json", "MARGIN_VALUE_INVALID", lambda f: f["margins"][0].update({"value": 2})),
            ("reused margin", "003_marginal_seeded_vote.json", "MARGIN_PROVENANCE_INVALID", reuse_margin),
            ("unconsumed margin", "001_clear_captain_victory.json", "MARGIN_PROVENANCE_INVALID", lambda f: f["margins"].append({"id": "margin.unconsumed", "stream": "fixture", "ballot_id": "ballot.none", "value": 0, "order": 0, "before_cursor": 0, "after_cursor": 1})),
            ("tie deposition", "004_articles_coalition_vote.json", "VOTE_RESOLUTION_INVALID", lambda f: f["resolution"].update({"winner": "challenger"})),
            ("non-vote deposition", "001_clear_captain_victory.json", "POLITICS_LOSS_INVALID", lambda f: f.update({"run_loss": True, "loss_reason": "deposed_by_vote"})),
            ("combat deposition", "005_combat_deferred_vote.json", "POLITICS_LOSS_INVALID", lambda f: f.update({"run_loss": True, "loss_reason": "deposed_by_vote"})),
        ]
        for label, filename, code, mutate in cases:
            with self.subTest(label=label):
                self.assert_mutation_code(VOTE_FIXTURES_PATH, filename, code, mutate)

    def test_locked_contributions_are_derived_from_relationship_sources(self):
        for filename in (
            "001_clear_captain_victory.json",
            "002_clear_deposition.json",
            "003_marginal_seeded_vote.json",
            "004_articles_coalition_vote.json",
        ):
            with self.subTest(filename=filename):
                fixture = self.load(VOTE_FIXTURES_PATH, filename)
                relationships = {item["id"]: item for item in fixture["relationships"]}
                self.assertTrue(fixture["contributions"])
                self.assertTrue(all(item["rule_id"] == "appraisal.relationship_trust" for item in fixture["contributions"]))
                self.assertTrue(all(item["source_id"] in relationships for item in fixture["contributions"]))

                source_id = fixture["contributions"][0]["source_id"]
                self.assert_mutation_code(
                    VOTE_FIXTURES_PATH,
                    filename,
                    "CONTRIBUTION_VALUE_MISMATCH",
                    lambda mutated, source_id=source_id: next(
                        item for item in mutated["relationships"] if item["id"] == source_id
                    ).update({"trust": 0}),
                )

    def test_golden_state_events_and_emitted_fact_bindings_reject_mutation(self):
        cases = [
            ("initial state", "001_clear_captain_victory.json", "GOLDEN_INITIAL_STATE_MISMATCH", lambda f: f["golden"]["initial_state"].update({"challenge_stage": "warning"})),
            ("end state", "001_clear_captain_victory.json", "GOLDEN_END_STATE_MISMATCH", lambda f: f["golden"]["expected_end_state"]["challenge"].update({"stage": "active"})),
            ("event type", "001_clear_captain_victory.json", "ORDERED_EVENTS_INVALID", lambda f: f["golden"]["ordered_events"][1].update({"type": "InventedEvent"})),
            ("emitted ID", "001_clear_captain_victory.json", "EMITTED_FACT_BINDING_INVALID", lambda f: f["golden"]["emitted_fact_ids"].__setitem__(0, "fact.forged")),
            ("pending outcome", "001_clear_captain_victory.json", "PENDING_OUTCOME_MISMATCH", lambda f: f["golden"].update({"pending_outcome": {"result": "invented"}})),
            ("accepted input", "001_clear_captain_victory.json", "ACCEPTED_INPUT_INVALID", lambda f: f["golden"]["accepted_input"].update({"kind": "invented"})),
        ]
        for label, filename, code, mutate in cases:
            with self.subTest(label=label):
                self.assert_mutation_code(VOTE_FIXTURES_PATH, filename, code, mutate)

    def test_combat_deferral_requires_exact_resume_schedule(self):
        self.assert_mutation_code(
            VOTE_FIXTURES_PATH,
            "005_combat_deferred_vote.json",
            "COMBAT_DEFER_SCHEDULE_INVALID",
            lambda fixture: fixture.update({"pending_politics": []}),
        )
        self.assert_mutation_code(
            VOTE_FIXTURES_PATH,
            "005_combat_deferred_vote.json",
            "COMBAT_DEFER_SCHEDULE_INVALID",
            lambda fixture: fixture["pending_politics"][0].update({"earliest_watch": 99}),
        )

    def test_deadline_escalation_preserves_history_and_uses_legal_transition(self):
        fixture = self.load(
            GRIEVANCE_FIXTURES_PATH, "002_broken_promise_escalates.json"
        )
        initial = fixture["golden"]["initial_state"]["grievances"][0]
        final = fixture["grievances"][0]
        self.assertEqual(("forming", 2), (initial["stage"], initial["severity"]))
        self.assertEqual(initial["history"], final["history"][: len(initial["history"])])
        self.assertEqual(
            ["forming", "petition_pending"],
            fixture["golden"]["grievance_candidate"]["stage_path"],
        )
        self.assert_mutation_code(
            GRIEVANCE_FIXTURES_PATH,
            "002_broken_promise_escalates.json",
            "GOLDEN_HISTORY_PREFIX_INVALID",
            lambda mutated: mutated["golden"]["initial_state"]["grievances"][0][
                "history"
            ].append(copy.deepcopy(mutated["grievances"][0]["history"][-1])),
        )

    def test_rumor_input_is_authoritative_and_confidence_is_bounded_fidelity(self):
        fixture = self.load(
            GRIEVANCE_FIXTURES_PATH, "005_rumor_without_evidence_rejected.json"
        )
        receipt = fixture["observation_receipts"][0]
        belief = fixture["beliefs"][0]
        self.assertEqual("crew.shaw", receipt["source_id"])
        self.assertEqual(receipt["fidelity"], belief["confidence"])
        self.assertEqual(
            receipt,
            fixture["golden"]["accepted_input"]["rumor_receipt"],
        )
        self.assert_mutation_code(
            GRIEVANCE_FIXTURES_PATH,
            "005_rumor_without_evidence_rejected.json",
            "RUMOR_INPUT_MISMATCH",
            lambda mutated: mutated["golden"]["accepted_input"]["rumor_receipt"].update(
                {"fidelity": 41}
            ),
        )
        self.assert_mutation_code(
            GRIEVANCE_FIXTURES_PATH,
            "005_rumor_without_evidence_rejected.json",
            "BELIEF_CONFIDENCE_FORMULA_MISMATCH",
            lambda mutated: mutated["beliefs"][0].update({"confidence": 39}),
        )

    def test_resolved_vote_electorates_derive_from_pre_lock_roster_input(self):
        for filename in (
            "001_clear_captain_victory.json",
            "002_clear_deposition.json",
            "003_marginal_seeded_vote.json",
        ):
            with self.subTest(filename=filename):
                fixture = self.load(VOTE_FIXTURES_PATH, filename)
                self.assertIn("pre_lock_roster", fixture["golden"]["accepted_input"])
                self.assert_mutation_code(
                    VOTE_FIXTURES_PATH,
                    filename,
                    "ELECTORATE_INPUT_MISMATCH",
                    lambda mutated: mutated["golden"]["accepted_input"][
                        "pre_lock_roster"
                    ]["named_voters"][0].update({"weight": 65}),
                )

    def test_seeded_margins_derive_from_named_stream_input_in_ballot_order(self):
        fixture = self.load(VOTE_FIXTURES_PATH, "003_marginal_seeded_vote.json")
        stream = fixture["golden"]["accepted_input"]["margin_stream"]
        self.assertEqual("fixture", stream["name"])
        self.assertEqual(0, stream["cursor"])
        self.assertEqual(
            [ballot["id"] for ballot in fixture["ballots"] if ballot["classification"] == "marginal"],
            [draw["ballot_id"] for draw in stream["draws"]],
        )
        self.assert_mutation_code(
            VOTE_FIXTURES_PATH,
            "003_marginal_seeded_vote.json",
            "MARGIN_INPUT_MISMATCH",
            lambda mutated: mutated["golden"]["accepted_input"]["margin_stream"].update(
                {"cursor": 1}
            ),
        )

    def test_combat_deferral_derives_from_authoritative_danger_input(self):
        fixture = self.load(VOTE_FIXTURES_PATH, "005_combat_deferred_vote.json")
        self.assertIs(True, fixture["golden"]["accepted_input"]["immediate_combat_danger"])
        self.assert_mutation_code(
            VOTE_FIXTURES_PATH,
            "005_combat_deferred_vote.json",
            "COMBAT_DANGER_INPUT_INVALID",
            lambda mutated: mutated["golden"]["accepted_input"].update(
                {"immediate_combat_danger": False}
            ),
        )

    def test_golden_end_state_covers_every_canonical_politics_field(self):
        required = {
            "fact_instances", "observation_receipts", "beliefs", "relationships",
            "legitimacy", "promises", "grievances", "intents", "pending_politics",
            "challenge", "electorate", "contributions", "margins", "ballots",
            "forecast", "resolution", "run_loss", "loss_reason",
        }
        for directory in (GRIEVANCE_FIXTURES_PATH, VOTE_FIXTURES_PATH):
            for path in sorted(directory.glob("*.json")):
                with self.subTest(filename=path.name):
                    fixture = json.loads(path.read_text(encoding="utf-8"))
                    self.assertEqual(required, set(fixture["golden"]["expected_end_state"]))


class EconomyFixtureMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))

    def verify_mutation(self, filename, mutate):
        fixture = json.loads(
            (ECONOMY_FIXTURES_PATH / filename).read_text(encoding="utf-8")
        )
        mutate(fixture)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / filename
            path.write_text(json.dumps(fixture), encoding="utf-8")
            return verify_ledger_fixture(path, self.rules)

    def assert_mutation_code(self, filename, code, mutate):
        errors = self.verify_mutation(filename, mutate)
        self.assertTrue(
            any(error.startswith(f"[{code}]") for error in errors), errors
        )

    def test_stable_rejection_codes_cover_repository_fixture_mutations(self):
        def duplicate_transaction(fixture):
            fixture["transactions"].append(copy.deepcopy(fixture["transactions"][0]))

        def out_of_order(fixture):
            fixture["transactions"].append(fixture["transactions"].pop(0))

        def consumed_reuse(fixture):
            fixture["transactions"].append(
                {
                    "id": "prototype.economy.tx.008.reuse",
                    "stage": "carry_cargo",
                    "kind": "loss",
                    "reason_fact_instance_id": "prototype.economy.fact.008.loss",
                    "postings": [
                        {
                            "account_id": "ship.carried_cargo",
                            "delta": 0,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "external.sea_loss",
                            "delta": 0,
                            "currency": "piece_of_eight",
                        },
                    ],
                    "asset_mutations": [
                        {
                            "op": "consume",
                            "lot_id": "lot.008.cargo",
                            "final_status": "lost",
                        }
                    ],
                    "no_op": True,
                }
            )

        def bypass_mandatory_obligation(fixture):
            fixture["transactions"].append(
                {
                    "id": "prototype.economy.tx.005.illegal_fund",
                    "stage": "fund_distributable",
                    "kind": "transfer",
                    "reason_fact_instance_id": "prototype.economy.fact.005.source",
                    "postings": [
                        {
                            "account_id": "company.cash",
                            "delta": 0,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "company.distributable_pool",
                            "delta": 0,
                            "currency": "piece_of_eight",
                        },
                    ],
                    "no_op": True,
                    "expected_in_flight_clearing": {},
                }
            )

        def remove_rounding_path(fixture):
            transaction = fixture["transactions"][-1]
            transaction["postings"] = [
                posting
                for posting in transaction["postings"]
                if posting["account_id"] != "company.rounding_remainder"
            ]

        def redivide_captain_share(fixture):
            fixture["transactions"].append(
                {
                    "id": "prototype.economy.tx.010.redivide",
                    "stage": "close_settlement",
                    "kind": "settlement",
                    "reason_fact_instance_id": "prototype.economy.fact.010.source",
                    "postings": [
                        {
                            "account_id": "captain.personal_share",
                            "delta": -1,
                            "currency": "piece_of_eight",
                        },
                        {
                            "account_id": "crew.distributed_shares",
                            "delta": 1,
                            "currency": "piece_of_eight",
                        },
                    ],
                }
            )

        cases = [
            ("boolean", "001_basic_cash_prize.json", "SCHEMA_VERSION_INVALID", lambda f: f.update({"schema_version": True})),
            ("float", "001_basic_cash_prize.json", "NON_INTEGER_NUMBER", lambda f: f["transactions"][0]["postings"][0].update({"delta": 120.5})),
            ("overflow", "001_basic_cash_prize.json", "INTEGER_OVERFLOW", lambda f: f.update({"schema_version": 2**63})),
            ("unknown key", "001_basic_cash_prize.json", "KEY_UNKNOWN", lambda f: f.update({"fixture_version": 1})),
            ("unknown enum", "001_basic_cash_prize.json", "STAGE_INVALID", lambda f: f["transactions"][0].update({"stage": "unknown"})),
            ("duplicate IDs", "001_basic_cash_prize.json", "DUPLICATE_ID", duplicate_transaction),
            ("unbalanced postings", "001_basic_cash_prize.json", "POSTINGS_UNBALANCED", lambda f: f["transactions"][0]["postings"][0].update({"delta": 119})),
            ("wrong normal balance", "003_fees_and_debt.json", "NORMAL_BALANCE", lambda f: f["opening_state"]["accounts"].update({"company.debt_obligation": 30})),
            ("illegal account pairing", "001_basic_cash_prize.json", "ACCOUNT_STAGE_ILLEGAL", lambda f: f["transactions"][1]["postings"][1].update({"account_id": "ship.usable_supplies"})),
            ("stage order", "001_basic_cash_prize.json", "STAGE_ORDER_INVALID", out_of_order),
            ("duplicated extracted value", "002_retain_supplies_equipment.json", "ASSET_RESIDUAL_MISMATCH", lambda f: f["transactions"][1]["asset_mutations"][0].update({"residual_appraised_value": 81})),
            ("consumed asset reuse", "008_cargo_lost_at_sea.json", "ASSET_REUSED", consumed_reuse),
            ("intermediate capacity", "002_retain_supplies_equipment.json", "CAPACITY_EXCEEDED", lambda f: f["opening_state"].update({"capacity_limit": 2})),
            ("quote arithmetic", "007_prize_vessel_liquidation_risk.json", "QUOTE_ARITHMETIC_INVALID", lambda f: f["liquidation_quotes"][0].update({"gross_cash_proceeds": 161})),
            ("mandatory obligation bypass", "005_mandatory_reserve.json", "MANDATORY_OBLIGATION_UNPAID", bypass_mandatory_obligation),
            ("article snapshot", "001_basic_cash_prize.json", "ARTICLE_SNAPSHOT_MISMATCH", lambda f: f["transactions"][-1]["article_terms_snapshot"].update({"snapshot_id": "wrong"})),
            ("division arithmetic", "001_basic_cash_prize.json", "DIVISION_ARITHMETIC_INVALID", lambda f: f["transactions"][-1]["division"].update({"remainder": 5})),
            ("division clearing", "001_basic_cash_prize.json", "DIVISION_REMAINDER_PATH_INVALID", remove_rounding_path),
            ("emitted division payload", "001_basic_cash_prize.json", "DIVISION_FACT_MISMATCH", lambda f: f["facts"][-1]["payload"].update({"captain_share_delta": 15})),
            ("final settlement redivision", "010_final_settlement_rounding.json", "CAPTAIN_SHARE_REDISTRIBUTED", redivide_captain_share),
            ("canonical loss schema", "009_player_surrender_concession.json", "LOSS_SCHEMA_INVALID", lambda f: f.update({"run_loss": True})),
            ("expected closing state", "001_basic_cash_prize.json", "CLOSING_ACCOUNTS_MISMATCH", lambda f: f["expected_closing_state"]["accounts"].update({"company.cash": 1})),
        ]
        for label, filename, code, mutate in cases:
            with self.subTest(label=label):
                self.assert_mutation_code(filename, code, mutate)


class RepositoryGateTests(unittest.TestCase):
    DECISION_HEADER = [
        "decision_id", "status", "category", "title", "decision", "rule_class",
        "owner", "reviewer", "source_artifact", "approved_at",
        "changes_decision_id",
    ]
    DEPENDENCY_HEADER = [
        "work_id", "deliverable", "owner", "reviewer", "depends_on", "blocks",
        "milestone", "estimated_person_days", "status", "cut_fallback",
    ]
    WEEK_TWO_WORK = {f"M0W2-{index:02d}" for index in range(1, 6)}
    WEEK_TWO_DECISIONS = {
        "DEC-ECONOMY-001", "DEC-ECONOMY-002", "DEC-ECONOMY-003",
        "DEC-INTEGRATION-001", "DEC-POLITICS-001", "DEC-POLITICS-002",
        "DEC-POLITICS-003", "DEC-POLITICS-004", "DEC-POLITICS-005",
        "DEC-PRODUCT-006", "DEC-M0W2-001", "DEC-VALIDATION-001",
        "DEC-VALIDATION-002",
    }
    ALLOWED_BRANCH_PATHS = {
        "docs/design/crew-politics-contract.md",
        "docs/design/economy-ledger-contract.md",
        "docs/design/game-flow-spec.md",
        "docs/playtests/m0-week-2-economy-audit.md",
        "docs/playtests/m0-week-2-politics-audit.md",
        "docs/production/decision-log.csv",
        "docs/production/dependency-register.csv",
        "docs/production/game-development-master-plan.md",
        "docs/production/m0-week-2-scorecard.md",
        "docs/superpowers/plans/2026-07-15-m0-week-2-economy-politics.md",
        "prototypes/economy/ledger-rules.json",
        "prototypes/politics/politics-rules.json",
        "tests/test_verify_m0_week2.py",
        "tools/verify_m0_week2.py",
    }

    @staticmethod
    def read_csv(path):
        with path.open(newline="", encoding="utf-8") as handle:
            raw_rows = list(csv.reader(handle))
            if not raw_rows:
                raise AssertionError("[CSV_ROW_WIDTH_INVALID] missing header row")
            expected_width = len(raw_rows[0])
            for line_number, row in enumerate(raw_rows[1:], start=2):
                if len(row) != expected_width:
                    raise AssertionError(
                        f"[CSV_ROW_WIDTH_INVALID] line {line_number} expected "
                        f"{expected_width} columns; got {len(row)}"
                    )
            handle.seek(0)
            reader = csv.DictReader(handle)
            return reader.fieldnames, list(reader)

    @staticmethod
    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=ROOT, text=True, capture_output=True, check=True
        ).stdout

    @staticmethod
    def effective_legacy_combat_loss(fixture):
        closed = [
            event
            for turn in fixture.get("turns", [])
            for event in turn.get("expected_events", [])
            if event.get("type") == "CombatClosed"
        ]
        if not closed:
            raise AssertionError("legacy combat fixture has no CombatClosed event")
        terminal = closed[-1]["data"]
        outcome = terminal.get("outcome")
        run_loss = terminal.get("run_loss")
        if outcome == "sunk_in_combat" and run_loss is True:
            return True, "sunk_in_combat"
        if run_loss is False and outcome != "sunk_in_combat":
            return False, None
        raise AssertionError(f"invalid legacy combat terminal: {terminal}")

    def test_all_week_two_fixtures_are_canonical_and_validator_is_clean(self):
        self.assertEqual(set(EXPECTED_ECONOMY_FIXTURES), {p.name for p in ECONOMY_FIXTURES_PATH.glob("*.json")})
        self.assertEqual(set(EXPECTED_GRIEVANCE_FIXTURES), {p.name for p in GRIEVANCE_FIXTURES_PATH.glob("*.json")})
        self.assertEqual(set(EXPECTED_VOTE_FIXTURES), {p.name for p in VOTE_FIXTURES_PATH.glob("*.json")})
        for directory in (ECONOMY_FIXTURES_PATH, GRIEVANCE_FIXTURES_PATH, VOTE_FIXTURES_PATH):
            for path in directory.glob("*.json"):
                fixture = json.loads(path.read_text(encoding="utf-8"))
                self.assertIs(type(fixture.get("run_loss")), bool, path)
                self.assertIn("loss_reason", fixture, path)
                self.assertEqual(
                    fixture["loss_reason"],
                    "deposed_by_vote" if fixture["run_loss"] else None,
                    path,
                )
        result = subprocess.run(
            ["python3", "tools/verify_m0_week2.py"], cwd=ROOT, text=True,
            capture_output=True,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(
            "M0 Week 2 verification passed: 10 economy fixtures, 5 grievance fixtures, 5 vote fixtures",
            result.stdout.strip(),
        )

    def test_legacy_combat_loss_adapter_is_read_only_and_event_derived(self):
        results = {}
        for path in sorted((ROOT / "prototypes/combat/fixtures").glob("*.json")):
            fixture = json.loads(path.read_text(encoding="utf-8"))
            before = copy.deepcopy(fixture)
            results[path.name] = self.effective_legacy_combat_loss(fixture)
            self.assertEqual(before, fixture, path)
            self.assertNotIn("run_loss", fixture, path)
            self.assertNotIn("loss_reason", fixture, path)
        self.assertEqual((True, "sunk_in_combat"), results["005_player_sunk.json"])
        self.assertTrue(all(value == (False, None) for name, value in results.items() if name != "005_player_sunk.json"))

    def test_dependency_register_closes_only_week_two_and_remains_acyclic(self):
        path = ROOT / "docs/production/dependency-register.csv"
        header, rows = self.read_csv(path)
        self.assertEqual(self.DEPENDENCY_HEADER, header)
        self.assertTrue(all(set(row) == set(self.DEPENDENCY_HEADER) for row in rows))
        self.assertEqual(len(rows), len({row["work_id"] for row in rows}))
        by_id = {row["work_id"]: row for row in rows}
        self.assertEqual(self.WEEK_TWO_WORK, self.WEEK_TWO_WORK & set(by_id))
        self.assertTrue(all(by_id[work_id]["status"] == "complete" for work_id in self.WEEK_TWO_WORK))

        base = self.git("merge-base", "main", "HEAD").strip()
        baseline_text = self.git("show", f"{base}:docs/production/dependency-register.csv")
        baseline = list(csv.DictReader(baseline_text.splitlines()))
        baseline_by_id = {row["work_id"]: row for row in baseline}
        self.assertEqual(
            [baseline_by_id[work_id] for work_id in sorted(self.WEEK_TWO_WORK)],
            [by_id[work_id] for work_id in sorted(self.WEEK_TWO_WORK)],
        )

        edges = {}
        for row in rows:
            dependencies = [] if row["depends_on"] == "none" else row["depends_on"].split("|")
            blocked = [] if row["blocks"] == "none" else row["blocks"].split("|")
            self.assertTrue(set(dependencies) <= set(by_id), row)
            self.assertTrue(set(blocked) <= set(by_id), row)
            edges[row["work_id"]] = dependencies
        visiting, visited = set(), set()
        def visit(work_id):
            self.assertNotIn(work_id, visiting, f"dependency cycle through {work_id}")
            if work_id in visited:
                return
            visiting.add(work_id)
            for dependency in edges[work_id]:
                visit(dependency)
            visiting.remove(work_id)
            visited.add(work_id)
        for work_id in edges:
            visit(work_id)

    def test_decision_log_has_exact_schema_and_resolvable_governance(self):
        header, rows = self.read_csv(ROOT / "docs/production/decision-log.csv")
        self.assertEqual(self.DECISION_HEADER, header)
        self.assertEqual(len(rows), len({row["decision_id"] for row in rows}))
        by_id = {row["decision_id"]: row for row in rows}
        self.assertTrue(self.WEEK_TWO_DECISIONS <= set(by_id))
        for row in rows:
            self.assertEqual(set(self.DECISION_HEADER), set(row))
            if row["status"] == "accepted":
                self.assertNotEqual(row["owner"], row["reviewer"], row)
                self.assertTrue((ROOT / row["source_artifact"]).is_file(), row)
                self.assertRegex(row["rule_class"], r"^\[(?:P|T|E|T/E)\]$")
            if row["changes_decision_id"]:
                self.assertIn(row["changes_decision_id"], by_id, row)
                self.assertNotEqual(row["changes_decision_id"], row["decision_id"], row)
        for decision_id in self.WEEK_TWO_DECISIONS:
            row = by_id[decision_id]
            self.assertEqual("2026-07-15", row["approved_at"])
            self.assertNotEqual(row["owner"], row["reviewer"])
            self.assertTrue((ROOT / row["source_artifact"]).is_file(), row)
        self.assertEqual("[E]", by_id["DEC-VALIDATION-001"]["rule_class"])
        self.assertEqual("planned", by_id["DEC-VALIDATION-001"]["status"])
        self.assertIn("M3", by_id["DEC-VALIDATION-001"]["decision"])
        self.assertEqual("[E]", by_id["DEC-VALIDATION-002"]["rule_class"])
        self.assertEqual("planned", by_id["DEC-VALIDATION-002"]["status"])
        self.assertIn("M4", by_id["DEC-VALIDATION-002"]["decision"])

    def test_raw_csv_row_width_rejects_truncated_and_overlong_rows(self):
        cases = (
            (
                ROOT / "docs/production/decision-log.csv",
                lambda row: row[:-1],
                r"\[CSV_ROW_WIDTH_INVALID\] line 2 expected 11 columns; got 10",
            ),
            (
                ROOT / "docs/production/dependency-register.csv",
                lambda row: row + ["unexpected"],
                r"\[CSV_ROW_WIDTH_INVALID\] line 2 expected 10 columns; got 11",
            ),
        )
        for source, mutate, diagnostic in cases:
            with self.subTest(source=source.name):
                rows = list(csv.reader(io.StringIO(source.read_text(encoding="utf-8"))))
                rows[1] = mutate(rows[1])
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / source.name
                    with path.open("w", newline="", encoding="utf-8") as handle:
                        csv.writer(handle).writerows(rows)
                    with self.assertRaisesRegex(AssertionError, diagnostic):
                        self.read_csv(path)

    def test_scorecard_is_fully_checked_with_exact_unconditional_gate_roles(self):
        text = (ROOT / "docs/production/m0-week-2-scorecard.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?m)^\s*- \[ \]")
        for phrase in (
            "10 economy fixtures", "5 grievance fixtures", "5 vote fixtures",
            "Captain's Share", "common reserve", "occurrence idempotency",
            "evidenced grievances", "electorate conservation", "forecast",
            "normalized aftermath bridge", "sunk_in_combat", "deposed_by_vote",
            "not a human playtest", "M0 remains incomplete", "backend remains incomplete",
            "Godot remains incomplete",
        ):
            self.assertIn(phrase, text)
        role_rows = re.findall(
            r"^\| (Game Director|Systems/Combat Designer|Technical Director|QA|Producer) \| (APPROVE|REJECT) \|",
            text,
            re.MULTILINE,
        )
        self.assertEqual(
            [(role, "APPROVE") for role in (
                "Game Director", "Systems/Combat Designer", "Technical Director", "QA", "Producer"
            )],
            role_rows,
        )
        self.assertIn("All five gate passes are unconditional", text)
        self.assertNotIn("| REJECT |", text)
        self.assertIn("Gate owner: Producer", text)
        self.assertIn("Producer approval reviewer is not the gate owner", text)
        for exact_row in (
            "| Game Director | APPROVE | Codex GPT-5 politics-desk reviewer `/root/m0w2_politics_desk_audit` | Politics input packet only:",
            "| Systems/Combat Designer | APPROVE | Codex economy-desk reviewer `/root/m0w2_economy_desk_audit` | Economy input packet only:",
            "| Technical Director | APPROVE | Codex Task 1 and Task 3 contract/validator review agents |",
            "| QA | APPROVE | Codex Task 2 and Task 4 fixture review agents |",
            "| Producer | APPROVE | Codex Task 5 repository-gate reviewer `/root/m0w2_task5_gate` |",
        ):
            self.assertIn(exact_row, text)
        self.assertNotIn(
            "Codex economy-desk reviewer `/root/m0w2_economy_desk_audit` | Exact Week 2 closure",
            text,
        )

    def test_audits_record_required_manual_cases_and_unconditional_approvals(self):
        cases = {
            "docs/playtests/m0-week-2-economy-audit.md": ("001", "006", "009", "010"),
            "docs/playtests/m0-week-2-politics-audit.md": (
                "grievance 002", "grievance 005", "vote 001", "vote 002",
                "vote 003", "vote 005",
            ),
        }
        for filename, required_cases in cases.items():
            text = (ROOT / filename).read_text(encoding="utf-8")
            lower = text.lower()
            for phrase in ("reviewer identity", "reviewer type", "input packet", "elapsed", "no-oral"):
                self.assertIn(phrase, lower, filename)
            for case_id in required_cases:
                self.assertIn(case_id, lower, filename)
            self.assertRegex(text, r"(?i)unconditional(?: desk decision| verdict).*\n(?:\n)?\*\*APPROVE")
            self.assertIn("not a human playtest", lower)
            self.assertNotIn("REJECT", text)

    def test_flow_and_master_plan_close_week_two_without_closing_later_work(self):
        scorecard = (ROOT / "docs/production/m0-week-2-scorecard.md").read_text(encoding="utf-8")
        for phrase in (
            "**Date:** 2026-07-15",
            "M0 Week 2 economy and crew-politics contracts are complete",
            "M0 remains incomplete",
            "backend remains incomplete",
            "Godot remains incomplete",
        ):
            self.assertIn(phrase, scorecard)
        header, rows = self.read_csv(ROOT / "docs/production/decision-log.csv")
        self.assertEqual(self.DECISION_HEADER, header)
        decision = {row["decision_id"]: row for row in rows}["DEC-M0W2-001"]
        self.assertEqual("accepted", decision["status"])
        self.assertEqual("2026-07-15", decision["approved_at"])
        self.assertEqual("docs/production/m0-week-2-scorecard.md", decision["source_artifact"])
        self.assertIn("closes exactly M0W2-01 through M0W2-05", decision["decision"])

    def test_placeholder_scan_is_clean(self):
        scan_paths = [
            ROOT / "docs/playtests/m0-week-2-economy-audit.md",
            ROOT / "docs/playtests/m0-week-2-politics-audit.md",
            ROOT / "docs/production/m0-week-2-scorecard.md",
            ROOT / "prototypes/economy",
            ROOT / "prototypes/politics",
            ROOT / "tools/verify_m0_week2.py",
        ]
        pattern = re.compile(r"TBD|TODO|implement later|placeholder", re.IGNORECASE)
        findings = []
        for path in scan_paths:
            files = path.rglob("*") if path.is_dir() else [path]
            for file in files:
                if file.is_file() and pattern.search(file.read_text(encoding="utf-8")):
                    findings.append(str(file.relative_to(ROOT)))
        self.assertEqual([], findings)

        import ast

        allowed = {
            "RepositoryGateTests.test_flow_and_master_plan_close_week_two_without_closing_later_work",
            "RepositoryGateTests.test_dependency_register_closes_only_week_two_and_remains_acyclic",
            "RepositoryGateTests.test_placeholder_scan_is_clean",
        }
        base = self.git("merge-base", "main", "HEAD").strip()
        baseline_source = self.git("show", f"{base}:tests/test_verify_m0_week2.py")
        current_source = (ROOT / "tests/test_verify_m0_week2.py").read_text(encoding="utf-8")

        def method_bodies(source):
            lines = source.splitlines(keepends=True)
            bodies = {}
            tree = ast.parse(source)
            for class_node in (node for node in tree.body if isinstance(node, ast.ClassDef)):
                for method in class_node.body:
                    if (
                        isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and method.name.startswith("test_")
                        and method.body
                    ):
                        key = f"{class_node.name}.{method.name}"
                        bodies[key] = "".join(
                            lines[method.body[0].lineno - 1 : method.body[-1].end_lineno]
                        )
            return bodies

        baseline_bodies = method_bodies(baseline_source)
        current_bodies = method_bodies(current_source)
        self.assertEqual(set(baseline_bodies), set(current_bodies))
        changed = {
            name
            for name in baseline_bodies
            if baseline_bodies[name] != current_bodies[name]
        }
        self.assertLessEqual(changed, allowed)


if __name__ == "__main__":
    unittest.main()
