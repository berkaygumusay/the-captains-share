# M0 Week 1 Paper Session B

## Session identity and verdict

- Session: B, independent packet-only replay
- Reviewer: Codex subagent `/root/m0_fixtures_001_002`
- Cross-assignment: reviewer differed from Session A, did not implement current
  Fixtures 003 or 006, and reviewed the independently expanded Fixture 004
- Facilitator/observer: primary Codex agent; no messages were sent during replay
- Date: 2026-07-15
- Time zone: Europe/Istanbul (`+03`)
- Start: 10:07:29
- End: 10:07:50
- Recorded replay duration: 00:00:21
- Method: literal ledger replay of every prescribed event and card-zone move,
  followed by a semantic check against the printed rule and content packet
- Oral rules supplied: none
- Source corrections supplied during play: none
- Result: **PASS**

The short recorded duration is the deterministic ledger replay itself, not a
claim about a first-time human player's reading speed. Packet comprehension was
checked by explaining each outcome and tradeoff from the written sources only.
This is an independent agent-led paper replay, not a human blind playtest.
Session A used a different subagent on the same date; human comprehension,
pacing, and fun remain later external-playtest questions.

## Packet used

No source outside this packet was used:

- `docs/design/combat-rulebook.md`
- `prototypes/combat/paper/player-sloop.md`
- `prototypes/combat/paper/enemy-profiles.md`
- `prototypes/combat/starter-deck.json`
- all three files under `prototypes/combat/enemies/`
- `prototypes/combat/fixtures/003_player_surrender.json`
- `prototypes/combat/fixtures/004_enemy_escape.json`
- both branches in `prototypes/combat/fixtures/006_preserve_prize_tradeoff.json`
- `prototypes/combat/paper/session-record.md`

## Replay method

For each branch I began from its complete initial overrides and five card
zones. I consumed the flat draw order top-first, required an empty deck before
each reshuffle, checked that each reshuffle epoch was an exact permutation of
the current discard, and applied every draw, queue, commit, card move, enemy
intent, fallback, cleanup, and terminal event in global sequence order.

After every turn I compared all five zones to the fixture end state and checked
that the disjoint union still contained the same 13 unique instances. I also
checked Command and Powder payments at commit, bounded values, intent cursor
advance, surrender lifecycle timing, and the fixed outcome priority.

## Results by fixture

### Fixture 003 — player surrender

- Turns: 2
- Events replayed: 39
- Result: `player_surrender`
- Run loss: no
- Initial tactical state: Hull 9, Rigging 8, Position -2, range alongside
- Turn 1: the Naval Cutter's bound demand created
  `prototype.offer.naval_cutter_full_concession` at step 10. The offer was live
  through turn 2 planning and was not treated as an immediate surrender.
- Turn 2: `AcceptSurrender` was planned and committed for zero Command and
  Powder. The accepted record suppressed Raking Fire. At step 11, carried
  prize value 7 and cargo value 5 transferred from player to enemy, company
  debt changed from 3 to 23, both ships became disengaged, and the grievance
  fact was emitted.
- Terminal Hull: 9, therefore positive.
- Final pending offer: none; accepted terms were marked applied.
- Minimum recorded Command/Powder at turn boundaries: 3 / 7.
- Card conservation: pass on both turn boundaries.

Comprehension result: player surrender is a costly continuation, not a combat
run loss. The loss is material and political: prize and cargo are forfeited,
debt increases by 20, and the crew receives a grievance. This conclusion came
from the printed fixed-outcome order and `run_loss: false`, without an oral
clarification.

### Fixture 004 — enemy escape

- Turns: 7
- Events replayed: 133
- Result: `enemy_escape`
- Run loss: no
- Turn 1 Trim Sails moved chase to gun, changed Position 0 to +1, and added one
  player Escape from its source-start chase snapshot.
- Fire Round was committed twice. Powder persisted from 12 to 10. Enemy Hull
  persisted at 12/20 and Rigging at 6/14; neither expenditure nor damage was
  rolled back when the Merchant escaped.
- The Merchant surrender offer created on turn 4 naturally expired on turn 5
  step 11. Its immutable expiry fallback reduced Prize integrity by one; it was
  not interpreted as a spontaneous player rejection.
- Merchant Escape reached 4 on turn 7. Player Hull remained 30, enemy control
  remained `(enemy, free)`, carried prize remained zero, and no capture fact
  was emitted.
- Minimum recorded Command/Powder at turn boundaries: 2 / 10.
- Card conservation: pass on all seven turn boundaries and all reshuffles.

Comprehension result: `enemy_escape` ends this combat but does not end the run.
The player keeps the damage and Powder consequences already incurred and gains
no prize. This was clear from the fixed outcome list and aftermath persistence
rule; no oral rule was needed.

### Fixture 006 — Fire fast branch

- Turns: 4
- Events replayed: 85
- Result: `capture`
- Run loss: no
- Final player state: Hull 26, Rigging 14, Powder 9.
- Final enemy state: Hull 18, Rigging 6, captured as a prize.
- Final Prize integrity: 6/10.
- The Board and Seize effect emitted
  `combat.fact.elias_mercer_boarded_and_seized`.
- Minimum recorded Command/Powder at turn boundaries: 0 / 9.
- Card conservation: pass on every boundary and reshuffle.

### Fixture 006 — Chain preserve branch

- Turns: 6
- Events replayed: 118
- Result: `capture`
- Run loss: no
- Final player state: Hull 26, Rigging 10, Powder 9.
- Final enemy state: Hull 26, Rigging 6, captured as a prize.
- Final Prize integrity: 10/10.
- The same Board and Seize officer-credit fact was emitted.
- Hold Course failed its chase requirement at gun range exactly as printed,
  created its forced-range prevention fallback, and prevented Close for
  Boarding's forced range change before a later capture setup.
- Minimum recorded Command/Powder at turn boundaries: 0 / 9.
- Card conservation: pass on every boundary and both reshuffles.

Plain-language tradeoff: the fast line fires destructive round shot and takes
the ship two turns earlier, but those shots damage the hull and reduce the
prize from 10 to 6. The slower line repeatedly uses chain shot against the
rigging, so it preserves all 10 prize value and leaves the enemy hull intact.
The extra two turns expose the player's own rigging to another 4 damage. Both
lines still require the same successful boarding card and credit Elias Mercer.

## Comprehension checklist

| Topic | Result | Evidence from the replay |
|---|---|---|
| Intent | Pass | Bound intent, visible requirements, main effect, and fallback were distinguishable before commit in every turn. |
| Range | Pass | `chase -> gun -> alongside`, endpoint clamping, and forced versus player-controlled changes resolved without interpretation. |
| Position | Pass | The player-relative -3 through +3 scale and clamped deltas matched all end states. |
| Costs | Pass | Command refreshed to 3; aggregate Command/Powder was paid once at commit; no resource became negative. |
| Queue phases | Pass | Movement, fire/command, and boarding/damage-control cards resolved by their phase while retaining queue order. |
| Draw epochs | Pass | Every draw was available; reshuffles occurred only with an empty deck and used the entire discard. |
| Card zones | Pass | All 13 instances occupied exactly one of deck, hand, queue, discard, or exhaust at every checked boundary. |
| Surrender | Pass | Offer creation, later acceptance, intent suppression, atomic terms, and non-loss outcome were understood from print. |
| Escape | Pass | Enemy Escape 4 selected `enemy_escape`; applied costs and damage persisted; the run continued. |
| Capture priority | Pass | Board and Seize produced exact control/disposition/fact state before the outcome check. |
| Fixture 006 tradeoff | Pass | Two faster turns cost 4 Prize; preserving 4 Prize cost 4 additional player Rigging damage. |

## Lookups, ambiguities, and mismatches

Lookups performed:

1. Rulebook card-zone and reshuffle rules for each draw epoch.
2. Rulebook cycle cursor rule when binding the next enemy intent.
3. Player sheet phase order and fixed outcome priority.
4. Enemy sheet offer expiry and exact surrender transfers.
5. Starter deck source-start semantics for Trim Sails and Hold Course fallback.
6. Privateer profile requirements for Chain Broadside, weather gauge, round
   shot, and forced closing.

- Ambiguities requiring a ruling: 0
- Oral explanations requested: 0
- Fixture-versus-source mismatches: 0
- Arithmetic or zone mismatches: 0
- Negative Command or Powder states: 0
- Proposed source corrections: none

## Tunable observations versus experiential hypotheses

The following are observed prototype values or deterministic outcomes `[T]`:

- `[T]` Fixture 003 completes in 2 turns with player Hull 9 and debt +20.
- `[T]` Fixture 004 completes in 7 turns with two Powder spent and persistent
  enemy Hull/Rigging damage.
- `[T]` Fixture 006 Fire captures on turn 4 at Prize 6; Chain captures on turn
  6 at Prize 10 and takes 4 additional player Rigging damage.
- `[T]` Hand size 5, Command refresh 3, 13-card inventory, Escape threshold 4,
  and Position bounds -3 through +3 were all reproduced.

The following are play-experience hypotheses, not established balance facts:

- `[E]` The surrender package appears consequential enough to feel like a
  survival decision rather than a free exit. At **M4**, the Game Director owns
  and QA reviews external-session responses; at least 70% of players who see a
  surrender must correctly name the forfeiture, debt, and non-loss status, and
  fewer than 20% may rate the result as unexplained or consequence-free.
- `[E]` The Fire-versus-Chain choice appears legible and strategically
  meaningful because it exchanges time and incoming Rigging damage for prize
  value. At **M4**, the Systems/Combat Designer owns and the Game Director
  reviews controlled combat tests; each line must be chosen by at least 25% of
  informed participants from comparable starts and neither may exceed a 60%
  capture-rate advantage after starting-state controls.
- `[E]` Seven turns gives the Merchant escape enough time to communicate
  mounting pressure in paper form. At **M4**, the Systems/Combat Designer owns
  and the UX Lead reviews timed human sessions; ordinary combats must remain in
  the 6–9-turn band with an 8-minute median target, and at least 80% of players
  must identify the visible escape threat before its terminal turn.

## Exit decision

Session B passes because every prescribed outcome reproduced without an oral
rule, all card inventories and costs remained valid, surrender and escape were
correctly understood as non-losses, and the Fixture 006 tradeoff could be
explained directly from the packet. No source correction is requested.
