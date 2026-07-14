# M0 Week 1 — Product, Pacing, and Paper Combat Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce an approved product contract, numeric run-pacing contract, and complete paper-playable naval combat rulebook with six reproducible fixtures before production backend or Godot UI work begins.

**Architecture:** This package creates design authority and machine-readable prototype inputs, not shipping game code. Immutable product rules live in reviewed Markdown and decision registers; tunable prototype values and worked combat fixtures live as strict JSON under `prototypes/`. The game-flow specification changes only where this package closes a recorded contradiction.

**Tech Stack:** Markdown, CSV, JSON, `jq`, Git, and a paper/tabletop combat prototype. No Godot project, C# solution, runtime LLM, Scenario generation, or production content compiler is introduced.

## Global Constraints

- Only `sunk_in_combat` and `deposed_by_vote` end a run as losses.
- A successful normal run targets 75–110 minutes and 5–7 voyages.
- The pacing baseline is 6 voyages, 24 Watches, and 3 combats.
- Combat damage is deterministic; there is no accuracy or miss roll.
- Starter deck 13; hand 5; Command refresh 3; hard deck ceiling 26.
- Position is `-3..+3`; range is `chase`, `gun`, or `alongside`.
- Enemy intent exposes the next main action and target system.
- Queue changes are free before commit and impossible after commit.
- Machine-readable prototype data is JSON; YAML is not introduced.
- Product rules use `[P]`, tunable defaults `[T]`, and later playtest gates `[E]`.
- No production backend, Godot UI, Steam, LLM, or production art work enters this package.

---

## Package Boundary

### Inputs

- `docs/production/game-development-master-plan.md`
- `docs/design/game-flow-spec.md`
- Approved visual pipeline: Scenario Max + FLUX.2/Retro Diffusion + Aseprite/Krita/Inkscape

### Outputs

```text
docs/product/product-contract.md
docs/product/scope-boundaries.md
docs/production/decision-log.csv
docs/production/scope-register.csv
docs/production/dependency-register.csv
docs/production/m0-week-1-scorecard.md
docs/research/research-register.csv
docs/design/run-pacing-contract.md
docs/design/combat-rulebook.md
prototypes/pacing/run-pacing-defaults.json
prototypes/combat/combat-defaults.json
prototypes/combat/starter-deck.json
prototypes/combat/enemies/*.json
prototypes/combat/fixtures/*.json
prototypes/combat/paper/*.md
docs/playtests/m0-week-1-session-*.md
```

### Roles

| Role | Responsibility |
|---|---|
| Game Director | Product authority and final design approval |
| Systems/Combat Designer | Pacing, combat, cards, enemies, fixtures |
| Technical Director | Determinism, data consistency, implementability |
| UX Lead | Information visibility and paper-sheet comprehension |
| Producer | Scope, dependency, schedule, and gate ownership |
| QA reviewer | Fixture reproducibility and contradiction audit |

One person may hold multiple roles, but owner and reviewer must not be the same review pass. In a solo phase, review happens on a later day and is recorded as `independent_review_pass`.

### Five-Day Schedule

| Day | Primary result |
|---|---|
| 1 | Governance registers, product contract, scope boundaries |
| 2 | Run pacing and Watch contradiction resolution |
| 3 | Combat state, timing, range, position, intent, outcomes |
| 4 | Starter deck, three enemies, six fixtures, paper sheets |
| 5 | Two independent paper sessions, corrections, Week 1 gate |

---

### Task 1: Establish Decision Governance

**Files:**

- Create: `docs/production/decision-log.csv`
- Create: `docs/production/scope-register.csv`
- Create: `docs/production/dependency-register.csv`
- Create: `docs/research/research-register.csv`
- Create: `docs/production/m0-week-1-scorecard.md`

**Interfaces:**

- Consumes: Master-plan sections 1–5, 8, 12, and 14.
- Produces: Stable IDs and gates referenced by all later tasks.

- [ ] **Step 1: Create the decision register**

Use this exact header:

```csv
decision_id,status,category,title,decision,rule_class,owner,reviewer,source_artifact,approved_at,changes_decision_id
```

Create accepted entries for:

```text
DEC-PRODUCT-001 integrated pirate-company command fantasy [P]
DEC-PRODUCT-002 exactly two losses [P]
DEC-PRODUCT-003 one active flagship [P]
DEC-PRODUCT-004 runtime LLM not required and blocked before M6 [P]
DEC-PACING-001 75–110 minute successful run and 5–7 voyages [T/E]
DEC-PACING-002 exactly one Watch outcome, not necessarily a major event [P]
DEC-COMBAT-001 deterministic damage and no accuracy roll [P]
DEC-COMBAT-002 committed combat queue is atomic [P]
DEC-COMBAT-003 escape and surrender are non-loss outcomes [P]
DEC-CONTENT-001 machine-readable data uses JSON [P]
DEC-ART-001 approved pre-generated AI visual pipeline; no runtime visual AI [P]
```

Use ISO date `2026-07-14` and leave `changes_decision_id` empty.

- [ ] **Step 2: Create the scope register**

Header:

```csv
scope_id,status,item,release,reason,replacement_required,owner,reviewer,decision_id
```

`keep`: integrated loop, five core crew, one flagship, two losses, template narration, deterministic headless core.

`defer_post_1_0`: permanent fleet, full VO, full-body crew animation, free-text dialogue, runtime LLM dependency, script mods, cinematic boss, unique kit per port.

- [ ] **Step 3: Create the dependency register**

Header:

```csv
work_id,deliverable,owner,reviewer,depends_on,blocks,milestone,estimated_person_days,status,cut_fallback
```

Add:

```text
M0W1-01 governance registers                 0.50 day
M0W1-02 product contract                     0.50 day
M0W1-03 scope boundaries                     0.25 day
M0W1-04 run pacing contract                  1.00 day
M0W1-05 Watch flow correction                0.25 day
M0W1-06 combat rulebook                      2.00 days
M0W1-07 combat prototype data                1.00 day
M0W1-08 combat fixtures                      1.00 day
M0W1-09 paper playtest                       1.00 day
M0W1-10 gate review                          0.50 day
```

Set dependencies in task order and milestone `M0`.

- [ ] **Step 4: Create the research register**

Header:

```csv
research_id,question,source_url,source_type,published_or_updated,accessed_at,finding,product_implication,owner,reviewer,status,decision_id
```

Record the primary/official sources already used for FTL, Into the Breach, Slay the Spire, Cobalt Core, Xbox Accessibility Guidelines, Royal Museums Greenwich, Godot 4.7, Steam, Scenario, and FLUX.2. Separate source fact from team inference.

- [ ] **Step 5: Create the Week 1 scorecard**

```markdown
- [ ] Product contract has no unresolved product decision.
- [ ] Scope boundaries distinguish keep, cut, and defer.
- [ ] Watch pacing contradiction is resolved in the flow spec.
- [ ] Combat rulebook resolves a turn without an unstated rule.
- [ ] Six fixtures cover capture, escape, surrender, enemy escape, sunk, and prize preservation.
- [ ] Two independent paper sessions reproduce the fixture results.
- [ ] All JSON parses and all stable IDs are unique.
- [ ] Game Director, Technical Director, UX, QA, and Producer reviews are recorded.
- [ ] No backend, Godot UI, or production content work entered the package.
```

- [ ] **Step 6: Validate and commit**

```bash
for f in docs/production/decision-log.csv docs/production/scope-register.csv docs/production/dependency-register.csv docs/research/research-register.csv; do
  test -s "$f"
done
! rg -n 'TBD|TODO|FIXME|PLACEHOLDER' docs/production docs/research
git add docs/production docs/research
git commit -m "docs: establish M0 decision governance"
```

Expected: all files are non-empty and no placeholder match is found.

---

### Task 2: Lock Product and Scope Contracts

**Files:**

- Create: `docs/product/product-contract.md`
- Create: `docs/product/scope-boundaries.md`
- Modify: `README.md`

**Interfaces:**

- Consumes: `DEC-PRODUCT-*`, `DEC-PACING-001`, `DEC-ART-001`.
- Produces: Authority for accepting or cutting every later feature.

- [ ] **Step 1: Write the exact product thesis**

```text
The Captain's Share is a single-player, card-driven pirate-company command
roguelite set in a grounded fictional 1716–1718 Atlantic world. Every voyage
forces the captain to trade profit, ship survival, and political legitimacy.
Combat, prize economy, and crew politics consume the same facts and resources.
```

- [ ] **Step 2: Record five pillars**

1. Every voyage has an irreversible material–political tradeoff.
2. Combat changes prize, ship, crew, and political credit/debt.
3. Deposition is forecast through visible evidence and escalating grievances.
4. The account is auditable from gross prize to Captain's Share.
5. The complete game works offline and without runtime AI.

- [ ] **Step 3: Record five anti-pillars**

1. Not a cargo-market simulator.
2. Not a combat-only deckbuilder.
3. Not an LLM/free-text sandbox.
4. Not a consequence-free pirate power fantasy.
5. Not a hidden-randomness mutiny game.

- [ ] **Step 4: Record immutable boundaries**

Include two losses, one flagship, five political crew, horizontal unlocks, no raw-stat meta grind, 100% template narration coverage, pre-generated AI-assisted visuals with human cleanup/provenance, and no runtime-generated art/audio/localization/rules/narrative for 1.0.

- [ ] **Step 5: Define feature acceptance and cut rules**

A feature must strengthen a visible captain decision or mandatory platform duty; fit scope; declare save/replay, accessibility, localization, and content impact; and have owner, reviewer, gate, and cut fallback. If it produces no measurable decision across two milestone reviews, cut or defer it. After 90% of a content budget, additions are replacement-only.

- [ ] **Step 6: Record target and release floor**

| Content | Target | Floor |
|---|---:|---:|
| Regions | 3 | 2 |
| Ports | 6 | 4 |
| Voyage events | 144 | 108 |
| Event chains | 24 | 18 |
| Contacts | 20 | 16 |
| Combat cards | 108 | 84 |
| Enemies | 14 | 10 |
| Articles | 27 | 20 |
| Equipment | 32 | 24 |
| Core crew | 5 | 5 |

Give every boundary `SCOPE-P-###` and a decision link.

- [ ] **Step 7: Align README and commit**

README should state rule-lock pre-production without speculative marketing.

```bash
! rg -n 'cargo simulator|three losses|fleet management|required LLM' README.md docs/product
git diff --check
git add README.md docs/product docs/production/decision-log.csv docs/production/scope-register.csv
git commit -m "docs: lock product and scope contracts"
```

---

### Task 3: Define Numeric Run Pacing

**Files:**

- Create: `docs/design/run-pacing-contract.md`
- Create: `prototypes/pacing/run-pacing-defaults.json`
- Modify: `docs/production/decision-log.csv`

**Interfaces:**

- Consumes: Product contract and master-plan section 3.1.
- Produces: Watch mix and duration budgets for content and combat.

- [ ] **Step 1: Define terminology**

Define `run`, `voyage`, `Watch`, `major decision`, `quiet Watch`, `observation`, `contact`, and `conversation`. A Watch has exactly one primary outcome; a quiet Watch includes consumption and a legal captain command or `EndWatch` without a major authored event.

- [ ] **Step 2: Create the exact defaults**

```json
{
  "schema_version": 1,
  "successful_run_minutes": { "min": 75, "max": 110 },
  "target_voyages": 6,
  "successful_voyages": { "min": 5, "max": 7 },
  "target_watches": 24,
  "watches_per_voyage": { "min": 3, "max": 5 },
  "watch_mix_percent": {
    "major_event_or_contact": 50,
    "quiet_command": 25,
    "systemic_observation": 15,
    "crew_politics": 10
  },
  "contacts_per_run": { "min": 3, "max": 5 },
  "full_combats_per_run": { "min": 2, "max": 4 },
  "ordinary_combat_turns": { "min": 6, "max": 9 },
  "ordinary_combat_minutes_target": 8,
  "formal_challenges_per_run_max": 1,
  "major_decision_idle_seconds_max": 90
}
```

- [ ] **Step 3: Record segment budgets**

| Segment | Minutes |
|---|---:|
| Origin and Articles | 8–12 |
| Learning voyage | 12–18 |
| Development | 25–35 |
| Pressure | 20–30 |
| Settlement | 5–10 |
| Final voyage | 10–15 |

These are validation bands, never filler requirements.

- [ ] **Step 4: Record adjustment order**

If `[E]` median exceeds 110 minutes: Watches 24→20, contacts 4→3, final voyage 15→10, then shorten animations. Do not remove crew politics, prize division, or aftermath. If below 75, add missing decision/consequence depth, never filler Watches.

- [ ] **Step 5: Validate and commit**

```bash
jq -e '.watch_mix_percent | add == 100' prototypes/pacing/run-pacing-defaults.json
jq -e '.full_combats_per_run.min <= .full_combats_per_run.max' prototypes/pacing/run-pacing-defaults.json
git add docs/design/run-pacing-contract.md prototypes/pacing/run-pacing-defaults.json docs/production/decision-log.csv
git commit -m "docs: define run pacing contract"
```

Expected: both `jq` commands print `true`.

---

### Task 4: Correct the Watch Flow

**Files:**

- Modify: `docs/design/game-flow-spec.md:300`
- Modify: `docs/design/game-flow-spec.md:327`
- Modify: `docs/design/game-flow-spec.md:360`
- Modify: `docs/production/decision-log.csv`

**Interfaces:**

- Consumes: Run-pacing contract and `DEC-PACING-002`.
- Produces: One authoritative Watch model.

- [ ] **Step 1: Replace the mandatory-event rule**

Every Watch resolves exactly one:

```text
QuietCommand
SystemicObservation
AuthoredEvent
NavalContact
CrewPolitics
```

Only authored event, naval contact, and consequential crew politics must be major decisions.

- [ ] **Step 2: Preserve resolution order**

Select outcome type after mandatory consumption/ongoing conditions and before outcome-specific commands. Quiet Watches expose a legal captain command or `EndWatch`.

- [ ] **Step 3: Limit the event selector**

The event selector selects authored content only after the pacing scheduler chooses `AuthoredEvent`; it does not require an event every Watch.

- [ ] **Step 4: Audit and commit**

```bash
rg -n 'every Watch|each Watch|primary event|event is selected' docs/design/game-flow-spec.md
git add docs/design/game-flow-spec.md docs/production/decision-log.csv
git commit -m "docs: make quiet watches first-class outcomes"
```

Review every match; no remaining statement may require a major authored event each Watch.

---

### Task 5: Write the Complete Combat Rulebook

**Files:**

- Create: `docs/design/combat-rulebook.md`
- Create: `prototypes/combat/combat-defaults.json`
- Modify: `docs/production/decision-log.csv`

**Interfaces:**

- Consumes: Flow spec sections 11–13 and master-plan section 4.3.
- Produces: Combat semantics for cards, enemies, fixtures, and later code.

- [ ] **Step 1: State combat purpose**

Every combat tests at least two: ship versus prize; powder versus people; attack tempo versus escape; officer method versus political credit/debt. Combat emits material facts used by aftermath, economy, and politics.

- [ ] **Step 2: Define canonical combat state**

Use integers for player/enemy Hull, Rigging, Crew; player Readiness, Powder, Command; position; range; turn; intent; deck/hand/queue/discard/exhaust; conditions; escape progress; surrender state; prize integrity.

- [ ] **Step 3: Create exact defaults**

```json
{
  "schema_version": 1,
  "player_sloop": {
    "hull": 30,
    "rigging": 18,
    "readiness": 10,
    "crew": 48,
    "powder": 12
  },
  "hand_size": 5,
  "command_per_turn": 3,
  "starter_deck_size": 13,
  "healthy_end_run_deck": { "min": 18, "max": 22 },
  "deck_hard_cap": 26,
  "position": { "min": -3, "max": 3, "start": 0 },
  "range_order": ["chase", "gun", "alongside"],
  "ordinary_turns": { "min": 6, "max": 9 },
  "escape_progress_required": 4
}
```

- [ ] **Step 4: Define information visibility**

Never hide enemy main action/target, range, position, costs, requirements, queue order, immediate sink risk, escape, or surrender. Enemy reserves, later intent, and final sale value may be estimated.

- [ ] **Step 5: Define exact turn sequence**

1. Reveal enemy intent.
2. Resolve start conditions.
3. Refresh Command to 3.
4. Draw to 5; reshuffle discard when needed.
5. Queue, withdraw, reorder legal cards.
6. Commit atomically.
7. Resolve movement in queue order.
8. Resolve fire/command in queue order.
9. Resolve boarding/damage control in queue order.
10. Resolve enemy action or its declared fallback.
11. Apply damage, conditions, facts, and prize changes.
12. Check sunk, accepted surrender, capture, escape, enemy escape, continue—in that order.
13. Discard the remaining hand unless explicitly retained.

- [ ] **Step 6: Define range and position**

- `-3`: enemy controls escape line.
- `0`: neutral advantage.
- `+3`: player controls escape/boarding line.
- `chase`: sail, pursuit, escape, preparation.
- `gun`: broadside, chain, maneuver, brace, repairs.
- `alongside`: boarding, close fire, surrender, disengage.

Only explicit effects change range. Clamp position and report actual applied delta.

- [ ] **Step 7: Define conservation and costs**

Each card instance is in exactly one zone. `deck + hand + queue + discard + exhaust` equals inventory. Queue removes from hand; pre-commit withdrawal returns it. Post-commit requirement failure uses the declared fallback and still pays declared costs unless the card explicitly refunds.

- [ ] **Step 8: Define outcomes**

Player escape, player surrender, enemy escape, enemy surrender, and capture continue the run. Boarding failure is not a third loss. Only Hull reaching zero during committed combat resolution yields `sunk_in_combat`.

- [ ] **Step 9: Define deterministic tie-breaking**

Use queue order, explicit priority, then source stable ID. Seeded combat RNG may shuffle/draw or choose authored intent variants; it never rolls whether deterministic damage hits.

- [ ] **Step 10: Validate and commit**

```bash
jq -e '.starter_deck_size == 13 and .hand_size == 5 and .command_per_turn == 3' prototypes/combat/combat-defaults.json
jq -e '.position.min == -3 and .position.max == 3' prototypes/combat/combat-defaults.json
git diff --check
git add docs/design/combat-rulebook.md prototypes/combat/combat-defaults.json docs/production/decision-log.csv
git commit -m "docs: define deterministic naval combat rules"
```

---

### Task 6: Build the Starter Deck Prototype

**Files:**

- Create: `prototypes/combat/starter-deck.json`
- Create: `prototypes/combat/paper/player-sloop.md`
- Modify: `docs/design/combat-rulebook.md`

**Interfaces:**

- Consumes: Combat rulebook/defaults.
- Produces: Thirteen card instances used by every fixture.

- [ ] **Step 1: Lock composition**

```text
2 Hold Course; 2 Trim Sails; 1 Come About; 2 Fire Round;
1 Chain Shot; 2 Brace; 1 Rally Hands; 1 Jury Rig; 1 Break Off.
```

- [ ] **Step 2: Use one card shape**

```json
{
  "id": "prototype.combat.hold_course",
  "name": "Hold Course",
  "copies": 2,
  "command_cost": 1,
  "powder_cost": 0,
  "legal_ranges": ["chase", "gun"],
  "requirements": [],
  "effects": [],
  "post_commit_fallback": [],
  "tags": ["maneuver"]
}
```

- [ ] **Step 3: Lock initial effects**

| Card | Effect |
|---|---|
| Hold Course | Escape +1 or ignore one forced range change this turn |
| Trim Sails | Position +1; at chase also Escape +1 |
| Come About | Position +2; Readiness -1 |
| Fire Round | Gun/alongside; Powder -1; enemy Hull -4; Prize -1 |
| Chain Shot | Gun; Powder -1; enemy Rigging -4; Position +1 |
| Brace | Prevent next 3 Hull or Crew damage this turn |
| Rally Hands | Readiness +3 capped at 10; emit officer-credit fact |
| Jury Rig | Player Rigging +4; Readiness -1 |
| Break Off | Chase/gun; Escape +2, or +1 if position is negative |

Damage prevention cannot make damage negative. Escape succeeds at 4.

- [ ] **Step 4: Create printable player sheet**

One page must show resources, range, position, escape, zones, turn checklist, and outcome order without requiring the master plan.

- [ ] **Step 5: Validate and commit**

```bash
jq -e '[.cards[].copies] | add == 13' prototypes/combat/starter-deck.json
jq -e '[.cards[].id] | length == (unique | length)' prototypes/combat/starter-deck.json
git add prototypes/combat/starter-deck.json prototypes/combat/paper/player-sloop.md docs/design/combat-rulebook.md
git commit -m "design: add starter naval combat deck"
```

---

### Task 7: Build Three Enemy Profiles

**Files:**

- Create: `prototypes/combat/enemies/merchant_snow.json`
- Create: `prototypes/combat/enemies/privateer_sloop.json`
- Create: `prototypes/combat/enemies/naval_cutter.json`
- Create: `prototypes/combat/paper/enemy-profiles.md`

**Interfaces:**

- Consumes: Combat rulebook.
- Produces: Low-, equal-, and high-pressure paper opponents.

- [ ] **Step 1: Create Merchant Snow**

Hull 20, Rigging 14, Crew 30, Resolve 8, Prize 12. Behavior: flee/preserve crew. Intent loop: Run Before Wind, Warning Shot, Cut Loose Cargo, Surrender. Illegal-intent fallback: Escape +1.

- [ ] **Step 2: Create Privateer Sloop**

Hull 26, Rigging 18, Crew 42, Resolve 12, Prize 10. Behavior: damage rigging then close. Loop: Chain Broadside, Take Weather Gauge, Round Shot, Close for Boarding. Fallback: player Rigging -2 or player-relative Position -1.

- [ ] **Step 3: Create Naval Cutter**

Hull 34, Rigging 22, Crew 55, Resolve 16, Prize 8. Behavior: suppress and demand surrender. Loop: Raking Fire, Hold Escape Line, Marine Volley, Demand Surrender. Fallback: player Readiness -2.

- [ ] **Step 4: Define every intent exactly**

Each intent has `id`, `telegraph`, `target_system`, `requirements`, exact integer `effects`, and exact `fallback_effects`. Phrases such as “appropriate damage” and “move closer” are forbidden.

- [ ] **Step 5: Validate and commit**

```bash
for f in prototypes/combat/enemies/*.json; do
  jq -e '.id and .stats.hull > 0 and (.intents | length) >= 4' "$f"
done
git add prototypes/combat/enemies prototypes/combat/paper/enemy-profiles.md
git commit -m "design: add paper combat enemy profiles"
```

---

### Task 8: Author Six Golden Paper Fixtures

**Files:**

- Create: `prototypes/combat/fixtures/001_capture_merchant.json`
- Create: `prototypes/combat/fixtures/002_player_escape.json`
- Create: `prototypes/combat/fixtures/003_player_surrender.json`
- Create: `prototypes/combat/fixtures/004_enemy_escape.json`
- Create: `prototypes/combat/fixtures/005_player_sunk.json`
- Create: `prototypes/combat/fixtures/006_preserve_prize_tradeoff.json`
- Create: `prototypes/combat/paper/session-record.md`

**Interfaces:**

- Consumes: Player deck, enemies, turn rule.
- Produces: Examples later converted to backend golden tests.

- [ ] **Step 1: Use one fixture shape**

```json
{
  "fixture_version": 1,
  "id": "prototype.fixture.capture_merchant",
  "purpose": "Prove capture without an accuracy roll.",
  "enemy_id": "prototype.enemy.merchant_snow",
  "initial_overrides": {},
  "draw_order": [],
  "enemy_intent_order": [],
  "turns": [{
    "turn": 1,
    "player_queue": [],
    "expected_events": [],
    "expected_end_state": {}
  }],
  "expected_outcome": "capture"
}
```

- [ ] **Step 2: Fixture 001 — Capture Merchant**

Start chase/position 0; control sails to gun; damage rigging before hull; finish in 6–9 turns; player Hull ≥20; prize ≥7.

- [ ] **Step 3: Fixture 002 — Player Escape**

Privateer; player position -1 and Hull 12; use Brace, Trim Sails, Break Off; reach Escape 4; outcome `player_escape`, not loss.

- [ ] **Step 4: Fixture 003 — Player Surrender**

Naval cutter; Hull remains positive; accept surrender; remove carried prize, add company debt 20, emit grievance fact; outcome `player_surrender`.

- [ ] **Step 5: Fixture 004 — Enemy Escape**

Merchant reaches Escape 4; player afloat; no prize; spent powder/damage persists; outcome `enemy_escape`.

- [ ] **Step 6: Fixture 005 — Player Sunk**

Naval cutter reduces positive player Hull to zero during committed resolution. Sunk precedes other outcomes; end state is exactly `sunk_in_combat`.

- [ ] **Step 7: Fixture 006 — Preserve Prize Tradeoff**

From one state: Branch A uses Fire Round, captures faster, loses ≥3 extra prize. Branch B uses Chain Shot/maneuver, takes ≥2 extra player damage, preserves ≥3 prize. Both emit the followed-officer fact.

- [ ] **Step 8: Validate and commit**

```bash
for f in prototypes/combat/fixtures/*.json; do
  jq -e '.fixture_version == 1 and .id and .enemy_id and (.turns | length) > 0 and .expected_outcome' "$f"
done
test "$(find prototypes/combat/fixtures -name '*.json' | wc -l | tr -d ' ')" = "6"
git add prototypes/combat/fixtures prototypes/combat/paper/session-record.md
git commit -m "test: add golden paper combat fixtures"
```

---

### Task 9: Run Two Independent Paper Sessions

**Files:**

- Create: `docs/playtests/m0-week-1-session-a.md`
- Create: `docs/playtests/m0-week-1-session-b.md`
- Modify: `docs/design/combat-rulebook.md`
- Modify: `prototypes/combat/**/*.json`
- Modify: `docs/production/decision-log.csv`

**Interfaces:**

- Consumes: Tasks 5–8.
- Produces: Reproducibility evidence and corrected rules.

- [ ] **Step 1: Prepare a no-oral-rules packet**

Give the reviewer only the rulebook, player sheet, enemy sheet, deck, fixtures, and session record. The author observes but does not explain during the first attempt.

- [ ] **Step 2: Run Session A**

Execute fixtures 001, 002, 005. Record time, ambiguities, rule lookups, mismatches, turns, intent/range/position/cost comprehension, and exact proposed corrections.

- [ ] **Step 3: Correct source rules**

Correct the rulebook or prototype record, not only notes. Add a decision entry if public combat behavior changes.

- [ ] **Step 4: Run Session B**

With corrected materials and a different reviewer or next-day independent pass, execute fixtures 003, 004, 006.

- [ ] **Step 5: Apply pass criteria**

Pass only when all outcomes reproduce, Session B needs no oral rule, card conservation and nonnegative costs hold, escape/surrender are understood as non-losses, and fixture 006's prize tradeoff is explained.

- [ ] **Step 6: Separate tuning from evidence**

Damage, turns, and card values are `[T]`. “Fun,” “fair,” and release balance remain `[E]` hypotheses for later external testing.

- [ ] **Step 7: Commit evidence**

```bash
git add docs/playtests docs/design/combat-rulebook.md prototypes/combat docs/production/decision-log.csv
git commit -m "docs: validate paper naval combat flow"
```

---

### Task 10: Close the Week 1 Gate

**Files:**

- Modify: `docs/production/m0-week-1-scorecard.md`
- Modify: `docs/production/dependency-register.csv`
- Modify: `docs/production/game-development-master-plan.md`
- Modify: `docs/production/decision-log.csv`

**Interfaces:**

- Consumes: Every Week 1 artifact.
- Produces: Permission to start Week 2 economy and crew politics.

- [ ] **Step 1: Run structural validation**

```bash
set -e
find prototypes -name '*.json' -print0 | xargs -0 -n1 jq -e . >/dev/null
git diff --check
! rg -n 'TBD|TODO|FIXME|PLACEHOLDER|appropriate damage|appropriate effect|decide later|to be determined' docs/product docs/design/run-pacing-contract.md docs/design/combat-rulebook.md docs/production/m0-week-1-scorecard.md prototypes
```

Expected: exit code `0`.

- [ ] **Step 2: Run cross-file numeric review**

Confirm 75–110 minutes everywhere; deck 13; hand/Command 5/3; position -3/+3; six fixtures; only sunk fixture is a combat loss; surrender/escape continue the run.

- [ ] **Step 3: Run decision coverage review**

Every `[P]` references `DEC-*`; every `[T]` lives in JSON rather than prose only; every `[E]` names its validating milestone.

- [ ] **Step 4: Record five approvals**

Record approve/reject from Game Director, Technical Director, UX Lead, QA, and Producer. No conditional approval: rejection names the failed gate and returns to its owner.

- [ ] **Step 5: Update status precisely**

Mark only Week 1 pacing/combat skeleton complete. Do not mark M0, Track A, economy, politics, Articles, recovery, technical spikes, or art proof complete.

- [ ] **Step 6: Open Week 2 dependencies**

Close `M0W1-01..10`; add:

```text
M0W2-01 economy ledger contract
M0W2-02 ten ledger fixtures
M0W2-03 crew politics contract
M0W2-04 five grievance fixtures
M0W2-05 five vote fixtures
```

- [ ] **Step 7: Verify and commit**

```bash
git status --short
git diff --check
find prototypes -name '*.json' -print0 | xargs -0 -n1 jq -e . >/dev/null
! rg -n '^\- \[ \]' docs/production/m0-week-1-scorecard.md
git log --oneline --max-count=10
git add docs/production docs/product docs/design docs/playtests docs/research prototypes README.md
git commit -m "docs: complete M0 week one design gate"
```

Expected: JSON passes, no scorecard box remains unchecked, and commits correspond to the tasks above.

---

## Exit Criteria

Week 1 is complete only when:

1. Product fantasy, player, pillars, anti-pillars, and cut rules are explicit.
2. Release target and floor are separate.
3. Quiet Watches no longer contradict the flow spec.
4. Pacing percentages total 100 and later evidence gates are named.
5. Combat defines state, visibility, zones, costs, timing, ties, and outcomes.
6. The starter deck contains exactly thirteen instances.
7. Three enemies cover fleeing, equal pressure, and suppression.
8. Six fixtures cover capture, both escapes, surrender, sunk, and prize tradeoff.
9. A second review pass completes combat without oral clarification.
10. Production backend and Godot presentation have not begun.

## Explicit Non-Goals

- Release balance or proof that combat is fun.
- C# or Godot implementation.
- Final card art, sprites, or Scenario model training.
- Economy, crew vote, Articles, Crown Pressure, or final voyage implementation.
- Steam, telemetry, save, replay, mods, localization, or LLM integration.

Those are downstream packages. Week 1 exists to make their inputs unambiguous.
