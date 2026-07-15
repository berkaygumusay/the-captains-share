import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.verify_m0_week2 import verify_ledger_fixture, verify_ledger_rules


ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = ROOT / "prototypes" / "economy" / "ledger-rules.json"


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


if __name__ == "__main__":
    unittest.main()
