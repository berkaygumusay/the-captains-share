# M0 Week 2 Economy and Crew-Politics Scorecard

**Date:** 2026-07-15
**Gate owner:** Producer
**Gate result:** APPROVE — M0 Week 2 economy and crew-politics contracts are complete. M0 remains incomplete; backend remains incomplete; Godot remains incomplete.

## Contract and fixture closure

- [x] The economy ledger contract and crew-politics contract are authoritative for their bounded Week 2 subjects and link back to the compact flow summary.
- [x] The repository contains exactly 10 economy fixtures, 5 grievance fixtures, and 5 vote fixtures, and the validator reports zero diagnostics.
- [x] Every economy posting balances; asset-lot quantity, appraisal, and capacity are conserved; obligations reconcile original, paid, and remaining amounts.
- [x] The `[T]` prototype uses floor division for shares and routes the complete remainder to the common reserve before clearing transient accounts.
- [x] Captain's Share is isolated from common reserve and current company value; accumulated Captain property is not redivided.
- [x] Normalized aftermath occurrences are consumed at most once by occurrence id, proving occurrence idempotency.
- [x] Fact instances, receipts, beliefs, relationships, promises, grievances, intents, and challenges remain separate typed records.
- [x] Only evidenced grievances enter the grievance lifecycle; noncanonical rumor evidence cannot create one.
- [x] Named and cohort membership is unique, eligible weight equals ballot weight, and electorate conservation holds.
- [x] Visible sources, relationship contributions, forecast bounds, deterministic margins, and completed vote totals recompute from accepted inputs.
- [x] The normalized aftermath bridge copies authoritative terminal combat events; it does not import combat state unions or Prize Integrity into economy.
- [x] Combat danger defers a vote before electorate lock or margin consumption; a tie preserves the captain.
- [x] Canonical Week 2 records use `run_loss` and `loss_reason`; the read-only Week 1 combat adapter derives loss only from terminal sunk events.
- [x] Exactly two run losses remain: `sunk_in_combat` and `deposed_by_vote`.

## Verification and governance

- [x] Repository unit tests and `tools/verify_m0_week2.py` pass.
- [x] All 20 JSON fixtures parse and directory counts are exactly 10 + 5 + 5.
- [x] Decision and dependency CSV schemas are exact, IDs are unique, references resolve, and the dependency graph is acyclic.
- [x] Accepted decisions have distinct owners and reviewers, dated evidence, and only genuine supersession links.
- [x] Only M0W2-01 through M0W2-05 are newly complete; later M0 packages stay open.
- [x] Unresolved-marker, whitespace, allowed-path, engine-code, UI, art, audio, LLM, and network-dependency scans pass.
- [x] The independent economy and politics desk audits record packet, duration, arithmetic or transitions, ambiguity review, mismatches, reviewer identity/type, and an approval with no conditions.

## Gate approvals

The role column is the required review lens; each basis is limited to material that reviewer actually inspected. The two independent desk auditors approve only their declared input packets. Task 1–4 review records supply the contract/validator and fixture-quality passes. Gate owner: Producer. Producer approval reviewer is not the gate owner; the Task 5 repository-gate reviewer owns the production-record/open-work pass only after this clean re-review. No artifact owner approves their own gate pass. All five gate passes are unconditional.

| Role | Verdict | Reviewer identity | Review basis |
|---|---|---|---|
| Game Director | APPROVE | Codex GPT-5 politics-desk reviewer `/root/m0w2_politics_desk_audit` | Politics input packet only: grievance 002/005 and vote 001/002/003/005 recomputation from the declared politics rules and source fixtures |
| Systems/Combat Designer | APPROVE | Codex economy-desk reviewer `/root/m0w2_economy_desk_audit` | Economy input packet only: fixtures 001/006/009/010 arithmetic and contract conformance including the declared combat-003 bridge source |
| Technical Director | APPROVE | Codex Task 1 and Task 3 contract/validator review agents | Economy and politics contract rules validator determinism schema reference and purity scopes reviewed during Tasks 1 and 3 |
| QA | APPROVE | Codex Task 2 and Task 4 fixture review agents | Exact economy grievance and vote fixture sets golden recomputation mutation coverage and repository-verifier scopes reviewed during Tasks 2 and 4 |
| Producer | APPROVE | Codex Task 5 repository-gate reviewer `/root/m0w2_task5_gate` | Production registers scorecard flow/master-plan boundary allowed paths and open-work preservation after clean re-review |

## Evidence and limitations

- Economy evidence: [M0 Week 2 economy audit](../playtests/m0-week-2-economy-audit.md).
- Politics evidence: [M0 Week 2 politics audit](../playtests/m0-week-2-politics-audit.md).
- Machine evidence: `python3 -m unittest discover -s tests -p 'test_*.py' -v` and `python3 tools/verify_m0_week2.py`.

This is deterministic agent-led desk evidence, not a human playtest. Human comprehension and visibility remain an M3 evidence gate, and balance remains an M4 evidence gate. Articles, Crown Pressure/recovery, Track A items 5–7, Tracks B–D, backend implementation, and Godot presentation production remain incomplete.
