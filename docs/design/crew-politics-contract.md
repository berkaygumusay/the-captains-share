# Crew Politics Contract

> **Where the current numbers live (added 2026-12-26).** The rules below stay frozen. Facts, trust, grievances, vote thresholds and the challenge cadence live in `prototypes/foundation/politics.json`, explained in `docs/foundation/04-ekonomi-siyaset-baski.md`. Where a `[T]` value, a name or an added rule differs, the foundation layer wins; no `[P]` rule changes. File owners are listed in `docs/foundation/00-omurga.md`, section 2.
>
> **A delayed vote counts the people of the day (added 2026-12-26).** Activation locks the Article terms, not the people. When the vote is taken, the voter roster, the cohort weights and the eligible weight are rebuilt from the living named crew who are on duty and from the Crew of that moment (`ship.crew`, the hands who sail a prize included), and the rebuilt roster is written into the challenge record. The lease of the last section below therefore preserves the terms and their registry binding; its roster is the list of the day of activation. A roster rebuilt in this way is no lease mutation. The rule is `challenge` in `prototypes/foundation/politics.json`, told in section 9.1 of the [Articles contract](articles-contract.md).
>
> **"Port-only" means the M0 prototype (added 2026-12-27).** Where the text below lets `CrewPolitics` and consequential dialogue happen only at port, it describes the Week 2 fixtures. In the game crew politics also takes about a fifth of the Watches at sea: `watch_scheduler` in `prototypes/foundation/voyage.json`.

## Authority and boundary

Crew politics is a deterministic prototype projection over ordered combat events, economy-emitted facts, and local politics facts. Ordered occurrences, never projection summaries, are authoritative. The politics layer may emit consequences only through `CrewPolitics` at port; it has no backend, Godot, LLM, or combat authority. It consumes the four legitimacy pillars, named crew and cohorts, pending `CrewPolitics`, and the product two-loss contract.

Repository verification derives its source catalog from the ordered combat fixtures and validated economy-emitted facts. It never copies normalized occurrences out of the politics fixture being checked. Politics-local occurrences are admitted only through closed fact definitions and must resolve their causation to the corresponding promise or grievance history.

## Facts, observation, and belief

A `PoliticalFactInstance` is one occurrence. It has a unique instance ID, semantic fact ID, source system/event/sequence, Watch, actor, subject, severity, interpretation, visibility rule, witnesses, and causation ID. Two occurrences may share a semantic fact ID; they may not share an instance ID.

An `ObservationReceipt` records fact instance, observer, channel (`direct`, `report`, `record`, or `rumor`), delivery Watch, source, player visibility, and fidelity. `(fact_instance_id, observer_id)` is unique. A rumor input names the delivering crew source and carries the complete fact/observer/source/fidelity/typed-claim receipt payload; the captain is not a rumor source. The closed `belief.rumor.fidelity` formula sets confidence to `clamp(fidelity, 0, 100)` and binds the belief proposition to that receipt's typed claim. Rumor is never canonical grievance evidence.

Observer eligibility and player exposure are separate derivations. Occurrence visibility decides which named observer may receive a direct/report/record receipt; a legitimate private crew receipt need not be player-visible. Player exposure follows its own closed rule, so hidden canonical crew evidence remains political state without leaking into the captain's explanation.

A report is propagation, not direct observation. Its named reporter must hold an earlier canonical receipt for the same fact occurrence, and the report records that source receipt explicitly. The recipient may be a nonwitness because eligibility comes from the valid report chain, not the original witnesses-only rule.

A `BeliefRecord` holds an observer, typed proposition, integer confidence in `0..100`, stance, supporting and contradicting receipt IDs, update rule, and before/after audit. Negative confidence is invalid; rejection belongs in the stance, not the magnitude. A wrong belief is legal: belief is not canonical fact authority.

Directed relationships hold trust, debt, fear, and closeness as integers in `-5..5`. Debt is directed: positive means the captain owes the member and negative means the member owes the captain. Legitimacy independently holds Fairness, Fortune, Courage, and Seamanship as integers in `-5..5`. Overall confidence is a UI projection, not an authoritative fifth pillar.

## Promises and grievances

A promise follows `offered → active → fulfilled | breached | released`. It requires owner, beneficiary, demand/effect, created/deadline Watch, evidence, stage, and complete history. A missed deadline emits exactly one breach fact and never silently changes a grievance.

The breach fact is a politics-local `PromiseBreached` occurrence bound one-to-one to the exact `active → breached` deadline history event: event ID, sequence, Watch, owner/beneficiary, occurrence ID, and promise causation must all agree. Combat or economy facts cannot stand in for breach causation.

Grievance severity is a magnitude from 1 through 5. It is distinct from lifecycle stage: `forming`, `petition_pending`, `presented`, `deferred`, `resolved`, `withdrawn`, or `escalated`. Every grievance records definition, owner, target, occurrence-specific canonical evidence, demand, severity, stage, created/deadline Watch, supporters, repeat/merge key, resolution paths, and history. Repeat keys merge repeated presentations without erasing occurrences. Terminal history remains auditable.

Deadline escalation is append-only. In locked grievance 002, the existing severity-2 `forming` record becomes severity 3 and appends the legal `forming → petition_pending` transition at Watch 6; the deadline tick cannot replace or synthesize earlier history.

## Intent, scheduling, and challenge

Intent is closed to `observe`, `seek_private_answer`, `raise_petition`, `organize_support`, `call_challenge`, `support_captain`, `support_challenger`, and `stand_down`. Intent schedules work; it never resolves a vote or loss. Pending politics records source, kind, created/earliest Watch, priority, and uses stable ID as its final ordering tie-break.

Pending priority is a bounded integer. Its source resolves to a promise, grievance, intent, or challenge authority; when sourced by intent, intent and pending item reference each other and the intent's creation Watch cannot follow the pending creation/earliest boundary.

Source authority is kind-compatible, not merely ID-valid. Promise deadlines source promises; grievance deadlines source grievances; petition and private-answer work source the grievance or the matching closed intent. Challenge creation may source either the challenge or a mutually scheduled `call_challenge` intent, while vote and resume work require challenge authority. Authority IDs are disjoint across these types.

A challenge follows `warning → organizing → challenge_pending → active → electorate_locked → resolved`, with `active → deferred_for_combat → active`. Only an active formal challenge with an Article terms snapshot may lock the electorate.

Activation and all later challenge stages require a nonempty Article snapshot ID and closed snapshot content. Merely matching two null or empty IDs grants no authority to lock an electorate or depose the captain.

Immediate combat danger is an authoritative boolean on the accepted pre-lock input and is checked atomically before lock. `true` changes `active` to `deferred_for_combat` and derives the next-eligible resume record; no snapshot, ballot, contribution, resolution, or margin exists. Repeated danger while deferred is a no-op. Combat end resumes at the next eligible boundary, and each accepted defer/resume appends exactly one history event. Lock and resolution form one prototype boundary, so combat cannot interleave after lock. Winning never erases grievances.

## Electorate, appraisal, and ballots

The accepted formal-vote input carries the complete pre-lock roster: eligible named voters and cohort members/counts, status, Article eligibility, weight, exclusions, Article snapshot authority, and stable membership order. Each ballot/member weight is an integer in `1..64`, and total electorate weight is an integer in `1..256`. The electorate snapshot, membership proof, and eligible weight are derived from that input. A named voter cannot also be in a cohort. Dead, missing, incapacitated, and otherwise ineligible members are excluded. Locked eligible weight equals ballot weight.

Each contribution is recomputed from a closed appraisal rule: rule ID, priority, source layer/predicate, signed integer value or formula in `-5..5`, visibility, repeat/stack key, and the same `-5..5` clamp. Positive supports captain; negative supports challenger. The raw base score is accumulated in stable priority/rule/contribution-ID order with signed-64 overflow rejection on every addition. Only after the complete raw sum succeeds is the canonical base clamped to `-20..20`. Authored totals are expected output only and cannot become authority.

The closed `appraisal.relationship_trust` rule reads the directed voter's relationship to the captain. Its source must be the unique `RelationshipRecord` whose `from_id` is the ballot voter and `to_id` is the challenged captain; its value is that record's integer `trust`, clamped to `-5..5`. Golden ballot fixtures use this source-derived rule for their locked bases. Fixture identity and authored contribution values are never scoring authority.

Scores at least 3 are definite captain; scores at most -3 are definite challenger; -2 through 2 are marginal. The accepted resolution input names the margin stream, starting cursor, and stable ballot-ordered draws; complete margin records and cursor provenance derive from it. Only a marginal ballot consumes exactly one fixture margin in -1 through 1, at accepted resolution, in ballot stable-ID order. Non-marginal and deferred ballots consume none. Production RNG or hashing remains Track B.

A marginal final score at least 1 supports captain; otherwise it supports challenger. Abstention does not exist. Forecast bands are:

- `captain_min = definite_captain`
- `captain_max = definite_captain + marginal`
- `challenger_min = definite_challenger`
- `challenger_max = definite_challenger + marginal`

The default challenge requires a strict challenger majority. Ties preserve the captain.

## Loss and explanation

Only a completed losing formal vote emits `run_loss: true` with `loss_reason: deposed_by_vote`. Every other politics output emits `false/null`. Politics can never emit `sunk_in_combat`.

Consequential dialogue stays `CrewPolitics`/port-only. Its template explanation derives only from visible sources, contribution lines, grievance deadlines and paths, forecast bands, electorate exclusions, margin provenance, and resolution. Optional LLM prose is unparsed, outside state and hashes, and fallback-only; the deterministic template always remains available.

## Normalization bridge

The ordered `OutcomeSelected(player_escape)` occurrence in combat fixture 002 deterministically derives the normalized semantic fact `AftermathRetreatRecorded`. That occurrence is the authoritative source for grievance fixture 003. The bridge does not alter Week 1 combat artifacts.

Every economy occurrence consumed by politics requires its own closed version-1 normalization entry. Week 2 locks entries for economy fixture 001's prize-source and division facts and economy fixture 004's injury-claim and compensation-paid facts. Each entry identifies the exact source fixture, fixture ID, fact-instance ID, semantic fact, and payload predicate, then declares a field rule for every political occurrence field: occurrence ID, semantic ID, source system/event/sequence, Watch, actor, subject, severity, interpretation, visibility/witnesses, and causation. A field rule is either a source mapping or an explicit constant; visibility alone uses the closed boolean mapping `true → public`, `false → record_only`.

The validator may derive an economy occurrence only by executing that entry against exactly one matching emitted fact. It does not supply generic Watch, captain actor, severity, subject, witness, or prose defaults. A consumed economy fact with no entry, a source mutation that breaks the exact match, or a mapping mutation is rejected with a stable normalization diagnostic.

## Week 3 Article projection and violation overlay

The [Articles contract](articles-contract.md) owns the canonical Article-set
snapshot and typed governance hooks. At formal-challenge activation, its pure
adapter returns exactly the existing Week 2 three-key terms object: authored
legacy `id`, `electorate_rule`, and `majority_rule`. It contains rules, never
named voters or cohort members. The complete pre-lock roster still derives at
the existing politics boundary, and electorate conservation remains a hard
guard. The activation input carries that closed, disjoint named/cohort roster;
the challenge lease preserves it and its recomputed eligible weight. Resolution
must supply one ordered ballot per eligible named voter and one aggregate ballot
per eligible cohort. Cohort weight is recomputed from its listed members, and
eligible/challenger totals derive from those ballots rather than authored totals.
Activation binds the challenge, boundary occurrence, captured Watch, Article
snapshot, revision, and complete projection context. Before resolution, the
adapter recomputes the three-key projection from that locked snapshot/context,
requires the activation-time registry binding, and revalidates the roster's
Article authority and disjoint identity roles; any lease mutation rejects
without state, event, or registry change. That immutable projection survives
`deferred_for_combat → active → electorate_locked → resolved`; a later Article
change cannot rewrite it, and an active challenge blocks an Article ballot.

Week 3 also defines a closed `ArticleViolationOccurrenceV1 →
PoliticalFactInstanceV2` overlay whose source catalog admits `articles`. It is
separate from, and does not mutate or claim compatibility with, the locked Week
2 `politics-rules.json` version-1 normalization catalog. Observation receipts
and player exposure validate as separate derivations. A direct receipt names the
fact actor as its source; a record-only receipt names the source event, preserving
the locked Week 2 receipt-source rule. A typed restitution
demand is evidence only: normalization creates no grievance, ledger obligation,
pending challenge, resolved vote, or loss. Permitted actions and hard-guard
rejections emit no violation occurrence.

The Article adoption/amendment vote is a separate deterministic yes/no process.
It never calls this contract's captaincy challenge resolver, consumes no margin
stream, and cannot depose the captain. Only a completed losing formal captaincy
vote may produce `deposed_by_vote`.
