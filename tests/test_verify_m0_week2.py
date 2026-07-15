import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.verify_m0_week2 import verify_ledger_fixture, verify_ledger_rules


ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / "prototypes" / "economy" / "ledger-rules.json"
ECONOMY_FIXTURES_PATH = ROOT / "prototypes" / "economy" / "fixtures"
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


if __name__ == "__main__":
    unittest.main()
