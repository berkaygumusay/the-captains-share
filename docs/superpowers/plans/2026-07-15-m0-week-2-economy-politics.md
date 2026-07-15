# M0 Week 2 Economy and Crew Politics Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close only the M0 Week 2 economy-ledger and crew-politics dependencies with deterministic, machine-verifiable contracts, ten economy fixtures, five grievance fixtures, five vote fixtures, and an auditable gate record.

**Architecture:** Week 2 remains a headless design-prototype package. Markdown defines authoritative semantics; versioned JSON carries executable prototype rules and golden fixtures; one Python-standard-library validator recomputes balances, lifecycle transitions, forecasts, and vote outcomes without Godot, C#, an LLM, network access, or production runtime code. Economy and politics stay separate but integrate through stable fact IDs: ledger outcomes emit facts, observers appraise facts, and only explicit political transitions may create grievances or votes.

**Tech Stack:** Markdown, CSV, JSON, Python 3 standard library (`json`, `pathlib`, `unittest`), `jq`, Git. No Godot project, C# solution, runtime LLM, external Python package, production content compiler, UI, art, audio, or backend gameplay implementation is introduced.

## Global Constraints

- Only `sunk_in_combat` and `deposed_by_vote` are run losses; no fixture or validator may introduce a third loss.
- Captain's Share, common reserve, carried prize/cargo, crew distributions, debt, and external counterparties are distinct accounts; a distributed Captain's Share is never divided again.
- The authoritative ledger order is gross prize → immediately usable supplies/equipment → carried cargo → port sale value → fees/debts → injury compensation → mandatory common reserve → distributable pool → weighted shares → Captain's Share.
- Every monetary transaction uses integer `piece_of_eight` values and balanced signed postings whose sum is zero; internal asset accounts may never end negative.
- Common stock and Captain's Share move between ownership scopes only through an explicit Article or event fact.
- Fact instance, observation receipt, belief, relationship, legitimacy, promise, grievance, intent, challenge, electorate snapshot, forecast, ballot, and vote result remain separate records.
- A semantic `fact_id` may recur. One occurrence is processed at most once per observer, keyed by `(fact_instance_id, observer_id)`; duplicate delivery is a validation failure and must not stack appraisal.
- A grievance requires visible evidence, owner, target, demand, severity, deadline, lifecycle stage, and authored resolution paths; belief or rumor alone cannot create one.
- Vote base scores are deterministic and recomputed from closed appraisal rules plus occurrence-specific source records; fixture-authored totals are never trusted. Only voters with base score in `[-2, 2]` may consume one authored seeded margin in `[-1, 1]` at vote resolution.
- A default captaincy challenge deposes the captain only when challenger ballot weight is strictly greater than captain ballot weight; a tie preserves the captain unless an active Article explicitly changes the threshold.
- Formal captaincy votes are deferred while immediate combat danger is active; deferred state cannot set a loss.
- Every fixture uses canonical `run_loss: boolean` plus `loss_reason: sunk_in_combat|deposed_by_vote|null`; `loss_reason` is non-null exactly when `run_loss` is true.
- Week 2 consumes immutable `article_terms_snapshot` inputs but does not implement Article adoption, categories, conflicts, or amendments.
- Economy consumes normalized aftermath bridge facts, never combat projection unions or Prize Integrity as currency.
- Authored dialogue or an optional later LLM may explain canonical state but cannot create facts, calculate ledger values, create grievances, calculate votes, or select outcomes.
- Fixture IDs, transaction IDs, fact IDs, grievance IDs, vote IDs, voter IDs, rule IDs, and account IDs are globally stable and unique within their namespaces.
- M0, Track A, Articles, Crown Pressure/recovery, difficulty/accessibility, technical spikes, art/UX/audio proof, backend, and Godot production remain incomplete after this package.
- Agent-led artifact audits are not human playtest evidence; M3 and M4 human gates remain open.

## File Map

| Path | Responsibility |
|---|---|
| `docs/design/economy-ledger-contract.md` | Authoritative ledger vocabulary, ordered pipeline, accounts, transaction semantics, division arithmetic, failure/rejection rules, and fact emission |
| `prototypes/economy/ledger-rules.json` | Closed prototype account/rule vocabulary and numeric defaults used by fixtures |
| `prototypes/economy/fixtures/*.json` | Ten complete golden ledger cases with opening state, ordered transactions, emitted facts, and expected closing state |
| `docs/design/crew-politics-contract.md` | Authoritative reaction, grievance, forecast, challenge, ballot, vote, deferral, explanation, and LLM boundaries |
| `prototypes/politics/politics-rules.json` | Closed lifecycle, contribution, forecast, ballot, and default threshold vocabulary |
| `prototypes/politics/grievance-fixtures/*.json` | Five complete golden grievance cases |
| `prototypes/politics/vote-fixtures/*.json` | Five complete golden vote cases |
| `tools/verify_m0_week2.py` | Dependency-free structural and semantic verifier plus CLI summary |
| `tests/test_verify_m0_week2.py` | Red/green unit tests for malformed and valid temporary fixtures plus repository gate test |
| `docs/production/m0-week-2-scorecard.md` | Gate evidence, reviewer decisions, limits, and remaining M0 work |
| `docs/playtests/m0-week-2-economy-audit.md` | Independent no-oral recomputation of economy fixtures 001, 006, 009, and 010 |
| `docs/playtests/m0-week-2-politics-audit.md` | Independent no-oral recomputation of grievance 002/005 and vote 001/002/003/005 |
| `docs/production/decision-log.csv` | Accepted economy, politics, and Week 2 gate decisions |
| `docs/production/dependency-register.csv` | Exact M0W2-01..05 completion state |
| `docs/production/game-development-master-plan.md` | Precise current/next status after Week 2 |

## Locked Golden-Fixture Values

Implementers must use these values verbatim; changing them is a plan change, not balancing discretion. `crew` below includes ordinary and officer allocations but excludes the captain. Common reserve closing value includes the mandatory reserve plus any division remainder.

| Economy fixture | Gross/open value | Supplies | Equipment | Sale | Fees | Debt paid/created | Injury | Mandatory reserve | Pool | Share units `(crew, captain)` | Unit | Crew | Captain delta | Remainder | Required closing note |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 001 | 120 | 0 | 0 | 120 | 12 | 0 | 0 | 18 | 90 | `(10,2)` | 7 | 70 | 14 | 6 | common reserve 24 |
| 002 | 100 | 20 | 10 | 70 | 7 | 0 | 0 | 7 | 56 | `(6,2)` | 7 | 42 | 14 | 0 | retained assets 30 |
| 003 | 150 | 0 | 0 | 150 | 15 | 30 paid | 0 | 21 | 84 | `(10,2)` | 7 | 70 | 14 | 0 | debt obligation closes at 0 |
| 004 | 120 | 0 | 0 | 120 | 12 | 0 | 18 | 18 | 72 | `(10,2)` | 6 | 60 | 12 | 0 | compensation precedes reserve |
| 005 | 50 | 0 | 0 | 50 | 5 | 45 paid of 60 due | 0 | target 14, funded 0 | 0 | none | 0 | 0 | 0 | 0 | debt 15 remains; reserve unfunded; division blocked |
| 006 | 160 | 0 | 0 | 160 | 16 | 0 | 0 | 11 | 133 | `(22,4)` | 5 | 110 | 20 | 3 | reserve closes 14; crew units are ordinary 16, quartermaster 3, gunner 3 |
| 007 | 200 | 20 | 0 | 160 | 16 | 20 prize-crew/tow expense | 0 | 24 | 100 | `(8,2)` | 10 | 80 | 20 | 0 | captured-vessel carrying appraisal 180 in `ship.carried_prize`; market/risk revalue 20 |
| 008 | 80 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | none | 0 | 0 | 0 | 0 | cargo 80 moves to sea-loss counterparty; no division |
| 009 | opening 12 | 0 | 0 | 0 | 0 | 20 created | 0 | 0 | 0 | none | 0 | 0 | 0 | 0 | combat fixture 003 prize 7 and cargo 5 forfeited; debt 3→23; `player_surrender`; `run_loss:false` |
| 010 | 101 | 0 | 0 | 101 | 11 | 0 | 0 | 7 | 83 | `(5,2)` | 11 | 55 | 22 | 6 | opening Captain's Share 50→72; common reserve 13 |

Locked grievance outcomes:

| Fixture | Evidence/result | Severity path | Scheduled outcome |
|---|---|---|---|
| 001 | Underpayment fact opens the grievance; `CompanyInjuryCompensationPaid` from economy fixture 004 resolves it | severity 2; `forming→presented→resolved` | none |
| 002 | Visible promise plus deadline-expiry fact | severity `2→3`; append legal `forming→petition_pending` at the deadline without rewriting prior history | `crew_politics_petition` |
| 003 | Retreat fact delivered once each to Mercer, Shaw, and deckhands cohort | severity `2→3`; `forming→petition_pending` | `crew_politics_petition` |
| 004 | Visible active-Article violation and ledger evidence | severity `3→4`; `forming→presented→escalated` | `captaincy_challenge` |
| 005 | Rumor changes belief but has no canonical visible evidence | no grievance created | none |

Locked vote ballots (`C` captain, `H` challenger):

| Vote fixture | Ballots `(voter: weight, base, margin if marginal → choice)` | Forecast `(definite C, definite H, marginal)` | Exact result |
|---|---|---|---|
| 001 | Mercer `1,4→C`; Baptiste `1,3→C`; deckhands `10,3→C`; Shaw `1,-3→H` | `(12,1,0)` | C 12 / H 1; captain retained; no margin consumed |
| 002 | Mercer `1,-4→H`; Baptiste `1,-3→H`; deckhands `10,-3→H`; Shaw `1,-5→H` | `(0,13,0)` | C 0 / H 13; `deposed_by_vote` |
| 003 | Mercer `1,2,-1→C`; Shaw `1,0,1→C`; deckhands `4,-1,0→H`; specialists `3,2,-1→C` | `(0,0,9)` | C 5 / H 4; captain retained |
| 004 | Mercer `1,-4→H`; Rooke `1,-3→H`; deckhands `8,-3→H`; Baptiste `1,-1,-1→H`; gunners `4,3→C`; specialists `7,3→C` | `(11,10,1)` | C 11 / H 11; default tie retains captain |
| 005 | Pre-vote records may exist but no ballot may resolve while `immediate_combat_danger: true` | no resolved forecast | `deferred_for_combat`, `run_loss:false/loss_reason:null` |

Locked politics bounds `[T]`: belief confidence `0..100`; trust/fear/closeness `-5..5`; relationship debt `-5..5` where positive means the captain owes the member and negative means the member owes the captain; each legitimacy pillar `-5..5`; one appraisal-rule contribution `-5..5`; ordered ballot base score clamps to `-20..20` after all contributions; ballot weight `1..64`; electorate total weight `1..256`. Overflow rejects before clamp.

---

### Task 1: Economy Ledger Contract, Rules, and Validator Core

**Files:**
- Create: `docs/design/economy-ledger-contract.md`
- Create: `prototypes/economy/ledger-rules.json`
- Create: `tools/verify_m0_week2.py`
- Create: `tests/test_verify_m0_week2.py`

**Interfaces:**
- Consumes: `docs/production/game-development-master-plan.md` §4.1, `docs/design/game-flow-spec.md` §§13–15, and combat-emitted stable fact conventions.
- Produces: `verify_ledger_rules(path) -> list[str]`, `verify_ledger_fixture(path, rules) -> list[str]`, and CLI exit status `0` only when every discovered Week 2 artifact passes.

- [ ] **Step 1: Write failing validator tests**

Create `tests/test_verify_m0_week2.py` using `unittest`, temporary directories, and direct imports from `tools.verify_m0_week2`. Include separate tests proving: an unbalanced transaction is rejected; a negative internal asset closing balance is rejected; duplicate stable IDs are rejected; and a minimal balanced transfer passes. Each failure assertion must match a stable diagnostic prefix containing fixture ID and transaction ID.

- [ ] **Step 2: Run the focused tests and verify RED**

Run:

```bash
python3 -m unittest tests.test_verify_m0_week2.LedgerValidationTests -v
```

Expected: import or assertion failure because `tools/verify_m0_week2.py` does not yet implement the ledger interface.

- [ ] **Step 3: Write the authoritative ledger contract**

The contract must close all of these rules without placeholders:

1. Integer `piece_of_eight` in signed 64-bit range is the only prototype valuation unit; JSON booleans and floats are rejected. Physical quantities and capacity are nonnegative integers.
2. Every fixture independently versions `schema_version` and `rules_version`, and contains opening state, `article_terms_snapshot`, normalized aftermath inputs, ordered transactions, facts, expected closing state, `run_loss`, and `loss_reason`.
3. Every transaction has `id`, `stage`, `kind`, `reason_fact_instance_id`, `postings`, and optional `emitted_fact_instance_ids`; every posting has `account_id`, signed integer `delta`, and currency.
4. Closed stages are `gross_source`, `retain_usable`, `carry_cargo`, `liquidate`, `fees_and_debts`, `injury_compensation`, `mandatory_reserve`, `fund_distributable`, `divide_shares`, and `close_settlement`. A zero/no-op stage is explicit. Stage indexes never decrease and the rules file declares legal `stage × kind` pairs.
5. The posting sum is exactly zero. External accounts are explicit non-gameplay counterparties for prize origin, fees, market variance, sea loss, enemy concessions, and creditors.
6. Accounts declare `scope`, `class`, `normal_balance`, `allow_negative`, `persisted`, and `redistributable`. Asset, liability/obligation, clearing, personal, and external semantics are validated separately. Only explicitly redistributable company assets may fund a division.
7. Each asset lot has stable ID, kind, holder, status, quantity, capacity units, appraised value, source prize/fact, and optional closed kind-specific metadata. Opening state declares integer `capacity_limit`; after every transaction the sum of capacity units for live held lots must be `<= capacity_limit`, equality is legal, and overflow rejects before mutation. Lots are created once and consumed once; extraction reduces residual prize value, and a consumed lot can never be sold, lost, or divided again.
8. Liquidation consumes a held asset lot using a content-authored integer quote containing quote ID, asset/port/context IDs, carrying appraisal, itemized market/risk revaluation, `gross_cash_proceeds`, provenance, and rounding rule. Prize-crew/tow is a separate post-sale expense stage and can never also appear inside the quote. Week 2 validates inputs and does not simulate ports or towing.
9. Debt and injury claims are nonnegative obligations with claimant, priority, maturity, original amount, paid amount, and remaining amount. Matured obligations resolve by priority then stable obligation ID; partial payment is allowed, unpaid balance persists, and any unpaid matured mandatory obligation blocks reserve/division.
10. Each relevant fixture locks `article_terms_snapshot` at prize secure/open-account boundary: opaque `snapshot_id`, opaque source Article ID, reserve rule, claimant/share-unit table, and vote override or null. References must structurally equal the complete inline terms; no hash is used. Later Article adoption/conflict semantics remain outside Week 2.
11. Division uses prototype-tunable `[T]` integer floor shares: `unit_value = distributable_pool // total_share_units`; each claimant receives `unit_value * share_units`; remainder passes through a transient rounding clearing account that must close at zero into common reserve. Zero total units reject division.
12. Revaluation posts appraisal/sale difference to `external.market_variance`; destruction or forfeiture consumes the asset into its named external counterparty.
13. A completed division emits a visible occurrence-specific `CompanyDivisionCompleted` fact containing inputs, Article snapshot ID, claimant table, unit value, remainder, and Captain's Share delta. Personal Captain's Share cannot fund a later company division/final settlement.
14. Economy accepts normalized `PrizeSecured`, `InventoryTransferred`, and `CompanyDebtChanged` aftermath records. It never infers monetary value from combat Hull, Prize Integrity, or union-shaped combat projections.
15. Week 2 specifies journal acceptance/rejection purity but intentionally does not select production command envelopes, revision counters, idempotency storage, RNG, or save semantics; those remain Track B ADR work.
16. After every transaction and at closing, each asset-backed account equals the sum of carrying values of its live held lots; debt and injury accounts equal remaining matching obligations; clearing accounts equal their declared in-flight values and close at zero. Normal-balance and nonnegative rules apply after each transaction. Reappraisal changes a lot's carrying value only with a matching balanced `revalue` posting.

- [ ] **Step 4: Create the closed prototype rule vocabulary**

`ledger-rules.json` must use `rules_version: 1`, currency `piece_of_eight`, signed-64-bit integer bounds, the fixed stages above, closed asset kinds/statuses, account↔lot/obligation mappings, capacity-limit semantics, obligation priorities, legal stage/kind/account matrix, Article snapshot schema, liquidation quote schema, and transaction kinds `source`, `transfer`, `revalue`, `expense`, `reserve`, `division`, `loss`, `debt_create`, `debt_repay`, and `settlement`. Article snapshots use opaque `snapshot_id` plus complete inline terms; validator binds references by exact structural equality and no hash/canonicalization algorithm is selected. Define at minimum these accounts: `external.prize_origin`, `external.port_fees`, `external.market_variance`, `external.sea_loss`, `external.enemy_concession`, `external.creditor`, `ship.usable_supplies`, `ship.installed_equipment`, `ship.carried_cargo`, `ship.carried_prize`, `company.cash`, `company.debt_obligation`, `company.common_reserve`, `company.distributable_pool`, `crew.injury_compensation`, `crew.distributed_shares`, `captain.personal_share`, and transient `company.rounding_remainder`.

- [ ] **Step 5: Implement the minimal ledger validator and CLI discovery**

Implement pure functions that load JSON, reject booleans/floats/overflow, enforce closed keys and vocabularies, uniqueness, posting balance, normal-balance/account-stage legality, asset creation/consumption and residual-value conservation, per-transaction `live_capacity_units <= capacity_limit`, obligation priority, quote provenance/arithmetic, Article snapshot presence, exact stage order, declared opening and recomputed closing states, zeroed clearing accounts, loss schema, and Captain's Share non-redistribution. Diagnostics use stable error codes including `CAPACITY_EXCEEDED`, deterministic path/ID context, and sorted output. The CLI discovers rule and fixture paths relative to repository root, prints one summary line, prints diagnostics to stderr, and returns nonzero on any diagnostic. Politics discovery may initially report no error when its directories do not exist so Task 1 can pass independently.

- [ ] **Step 6: Run focused tests and static checks; verify GREEN**

Run:

```bash
python3 -m unittest tests.test_verify_m0_week2.LedgerValidationTests -v
python3 -m json.tool prototypes/economy/ledger-rules.json >/dev/null
git diff --check
```

Expected: all focused tests pass, JSON parses, and `git diff --check` is silent.

- [ ] **Step 7: Commit Task 1**

```bash
git add docs/design/economy-ledger-contract.md prototypes/economy/ledger-rules.json tools/verify_m0_week2.py tests/test_verify_m0_week2.py
git commit -m "feat: define deterministic economy ledger contract"
```

### Task 2: Ten Deterministic Economy Fixtures

**Files:**
- Create: `prototypes/economy/fixtures/001_basic_cash_prize.json`
- Create: `prototypes/economy/fixtures/002_retain_supplies_equipment.json`
- Create: `prototypes/economy/fixtures/003_fees_and_debt.json`
- Create: `prototypes/economy/fixtures/004_injury_compensation.json`
- Create: `prototypes/economy/fixtures/005_mandatory_reserve.json`
- Create: `prototypes/economy/fixtures/006_weighted_officer_shares.json`
- Create: `prototypes/economy/fixtures/007_prize_vessel_liquidation_risk.json`
- Create: `prototypes/economy/fixtures/008_cargo_lost_at_sea.json`
- Create: `prototypes/economy/fixtures/009_player_surrender_concession.json`
- Create: `prototypes/economy/fixtures/010_final_settlement_rounding.json`
- Modify: `tests/test_verify_m0_week2.py`
- Modify: `tools/verify_m0_week2.py`

**Interfaces:**
- Consumes: Task 1 rule vocabulary and `verify_ledger_fixture`.
- Produces: exactly ten cases using only root `schema_version: 1` and `rules_version: 1`, plus repository-wide ledger gate coverage; `fixture_version` is forbidden.

- [ ] **Step 1: Add failing repository-fixture tests**

Add tests that require exactly ten economy fixture files, require the ten exact IDs listed below, and call `verify_ledger_fixture` on every file. Add one mutation per stable rejection code covering boolean/float/overflow, unknown key/enum, duplicate IDs, unbalanced postings, wrong normal balance, illegal stage/kind/account pairing, out-of-order stage, duplicated residual/extracted value, consumed asset reuse, `CAPACITY_EXCEEDED` at an intermediate transaction, quote context/arithmetic, unpaid mandatory obligation bypass, Article snapshot mismatch, division remainder/clearing, Captain's Share isolation, final-settlement redivision, canonical loss schema, and expected closing state.

- [ ] **Step 2: Run economy fixture tests and verify RED**

Run:

```bash
python3 -m unittest tests.test_verify_m0_week2.EconomyFixtureTests -v
```

Expected: failure because the ten fixtures do not exist.

- [ ] **Step 3: Author fixtures 001–005**

Use exact fixture IDs `prototype.economy.fixture.001_basic_cash_prize` through `prototype.economy.fixture.005_mandatory_reserve`. Cover, respectively: simple cash prize and division; retained asset lots/capacity before cargo sale; full prior-debt repayment; injury claim provenance/payment before reserve; and insufficient proceeds paying only 45 of debt 60, leaving debt 15, reserve unfunded, and division blocked. Every case includes purpose, immutable Article terms snapshot, opening accounts/assets/obligations, normalized aftermath inputs, ordered stages/transactions, emitted fact instances, exact closing state, `run_loss:false`, `loss_reason:null`, and audit explanation. Use the locked numeric table verbatim.

- [ ] **Step 4: Author fixtures 006–010**

Use exact fixture IDs `prototype.economy.fixture.006_weighted_officer_shares` through `prototype.economy.fixture.010_final_settlement_rounding`. Cover, respectively: locked claimant eligibility/share units with observable remainder 3; captured-vessel quote with combat provenance using exact waterfall `carrying appraisal 180 → market/risk revalue -20 → gross_cash_proceeds 160 → separate post-sale prize-crew/tow expense -20 → port fee -16 → reserve -24 → pool 100` (the quote excludes crew/tow and never calls 160 net proceeds); total cargo lot loss before port and prevention of reuse; player surrender cross-reconciled to combat fixture 003 values prize 7, cargo 5, debt 3→23, zero sale proceeds, `run_loss:false`; and final settlement that divides only current open company value/assets while preserving prior Captain's Share 50 and ending at 72. Use the locked numeric table verbatim.

- [ ] **Step 5: Extend validator for fixture-specific arithmetic**

Recompute gross/asset-lot provenance, capacity, residual value, quote deductions, obligation balances/priority, stage monotonicity, division `unit_value`, every claimant allocation, total allocated amount, remainder/zeroed clearing, closing state, emitted division fact payload, blocked/no-division cases, and final-settlement isolation. Resolve fixture 009 through normalized bridge facts and verify its exact combat fixture 003 event payload without consuming the combat projection shape. Require `player_surrender`, `run_loss:false`, `loss_reason:null`; fixture 010 preserves opening `captain.personal_share` and adds only 22.

- [ ] **Step 6: Run economy tests and full validator; verify GREEN**

Run:

```bash
python3 -m unittest tests.test_verify_m0_week2.LedgerValidationTests tests.test_verify_m0_week2.EconomyFixtureTests -v
python3 tools/verify_m0_week2.py
find prototypes/economy -name '*.json' -print0 | xargs -0 -n1 jq -e . >/dev/null
git diff --check
```

Expected: tests pass; verifier prints `M0 Week 2 verification passed: 10 economy fixtures, 0 politics fixtures`; JSON and whitespace checks pass.

- [ ] **Step 7: Commit Task 2**

```bash
git add prototypes/economy/fixtures tools/verify_m0_week2.py tests/test_verify_m0_week2.py
git commit -m "test: add ten golden economy ledger fixtures"
```

### Task 3: Crew Politics Contract, Rules, and Validator Core

**Files:**
- Create: `docs/design/crew-politics-contract.md`
- Create: `prototypes/politics/politics-rules.json`
- Modify: `tools/verify_m0_week2.py`
- Modify: `tests/test_verify_m0_week2.py`

**Interfaces:**
- Consumes: normalized occurrence catalog resolved from combat ordered events, economy-emitted facts, and local politics facts; the four legitimacy pillars; named crew/cohort model; pending `CrewPolitics`; and the two-loss product contract.
- Produces: `verify_politics_rules(path) -> list[str]`, `verify_grievance_fixture(path, rules, source_catalog) -> list[str]`, and `verify_vote_fixture(path, rules, source_catalog) -> list[str]`.

- [ ] **Step 1: Add failing politics-core tests**

Add tests proving: duplicate `(fact_instance_id, observer_id)` processing is rejected while two occurrences of one semantic fact remain legal; rumor cannot become canonical grievance evidence; forged contribution totals are rejected; severity and stage are distinct; illegal promise/grievance/challenge transitions reject; duplicate/ineligible electorate members reject; non-marginal voters cannot consume margin; margin outside `[-1,1]` or reused/out-of-order margin rejects; a tie preserves the captain; combat danger defers without consuming margin; and deposition cannot occur without a completed losing formal vote.

- [ ] **Step 2: Run politics-core tests and verify RED**

```bash
python3 -m unittest tests.test_verify_m0_week2.PoliticsValidationTests -v
```

Expected: failure because politics verification functions are absent.

- [ ] **Step 3: Write the authoritative crew-politics contract**

Close these semantics:

1. `PoliticalFactInstance` normalizes combat/economy occurrences with unique instance ID, semantic fact ID, source system/event/sequence, Watch, actor, subject, severity, interpretation, visibility rule, witnesses, and causation ID. Ordered source events—not projection summaries—are authoritative.
2. `ObservationReceipt` records fact instance, observer, direct/report/record/rumor channel, delivery Watch, source, player visibility, and fidelity. Unique key is `(fact_instance_id, observer_id)`; rumor carries a typed claim and never canonical-evidence status.
3. `BeliefRecord` stores observer, typed proposition, bounded integer confidence, stance, supporting/contradicting receipts, update rule, and before/after audit. Wrong belief is legal.
4. Directed relationships store bounded trust, debt with explicit direction, fear, and closeness; legitimacy stores bounded Fairness/Fortune/Courage/Seamanship. Overall confidence is projection only.
5. Promise lifecycle is `offered→active→fulfilled|breached|released`; owner, beneficiary, demand/effect, created/deadline Watch, evidence, and history are required. Missed deadline emits one breach fact and never silently changes grievance state.
6. Grievance severity is magnitude `1..5`; lifecycle stage is separately `forming`, `petition_pending`, `presented`, `deferred`, `resolved`, `withdrawn`, or `escalated`. Required fields include definition, owner, target, occurrence-specific evidence, demand, severity, stage, created/deadline Watch, supporters, repeat/merge key, resolution paths, and history. Terminal history remains auditable.
7. Intent uses closed `observe`, `seek_private_answer`, `raise_petition`, `organize_support`, `call_challenge`, `support_captain`, `support_challenger`, `stand_down`; it schedules but never directly resolves a vote/loss. Pending politics uses source, kind, created/earliest Watch, priority, and stable-ID tie-break.
8. Challenge lifecycle is `warning→organizing→challenge_pending→active→electorate_locked→resolved` plus `deferred_for_combat`. Only active formal challenge plus Article terms snapshot may lock an electorate.
9. Electorate snapshot lists eligible named voters and cohort members/counts, status/Article eligibility, weight, and disjoint membership proof. Named voters cannot also exist inside a cohort; dead/missing/incapacitated/ineligible members are excluded; ballot total equals locked eligible weight.
10. Every contribution is recomputed by a closed appraisal rule containing rule ID, priority, source layer/predicate, signed integer `[T]` value/formula, visibility, repeat/stack key, and clamp. Positive supports captain; negative supports challenger. Base score is stable ordered sum; fixture totals are expected output only.
11. Scores `>=3` are definite captain, scores `<=-3` definite challenger, `[-2,2]` marginal. Only marginal ballots consume exactly one fixture-supplied margin in `[-1,1]` at accepted resolution, in ballot stable-ID order, with named stream and before/after provenance. Non-marginal/deferred ballots consume none; production RNG/hash remains Track B.
12. Marginal final score `>=1` supports captain, otherwise challenger; no abstention exists. Forecast is `captain_min=definite_captain`, `captain_max=definite_captain+marginal`, `challenger_min=definite_challenger`, `challenger_max=definite_challenger+marginal`.
13. Default challenge uses strict challenger majority; ties preserve captain. Only completed losing formal vote emits `run_loss:true/loss_reason:deposed_by_vote`; all other politics outputs use `false/null`, and politics can never emit `sunk_in_combat`.
14. Immediate combat danger is checked atomically before electorate lock. It transitions `active→deferred_for_combat`; no snapshot/ballot/margin exists. Combat end at the next eligible boundary transitions `deferred_for_combat→active`; each accepted defer/resume appends exactly one history event. Repeated danger while already deferred is a no-op, and no combat can interleave after lock because lock+resolution is one prototype boundary. Winning does not erase grievances.
15. Consequential dialogue remains `CrewPolitics`/port-only. Template explanation derives from visible sources, contribution lines, grievance deadlines/paths, forecast bands, electorate exclusions, margin provenance, and resolution. LLM output is unparsed, state/hash-external, optional, and template-fallback-only.

- [ ] **Step 4: Create closed politics rules**

`politics-rules.json` uses `rules_version: 1`; the exact locked domain bounds above; closed schemas/vocabularies for normalized fact instances, receipts/channels, typed beliefs/confidence, directed relationships, legitimacy, promises, grievance definitions/severity/stages/merge, intents/pending outcomes, challenges, electorate/member eligibility, appraisal rules, contribution visibility, forecast, margin consumption, ballots, explanations, resolutions, and loss causation. It also defines a normalization rule deriving `AftermathRetreatRecorded` from combat fixture 002's ordered `OutcomeSelected(player_escape)` occurrence; this is the authoritative source for grievance fixture 003 and does not modify Week 1 combat files. Thresholds are prototype `[T]`: definite captain `3`, definite challenger `-3`, marginal `-2..2`, margin `-1..1`, marginal captain minimum `1`, strict challenger majority, tie `captain_retained`.

- [ ] **Step 5: Implement minimal politics validators**

Validate closed structure/keys, vocabularies/bounds, unique occurrence IDs, observer receipt uniqueness, belief/promise/relationship/grievance/challenge transitions, evidence existence/channel/visibility, repeat merge, deadline monotonicity, pending scheduling, appraisal rule applicability and recomputed contributions, electorate eligibility/disjoint membership/weight conservation, ordered single-use margin provenance, forecast formula, ballots/totals/threshold, explanation completeness, combat deferral/non-consumption, and exact loss causation. Politics directories may contain zero fixture files until Task 4.

- [ ] **Step 6: Run politics tests and static checks; verify GREEN**

```bash
python3 -m unittest tests.test_verify_m0_week2.PoliticsValidationTests -v
python3 -m json.tool prototypes/politics/politics-rules.json >/dev/null
git diff --check
```

Expected: focused tests pass, JSON parses, whitespace check is silent.

- [ ] **Step 7: Commit Task 3**

```bash
git add docs/design/crew-politics-contract.md prototypes/politics/politics-rules.json tools/verify_m0_week2.py tests/test_verify_m0_week2.py
git commit -m "feat: define deterministic crew politics contract"
```

### Task 4: Five Grievance and Five Vote Fixtures

**Files:**
- Create: `prototypes/politics/grievance-fixtures/001_injury_compensation_resolved.json`
- Create: `prototypes/politics/grievance-fixtures/002_broken_promise_escalates.json`
- Create: `prototypes/politics/grievance-fixtures/003_retreat_shared_petition.json`
- Create: `prototypes/politics/grievance-fixtures/004_articles_violation_challenge.json`
- Create: `prototypes/politics/grievance-fixtures/005_rumor_without_evidence_rejected.json`
- Create: `prototypes/politics/vote-fixtures/001_clear_captain_victory.json`
- Create: `prototypes/politics/vote-fixtures/002_clear_deposition.json`
- Create: `prototypes/politics/vote-fixtures/003_marginal_seeded_vote.json`
- Create: `prototypes/politics/vote-fixtures/004_articles_coalition_vote.json`
- Create: `prototypes/politics/vote-fixtures/005_combat_deferred_vote.json`
- Modify: `tools/verify_m0_week2.py`
- Modify: `tests/test_verify_m0_week2.py`

**Interfaces:**
- Consumes: Task 3 politics rules plus normalized occurrence resolver over combat ordered events, economy facts from Task 2, and local fixture facts.
- Produces: exactly five grievance and five vote golden cases whose outputs are independently recomputable.

- [ ] **Step 1: Add failing repository-fixture tests**

Require exactly five files in each politics fixture directory and exact IDs. Add stable-code mutations for duplicate occurrence receipt, rumor-forged evidence, missing appraisal rule/forged contribution, promise/grievance/challenge transition, stale scheduling, duplicate/ineligible electorate member, weight/overflow, incorrect forecast, illegal/reused/unconsumed margin, tie, early/non-vote deposition, third loss string, and deposition during combat deferral.

- [ ] **Step 2: Run politics fixture tests and verify RED**

```bash
python3 -m unittest tests.test_verify_m0_week2.PoliticsFixtureTests -v
```

Expected: failure because the ten politics fixtures do not exist.

- [ ] **Step 3: Author five grievance fixtures**

Cover the locked grievance matrix. Each golden record contains schema/rules/content versions, complete initial state, normalized combat/economy/local fact instances, receipts, accepted input/tick, contiguous ordered events, recomputable appraisal outputs, beliefs/relationships/promises, grievance candidate/current record with separate severity/stage, intent/cohort influence, pending outcome, explanation projection, complete expected end state, `run_loss:false`, and `loss_reason:null`. External evidence resolves by occurrence ID from same fixture, economy emitted facts, combat `FactEmitted` events, or the one closed Task 3 normalization `AftermathRetreatRecorded` whose underlying source must exactly match combat fixture 002's ordered `OutcomeSelected(player_escape)` event.

- [ ] **Step 4: Author five vote fixtures**

Cover the locked ballot matrix. Every resolved vote includes active challenge, immutable Article terms snapshot, disjoint electorate/member eligibility, source records, recomputed contributions, category, ordered margin draw provenance if legal, choice/weight, forecast formula/bands, exact totals, threshold, result, aftermath, explanation projection, emitted facts, and canonical loss fields. Fixture 002 alone uses `run_loss:true/loss_reason:deposed_by_vote`; fixtures 001/003/004 use `false/null`; fixture 005 locks no electorate, consumes no margin, defers to next eligible boundary, preserves grievance, and uses `false/null`.

- [ ] **Step 5: Extend validator for cross-artifact references and exact outcomes**

Resolve every external occurrence reference through the Task 3 source-catalog contract: same-fixture facts, economy emitted facts, combat ordered `FactEmitted`, plus verified `AftermathRetreatRecorded` derived only from combat fixture 002's ordered `OutcomeSelected(player_escape)` event; never from projection summaries. Recompute receipt/appraisal/contribution, promise/grievance/challenge state, scheduling, electorate, forecast bands, ballots/margin consumption, weighted totals, vote result, explanation, and loss. Enforce that only clear-deposition emits political loss, politics never emits `sunk_in_combat`, and no third loss exists.

- [ ] **Step 6: Run politics tests and full validator; verify GREEN**

```bash
python3 -m unittest tests.test_verify_m0_week2.PoliticsValidationTests tests.test_verify_m0_week2.PoliticsFixtureTests -v
python3 tools/verify_m0_week2.py
find prototypes/politics -name '*.json' -print0 | xargs -0 -n1 jq -e . >/dev/null
git diff --check
```

Expected: tests pass; verifier prints `M0 Week 2 verification passed: 10 economy fixtures, 5 grievance fixtures, 5 vote fixtures`; JSON and whitespace checks pass.

- [ ] **Step 7: Commit Task 4**

```bash
git add prototypes/politics tools/verify_m0_week2.py tests/test_verify_m0_week2.py
git commit -m "test: add golden grievance and vote fixtures"
```

### Task 5: Week 2 Gate, Production Records, and Whole-Package Audit

**Files:**
- Create: `docs/production/m0-week-2-scorecard.md`
- Create: `docs/playtests/m0-week-2-economy-audit.md`
- Create: `docs/playtests/m0-week-2-politics-audit.md`
- Modify: `docs/production/decision-log.csv`
- Modify: `docs/production/dependency-register.csv`
- Modify: `docs/production/game-development-master-plan.md`
- Modify: `docs/design/game-flow-spec.md`
- Modify: `tests/test_verify_m0_week2.py`

**Interfaces:**
- Consumes: all Task 1–4 artifacts and reviewer reports.
- Produces: precise Week 2 closure only, with later M0 packages still open.

- [ ] **Step 1: Add failing bookkeeping/gate tests**

Add a repository gate test that requires all 20 Week 2 fixtures; zero diagnostics; canonical `run_loss/loss_reason` on the new fixtures; and a read-only legacy combat adapter that derives effective `sunk_in_combat` only from existing sunk terminal events and non-loss from other existing terminal booleans without requiring or modifying Week 1 fields. Also require exact M0W2-01..05 completion with all other open M0 rows unchanged; dependency references resolvable and acyclic; exact CSV headers/column counts/unique IDs; accepted decisions with owner ≠ reviewer, existing evidence paths, and resolvable `changes_decision_id`; no unchecked scorecard item; exact unconditional reviewer roles; Week 2-complete but M0/backend/Godot-incomplete status; two audit files with required case IDs and unconditional verdicts; placeholder scan; and an allowed-path/scope scan rejecting `.cs`, `.csproj`, `project.godot`, UI/art/audio/LLM/network dependencies.

- [ ] **Step 2: Run repository gate and verify RED**

```bash
python3 -m unittest tests.test_verify_m0_week2.RepositoryGateTests -v
```

Expected: failure because production closure records do not yet exist.

- [ ] **Step 3: Reconcile flow specification**

Replace broad economy/politics language only where necessary with links and compact authoritative summaries. Preserve Watch scheduling, combat aftermath, two losses, and LLM boundary. State that Week 2 consumes `article_terms_snapshot` but Article adoption/categories/conflicts remain incomplete; normalized aftermath bridge records, not combat state unions or Prize Integrity, feed economy. Do not duplicate full contracts.

- [ ] **Step 4: Record accepted design decisions**

Append decisions for: balanced scoped ledger/asset/obligation conservation; `[T]` floor-share/remainder-to-reserve prototype; Captain's Share/common reserve isolation; normalized aftermath bridge and structural Article snapshot boundary; fact-instance/receipt/belief/relationship/promise/grievance/intent/challenge separation; evidenced grievance lifecycle; `[T]` visible deterministic vote thresholds with narrow resolution-time margin; electorate conservation; combat deferral/tie behavior; canonical Week 2 loss fields plus legacy combat adapter; and exact limited M0W2 gate. Every row names distinct owner/reviewer, evidence file, date `2026-07-15`, valid `[P]`/`[T]` classification, and `changes_decision_id` only when it actually supersedes an existing decision. Work dependencies remain solely in `dependency-register.csv`. Add M3 comprehension/visibility `[E]` and M4 balance `[E]` gates with owner/reviewer without closing them.

- [ ] **Step 5: Close only Week 2 dependencies and update current status**

Set M0W2-01 through M0W2-05 to `complete`. Update the master-plan status and Track A entries 3–4 to complete; keep entries 5–7 and Tracks B–D incomplete. State explicitly that backend implementation begins only after full M0 and that the next Track A package is Articles categories/conflict matrix followed by Crown Pressure/recovery.

- [ ] **Step 6: Write the Week 2 scorecard and audit record**

First produce two independent no-oral desk audits without reading validator implementation. Economy audit manually recomputes fixtures 001/006/009/010 from contract/rules/fixture packet. Politics audit manually recomputes grievance 002/005 and vote 001/002/003/005 from visible sources/rules/weights/margins. Each records reviewer identity/type, packet, duration, arithmetic/transitions, ambiguities, mismatches, and unconditional APPROVE/REJECT. Then scorecard checks contract closure, 10+5+5, economy conservation, Captain's Share isolation, occurrence idempotency, evidenced grievances, electorate/forecast/vote recomputation, combat bridge, canonical two-loss invariant, tests, governance, audits, reviewer approvals, and scope. Exact gate roles are Game Director, Systems/Combat Designer, Technical Director, QA, and Producer; owner cannot approve their own gate pass. Explicitly deny human-playtest status.

- [ ] **Step 7: Run the complete gate; verify GREEN**

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tools/verify_m0_week2.py
find prototypes -name '*.json' -print0 | xargs -0 -n1 jq -e . >/dev/null
test "$(find prototypes/economy/fixtures -name '*.json' | wc -l | tr -d ' ')" = 10
test "$(find prototypes/politics/grievance-fixtures -name '*.json' | wc -l | tr -d ' ')" = 5
test "$(find prototypes/politics/vote-fixtures -name '*.json' | wc -l | tr -d ' ')" = 5
! rg -n '^\s*- \[ \]' docs/production/m0-week-2-scorecard.md
! rg -n 'TBD|TODO|implement later|placeholder' docs/design docs/production/m0-week-2-scorecard.md prototypes/economy prototypes/politics tools/verify_m0_week2.py
test -z "$(find . -type f \( -name '*.cs' -o -name '*.csproj' -o -name 'project.godot' \) -print)"
git diff --check
git diff --name-only "$(git merge-base main HEAD)"...HEAD > /tmp/m0-week2-changed-paths.txt
```

Expected: all tests pass; validator reports 10 economy, 5 grievance, and 5 vote fixtures; counts are exact; scorecard/placeholder/scope/whitespace gates pass; changed paths are restricted to the File Map plus this plan and SDD bookkeeping is ignored.

- [ ] **Step 8: Commit Task 5**

```bash
git add docs/design/game-flow-spec.md docs/production docs/playtests/m0-week-2-*.md tests/test_verify_m0_week2.py
git commit -m "docs: close M0 week two design gate"
```

## Final Review Gate

Before claiming completion:

1. Produce a whole-branch review package from the branch merge base.
2. Obtain an independent reviewer verdict for plan compliance, semantic correctness, fixture quality, scope containment, and production bookkeeping.
3. Fix every Critical and Important finding, rerun covering tests, and obtain re-review.
4. Run the complete Task 5 verification commands fresh after the final commit, then require `test -z "$(git status --porcelain)"`.
5. Report Week 2 complete only if all commands pass; continue to state that M0, Articles, Track A 5–7, Tracks B–D, backend, and Godot production are incomplete.
