# M0 Week 1 — Paper Playtest Session A

## Session identity and method

- Session: A — independent, no oral rules
- Reviewer: Codex subagent `/root/m0_task8_independent_review`
- Cross-assignment: reviewer did not author Fixtures 001, 002, or 005
- Facilitator/observer: primary Codex agent; no messages were sent during replay
- Date: 2026-07-15 (Europe/Istanbul)
- Instrumented replay start: 10:03:47 +03
- Instrumented replay end: 10:04:45 +03
- Deterministic replay duration: 00:00:58, excluding report writing
- Fixtures: `001_capture_merchant`, `002_player_escape`, `005_player_sunk`
- Overall result: **PASS**

The duration is a fixture-guided rules audit, not a human first-play usability
time. The operator used only the supplied Session A packet. No unstated rule,
prior explanation, random choice, or inferred card effect was used. Each turn
was replayed in the printed 13-step order. Card zones were reconstructed from
the initial deck and flat draw epochs rather than copied from the expected end
state; costs and effects were recalculated from the card and enemy definitions;
the reconstructed result was then compared with the fixture.

This is an independent agent-led paper replay, not evidence from a human blind
playtest. Session B was assigned to a different subagent, satisfying the plan's
different-reviewer branch; human comprehension, pacing, and fun remain later
external-playtest questions.

## Packet used

No source outside this packet was used:

- `docs/design/combat-rulebook.md`
- `prototypes/combat/paper/player-sloop.md`
- `prototypes/combat/paper/enemy-profiles.md`
- `prototypes/combat/starter-deck.json`
- all three files under `prototypes/combat/enemies/`
- `prototypes/combat/fixtures/001_capture_merchant.json`
- `prototypes/combat/fixtures/002_player_escape.json`
- `prototypes/combat/fixtures/005_player_sunk.json`
- `prototypes/combat/paper/session-record.md`

## Packet comprehension and lookups

The following lookups were required during execution. All were resolved by the
packet and none remained ambiguous.

| Lookup | Why it was needed | Authority used | Result |
|---|---|---|---|
| Draw-to-five and reshuffle epoch | 001 T3/T5 and 002 T3 exhaust the deck during a draw | `combat-rulebook.md` card conservation; `session-record.md` flat epoch rule | Move the complete discard to the prescribed epoch, clear discard, then continue drawing. |
| Intent cursor | Verify the next bound intent after every continuing turn | `enemy-profiles.md` cycle procedure | State cursor is `(selected index + 1) mod 4`; every recorded cursor matched. |
| Trim Sails snapshot | Determine whether Trim adds Escape before changing range | `player-sloop.md` card reference | Only a `source_start` of `chase` adds Escape; 001 T5 at gun adds zero. |
| Break Off branch | Determine Escape at Position 0 and Position -2 | `player-sloop.md` card reference | Position 0 gives +2; negative Position gives +1. |
| Brace eligibility | Determine whether Privateer chain damage consumes Brace | `player-sloop.md` card reference | Brace covers Hull/Crew only; Rigging damage is unprevented and the pool expires. |
| Merchant offer expiry | Separate an expired-offer consequence from an illegal-intent fallback | `enemy-profiles.md` Merchant offer and rulebook step 11 | T5 expiry reduces Prize by 1 and does not add Enemy Escape. |
| Capture versus Enemy Escape | Both predicates are true in 001 T6 | `player-sloop.md` fixed outcome order | Capture priority 5 is selected before Enemy Escape priority 7. |
| Player escape classification | Confirm whether 002 is a run loss | `player-sloop.md` fixed outcome order and rulebook step 12 | `player_escape` closes combat but is not a run loss. |
| Sinking during an enemy effect list | 005 reaches Hull 0 before the same Raking Fire finishes Crew damage | rulebook deterministic ordered effects and sink latch | Hull latches sunk immediately; the active enemy source then applies its next authored Crew effect. |
| Terminal hand cleanup | Verify conservation after capture, escape, and sinking | `player-sloop.md` turn checklist | Unretained hand cards enter discard; queue and hand finish empty. |

Rule lookup count: 10. Unresolved ambiguities: **0**. Improvised rulings:
**0**.

## Fixture 001 — Capture Merchant

Result: **PASS** — 6 turns, outcome `capture`.

| Turn | Player commitment | Intent and material replay | Stable result |
|---|---|---|---|
| 1 | Trim Sails; Command 1, Powder 0 | Chase snapshot gives Player Escape +1; Position 0→1; range chase→gun. Run Before Wind fails its chase requirement after movement and uses Enemy Escape +1 fallback. | Player Escape 1; Enemy Escape 1; Prize 12. |
| 2 | Come About + Chain Shot; Command 2, Powder 1 | Position reaches +3; Readiness 10→9. Chain damages Rigging 14→10. Warning Shot is legal at gun and lowers Readiness 9→7. | Powder 11; enemy Rigging 10. |
| 3 | Recycled Chain Shot; Command 1, Powder 1 | The first complete discard epoch is an exact ten-card permutation. Chain damages Rigging 10→6. Cut Loose Cargo lowers Prize 12→10 and raises Enemy Escape 1→2. | Powder 10; enemy Rigging 6/14. |
| 4 | Empty commit | Merchant Surrender creates its exact pending enemy offer at step 10. | Offer expires T5 step 11; Prize 10. |
| 5 | Recycled Trim Sails; Command 1, Powder 0 | The second ten-card epoch is exact. Gun snapshot adds no Player Escape; Position remains clamped +3; range becomes alongside. Run Before Wind fallback raises Enemy Escape 2→3. Offer expiry lowers Prize 10→9. | Offer cleared; Prize 9. |
| 6 | Board and Seize; Command 2, Powder 0 | All gates pass: alongside, Position +3, Rigging 6×2≤14, positive Hull, free enemy control. Capture and officer fact resolve. Warning Shot's alongside fallback still raises Enemy Escape 3→4. | Capture wins fixed priority; player Hull 30; Prize 9. |

Evidence checks:

- All 125 events are globally contiguous.
- Every queued instance was in hand.
- Both reshuffle epochs are exact discard permutations.
- Every intermediate and terminal zone equals the independently reconstructed
  five-zone state; 13 unique cards are conserved.
- Command never exceeds 3; Powder remains nonnegative and ends at 10.
- Rigging is damaged before any enemy Hull damage; this line applies no Hull
  damage. Required player Hull ≥20 and Prize ≥7 both pass.
- The T6 simultaneous capture/Enemy Escape state is explicitly recorded in
  [001_capture_merchant.json](../../prototypes/combat/fixtures/001_capture_merchant.json),
  with capture selected by the printed priority rule.

## Fixture 002 — Player Escape

Result: **PASS** — 3 turns, outcome `player_escape`, `run_loss: false`.

| Turn | Player commitment | Intent and material replay | Stable result |
|---|---|---|---|
| 1 | Trim Sails + Break Off + Brace; Command 3, Powder 0 | Trim snapshots chase: Escape 0→1, Position -1→0, range chase→gun. Break Off reads Position 0 and adds 2, reaching Escape 3. Brace creates Hull/Crew prevention. Chain Broadside at gun damages Rigging 18→14, so Brace prevents 0 and expires. | Hull 12; Rigging 14; Escape 3. |
| 2 | Empty commit | Take Weather Gauge is legal and changes Position 0→-2. | Escape remains 3. |
| 3 | Recycled Break Off; Command 1, Powder 0 | The ten-card epoch is exact. Negative Position selects Break Off +1, reaching Escape 4. Round Shot still resolves at gun and damages Hull 12→8 before outcome selection. | `player_escape`; Hull positive; not a run loss. |

Evidence checks:

- All 60 events are globally contiguous.
- Every queued instance was in hand; the only reshuffle epoch is an exact
  discard permutation.
- All three required cards—Brace, Trim Sails, and Break Off—resolve through
  their printed branches.
- All five zones match after every turn and conserve 13 unique instances.
- Command and Powder costs are nonnegative; Powder remains 12.
- Escape was understood from the packet as a non-loss exit. The terminal event
  and state both explicitly report `run_loss: false` in
  [002_player_escape.json](../../prototypes/combat/fixtures/002_player_escape.json).

## Fixture 005 — Player Sunk

Result: **PASS** — 1 turn, outcome `sunk_in_combat`, run loss.

| Phase | Replay evidence |
|---|---|
| Setup/draw | Player begins at Hull 5. Five prescribed cards are drawn; Fire Round is in hand. |
| Commit | Fire Round pays Command 1 and Powder 1 atomically; both remain nonnegative. |
| Player fire | Cutter Hull 34→30, Rigging 22→18, Prize 8→6; Fire Round moves queue→discard. |
| Enemy action | Raking Fire is legal at alongside. Hull damage 5 changes Hull 5→0 and immediately latches player sunk; its next ordered effect changes Crew 48→45. |
| Outcome/cleanup | `sunk_in_combat` wins priority 1. Four unplayed hand cards move to discard; hand and queue end empty; all 13 cards remain conserved. |

All 22 events are globally contiguous. Terminal Powder is 11, no bounded value
is negative, and the paid card is preserved in the terminal audit. The fixed
priority and ignored later predicates are explicitly recorded in
[005_player_sunk.json](../../prototypes/combat/fixtures/005_player_sunk.json).

## Mismatches and corrections

- Fixture/event mismatches: **0**
- State or zone mismatches: **0**
- Illegal queues or negative costs: **0**
- Intent/cursor mismatches: **0**
- Outcome-precedence mismatches: **0**
- Required source corrections: **none**

No rulebook, worksheet, card, enemy, or fixture correction is proposed from
Session A.

## Measurements and hypotheses

### [T] Measurable tuning observations

- Capture fixture length: 6 turns, inside the printed ordinary 6–9-turn target.
- Escape fixture length: 3 turns; sunk fixture length: 1 turn.
- Terminal player Hull: capture 30, escape 8, sunk 0.
- Terminal Prize: capture 9; escape 10; sunk 6.
- Terminal Powder: capture 10, escape 12, sunk 11.
- Rule lookups: 10 across 10 fixture turns. Four concerned cross-system timing
  or precedence; six concerned directly printed card/enemy procedures.
- Event audit size: 125 + 60 + 22 = 207 ordered events. This is useful as a
  kernel regression target, not a UI event-volume recommendation.

### [E] Experiential hypotheses for later human testing

- `[E]` The 001 T6 state may feel tense and legible because capture and enemy
  escape become true together. At **M3**, the UX Lead owns and QA reviews a
  blind task test; at least 80% of participants must predict capture priority
  before commit without opening the rulebook.
- `[E]` Brace deliberately failing to prevent Rigging damage may initially feel
  like a wasted defensive action even though the target list is explicit. At
  **M3**, the UX Lead owns and QA reviews a blind card-preview test; at least
  80% must identify that Brace excludes Rigging before committing it.
- `[E]` The 002 route may communicate escape as costly rather than
  retroactively safe because Round Shot still reduces Hull before combat
  closes. At **M3**, the Game Director owns and the UX Lead reviews a
  comprehension test; at least 80% must explain both that damage persists and
  that `player_escape` is not a run loss.
- `[E]` The one-turn Cutter sink is mechanically unambiguous but may feel
  abrupt. At **M3**, the UX Lead owns and QA reviews a telegraph task; at least
  80% must correctly predict the immediate sink before commit and report no
  critical agency blocker.

## Session A verdict

**PASS.** All three assigned fixtures replay exactly from the supplied written
packet, conserve cards and bounded resources, use deterministic authored
effects, and select the required terminal result. There is no blocking or
non-blocking source correction from this session.
