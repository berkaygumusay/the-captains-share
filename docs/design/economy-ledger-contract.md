# The Captain's Share — Economy Ledger Contract

**Version:** 1
**Status:** Authoritative M0 Week 2 design-prototype contract
**Rules vocabulary:** `prototypes/economy/ledger-rules.json`, `rules_version: 1`

> **Where the current numbers live (added 2026-12-26).** The rules below stay frozen. Prices, targets, share blocks, division stances, concealment and ledger version 2 live in `prototypes/foundation/economy.json`, explained in `docs/foundation/04-ekonomi-siyaset-baski.md`. Where a `[T]` value, a name or an added rule differs, the foundation layer wins; no `[P]` rule changes, except the one in the next paragraph, which waits for the project owner. File owners are listed in `docs/foundation/00-omurga.md`, section 2.
>
> **One `[P]` rule waits for the project owner (added 2026-12-27).** DEC-ECONOMY-003 lets the Captain's Share receive only the division delta. DEC-ECONOMY-028 widens it. It is a proposal made by delegated authority, and the project owner has not confirmed it: written events may raise the captain's share by a small `personal_gain`, and a hidden purse that passes the last audit joins it. `prototypes/foundation/economy.json` (`ledger_extension`) is already written for the wider rule.
>
> **Six rules the foundation layer adds (added 2026-12-26, the last three 2026-12-27).** They live in `prototypes/foundation/economy.json`; this contract keeps its text.
>
> - *Payment order.* The order between a debt and an injury claim is `ledger_extension.payment_order`: fees, then matured debts, then injury claims. The priority numbers of section 8 order payments inside one stage only.
> - *Stage order.* `ledger_extension.journal_rule`: the stages of section 4 are checked only among the records of one account. Loans, early debt payments, hush money, bribes, recovery costs, written effects, the loss of cargo or a prize, and draws from the reserve that pay a bill are booked outside the account and never move its stage. An account that stays open after its payments starts again at `gross_source`.
> - *Opening an account.* The "prize-secure/open-account boundary" of section 9 is `share_blocks.account_rule`: the first prize, cargo or wage opens the account, and cargo or a hull left unsold after a division opens the next one at once. Loot equipment in the hold opens none until it is sold.
> - *Port fees.* `fees.rule`: the percent is taken once, from what the present port call brought in, sales and wages together. An account left open does not pay it again on earlier income.
> - *Equipment.* `ledger_extension.equipment_postings`: `ship.installed_equipment` also holds loot that lies in the hold, and three legal paths of `legal_stage_kind_accounts` are opened to it, so that a piece can be found, sold and lost.
> - *Wound claims.* `injury_compensation.due_rule`: an injury claim is paid whole or not at all, the oldest first. The partial payment of section 8 stays legal for a debt.

## 1. Scope and authority

This contract closes the prototype path required by the master plan:

```text
gross prize
→ immediately usable supplies/equipment
→ carried cargo
→ port sale value
→ fees and debts
→ injury compensation
→ mandatory common reserve
→ distributable pool
→ weighted crew/officer shares
→ Captain's Share
```

It governs pure acceptance or rejection of an authored journal. It is not a
production persistence or command protocol. Week 2 deliberately does not select
command envelopes, revision counters, idempotency storage, RNG, save semantics,
port simulation, towing simulation, or Article adoption/amendment rules. Those
remain Track B and later design work. Rejection changes no ledger, lot,
obligation, fact, or Article snapshot state.

The prototype consumes normalized aftermath records and content-authored
valuation inputs. It has no Godot, backend, network, LLM, or production runtime
dependency.

## 2. Numbers, currency, and JSON types

`piece_of_eight` is the only valuation currency. Every monetary value and
posting delta is a JSON integer in the inclusive signed 64-bit range
`[-9223372036854775808, 9223372036854775807]`. Arithmetic is checked before a
result is committed. JSON booleans are never integers, and JSON floats are
rejected anywhere a number appears. There is no implicit decimal conversion.

Physical `quantity`, `capacity_units`, `capacity_limit`, share units, original
obligation amount, paid amount, and remaining amount are nonnegative integers.
Zero is legal unless a rule explicitly requires a positive value. Division is
the one place where total share units must be positive.

## 3. Fixture envelope

Every fixture is independently replayable and has exactly these required root
members:

- `schema_version: 1` and `rules_version: 1`;
- stable `id` and human-readable `purpose`;
- complete `opening_state`;
- one immutable inline `article_terms_snapshot`;
- `normalized_aftermath_inputs`;
- ordered `transactions`;
- occurrence-specific `facts`;
- complete `expected_closing_state`;
- canonical `run_loss` and `loss_reason`;
- human-readable `audit_explanation`.

The only optional root members are `liquidation_quotes` and
`article_terms_references`. A reference is the complete snapshot object and
must equal the inline `article_terms_snapshot` structurally: every key, value,
array element, and array order is identical. No hash, canonical byte encoding,
or canonicalization algorithm is selected.

`opening_state` contains `capacity_limit`, `accounts`, `asset_lots`,
`obligations`, and `in_flight_clearing`. `expected_closing_state` contains
`accounts`, `asset_lots`, `obligations`, `in_flight_clearing`, and the derived
`live_capacity_units`. Omitted account entries mean zero for comparison; a
fixture may list only the accounts it exercises.

`run_loss` is a JSON boolean. `loss_reason` is non-null exactly when
`run_loss` is true and is then only `sunk_in_combat` or `deposed_by_vote`.
Ledger settlement cannot create another loss condition.

Every stable ID in the envelope and nested records is a nonempty JSON string
before it enters uniqueness, lookup, or ordering logic. A malformed ID or
collection produces a deterministic diagnostic rather than an exception.
Version fields, capacity fields, closing balances, and division audit numbers
use the integer rule above: JSON `true` and `false` never satisfy version `1`
or numeric equality.

## 4. Journal and stage order

The closed stages, in nondecreasing order, are:

1. `gross_source`
2. `retain_usable`
3. `carry_cargo`
4. `liquidate`
5. `fees_and_debts`
6. `injury_compensation`
7. `mandatory_reserve`
8. `fund_distributable`
9. `divide_shares`
10. `close_settlement`

A fixture may omit an inapplicable stage. If it records an applicable stage
that changes nothing, it supplies a transaction whose postings are all zero and
sets `no_op: true`. A nonzero transaction cannot claim to be a no-op. Stage
indexes never decrease, including between two transactions of the same stage.

Each transaction has exactly:

- stable `id`, unique within the fixture;
- `stage` from the ordered vocabulary;
- `kind` from `source`, `transfer`, `revalue`, `expense`, `reserve`,
  `division`, `loss`, `debt_create`, `debt_repay`, or `settlement`;
- `reason_fact_instance_id` resolving to a fixture fact or normalized aftermath
  occurrence;
- one or more `postings`.

It may additionally have `emitted_fact_instance_ids`, `asset_mutations`,
`obligation_mutations`, `liquidation_quote_id`, an exact
`article_terms_snapshot`, a `division` audit, `no_op`, or
`expected_in_flight_clearing`. Every posting contains only `account_id`, signed
integer `delta`, and `currency: piece_of_eight`.

The sum of every transaction's posting deltas is exactly zero. The legal
`stage × kind × account` matrix is closed and executable in
`ledger-rules.json`; a combination not listed there is illegal. Applying a
transaction, all mutations, invariant checks, and emitted facts is atomic.

## 5. Account semantics

Every account definition declares `scope`, `class`, `normal_balance`,
`allow_negative`, `persisted`, and `redistributable`.

- Debit-normal asset, clearing, and personal accounts hold nonnegative signed
  balances. A negative balance is rejected after each transaction, not merely
  at closing.
- Credit-normal obligation accounts store their nonnegative obligation amount
  as a negative signed balance. A positive signed balance is the wrong normal
  side. Their magnitude must equal the matching remaining obligations.
- External accounts are explicit, non-gameplay counterparties and may hold
  either sign. They make origin, disposal, and expense value auditable without
  inventing an internal asset.
- Clearing accounts are transient. Their current balance must equal the
  transaction's declared in-flight value and every clearing account closes at
  exactly zero.
- Personal accounts are persisted recipient property, not company assets.

The required external counterparties are prize origin, port fees, market
variance, sea loss, enemy concessions, and creditors. The required gameplay
accounts separate usable supplies, installed equipment, carried cargo, carried
prize, company cash, debt obligation, common reserve, distributable pool,
injury compensation, crew distributions, personal Captain's Share, and the
rounding remainder.

Only an account with `scope: company`, `class: asset`, and
`redistributable: true` may fund `company.distributable_pool`. Ship-retained
supplies/equipment, common reserve, crew distributions, and personal Captain's
Share are not redistributable. A distributed Captain's Share may never post a
negative delta in a later `division` or `settlement`. Final settlement divides
only open company value and currently carried prizes.

## 6. Asset lots and capacity

An asset-backed account is never an unsupported appraisal. Each lot has exactly
these required members:

- stable `id`;
- closed `kind`;
- `holder_account_id` mapped to that kind by the rules;
- closed `status`;
- nonnegative `quantity`, `capacity_units`, and `appraised_value`;
- stable `source_prize_id` and occurrence-specific
  `source_fact_instance_id`;
- optional `metadata` restricted to the closed keys for its kind.

Closed kinds are `supplies`, `equipment`, `cargo`, `prize_vessel`, `coin`, and
`valuables`. Live statuses are `held` and `installed`. Terminal statuses are
`liquidated`, `lost`, `forfeited`, `divided`, and `consumed`.

The five atomic mutation forms are:

- `create`: contains a complete `lot` never previously created;
- `transfer`: contains `lot_id`, new `holder_account_id`, and live `status`;
- `revalue`: contains `lot_id` and nonnegative `new_appraised_value`;
- `extract`: contains `lot_id`, `residual_appraised_value`, and a complete new
  `extracted_lot`; residual plus extracted appraisal must equal the source
  appraisal before extraction;
- `consume`: contains `lot_id` and terminal `final_status`, then sets its
  appraisal and capacity use to zero.

Mutation-created and extracted lots must begin in a live status, and `transfer`
must target a live status. A closed status appearing in `create`, `extract`, or
`transfer` is an unauthorized terminalization; recording a terminal status is
exclusive to an authorized `consume` operation.

A stable lot ID is created once and consumed once. A consumed lot can never be
transferred, revalued, extracted, sold, lost, forfeited, or divided again.
Extraction cannot duplicate value: it reduces residual prize value by exactly
the extracted lot's appraisal.

Terminal mutation is legal only on its exact semantic path in the closed
journal: `liquidated` only for `liquidate × transfer` with the matching quote;
`lost` or `forfeited` only for `kind: loss` with its matching external
counterparty. The other terminal vocabulary values are reserved for a later
closed transaction rule and therefore reject in Week 2 rather than authorizing
generic consumption from an unrelated transaction kind.

At opening and after every transaction, each mapped asset account equals the
sum of `appraised_value` for its live lots held in that account. Reappraisal
changes a lot's carrying value only in a `revalue` transaction that contains a
balancing `external.market_variance` posting. An `asset_mutations[].op:
revalue` nested under any other transaction kind rejects before changing the
lot; balanced postings or correct final backing cannot substitute for the
required kind boundary.

`capacity_limit` is fixed for the fixture. After each prospective transaction,
the validator sums `capacity_units` for all live lots. The sum may equal the
limit. If it exceeds the limit or checked arithmetic overflows, the transaction
rejects before any account, lot, obligation, or fact mutation is accepted.

## 7. Liquidation and disposal

Liquidation consumes one live held lot and references one content-authored
quote with exactly:

- stable `quote_id` and `asset_lot_id`;
- stable `port_id` and `context_id`;
- integer `carrying_appraisal`;
- ordered itemized `revaluation_items`, each with closed authored `kind`, signed
  integer `amount`, and stable `source_id`;
- integer `gross_cash_proceeds`;
- `provenance` containing exactly nonempty stable `source_content_id` and
  `source_fact_instance_id`;
- rounding rule `integer_exact` or `floor_each_item`.

Revaluation item kind is one of `market`, `risk`, `condition`, or
`port_demand`. The quote arithmetic is
`carrying_appraisal + sum(revaluation item amounts) = gross_cash_proceeds`.
Every `liquidate × transfer` transaction must carry that quote reference and
exactly one `consume` mutation for the quote's lot with final status
`liquidated`. The lot must still be held at the quoted carrying appraisal. Its
postings are exactly the lot holder decrease by carrying appraisal, company
cash increase by gross proceeds, and `external.market_variance` increase by
`carrying appraisal - gross proceeds`. Thus market/risk revaluation, sale
proceeds, and lifecycle consumption cannot diverge.

`prize_crew` and `tow` are forbidden quote item kinds. They are post-sale
expenses in `fees_and_debts`, separate from gross proceeds, so the same cost can
never be counted both inside and outside a quote. Week 2 validates authored
inputs and arithmetic; it does not generate port prices or simulate prize
crews/towing.

Destruction posts the full carrying value into `external.sea_loss` and consumes
the lot as `lost`. Forfeiture posts it into
`external.enemy_concession` and consumes it as `forfeited`. A `loss`
transaction consumes exactly one currently held lot; terminal status and named
external counterparty must be the matching pair, with source-account decrease
and counterparty increase both exactly equal to carrying value.

## 8. Debts and injury claims

An obligation has stable `id`, `kind`, `claimant_id`, integer `priority`,
`maturity`, boolean `mandatory`, nonnegative `original_amount`, `paid_amount`,
and `remaining_amount`, plus `source_fact_instance_id`. The invariant is
`paid_amount + remaining_amount = original_amount`.

Closed kinds are `injury_claim` at priority 10 and `debt` at priority 20.
Maturity is `matured` or `future`. Among matured nonzero obligations, repayment
order is ascending priority and then ascending stable obligation ID. Partial
payment is legal; it increments paid and decrements remaining by the same
positive integer. Unpaid balance persists.

`crew.injury_compensation` equals the negative total remaining injury claims;
`company.debt_obligation` equals the negative total remaining debts. Any
remaining matured mandatory obligation blocks `mandatory_reserve`,
`fund_distributable`, `division`, and settlement division. A fixture that cannot
pay it records the partial payment and explicit no-op/absence of later funding;
it cannot silently bypass priority.

## 9. Immutable Article terms

At the prize-secure/open-account boundary, each relevant fixture locks one
snapshot containing exactly:

- opaque `snapshot_id`;
- opaque `source_article_id`;
- `reserve_rule`, either nonnegative fixed amount or percentage-basis-points
  floor in `0..10000`;
- ordered claimant table of stable claimant ID, destination account, and
  nonnegative integer share units;
- `vote_override`, either a complete authored value or JSON null.

Every transaction/reference that uses Article terms repeats the complete object
and must be structurally equal to the fixture snapshot. Snapshot and source IDs
are opaque; their spelling carries no rule meaning. Later Article adoption,
conflict, replacement, or amendment semantics are outside Week 2 and cannot
retroactively change an open account.

## 10. Reserve and division arithmetic

Mandatory reserve occurs only after fees, matured debts, and injury compensation.
Funding the distributable pool occurs only after the required reserve.

A fixed reserve requires exactly `amount`. A `percentage_floor` reserve uses
`floor(company.cash immediately before the mandatory-reserve boundary ×
basis_points / 10000)`. Safe quotient/remainder arithmetic preserves signed-64
checks. A reserve transaction repeats the exact Article snapshot and posts an
equal decrease from company cash and increase to common reserve. Underfunding
may remain auditable only while no distributable pool is funded or settled; any
omitted or cumulatively mismatched mandatory reserve rejects
`fund_distributable`, `divide_shares`, and `close_settlement`, including a
fixture that never performs division.

For a division, the exact snapshot claimant table determines:

```text
total_share_units = sum(claimant.share_units)
unit_value        = distributable_pool // total_share_units
claimant.amount   = unit_value * claimant.share_units
remainder         = distributable_pool - sum(claimant.amount)
```

All arithmetic is signed-64 checked. `total_share_units == 0` rejects division.
The fixture's division audit must exactly repeat pool, total units, unit value,
the ordered complete claimant allocation table, and remainder.

The journal also matches that audit: distributable-pool decrease equals the
full pool; each destination account's aggregate increase equals the sum of its
claimant allocations; and common-reserve increase equals the remainder. No
recipient posting can substitute for another merely while preserving balance.
The audit's `distributable_pool` is exactly the complete live
`company.distributable_pool` balance immediately before division; a fixture
cannot author a smaller pool and leave value in flight.

Remainder first passes through transient `company.rounding_remainder` and then
closes at zero into `company.common_reserve`. `company.distributable_pool` also
closes at zero. For a nonzero remainder the same division journal contains an
explicit positive rounding posting of the remainder and an explicit negative
rounding posting of the same amount; net-zero clearing alone is insufficient.
Equality, rather than approximate totals, is required.

A completed division emits exactly one visible, occurrence-specific
`CompanyDivisionCompleted` fact referenced by the transaction. Its payload
contains division inputs, Article snapshot ID, the complete ordered claimant
table, unit value, remainder, and the actual Captain's Share delta. The fact is
an output/audit occurrence, never an alternative arithmetic source.

## 11. Normalized aftermath boundary and facts

Economy accepts only normalized `PrizeSecured`, `InventoryTransferred`, and
`CompanyDebtChanged` records. Each record contains stable record ID, source
system, source event ID, and occurrence-specific fact instance ID. Stable combat
ordered events may provide their provenance.

Economy never reads a combat projection union and never infers money from Hull,
Prize Integrity, damage, surrender state, or prose. A combat fact says what
happened; authored asset lots, obligations, and quotes say what integer value
enters the ledger.

Fixture facts contain unique `fact_instance_id`, semantic `fact_id`,
`source_transaction_id`, player `visible` boolean, and typed `payload`. Semantic
fact IDs may recur; occurrence IDs may not. A transaction's reason and emitted
fact references always resolve by occurrence ID. Fact occurrence identity is
stable across economy-to-politics integration.

## 12. Deterministic validation and diagnostics

Validation is a pure replay from a copied opening state. It performs, in order:

1. JSON type, integer bound, closed-key, version, vocabulary, and stable-ID
   checks;
2. opening account/lot/obligation/clearing/capacity invariants;
3. transaction uniqueness, stage order, legal matrix, currency, and exact
   posting balance;
4. prospective account and lifecycle mutations;
5. quote, Article, obligation-priority, division, and Captain isolation checks;
6. prospective normal-balance, backing, clearing, and capacity invariants;
7. exact recomputed closing-state, clearing-zero, fact, and loss checks.

Diagnostics are stable-code strings with deterministic fixture and transaction
context and are returned sorted. Capacity rejection uses
`CAPACITY_EXCEEDED`. The verifier CLI discovers
`prototypes/economy/ledger-rules.json` and all
`prototypes/economy/fixtures/*.json` relative to repository root, prints exactly
one summary line to standard output, sorted diagnostics to standard error, and
returns zero only when every discovered Week 2 artifact passes. Missing politics
fixture directories are valid during Task 1 and count as zero artifacts.

## 13. Week 3 Article projection adapter

The [Articles contract](articles-contract.md) owns the canonical Article-set
snapshot and typed-hook compilation. Its pure economy adapter compiles an
explicit prize-secure/open-account context into the existing Week 2 snapshot;
it does not enlarge or reinterpret that contract. The returned object still has
exactly these five keys, in this order:

1. `snapshot_id`
2. `source_article_id`
3. `reserve_rule`
4. `claimants`
5. `vote_override`

Both legacy identity fields are distinct authored opaque IDs. The adapter maps
the exact ordered context roster through the active role-unit table; it never
infers a claimant, role, destination, or ID. `vote_override` is JSON null in
Week 3. The boundary explicitly binds its occurrence, ledger account, captured
Watch, Article snapshot, and Article-set revision. The complete five-key result
locks with the account through division, so a later amendment can affect a new
account but cannot retroactively change an open one. Before division, the
adapter recomputes the result from the lease's exact snapshot/context and
requires the open-account registry binding; any lease or context mutation
rejects without division or registry change. Week 2 rules, fixtures, stage
order, conservation, obligation priority, and snapshot validation remain
unchanged.
