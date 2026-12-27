# The Captain's Share — Game Flow Specification

**Version:** 0.1  
**Status:** Flow authority for 1.0. Rules added later live in `docs/foundation/`. Work starts in the order of `docs/foundation/09-uretim-ve-hazirlik.md`, section 2.2.  
**Scope:** Game rules and player flow only. UI, visual composition, LLM providers, balancing algorithms, storage format, and engine-specific implementation are downstream concerns.

> **Where the current numbers live (added 2026-12-26).** The rules below stay frozen. Numbers, names and rules added later live in `docs/foundation/` and `prototypes/foundation/`; the full command and event list is in `docs/foundation/07-teknik-temel.md`, TK-04. Where a `[T]` value, a name or an added rule differs, the foundation layer wins; no `[P]` rule changes. File owners are listed in `docs/foundation/00-omurga.md`, section 2.
>
> **Names this document uses and the game no longer does (added 2026-12-26).** `ChooseObjective` and `ChooseRoute` are one command, `ChooseVoyage`. `MakePromise` is no command: an option, a petition answer or a last action gives the promise. `SettleAccounts` starts the settlement of section 21.2, and `CommitFinalVoyage` ends it with the exit and the destination. TK-04 of `docs/foundation/07-teknik-temel.md` holds the parameters.
>
> **What 1.0 does not build (added 2026-12-27).** *8.1:* there is no memory of flags, factions or captives per port. The world answers through Crown Pressure (`prototypes/foundation/pressure.json`), witnesses, debts, the one pardon and content flags; no port closes. *7, 7.2 and 15.3, items 5 to 7:* nobody is appointed or replaced. A dead officer leaves the place empty (`docs/foundation/04-ekonomi-siyaset-baski.md`, 4.6), and ports offer ordinary hands only. *30:* all eight questions are answered in `docs/foundation/00`, `05` and `06`.

## 1. Purpose

This document is the source of truth for the intended states and transitions from the start of a run to its conclusion. It is not yet a complete balance or mathematical rules specification. Every later system must implement or present this flow without becoming its owner:

- UI presents available commands and resulting events.
- Algorithms select and score valid content within these rules.
- LLMs may express character reactions but cannot create or change rules.
- Godot renders state but does not own canonical game state.
- Save files persist the states described here.

## 2. Locked Design Pillars

1. The game is a single-player, card-driven pirate roguelite set in a grounded fictional version of the 1716–1718 Atlantic world.
2. The player is the captain of a medium armed sloop and manages both the ship and a politically active crew.
3. The run is procedural. Historical context creates pressure and opportunities, not a fixed linear plot.
4. `AuthoredEvent` voyage decisions arrive as event cards that are not drawn from a player-built deck; `NavalContact` and `CrewPolitics` decisions use their own flows.
5. Naval combat is turn-based and uses a player-built combat deck.
6. Important crew conversations use contextual authored choices; they do not use a dialogue deck.
7. Articles are persistent constitutional cards that alter rules for the current run.
8. Named crew members influence politics and contribute to combat capability.
9. There are exactly two loss conditions:
   - The player's ship reaches zero Hull during naval combat and sinks.
   - The player loses a formal crew challenge or mutiny vote and is deposed.
10. The run is won by securing enough Captain's Share, settling accounts with the crew, and completing a final voyage.

## 3. Foundational Fiction

The player's profession is fixed but identity is semi-defined:

- The player begins as an experienced master's mate.
- They served aboard a Jamaica-commissioned privateer and salvage sloop.
- The original captain, Harrow, is competent but corrupted by debt, ambition, and fear of losing command.
- The starting vessel is a medium armed Jamaican sloop: fast, shallow-drafted, moderately crewed, and fitted with light carriage and swivel guns.
- The transition from commissioned venture to pirate company is represented by a short procedural origin sequence, not a fixed cinematic prologue.
- The resulting crew adopts Articles and treats the ship as a common venture.

The starting context establishes motive and relationships. It does not prescribe the events of the run.

## 4. Game-State Hierarchy

```mermaid
flowchart TD
    Profile["Profile State<br/>unlocks, records, settings"] --> Run["Run State<br/>seed, calendar, pressure, ambition"]
    Run --> World["World State<br/>regions, ports, routes, intelligence"]
    Run --> Ship["Ship State<br/>hull, rigging, equipment, cargo"]
    Run --> Crew["Crew State<br/>roster, relations, grievances, legitimacy"]
    Run --> Economy["Economy State<br/>common stock, prizes, Captain's Share"]
    Run --> Deck["Combat Deck State<br/>cards, upgrades, temporary conditions"]
    Run --> History["Run History<br/>facts, choices, promises, domain events"]
```

### 4.1 Profile State

Persists between runs:

- Unlocked captain backgrounds
- Unlocked starting Articles
- Unlocked ships or starting configurations
- Expanded card and event pools
- Historical glossary and discovered character records
- Completed ambitions and difficulty levels
- Run archive, statistics, and seeds
- Accessibility and game settings

Meta-progression should primarily expand strategic possibilities. It should not create mandatory permanent stat grinding.

### 4.2 Run State

Exists only for the active run:

- Run seed
- Current date and elapsed Watches
- Current region, route, and destination
- Crown Pressure stage
- Captain's ambition and final-voyage status
- Ship, crew, deck, economy, world, and history states
- Current state-machine phase

### 4.3 Canonical State Rule

All mechanical consequences are represented as structured state. Display text is never the source of truth. A line such as “Shaw calls you a coward” may describe these facts:

- `courage_legitimacy -5`
- `shaw_relationship -3`
- grievance `retreated_from_prize`
- intent `spread_rumor`

The facts exist even if the line is rendered by a template, an LLM, or no narration at all.

### 4.4 Core Resources and Depletion Rules

| State | Purpose | Depleted-state behavior |
|---|---|---|
| Hull | Structural survival in combat | Zero during combat sinks the ship; outside combat it cannot fall below one |
| Rigging | Speed, positioning, and escape | Zero severely restricts movement and cards but does not end the run |
| Crew Readiness | Ability to execute complex orders | Low values slow guns, boarding, repairs, and manoeuvres |
| Crew Count | Available ordinary hands | Low values disable stations and create recovery obligations |
| Provisions | Time available at sea | Zero creates hunger, desertion, illness, and forced recovery events |
| Powder | Ammunition reserve | Zero disables powder-consuming cards but leaves bluff, sail, escape, and boarding options |
| Common Stock | Company-owned money | Pays supplies, repairs, compensation, and collective costs |
| Carried Prize Value | Unsold cargo and captured value | At risk until secured and liquidated at a suitable port |
| Captain's Share | Player's lawful personal stake | Used for the victory threshold and optional personal expenditure |
| Fairness | Legitimacy pillar | Weakness drives Articles and distribution grievances |
| Fortune | Legitimacy pillar | Weakness drives demands for profitable action |
| Courage | Legitimacy pillar | Weakness drives accusations of cowardice or wasteful bravado |
| Seamanship | Legitimacy pillar | Weakness drives doubts about competence and survival |
| Crown Pressure | Historical and institutional opposition | Maximum pressure escalates the world but never directly ends the run |

Resource effects must expose both their immediate state change and the facts characters may interpret. Losing five provisions and choosing officers over ordinary hands are mechanically distinct even if both end at the same numeric total.

## 5. Complete Run Lifecycle

```mermaid
flowchart TD
    Start["Start New Run"] --> Seed["Create seed and world state"]
    Seed --> Captain["Define semi-authored captain"]
    Captain --> Origin["Resolve short procedural origin"]
    Origin --> Articles["Adopt starting Articles and elect officers"]
    Articles --> Nassau["First port state: Nassau"]
    Nassau --> Plan["Choose objective, destination, and route"]
    Plan --> Voyage["Resolve voyage through Watches"]
    Voyage --> Encounter{"Encounter result"}
    Encounter -->|continue route| Voyage
    Encounter -->|naval contact| Combat["Card-based naval combat"]
    Encounter -->|arrival| Port["Port call"]
    Combat -->|sunk| SinkLoss["LOSS: sunk in combat"]
    Combat -->|survive| Aftermath["Battle aftermath and prize decision"]
    Aftermath --> Voyage
    Voyage --> Politics{"Crew challenge active?"}
    Politics -->|no| Voyage
    Politics -->|yes| Vote["Petition, challenge, or vote"]
    Vote -->|deposed| MutinyLoss["LOSS: deposed by crew"]
    Vote -->|survives| Voyage
    Port --> Ready{"Captain's Share threshold met?"}
    Ready -->|no| Plan
    Ready -->|yes, continue| Plan
    Ready -->|settle accounts| Settlement["Crew settlement and final-voyage commitment"]
    Settlement --> Final["Procedural final voyage"]
    Final -->|ship survives and settlement holds| Win["WIN: share secured"]
    Final -->|sunk| SinkLoss
    Final -->|deposed| MutinyLoss
    Win --> Summary["Run summary and profile progression"]
    SinkLoss --> Summary
    MutinyLoss --> Summary
```

## 6. Run Bootstrap Flow

### 6.1 Create Run

1. Generate or accept an explicit seed.
2. Select difficulty and unlocked content pools.
3. Generate regional conditions, port traits, route risks, and initial event chains.
4. Initialize the historical clock near 1716.
5. Initialize Crown Pressure at its lowest stage.

### 6.2 Define Captain

The captain remains semi-authored:

- Fixed: experienced master's mate and professional sailor.
- Selected: name, appearance, pronouns, origin detail, and one background trait.
- Selected or generated: one strength and one liability.
- Not selected: a rigid moral alignment or predetermined personality.

Captain traits change starting options, cards, or relationships rather than directly declaring a story ending.

### 6.3 Procedural Origin

The origin is a compact chain of two to four decisions drawn from compatible templates. It must establish:

- Why Harrow's command becomes untenable
- Why the player has credibility as a replacement
- Which named officers initially support, distrust, or compete with the player
- The starting condition of the ship and common stock
- The first unresolved grievance or debt

The origin ends when:

- Harrow no longer commands the ship
- The player is elected or provisionally accepted as captain
- A quartermaster is recognized
- Starting Articles are adopted
- The ship enters the normal port/voyage loop

No other scripted opening story steps are required.

## 7. Port Call Flow

```mermaid
flowchart TD
    Arrive["Enter port"] --> Consequences["Resolve arrival consequences<br/>wounds, rumors, pressure, debts"]
    Consequences --> Liquidate["Sell cargo and liquidate prizes"]
    Liquidate --> Accounts["Apply Articles and update shares"]
    Accounts --> Services["Open available port services"]
    Services --> Actions{"Choose port actions"}
    Actions --> Repair["Repair and refit"]
    Actions --> Supply["Buy provisions and powder"]
    Actions --> Recruit["Recruit or replace specialists"]
    Actions --> Intel["Gather route and target intelligence"]
    Actions --> CrewTalk["Meet officers or answer grievances"]
    Actions --> Articles["Propose an Article amendment"]
    Repair --> Actions
    Supply --> Actions
    Recruit --> Actions
    Intel --> Actions
    CrewTalk --> Actions
    Articles --> Actions
    Actions -->|depart| Objective["Choose voyage objective"]
    Objective --> Route["Choose destination and route"]
    Route --> Depart["Commit supplies and leave port"]
```

### 7.1 Port Arrival

On arrival, the game resolves in this order:

1. Complete route and encounter chains.
2. Apply wound, casualty, and ship-condition consequences.
3. Propagate news and update port availability.
4. Increase or transform Crown Pressure as required by elapsed time and notoriety.
5. Make carried prizes and cargo available for sale or use. The captain sells, then divides the account.
6. After the guaranteed crew scene and Rooke's check that follows it, resolve a crew-brought Article proposal if one is due (`articles-contract.md`, section 5.3). It is tested once per port call.
7. Open port actions.

### 7.2 Port Actions

Port actions may include:

- Repair Hull and Rigging
- Replace guns or install equipment
- Buy provisions, powder, tools, and medicine
- Sell cargo or captured equipment
- Recruit ordinary hands or named specialists
- Treat severe injuries
- Obtain intelligence about routes and targets
- Bribe officials or reduce local attention
- Meet contacts
- Hold officer conversations
- Resolve petitions
- Propose changes to Articles
- Change the flagship when an eligible captured ship is available

> **Where the sale stands (added 2026-12-26).** Cargo and prizes are sold, and the account is divided, before the guaranteed crew scene and before the crew's Article proposal (7.1, steps 5 and 6). "Sell cargo or captured equipment" in the list above is not open any more once the port actions have opened; a prize that nobody bought can still be left behind there (`AbandonPrize`). A port collapse other than arrest opens later still, when the captain asks to depart and the state holds (`port_moment` in `prototypes/foundation/recovery.json`). The order is `port.order` in `prototypes/foundation/voyage.json`.

Mechanical port actions consume money, time, availability, or a bounded captain-action allowance. Inspecting information does not consume an action.

### 7.3 Departure Contract

The player cannot depart without:

- A destination or declared patrol area
- A route
- Minimum operational crew
- At least one Watch of provisions
- A valid ship state

Insufficient resources create recovery options such as debt, a low-value local job, selling equipment, or accepting a crew proposal. They do not create a third loss condition or an unwinnable state.

## 8. Route Planning Flow

The regional chart is open at a coarse level rather than a fixed upward node ladder.

For each route, the player receives imperfect intelligence about:

- Expected number of Watches
- Prevailing wind
- Known shoals or weather risks
- Merchant traffic
- Naval activity
- Friendly or hostile ports
- Possible salvage grounds
- Provisions required

The player chooses:

1. Voyage objective: travel, hunt, escort, salvage, pursue a lead, or final voyage.
2. Destination or patrol region.
3. Route variant: fast, cautious, concealed, or opportunistic when available.
4. Supply commitment.

Route choice creates a route context used by every Watch. It does not pre-place every event visibly.

### 8.1 World Response

Regions and ports remember structured actions:

- Which flags and factions the player attacked or aided
- Released, ransomed, recruited, or mistreated captives
- Debts, bribes, pardons, and broken agreements
- Local prices and shortages
- Known witnesses and informants
- Access to fences, shipyards, surgeons, and recruiters

World response changes eligibility and cost. It does not become a universal morality meter.

## 9. Voyage and Watch Loop

```mermaid
flowchart TD
    Begin["Begin Watch"] --> Tick["Advance time and route progress"]
    Tick --> Upkeep["Consume provisions and update ship/crew conditions"]
    Upkeep --> Conditions["Advance ongoing conditions"]
    Conditions --> Facts["Generate facts visible to eligible crew"]
    Facts --> Pending{"Pending CrewPolitics?"}
    Pending -->|yes| Politics
    Pending -->|no| Outcome{"Weighted pacing scheduler selects<br/>exactly one Watch outcome"}
    Outcome -->|QuietCommand| Quiet["Expose legal captain commands<br/>or EndWatch"]
    Outcome -->|SystemicObservation| Observation["Present meaningful systemic state"]
    Outcome -->|AuthoredEvent| Eligible["Build eligible authored-event set"]
    Outcome -->|NavalContact| Contact["Naval contact flow"]
    Outcome -->|CrewPolitics| Politics["Consequential crew-politics flow"]
    Quiet --> Command{"Issue one command?"}
    Command -->|yes| Resolve["Validate and apply consequences"]
    Command -->|EndWatch| End["End Watch"]
    Observation --> Resolve
    Eligible --> Event["Select and instantiate one authored event"]
    Event --> Choice["Player chooses an authored option"]
    Choice --> Resolve
    Contact --> Resolve
    Politics --> Resolve
    Resolve --> Reactions["Crew members interpret the result"]
    Reactions --> Followup["Resolve only subordinate same-outcome flows<br/>schedule any triggered CrewPolitics"]
    Followup --> End
    End --> Checks["Check arrival, settlement, and loss states"]
    Checks -->|route continues| Begin
    Checks -->|arrived| Port["Port call"]
    Checks -->|final transition| Final["Final-voyage flow"]
```

### 9.1 Watch Resolution Order

Each Watch resolves atomically in this order:

1. Advance calendar and route progress.
2. Consume provisions and scheduled resources.
3. Advance ongoing conditions: wounds, repairs, weather, pursuit, promises, and grievances.
4. Generate facts visible to eligible crew members.
5. If consequential crew politics is pending, select `CrewPolitics`; otherwise have the weighted pacing scheduler select exactly one outcome type: `QuietCommand`, `SystemicObservation`, `AuthoredEvent`, `NavalContact`, or `CrewPolitics`.
6. Instantiate the selected outcome from current state and route context.
7. Present the outcome's required interaction. `AuthoredEvent`, `NavalContact`, and consequential `CrewPolitics` require a major decision; `SystemicObservation` does not. `QuietCommand` exposes legal captain command actions or `EndWatch`.
8. Validate and apply the selected action or outcome consequences.
9. Allow relevant characters to interpret and react.
10. Resolve only subordinate flows belonging to the selected outcome, such as combat and prize resolution within `NavalContact` or authored follow-up content within `AuthoredEvent`. Schedule any triggered petition or consequential/mechanical dialogue as pending `CrewPolitics` rather than resolving it in this Watch.
11. Record the completed Watch and check transitions.

### 9.2 Exactly-One-Outcome Boundary

A Watch resolves only its selected primary outcome; no primary Watch outcome can be nested inside another. Outcome-specific subordinate steps, such as authored branches within `AuthoredEvent` or combat and prize resolution within `NavalContact`, remain part of the selected outcome. Any follow-up that qualifies as another primary outcome is scheduled for a later eligible Watch.

`QuietCommand`, `SystemicObservation`, `AuthoredEvent`, and `NavalContact` can never resolve consequential `CrewPolitics` inside themselves. If crew reactions or another selected outcome trigger a petition, formal challenge, or consequential/mechanical dialogue, the game records pending `CrewPolitics`; the next eligible Watch selects that primary outcome before normal weighted scheduling.

A conversation presented or inspected during another Watch outcome must be strictly non-consequential. It cannot change resources, facts, relationships, grievances, promises, votes, commands, or time. It may only present information already available to the player.

### 9.3 Captain Command Actions

When the pacing scheduler selects `QuietCommand`, the player may deliberately create opportunities rather than only react to authored events:

- Search for a sail
- Shadow a trade route
- Investigate a wreck or coast
- Attempt repairs at sea
- Change pace or heading
- Drill gun crews
- Rest exhausted hands
- Schedule a conversation with a named crew member
- Schedule a response to a known grievance
- Inspect stores or accounts

The player may execute one legal command or choose `EndWatch`. During `QuietCommand`, `InitiateCrewConversation` schedules pending `CrewPolitics`; it does not resolve consequential dialogue in the current Watch. Mechanically consequential command actions are bounded to that one `QuietCommand` outcome to prevent infinite relationship or resource farming. Viewing records and non-mechanical dialogue history is unrestricted and non-consequential.

### 9.4 Event Selection Contract

The event selector runs only after the pacing scheduler selects `AuthoredEvent`. It selects authored content for that outcome and does not require an event every Watch.

An event is eligible based on structured requirements:

- Region and route tags
- Voyage objective
- Current Watch and weather
- Ship and resource thresholds
- Named crew availability
- Existing memories, promises, and grievances
- Previous event-chain state
- Cooldowns and repetition limits
- Crown Pressure stage

The selector chooses only among eligible authored definitions. The selected event may be parameterized with current characters, resources, or targets, but its possible mechanical effects are defined before runtime.

## 10. Event Card Flow

Voyage event cards are procedural prompts, not collectible deck cards.

Each definition contains:

- Stable ID
- Eligibility conditions
- Weight and cooldown information
- Situation facts
- Required participants
- Two to five authored options
- Exact mechanical effects or effect formulas
- Information visibility rules
- Follow-up triggers
- Memory and grievance tags
- Optional narration slots

Resolution flow:

1. Select definition.
2. Bind eligible participants and contextual values.
3. Remove options invalid in the current state.
4. Guarantee at least one legal option.
5. Player chooses.
6. Validate choice again against current state.
7. Apply effects.
8. Emit domain events.
9. Schedule follow-up content; never resolve a second primary Watch outcome inside this `AuthoredEvent`.

## 11. Naval Contact Flow

Not every sighted vessel becomes combat.

```mermaid
flowchart TD
    Sight["Contact sighted"] --> Identify["Estimate flag, class, speed, guns, cargo"]
    Identify --> Decision{"Captain's order"}
    Decision --> Avoid["Avoid or conceal"]
    Decision --> Shadow["Shadow and gather information"]
    Decision --> Signal["Signal, bluff, or show colors"]
    Decision --> Chase["Begin pursuit"]
    Decision --> Attack["Engage immediately"]
    Shadow --> Identify
    Signal --> Yield{"Target reaction"}
    Yield -->|submits| Prize["Prize flow"]
    Yield -->|flees| Chase
    Yield -->|fights| Setup["Combat setup"]
    Chase --> ChaseResult{"Pursuit result"}
    ChaseResult -->|caught| Setup
    ChaseResult -->|lost| End["Contact ends"]
    ChaseResult -->|player breaks off| End
    Attack --> Setup
    Avoid --> End
```

Contact decisions affect Courage, Fortune, provisions, time, and officer attitudes even when no battle occurs.

## 12. Card-Based Naval Combat Flow

```mermaid
flowchart TD
    Setup["Create battle state<br/>weather, range, position, decks"] --> Intent["Reveal enemy intent"]
    Intent --> Upkeep["Resolve start-of-turn conditions"]
    Upkeep --> Draw["Draw combat hand and restore Command"]
    Draw --> Orders["Play and order valid cards"]
    Orders --> Commit["Commit turn"]
    Commit --> Resolve["Resolve orders by timing and position"]
    Resolve --> Damage["Apply hull, rigging, crew, powder, resolve changes"]
    Damage --> EndCheck{"Battle end condition?"}
    EndCheck -->|none| Intent
    EndCheck -->|enemy surrenders| Capture["Capture and prize flow"]
    EndCheck -->|enemy boarded| Capture
    EndCheck -->|enemy sinks| ScantLoot["Limited salvage and aftermath"]
    EndCheck -->|player escapes| Aftermath["Battle aftermath"]
    EndCheck -->|enemy escapes| Aftermath
    EndCheck -->|player surrenders| Concession["Lose cargo/equipment; run continues"]
    EndCheck -->|player Hull is zero| Loss["LOSS: ship sinks"]
    Capture --> Aftermath
    ScantLoot --> Aftermath
    Concession --> Aftermath
```

### 12.1 Battle State

Player ship:

- Hull
- Rigging
- Crew Readiness
- Powder
- Position advantage
- Range band
- Temporary conditions
- Draw pile, hand, discard, and exhaust zones

Enemy ship:

- Hull
- Rigging
- Crew capability
- Resolve
- Position advantage
- Range band
- Intent and behavior profile

Environment:

- Wind and weather
- Shoals, coast, darkness, or convoy context
- Escape directions

### 12.2 Range Bands

- `Chase`: sail handling, pursuit, escape, and long positioning.
- `Gun Range`: broadside, chain shot, grapeshot, warning fire, and raking setup.
- `Alongside`: grappling, repelling boarders, close fire, and boarding.

### 12.3 Position Track

Position is a shared advantage track rather than a spatial grid. It controls:

- Accuracy
- Initiative or order timing
- Ability to change range
- Escape chance
- Access to raking attacks
- Safety of boarding attempts

### 12.4 Combat Deck Sources

The deck is assembled from:

- Universal captain orders
- Ship frame
- Installed guns and equipment
- Named crew specialists
- Active Articles
- Captain background
- Run upgrades and training
- Temporary damage, fatigue, or opportunity cards

When a named specialist is injured, absent, disloyal, or reassigned, their signature cards may become weakened, costly, unavailable, or replaced by degraded versions.

### 12.5 Combat Deck Progression

Deck changes occur at explicit reward or management boundaries:

1. A battle, training action, officer event, equipment installation, or Article creates a card offer.
2. The player may add one offered card or decline when the source permits.
3. Port services, officer training, and rare events may upgrade or remove cards.
4. Equipment cards remain linked to installed equipment.
5. Officer cards remain linked to the officer's availability and political cooperation.
6. Temporary damage and fatigue cards are removed only by their stated recovery conditions.
7. Replacing the flagship rebuilds the deck from compatible retained sources and presents all resulting changes before departure.

The combat deck is persistent during a run. Voyage event cards and dialogue options never enter it.

### 12.6 Battle Outcomes

Only one combat result ends the run: player Hull reaches zero and the ship sinks.

Other negative outcomes continue the run:

- Player retreats with damage
- Enemy escapes
- Player voluntarily surrenders
- Player is forced to concede cargo or equipment
- Boarding fails and the ships disengage
- Heavy casualties create political consequences

If a boarding defeat would logically capture the player, it resolves as forced concession, ransom, escape, or loss of prize. It is not a third game-over state.

## 13. Battle Aftermath Flow

1. Record casualties, injuries, ammunition, and system damage.
2. Determine whether a prize or salvage exists.
3. Resolve immediate medical and damage-control choices.
4. Update Courage, Fortune, Seamanship, and Fairness interpretations.
5. Update named relationships, promises, blame, and credit.
6. Resolve prize handling when applicable.
7. Add or remove temporary combat cards.
8. Return to the current Watch or route.

Battle aftermath emits normalized occurrence records for downstream systems.
Only normalized aftermath bridge records, not combat state unions or Prize Integrity, feed economy. Those records describe the completed consequence and
provenance; they do not give economy ownership of combat state. The compact
posting and lot rules are authoritative in the
[economy ledger contract](economy-ledger-contract.md).

## 14. Prize and Loot Flow

```mermaid
flowchart TD
    Prize["Enemy submits or is boarded"] --> Secure["Secure crew, cargo, documents, and equipment"]
    Secure --> Choice{"Disposition"}
    Choice --> Strip["Strip useful cargo and equipment"]
    Choice --> Keep["Keep as candidate flagship or prize vessel"]
    Choice --> Release["Release for reputation, leverage, or promise"]
    Choice --> Scuttle["Scuttle when strategically necessary"]
    Strip --> Ledger["Enter unliquidated value in company ledger"]
    Keep --> Ledger
    Release --> Consequence["Apply political and world consequences"]
    Scuttle --> Consequence
    Ledger --> Port["Carry risk until liquidation at port"]
    Port --> Sale["Sell cargo or vessel"]
    Sale --> Costs["Pay common costs, compensation, and debts"]
    Costs --> Shares["Divide value under Articles"]
    Shares --> Common["Update common stock"]
    Shares --> Captain["Update Captain's Share"]
    Shares --> Trust["Update Fairness and crew expectations"]
```

### 14.1 Loot Categories

- Immediately usable provisions, powder, medicine, and tools
- Equipment that may be installed or sold
- Cargo that must be carried and liquidated
- Coin or valuables
- Intelligence, charts, letters, and commissions
- Captured vessel value

### 14.2 Division Principle

The [economy ledger contract](economy-ledger-contract.md) is authoritative for
posting legality, conservation, lot and obligation backing, reserve routing,
and share arithmetic. The flow consumes the structural
`article_terms_snapshot` recorded for the division. Article adoption, categories, and conflicts remain incomplete and belong to the next Track A package; Week 2
does not define or simulate those later Article rules.

> **Article rules are written (added 2026-12-27).** "Remain incomplete" above describes Week 2. Adoption, categories and conflicts now stand in the [Articles contract](articles-contract.md); its numbers and texts are in `prototypes/articles/`.

Articles determine:

- Ordinary and officer shares
- Captain and quartermaster shares
- Injury compensation
- Common-stock reserve
- Rewards for first sighting or exceptional action
- Penalties for concealed loot

Fair division improves legitimacy. Skimming, concealment, favoritism, or changing rules after a prize may enrich the player but creates evidence-backed grievances.

### 14.3 Captain's Share

`Captain's Share` is the player's accumulated lawful personal stake after valid divisions. It is distinct from:

- Common stock
- Carried but unsold cargo
- Ship value
- Crew wages or shares
- Reputation

The player may spend personal share on bribes, private obligations, or special opportunities, delaying the win threshold in exchange for survival or leverage.

## 15. Articles Flow

Articles are persistent rule cards for the run.

They govern:

- Share distribution
- Injury compensation
- Discipline
- Authority in battle and outside battle
- Quartermaster powers
- Voting thresholds
- Rewards and prohibitions

```mermaid
flowchart TD
    Trigger["New company, grievance, event, or port opportunity"] --> Proposal["Article proposal becomes eligible"]
    Proposal --> Debate["Named officers state positions"]
    Debate --> Captain["Captain supports, opposes, or amends"]
    Captain --> Vote["Crew vote"]
    Vote -->|passes| Active["Add, replace, or amend Article card"]
    Vote -->|fails| Rejected["Record positions and consequences"]
    Active --> Rules["Future events, shares, cards, and votes use new rule"]
```

The captain cannot silently rewrite Articles. A named breach first records an
occurrence-specific violation fact under the [Articles contract](articles-contract.md).
Politics derives observation receipts, player exposure, and any later grievance
or challenge separately; the breach does not create those consequences directly.

### 15.1 Week 3 Article authority and consumer leases

The [Articles contract](articles-contract.md) is authoritative for the five
categories, complete-set conflict/replacement rules, cooldown, typed hooks,
violation evidence, and immutable consumer projections. Founding installs one
Article per category atomically. Later changes resolve only through the separate
deterministic Article yes/no vote at origin or port `CrewPolitics`; that vote is
not the captaincy challenge resolver and cannot emit `deposed_by_vote`.
An accepted amendment creates and inserts its next canonical snapshot in the
same transaction as `ArticleBallotResolved`, `ArticleInstanceAdopted`, and
`ArticleSetChanged`; it reuses the canonical Article ballot resolver's proposal,
port, cooldown, lineage, electorate, and pre-proposal-threshold guards. A future
snapshot is not preinstalled in runtime state.
Every resolved hook is bound to its locked definition payload and zero hook
index, category order fixes the ordered instance IDs, and each semantic term
source must name its owning hook.

Prize-secure/open-account captures one economy projection for the life of that
account. Formal-challenge activation captures one politics projection through
combat deferral, resume, electorate lock, and resolution. A later Article
revision affects only a later boundary and never rewrites either open lease.
Account division and every post-activation challenge transition first
recompute their projection from the exact locked snapshot/context and verify
the boundary-time registry binding; a changed lease rejects atomically.
Roster membership remains explicit boundary input rather than Article content;
the activation lease stores the validated weighted roster, and resolution derives
totals from one ballot per named voter plus one aggregate ballot per cohort.
Each challenge transition also rebinds roster authority and identity roles.

> **Two foundation rules for these leases (added 2026-12-26).** *Account:* a prize is not the only thing that opens one. The first prize, cargo or wage does, and cargo or a hull left unsold after a division opens the next one at once; equipment in the hold opens none until it is sold (`share_blocks.account_rule` in `prototypes/foundation/economy.json`). *Challenge:* only the terms stay locked. When a delayed vote is taken, the roster and the weights are rebuilt from the living named crew on duty and the present Crew (`challenge` in `prototypes/foundation/politics.json`; [Articles contract](articles-contract.md), section 9.1).

### 15.2 Ship Development Flow

The ship is a persistent run entity rather than a replaceable health bar:

1. Damage and temporary conditions survive battle.
2. At-sea actions can stabilize but rarely perform complete repairs.
3. Ports expose services based on local capability and political access.
4. Equipment installation changes ship attributes and combat-card sources.
5. Major refits consume time, increasing Crown Pressure and allowing political events to advance.
6. An eligible captured vessel may be evaluated as a replacement flagship.
7. Changing flagship requires crew approval when Articles or risk make it a company-level decision.
8. Compatible equipment, cargo capacity, crew requirements, and deck changes are resolved atomically.

Whether the full release supports commanding multiple permanent vessels remains an open scope decision. The core flow requires only one active player flagship.

### 15.3 Crew Roster and Office Flow

1. Ordinary casualties reduce Crew Count and relevant station capability.
2. Named characters may become healthy, wounded, incapacitated, missing, or dead.
3. A vacant specialist role removes or degrades its mechanical contributions.
4. Ports, rescued captives, prizes, and events can provide recruits.
5. The captain may recommend appointments, but elected offices follow active Articles.
6. Appointing, passing over, or dismissing a named character changes political relationships.
7. A replacement inherits the office's responsibilities but not the predecessor's memories, loyalties, or signature abilities.
8. Crew composition influences event eligibility, boarding strength, repair capacity, and vote blocs.

## 16. Crew Model

The [crew-politics contract](crew-politics-contract.md) is authoritative for
fact instances, observation receipts, beliefs, directed relationships,
promises, grievances, intents, pending work, challenges, electorates, ballots,
and votes. These linked record types remain separate: narration and summaries
are projections, not substitute political state.

### 16.1 Four Legitimacy Pillars

- `Fairness`: fair shares, discipline, provisions, and observance of Articles.
- `Fortune`: prizes, wealth, opportunity, and momentum.
- `Courage`: willingness to face danger without wasting lives pointlessly.
- `Seamanship`: navigation, preparation, damage control, and competent command.

Overall Crew Confidence is a readable summary derived from these pillars, active grievances, recent outcomes, and influential character positions. It is not the sole political state.

### 16.2 Named Crew State

Each important crew member has:

- Role and mechanical capability
- Personal values
- Ambition and fear
- Relationship with the captain
- Relationships with other named crew
- Influence over one or more crew cohorts
- Observed facts
- Beliefs and rumors, which may be wrong
- Promises owed or received
- Grudges and unresolved grievances
- Current political intent
- Availability, injury, and assignment

Initial important characters:

- Elias Mercer: boatswain/quartermaster candidate; values Fairness and Seamanship.
- Gideon Shaw: master gunner and captaincy rival; values Courage and Fortune.
- Isaac Baptiste: barber-surgeon; values Fairness and crew welfare.
- Ansel Cole: carpenter; values Seamanship and preservation of the ship.
- Thomas Rooke: clerk; controls financial evidence, secrets, and records.

### 16.3 Crew Cohorts

Ordinary crew are represented in dynamic cohorts such as gun crews, deck hands, specialists, and recent recruits. Cohorts respond to relevant officers and experiences. They are not fixed ideological factions.

## 17. Crew Reaction Flow

```mermaid
flowchart TD
    Fact["Mechanical event creates facts"] --> Visibility["Determine who observed or learned each fact"]
    Visibility --> Interpret["Each relevant character interprets facts through values and memory"]
    Interpret --> Update["Update relation, belief, grievance, and intent"]
    Update --> Influence["Spread support, doubt, or rumor to connected cohorts"]
    Influence --> Standing["Recalculate legitimacy summary"]
    Standing --> Trigger{"Political threshold crossed?"}
    Trigger -->|no| Continue["Continue normal flow"]
    Trigger -->|private issue| Dialogue["Schedule private confrontation"]
    Trigger -->|shared grievance| Petition["Schedule quartermaster petition"]
    Trigger -->|organized opposition| Challenge["Schedule captaincy challenge"]
```

Character reactions occur after facts are mechanically resolved. During a Watch, political thresholds schedule pending `CrewPolitics`; they do not open dialogue, petitions, or challenges inside the current outcome. A narration system may explain reactions but does not decide their mechanical truth.

## 18. Dialogue Flow

The mechanical dialogue flow runs only as the selected `CrewPolitics` outcome or as a port political flow. It never runs consequentially inside another Watch outcome.

```mermaid
flowchart TD
    Start["Begin CrewPolitics outcome or port political flow"] --> Context["Collect shared facts, relationship, role, grievance, and current intent"]
    Context --> Options["Select valid authored dialogue intents"]
    Options --> Present["Present 2–5 contextual choices"]
    Present --> Choose["Player chooses"]
    Choose --> Effects["Apply explicit relationship, promise, grievance, or resource effects"]
    Effects --> Response["Render character response"]
    Response --> Memory["Record what was said, promised, admitted, or threatened"]
    Memory --> Followup{"Further decision required?"}
    Followup -->|yes| Options
    Followup -->|no| End["Return to port, Watch, or political flow"]
```

### 18.1 Dialogue Rules

- Player choices are authored and mechanically valid.
- Choices express intent such as reassure, promise, threaten, concede, lie, investigate, or defer.
- Promises create future obligations that can be fulfilled or broken.
- Characters may refuse, evade, expose contradictions, or end a conversation.
- Free text is not required for the core game.
- LLM narration, if later enabled, may phrase responses and reference memories but cannot add undisclosed effects.
- A consequential or otherwise mechanical conversation is a `CrewPolitics` outcome. A purely informational, non-consequential conversation selected as a primary presentation is a `SystemicObservation`; a nested inspection only presents information already available and creates no additional outcome.
- If `InitiateCrewConversation`, a crew reaction, or another outcome triggers consequential dialogue or a petition during a Watch, schedule it as pending `CrewPolitics` for the next eligible Watch before normal weighted scheduling.
- A same-Watch nested or inspection conversation outside `CrewPolitics` cannot change resources, facts, relationships, grievances, promises, votes, commands, or time. Browsing prior conversations is unrestricted and non-consequential.

## 19. Mutiny and Deposition Flow

```mermaid
flowchart TD
    Discontent["Accumulated discontent"] --> Whispers["Visible whispers and officer warnings"]
    Whispers --> Petition["Quartermaster presents a demand"]
    Petition --> Response{"Captain's response"}
    Response --> Resolve["Concede, compromise, invoke Articles, threaten, or refuse"]
    Resolve --> Check{"Grievance resolved?"}
    Check -->|yes| Cooldown["Opposition loses momentum"]
    Check -->|no| Rival["Influential rival organizes support"]
    Rival --> Challenge["Formal challenge under Articles"]
    Challenge --> LastActions["Final speeches, promises, evidence, or concessions"]
    LastActions --> Vote["Crew vote"]
    Vote -->|captain wins| Survive["Remain captain; consequences persist"]
    Vote -->|captain loses| Loss["LOSS: deposed by crew"]
```

### 19.1 Mutiny Guarantees

- Deposition is never an unexplained random roll.
- The player can see weak pillars, active grievances, influential opponents, and warning stages.
- Exact vote totals may remain uncertain until the vote.
- Battle temporarily grants the captain command authority; a formal vote resolves after immediate combat danger.
- Killing, marooning, bribing, or discrediting a rival may be available only when allowed by state and Articles. Such actions create proportional political and world consequences.
- Winning a challenge does not erase the underlying reasons for it.

Formal vote thresholds, eligible electorate weight, forecast bounds, and any
narrow resolution-time margin are deterministic and visible under the
[crew-politics contract](crew-politics-contract.md). Immediate combat danger
defers before electorate lock or margin consumption, and a completed tie
preserves the captain. Only a completed losing formal captaincy vote produces
`deposed_by_vote`.

## 20. Crown Pressure Flow

Crown Pressure is an escalating challenge clock, not a loss meter.

It rises through:

- Calendar advancement
- Notoriety
- Attacks on protected targets
- Broken pardons or public provocations
- Unresolved witnesses and informants

It changes:

- Naval patrol strength
- Port safety and service availability
- Informant and betrayal events
- Prices and bribe costs
- Pardon opportunities
- Route risk
- Final-voyage difficulty

At maximum pressure, the world becomes highly hostile but the run does not end automatically.

## 21. Settle Accounts and Final Voyage

### 21.1 Unlock Conditions

`Settle Accounts` becomes available when:

- Captain's Share reaches the current ambition threshold.
- The company can perform a valid division under active Articles.
- The ship can depart.
- No immediate unresolved battle or formal vote is active.

### 21.2 Commitment

The player may continue taking risks after unlocking settlement. Choosing `Settle Accounts` commits the run to its conclusion:

1. Liquidate eligible prizes.
2. Pay common obligations and injury compensation.
3. Divide the company account.
4. Resolve objections and promises.
5. Choose an available exit plan and route.
6. Lock the final-voyage content pool.

### 21.3 Final Voyage

The final voyage is procedural and uses normal systems at higher stakes:

- Route choice
- Crown patrols
- Informants or betrayed safe ports
- Weather and damage events
- Officer demands
- Optional final prize temptation
- Naval combat
- Final crew confidence test

No unique scripted boss is required.

### 21.4 Victory

The player wins when:

- The final destination or exit condition is reached.
- The player's ship has not sunk.
- The player remains captain.
- The final settlement remains valid.

Possible narrative presentations include retirement, flight to another sea, a legitimate new identity, or establishing a haven. These presentations do not change the core victory contract.

## 22. Loss and Non-Loss Contract

### 22.1 Loss: Sunk in Combat

Triggered only when player Hull reaches zero during an active naval battle.

### 22.2 Loss: Deposed by Crew

Triggered only when the player loses a formal captaincy vote or completed mutiny resolution.

### 22.3 States That Must Not Directly End the Run

- Hull damage from weather or events: cannot reduce Hull below one outside combat.
- Zero provisions: creates starvation, debt, desertion, forced route, or recovery events.
- Low operational crew: creates penalties and recovery options; it cannot silently become a third game over.
- Zero money or common stock: creates debt and constrained opportunities.
- Maximum Crown Pressure: creates severe pursuit and port restrictions.
- Player surrender in battle: causes concessions and political damage.
- Arrest, legal threats, or failed bribes: resolve as escape, debt, lost access, or events unless they culminate in one of the two defined losses.
- Failed objective: costs time, resources, standing, or opportunity.

Every resource-collapse state must have at least one costly recovery path to prevent soft locks.

## 23. End-of-Run Flow

1. Freeze final run state and event history.
2. Classify result: victory, sunk, or deposed.
3. Summarize decisive battles, relationships, promises, and Articles.
4. Update profile records and statistics.
5. Unlock eligible horizontal content.
6. Store seed and replay metadata.
7. Return to profile-level flow.

An LLM may later turn the structured history into a captain's log, but template generation must always be available.

## 24. Command Contract

Future UI, AI, CLI, and tests issue the same conceptual commands.

### Run Commands

- `StartRun`
- `ChooseCaptainDetail`
- `ChooseOriginOption`
- `AdoptStartingArticles`
- `CommitFinalVoyage`

### Port Commands

- `RepairShip`
- `BuySupply`
- `SellCargo`
- `InstallEquipment`
- `RecruitCrew`
- `TreatInjury`
- `GatherIntelligence`
- `ProposeArticle`
- `ChooseObjective`
- `ChooseRoute`
- `DepartPort`

### Voyage Commands

- `BeginWatch`
- `ChooseEventOption`
- `UseCaptainCommand`
- `ChangeCourse`
- `InitiateCrewConversation`

### Combat Commands

- `PlayCombatCard`
- `CommitCombatTurn`
- `AttemptEscape`
- `OfferOrDemandSurrender`
- `ConcedeBattle`
- `ChoosePrizeDisposition`

### Crew Commands

- `ChooseDialogueOption`
- `RespondToPetition`
- `MakePromise`
- `CallCompanyVote`
- `RespondToChallenge`

Commands request a transition. They do not guarantee success. Invalid commands return explicit rejection reasons and do not partially mutate state.

During a `QuietCommand` Watch, `InitiateCrewConversation` can schedule pending `CrewPolitics` but cannot open or resolve consequential dialogue in that Watch.

## 25. Domain Event Contract

Every successful transition emits facts that downstream systems can consume.

Event families:

- Run: `RunStarted`, `OriginResolved`, `FinalVoyageCommitted`, `RunEnded`
- World: `TimeAdvanced`, `PressureChanged`, `PortAccessChanged`
- Voyage: `WatchStarted`, `EventDrawn`, `OptionChosen`, `RouteProgressed`, `ArrivedAtPort`
- Ship: `HullChanged`, `RiggingChanged`, `EquipmentInstalled`, `SupplyConsumed`
- Combat: `CardPlayed`, `RangeChanged`, `PositionChanged`, `EnemyIntentRevealed`, `ShipSurrendered`, `ShipSunk`
- Economy: `PrizeSecured`, `CargoSold`, `AccountDivided`, `CaptainsShareChanged`
- Crew: `FactObserved`, `BeliefChanged`, `GrievanceAdded`, `PromiseMade`, `RelationshipChanged`, `PetitionRaised`, `VoteResolved`
- Content: `EventChainStarted`, `EventChainAdvanced`, `EventCooldownApplied`

These events are the shared input for presentation, logging, analytics, replay, character reaction, tutorials, achievements, and optional narration.

## 26. Deterministic Resolution Boundary

```mermaid
flowchart LR
    Input["Player or system command"] --> Validate["Validate against canonical state"]
    Validate -->|invalid| Reject["Return rejection; state unchanged"]
    Validate -->|valid| Random["Consume explicit seeded randomness when required"]
    Random --> Transition["Apply atomic state transition"]
    Transition --> Events["Emit structured domain events"]
    Events --> State["Persist new canonical state"]
    Events --> Presentation["UI, audio, logs, analytics"]
    Events --> Character["Crew interpretation and optional narration"]
```

Rules:

- Randomness is consumed only inside an accepted transition.
- Equivalent seed, content version, initial state, and command sequence produce equivalent results.
- Presentation failure cannot roll back or alter mechanical resolution.
- Optional narration failure falls back to authored templates.
- Multi-step resolutions either complete atomically or stop at a documented decision boundary.

## 27. Save and Resume Boundaries

The game may autosave after stable boundaries:

- Origin choice resolved
- Port action resolved
- Route committed
- Event option resolved
- Combat turn fully resolved
- Battle aftermath resolved
- Dialogue choice resolved
- Vote resolved
- Final voyage committed

The active run uses a resumable autosave. Quitting and resuming is allowed; rewinding to an earlier decision is not part of the default flow. Exact save format and anti-save-scumming policy are implementation decisions downstream of this contract.

## 28. System Dependency Map

```mermaid
flowchart TD
    Rules["Canonical rules and state transitions"] --> Voyage["Voyage system"]
    Rules --> Combat["Combat system"]
    Rules --> Crew["Crew politics"]
    Rules --> Economy["Prize and share economy"]
    Rules --> World["Map, ports, and pressure"]
    Voyage --> History["Structured run history"]
    Combat --> History
    Crew --> History
    Economy --> History
    World --> History
    History --> Algorithms["Selection, utility, balance, replay"]
    History --> UI["2D presentation and interaction"]
    History --> Narration["Templates and optional LLM"]
    History --> Save["Persistence"]
```

The downstream order is intentional: rules first, algorithms second, interface and narration afterward.

## 29. Headless Full-Flow Acceptance Scenario

Before production UI or LLM work begins, a headless build must support this complete scenario:

1. Start a seeded run.
2. Resolve the procedural origin and adopt Articles.
3. Enter Nassau and buy supplies.
4. Select a route and leave port.
5. Resolve several Watch outcomes across the authoritative outcome types.
6. During `QuietCommand`, initiate a crew conversation and verify that it schedules pending `CrewPolitics` without resolving dialogue.
7. On the next eligible Watch, resolve that `CrewPolitics` outcome before normal weighted scheduling.
8. Sight, pursue, and fight a ship with combat cards.
9. Survive and capture a prize.
10. Return to port, sell cargo, and divide shares.
11. Observe a crew reaction schedule a petition, then resolve it as the next eligible Watch's `CrewPolitics` outcome.
12. Repeat voyages until `Settle Accounts` unlocks.
13. Commit and complete a final voyage.
14. Produce a structured run summary.

Alternate automated scenarios must prove:

- Hull reaches zero in battle and produces the sunk loss.
- A grievance escalates into a vote and produces the deposed loss.
- Resource collapse produces a recovery path rather than a third loss or soft lock.
- The same seed and command sequence reproduce the same result.

## 30. Design Decisions Still Requiring Approval

The flow is complete, but these tuning and scope decisions remain deliberately open:

1. Target duration of a successful run.
2. Number and geographic extent of regions in the first release.
3. Exact captain-action allowance per port call.
4. Whether captured vessels can form a fleet or only replace the flagship.
5. Exact meta-progression model and difficulty ladder.
6. Visibility of numerical relationship and vote information.
7. Whether default runs are strict ironman or allow optional rollback accessibility settings.
8. Initial content volume for cards, events, enemies, ports, and named crew.

These decisions should be resolved one at a time. None requires choosing UI technology, an LLM provider, or a balancing algorithm first.
