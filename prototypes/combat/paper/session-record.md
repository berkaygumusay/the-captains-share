# Golden Combat Session Record

The six files in `../fixtures` are executable golden records for the M0 paper
resolver. They use no accuracy roll, choice prompt, hidden default, or fixture-
only gameplay effect. A consumer must replay each record from its complete
input and compare the ordered events and every expected stable-boundary field.

## Closed fixture shape

Every ordinary fixture contains `fixture_version`, `id`, `purpose`, `enemy_id`,
`initial_overrides`, `initial_inventory`, flat `draw_order`,
`enemy_intent_order`, `turns`, and `expected_outcome`. `initial_overrides`
contains the complete non-card state after setup and first intent selection.
`initial_inventory` contains all 13 unique instances and all five zones.

`draw_order` is a flat sequence of complete deck epochs. The first 13 entries
are the setup deck, top first. Whenever the deck empties during a required
draw, the next `discard.length` entries must be an exact permutation of the
whole discard and become the reshuffled deck, top first. The discard is then
cleared. A draw consumes the first deck entry and no RNG. Unused tail entries
remain prescribed deck order. A missing, duplicate, or unavailable epoch entry
is `COMBAT_FIXTURE_DRAW_EXHAUSTED` or `COMBAT_ZONE_CONSERVATION`, never RNG.

Each turn supplies exactly one `player_queue` (ordered instance IDs) or one
`system_order`; the other is empty/null. It records the bound intent and cursor
before reveal, ordered `expected_events`, and a complete `expected_end_state`
after step 13. Event `seq` starts at 1 for the combat and remains globally
contiguous across turn boundaries, with exact `step`, stable `type`,
stable source/instance IDs when applicable, and a typed `data` payload. Deltas
record `before`, requested magnitude/delta where relevant, `actual`, and
`after`. `CommitAccepted` records aggregate Command/Powder and per-card paid
costs. `CardMoved` records both zones. `CardDrawn` and `CardsReshuffled` make
deck history reproducible. The end state serializes clock, stats/maxima,
geometry, both escape tracks, control/disposition, offer and surrender state,
prize/cargo/debt ledger, facts, all card zones, paid costs, latches, and outcome.

A pending offer is serialized as a canonical content reference plus lifecycle
state: `offer_id`, proposer, recipient, `terms_id`, result, `created_turn`,
`expires_turn`, and `expires_step`. Its immutable terms and both fallback arrays
are resolved from the fixture's bound enemy profile by `offer_id`; replay fails
if that profile payload is missing or its IDs/result disagree. Fixtures do not
duplicate the full authored payload inside every turn-state snapshot.

Fixture 006 uses the ordinary root as complete Branch A and adds
`alternate_branches`; every alternate repeats the same complete initial input,
inventory, draw sequence, intents, turns, and terminal expectation. Its
`branch_comparison` names exact terminal fields and deltas. Equality is checked
on the two `initial_state_hash_basis` objects before either branch is replayed.

## Replay rules and invariants

Apply the authoritative 13 steps and authored source arrays in order. Planning
audit events do not spend resources; commit pays all costs atomically. Resolve
movement, fire/command, then boarding/damage-control by locked queue order.
Enemy cycle order is authored array/cursor order. Apply prevention before
damage, latch sinking immediately, apply accepted surrender terms atomically,
and select only the first true fixed-priority outcome.

At setup and after every event marked `stable_boundary: true`, assert:

1. the 13 manifest IDs equal the disjoint union of deck, hand, queue, discard,
   and exhaust, with no duplicate;
2. Command, Powder, stats, position, escape, and prize are within bounds;
3. event sequence is contiguous and actual deltas match before/after values;
4. intent IDs follow the profile cycle and recorded cursor;
5. a terminal turn performs normal hand cleanup and has an empty queue/hand;
6. the reported outcome is the first true fixed-priority predicate.

## Coverage map

| Fixture | Required proof |
|---|---|
| 001 | Six-turn Chain-first Merchant capture; Rigging damaged before Hull; player Hull at least 20; Prize at least 7. |
| 002 | Brace, Trim Sails, and Break Off used; Escape reaches 4 with Hull positive; non-loss `player_escape`. |
| 003 | Live Naval demand accepted; prize/cargo transferred, debt +20, grievance emitted, positive Hull. |
| 004 | Merchant Escape reaches 4; Powder and target damage persist; no prize enters player inventory. |
| 005 | Positive Hull reaches zero during committed resolution; sunk latch outranks every later predicate. |
| 006 | Identical Privateer start; Fire captures two turns faster while losing 4 more Prize; Chain takes 4 more player Rigging damage; both emit the Board and Seize officer fact. |
