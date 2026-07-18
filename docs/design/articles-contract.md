# Articles Contract

Status: M0 Week 3 Track A item 5 contract. This document closes the Article
vocabulary and validation boundary; it does not implement runtime Article state.

## Authority and product boundary

Articles are persistent constitutional cards for one run. They consume the
procedural-origin and port/CrewPolitics surfaces in the game-flow specification
and project into the already-closed Week 2 economy and politics snapshot shapes.
This package does not add, rename, merge, or reinterpret any Week 1 or Week 2
field. In particular, the existing `source_article_id` remains opaque
compatibility provenance.

Week 3 closes only Track A item 5. M0, Track A items 6–7, Tracks B–D, M1,
backend, Godot, production Articles, the 1.0 catalog, balance, accessibility,
usability, and human evidence remain incomplete. The ten definitions in the
prototype are validation evidence, not the production floor of 20 or target of
27 Articles.

## Identity and the five-category invariant

The canonical category order is:

1. `prize_and_common_stock`
2. `welfare_and_compensation`
3. `offices_and_votes`
4. `command_and_ship`
5. `conduct_and_discipline`

There are exactly five categories. After founding bootstrap, exactly one
immutable Article instance occupies each category. Repeal-to-empty, a sixth
category, an unknown category, and two active instances in one category reject.
The complete ordered five-instance set is the validation unit.

A definition describes authored content. An instance records the adopted
definition. A revision records the authoritative five-instance set plus its
cooldowns and last-resolved port calls. A snapshot leases one revision to a
consumer. Definition, instance, Article-set revision, snapshot, transaction,
vote, ballot, fact, and term-source IDs are distinct stable opaque identities.
No ID is derived from display copy or reused between those namespaces.

Category ownership is exclusive. `economy.reserve_rule` belongs only to
`prize_and_common_stock`; `economy.injury_compensation_rule` only to
`welfare_and_compensation`; `politics.electorate_rule` only to
`offices_and_votes`; `command.flagship_change_rule` only to `command_and_ship`;
and `conduct.discipline_rule` only to `conduct_and_discipline`. One occupied
category therefore supplies exactly one active writer to its typed hook.
Definitions may not write foreign-category hooks.

## Founding bootstrap and changes

Founding bootstrap atomically installs the five baseline definitions in
canonical category order. It has no contingent vote and therefore cannot leave
the run with an empty category or soft-lock the origin. Optional origin
alternatives and every later change use the separate deterministic Article vote.

Change kind is closed:

- `adoption` fills a baseline category during founding bootstrap.
- `amendment` selects a complete same-lineage successor definition.
- `replacement` selects a complete different-lineage definition.

No change is a partial patch. A proposal supplies a complete prospective
definition and the validator constructs the complete prospective five-Article
set before accepting it.

Proposal phases are `eligible`, `drafted`, `debated`, `ballot_ready`, `passed`,
`failed`, and `withdrawn`. Only these transitions exist:

- `eligible → drafted`
- `drafted → debated | withdrawn`
- `debated → ballot_ready | withdrawn`
- `ballot_ready → passed | failed`

Debate and vote resolve only on `origin` bootstrap or
`port_crew_politics`. Sea events may unlock or schedule a proposal but cannot
debate or resolve it, and an Article vote cannot be a nested second Watch
outcome.

## Electorate and passage

The Article vote is a deterministic yes/no vote distinct from the captaincy
challenge resolver. It never calls that resolver, consumes a margin or RNG
stream, or emits `deposed_by_vote`. Every eligible ballot is exactly `yes` or
`no`; abstention does not exist. The default `strict_yes` threshold passes only
when `yes_weight > no_weight`, so a tie fails. `two_thirds_yes` is the available
stricter governance threshold. An Article may make passage stricter, never
weaker than strict yes.

The pre-proposal governance projection supplies electorate and threshold. A
proposed governance Article never supplies the threshold used to enact itself.
The electorate input reuses Week 2's disjoint named/cohort membership proof:
there is one ballot per eligible named voter and one aggregate ballot per
eligible cohort, cohort weight is recomputed from its listed eligible members,
and no voter appears in both sets. Weights are integers from 1 through 64 and
total eligible electorate is 1 through 256.

Pass and fail are atomic outcomes. A valid passed ballot replaces exactly one
category instance and commits the complete prospective set. A valid failed
ballot leaves all five instances unchanged. Both outcomes create exactly one new
`ArticleSetRevisionV1` and `revision_id`, because cooldown and
`last_resolved_port_call_id` are authoritative revision state. At most one
Article ballot resolves in one port call.

Every resolved valid Article ballot starts a three-completed-Watch cooldown for
its category. A vote resolved at Watch 6 rejects another vote in that category at
Watch 8 and becomes eligible at Watch 9. An unresolved Article proposal blocks
another Article ballot. A captaincy challenge at `challenge_pending`, `active`,
`deferred_for_combat`, or `electorate_locked` also blocks one.

## Complete-set validation and conflict matrix

There is no last-write-wins, load-order, textual-specificity, or priority
winner. Validation evaluates all five prospective instances and all their
capabilities, then either commits the entire revision or rejects it. Hook writes,
category occupancy, cooldown, proposal state, lineage, and the conflict matrix
are part of that one decision.

The prototype contains exactly ten definitions, two in each category. Its
10×10 conflict matrix has every definition ID on both axes, is symmetric, uses
`self` on every diagonal cell, and uses only `compatible` or `incompatible`
off-diagonal. The matrix is explicit evidence: omission does not imply
compatibility. A definition's `hook_id` plus typed `hook_value` is its complete
capability declaration. Arbitrary JSON paths, expressions, scripts, generic
patch operations, and direct mutation of consumer state are forbidden.

## Enforcement and violation facts

Enforcement is exactly `hard_guard` or `breachable`. Product invariants, ledger
conservation and stage order, locked snapshots, electorate conservation,
combat-danger deferral, combat queue and outcome order, and the two-loss rule
are always hard guards regardless of authored Article content.

A hard-guard rejection is pure: it changes no domain state, Article-set
revision, Watch, pending work, event sequence, consumer state, or RNG cursor.
It emits diagnostics only. A hard guard has no authored violation action because
the prohibited transition never occurs.

A breach can occur only through a named authored `violation_action` on a
`breachable` definition. Each occurrence emits exactly one
`ArticleViolationRecorded` fact containing:

- `fact_instance_id`
- `article_instance_id`
- `definition_id`
- `action_id`
- `actor_id`
- `subject_id`
- `watch`
- `severity`
- `visibility_rule`
- `causation_id`

The fact is occurrence-specific and applies the authored visibility rule. It
does not directly create a grievance, schedule a challenge, resolve a vote,
rewrite a snapshot, or set a loss. Observation receipts and player exposure are
separate derivations.

Only `sunk_in_combat` and `deposed_by_vote` end a run. Every Article fixture must
therefore carry `run_loss:false` and `loss_reason:null`.

## Revisions, snapshots, and projections

`ArticleSetSnapshotV1` contains exactly a separate opaque `snapshot_id`, its
`revision_id`, and five `ordered_articles` in canonical category order. Each
ordered entry carries `article_instance_id`, `definition_id`, and `category`.
The Article-set snapshot, economy projection, and politics projection use
separate opaque IDs in separate namespaces. Their binding is explicit; one ID
may never stand for different structural content.

Economy terms lease at prize-secure/open-account and remain locked through
division. The economy projection returns exactly `snapshot_id`,
`source_article_id`, `reserve_rule`, ordered `claimants`, and `vote_override`.
`vote_override` is always null in Week 3. Politics terms lease when a challenge
activates and remain locked through combat deferral/resume and resolution. The
politics projection returns exactly `id`, `electorate_rule`, and
`majority_rule`; roster membership derives at the existing Week 2 pre-lock
boundary and is not Article content.

Snapshot references bind by recursive structural equality, including object
keys, value types, and array order. Stable category, claimant, membership, and
event ordering is authoritative. No hash or canonical-JSON algorithm is chosen
in M0; opaque IDs and structural comparison remain authoritative until Track B.

## Numeric and malformed-input policy

JSON booleans never count as integers. Signed values must fit signed 64-bit
before comparison or addition. Ballot/member weights are `1..64`, electorate
weight is `1..256`, share units are `0..256`, basis points are `0..10000`,
severity is `1..5`, and Watch/revision values are nonnegative signed-64
integers. Overflow rejects before any comparison or state change.

Malformed JSON, a wrong container type, unknown or missing keys, duplicate IDs,
and closed-vocabulary violations return diagnostics without a traceback.
Diagnostics have the stable shape `[CODE] fixture=<id> transaction=<id> detail`
and are sorted. When more than one class is present, the declared precedence is:
JSON, root type, version, keys, integers, categories, lifecycle, vocabularies,
hooks, enforcement, schemas, duplicate IDs, catalog completeness, then matrix.
This is rejection precedence for explanation; every discovered diagnostic is
still returned in stable order.

Any rejected input is transactionally pure. It changes no Article instance,
Article-set revision or revision ID, Watch, cooldown, last-resolved port call,
pending proposal or challenge, event sequence, consumer state, snapshot, fact,
receipt, or RNG state.

## Explanation and historical posture

Deterministic explanations cite the accepted pre-proposal revision and snapshot,
proposal/definition and category, changed typed hook, complete-set and matrix
result, electorate membership proof and exclusions, threshold, yes/no totals,
cooldown boundary, transaction ID, and resulting revision ID. A rejection cites
only validated visible inputs and stable diagnostics. Optional prose is not
authority and cannot invent effects, historical claims, voters, or causation.

Historical copy says “this company’s Articles,” never a universal “Pirate
Code.” The five categories are an explicit modern game taxonomy. Every M0
number and rule value is a fictional, tunable composite. Near-contemporary
reported codes are caveated inspiration, not universal fact; disputed
authorship, exaggeration, and later retellings remain visible in source notes.

The setting does not present pirate voting as modern democracy or erase
coercion, violence, Atlantic colonial trade, and the slave economy. Race,
nationality, gender, and enslavement are never optimization traits. Punishment
is not spectacle, reward, or a progression resource. Scholarly interpretations
may identify institutional tensions but do not mechanically authorize prototype
values.
