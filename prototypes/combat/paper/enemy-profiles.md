# Enemy Profiles — Paper Combat Worksheet

Use with the Player Sloop sheet. All values below are public. Damage is a
positive magnitude applied through prevention and then subtracted from the
named stat. `Add` uses the signed integer shown and clamps to the canonical
bound. Position is player-relative, so negative values favor the enemy.

## Enemy record and cycle procedure

Profile: __________________  Cursor: **0 / 1 / 2 / 3**  Turn: ___

Hull ___ / ___  Rigging ___ / ___  Crew ___ / ___  Resolve ___ / ___

Prize integrity ___ / ___  Enemy Escape ___ / 4  Enemy sunk: [ ]

Control (controller/status): __________________  Disposition: ________________

Pending offer ID/result/expiry: ______________________________________________

Selected intent ID: __________________________  Selected index: ___

### Surrender ledger — snapshot before validation

Carried prize before: inventory __________________  value ___  holder **player / enemy / none**

Carried cargo before: inventory __________________  value ___  holder **player / enemy / none**

Company debt before: ___

### Surrender ledger — actual state after atomic terms

Carried prize after: inventory ___________________  value ___  holder **player / enemy / none**

Carried cargo after: inventory ___________________  value ___  holder **player / enemy / none**

Company debt after: ___

At setup set cursor to 0. At each selection, scan the profile's intent rows
from the cursor, wrapping once, and choose the first row whose static
requirements pass. Every row here has an empty static list. Bind and reveal the
whole row, then set cursor to `(selected index + 1) mod 4`. If none is legal,
bind `combat.intent.hold_position`, do nothing, and leave the cursor unchanged.
Use no RNG.

At step 10, test only the bound row's dynamic requirements. If all pass,
resolve its effects in printed order. Otherwise resolve its fallback in printed
order. If the enemy is sunk, suppress the intent without effects or fallback.
For `change_range closer 1 forced`, move chase → gun or gun → alongside; clamp
at alongside. A live forced-range prevention pool cancels that whole effect.

## Merchant Snow — low pressure

ID `prototype.enemy.merchant_snow`; behavior `flee_preserve_crew`.

Hull 20 · Rigging 14 · Crew 30 · Resolve 8 · Prize integrity 12.

| Index · intent | Telegraph · target | Dynamic requirements | Ordered effects | Ordered fallback |
|---|---|---|---|---|
| 0 · `prototype.enemy.merchant_snow.intent.01_run_before_wind` · **Run Before Wind** | Crowds on sail for open water · player escape pressure | Range equals chase | Enemy Escape +1 | Enemy Escape +1 |
| 1 · `prototype.enemy.merchant_snow.intent.02_warning_shot` · **Warning Shot** | Runs out a stern chaser · player Readiness | Range equals gun | Player Readiness -2 | Enemy Escape +1 |
| 2 · `prototype.enemy.merchant_snow.intent.03_cut_loose_cargo` · **Cut Loose Cargo** | Rolls cargo overboard · Prize integrity | Prize integrity ≥2 | Prize integrity -2; then Enemy Escape +1 | Enemy Escape +1 |
| 3 · `prototype.enemy.merchant_snow.intent.04_surrender` · **Surrender** | Strikes colors and offers the intact prize · surrender | Pending surrender offer equals null | Create `prototype.offer.merchant_snow_submission` using the exact offer below | Enemy Escape +1 |

Every illegal Merchant intent therefore produces exactly Enemy Escape +1.

### Merchant surrender offer

- Proposer enemy; recipient player; terms
  `prototype.terms.merchant_snow_submission`; result `enemy_surrender`.
- Created at step 10; expires after 1 turn at `end_resolution` (step 11).
- On occupied slot: Enemy Escape +1. On rejection or expiry: Prize integrity
  -1 as more cargo goes overboard; this is not an illegal-intent fallback.
- Acceptance material, in order: set enemy control to
  `(controller=player, status=submitted)`; preserve current enemy Prize
  integrity for aftermath; set player disposition `disengaged`; set enemy
  disposition `submitted`.
- Acceptance fact: emit `prototype.fact.merchant_snow_surrendered`, actor
  player, subject crew, severity 1, interpretation `fairness`.
- Postcombat summary: player ship `disengaged`; enemy ship `submitted`; carried
  prize `preserved_in_place`. There is no carried-prize transfer: inventory,
  value, and holder remain exactly as recorded before acceptance, including an
  enemy holder or an empty inventory with holder `none`.

From required `chase`, Position 0, and an empty offer slot, use Trim Sails on
turn 1 to snapshot chase, reach Position +1/gun, and make Run Before Wind use
its Escape +1 fallback. Stay at gun for the ordinary no-terminal line: Enemy
Escape deltas on turns 1–7 are `1, 0, 1, 0, 1, 0, 1`, so Escape 4 first occurs
on turn 7. The turn-4 offer's turn-5 rejection/expiry damages Prize instead of
Escape. Illegal-intent and occupied-slot fallbacks remain Enemy Escape +1.

Feasible six-turn capture worksheet: T1 Trim Sails; T2 Come About + Fire Round;
T3 the second Fire Round; T4 no card/offer created; T5 Trim Sails gun→alongside;
T6 Board and Seize. At T6 before boarding record Position +3, Merchant Hull
12, Rigging 6/14, and free control. Board and Seize captures before Warning
Shot's alongside fallback; capture outranks Enemy Escape if both are true at
step 12.

## Privateer Sloop — equal pressure

ID `prototype.enemy.privateer_sloop`; behavior
`damage_rigging_then_close`.

Hull 26 · Rigging 18 · Crew 42 · Resolve 12 · Prize integrity 10.

| Index · intent | Telegraph · target | Dynamic requirements | Ordered effects | Ordered fallback |
|---|---|---|---|---|
| 0 · `prototype.enemy.privateer_sloop.intent.01_chain_broadside` · **Chain Broadside** | Loads chain shot · player Rigging | Range equals gun | Player Rigging damage 4 | Player Rigging damage 2 |
| 1 · `prototype.enemy.privateer_sloop.intent.02_take_weather_gauge` · **Take Weather Gauge** | Trims hard for advantage · Position | Position >-3 | Player-relative Position -2 | Player-relative Position -1 |
| 2 · `prototype.enemy.privateer_sloop.intent.03_round_shot` · **Round Shot** | Runs out a hull broadside · player Hull | Range equals gun | Player Hull damage 4 | Player Rigging damage 2 |
| 3 · `prototype.enemy.privateer_sloop.intent.04_close_for_boarding` · **Close for Boarding** | Boarders crowd the rail · Range | Range equals gun | Change Range closer 1, forced | Player-relative Position -1 |

## Naval Cutter — high pressure

ID `prototype.enemy.naval_cutter`; behavior
`suppress_and_demand_surrender`.

Hull 34 · Rigging 22 · Crew 55 · Resolve 16 · Prize integrity 8.

| Index · intent | Telegraph · target | Dynamic requirements | Ordered effects | Ordered fallback |
|---|---|---|---|---|
| 0 · `prototype.enemy.naval_cutter.intent.01_raking_fire` · **Raking Fire** | Crosses the stern with every gun run out · player Hull | Range equals alongside | Player Hull damage 5; then Player Crew damage 3 | Player Readiness -2 |
| 1 · `prototype.enemy.naval_cutter.intent.02_hold_escape_line` · **Hold Escape Line** | Blocks the safest water · Position | Position >-3 | Player-relative Position -2 | Player Readiness -2 |
| 2 · `prototype.enemy.naval_cutter.intent.03_marine_volley` · **Marine Volley** | Marines level muskets · player Crew | Range equals alongside | Player Crew damage 4 | Player Readiness -2 |
| 3 · `prototype.enemy.naval_cutter.intent.04_demand_surrender` · **Demand Surrender** | Lieutenant orders the flagship to strike · surrender | Pending surrender offer equals null | Create `prototype.offer.naval_cutter_full_concession` using the exact offer below | Player Readiness -2 |

Every illegal Naval Cutter intent therefore produces exactly Player Readiness
-2.

### Naval Cutter surrender demand

- Proposer enemy; recipient player; terms
  `prototype.terms.naval_cutter_full_concession`; result `player_surrender`.
- Created at step 10; expires after 1 turn at `end_resolution` (step 11).
- On occupied slot: Player Readiness -2. On rejection or expiry: Player
  Readiness -2.
- Acceptance material, in order: transfer all carried prize player → enemy;
  transfer all carried cargo player → enemy; add player company debt 20; set
  player disposition `disengaged`; set enemy disposition `disengaged`.
- Acceptance fact: emit
  `prototype.fact.player_surrendered_to_naval_cutter`, actor player, subject
  crew, severity 2, interpretation `grievance`.
- Postcombat summary: player ship `disengaged`; enemy ship `disengaged`;
  carried prize `forfeited_to_enemy_if_present`. If the player holds nonempty
  prize, inventory and value remain exact while holder changes to enemy. If
  inventory is empty with holder `none`, transferred count/value are 0 and
  holder remains `none`.

## Visible deterministic surrender policies

All three profiles accept a player `OfferSurrender` by default. For a player
`DemandSurrender`, evaluate the listed rule before the default:

| Profile | First matching response rule | Default response | Resolve-threshold offer |
|---|---|---|---|
| Merchant Snow | If enemy Resolve ≤4, accept | reject | disabled; threshold 0; offer null; no-slot fallback empty |
| Privateer Sloop | If enemy Resolve ≤3, accept | reject | disabled; threshold 0; offer null; no-slot fallback empty |
| Naval Cutter | If enemy Resolve ≤2, accept | reject | disabled; threshold 0; offer null; no-slot fallback empty |

All policy response requirements are dynamic, first-match wins, and no policy
uses RNG or rewrites offered terms.

## Offer handling boxes

Offer created turn ___ step 10 · expires turn ___ (= created +1) step 11

Player response next planning step: Accept [ ]  Reject [ ]  Leave pending [ ]

If accepted, bind the immutable terms at commit and apply all material effects
atomically at step 11, then emit the listed fact. Copy every before field before
validation. Compute every after field from that one snapshot and validate every
material effect and postcombat summary before changing state. If any operation,
holder, or summary is invalid, change nothing and record
`COMBAT_INVALID_SURRENDER_TERMS`.

For Merchant acceptance, copy carried-prize inventory, value, and holder
unchanged; carried cargo and company debt are also unchanged because no term
targets them. For Cutter acceptance, carried prize must be player-held or empty
with holder `none`; carried cargo must be player-held when nonempty or holder
`none` when empty. Transfer each complete nonempty inventory without changing
its value, set its holder to enemy, and record an empty transfer as actual
count/value 0 with holder still `none`. Set Company debt after to Company debt
before +20. Apply these ledger results together with all printed control and
ship-disposition changes as one atomic mutation.

Explicit rejection names the offer and clears the pending slot at commit; step
11 then applies the bound rejection fallback once. Expiry applies the same
fallback once at step 11 and then clears the slot. If a demand resolves while
another offer is pending, preserve the existing offer and apply the printed
occupied-slot fallback once.
