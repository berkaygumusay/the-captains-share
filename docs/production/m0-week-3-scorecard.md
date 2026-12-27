# M0 Week 3 Articles Scorecard

**Date:** 2026-12-27
**Gate owner:** Producer
**Gate result:** APPROVE — the M0 Week 3 Articles contract is complete. This gate closes only M0W3-01 through M0W3-06 and Track A item 5. Backend and Godot have not begun.

## Contract and fixture closure

- [x] Exactly five ordered Article categories exist, and every accepted set holds one instance of each.
- [x] The repository contains 12 catalogued Article definitions, 15 fixture files, 23 cases and 68 submitted inputs (55 accepted, 13 rejected), and the validator reports zero diagnostics.
- [x] Founding, replacement and amendment validate the complete prospective set; a failed proposal leaves the old set unchanged.
- [x] The electorate is conserved: every eligible block is counted once, all three cohorts are listed, and the total equals the sum of the ballots.
- [x] A strict majority passes by default, and two thirds are needed while the Article "Two in Three" is in force; a tie fails, and no margin roll, random draw or run loss belongs to an Article ballot.
- [x] The category cooldown is three completed Watches, and one resolved Article ballot is the limit of a port call.
- [x] Enforcement is a hard guard or an authored breach; a breach writes evidence and creates no grievance, challenge, vote, obligation or loss by itself.
- [x] One immutable snapshot feeds the economy and the formal vote through separate adapters, and open accounts keep the snapshot they locked.
- [x] Crew proposals are tested once per port call, after sale, division, the guaranteed crew scene and Rooke's check, in every document that describes the call.
- [x] The Week 2 economy and politics fixtures and their verifier still pass.
- [x] Exactly two run losses remain: `sunk_in_combat` and `deposed_by_vote`.

## Verification and governance

- [x] `tools/verify_m0_week3.py`, `tools/verify_m0_week2.py` and their test modules pass.
- [x] All JSON and CSV files parse, IDs are unique, references resolve, and the dependency graph is acyclic.
- [x] Accepted decisions name different owner and reviewer roles and carry a date and a source.
- [x] Every decision dated 26 or 27 December 2026 says whether it was taken by delegated authority or by the owner. Of the 53 decisions of July 2026, five name the owner's approval and the other 48 carry no authority phrase.
- [x] The Articles are recorded as a caveated fictional composite; no claim of a universal pirate code is made.
- [x] The independent desk audit of round 10 approves the package bytes it lists. Rounds 1 to 8 rejected earlier versions, and round 9 approved a version that was then corrected in two Article texts and in the contract. The report lists each rejecting finding with its repair; the reports of rounds 1, 2, 3 and 5 were never committed.

## Gate approvals

All reviewers are AI agents. None of them wrote the material they judged. No human has reviewed this gate. The project owner delegated finishing the foundations on 2026-12-26 and did not approve this gate individually.

| Role | Verdict | Reviewer identity | Review basis |
|---|---|---|---|
| Game Director | APPROVE | Claude agent (`claude-opus-5-6`), final gate review, reviewer `director` | Read the contract, 12 Article texts, scorecard, round-10 audit and changed neighbour sentences touching Articles; matched 19 package hashes; recounted fixtures, inputs and valid sets; ran the Week 2, Week 3 and foundation verifiers and the Week 2 and Week 3 tests. |
| Systems/Combat Designer | APPROVE | Claude agent (`claude-opus-5-6`), final gate review, reviewer `systems` | Recounted the 13 Article ballots, fixture 012's formal vote and the 42 Article sets with my own scripts; read the contract and the rule sentences changed since 8d9ca34 in 04, 05 and their data; ran both week verifiers and bot variants. |
| Technical Director | APPROVE | Claude agent (`claude-opus-5-6`), final gate review, reviewer `technical` | Read the contract, catalog, the listed packages and the Article parts of document 07; replayed all 23 cases with my own Python model under its identity and comparison rules; recounted fixtures and codes; ran the Week 2, Week 3 and foundation verifiers and tests. |
| QA | APPROVE | Claude agent (`claude-opus-5-6`), final gate review, reviewer `qa` | Ran three verifiers and five test suites, replayed Article state in all 23 cases and 13 ballots with my own script, checked registers, audited hashes and later edits, and saw a filled copy pass the gate and 19 of 24 damages fail it. |
| Producer | APPROVE | Claude agent (`claude-opus-5-6`), final gate review, reviewer `producer` | Read the production registers, document 09, README, AGENTS and beyin changes since 8d9ca34; scripted IDs, references, cycles, roles and dates; matched 19 package hashes to round 10; ran verifiers, 521 tests and a 2,000-run bot simulation; read neighbour-file changes since round 10. |

## Evidence and limitations

- Articles evidence: [M0 Week 3 Articles audit](../playtests/m0-week-3-articles-audit.md).
- Machine evidence: `python3 tools/verify_m0_week3.py` and `python3 -m unittest tests.test_verify_m0_week3`.

The 19 package files are byte-identical to the ones audited in round 10. Neighbour files (documents 04 to 08, the package list and data under `prototypes/foundation/`) were completed afterwards; the five gate reviewers read those changes for conflicts with the Articles rules. A first review round ended with two approvals withheld (QA and Producer); its findings were repaired before this one. The reviewers of this round listed further small corrections, which the coordinator applied afterwards; none of them touches the 19 package files.

This is agent-led desk evidence, not a human playtest. It shows that the rules do not contradict each other. It does not show that people understand the Articles (M3 gate), that the numbers are balanced (M4 gate), or that the history is right (outside reader). The run simulator does not play Article changes. Twelve of the 27 planned Articles are written.
