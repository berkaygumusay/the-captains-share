# Deterministic Naval Combat Rulebook

**Status:** M0 paper-prototype and later-kernel authority
**Rule classes:** Product rules `[P]` and tunable defaults `[T]`

This rulebook is sufficient to execute a combat without inventing a rule. It
defines the shared semantics that later card, enemy, and fixture definitions
must use; it does not define their content. Numeric defaults are duplicated in
[`combat-defaults.json`](../../prototypes/combat/combat-defaults.json).

> **Where the current numbers live (added 2026-12-26).** The rules below stay frozen. Cards, enemies, system conditions and the short chase live in `prototypes/foundation/combat/`, explained in `docs/foundation/03-savas.md`. Where a `[T]` value, a name or an added rule differs, the foundation layer wins; a `[P]` rule changes only where the decision log names it. The project owner decided three such changes on 2026-12-27: DEC-COMBAT-038 (a boarding costs own Crew, prevention does not reduce it, boarding cards are closed at Crew 24 or less), DEC-COMBAT-039 (Over the Rail asks for enemy Crew instead of Position and Rigging) and DEC-COMBAT-041 (selection type `plan`). There the foundation layer wins. The owner also kept the Merchant Snow's new `[T]` behaviour (DEC-COMBAT-040): her pursuit line in section 11 (Escape 4 from turn 7, the six-turn capture) describes the frozen M0 example, not the game. DEC-COMBAT-043 and DEC-COMBAT-044 are proposals that still wait for the owner. File owners are listed in `docs/foundation/00-omurga.md`, section 2.
>
> **Two rules the foundation layer adds (added 2026-12-26).** *Section 3.1, step 2:* the Crew maximum of a battle is the Crew aboard at setup, which is `ship.crew` minus the hands away on prizes. A card can bring back hands lost in this battle, never add hands (`prize_crew_rule` in `prototypes/foundation/combat/conditions.json`). *Section 11:* a player surrender costs the carried prize, the cargo and company debt 20 by its terms; the aftermath then takes half the Powder. Nothing is applied twice (`surrender_terms` in `prototypes/foundation/economy.json`).
>
> **A planned order can be taken back (added 2026-12-27).** *Section 7.1:* a set `planning_system_order`, `ConcedeBattle` included, may be cleared until `CommitCombatTurn` is accepted, as a queued card may be withdrawn. It is an Accepted planning transition: revision once, one audit entry, no Command, Powder, turn or RNG. A pending enemy offer stays pending. The command is `OfferOrDemandSurrender` with mode `withdraw` (`docs/foundation/07-teknik-temel.md`, TK-04).

## 1. Purpose and authority

Every combat tests at least two of these tensions `[P]`:

1. preserve the flagship versus preserve prize integrity;
2. spend Powder versus risk Crew;
3. attack tempo versus an escape window;
4. follow an officer's method versus create political credit or debt.

Combat emits ordered, visible facts for battle aftermath, the company ledger,
and crew politics. Damage, expenditure, casualties, prize changes, officer
credit, concessions, and the terminal combat outcome persist. A combat-only
reward or result may not bypass the shared facts and resources required by the
[Product Contract](../product/product-contract.md).

The accepted authorities are `DEC-COMBAT-001` (deterministic damage),
`DEC-COMBAT-002` (atomic committed queue), `DEC-COMBAT-003` (non-loss escape
and surrender), and the refinements `DEC-COMBAT-004` through
`DEC-COMBAT-017` (including command, offer lifecycle, and enemy authoring refinements).
`DEC-PRODUCT-002` remains the authority for exactly two run losses.

## 2. Normative words and integer rules

- **must** is required; **may** is optional only when an authored definition
  explicitly grants it.
- **source** is the card, intent, condition, environment rule, or system rule
  producing an effect.
- **stable ID** is a namespaced, ordinal string compared by ascending Unicode
  code-point order. Locale, display name, and map iteration never order rules.
- **actual delta** is `new value - old value` after a clamp. Every event reports
  the actual delta, even when it is zero.
- All gameplay values, costs, priorities, and deltas are base-10 integers. No
  floating-point value is legal in combat state or combat definitions.
- Adding a delta means `new = clamp(old + delta)`. Damage definitions use a
  positive magnitude and apply its negative delta to the named target.
- A negative cost, negative damage magnitude, implicit percentage, accuracy
  roll, miss roll, or unrecorded rounding rule is invalid content `[P]`.

## 3. Canonical combat state

One battle state contains all of the following; a paper session records the
same fields.

| Group | Required fields and bounds |
|---|---|
| Identity | combat stable ID, schema version, combat RNG state |
| Clock | `turn`, starting at 1; current step `1..13`; next event sequence |
| Player ship | Hull `0..max`, Rigging `0..max`, Crew `0..max`, Readiness `0..10`, Powder `0..max`, Command `0..3` |
| Enemy ship | Hull `0..max`, Rigging `0..max`, Crew `0..max`, Resolve `0..max` |
| Geometry | one shared `range`; one player-relative `position` |
| Plans | revealed enemy intent; ordered card queue; optional `planning_system_order`; optional committed system-resolution record; paid-cost record |
| Cards | inventory manifest and the five zones `deck`, `hand`, `queue`, `discard`, `exhaust` |
| Ongoing state | condition instances, environment rules, prevention pools, and retained-card markers |
| Exit state | player and enemy escape progress; optional `PendingSurrenderOffer`; optional accepted-surrender record; boarding/control state |
| Value | prize integrity `0..initial_prize_integrity` |
| Concession ledger | carried prize/cargo/equipment and company debt snapshot used by exact surrender transfers |
| Latches | `player_sunk`, `enemy_sunk`, and accepted terminal outcome |
| Audit | ordered events and emitted aftermath/political facts |

`max` values are captured at combat setup. Ordinary healing or repair cannot
exceed them; only an explicit max-changing effect changes a maximum. Hull,
Rigging, Crew, Readiness, Powder, Resolve, escape progress, and prize integrity
cannot be negative. Command cannot exceed the per-turn refresh value.

The M0 player defaults `[T]` are Hull 30, Rigging 18, Crew 48, Readiness 10,
Powder 12, and Command refresh 3. The starter deck is 13 cards; hand size is 5;
a healthy end-run deck is 18–22 cards; and 26 is the hard deck ceiling `[T]`.
An ordinary combat targets 6–9 turns `[T]`.

### 3.1 Setup

Combat setup must, in order:

1. bind the player ship, one enemy profile, environment, and combat RNG stream;
2. copy current persistent Hull, Rigging, Crew, Readiness, and Powder into the
   combat state and capture each maximum;
3. set enemy stats and initial prize integrity from the enemy profile;
4. set the authored starting range and position, or use `chase` and `0` when no
   override exists;
5. set both escape tracks to 0 and Command to 0; clear the card queue,
   `planning_system_order`, committed system-resolution record,
   `PendingSurrenderOffer`, and accepted-surrender record; set all latches false;
6. instantiate every card with a unique instance ID, put all instances in the
   deck zone, and deterministically shuffle with the combat RNG;
7. filter enemy intents by static requirements, then select the first intent
   under the profile's authored deterministic rule in section 6.2;
8. begin turn 1 at step 1.

A fixture `draw_order` replaces only setup/reshuffle ordering: instantiate the
deck in the prescribed next-draw order and consume no combat RNG for that
ordering. A fixture `rng_state` follows normal setup shuffle. Supplying both or
neither is invalid fixture input.

If the assembled inventory exceeds 26 instances, setup is invalid; it does not
silently remove cards. Temporary damage or fatigue cards count toward the
ceiling. There is no implicit or authored exception to the hard ceiling.

## 4. Range and position

Range is exactly one of `chase`, `gun`, or `alongside`, ordered from farthest to
closest. Only an explicit effect can change it. A requested change advances or
retreats one band per unit, stops at the endpoint, and reports the band actually
reached. An effect that names a destination goes directly there.

- `chase`: sail handling, pursuit, escape, and preparation.
- `gun`: broadside, chain, maneuver, bracing, and repairs.
- `alongside`: boarding, close fire, surrender, and disengagement.

These descriptions do not grant legality. A source's exact `legal_ranges`
does. If range changes after commit and before that source resolves, range is a
dynamic requirement and the source uses its fallback.

Position is one shared player-relative advantage integer from `-3` through
`+3` `[T]`, serialized in `combat-defaults.json`. Negative favors the enemy,
positive favors the player, and `0` is
neutral. `-3` means the enemy controls the escape line; `+3` means the player
controls the escape and boarding line. Add and clamp every position delta;
report the actual delta. An enemy effect written from its own perspective must
be converted to player-relative sign before application.

Position never creates an accuracy or miss roll and has no unstated modifier.
It affects range, escape, initiative, raking, or boarding only when an exact
requirement or effect says so. This replaces the earlier flow-spec suggestion
that position controls accuracy with the accepted deterministic-damage rule.

## 5. Card zones and conservation

Every card instance has exactly one instance ID and occupies exactly one zone:
`deck`, `hand`, `queue`, `discard`, or `exhaust` `[P]`. At every stable boundary:

```text
inventory instances = deck + hand + queue + discard + exhaust
intersection of every pair of zones = empty
```

Definitions with `copies` create distinct instances; a definition is not an
instance. Zone order is significant for deck, hand, and queue and is recorded
explicitly. Discard and exhaust are canonically serialized by the order cards
entered them.

- Drawing removes the top deck instance and appends it to the hand.
- Queueing removes a hand instance and inserts it at the chosen queue index.
- Withdrawing before commit removes a queue instance and returns it to its
  original hand index; subsequent hand insertions shift right.
- Reordering changes queue indices only.
- When a committed card finishes its one resolution, it moves immediately from
  queue to discard, or to exhaust if its definition says `exhaust`.
- A failed requirement does not strand a card: its fallback resolves, then the
  same discard/exhaust rule applies.
- When `player_sunk` suppresses a committed card, move that instance from queue
  to its declared discard/exhaust destination without effects, fallback, or
  refund. Repeat at its normal phase so the queue is empty after step 9.
- At step 13, every unretained hand instance moves to discard in current hand
  order. A retained instance remains in hand and its retain marker expires.

Whenever a draw is required and the deck is empty, move the entire discard to
the deck, shuffle it once with the combat RNG, then continue drawing. Never
shuffle if the deck is nonempty. Queue, hand, and exhaust never join a
reshuffle. If deck plus discard cannot fill the hand, draw all available cards;
an undersized hand is legal and does not create substitutes.

Any effect moving a card must name the instance, source zone, destination zone,
and destination ordering rule. If those facts are not exact, the definition is
invalid.

## 6. Content interfaces reserved for Tasks 6–8

This rulebook reserves shapes, not card, enemy, or fixture content.

### 6.1 Card interface

A card definition must provide a stable definition ID, display name, nonnegative
Command and Powder costs, exactly one timing (`movement`, `fire_command`, or
`boarding_damage_control`), exact legal ranges, static requirements, dynamic
requirements, an ordered effect list, an ordered post-commit fallback list,
discard or exhaust destination, and tags. Each effect names targets, integer
values, timing, and any condition duration. An empty fallback is an explicit
no-op; absence of the fallback field is invalid.

Static requirements depend only on visible state at planning and commit, such
as card ownership or an already revealed target. Dynamic requirements may
change during the committed queue, such as current range, source Crew, or
target survival. Definitions must classify each requirement; the resolver does
not guess.

Every player card also has the system requirement `player_sunk == false`; every
enemy intent has `enemy_sunk == false`. These requirements need not be repeated
in content. A failed system requirement suppresses the source entirely and
does not invoke an authored fallback. Fallbacks cover committed, still-active
sources whose authored content requirements later fail.

At every phase scan, if `player_sunk` is true, do not resolve a remaining card
or its fallback. Move it from queue to its declared normal discard/exhaust
destination and emit `CombatCardSuppressedBySinking` with its instance ID and
destination. Paid costs remain paid.

Every such suppression moves the card without effects, fallback, or refund.

#### 6.1.1 Starter-deck JSON vocabulary

M0 starter-deck content uses this exact prototype shape. The root contains integer
`schema_version` and ordered `cards`. Each card contains `id`, `name`, positive
integer `copies`, nonnegative integer `command_cost` and `powder_cost`, one
`timing`, ordered `legal_ranges`, ordered `requirements`, ordered `effects`,
ordered `post_commit_fallback`, `destination`, and ordered `tags`. Requirement
objects use one of two closed shapes. A scalar requirement contains exactly
`class` (`static` or `dynamic`), `state`, `operator`, and typed `value`; its
operators are `equals`, `less_than`, `greater_than`, or
`greater_than_or_equal`. The integer-ratio requirement contains exactly
`class`, `state`, `operator: scaled_less_than_or_equal_state`, positive integer
`state_multiplier`, `value_state`, and positive integer
`value_state_multiplier`. It compares
`state * state_multiplier <= value_state * value_state_multiplier` using
integers only. `enemy.rigging_max` is the setup-captured maximum and is a legal
`value_state`; it cannot change during combat. Empty requirement and fallback
arrays are explicit. Card destinations are exactly `discard` or `exhaust`.

For M0, the scaled shape is closed further: `state` must be
`enemy.rigging`, `state_multiplier` must be integer `2`, `value_state` must be
`enemy.rigging_max`, and `value_state_multiplier` must be integer `1`.
`enemy.rigging` is a nonnegative current integer and `enemy.rigging_max` is the
positive integer captured at setup. Unknown keys, any other path or multiplier,
or a non-integer operand invalidates the card definition. If a mutable scalar
or scaled requirement appears with `class: static`, the same requirement must
also appear with `class: dynamic`, with every other key and typed value exact.

The player-card scalar requirement vocabulary is closed to this table. These
are the only legal `state` paths, value types, and operators:

| Scalar `state` | Exact `value` type | Legal operators |
|---|---|---|
| `combat.range` | enum `chase`, `gun`, or `alongside` | `equals` |
| `combat.position` | integer from -3 through +3 | `equals`, `less_than`, `greater_than`, `greater_than_or_equal` |
| `enemy.hull` | integer from 0 through setup-captured `enemy.hull_max` | `equals`, `less_than`, `greater_than`, `greater_than_or_equal` |
| `enemy.sunk` | boolean | `equals` |
| `enemy.control.controller` | enum `player`, `enemy`, or `none` | `equals` |
| `enemy.control.status` | enum `free`, `submitted`, or `captured` | `equals` |

The compiler rejects an unknown scalar path, an operator not listed for that
path, a value of the wrong JSON type, or an out-of-domain integer/enum. In
particular, `enemy.rigging` is not a scalar requirement path in M0: it is legal
only as the left operand of the closed scaled comparison above, and
`enemy.rigging_max` is legal only as that comparison's `value_state`.

The starter deck uses these effect opcodes; no text is parsed as an effect:

| `op` | Required fields | Exact resolution |
|---|---|---|
| `add` | `target`, integer `value`, `timing` | Add and clamp the named bounded state field. |
| `conditional_add` | `target`, one typed `predicate`, integer `when_true`, integer `when_false`, `timing` | Read the predicate at its declared snapshot, then add and clamp exactly one branch value. |
| `damage` | `target`, nonnegative integer `value`, `timing` | Apply the value as deterministic damage to the named stat under section 9. |
| `create_prevention_pool` | `kind`, ordered `targets`, positive integer `value`, integer `priority`, `duration`, `consumption`, `timing` | Create one shared pool with the declared priority, duration, and consumption rule. |
| `emit_fact` | `fact_id`, `actor`, `subject`, integer `severity`, `interpretation`, `timing` | Emit that typed political fact; tags never imply it. |
| `capture_ship` | `ship`, `controller`, `status`, `disposition`, one typed `fact`, `timing` | Validate the whole payload, then atomically set control, set disposition, and emit the fact; partial mutation is forbidden. M0 permits only enemy/player/captured/prize. |
| `change_range` | `direction`, positive integer `steps`, boolean `forced`, `timing` | Move through the closed range order by the requested steps, clamp at the endpoint, and report start, request, actual steps, and final range. |

The M0 `capture_ship` object has exactly those seven keys. Their exact values
are `ship: enemy`, `controller: player`, `status: captured`, `disposition:
prize`, and `timing: immediate`. `fact` contains exactly `fact_id`, `actor`,
`subject`, integer `severity`, and `interpretation`; the starter card binds
them to `combat.fact.elias_mercer_boarded_and_seized`,
`prototype.officer.elias_mercer`, `enemy`, `1`, and `officer_credit`.
The compiler validates all keys, enum values, participant bindings, and the
namespaced IDs before play. Any invalid field rejects the definition; runtime
resolution never partially applies this opcode.

Every starter-deck effect uses `timing: immediate`, meaning its exact queue
phase and effect index determine when it resolves. A predicate has exactly
`state`, `operator`, and typed `value`, plus optional `read_at`. Without
`read_at`, it reads current state after every prior effect in the queue. M0
permits `read_at` only as `source_start`, which snapshots the named value after
the card's dynamic gates pass and immediately before its first effect. The
predicate vocabulary is closed to `combat.range equals` with a range enum and
`combat.position less_than` with an integer -3..+3. Unknown keys, paths,
operators, snapshots, or value types invalidate the card.

The M0 player `change_range` object has exactly `op`, `direction`, `steps`,
`forced`, and `timing`, with exact values `change_range`, `closer`, `1`,
`false`, and `immediate`. It moves `chase -> gun -> alongside`; at alongside it
remains alongside and reports actual steps 0. Because it is player-controlled
and `forced: false`, forced-range prevention cannot cancel it. Its start range,
requested and actual movement, final range, and any clamp are visible in the
preview and resolution event.

The only starter-deck prevention-pool kinds are:

- `damage`: one shared pool across the listed damage targets. With
  `consumption: next_eligible_damage`, section 9 consumes it against the first
  eligible incoming damage effect and retains any remainder for later eligible
  damage until expiry.
- `forced_range_change`: the listed target must be `combat.range`. With
  `consumption: next_forced_range_change`, it cancels and consumes one whole
  range-change effect explicitly marked forced by an enemy, condition, or
  environment source. It does not cancel a player card's own range change.

`duration: until_end_of_turn` expires in step 11 after the last eligible
trigger. The destination applies after either the normal effect list or the
fallback list resolves. The `escape` tag marks every starter-deck source that
can add player escape progress. Consequently `AttemptEscape(source_id)` may
queue Hold Course, Trim Sails, or Break Off when that exact instance is in hand
and otherwise legal; it still follows each card's dynamic branch and never
guarantees escape.

`Trim Sails` resolves its ordered effects as one movement card: add Position
1; add player Escape 1 only when its `source_start` range snapshot is `chase`;
then apply the exact player-controlled one-step-closer `change_range`. Thus a
start at chase still earns Escape before moving to gun, a start at gun moves to
alongside without Escape, and a start at alongside clamps there without
Escape. All three effects and both possible final ranges are visible before
commit.

`Fire Round` is the M0 fast/destructive setup card. In exact order it deals
enemy Hull damage 4, deals enemy Rigging damage 4, then reduces Prize integrity
by 2. Its two physical starter copies can satisfy Board and Seize's half-rigging
gate quickly but cost 4 Prize integrity across two shots. `Chain Shot` remains
the prize-preserving line: Rigging damage 4 and Position +1 with no Prize loss,
but the starter deck contains only one physical copy. These tuning values are
`[T]`; neither fire source rolls accuracy.

`Board and Seize` is the sole M0 `capture_ship` source. It costs 2 Command and
0 Powder and is legal only at `alongside`, Position at least +2, enemy Hull
above 0, enemy not sunk, enemy control exactly `(controller=enemy,
status=free)`, and enemy Rigging at or below half its setup maximum. The last
test is serialized as `enemy.rigging * 2 <= enemy.rigging_max`, so odd maxima
have no rounding ambiguity. Every mutable planning requirement is repeated as
an equivalent dynamic requirement; range is also rechecked dynamically. If
any dynamic requirement fails after commit, paid costs remain paid, no control
or disposition changes, no credit fact is emitted, and the exact fallback is
player Readiness -2.

### 6.2 Enemy interface

An enemy profile must provide stable ID, initial/max stats, initial prize
integrity, deterministic surrender policy, deterministic intent-selection rule,
and at least one intent. Every intent provides stable ID, visible telegraph,
main action, target system, static and dynamic requirements, ordered exact
effects, and ordered exact fallback effects. A fallback may be an explicit
no-op. The profile declares whether its intent sequence loops, stops, or uses a
seeded authored variant.

At setup and after a continuing step 13, filter the candidate set to intents
whose static requirements are true. Candidate ordering is owned by the
selection policy. Specifically, `selection_policy.type=cycle` scans authored
array/cursor order and replaces generic stable-ID sorting; all planned Task 7
profiles use `cycle`. Stable-ID sorting applies only to another future accepted
policy or to a fallback candidate set without authored order. The rule stores
one fully bound intent before step 1. If no authored intent is statically legal,
select system `combat.intent.hold_position`: main action `Hold Position`, target
system `none`, no effects, no fallback effects, and no RNG use. Step 10 never
rechecks static requirements; it checks only dynamic requirements.

In short: filter the candidate set to intents whose static requirements are true;
step 10 checks only the selected intent's dynamic requirements.

An intent that demands player surrender must contain a typed `SurrenderTerms`
value. On resolution in step 10 it creates one exact pending enemy offer with
offer ID, terms, and expiry. It cannot directly mark the player surrendered.

#### 6.2.1 Enemy profile JSON root

Task 7 enemy content uses one strict JSON object with exactly these required
root fields:

| Field | Type and contract |
|---|---|
| `schema_version` | Positive integer; Task 7 writes `1`. |
| `id` | Unique namespaced stable ID. |
| `name` | Nonempty display string; never used for ordering. |
| `behavior` | Nonempty `snake_case` authored behavior label; descriptive only and never parsed as a rule. |
| `stats` | Object containing positive integer `hull`, `rigging`, `crew`, and `resolve`, plus nonnegative integer `prize_integrity`. These are both initial and M0 maximum values. |
| `selection_policy` | Object `{ "type": "cycle", "initial_cursor": 0 }`; no other Task 7 selection type is legal. |
| `intents` | Nonempty ordered array of intent definitions. Array order is the authored cycle and intent IDs are unique. |
| `surrender_policy` | The visible deterministic object in section 6.2.6. |

The runtime battle state owns canonical integer `enemy.intent_cursor`,
initialized from `selection_policy.initial_cursor` and constrained to
`0..intents.length-1`. Cursor is state, not mutable content and not derived
from the last display name.

#### 6.2.2 Intent and requirement objects

Every intent contains exactly `id`, `name`, `telegraph`, `target_system`,
ordered `static_requirements`, ordered `dynamic_requirements`, ordered
`effects`, and ordered `fallback_effects`. IDs are unique within the profile;
name and telegraph are nonempty visible strings. `target_system` is exactly one
of `none`, `player.hull`, `player.rigging`, `player.crew`,
`player.readiness`, `player.escape_progress`, `combat.range`,
`combat.position`, `combat.surrender`, or `combat.prize_integrity`. Empty
requirement, effect, or fallback arrays are serialized explicitly.

Enemy requirements reuse the scalar card requirement shape exactly:

```json
{
  "class": "dynamic",
  "state": "combat.range",
  "operator": "equals",
  "value": "gun"
}
```

Range can change during steps 7–9, so a step-10 range predicate is dynamic. A
valid immutable selection-only predicate is:

```json
{
  "class": "static",
  "state": "enemy.profile_id",
  "operator": "equals",
  "value": "prototype.enemy.example"
}
```

`class` must match the containing array. Allowed operators are `equals`,
`not_equals`, `less_than`, `less_than_or_equal`, `greater_than`, and
`greater_than_or_equal`; ordering operators require integer operands. Allowed
state paths are exactly `player.hull`, `player.rigging`, `player.crew`,
`player.readiness`, `player.powder`, `player.command`,
`player.escape_progress`, `player.sunk`, `player.control.controller`,
`player.control.status`, `player.disposition`, `enemy.hull`, `enemy.rigging`,
`enemy.crew`, `enemy.resolve`, `enemy.escape_progress`, `enemy.sunk`,
`enemy.control.controller`, `enemy.control.status`, `enemy.disposition`,
`combat.range`, `combat.position`, `combat.prize_integrity`, and
`combat.pending_surrender_offer`, plus immutable `enemy.profile_id` and
`combat.environment_id`. The pending-offer path compares only with `null` by
`equals` or `not_equals`. Unknown paths or type-mismatched comparisons
invalidate the profile.

Only `enemy.profile_id` and `combat.environment_id` are immutable between
selection and step 10. If any other path appears in `static_requirements`, the
intent must contain an equivalent `dynamic_requirements` object with the same
`state`, `operator`, and typed `value`, differing only in `class`. This keeps
the selection filter useful without assuming a mutable fact remains true.
The selection compiler normalizes and validates this one-for-one duplication;
a missing or non-equivalent dynamic predicate invalidates the profile.

#### 6.2.3 Enemy effect opcodes

Enemy `effects`, `fallback_effects`, policy fallbacks, and offer fallbacks use
only these opcodes. Every array resolves in authored order.

| `op` | Required JSON fields | Exact behavior |
|---|---|---|
| `damage` | `target`, nonnegative integer `value` | Apply deterministic damage under section 9; no hit/accuracy field is legal. |
| `add` | `target`, integer `value` | Add and clamp a canonical integer, reporting requested and actual delta. |
| `change_range` | `direction` (`closer` or `farther`), positive integer `steps`, boolean `forced` | Move exactly `steps` through `chase`, `gun`, `alongside`, clamp at the endpoint, and report start, requested direction/steps, actual steps, and final range. |
| `emit_fact` | `fact_id`, `actor`, `subject`, integer `severity`, `interpretation` | Buffer one typed fact; no tag implies a fact. |
| `set_control` | `ship` (`player` or `enemy`), `controller` (`player`, `enemy`, or `none`), `status` (`free`, `submitted`, or `captured`) | Atomically set and report the exact control tuple. |
| `set_disposition` | `ship` (`player` or `enemy`), `disposition` (`engaged`, `disengaged`, `submitted`, `released`, or `prize`) | Set and report ship disposition; this does not itself select an outcome. |
| `create_surrender_offer` | Fields in section 6.2.4 | Create one immutable pending offer or resolve its exact occupied-slot fallback. |

`add` targets are limited to `player.hull`, `player.rigging`, `player.crew`,
`player.readiness`, `player.escape_progress`, `enemy.hull`, `enemy.rigging`,
`enemy.crew`, `enemy.resolve`, `enemy.escape_progress`, `combat.position`, and
`combat.prize_integrity`. For any Hull, Rigging, or Crew target, `add.value`
must be nonnegative and represents repair/recovery only. Every reduction of
Hull, Rigging, or Crew uses `damage`, including the planned fallback phrase
“player Rigging -2,” which serializes as `damage` targeting `player.rigging`
with `value: 2` and therefore uses prevention semantics. Readiness changes use
`add`. Effects have implicit `timing: immediate` in whichever lifecycle step
invokes their containing array (including step 10 intent resolution and step 11
fallback/policy resolution); a Task 7 JSON effect may not declare a different
timing.

Damage targets are exactly `player.hull`, `player.rigging`, `player.crew`,
`enemy.hull`, `enemy.rigging`, or `enemy.crew`. `set_control` accepts only the
ship/controller/status enum values printed in its table row. `set_disposition`
accepts only the ship/disposition enum values printed in its table row. For
every `emit_fact`, `fact_id` is a namespaced stable ID; `actor` and `subject`
are one of `player`, `enemy`, `crew`, `company`, or a bound namespaced entity
stable ID; and `interpretation` is exactly `officer_credit`, `officer_debt`,
`grievance`, `courage`, `fortune`, `seamanship`, or `fairness`. A namespaced ID
matches `^[a-z0-9_]+(\.[a-z0-9_]+)+$` and must resolve to a participant bound
in this combat.

`create_surrender_offer` is legal only in a normal intent's `effects` array or
as the single create action inside `surrender_policy.resolve_threshold`. It is
forbidden in intent `fallback_effects`, dynamic-requirement failure,
`slot_occupied_fallback`, `rejection_expiry_fallback`, policy
`no_slot_fallback`, and every nested fallback context. Fallback evaluation is
nonrecursive: fallback opcodes cannot contain another effect or fallback array,
cannot schedule an offer, and resolve once in authored order. The compiler
recursively rejects any fallback graph containing `create_surrender_offer`.

#### 6.2.4 `create_surrender_offer`

The opcode serializes exactly:

```json
{
  "op": "create_surrender_offer",
  "offer_id": "prototype.offer.example",
  "proposer": "enemy",
  "recipient": "player",
  "terms": {
    "terms_id": "prototype.terms.example",
    "result": "player_surrender",
    "material_effects": [
      { "op": "add_company_debt", "company": "player", "value": 20 },
      {
        "op": "transfer_all",
        "asset": "carried_prize",
        "from": "player",
        "to": "enemy"
      },
      {
        "op": "set_ship_disposition",
        "ship": "player",
        "disposition": "disengaged"
      },
      {
        "op": "set_ship_disposition",
        "ship": "enemy",
        "disposition": "disengaged"
      }
    ],
    "political_effects": [
      {
        "op": "emit_fact",
        "fact_id": "prototype.fact.example_surrender",
        "actor": "player",
        "subject": "crew",
        "severity": 2,
        "interpretation": "grievance"
      }
    ],
    "postcombat_dispositions": {
      "player_ship": "disengaged",
      "enemy_ship": "disengaged",
      "carried_prize": "forfeited_to_enemy_if_present"
    }
  },
  "expires_after_turns": 1,
  "expires_step": "end_resolution",
  "rejection_expiry_fallback": [],
  "slot_occupied_fallback": []
}
```

`offer_id` is stable and unique within the profile. Task 7 enemy offers require
the exact proposer/recipient values shown. `terms` is the complete typed object
in section 6.2.5. `expires_after_turns` is an integer at least 1 and
`expires_step` is exactly `end_resolution`. At runtime, `created_turn` and
`created_step` are copied from current state; expiry becomes
`created_turn + expires_after_turns` at step 11. Both fallback arrays are
present, immutable, ordered enemy opcode arrays subject to section 6.2.3's
nonrecursive no-offer fallback rule.

If the single offer slot is empty, create `PendingSurrenderOffer` atomically.
If occupied, do not replace or mutate it and resolve
`slot_occupied_fallback`. Rejection or expiry resolves the immutable
`rejection_expiry_fallback` under step 11. Invalid terms resolve the containing
intent's `fallback_effects`; they never create a partial offer.

#### 6.2.5 Serialized `SurrenderTerms`

Enemy JSON serializes the rulebook type as exactly `terms_id`, `result`,
ordered `material_effects`, ordered `political_effects`, and
`postcombat_dispositions`. `result` is `player_surrender` or
`enemy_surrender`. The material arrays use only:

| Material `op` | Required fields and resolution |
|---|---|
| `transfer_all` | `asset` (`carried_prize` or `carried_cargo`), `from` and `to` (`player` or `enemy`); transfer the complete recorded amount/inventory atomically. For nonempty inventory, `from` must be its recorded holder and `to` becomes holder. Empty inventory is an explicit successful no-op with actual transferred count/value 0 and holder remaining `none`; this applies to carried cargo as well as carried prize. |
| `add_company_debt` | `company` (`player`), positive integer `value`; add the exact debt and report actual delta. |
| `set_ship_disposition` | `ship` and `disposition` using the opcode enums above. |
| `set_control` | `ship`, `controller`, and `status` using the opcode enums above. |
| `preserve_prize_integrity` | `ship` (`enemy`); snapshot current exact prize integrity for aftermath and make no implicit increase. |

Each political effect is exactly an `emit_fact` object with `fact_id`, `actor`,
`subject`, integer `severity`, and `interpretation`. The
`postcombat_dispositions` object contains exact `player_ship`, `enemy_ship`, and
`carried_prize` disposition strings consistent with the material effects.
Ship values use the `set_disposition` enum; carried-prize values are exactly
`retained_by_player`, `forfeited_to_enemy`, `transferred_to_player`, `none`,
`preserved_in_place`, or `forfeited_to_enemy_if_present`.
`postcombat_dispositions` is a validation summary only and never mutates state.
Each `player_ship` and `enemy_ship` summary value must have a matching ordered
`set_ship_disposition` material effect for that ship. The carried-prize summary
must satisfy this exact ownership table; `preserve_prize_integrity` never
changes carried-prize ownership and cannot satisfy a transfer row:

| `carried_prize` summary | Required ordered material operation | Precondition before terms |
|---|---|---|
| `retained_by_player` | No `transfer_all` whose `asset` is `carried_prize`; such an operation is forbidden for this summary. | Player is the recorded holder of all carried prize. |
| `forfeited_to_enemy` | Exactly one `transfer_all` with `asset: carried_prize`, `from: player`, `to: enemy`. | Player is the recorded holder of all carried prize. |
| `transferred_to_player` | Exactly one `transfer_all` with `asset: carried_prize`, `from: enemy`, `to: player`. | Enemy is the recorded holder of all carried prize; this is the executable enemy-surrender path. |
| `none` | No `transfer_all` whose `asset` is `carried_prize`; such an operation is forbidden for this summary. | Recorded carried-prize inventory is empty. |
| `preserved_in_place` | No `transfer_all` whose `asset` is `carried_prize`; such an operation is forbidden for this summary. | Holder may be `player`, `enemy`, or `none`; inventory and holder remain exactly unchanged. |
| `forfeited_to_enemy_if_present` | Exactly one `transfer_all` with `asset: carried_prize`, `from: player`, `to: enemy`. | Holder is `player` or `none`. If player holds nonempty prize, final holder is enemy. If holder is none, transfer is an explicit actual-0 no-op and final holder remains none. |

Any extra, reversed, repeated, or precondition-failing carried-prize transfer
invalidates the terms. In step 11, simulate and validate all material effects and the summary,
then atomically mutate from `material_effects` only; a mismatch invalidates the
terms before any mutation. Section 11's nonzero-material and political-fact
validation still applies.

#### 6.2.6 Selection and surrender policy

Cycle selection scans authored `intents` from `enemy.intent_cursor`, wrapping
once, and chooses the first intent whose `static_requirements` all pass. Bind
that exact definition as the fully visible current intent, then set cursor to
`(selected_index + 1) mod intents.length`. Dynamic requirements are not tested
until step 10. If no intent is statically legal, bind system
`combat.intent.hold_position` and leave cursor unchanged; do not invent content
or consume RNG.

`surrender_policy` contains exactly:

- `player_offer_response` and `player_demand_response`, each an ordered `rules`
  array plus `default_response`. A rule has ordered `requirements` and
  `response` (`accept` or `reject`); first matching rule wins. Default response
  is mandatory. Every response requirement has `class: dynamic`. These exact
  rules and response are visible before commit.
- `resolve_threshold`, with boolean `enabled`, nonnegative integer
  `at_or_below`, complete `create_surrender_offer` payload when enabled, and
  ordered `no_slot_fallback`. At step 11 it may create only a future offer and
  never directly accept surrender. When disabled, offer is `null` and fallback
  is an explicit empty array. When enabled, `no_slot_fallback` must equal the
  offer payload's `slot_occupied_fallback`; disagreement invalidates content.

All policy requirements use section 6.2.2's shape and are evaluated in authored
order without RNG. A response accepts or rejects the player's already exact
terms; it cannot rewrite them. The selected intent, response rules relevant to
the current system order, Resolve threshold, offer terms, and every fallback
are exact visible data under section 12.

### 6.3 Fixture interface

A fixture must provide schema version, stable ID, enemy ID, complete initial
overrides, exact initial inventory and exactly one of `draw_order` or
`rng_state`, exact intent order or authored selection input, each committed
player queue, expected
ordered events, expected end state after each turn, and one expected terminal
outcome. A fixture may branch only by declaring each branch as a complete input
and expectation; it may not say that the paper player chooses optimally.

`draw_order` and `rng_state` are mutually exclusive. With `draw_order`, setup
does not shuffle, prescribed instance IDs are consumed in listed order for
every initial draw, later draw, and post-reshuffle draw, and those draws consume
zero combat RNG. If the list names an unavailable instance or is exhausted
before a required draw, fail with `COMBAT_FIXTURE_DRAW_EXHAUSTED`; do not fall
back to RNG. With `rng_state`, setup and reshuffles use the normal combat RNG,
and the fixture records every resulting drawn instance in expected events.

Thus prescribed draws consume zero combat RNG; an ordinary draw removes the
already ordered top card and consumes no RNG.

## 7. Costs, legality, and commit

### 7.1 Planning legality

At step 5, a card is queueable only when:

1. it is in hand and its static requirements are true;
2. its current range is listed in `legal_ranges`;
3. total queued Command cost including it does not exceed current Command;
4. total queued Powder cost including it does not exceed current Powder; and
5. no exclusive-order rule on it conflicts with another queued order.

`PlayCombatCard` and the rulebook-refined operations `WithdrawCombatCard` and
`ReorderCombatQueue` are accepted canonical state transitions: each changes
zones/order, increments revision once, and appends an audit event. Each spends
no Command, Powder, combat turn, or RNG. The transitions are
gameplay-reversible before commit, although prior revision and audit history
remain recorded. A rejected planning command changes neither state, revision,
audit, nor RNG. The UI and paper record show aggregate remaining Command and
Powder as previews, not already-spent resources.

`planning_system_order` is a separate optional record, never a card and never a
card-queue entry. Its kinds are `OfferSurrender`, `DemandSurrender`,
`AcceptSurrender`, and `RejectSurrender`, each with its exact payload. It is
mutually exclusive with a nonempty card queue. Setting one while cards are
queued, or queueing a card while one is set, is rejected without mutation.

Every successful set or legal replacement of `planning_system_order`, including
scheduling `AcceptSurrender` or `RejectSurrender`, is an Accepted canonical
planning transition. It increments revision exactly once and appends an audit
entry containing command ID, system-order ID, complete before value, and
complete after value. It spends no Command, Powder, turn, or RNG. Replacement
is legal only when the replacement passes current offer, payload, expiry, and
card-queue exclusivity validation. An invalid exclusivity or offer command is
Rejected and changes no state, revision, RNG, or audit. Commit always validates
against the latest resulting revision.

Commit revalidates either the complete card queue or the
`planning_system_order` against the latest planning revision. If any instance,
static requirement, range, aggregate cost, exclusive-order rule, system-order
payload, or exclusivity rule is invalid, commit is rejected: state, revision,
zones, RNG, and event sequence do not change. An empty card queue with no
system order is legal.

### 7.2 Authoritative combat command mapping

These are mappings for the authoritative flow commands, not a second public
command vocabulary:

| Flow command | Exact rulebook mapping |
|---|---|
| `PlayCombatCard(instance_id, queue_index)` | Queue that exact legal card instance. |
| `WithdrawCombatCard(instance_id)` | Rulebook refinement: return that uncommitted instance to its recorded hand index. |
| `ReorderCombatQueue(ordered_instance_ids)` | Rulebook refinement: replace only queue order after exact membership validation. |
| `CommitCombatTurn` | Commit either the card queue or the optional `planning_system_order`, never both. |
| `AttemptEscape(source_id)` | Convenience planning command: select that exact currently available `escape`-tag source and perform its normal queue operation. Reject if the ID is absent, not in hand, lacks the tag, or is illegal. It does not guarantee escape; later `CommitCombatTurn`, normal costs/effects/fallbacks, and step 12 decide the result. |
| `OfferOrDemandSurrender(mode, terms, fallback)` | With `mode=offer`, set `planning_system_order=OfferSurrender`; with `mode=demand`, set `planning_system_order=DemandSurrender`. A pending offer makes either mode illegal. With `mode=accept_enemy_offer`, require a live pending offer whose proposer is `enemy` and whose terms result is `enemy_surrender`, then set typed `planning_system_order=AcceptSurrender` for that offer. |
| `ConcedeBattle` | Exclusively requests player surrender. If a live enemy-proposed demand has result `player_surrender`, set `planning_system_order=AcceptSurrender` for it. If no offer is pending, set a voluntary-concession order that binds `combat.terms.player_full_concession` as Offer+Accept atomically at commit. It never accepts an `enemy_surrender` result. |

Explicit rejection uses `OfferOrDemandSurrender(mode=reject_pending,
offer_id, fallback)`, which sets `planning_system_order=RejectSurrender` for the
one matching pending offer. The fallback must equal the immutable fallback in
that offer. No other command or internal synonym is introduced.

Offer validation rejects with stable reason `COMBAT_OFFER_WRONG_PROPOSER` when
the required proposer is not `enemy`, `COMBAT_OFFER_WRONG_RESULT` when the
required result differs, and `COMBAT_OFFER_EXPIRED` when the offer has reached
or passed expiry. These Rejected commands leave state, revision, RNG, and audit
unchanged. `accept_enemy_offer` is not `ConcedeBattle`.

After planning-start expiry cleanup, the ordered audit retains the cleared
offer ID and expiry reason. A later acceptance command naming that ID therefore
returns `COMBAT_OFFER_EXPIRED`; it does not degrade to a generic missing-offer
error.

### 7.3 Atomic payment and locked queue

On accepted commit, subtract the aggregate Command and Powder costs once,
record each card's paid costs, lock queue indices, and increment the enclosing
state revision once `[P]`. Payment follows queue order for audit events, but all
payment is one atomic state transition. No card, effect, or later failure can
spend those costs a second time.

For a system-order commit, validate and copy its payload into the committed
system-resolution record, then clear `planning_system_order` in the same atomic
transition. `AcceptSurrender` also clears the matching pending offer and binds
its terms as accepted. `RejectSurrender` marks the matching offer rejected for
step-11 fallback and clears the pending slot. A voluntary `ConcedeBattle`
without a pending demand binds the default player-concession terms as accepted
in this transition. System-order commit pays zero Command and Powder.

After commit, the player cannot add, withdraw, cancel, replace, or reorder a
card. A dynamic requirement is rechecked immediately before that card's
effects. If true, resolve its normal effects. If false, resolve its declared
fallback instead. In either case, paid costs remain paid unless the normal or
fallback effect explicitly grants an integer refund; a refund is a new clamped
resource delta, not cancellation of the payment.

## 8. Exact 13-step turn

No terminal outcome is selected before step 12. Effects apply when their source
resolves, and sink latches set immediately, but the committed turn reaches its
defined outcome check.

### Step 1 — Reveal enemy intent

Make the already selected intent's stable ID, main action, target system,
all static and dynamic requirements, exact ordered effects, exact ordered
fallback effects, and fully bound authored variant visible. Show the exact
immediate sink risk implied by current state. Reveal means information only; it
does not resolve the intent or advance RNG. Select the next intent only after a
continuing turn completes step 13.

### Step 2 — Resolve start conditions

Resolve condition instances whose timing is `start_turn` by condition priority,
source stable ID, then instance ID. Apply each ordered effect immediately,
decrement its remaining-turn counter after its effects, and remove it at zero.
Environment start effects use the same ordering. Conditions created during
this step do not gain an extra trigger: they trigger now only if their
definition explicitly says `trigger_on_create`; otherwise their first eligible
trigger is later.

### Step 3 — Refresh Command

Set player Command to 3, reporting the actual delta. Unspent Command never
carries between turns. A condition that changes refresh must have resolved in
step 2 and provide the exact replacement or delta; clamp the result to its
declared temporary maximum.

### Step 4 — Draw to five

Draw until the hand contains 5 instances or deck plus discard is empty. Apply
the exact reshuffle rule in section 5. Drawing to five is not drawing five.
Retained cards already in hand count toward five. Draw triggers resolve after
the drawing instance enters hand, in draw order.

### Step 5 — Plan the queue

First inspect `PendingSurrenderOffer`. If its expiry is already before this
planning boundary, atomically apply its exact expiry/rejection fallback, emit
actual deltas, clear it, and only then accept a planning action. This is the
load/recovery guard for an offer whose normal expiry processing at step 11 was
interrupted.

Queue, withdraw, and reorder cards under section 7. Show all legal options and
why an option is illegal. The following zero-cost system orders are always
reachable while the player is afloat through the authoritative mappings in
section 7.2; they occupy `planning_system_order`, not the card queue:

- `DemandSurrender(terms, rejection_fallback)` offers exact enemy-surrender
  terms and an exact fallback applied if the enemy rejects them;
- `OfferSurrender(terms, rejection_fallback)` voluntarily offers exact
  player-surrender terms and an exact fallback applied if the enemy rejects;
- `AcceptSurrender(offer_id)` accepts the exact pending terms. It is scheduled
  by `accept_enemy_offer` only for enemy surrender, or by `ConcedeBattle` only
  for player surrender.

Each `terms` value is the typed `SurrenderTerms` structure in section 11. The
enemy profile's visible deterministic surrender policy evaluates player offers
and demands at step 10. An enemy demand intent creates its pending offer only
when that intent resolves at step 10. While one offer is pending, cards remain
legal and committing a card turn leaves it pending, but a new offer or demand
is rejected until the player accepts, explicitly rejects, or reaches expiry.
Acceptance or explicit rejection clears the pending slot at commit. Expiry
clears it in step 11 after applying its exact fallback.

### Step 6 — Commit atomically

Revalidate, pay, bind, consume, and lock under section 7.3.
`AcceptSurrender` binds the pending enemy offer's immutable terms to the
accepted-surrender record at commit. `DemandSurrender` or `OfferSurrender`
binds its exact terms and rejection fallback for the enemy response at step 10.
The commit clears `planning_system_order`. System orders have no card instance,
card-queue membership, or card-zone transition. Acceptance is not terminal
until terms apply in step 11 and the outcome is selected in step 12.

### Step 7 — Resolve movement

Scan only the locked card queue by ascending queue index. Resolve each card whose timing
is `movement`; skip other timings without moving their queue indices. Apply
effects immediately, then move the resolved instance to discard or exhaust.
For Trim Sails, snapshot its source-start range before effect 1, then resolve
Position +1, the snapshot-based chase Escape branch, and the one-step closer
range change in that exact order.

### Step 8 — Resolve fire and command

Scan only the remaining locked card queue by ascending original queue index. Resolve each
`fire_command` card exactly as in step 7. Deterministic damage always applies
its actual amount after prevention and clamps; there is no hit check.
Fire Round resolves enemy Hull damage 4, enemy Rigging damage 4, then Prize
integrity -2. Chain Shot resolves enemy Rigging damage 4, then Position +1.

### Step 9 — Resolve boarding and damage control

Scan only the remaining locked card queue by ascending original queue index. Resolve each
`boarding_damage_control` card exactly as in step 7. Boarding success or
failure must be an exact requirement/effect result. Failure may change state or
control and may force concession or disengagement, but never creates a run
loss. After this scan, a nonempty queue is invalid content because every card
must have exactly one recognized timing.

For `Board and Seize`, recheck its full dynamic requirement set immediately
before resolution. On success, its one `capture_ship` opcode atomically changes
enemy control to `(controller=player, status=captured)`, changes enemy
disposition to `prize`, and emits
`combat.fact.elias_mercer_boarded_and_seized` with Elias Mercer as actor, enemy
as subject, severity 1, and interpretation `officer_credit`. On failure, apply
only player Readiness -2. In both branches the 2 Command remains spent and the
card proceeds to discard. The successful control state is visible immediately,
but no outcome is selected until step 12.

### Step 10 — Resolve enemy action or fallback

Recheck the revealed intent's dynamic requirements against current state. If
all are true, resolve its ordered effects; otherwise resolve its declared
ordered fallback effects. The intent resolves at most once. Enemy damage is as
deterministic as player damage. A sunk source may not initiate new effects
and does not invoke a fallback. An effect recorded as `independent` before the
sink remains an environment or condition source and resolves at its recorded
timing, not as part of the sunk ship's intent.

Before the intent, resolve a committed player surrender offer or demand against
the enemy profile's visible policy. Acceptance binds the offered terms and
sets accepted-surrender side to `player` for `OfferSurrender` or `enemy` for
`DemandSurrender`, then suppresses the enemy intent. Rejection records the
exact rejection fallback for step 11, then the
selected enemy intent resolves normally. If the player committed
`AcceptSurrender`, the enemy intent is suppressed because player surrender is
already accepted. A resolved enemy demand effect creates its pending offer for
a later planning step; it does not receive a same-step player response.

An enemy demand's `create_surrender_offer` creates `PendingSurrenderOffer` only
when the slot is empty. When occupied, the opcode leaves the existing offer
unchanged and resolves its exact `slot_occupied_fallback`; the resolver does not
invent a requirement failure. A demand created on turn N at step 10 must expire
no earlier than turn N+1 step 11, so turn N+1 step 5 is always an actionable
planning opportunity.

### Step 11 — Apply and finalize damage, conditions, facts, and prize

Step 11 is exactly this ordered sequence:

1. **Accepted terms.** If an accepted-surrender record exists, validate every
   material target, political fact, and validation-only
   `postcombat_dispositions` summary in its already bound `SurrenderTerms`.
   Simulate ordered `material_effects`, require each summary value to match that
   simulation, compute all clamped material results from one pre-terms state,
   then mutate from `material_effects` only and apply them atomically in target
   stable-ID order. Buffer typed political facts in listed order. If validation fails, apply nothing and raise
   `COMBAT_INVALID_SURRENDER_TERMS`. Mark terms application complete.
2. **Other end-resolution triggers.** Resolve every other `end_resolution`
   trigger using section 10 ordering. Expire `until_end_of_turn` prevention and
   conditions after their last eligible trigger.
3. **Resolve-threshold surrender policy.** Evaluate the enemy's visible exact
   Resolve-threshold policy if neither sink latch nor accepted-surrender record
   is set. It may only create a future
   `PendingSurrenderOffer` in an empty slot, with exact terms, fallback, and an
   expiry no earlier than the following turn's step 11. It never directly
   accepts surrender or changes the current turn's outcome. If the slot is
   occupied, use the policy's exact declared no-slot fallback.
4. **Offer rejection or expiry.** If the committed system-resolution record
   contains a rejected player offer/demand or explicit rejection of a pending
   offer, atomically apply its exact immutable fallback. If the remaining
   `PendingSurrenderOffer` exact `(turn, step)` expiry is now reached, atomically
   apply its immutable expiry fallback and clear it. Clear every consumed
   system-resolution record after application. A nonexpired unhandled pending
   offer remains.
5. **Normalize and report.** Clamp every bounded value, assert card
   conservation and the single-offer invariant, clear any other consumed
   system-resolution record, report every actual delta, and
   emit all buffered events and material/political facts in deterministic order
   for damage, casualties, expenditure, repairs, escape, surrender, control,
   officer method, prize changes, offer creation, rejection, and expiry. Do not
   infer a political fact from a tag alone: the effect names the fact and
   officer stable ID.

When Hull first reaches 0 during any step, set that ship's sunk latch
immediately. A latch is irreversible for this combat; later repair cannot clear
it. Step 12 may select a surrender outcome only when the accepted terms record
is marked application-complete.

### Step 12 — Select exactly one outcome

Evaluate the first true predicate in this fixed order and ignore all later
predicates:

1. `sunk_in_combat`: player `player_sunk` latch is true. This ends the run.
2. `enemy_sunk`: enemy `enemy_sunk` latch is true. Limited salvage may exist;
   the intact ship is not a prize.
3. `player_surrender`: player surrender is accepted and its terms-application
   record is complete.
4. `enemy_surrender`: enemy surrender is accepted and its terms-application
   record is complete.
5. `capture`: player control of the enemy is `captured` from a resolved exact
   boarding/control effect; M0 reaches this through `Board and Seize` in step 9.
6. `player_escape`: player escape progress is at least 4.
7. `enemy_escape`: enemy escape progress is at least 4.
8. `continue`: no terminal predicate is true.

This expands the brief's word `sunk` into its two executable predicates while
preserving player loss priority. Simultaneous player and enemy sinking is
`sunk_in_combat`; simultaneous player and enemy escape is `player_escape`.
Accepted surrender precedes capture and escape. Only `sunk_in_combat` is a
combat loss `[P]`; `deposed_by_vote` can occur only through completed crew
politics outside this combat resolver.

Enemy surrender and capture can create a prize; enemy sinking creates only the
authored limited-salvage path. Player escape, player surrender, enemy escape,
and boarding failure continue the run with every applied cost and consequence.

### Step 13 — Discard, retain, or close

For `continue`, discard all unretained hand cards under section 5, clear paid
cost records and expired per-turn state, increment turn, select the next intent
by the enemy profile, and return to step 1. For any terminal outcome, perform
the same hand cleanup for conservation, record the accepted outcome, and close
combat without selecting another intent. Aftermath receives the final state and
ordered facts.

## 9. Damage, prevention, repair, and value

Damage names exactly one target stat and a nonnegative magnitude. Resolve
applicable prevention pools before subtraction. Pools are consumed by priority,
source stable ID, then instance ID; each prevents `min(remaining pool,
remaining damage)`. Damage cannot become negative. Emit prevented and applied
amounts separately.

Hull, Rigging, and Crew damage are independent; no damage spills into another
stat without an explicit ordered effect. Repair is a positive delta and cannot
undo a sink latch. Zero Rigging, zero Crew, or zero Readiness has no unstated
terminal effect; content may test those visible values as requirements.

Prize integrity starts at the enemy profile's initial value. Every effect that
harms or preserves it names an integer delta; clamp it to its initial maximum.
Final sale value may remain estimated during combat, but prize integrity and
every integrity change are exact and visible. Powder is spent only by declared
costs or exact effects; it never refills implicitly.

## 10. Conditions, effects, and deterministic ordering

An effect list resolves from index 0 upward. Apply and emit each effect before
evaluating the next; later effects observe earlier results. An atomic
multi-target effect instead declares one shared effect index: compute all
clamped results from the pre-effect state, then apply them in target stable-ID
order. Definitions must choose one form.

When two sources are eligible at the same timing and neither is already ordered
by the turn or queue, use:

1. lower explicit integer priority first;
2. ascending source stable ID;
3. ascending source instance ID;
4. ascending effect index.

Queue order is stronger than this tie-breaker. Outcome priority is stronger
than every source priority. Event sequence numbers are assigned after final
ordering and increase by one; equal sequence numbers are invalid.

Seeded combat RNG may only shuffle at setup, reshuffle discard into deck, or
select an authored enemy-intent variant from the statically legal stable-sorted
candidate set `[P]`. Record stream state before and after each use. An ordinary
draw removes the already ordered top card and consumes no RNG. RNG never
chooses whether damage hits, breaks a deterministic tie, supplies a missing
fallback, selects surrender terms, or selects an outcome.

## 11. Escape, surrender, capture, and conservation of consequences

Player and enemy escape use separate nonnegative progress tracks. Only exact
effects change them. Progress does not decay, convert between sides, or receive
a position bonus unless an exact effect says so. Four progress succeeds at
step 12 `[T]`; excess is clamped to 4 for this prototype.

There is exactly one offer slot: optional `PendingSurrenderOffer`. The record
contains stable `offer_id`, proposer, recipient, immutable typed terms,
`created_turn`, `created_step`, exact `expires_turn`, exact `expires_step`, and
one exact ordered rejection/expiry fallback. No list, second pending field, or
pending-state enum exists. Accepted surrender uses a separate optional record
containing side, bound terms, and `terms_application_complete`; it is not a
pending offer.

At planning start, the recovery guard applies and clears an already-expired
record before accepting commands. Otherwise a pending record coexists with a
card plan and survives a committed card turn until its exact expiry. It blocks
only a new offer/demand. Acceptance or explicit rejection must name its
`offer_id`, clears the slot at commit, and binds respectively the accepted terms
or immutable fallback into the committed system-resolution record. Normal
expiry applies the same fallback atomically in step 11 and clears the slot.

`SurrenderTerms` contains:

1. `terms_id` and resulting outcome (`enemy_surrender` or `player_surrender`);
2. a nonempty ordered `material_effects` list of typed integer deltas or exact
   transfers targeting cargo, equipment, Powder, Crew, company debt, prize
   integrity, or control;
3. a nonempty ordered `political_effects` list of typed fact IDs with actor,
   subject, integer severity, and named downstream interpretation; and
4. the exact post-combat disposition of both ships and carried prize.

At least one material effect must have a nonzero actual result in the state in
which terms are accepted, and at least one political fact must be emitted.
Terms that cannot satisfy both requirements are illegal and cannot be offered
or accepted. Consequently, no surrender can be consequence-free.

Two system term templates make both voluntary commands reachable without card
or enemy content:

- `combat.terms.player_full_concession`: transfer all carried prize and cargo
  to the enemy, add company debt 20, set both ships to disengaged, and emit
  `combat.fact.player_surrendered` with player as actor, crew as subject,
  severity 2, and interpretation `grievance`; its carried-prize summary is
  `forfeited_to_enemy_if_present`, so it is legal for empty or player-held
  combat-entry prize inventory;
- `combat.terms.enemy_submit`: set enemy control to `submitted`, preserve its
  current prize integrity for aftermath, set both ships to disengaged, and emit
  `combat.fact.enemy_surrendered` with player as actor, crew as subject,
  severity 1, and interpretation `officer_credit`; its carried-prize summary is
  `preserved_in_place`, so existing carried-prize ownership is unchanged.

Both use an explicit empty rejection fallback unless an authored modifier
replaces it before commit. `OfferSurrender` defaults to the first template and
`DemandSurrender` to the second; therefore each is legal in every planning step
while the player is afloat. An authored visible term may replace a default only
if it satisfies the same typed validation.

Acceptance is explicit except when the enemy profile's revealed deterministic
policy accepts a player demand/offer at step 10. The player can voluntarily
offer surrender through `OfferSurrender` without waiting for an enemy action,
or concede an enemy demand through `AcceptSurrender`. Player surrender applies
its exact terms and continues the run. It cannot set `deposed_by_vote`.

Capture requires an exact effect to set enemy control to `captured`; range,
position, zero Crew, or zero Resolve alone never implies capture. In M0 the
successful `Board and Seize` atomic effect also sets disposition `prize` and
emits its explicit officer-credit fact before step 12. Boarding failure likewise
uses its exact authored Readiness -2 fallback and cannot imply a loss.

Merchant Snow's M0 pursuit-pressure contract starts at `chase`, Position 0,
with an empty offer slot. `Run Before Wind` and `Cut Loose Cargo` add Enemy
Escape 1; every illegal-intent fallback and an occupied surrender-offer slot
also add Enemy Escape 1. Rejecting or allowing its surrender offer to expire
instead reduces Prize integrity by 1 and adds no Escape.

On the exact ordinary pursuit line, turn 1 Trim Sails snapshots chase, moves
Position to +1 and range to gun, and causes Run Before Wind's Escape +1
fallback. Holding gun then produces Enemy Escape deltas `1, 0, 1, 0, 1, 0,
1` on turns 1–7: Warning Shot is legal on turns 2 and 6, Cut Loose Cargo adds 1
on turns 3 and 7, turn 4 creates the offer, and its turn-5 expiry damages Prize
instead of Escape. Escape 4 is first possible on turn 7 on this line.

A complete six-turn capture line is feasible from the same start with the
required cards available in hand: turn 1 Trim Sails; turn 2 Come About then
Fire Round; turn 3 the second Fire Round; turn 4 commit no card while the
Merchant creates its offer; turn 5 Trim Sails from gun to alongside; turn 6
Board and Seize. Before boarding, Position is +3, enemy Hull is 12, and enemy
Rigging is 6 of 14, so every capture gate passes. Warning Shot's alongside
fallback may raise Enemy Escape to 4 later in turn 6, but step-12 capture has
higher priority and selects `capture`. This is inside the required 6–9-turn
window. The two Fire Rounds cost Prize integrity 4 before shared Merchant
consequences; a recycled Chain Shot setup can preserve at least 4 more Prize
but requires a later draw/reshuffle, supplying the slower prize-preservation
branch without changing the half-rigging gate.

All resource expenditure, card-zone changes, damage, casualties, prize damage,
facts, and RNG advancement committed before a non-loss outcome persist into
aftermath. Escape or surrender is not a rollback.

## 12. Information visibility contract

The following are exact and continuously visible before commit `[P]`:

- current/max Hull, Rigging, Crew, Readiness, Powder, Command, both escape
  tracks, prize integrity, range, and position;
- hand, queue order, each queued cost, aggregate cost, legal ranges,
  requirements, normal effects, fallback effects, and destination zone;
- revealed enemy main action, target system, evaluable requirements, visible
  exact ordered effects, exact ordered fallback, bound intent variant, and
  surrender offer or deterministic policy;
- all active conditions, prevention pools, durations, priorities, and the
  predicted immediate sink latch or terminal outcome when fully derivable;
- the fixed phase order, tie-breaker, outcome order, and reason any action is
  illegal.

The UI may label a preview as conditional when a prior queued effect determines
a later requirement, but must show both the normal and fallback branch. It may
not replace exact state with color alone.

Only enemy reserve cards/resources, later unrevealed intent, and final port sale
value may be hidden or estimated. An estimate must show a bounded range or
`unknown`; it cannot present a false exact value. Intent variant selection
finishes before reveal; the current variant, exact effects and fallbacks, and
immediate sink risk are never hidden, bounded, or estimated.

## 13. Invalid state and paper arbitration

Invalid content or state never invites improvisation. Stop the fixture or
paper session and record the first applicable error code:

- `COMBAT_INVALID_BOUND`: value outside a declared bound after normalization;
- `COMBAT_ZONE_CONSERVATION`: missing, duplicate, or multi-zone card instance;
- `COMBAT_INVALID_DEFINITION`: missing timing, target, requirement class,
  effect value, fallback, destination, surrender policy, or stable ID;
- `COMBAT_INVALID_COMMIT`: accepted queue exceeded cost or failed static rules;
- `COMBAT_INVALID_SURRENDER_TERMS`: terms are incomplete, mistyped, or cannot
  produce both a material consequence and political fact;
- `COMBAT_OFFER_WRONG_PROPOSER`: acceptance mode does not match proposer;
- `COMBAT_OFFER_WRONG_RESULT`: acceptance mode does not match terms result;
- `COMBAT_OFFER_EXPIRED`: named offer reached or passed exact expiry;
- `COMBAT_FIXTURE_DRAW_EXHAUSTED`: prescribed draw order is invalid or lacks a
  required draw;
- `COMBAT_UNRESOLVED_QUEUE`: a committed card survived step 9;
- `COMBAT_NONDETERMINISTIC_TIE`: stable ordering still was not unique;
- `COMBAT_ILLEGAL_RNG`: RNG was used outside an allowed selection point.

An implementation rejects the command that would create invalid state without
changing state or RNG. A data error discovered inside an already committed
paper fixture invalidates the fixture; the tester does not choose a favorable
interpretation.

## 14. Aftermath handoff

The combat resolver returns exactly one terminal outcome, final canonical
state, ordered event audit, and emitted material/political facts. Aftermath then
records casualties, injuries, ammunition, system damage, prize or salvage,
medical and damage-control decisions, interpretations, promises, blame,
temporary-card changes, and route return. Aftermath may add consequences but
may not rewrite the accepted combat outcome or refund an undeclared cost.

## 15. Rule-class summary

- `[P]`: deterministic damage; no accuracy/miss roll; atomic immutable
  committed queue; exact zones and conservation; visibility; deterministic
  ties; fixed outcome priority; only `sunk_in_combat` is a combat loss.
- `[T]`: player numeric defaults, deck/hand/Command limits, position bounds,
  4-point escape threshold, and 6–9 ordinary-turn target.
- Tasks 6–8 may tune authored card effects, enemy stats/intent variants, and
  fixture inputs only inside these interfaces. They may not redefine this turn,
  costs, visibility, conservation, deterministic ordering, or outcomes without
  a new linked accepted decision.
