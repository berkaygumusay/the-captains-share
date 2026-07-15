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


if __name__ == "__main__":
    unittest.main()
