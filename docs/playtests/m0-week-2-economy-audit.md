# M0 Week 2 Independent Economy Desk Audit

## Review record

- **Verdict:** **APPROVE**
- **Reviewer identity:** Codex, independent economy-desk review agent (`/root/m0w2_economy_desk_audit`)
- **Reviewer type:** read-only, no-oral, independent manual arithmetic and contract-conformance audit
- **Repository/worktree:** `/Users/berkay/Desktop/the-captains-share/.worktrees/m0-week2`
- **Elapsed-time estimate:** approximately 18 minutes
- **Mutation status:** no repository files mutated; report written only to `/tmp`
- **Verifier independence:** no test, verifier, or implementation source was read or executed; in particular, `tools/verify_m0_week2.py` and tests were not read.

## Input packet

Only the following authored inputs were used:

1. `docs/design/economy-ledger-contract.md`
2. `prototypes/economy/ledger-rules.json`
3. `prototypes/economy/fixtures/001_basic_cash_prize.json`
4. `prototypes/economy/fixtures/006_weighted_officer_shares.json`
5. `prototypes/economy/fixtures/009_player_surrender_concession.json`
6. `prototypes/economy/fixtures/010_final_settlement_rounding.json`
7. `prototypes/combat/fixtures/003_player_surrender.json`, consulted only for surrender reconciliation

## Contract/rules baseline

The contract and rules agree on version 1, integer-only `piece_of_eight` arithmetic, the ten-stage order, the stage/kind/account legality table, fixed or percentage-floor reserves, floor share division, explicit transient remainder routing, exact lot backing, obligation backing, and the closed run-loss reasons `sunk_in_combat` and `deposed_by_vote`.

Relevant stage indexes used below are: `gross_source=1`, `carry_cargo=3`, `fees_and_debts=5`, `mandatory_reserve=7`, `fund_distributable=8`, `divide_shares=9`, `close_settlement=10`.

## Fixture 001 — basic cash prize

### Posting balance and stage order

Stage sequence is `1, 5, 7, 8, 9`, nondecreasing.

- Source: `+120 cash -120 prize_origin = 0`.
- Fee: `-12 cash +12 port_fees = 0`.
- Reserve: `-18 cash +18 common_reserve = 0`.
- Fund: `-90 cash +90 distributable_pool = 0`.
- Division: `-90 pool +70 crew +14 captain +6 rounding -6 rounding +6 reserve = 0`.

Every transaction balances exactly and uses accounts allowed for its stage/kind.

### Reserve, pool, shares, Captain delta, remainder

- Cash after source and fee: `120 - 12 = 108`.
- Fixed reserve: `18`; remaining cash: `108 - 18 = 90`.
- Pool funded: `90`; company cash closes `0`.
- Total units: `10 + 2 = 12`.
- Unit value: `90 // 12 = 7`.
- Crew allocation: `10 * 7 = 70`.
- Captain allocation/delta: `2 * 7 = 14`.
- Allocated total: `70 + 14 = 84`.
- Remainder: `90 - 84 = 6`.
- Reserve closing balance: `18 + 6 = 24`.
- Pool and rounding clearing both close at `0`.

The division audit, emitted fact payload, postings, and expected closing accounts all repeat these exact figures. No lots or obligations apply. `run_loss=false` and `loss_reason=null` satisfy the loss schema.

**Fixture result: PASS.**

## Fixture 006 — weighted officer shares

### Posting balance and stage order

Stage sequence is `1, 5, 7, 8, 9`, nondecreasing.

- Source: `+160 cash -160 prize_origin = 0`.
- Fee: `-16 cash +16 port_fees = 0`.
- Reserve: `-11 cash +11 common_reserve = 0`.
- Fund: `-133 cash +133 distributable_pool = 0`.
- Division: `-133 pool +110 crew +20 captain +3 rounding -3 rounding +3 reserve = 0`.

Every transaction balances exactly and uses accounts allowed for its stage/kind.

### Reserve, pool, unit shares, claimant allocations

- Cash after source and fee: `160 - 16 = 144`.
- Fixed reserve: `11`; remaining/funded pool: `144 - 11 = 133`.
- Total units: `16 + 3 + 3 + 4 = 26`.
- Unit value: `133 // 26 = 5`.
- Ordinary crew: `16 * 5 = 80`.
- Quartermaster: `3 * 5 = 15`.
- Gunner: `3 * 5 = 15`.
- Captain allocation/delta: `4 * 5 = 20`.
- Aggregate crew destination posting: `80 + 15 + 15 = 110`.
- Allocated total: `110 + 20 = 130`.
- Remainder: `133 - 130 = 3`.
- Reserve closing balance: `11 + 3 = 14`.
- Pool and rounding clearing both close at `0`.

The ordered claimant audit and fact payload preserve claimant identity even though three claimants aggregate into the crew destination. The journal's aggregate `+110` exactly equals those three allocations. No lots or obligations apply. `run_loss=false` and `loss_reason=null` satisfy the loss schema.

**Fixture result: PASS.**

## Fixture 009 — player surrender concession

### Opening lots, obligations, and capacity

- Prize lot: held prize vessel, appraisal `7`, capacity `1`, backed by `ship.carried_prize=7`.
- Cargo lot: held cargo, appraisal `5`, capacity `1`, backed by `ship.carried_cargo=5`.
- Live capacity: `1 + 1 = 2`, exactly equal to capacity limit `2` and therefore legal.
- Opening debt obligation: `paid 0 + remaining 3 = original 3`; account backing is `company.debt_obligation=-3`.

### Posting balance, lot lifecycle, obligations, and stage order

Stage sequence is `3, 3, 5`, nondecreasing, including equal-stage consecutive losses.

- Prize forfeiture: `-7 carried_prize +7 enemy_concession = 0`; the matching live lot is consumed as `forfeited`, appraisal/capacity become `0`, and live capacity falls from `2` to `1`.
- Cargo forfeiture: `-5 carried_cargo +5 enemy_concession = 0`; the matching live lot is consumed as `forfeited`, appraisal/capacity become `0`, and live capacity falls from `1` to `0`.
- Debt creation: `-20 debt_obligation +20 external.creditor = 0`; new obligation obeys `paid 0 + remaining 20 = original 20`, priority `20`, matured and mandatory.

Closing reconstruction:

- `ship.carried_prize: 7 - 7 = 0`.
- `ship.carried_cargo: 5 - 5 = 0`.
- `external.enemy_concession: 7 + 5 = 12`.
- `company.debt_obligation: -3 - 20 = -23`.
- Total remaining debt: `3 + 20 = 23`, exactly backing the `-23` obligation account.
- `external.creditor=20`.
- Both lots are terminal and unbacked at appraisal/capacity `0`; live capacity closes `0`.

The two matured mandatory debts remain unpaid. Accordingly, no reserve, pool funding, division, or close-settlement transaction follows; the blocking rule is respected. There is no share calculation and no Captain delta in this fixture.

### Combat bridge reconciliation

The economy normalized records copy the relevant combat fixture 003 events exactly:

- Combat seq 27, step 11: carried prize transfers player to enemy, value `7`; economy forfeits the prize lot for `7`.
- Combat seq 28, step 11: carried cargo transfers player to enemy, value `5`; economy forfeits the cargo lot for `5`.
- Combat seq 29, step 11: debt `before 3`, `requested/actual 20`, `after 23`; economy creates exactly `20`, closing at `23`.
- Combat seq 33, step 12: outcome `player_surrender`, winning priority `3`; the economy occurrence records that exact outcome.
- Combat close and expected end state both say `run_loss=false`; carried prize/cargo holders are enemy, company debt is `23`, and player disposition is disengaged.

The surrender is an economic `kind: loss` disposal but is not a run-loss reason. This is contract-correct: the run-loss vocabulary contains only sinking and deposition, and the fixture therefore correctly uses `run_loss=false`, `loss_reason=null`.

**Fixture result: PASS.**

## Fixture 010 — final settlement rounding and Captain isolation

### Posting balance and stage order

Stage sequence is `1, 5, 7, 8, 9, 10`, nondecreasing.

- Source: `+101 cash -101 prize_origin = 0`.
- Fee: `-11 cash +11 port_fees = 0`.
- Reserve: `-7 cash +7 common_reserve = 0`.
- Fund: `-83 cash +83 distributable_pool = 0`.
- Division: `-83 pool +55 crew +22 captain +6 rounding -6 rounding +6 reserve = 0`.
- Close settlement no-op: `0 cash +0 pool = 0`; all postings are zero and `no_op=true`.

Every transaction balances exactly and uses accounts allowed for its stage/kind.

### Current company value, shares, and isolation

- Opening Captain personal property: `50`.
- New company cash after fee: `101 - 11 = 90`.
- Fixed reserve: `7`; current open company value funded to pool: `90 - 7 = 83`.
- Total units: `5 + 2 = 7`.
- Unit value: `83 // 7 = 11`.
- Crew allocation: `5 * 11 = 55`.
- Captain allocation/delta: `2 * 11 = 22`.
- Allocated total: `55 + 22 = 77`.
- Remainder: `83 - 77 = 6`.
- Reserve closing balance: `7 + 6 = 13`.
- Captain closing balance: `opening 50 + current delta 22 = 72`.

The opening personal `50` never enters company cash, distributable pool, reserve, or the division base. No transaction decreases Captain personal property. The emitted fact correctly reports only the current settlement delta `22`, not the closing personal balance `72`. Pool and remainder clearing close at zero, and the explicit stage-10 no-op confirms settlement closure without redistributing prior Captain property.

No lots or obligations apply. `run_loss=false` and `loss_reason=null` satisfy the loss schema.

**Fixture result: PASS.**

## Ambiguities and mismatches

- **Blocking ambiguities:** none.
- **Arithmetic mismatches:** none.
- **Stage-order or posting-balance mismatches:** none.
- **Lot/obligation backing mismatches:** none.
- **Combat bridge mismatches:** none.
- **Closing-state, loss-schema, or Captain-isolation mismatches:** none.
- **Non-blocking naming nuance:** fixture 009 reuses `prototype.economy.fact.009.surrender` as the occurrence behind the prize transfer bridge while its fixture fact is semantically `PlayerSurrendered`. The separate cargo and debt occurrence IDs retain exact event arithmetic, and the contract resolves references by occurrence ID without requiring the fact ID spelling to equal the normalized aftermath kind. This does not create a contract mismatch.

## Unconditional verdict

**APPROVE.** Across the reviewed packet, every transaction balances, all stage sequences are nondecreasing, lot and obligation invariants reconcile, reserve/pool/share arithmetic is exact, claimant allocations and Captain deltas match their facts, rounding remainder is explicitly routed and cleared, surrender provenance agrees with combat fixture 003, loss schema is correct, final settlement preserves prior Captain property, and all reviewed expected closing states reproduce manually with no mismatch.

## Human-playtest caveat

This independent agent-led desk audit is not a human playtest; human comprehension, visibility, pacing, and balance validation remain required at M3 and M4.
