# Run Pacing Contract

**Status:** M0 numeric pacing authority
**Rule classes:** Product rules `[P]`, tunable defaults `[T]`, and evaluation gates `[E]`

This contract turns the product contract and master-plan run rhythm into
content, combat, and playtest budgets. The machine-readable defaults are in
[`run-pacing-defaults.json`](../../prototypes/pacing/run-pacing-defaults.json).

> **Where the current numbers live (added 2026-12-26).** The rules below stay frozen. Run shape, Watch mix, scene and contact counts live in `prototypes/foundation/run.json` and `voyage.json`, explained in `docs/foundation/05-sefer-olay-ilerleme.md`. Where a `[T]` value, a name or an added rule differs, the foundation layer wins; no `[P]` rule changes. File owners are listed in `docs/foundation/00-omurga.md`, section 2.

## Terminology

- **run:** One complete captaincy from origin and Articles through a loss or a
  successful settlement after the final voyage.
- **voyage:** One departure-to-resolution expedition made up of Watches and,
  when reached, contact, combat, prize, aftermath, and return consequences.
- **Watch:** The atomic passage-of-time unit within a voyage. Every Watch has
  exactly one primary outcome `[P]`.
- **major decision:** A consequential choice that materially changes resources,
  risk, route, relationships, political standing, or the run's future state.
- **quiet Watch:** A Watch that applies consumption and then permits a legal
  captain command or `EndWatch`, without a major authored event.
- **observation:** A short systemic outcome that reports a meaningful state,
  trend, warning, or consequence without opening a full authored event.
- **contact:** An encounter with another vessel or force that may lead to
  avoidance, pursuit, negotiation, surrender, escape, or combat.
- **conversation:** A presentation form for a crew or character exchange, not a
  separate primary outcome or budget bucket. Every consequential conversation,
  regardless of participant, counts as crew politics; every purely
  informational, non-consequential conversation counts as a systemic
  observation.

The one-primary-outcome rule does not mean that every Watch receives a major
authored event. Major authored events, quiet Watches, systemic observations,
contacts, and crew politics are mutually exclusive primary outcomes `[P]`.
Conversation presentation never creates a sixth outcome or budget bucket.

## Numeric Defaults

All values in the JSON defaults are tunable baseline values `[T]`:

- A successful normal run targets 75–110 minutes and 5–7 voyages.
- The baseline run has 6 voyages and 24 Watches, with 3–5 Watches per voyage.
- The Watch mix is 50% major event or contact, 25% quiet command, 15% systemic
  observation, and 10% crew politics.
- A run has 3–5 contacts and targets 3 full combats within a 2–4 full-combat
  validation band.
- An ordinary combat has 6–9 turns and targets 8 minutes.
- A run has at most one formal captaincy challenge.
- A major decision has a maximum idle-time target of 90 seconds.

The Watch mix is a run-level scheduling budget, not a requirement that every
individual voyage reproduce the percentages exactly.

## Segment Validation Bands

| Segment | Minutes |
|---|---:|
| Origin and Articles | 8–12 |
| Learning voyage | 12–18 |
| Development | 25–35 |
| Pressure | 20–30 |
| Settlement | 5–10 |
| Final voyage | 10–15 |

These bands are tunable defaults `[T]` serialized under `segment_minutes` in
the JSON defaults and used for validation. They are never filler requirements
`[P]` under `DEC-PACING-005`.

## Evaluation and Adjustment Order

The observed successful-run median is an evaluation gate `[E]` at **M4
Internal Alpha / Production Ready**, owned by the Systems/Combat Designer and
reviewed by the Game Director. M4 measures completed successful normal runs and
passes only when the median is 75–110 minutes. Apply the following
JSON-serialized adjustments in order if the median exceeds 110 minutes:

1. Reduce target Watches from 24 to 20.
2. Reduce the contact target from 4 to 3.
3. Reduce the final-voyage target from 15 minutes to 10 minutes.
4. Shorten animations.

Do not remove crew politics, prize division, or aftermath to meet the duration
gate `[P]`.

If the M4 observed successful-run median is below 75 minutes `[E]`, add missing
decision and consequence depth. Never add filler Watches `[P]` under
`DEC-PACING-005`.

## Decision Authority

- `DEC-PACING-001` governs the 75–110 minute and 5–7 voyage target, validated
  by the M4 successful-run median gate `[T/E]`.
- `DEC-PACING-002` is the original one-primary-outcome decision `[P]`.
- `DEC-PACING-003` governs the numeric pacing and segment defaults `[T]`.
- `DEC-PACING-004` governs the JSON-serialized measured-duration adjustment
  order at the M4 successful-run median gate `[T/E]`.
- `DEC-PACING-005` governs protected content and the no-filler rule `[P]`.
- `DEC-PACING-006` refines `DEC-PACING-002` with the mutually exclusive,
  two-way conversation taxonomy `[P]`.
