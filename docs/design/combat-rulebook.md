# Deterministic Naval Combat Rulebook

**Status:** M0 paper-prototype and later-kernel authority
**Rule classes:** Product rules `[P]` and tunable defaults `[T]`

This rulebook is sufficient to execute a combat without inventing a rule. It
defines the shared semantics that later card, enemy, and fixture definitions
must use; it does not define their content. Numeric defaults are duplicated in
[`combat-defaults.json`](../../prototypes/combat/combat-defaults.json).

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
`DEC-COMBAT-007`. `DEC-PRODUCT-002` remains the authority for exactly two run
losses.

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
| Plans | revealed enemy intent; ordered player queue; paid-cost record |
| Cards | inventory manifest and the five zones `deck`, `hand`, `queue`, `discard`, `exhaust` |
| Ongoing state | condition instances, environment rules, prevention pools, and retained-card markers |
| Exit state | player and enemy escape progress; surrender state; boarding/control state |
| Value | prize integrity `0..initial_prize_integrity` |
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
5. set both escape tracks to 0, Command to 0, surrender to `none`, and all
   latches false;
6. instantiate every card with a unique instance ID, put all instances in the
   deck zone, and deterministically shuffle with the combat RNG;
7. select the first enemy intent by the profile's authored deterministic rule;
8. begin turn 1 at step 1.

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
`+3` `[P]`. Negative favors the enemy, positive favors the player, and `0` is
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

### 6.2 Enemy interface

An enemy profile must provide stable ID, initial/max stats, initial prize
integrity, deterministic surrender policy, deterministic intent-selection rule,
and at least one intent. Every intent provides stable ID, visible telegraph,
main action, target system, static and dynamic requirements, ordered exact
effects, and ordered exact fallback effects. A fallback may be an explicit
no-op. The profile declares whether its intent sequence loops, stops, or uses a
seeded authored variant.

### 6.3 Fixture interface

A fixture must provide schema version, stable ID, enemy ID, complete initial
overrides, exact initial inventory and draw order or RNG state, exact intent
order or authored selection input, each committed player queue, expected
ordered events, expected end state after each turn, and one expected terminal
outcome. A fixture may branch only by declaring each branch as a complete input
and expectation; it may not say that the paper player chooses optimally.

## 7. Costs, legality, and commit

### 7.1 Planning legality

At step 5, a card is queueable only when:

1. it is in hand and its static requirements are true;
2. its current range is listed in `legal_ranges`;
3. total queued Command cost including it does not exceed current Command;
4. total queued Powder cost including it does not exceed current Powder; and
5. no exclusive-order rule on it conflicts with another queued order.

Planning is reversible and free. Queueing reserves no state and emits no
gameplay fact. Withdrawal and reordering are legal until commit. The UI and
paper record show aggregate remaining Command and Powder as previews, not as
already spent resources.

Commit revalidates the complete queue against one unchanged state. If any
instance, static requirement, range, aggregate cost, or exclusive-order rule is
invalid, commit is rejected: state, revision, zones, RNG, and event sequence do
not change. An empty queue is legal.

### 7.2 Atomic payment and locked queue

On accepted commit, subtract the aggregate Command and Powder costs once,
record each card's paid costs, lock queue indices, and increment the enclosing
state revision once `[P]`. Payment follows queue order for audit events, but all
payment is one atomic state transition. No card, effect, or later failure can
spend those costs a second time.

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
requirements the player can evaluate, exact effects or bounded visible values,
and exact illegal-intent fallback visible. Reveal means information only; it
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

Queue, withdraw, and reorder cards under section 7. Show all legal options and
why an option is illegal. If an enemy surrender offer is pending, the player
may instead choose the zero-cost system order `AcceptEnemySurrender`; it must be
the sole order. If an enemy concession demand is pending, the player may choose
`AcceptPlayerSurrender` under the same sole-order rule. Declining either offer
requires no system order and leaves it subject to its authored expiry.

### Step 6 — Commit atomically

Revalidate, pay, and lock under section 7. A surrender acceptance system order
sets the corresponding acceptance state at commit and has no card instance or
zone transition. It is still not terminal until step 12.

### Step 7 — Resolve movement

Scan the locked queue by ascending queue index. Resolve each card whose timing
is `movement`; skip other timings without moving their queue indices. Apply
effects immediately, then move the resolved instance to discard or exhaust.

### Step 8 — Resolve fire and command

Scan the remaining locked queue by ascending original queue index. Resolve each
`fire_command` card exactly as in step 7. Deterministic damage always applies
its actual amount after prevention and clamps; there is no hit check.

### Step 9 — Resolve boarding and damage control

Scan the remaining locked queue by ascending original queue index. Resolve each
`boarding_damage_control` card exactly as in step 7. Boarding success or
failure must be an exact requirement/effect result. Failure may change state or
control and may force concession or disengagement, but never creates a run
loss. After this scan, a nonempty queue is invalid content because every card
must have exactly one recognized timing.

### Step 10 — Resolve enemy action or fallback

Recheck the revealed intent's dynamic requirements against current state. If
all are true, resolve its ordered effects; otherwise resolve its declared
ordered fallback effects. The intent resolves at most once. Enemy damage is as
deterministic as player damage. A sunk source may not initiate new effects
and does not invoke a fallback. An effect recorded as `independent` before the
sink remains an environment or condition source and resolves at its recorded
timing, not as part of the sunk ship's intent.

### Step 11 — Apply and finalize damage, conditions, facts, and prize

Resolve `end_resolution` triggers in section 10 ordering. Expire
`until_end_of_turn` prevention and conditions after their last eligible
trigger. Clamp every bounded value, assert conservation, and emit ordered facts
for all actual damage, casualties, expenditure, repairs, escape, surrender,
control, officer method, and prize changes. Do not infer a political fact from
a tag alone: the effect must name the fact and officer stable ID.

When Hull first reaches 0, set that ship's sunk latch immediately. A latch is
irreversible for this combat; later repair cannot clear it. Enemy Resolve at or
below its profile's surrender threshold applies the profile's exact surrender
policy here. It does not override a sunk latch.

### Step 12 — Select exactly one outcome

Evaluate the first true predicate in this fixed order and ignore all later
predicates:

1. `sunk_in_combat`: player `player_sunk` latch is true. This ends the run.
2. `enemy_sunk`: enemy `enemy_sunk` latch is true. Limited salvage may exist;
   the intact ship is not a prize.
3. `player_surrender`: player surrender is accepted.
4. `enemy_surrender`: enemy surrender is accepted.
5. `capture`: player control of the enemy is `captured` from a resolved exact
   boarding/control effect.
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

Seeded combat RNG may only shuffle/draw or choose among authored intent variants
at an explicitly named selection point `[P]`. Record the stream state before
and after each use and candidates in stable-ID order. RNG never chooses whether
damage hits, breaks a deterministic tie, supplies a missing fallback, or
selects an outcome.

## 11. Escape, surrender, capture, and conservation of consequences

Player and enemy escape use separate nonnegative progress tracks. Only exact
effects change them. Progress does not decay, convert between sides, or receive
a position bonus unless an exact effect says so. Four progress succeeds at
step 12 `[T]`; excess is clamped to 4 for this prototype.

Surrender state is exactly one of `none`, `enemy_offer`, `player_offer`,
`enemy_accepted`, or `player_accepted`. An offer names proposer, recipient,
terms, expiry, and exact material/political effects. Acceptance is explicit
except when an enemy profile's visible deterministic surrender policy says it
auto-accepts at a threshold. Player surrender applies its exact concession
effects and continues the run. It cannot set `deposed_by_vote`.

Capture requires an exact effect to set enemy control to `captured`; range,
position, zero Crew, or zero Resolve alone never implies capture. Boarding
failure likewise uses exact authored effects and cannot imply a loss.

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
  effect values, fallback, and surrender offer or policy;
- all active conditions, prevention pools, durations, priorities, and the
  predicted immediate sink latch or terminal outcome when fully derivable;
- the fixed phase order, tie-breaker, outcome order, and reason any action is
  illegal.

The UI may label a preview as conditional when a prior queued effect determines
a later requirement, but must show both the normal and fallback branch. It may
not replace exact state with color alone.

Enemy reserve cards/resources, later unrevealed intent, hidden authored intent
variant, and final port sale value may be estimated. An estimate must show a
bounded range or `unknown`; it cannot present a false exact value. Hidden data
cannot change the already revealed intent except through its visible fallback.

## 13. Invalid state and paper arbitration

Invalid content or state never invites improvisation. Stop the fixture or
paper session and record the first applicable error code:

- `COMBAT_INVALID_BOUND`: value outside a declared bound after normalization;
- `COMBAT_ZONE_CONSERVATION`: missing, duplicate, or multi-zone card instance;
- `COMBAT_INVALID_DEFINITION`: missing timing, target, requirement class,
  effect value, fallback, destination, surrender policy, or stable ID;
- `COMBAT_INVALID_COMMIT`: accepted queue exceeded cost or failed static rules;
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
