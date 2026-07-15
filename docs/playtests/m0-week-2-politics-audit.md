# M0 Week 2 Politics Desk Audit — Rerun

## Verdict

**APPROVE (unconditional).** At commit `ba969ca25f13c9b2b44f2fa7229fc67f0d3543c6`, every previously rejected politics-desk mismatch is corrected. The reviewed fixtures are manually reproducible from authoritative occurrences, initial state, accepted inputs, and closed rules; all transitions and arithmetic agree with the authored end states.

## Reviewer record

- Reviewer identity: Codex GPT-5, independent politics-desk reviewer (`/root/m0w2_politics_desk_audit`)
- Reviewer type: read-only, no-oral, manual contract audit rerun
- Commit reviewed: `ba969ca25f13c9b2b44f2fa7229fc67f0d3543c6`
- Worktree: `/Users/berkay/Desktop/the-captains-share/.worktrees/m0-week2`
- Independence constraints honored: did not read `tools/verify_m0_week2.py`; did not read tests; did not mutate the repository
- Elapsed review time estimate: 13 minutes

## Input packet reviewed

Contract and rules:

- `docs/design/crew-politics-contract.md`
- `prototypes/politics/politics-rules.json`

Required fixtures:

- `prototypes/politics/grievance-fixtures/002_broken_promise_escalates.json`
- `prototypes/politics/grievance-fixtures/005_rumor_without_evidence_rejected.json`
- `prototypes/politics/vote-fixtures/001_clear_captain_victory.json`
- `prototypes/politics/vote-fixtures/002_clear_deposition.json`
- `prototypes/politics/vote-fixtures/003_marginal_seeded_vote.json`
- `prototypes/politics/vote-fixtures/005_combat_deferred_vote.json`

Directly referenced authoritative sources:

- `prototypes/combat/fixtures/002_player_escape.json`
- `prototypes/economy/fixtures/001_basic_cash_prize.json`
- `prototypes/economy/fixtures/004_injury_compensation.json`

## Occurrence and receipt evidence

### Source occurrences

- Combat fixture 002 contains ordered event sequence 55, `OutcomeSelected`, with `outcome: player_escape` and `run_loss: false`. The normalization rule deterministically derives `prototype.politics.fact.combat.002.player_escape` / `AftermathRetreatRecorded`, source sequence 55, Watch 3, actor `captain.player`, subject `ship.player`, witnesses `crew.anne` and `crew.bob`. Votes 001 and 003 reproduce those fields.
- Economy fixture 001 emits visible fact `prototype.economy.fact.001.division`, semantic `CompanyDivisionCompleted`, caused by `prototype.economy.tx.001.division`, with the required Article snapshot. This resolves grievance 002's initial occurrence.
- Economy fixture 004 emits visible fact `prototype.economy.fact.004.injury_claim`, semantic `CompanyInjuryClaimRecorded`, caused by `prototype.economy.tx.004.source`, payload claimant `crew.mercer`, amount 18. This resolves the injury facts used by grievance 005 and votes 001/002/003/005.
- Grievance 002's local `PromiseBreached` fact is one-to-one with exact promise history event `history.promise.g002.breached`: sequence 3, Watch 6, actor/owner `captain.player`, subject/beneficiary `crew.mercer`, fact ID `fact.g002.promise_breached`, and causation `promise.g002.compensation` all agree. Exactly one breach fact is emitted.
- Vote-local facts resolve to their ordered resolution event and challenge: vote 001 and 003 emit `CaptaincyVoteResolved`; vote 002 emits `CaptainDeposedByVote`; vote 005 emits no vote fact because no resolution occurs.

### Receipts and visibility

- All direct receipts have fidelity 100, canonical evidence true, null report provenance, and source equal to the fact actor. Public occurrences allow their named observers. The witness-only retreat receipts are held by listed witness `crew.anne` and remain non-player-visible, correctly separating crew evidence from player exposure.
- Grievance 005's accepted rumor input now carries the full receipt payload: fact, observer `crew.mercer`, channel, Watch 5, named-crew source `crew.shaw`, fidelity 40, typed entitlement claim, player exposure, and noncanonical marker. `named_crew_ids` authorizes `crew.shaw`; the captain is no longer used as rumor source.
- Closed belief recomputation is exact: `confidence_after = clamp(fidelity 40, 0, 100) = 40`. The belief proposition equals the typed claim; audit is `0 -> 40`; the rumor receipt is the sole supporting receipt; stance remains bounded/closed. Because `canonical_evidence` is false, no grievance evidence or grievance is created.

## Promise, grievance, and scheduling transitions

### Grievance fixture 002

Initial promise history is append-only:

1. `null -> offered` at Watch 4
2. `offered -> active` at Watch 4

Accepted input identifies promise `promise.g002.compensation`, deadline Watch 6, and accepted deadline tick at Watch 6. Recomputed result:

3. `active -> breached` at Watch 6
4. one breach occurrence and one canonical breach receipt are appended

Initial grievance is severity 2, stage `forming`, with history `null -> forming` at Watch 4. Deadline processing recomputes:

- severity `2 -> 3`
- lifecycle `forming -> petition_pending` at Watch 6
- breach receipt appended to occurrence-specific evidence

This transition is in the closed set and retains the complete initial history. The prior defect—starting from `deferred`, synthesizing an unavailable transition, and deleting history—is gone.

Ordered events are coherent: sequence 1 breach, sequence 2 severity raised, sequence 3 petition scheduled. `pending.g002.petition` is kind-compatible with grievance authority, created Watch 6, earliest Watch 7, priority 10, and points to `grievance.002.promise`. Loss remains false/null.

### Grievance fixture 005

Accepted rumor delivery appends the complete noncanonical receipt, updates belief `0 -> 40`, rejects the grievance candidate, creates no promise/grievance/pending item, emits no canonical fact, and leaves loss false/null. All three ordered events match that transition.

### Vote grievance histories

- Votes 001/002/003: `null -> forming -> petition_pending -> presented`; each edge is permitted and evidence resolves to the injury occurrence.
- Vote 005: the same path followed by legal `presented -> deferred` at Watch 5.
- Completed votes retain their grievances; combat deferral preserves its grievance unchanged.

### Challenge histories

- Votes 001/002/003 begin as active formal challenges with a nonempty matching Article snapshot. Each appends `active -> electorate_locked -> resolved` at Watch 6. This is the closed path and preserves atomic lock/resolution.
- Vote 005 begins active and, because its accepted input authoritatively says `immediate_combat_danger: true`, appends exactly one `active -> deferred_for_combat` event at Watch 5 before any electorate lock.

## Roster-derived electorates

Each completed vote's accepted `pre_lock_roster` carries Article authority, named voters, cohort members/counts, statuses, Article eligibility, weights, exclusions, and stable membership order. In all three fixtures, the derived electorate copies those input records exactly, uses the input order as membership proof, contains no named/cohort duplicate, and has no asserted exclusions to reconcile.

### Vote 001

- Named: Mercer 1 + Baptiste 1 + Shaw 1 = 3
- Cohort: deckhands 10
- Eligible weight: `3 + 10 = 13`
- Membership proof: Mercer, Baptiste, deckhands, Shaw, exactly matching accepted stable order

### Vote 002

- Named: Mercer 1 + Baptiste 1 + Shaw 1 = 3
- Cohort: deckhands 10
- Eligible weight: `3 + 10 = 13`
- Membership proof exactly matches accepted stable order

### Vote 003

- Named: Mercer 1 + Shaw 1 = 2
- Cohorts: deckhands 4 + specialists 3 = 7
- Eligible weight: `2 + 7 = 9`
- Membership proof: Mercer, Shaw, deckhands, specialists, exactly matching accepted stable order

For each vote, ballot weight sums to the same eligible weight: 13, 13, and 9 respectively.

## Relationship-rule contributions and ballot arithmetic

No vote grievance lists a ballot voter as a supporter, so `appraisal.grievance` contributes nothing. The retreat's only canonical observer is Anne, who is not in the electorates, so `appraisal.courage` contributes nothing. Every authored contribution is therefore correctly and uniquely derived from the directed voter-to-captain relationship under `appraisal.relationship_trust`.

### Vote 001 — clear captain victory

Stable ballots and trust-derived bases:

- Mercer, weight 1: trust/base `+4` -> definite captain -> final `+4`
- Baptiste, weight 1: `+3` -> definite captain -> final `+3`
- Deckhands, weight 10: `+3` -> definite captain -> final `+3`
- Shaw, weight 1: `-3` -> definite challenger -> final `-3`

No ballot is marginal, so no draw is consumed. Forecast by weight:

- captain min/max: `1 + 1 + 10 = 12 / 12`
- challenger min/max: `1 / 1`

Resolution: captain `12`, challenger `1`; captain retained. Completed formal vote, hence `run_loss: false`, reason null.

### Vote 002 — clear deposition

Stable ballots and bases:

- Mercer, weight 1: `-4` -> definite challenger
- Baptiste, weight 1: `-3` -> definite challenger
- Deckhands, weight 10: `-3` -> definite challenger
- Shaw, weight 1: `-5` -> definite challenger

No ballot is marginal; no margin is consumed. Forecast is captain `[0,0]`, challenger `[13,13]`. Resolution is captain 0, challenger `1 + 1 + 10 + 1 = 13`; challenger has a strict majority and wins. This is the sole losing completed politics vote, so `run_loss: true`, reason exactly `deposed_by_vote`.

### Vote 003 — marginal seeded vote

Accepted margin authority names stream `fixture`, starting cursor 0, and stable ballot-ordered draws:

1. Mercer: `margin.v003.01`, `-1`
2. Shaw: `margin.v003.02`, `+1`
3. Deckhands: `margin.v003.03`, `0`
4. Specialists: `margin.v003.04`, `-1`

Derived margin records match those IDs/ballots/values and add exact cursor provenance `0->1`, `1->2`, `2->3`, `3->4`. Each value is within `[-1,1]`; exactly one draw is consumed for each marginal ballot at accepted resolution.

Ballot recomputation:

- Mercer, weight 1: base `+2`, margin `-1`, final `+1` -> captain
- Shaw, weight 1: base `0`, margin `+1`, final `+1` -> captain
- Deckhands, weight 4: base `-1`, margin `0`, final `-1` -> challenger
- Specialists, weight 3: base `+2`, margin `-1`, final `+1` -> captain

All four bases lie in `[-2,2]`, so the pre-margin forecast is captain `[0,9]`, challenger `[0,9]`. Final weights are captain `1 + 1 + 3 = 5`, challenger `4`. Captain retained 5–4; false/null loss.

## Combat deferral and resume authority

Vote 005's accepted input now contains all authority missing in the prior review:

- challenge `challenge.v005`
- accepted Watch 5 resolution attempt
- `immediate_combat_danger: true`
- next resume boundary: earliest Watch 6, priority 10

Atomic recomputation at Watch 5:

1. danger checked before lock
2. active challenge appends `active -> deferred_for_combat`
3. challenge danger becomes true
4. no electorate snapshot is created
5. no contribution, ballot, forecast, resolution, or margin exists
6. zero margin draws are consumed
7. grievance remains present and unchanged
8. `pending.v005.resume` is derived with challenge authority, kind `challenge_resume`, created Watch 5, earliest Watch 6, priority 10
9. no vote completes and loss remains false/null

The fixture tests deferral plus derivation of the next-eligible resume work item; it does not claim that the later combat-end resume input has already been accepted. The pending resume authority and boundary exactly match the accepted input.

## Previous rejection findings — disposition

1. Grievance 002 illegal lifecycle/history rewrite: **fixed**. Initial stage is `forming`; legal `forming -> petition_pending` is appended; history is preserved.
2. Rumor source/payload/confidence: **fixed**. Source is named crew `crew.shaw`; complete receipt payload is accepted input; confidence is closed-form `clamp(40)=40`.
3. Electorate authority: **fixed**. Completed-vote inputs carry complete pre-lock rosters; outputs and weights derive exactly from them.
4. Margin stream authority: **fixed**. The only marginal fixture carries stream, starting cursor, and ordered draws; derived records/cursors are exact. Non-marginal fixtures consume none.
5. Combat danger and resume: **fixed**. Danger true and resume boundary are authoritative accepted input; deferral and pending resume derive exactly; no vote or margin state is consumed.

## Ambiguity and mismatches

- Material ambiguity: none.
- Contract mismatch: none found within the reviewed scope.
- Arithmetic mismatch: none.
- Transition mismatch: none.
- Authority/provenance mismatch: none.

## Unconditional desk decision

All required occurrence/receipt evidence, promise/grievance histories, scheduling, relationship contributions, roster-derived weights, forecasts, margin draws, vote totals/results/loss, and combat deferral/no-consumption behavior manually recompute from the revised authoritative packet. **APPROVE.**

## Human-playtest caveat

This independent agent-led desk audit is not a human playtest; human comprehension, visibility, pacing, and balance validation remain required at M3 and M4.

## Unconditional verdict

**APPROVE.** The politics packet passes without conditions.
