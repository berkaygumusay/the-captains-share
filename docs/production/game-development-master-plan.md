# The Captain's Share — Game Development Master Plan

**Version:** 0.3
**Status:** M0 written work complete — four hands-on proofs remain (Section 14)
**Date:** 2026-12-27
**Product:** Windows-primary, macOS-supported, single-player 2D indie roguelite
**Technology direction:** Godot 4.8 .NET with a 4.7.2 fallback, C# 14 on .NET 10, deterministic pure-.NET game core
**Foundation layer:** Numbers, content rules, technical rules and the work packages live in [docs/foundation](../foundation/00-omurga.md). Where this plan differs from it on versions, crash reporting or `[T]` values, the foundation layer is current (DEC-TECH-001, DEC-TECH-007).

> **Where the current rules live (added 2026-12-27).** This plan keeps the milestone gates of section 8 and the test questions of section 9.2. Where it differs from `docs/foundation/`, the foundation is current: engine and language versions (07 TK-01), world canvas 864×408 (08 section 4.1), art sources in the private folder and never in Git (08 section 11.2), challenge limits (00 section 5.4), crash data and telemetry (07 TK-11), work order (09 section 2), the M3 gate test in three parts with two prepared saves (09 section 8.3, DEC-VALIDATION-008). Version 1.0 has no mod loader and no live AI layer (DEC-SCOPE-003, DEC-PRODUCT-004).

## 1. Executive Decision

The project must be developed as a **game-first, AI-optional pirate company command roguelite**. It is not an LLM demo, a cargo simulator, or three loosely connected minigames.

The minimum complete player fantasy is:

> Choose a voyage, command a small armed sloop, take or avoid a prize, survive the material cost, divide the account under Articles, and answer to a crew that remembers who benefited and who paid.

The production order is therefore:

1. Lock game and mathematical contracts.
2. Prove deterministic state transitions, content compilation, save/replay, and platform risks.
3. Build the entire run headlessly.
4. Validate the integrated mini-run with players.
5. Build production UI and the dual-resolution visual pipeline.
6. Produce and balance content.
7. Prepare demo, store, localization, QA, and release.
8. Consider optional LLM narration only after the authored game is complete.

## 2. Research Team and Consensus

Three parallel specialist reviews informed this plan:

- **Game Director / Systems Designer:** loop, pacing, combat, crew politics, economy, progression, balance, content scope, onboarding.
- **Technical Director / Gameplay Architecture Lead:** deterministic kernel, content compiler, persistence, tooling, tests, Godot/Steam boundaries, optional LLM.
- **Art Director / UX / Production Lead:** art direction, asset pipeline, interface inventory, accessibility, audio, outsourcing, Steam, marketing, legal, release operations.

Their shared conclusions:

- A successful run should target **75–110 minutes**, resumable across sessions.
- A vertical slice must show the **whole loop** under the real rules, not a combat-only demo. No shortened run is built for it (DEC-VALIDATION-008).
- Version 1.0 should use **one active flagship**; permanent fleets are out of scope.
- Five core political crew characters are sufficient.
- Authored/template narration must cover the whole game; live LLM is not a launch dependency.
- UI and art production must wait for headless flow proof, but art/UX risk spikes and style frames happen during pre-production.
- Meta-progression should unlock options, not permanent raw power.
- Accessibility, localization, save/replay, content tooling, Steam, and legal provenance are production foundations, not final polish.

## 3. Product Contract

### 3.1 Target Run Rhythm

| Run segment | Target | Required decisions |
|---|---:|---|
| Procedural origin + Articles | 8–12 min | 2–4 origin choices, first political alignment |
| Learning voyage | 12–18 min | route, Watch decisions, low-risk contact |
| Development | 25–35 min | 2 voyages, deck/equipment/economy direction |
| Pressure | 20–30 min | harder prizes, Crown Pressure, serious petition |
| Settlement decision | 5–10 min | continue or settle, auditable account preview |
| Final voyage | 10–15 min | commitment modifier, temptation, battle/politics test |

Target totals:

- 5–7 voyages
- 3–5 Watches per voyage, with only 2–4 major decisions
- 3–5 naval contacts
- 2–4 full combats
- 1–3 petitions and at most one formal captaincy challenge
- 6–9 turns and roughly 8–12 minutes per ordinary combat

Not every Watch receives a major authored event. Quiet Watches and short systemic observations preserve pacing and prevent content exhaustion.

### 3.2 Locked Scope Boundaries

- Exactly two losses: sunk during combat or deposed through completed crew politics.
- One active flagship.
- No full-body crew animation.
- No lip sync or full voice acting.
- No free-text dialogue requirement.
- No live LLM requirement.
- No permanent scripted cinematic prologue or boss.
- No arbitrary script mods in 1.0.
- No unique full environment kit for every port.
- No permanent raw-stat meta grind.

### 3.3 Recommended 1.0 Scope Ceiling

The specialist estimates differed; this plan adopts the lower art-safe ceiling until playtests prove more content is required.

| Content | Vertical slice | Internal alpha | 1.0 target ceiling |
|---|---:|---:|---:|
| Regions | 1 route area | 2 | 3 |
| Ports | Nassau + 1 | 3 | 5–6 |
| Voyage events | 20–30 | 60–75 | 120–160 |
| Multi-step event chains | 3 | 10 | 20–28 |
| Contact scenarios | 4 | 10 | 18–24 |
| Base combat cards | 30–40 | 60–72 | 90–120 |
| Enemy archetypes | 3 | 8 | 12–16 |
| Enemy loadout variants | 5 | 16 | 30–40 |
| Articles | 8–10 | 16–20 | 24–30 |
| Equipment | 8 | 16 | 28–36 |
| Core named crew | 3 represented | 5 | 5 |
| Recruitable/contact portraits | 2–3 | 4–5 | 6–8 |
| Captain backgrounds | 1 | 3 | 6 |
| Ambitions / exit plans | 1 | 3 | 4–5 |
| Recovery scenarios | 4 | 10 | 16–20 |

Raw totals are not release gates. Eligible-pool density, repetition, strategic diversity, production quality, and playtest comprehension are the gates.

## 4. Critical Corrections to Existing Design

Before implementation, update the game-flow specification with these contracts:

1. **Watch pacing:** major event, quiet Watch, observation, contact, and conversation distribution.
2. **Combat rulebook:** hand, Command, timing, range, position, intent, damage, surrender, escape, boarding, deck limits.
3. **Economy ledger:** one unambiguous path from gross prize to common stock and Captain's Share.
4. **Political model:** fact, belief, relationship, grievance, intent, cohort influence, forecast, and vote.
5. **Articles model:** categories, exclusivity, adoption threshold, amendment cooldown, violations, rule hooks.
6. **Crown Pressure:** concrete stages and anti-infinite-farm escalation.
7. **Recovery matrix:** costly fail-forward fiction for starvation, arrest, capture, debt, crew shortage, and disabled ship states.
8. **Content selector:** cooldowns, family quotas, chain guarantees, streak breakers, fallbacks, participant death/absence.
9. **Difficulty and accessibility:** information visibility, undo boundaries, assists, input and text constraints.
10. **Final voyage:** guaranteed commitment modifier, temptation, and settlement-integrity test.

### 4.1 Economy Ledger Contract

The ledger must follow this order:

```text
Gross prize
→ immediately usable supplies/equipment
→ carried cargo
→ port sale value
→ fence/port fees and debts
→ injury compensation
→ mandatory common reserve
→ distributable pool
→ weighted crew/officer shares
→ Captain's Share
```

Rules:

- A personal Captain's Share already distributed is never divided again.
- Final settlement closes only the open company ledger and currently carried prizes.
- Common stock and Captain's Share transfer only through an explicit Article or event.
- Cargo consumes capacity and may reduce speed/escape.
- Captured vessel value includes prize-crew, tow, escape, and liquidation risk.

### 4.2 Political State Contract

Keep these layers separate:

- **Pillars:** recent command performance: Fairness, Fortune, Courage, Seamanship.
- **Relationship:** an individual's trust, debt, fear, and closeness.
- **Belief:** what a character thinks happened; may differ from facts.
- **Grievance:** evidenced political demand with owner, severity, deadline, and resolution paths.
- **Intent:** what a character is preparing to do next.

One fact is processed once per observer. Vote outcome has a deterministic base and only narrow seeded uncertainty among marginal voters. The player sees evidence, trends, grievance stages, and vote bands—not an unexplained random loss.

### 4.3 Combat Starting Contract for Prototyping

These are prototype defaults, not final balance:

- Starter deck: exactly 13 cards
- Hand: 5
- Command: 3 per turn
- Healthy end-run deck: 18–22 cards
- Hard deck ceiling: 26
- Shared position track: `-3..+3`
- Range: Chase, Gun Range, Alongside
- Enemy intent exposes next main action and target system
- Cards may be reordered/withdrawn until turn commit
- Commit resolves an ordered deterministic queue

Every combat must test at least two of these tensions:

- Preserve ship vs preserve prize value
- Spend powder vs risk people
- Attack tempo vs escape window
- Follow one officer's method and create political credit/debt

## 5. Studio Dependency Map

```mermaid
flowchart TD
    Vision["Product contract and scope"] --> Design["Mathematical design contracts"]
    Vision --> ArtTarget["Art/UX/audio target spikes"]
    Vision --> TechADR["Technical ADRs and platform spikes"]
    Design --> Kernel["Deterministic core kernel"]
    TechADR --> Kernel
    Kernel --> ContentCompiler["Content compiler and localization contract"]
    Kernel --> FullHeadless["Integrated headless mini-run"]
    ContentCompiler --> FullHeadless
    Design --> FullHeadless
    FullHeadless --> Balance["Simulation and external playtests"]
    FullHeadless --> Presentation["Godot UX and visual vertical slice"]
    ArtTarget --> Presentation
    Presentation --> Production["Content, art, audio production"]
    Balance --> Production
    Production --> Alpha["Internal alpha and content complete"]
    Alpha --> Demo["Demo, Steam page, localization, beta"]
    Demo --> Release["RC, launch, post-launch"]
    FullHeadless -. optional later .-> LLM["Template-first optional LLM R&D"]
```

## 6. Technical Architecture

### 6.1 Core Pattern

Use versioned snapshots plus command and event audit—not full event sourcing.

```text
Handle(GameState, GameCommand, CompiledContent)
    → Accepted(nextState, orderedEvents, audit)
    | Rejected(reasonCode, parameters)
```

Rules:

- Rejected commands leave state, revision, and RNG unchanged.
- Accepted commands increment revision exactly once.
- Events report actual applied results after clamps, not requested amounts.
- Each event carries causation, correlation, visibility, sequence, and schema metadata.
- Stable canonical hashes allow cross-platform replay verification.

### 6.2 State Model

Avoid one large enum with nullable fields. Use typed hierarchical states:

- Bootstrap
- Port
- Voyage
- Combat
- Political Resolution
- Final Voyage
- Ended

Each mode owns its required pending decision type. Invalid states should be difficult to construct.

### 6.3 Determinism

- Repository-owned versioned PCG32 or equivalent PRNG.
- RNG state is part of canonical game state.
- Separate streams: world, event selection, combat, crew, loot, cosmetic.
- Rejection sampling for bounded integers.
- Integer/fixed-point gameplay math.
- Stable ID sorting; never depend on dictionary iteration.
- Canonical state serialization and SHA-256 hash chain.
- Replay stores build/content/mod manifests, accepted commands, RNG versions, and boundary hashes.

`.NET Random` does not promise identical sequences across runtime versions; own the algorithm for replay stability. [System.Random documentation](https://learn.microsoft.com/dotnet/api/system.random), [PCG reference](https://www.pcg-random.org/pdf/toms-oneill-pcg-family-v1.02.pdf).

### 6.4 Content Architecture

Authoring JSON/YAML is compiled into an immutable runtime content pack. Runtime does not execute arbitrary scripts.

Definitions require:

- Namespaced stable ID and schema version
- Tags and cross-references
- Whitelisted eligibility/effect AST
- Participants, visibility, memories, follow-ups
- Family, weight, cooldown, run cap, repeat key
- Localization keys and typed parameters
- Source/debug metadata
- Gameplay API compatibility

Compiler checks:

- Syntax/schema and unknown fields
- Duplicate/missing IDs
- Reference/type errors
- Formula bounds
- Legal choice availability
- Event-chain cycles/dead ends
- Recovery guarantees
- Localization placeholder/key coverage
- Asset coverage
- Removed-ID aliases/tombstones/migrations
- Deterministic manifest hash

Use strict `System.Text.Json` mapping and source generation where useful. [Unmapped member handling](https://learn.microsoft.com/dotnet/standard/serialization/system-text-json/missing-members), [source generation](https://learn.microsoft.com/dotnet/standard/serialization/system-text-json/source-generation-modes).

### 6.5 Save and Replay

Save envelope:

```text
formatVersion, gameVersion, contentApiVersion, contentManifestHash,
modManifest, runId, revision, savedAtUtc,
rngAlgorithmVersionsAndStates, payload, checksum
```

- Pure sequential migrations `N → N+1`
- Validate in memory before replacing the existing save
- Temp write, flush, atomic replace, previous backup
- Quarantine corrupt saves; never silently delete
- Settings, profile, and active run stored separately
- Autosave only at stable decision boundaries
- Full turn resolution before mid-combat save
- No OS-specific paths in payload

Steam Auto-Cloud is sufficient for the first release if paths and cross-platform roots are configured carefully. [Steam Cloud documentation](https://partner.steamgames.com/doc/features/cloud).

### 6.6 Optional LLM Boundary

The default game uses authored template narration. Optional providers receive only sanitized structured facts after mechanical resolution.

- Async and cancellable
- Timeout, bounded retry, concurrency and cost limits
- Request fingerprint/cache
- Untrusted output sanitization
- No effect/command parsing from generated text
- Provider/model output excluded from mechanical replay hash
- No developer API key in the client
- Template fallback for missing key, network, malformed output, or opt-out

Live-generated AI would require separate privacy, moderation, cost, disclosure, and Steam Content Survey work. It is a post-core R&D stream.

### 6.7 Build vs Buy

| Capability | Decision |
|---|---|
| Domain kernel, combat, crew, economy | Build |
| RNG, replay hash, migrations | Build small and explicit |
| JSON serialization | Use `System.Text.Json` |
| Unit/property testing | Use xUnit + FsCheck |
| Benchmarks | Use BenchmarkDotNet when measurements justify it |
| Localization | Use Godot gettext/PO pipeline |
| Steam integration | Wrap Steamworks.NET after a platform spike |
| Distribution/cloud | Use SteamPipe + Auto-Cloud |
| Crash reporting | Local crash folder that the player may share; Steam minidumps support only 32-bit games (DEC-TECH-007) |
| Telemetry | Build a thin provider-neutral sink |
| General DI/event bus/ECS/behavior tree | Do not add initially |
| Content GUI editor | Build only after schema stabilizes; start with compiler/CLI |
| Mods | Data-only validator/loader; no script mods in 1.0 |

## 7. Work Breakdown by Discipline

### 7.1 Product, Direction, and Production

- Maintain product one-liner, pillars, anti-pillars, target player, scope ceiling, and cut list.
- Own decision log and architectural/design records.
- Build dependency-aware backlog and milestone calendar.
- Assign owner, reviewer, output, acceptance criteria, and risk to every task.
- Run weekly playable review and monthly scope review.
- Track content throughput, defect trends, playtest comprehension, and budget.
- Maintain vendor, contractor, licensing, and localization schedules.
- Maintain release runbook, rollback plan, support ownership, and post-launch policy.

### 7.2 Game and Systems Design

- Write numeric Watch/pacing model and quiet-Watch rules.
- Paper-prototype combat; specify turn order, cards, intent, position/range, outcomes.
- Define starter decks and at least three viable build archetypes.
- Build economy ledger spreadsheet and conservation tests.
- Define cargo, capacity, pricing, debt, compensation, reserve, and shares.
- Define political appraisal, grievance lifecycle, vote forecast, and challenge rules.
- Define five Article categories and conflict matrix.
- Define Crown Pressure stages and anti-farm behavior.
- Define recovery matrix and no-soft-lock guarantees.
- Define event taxonomy, selector constraints, chain cancellation/fallback rules.
- Define horizontal unlock packages and difficulty ladder.
- Design context tutorial and returning-player recap.
- Define telemetry questions before telemetry fields.
- Run designer, bot, think-aloud, blind first-run, and balance reviews.

### 7.3 Gameplay Engineering / Backend

- Establish pinned SDK, packages, analyzers, formatting, architecture tests.
- Implement stable IDs, value objects, revision, accepted/rejected results.
- Implement typed states and pending decisions.
- Implement versioned RNG streams and canonical hashing.
- Implement atomic command dispatcher and factual events.
- Implement content contracts/compiler/pack/manifest.
- Implement bootstrap, port, route, Watch, combat, crew, Articles, economy, final voyage.
- Implement save, migrations, backup, quarantine, replay verification.
- Implement CLI scripted play, explain, validate, migrate, replay, and simulation tools.
- Implement policy bots and headless batch runner.
- Implement Godot command/projection adapter after the full headless gate.
- Implement Steam adapter, local logs and crash folder (nothing is sent over the network, DEC-TECH-007), build/export automation.
- Implement optional narration abstractions only after template coverage.

### 7.4 Narrative and Content Design

- Create historical/sensitivity/source guide.
- Lock glossary: Articles, share, common stock, prize, Watch, rigging, challenge, powder.
- Create character bible: voice, values, goals, fears, relationships, forbidden contradictions.
- Define event taxonomy and authoring templates.
- Author origin, voyage, contact, port, recovery, Article, dialogue, petition, final-voyage content.
- Tag facts, visibility, participants, memories, grievances, follow-ups, and cooldowns.
- Write template narration for every state and failure.
- Run editorial, historical, repetition, consistency, and accessibility-text passes.
- Maintain localization context, variables, screenshots, and string-length constraints.
- Measure eligible pool and repetition rather than only raw content count.

### 7.5 UX and Interface Design

- Map every decision state to one dominant player question.
- Wireframe bootstrap, Articles, port, route, Watch, contact, combat, aftermath, prize, crew, dialogue, politics, settlement, ending, profile, settings.
- Define inspect vs consequential action behavior.
- Show disabled choices and stable rejection reasons.
- Separate mechanical fact from character interpretation.
- Design exact/estimated/unknown consequence previews.
- Design resource provenance and “why changed?” history.
- Design enemy intent, range, position, card costs, queue, and commit/undo.
- Design ledger audit, Captain's Share vs common stock, grievance evidence, promise deadlines, vote bands.
- Prototype mouse, keyboard-only, controller-only, focus, glyph switching, modals, resizing, and HiDPI.
- Integrate context tutorial, glossary, recap, and accessibility settings from the first prototype.

### 7.6 Art, Animation, VFX, and Technical Art

Recommended direction: **Stormlit Atlantic**.

- Low-resolution atmospheric pixel-art world.
- High-resolution scalable modern UI.
- Salt/ink/navy/tar foundation with sun-struck Caribbean contrast.
- Large mostly static portrait busts; limited expressions and nonverbal effort animation.
- Modular ships, sails, damage overlays, weather, port kits, and VFX.

Pre-production tasks:

- Create three style frames and choose art pillars/anti-pillars.
- Prove the 864×408 world SubViewport (640×360 safe area) + high-resolution UI root in Godot.
- Define integer world scaling and independent UI scaling.
- Build art bible: grid, clusters, outlines, dithering, palette, material ramps, portraits, horizon, ship scale, UI tokens, cards, animation/VFX budgets, accessibility.
- Build asset manifest, naming, source/export separation, import presets, provenance fields.
- Create four final-quality target frames: sea, port, combat, dialogue.
- Test capsule/key-art readability at small sizes.

Production tasks:

- Sea, sky, weather, coast, shoal, wreck, wake, and lighting packages.
- Player sloop and modular enemy hull/sail/damage families.
- Port silhouettes, shared prop kits, interiors, map assets.
- Core crew, Harrow, recruit/contact portraits and expressions.
- Voyage, combat, Article, damage/fatigue card families.
- Resource, legitimacy, pressure, intent, status, role, wound, grievance, and promise icons.
- Cannon, smoke, splinter, rigging, storm, focus, transition, and reduced-motion variants.
- Resolution/import/atlas/pivot regression passes on every engine upgrade.

Godot supports separate scaling strategies; pixel world and readable UI must not share one low-resolution canvas. [Multiple resolutions](https://docs.godotengine.org/en/latest/tutorials/rendering/multiple_resolutions.html), [image import](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_images.html), [2D lights](https://docs.godotengine.org/en/stable/tutorials/2d/2d_lights_and_shadows.html).

### 7.7 Audio

- No full VO at launch.
- Create audio bible, reference palette, loudness/peak targets, buses, polyphony, ducking, loop rules.
- Compose 6–8 adaptive cue/stem families; target 30–45 minutes of reusable material.
- Produce roughly 100–160 core SFX with variations.
- Produce 30–60 short nonverbal/signature character efforts.
- Build sea, weather, ship, port, combat, UI, politics, and ending sound families.
- Make every critical audio event readable through visual/caption channels.
- Add Master, Music, Ambience, SFX, UI, and Voice controls.
- Test silence, looping, simultaneous cannon events, scene transitions, focus loss, and device changes.

### 7.8 Tools and Data

Required CLI/tool commands:

- `content validate | pack | diff`
- `sim run | batch | compare`
- `replay verify | explain`
- `save inspect | migrate`
- localization key/placeholder/pseudoloc checks
- asset manifest and missing-reference checks
- balance report generation

Only build a graphical content editor after the schema is stable and actual authoring pain is measured.

### 7.9 QA, Accessibility, and User Research

- Unit, property, model-based, golden, serialization, content-contract, integration, simulation, performance, fuzz/security, and platform tests.
- Fixed nasty-seed regression corpus and cross-platform hash checks.
- 10K+ nightly simulations; increase only if useful.
- Windows NVIDIA/AMD/Intel hardware smoke matrix.
- 1366×768, 1080p, 1440p, 4K, ultrawide, UI scale 100–200%, DPI 100–200%.
- Windowed/fullscreen, multi-monitor, alt-tab, sleep/resume, controller hot-plug, offline launch.
- Save corruption, backup restore, cloud conflicts, clean profile, install/uninstall.
- Mouse, keyboard-only, controller-only, single digital input navigation.
- Text scale, contrast, non-color cues, reduced motion, screen shake/flash/rain controls, typewriter speed/off, remapping, hold/toggle.
- Think-aloud tests, first-run comprehension questions, returning-player recap, tutorial replay.
- Accessibility audit at prototype, vertical slice, content complete, and RC.

Microsoft's Xbox Accessibility Guidelines provide practical PC-relevant checks for text, contrast, input, difficulty, navigation, motion, and error handling. [XAG overview](https://learn.microsoft.com/en-us/xbox/accessibility/guidelines), [text](https://learn.microsoft.com/gaming/accessibility/xbox-accessibility-guidelines/101), [input](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/107).

### 7.10 Localization

- No text embedded in gameplay art.
- Stable string IDs and typed interpolation parameters.
- Source glossary and style guide.
- Pseudolocalization from the first UX prototype.
- Font fallback and glyph coverage.
- Translator context, screenshots, variables, character limits.
- CJK/RTL scope decision before layout freeze.
- Linguistic QA in actual builds.
- Localize game, store copy, trailer cards, and text-bearing marketing assets separately.

Use Godot gettext/PO and pseudolocalization support. [Godot internationalization](https://docs.godotengine.org/en/4.7/tutorials/i18n/index.html), [pseudolocalization](https://docs.godotengine.org/en/4.7/tutorials/i18n/pseudolocalization.html).

### 7.11 Platform, Steam, Release, and Support

- Steamworks legal/tax/bank onboarding, AppID, permissions, depots, branches.
- Trademark/name check before store review; Steam warns that the name cannot be changed after pre-release review.
- Store copy, tags, language/features, content survey, mature content, AI disclosures.
- Capsules, library assets, icon, screenshots, gameplay-first trailer, press kit.
- Separate demo AppID/depot and representative 35–60 minute demo.
- Internal, external QA, demo, RC, and default branches.
- Windows x64 export, metadata, icon, signing, clean-machine test.
- Steam-disabled graceful launch and Steam-enabled overlay/achievement/cloud tests.
- Steam Cloud path and conflict policy.
- Store page review before build review; allow review buffer.
- Coming Soon page live at least two weeks before launch.
- Pricing, launch discount, release permissions, launch-day runbook, rollback branch.
- Known issues, bug intake, support ownership, community moderation, hotfix validation.

Steam currently requires store and build checklists and recommends review buffers; Coming Soon must be live at least two weeks. [Release process](https://partner.steamgames.com/doc/store/releasing), [store page](https://partner.steamgames.com/doc/store/page), [demos](https://partner.steamgames.com/doc/store/application/demos), [graphical assets](https://partner.steamgames.com/doc/store/assets/standard), [trailers](https://partner.steamgames.com/doc/store/trailer).

### 7.12 Marketing and Community

- Lock positioning, logo, key-art silhouette, and three strong gameplay GIFs before announcement.
- Publish Coming Soon only after core feature promise and visual target are stable.
- Build press/creator list, press kit, fact sheet, screenshots, trailer, contact route.
- Maintain sustainable mechanic-focused dev updates.
- Track store CTR, demo completion, session length, return rate, feedback categories, and wishlists.
- Prepare Next Fest/event eligibility based on the release plan.
- Prepare creator build, embargo, spoiler guide, and support contact.
- Moderate launch-week discussions and publish known issues.
- Do not use Early Access as a marketing substitute; use it only if ongoing content/support capacity is real.

### 7.13 Legal, Ethics, and Operations

- Trademark/store-name search in target markets.
- Company, employee, contractor, and publisher IP ownership.
- Art/audio/font/brush/texture/archive provenance and license register.
- Contractor terms: rights, territory, platforms, DLC/marketing, source delivery, revisions, kill fee, attribution, AI disclosure.
- Music composition, performance, and master rights tracked separately.
- Third-party/Godot/library notices and credits.
- Telemetry/crash/privacy policy and consent.
- Historical sensitivity plan for slavery, colonial violence, nationality, race, gender, coercion, and romanticization.
- Runtime/pre-generated AI distinction and Steam disclosure if AI is introduced.
- Accounting, tax, Steam revenue, contractor invoices, and budget tracking.
- Backup, access control, secrets, incident response, and bus-factor plan.

## 8. Milestone Roadmap and Gates

### M0 — Vision, Rules, and Risk Lock

Deliverables:

- Updated flow spec and product contract
- Run pacing and content budgets
- Combat rulebook + paper prototype
- Economy ledger spreadsheet
- Political/vote model
- Article conflict matrix
- Crown Pressure and recovery matrix
- Difficulty/accessibility baseline
- Technical ADRs: dependencies, states, command/event, RNG, content, save, replay, mods
- Godot/.NET/Windows export and Steam-wrapper risk spikes
- Three art directions, four target-frame briefs, dual-resolution technical spike
- Audio moodboard and sample brief
- Historical/sensitivity principles

Gate:

- Ten example ledger cases conserve value and have one interpretation.
- Combat turn can be played on paper without an unstated rule.
- Vote can be recomputed from visible evidence.
- Every collapse state has at least two costly recovery routes.
- Scope, run duration, flagship, LLM, VO, fleet, and meta decisions are recorded.
- Windows test export launches on a real Windows environment.

### M1 — Deterministic Foundation

Deliverables:

- Pinned repository/CI foundation
- Command acceptance/rejection kernel
- Typed states and pending decisions
- Versioned RNG streams and canonical hashes
- Minimal snapshot/replay envelope
- Content contracts/compiler/localization skeleton

Gate:

- Invalid commands do not alter state, revision, or RNG.
- Same seed/content/commands yield the same hash on macOS and Windows.
- Strict content diagnostics include file, pointer, and stable error code.
- Save/load hash matches.

### M2 — Full Headless Mini-Run

Deliverables:

- Origin, Articles, Nassau, route, Watches
- Contact, combat, prize, liquidation, account division
- Crew reaction, petition, challenge/vote
- Settle Accounts, final voyage, summary
- Recovery states
- Scripted CLI, replay explain, heuristic bots, simulation reports

Gate:

- Victory, sunk, and deposed scenarios run without Godot, LLM, or network.
- No state lacks a legal command or recovery.
- Replay finds the first divergent command/event/hash.
- 10,000 fixed seeds have no crash or soft lock.
- Three distinct combat/deck strategies are viable in prototype tests.

### M3 — Visual and UX Vertical Slice

Deliverables:

- The integrated loop in Godot under the real rules, with two prepared saves for the petition and the closing (DEC-VALIDATION-008)
- One route area, Nassau + one port state
- Five core crew portraits
- One full prize and political consequence cycle
- Final-quality sea/port/combat/dialogue target quality
- Real audio sample set
- Settings/accessibility v1
- Mouse, keyboard, and controller flows

Gate:

- New players complete origin → voyage → combat → prize → division → petition → final voyage.
- At least 80% explain why crew support changed.
- At least 70% explain Captain's Share vs common stock.
- Combat intent, range, position and enemy-escape comprehension each reach 80% in task testing (DEC-VALIDATION-010).
- No critical UX blocker; Steam-quality screenshots and capture are possible.

### M4 — Internal Alpha / Production Ready

Deliverables:

- Two regions, three ports
- 60–75 events, 60–72 cards, eight enemy archetypes, 16–20 Articles
- Content tooling/lint, asset manifest, art/audio/UI bibles
- Save migrations, pseudoloc, balance dashboard
- Recovery and normal difficulty complete
- External test cohort and issue taxonomy

Gate:

- 100 seeds × cautious/greedy/political/combat-max policies complete without soft lock.
- Experienced normal-difficulty win rate target: 45–55%.
- Successful run median: 75–110 minutes.
- Recovery usage and repetition stay within reviewed guardrails.
- At least three viable deck archetypes.

### M5 — Content Alpha

Deliverables:

- 80% of 1.0 event/card/enemy/Article/art/audio content
- Three regions and 5–6 ports if evidence supports the ceiling
- Meta-progression and difficulty ladder
- Tutorial/recap, glossary/archive, achievements decision
- Full source localization readiness
- Steam platform integration and internal branch

Gate:

- Full lifecycle is presentation-complete.
- Content eligibility and repetition metrics are within target bands.
- No blocking placeholders.
- Windows hardware and save/cloud smoke matrices pass.

### M6 — Content Complete / Demo and Store Ready

Deliverables:

- Content/feature complete build
- Representative demo
- Store page, capsules, trailer, screenshots, press kit
- Accessibility audit and localization source freeze
- Full editorial/historical/license/provenance pass
- Valve store review submission

Gate:

- Demo accurately represents full-game quality and loop.
- All store claims exist in the build.
- P0/P1 defects are zero for the demo.
- Credits, legal notices, privacy, content survey, and AI disclosure are consistent.

### M7 — Beta / Release Candidate

Deliverables:

- Localized near-final build
- LQA, performance, save corruption, cloud conflict, clean install, offline, overlay, input, DPI tests
- Build review, code signing, symbols, crash/support setup
- Launch and rollback rehearsal

Gate:

- P0/P1 zero; accepted P2 list documented.
- Full keyboard-only and controller-only runs pass.
- Seed replay checksums match supported platforms.
- Release branch can roll back to the previous validated build.

### M8 — Launch and Post-Launch

Deliverables:

- Release, monitoring, known issues, support, hotfix branch
- Patch notes and community communications
- Review/telemetry/playtest synthesis
- Post-launch accessibility and localization regression process

Gate:

- Crash/save/input/localization issues have owners and service targets.
- Fleet, DLC, full VO, live LLM, or major new regions are not started until 1.0 stability and commercial evidence justify them.

## 9. Test and Balance Strategy

### 9.1 Automated Test Layers

- Unit: formulas, values, validators, migrations, utility breakdowns.
- Property: bounds, deck conservation, ledger conservation, no-third-loss, rejection purity.
- Model-based: typed phase transitions and arbitrary valid/invalid command sequences.
- Golden: RNG vectors, command→event output, summaries, replay hashes.
- Serialization: current/old save and migration fixtures.
- Content contract: schemas, references, cycles, eligibility, localization, recovery.
- Integration: save store, pack, Godot adapter, Steam stub, narration fake.
- Simulation: fixed seeds and policy bots.
- Fuzz/security: malformed saves/content/mod archives and narration output.
- Platform: Windows exports, macOS build, controllers, DPI, resize, offline.

Core properties:

- Rejection changes nothing.
- Acceptance increments revision once.
- Resources remain in bounds.
- Non-combat Hull does not reach zero.
- End states are only victory, sunk, or deposed.
- Cards neither disappear nor duplicate.
- Account division conserves value.
- Observation is processed once per observer.
- Every active decision state has a legal command or recovery.
- Save→load and replay hashes match.

### 9.2 Playtest and Telemetry Questions

Track only data tied to a decision:

- Can players explain why a resource or relationship changed?
- Do they distinguish common stock, carried prize, and Captain's Share?
- Are escape and surrender understood as valid strategies?
- Does each combat create a material and political tradeoff?
- Are event families repeating or testing the same resource too often?
- When do sink/deposition occur, and were warnings understood?
- Does Crown Pressure end farming without feeling like an arbitrary timer?
- Which cards are offered, picked, played, upgraded, removed, and skipped?
- Which recovery states recur or create negative spirals?
- Which tutorial step causes confusion or dropout?

Use medians, percentiles, cohorts, and replay inspection—not only global averages.

## 10. Visual and Asset Production Contract

### 10.1 Dual-Layer Rendering

- World viewport: 864×408 canvas with a 640×360 safe area, integer scaled (DEC-ART-004).
- UI: high-resolution responsive root; independent 100–200% scale.
- Test 16:9, 16:10, ultrawide, 1366×768, 1080p, 1440p, and 4K.
- Pixel art imports: lossless, nearest, mipmaps off unless an explicit exception is tested.
- UI text and icons use high-resolution/vector-capable assets.

### 10.2 Asset Pipeline

```text
brief → references/provenance → value thumbnails → color key
→ production draft → state/animation pass → real-screen UX test
→ accessibility pass → deterministic export/import
→ multi-resolution in-engine review → approval → manifest
```

Manifest fields include stable ID, owner, status, source/export paths, dimensions, palette, license, contract, AI status, localization impact, and approver.

Naming uses stable lower-snake-case IDs; `_final`, `_new`, and `_latest` are forbidden. Source files and runtime exports stay separate. The repository is public: layered art sources, licensed sound and commercial fonts live in private storage with a manifest row and a hash here (DEC-PRODUCTION-009).

### 10.3 Accessibility Baseline

- UI/text scale through 200% without loss.
- Readable sans-serif option.
- Contrast target 4.5:1 for ordinary UI text.
- Color never acts as the only information channel.
- Full remapping and digital-input-only navigation.
- Reduced motion, screen shake, flash, rain density, parallax, and typewriter controls.
- No forced timed reading.
- Captions for critical sound, speaker identification, and separate audio buses.
- Commit-before-resolution undo where the game state has not advanced.
- On-demand tutorials and returning-player recap.

## 11. Steam and Commercial Checklist

Do not leave these until content complete:

- Steam Direct onboarding, app fee, tax/bank, permissions, AppID, depots.
- Name/trademark search before store review.
- Coming Soon strategy and honest release window.
- Capsule/key art, store copy, tags, language/features, mature content, AI survey.
- Gameplay-first trailer and real gameplay screenshots.
- Demo build and separate demo configuration.
- Creator/press kit and mechanic-focused development communication.
- Pricing, discount, supported currencies, release permissions.
- Store review, build review, launch runbook, rollback branch.
- Support, privacy, telemetry consent, crash reporting, moderation, known issues.

Valve's current process requires separate store/build checklists, review, and at least two weeks of Coming Soon visibility. Plan a buffer rather than treating the minimum as the schedule. [Steam release process](https://partner.steamgames.com/doc/store/releasing), [onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding), [release dates](https://partner.steamgames.com/doc/store/release_dates).

## 12. Risk Register

| Risk | Mitigation |
|---|---|
| Deckbuilder + management + politics becomes three games | Integrated mini-run gate; staged onboarding; shared facts/resources |
| Event-content hunger | Quiet Watches, systemic observations, taxonomy, cooldowns, selector lint |
| Crew politics feels random | Evidence provenance, explanation breakdown, warning stages, vote bands |
| Combat feels detached | Officer cards, casualties, powder/economy, political credit/debt |
| Two-loss rule bends fiction | Explicit expensive near-loss recovery states |
| Infinite farm | Crown Pressure debt, price/port/final-risk escalation, recovery caps |
| Captain's Share snowballs | Personal spending, cargo risk, ambition scaling, common-stock tension |
| Article combinations explode | Categories, exclusivity, pairwise tests, amendment cooldown |
| Save/content changes destroy runs | IDs, manifests, migrations, aliases/tombstones, backups |
| Cross-platform replay drifts | Owned RNG, integer math, sorted IDs, canonical hashes |
| UI becomes an unreadable spreadsheet | One question per state, progressive disclosure, fact/interpretation split |
| Pixel world and modern UI diverge | Early dual-layer spike and one art/UX token bible |
| Ship/port asset explosion | One flagship, modular families, shared kits, strict content ceiling |
| Full VO/LLM delays production | No full VO; template-first; optional post-core R&D |
| Historical romanticization | Sensitivity guide, source log, editorial review, glossary |
| Mac build hides Windows failures | Every-PR Windows tests and regular real-hardware QA |
| Late localization/accessibility | Stable IDs, pseudoloc, input/text constraints from first prototype |
| Outsource/IP uncertainty | Paid style test, single owner, contracts, provenance as Definition of Done |
| Marketing overpromises | Reveal after integrated slice; gameplay-first assets and store claims |

## 13. Repository and Workflow Rules

- Trunk-based development with short branches and reviewed increments.
- `global.json`, central packages, lock files, warnings-as-errors, nullable, analyzers, format checks.
- Prefer few assemblies with feature folders until boundaries require separation.
- Core contains no Godot, filesystem, network, Steam, telemetry SDK, or LLM dependency.
- Third-party GitHub Actions pinned to full commit SHA.
- Secrets only in approved secret stores; never in repo, save, log, crash, or telemetry.
- Every feature includes rules, tests, content diagnostics, explainability, save/replay impact, accessibility impact, and documentation.
- Every milestone has a playable artifact and a written cut decision.
- Generated `.godot/`, exports, SDK binaries, credentials, and user saves are not committed.

Godot supports headless command-line export; exact templates and build manifests must be pinned for release candidates. [Godot command line](https://docs.godotengine.org/en/latest/tutorials/editor/command_line_tutorial.html), [exports](https://docs.godotengine.org/en/4.7/tutorials/export/exporting_projects.html).

## 14. Current and Next M0 Work Packages

Do **not** execute the superseded foundation plan. The written part of M0 is
complete: Track A, and every item of Tracks B, C and D that can be settled on
paper. Four items need hands-on proof and stay open: the Mac build that starts on
Windows, the Steam boundary, the dual-layer world and interface, and the finished
target frames. Three of them are work packages now (M1-04, M3-03,
M3-23). The target frames belong to the art track and have no package. All four
close where the table in
[document 09, section 2.1](../foundation/09-uretim-ve-hazirlik.md) says.

No game code exists. The start order and the readiness decision are in
[document 09](../foundation/09-uretim-ve-hazirlik.md). Desk audits and bot
simulations are not human evidence: comprehension stays an M3 gate and balance an
M4 gate.

### Track A — Game Contracts

1. **Complete — Week 1:** Run pacing and quiet-Watch spec.
2. **Complete — Week 1:** Combat rulebook and paper prototype, including the exact 13-card starter deck.
3. **Complete — Week 2:** Economy ledger with ten examples.
4. **Complete — Week 2:** Political/grievance/vote model with worked examples.
5. **Complete — Week 3:** Article categories/conflict matrix. [Contract](../design/articles-contract.md), [scorecard](m0-week-3-scorecard.md).
6. **Complete — 2026-12-26:** Crown Pressure and recovery matrix. [Document 04](../foundation/04-ekonomi-siyaset-baski.md).
7. **Complete — 2026-12-26:** Difficulty/accessibility and information-visibility contract. [Document 06](../foundation/06-zorluk-erisilebilirlik-gorunurluk.md).

### Track B — Technical ADR and Spikes (written part complete)

Items 1–5 are written in [document 07](../foundation/07-teknik-temel.md).

1. **Complete:** Pin Godot/.NET/C# compatibility.
2. **Complete:** Define typed state, command/result/event metadata.
3. **Complete:** Select/version RNG and canonical hashing.
4. **Complete:** Define content compiler/DSL/localization boundary.
5. **Complete:** Define save/replay/migration envelope.
6. **Open, hands-on (M1-04):** Prove Mac build → Windows x64 launch.
7. **Open, hands-on (M3-23):** Prove Steam-enabled/disabled wrapper boundary.

### Track C — Visual/UX/Audio Target (written part complete)

Written in [document 08](../foundation/08-gorsel-ses-arayuz.md) with
[clickable mock-ups](../foundation/arayuz-taslaklari.html).

1. **Open, hands-on:** Style direction is decided; the finished target frames are still to be painted.
2. **Open, hands-on (M3-03):** Dual-layer world/high-res UI spike, on an 864×408 canvas with a 640×360 safe area.
3. **Complete:** Four target-frame briefs and wireframes.
4. **Complete:** Art/UX/accessibility token draft.
5. **Complete:** Asset/rights manifest draft.
6. **Complete:** Voyage/combat audio direction and sample brief.

### Track D — Production and Commercial Foundation (written part complete)

Written in [document 09](../foundation/09-uretim-ve-hazirlik.md) and its templates. No
lawyer, historian or sensitivity reader has seen any of it yet.

1. Role ownership and backlog convention.
2. Scope/cut/budget register.
3. Historical sensitivity and source policy.
4. Contractor/IP/font/music/AI policy templates.
5. Steam/name/trademark preliminary checks.
6. Playtest recruitment, consent, feedback, and telemetry-question plan.

M0 closes formally when the four open proofs above are in. The rules core (M1)
does not depend on any of them. It may start once the project owner says so and
has approved the merge into main (DEC-PRODUCTION-011, document 09 section 9). Godot presentation production remains
downstream of the full headless gate.

## 15. Selected Primary and Official References

### Game design and production references

- [FTL: Designing Without a Pitch — GDC](https://gdcvault.com/play/1019036/Designing-Without-a-Pitch-FTL)
- [Into the Breach Design Postmortem — GDC](https://www.gdcvault.com/play/1025772/-Into-the-Breach-Design)
- [Darkest Dungeon: A Design Postmortem — GDC](https://www.gdcvault.com/play/1023435/Darkest-Dungeon-A-Design)
- [Slay the Spire official press kit](https://www.megacrit.com/press-kits/slay-the-spire/)
- [Cobalt Core official page](https://braceyourselfgames.com/cobalt-core/)
- [Against the Storm developer blog](https://eremitegames.com/devlog-6/)

### Engine and platform

- [Godot 4.7 stable](https://godotengine.org/download/archive/4.7-stable/)
- [Godot C# basics](https://docs.godotengine.org/en/stable/tutorials/scripting/c_sharp/c_sharp_basics.html)
- [Godot localization](https://docs.godotengine.org/en/4.7/tutorials/i18n/index.html)
- [Steamworks SDK](https://partner.steamgames.com/doc/sdk)
- [Steam builds](https://partner.steamgames.com/doc/store/application/builds)
- [Steam Cloud](https://partner.steamgames.com/doc/features/cloud)
- [Steam graphical asset rules](https://partner.steamgames.com/doc/store/assets/rules)

### Accessibility

- [Xbox Accessibility Guidelines](https://learn.microsoft.com/en-us/xbox/accessibility/guidelines)
- [Accessible text](https://learn.microsoft.com/gaming/accessibility/xbox-accessibility-guidelines/101)
- [Accessible input](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/107)

### Historical grounding

- [Royal Museums Greenwich — Golden Age of Piracy](https://www.rmg.co.uk/stories/maritime-history/pirates-history-golden-age-piracy)
- [World History Encyclopedia — Pirate crew roles](https://www.worldhistory.org/article/1835/whos-who-in-a-pirate-crew/)
- [World History Encyclopedia — Treasure and booty](https://www.worldhistory.org/article/1842/treasure--booty-in-the-golden-age-of-piracy/)
