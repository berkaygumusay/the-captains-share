# Player Sloop — Paper Combat Sheet

Print one-sided in landscape at 10 pt. Use pencil; circle range and mark each
card instance by a short ID. Exact values and branches are public before commit.

## Battle record and live state

Combat ID: __________  Enemy: __________  Turn: ___  Step: ___  Event #: ___

| Player (current / max) | Shared battle state | Enemy (current / max) |
|---|---|---|
| Hull ___ / 30 · Rigging ___ / 18 | Range: **chase / gun / alongside** | Hull ___ / ___ · Rigging ___ / ___ |
| Crew ___ / 48 · Readiness ___ / 10 | Position: **-3 -2 -1 0 +1 +2 +3** | Crew ___ / ___ · Resolve ___ / ___ |
| Powder ___ / 12 · Command ___ / 3 | Player escape ___ / 4 · Enemy escape ___ / 4 | Prize integrity ___ / initial ___ |

Player sunk latch: [ ]  Enemy sunk latch: [ ]  Enemy control: __________
Pending surrender offer/expiry: ____________________  Accepted terms: __________

Intent ID/action/target: ______________________________________________________
Requirements, effects, fallback, sink risk: ___________________________________

Conditions/prevention (source · priority · amount · duration):
_______________________________________________________________________________

## Cards and zones

Starter instances: Hold Course ×1; Board and Seize ×1; Trim Sails ×2;
Come About ×1; Fire Round ×2; Chain Shot ×1; Brace ×2; Rally Hands ×1;
Jury Rig ×1; Break Off ×1. Total = 13.

Deck (top first): ____________________  Hand (ordered): _________________________

Queue (locked order after commit): ______________  Command total ___ / 3;
Powder total ___ / current ___

Discard (entry order): __________________________  Exhaust (entry order): _______

At every stable boundary, all 13 instances occupy exactly one of deck, hand,
queue, discard, or exhaust. A failed authored dynamic requirement resolves the
printed fallback. Then the card goes to its printed destination. All starter
cards discard. If sunk, suppress unresolved cards without effects/refund and
discard them. Empty deck on draw: shuffle the whole discard once, then draw.

## Starter card reference

Cards discard after resolution. All cost 1 Command except Board and Seize,
which costs 2. Powder costs are additional. `M` = movement, `F` =
fire/command, `D` = boarding/damage control.

| Card | Phase · range · Powder | Exact effect / fallback |
|---|---|---|
| Hold Course | M · chase/gun · 0 | At resolution in chase: player Escape +1. Otherwise ignore the next forced enemy/condition/environment range change this turn. |
| Board and Seize | D · alongside · 0 | Requires Position ≥+2, enemy Rigging ×2 ≤ captured max, Hull >0, not sunk, and control `(enemy, free)`. Success atomically captures enemy as player prize and emits Elias Mercer officer credit. Dynamic failure: Readiness -2; 2 Command stays paid. |
| Trim Sails | M · all · 0 | Snapshot source-start range; Position +1; if snapshot is chase, player Escape +1; then player-controlled range one step closer (chase→gun→alongside, clamped). |
| Come About | M · all · 0 | Position +2, then Readiness -1. |
| Fire Round | F · gun/alongside · 1 | Enemy Hull damage 4, enemy Rigging damage 4, then Prize integrity -2. |
| Chain Shot | F · gun · 1 | Enemy Rigging damage 4, then Position +1. |
| Brace | D · all · 0 | Shared pool prevents up to 3 from the next eligible player Hull/Crew damage; remainder persists this turn. |
| Rally Hands | F · all · 0 | Readiness +3 (max 10), then emit Elias Mercer officer-credit fact. |
| Jury Rig | D · all · 0 | Player Rigging +4 (max 18), then Readiness -1. |
| Break Off | M · chase/gun · 0 | Player Escape +1 if Position is negative; otherwise +2. |

`AttemptEscape` queues an exact legal in-hand Hold Course, Trim Sails, or Break
Off instance; normal costs, branch/fallback, commit, and step-12 check still apply.

## Turn checklist

1. [ ] Reveal the already selected enemy intent and exact sink risk.
2. [ ] Resolve start conditions by priority, source ID, instance ID.
3. [ ] Refresh Command to 3.  4. [ ] Draw **to** 5 (reshuffle only if empty).
5. [ ] If an offer is already expired, atomically apply its exact expiry/rejection
   fallback, emit actual deltas/facts, then clear it; plan/reorder/withdraw cards.
6. [ ] Revalidate and atomically pay/lock the queue or one system order.
7. [ ] Resolve M cards in queue order.  8. [ ] Resolve F cards in queue order.
9. [ ] Resolve D cards in queue order; queue must now be empty.
10. [ ] Resolve player surrender order, then enemy action or exact fallback.
11. [ ] Accepted terms; end triggers; surrender policy; rejection/expiry; normalize/report.
12. [ ] Select the first true outcome below.
13. [ ] **Terminal:** discard unretained hand by the same hand cleanup; preserve
   paid-cost records and per-turn terminal final-state markers; record/close the
   outcome and pass final state to aftermath. **Continue:** discard unretained
   hand; clear paid and expired per-turn records/markers; increment turn; filter
   statically legal intents and apply the enemy profile's authored deterministic
   selection rule. For Task 7 `cycle`, scan authored array/cursor order without stable-ID
   sorting or RNG, then bind the exact next intent before reveal.
   If none is legal, bind `combat.intent.hold_position`.

Damage is deterministic. Apply prevention before damage; it cannot make damage
negative. Clamp every delta and record the actual delta. Position is -3..+3;
escape is 0..4. Costs, damage, card moves, prize changes, and facts persist.

## Fixed outcome order — stop at first true

1. player sunk → `sunk_in_combat` (run loss)  2. enemy sunk → `enemy_sunk`
3. accepted player surrender  4. accepted enemy surrender  5. capture
6. player Escape ≥4  7. enemy Escape ≥4  8. continue

Only `sunk_in_combat` is a combat run loss. If content/state is ambiguous or
invalid, stop the session and record the rulebook error; never improvise.
