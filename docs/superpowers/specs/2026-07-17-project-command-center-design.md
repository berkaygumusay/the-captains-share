# Project Command Center Design

**Status:** User-approved design  
**Product:** The Captain's Share  
**Surface:** Localhost-only project command center  
**Date:** 2026-07-17  
**Branch:** `codex/project-command-center`

## 1. Purpose

The Project Command Center evolves the existing Project Audit Desk from a
read-only repository inspector into a controlled project-management hub. It is
the place where the project owner can understand the current state, conduct a
team meeting, manage plans and records, inspect evidence, and give Codex a
normalized view of project structure and authority.

The command center must answer five questions in order:

1. What is the project doing now?
2. Which decisions, risks, blockers, and actions need attention?
3. Who owns the next work and what evidence gates it?
4. Which plans, decisions, files, tests, fixtures, and commits support each
   claim?
5. What will change, and what could break, before a proposed edit is applied?

The surface remains local development tooling. It is not part of the game
runtime and is not a remotely hosted multi-user product.

## 2. Approved Product Direction

The selected product model is **controlled project management**.

- Structured project entities can be created, edited, transitioned, archived,
  and restored.
- Registered Markdown, CSV, and JSON fields can be edited through
  source-aware forms.
- Every mutation is prepared and validated before it can be applied.
- The exact diff and affected relationships are shown before confirmation.
- Writes use revision checks, atomic replacement, validation, and a persistent
  audit record.
- Archival is the default destructive action. Physical deletion is excluded
  for accepted decisions, gate evidence, audit records, and other governed
  history.
- Arbitrary file writes, shell commands, Git reset/checkout/merge, and
  automatic push are excluded.

The selected information architecture is **A + C**:

- **A — Meeting Brief** is the primary landing screen.
- **C — Project Map** is a dedicated supporting view for relationships, impact
  analysis, and Codex context.
- The useful repository-health signals from the operations-cockpit option are
  included as a compact health strip on the Meeting Brief.

## 3. Scope

### 3.1 Included

- Meeting-ready project summary and attention queue
- Work, risk, decision, action, dependency, scope, and research management
- Controlled creation and field-level editing of registered project documents
- Preview-first mutation commands with exact diffs
- Revision-based optimistic concurrency and conflict resolution
- Atomic multi-file writes, rollback, archival, restore, and audit history
- Normalized project graph connecting plans, records, files, tests, fixtures,
  evidence, and commits
- Search across stable IDs, paths, headings, titles, and indexed text
- Persistent verification jobs and last-known-good status
- Responsive desktop, tablet, and mobile interfaces
- Keyboard operation, 200% zoom support, and reduced-motion behavior
- Machine-readable Meeting Brief and Project Map data for Codex
- Hardened repository reads, output limits, source validation, and local-request
  protection

### 3.2 Excluded

- Arbitrary repository file PUT, PATCH, or DELETE
- Free-form shell or executable input
- Git reset, checkout, merge, rebase, force, or automatic push
- Automatic commit creation in the initial implementation
- Physical deletion of governed history or gate evidence
- Remote hosting, accounts, authentication, or real-time multi-user presence
- Issue tracker, pull request, or third-party task-system mutation
- Game runtime, Godot runtime, telemetry, or LLM execution
- Completion percentages invented from unstructured prose

## 4. Architecture

The system remains one localhost-only Python process with browser-native HTML,
CSS, and JavaScript. The existing no-build architecture is retained, but the
server is divided into explicit authority, read, command, job, and audit
planes.

```text
Registered repository sources
  Markdown / CSV / JSON / Git / tests / fixtures
                   |
                   v
            Authority Registry
  schema / stable ID / path / references / limits / policy
          |                         |
          v                         v
      Read Plane                Command Plane
 snapshot / search / graph      prepare / validate / diff
 meeting brief / freshness      apply / cancel / restore
          |                         |
          +------------+------------+
                       v
                    Job Plane
      verification / bounded output / run history
                       |
                       v
                  Audit Journal
       before/after hashes / actor / time / rollback
                       |
                       v
                Browser Dashboard
 Meeting Brief / Project Map / expert views / editors
```

### 4.1 Authority Registry

The current hardcoded source mappings become a declarative registry. Every
managed resource declares:

- source path or bounded source directory;
- parser and serializer;
- schema and required fields;
- stable-ID field and uniqueness rules;
- reference fields and allowed targets;
- authority scope;
- maximum input and output bytes;
- permitted commands;
- archival and deletion policy;
- validators and affected verification jobs.

All repository reads, including fixtures, pass through the canonical repository
path boundary. The registry is the only route from an API command to a file
write.

### 4.2 Read Plane

The Read Plane produces coherent snapshots rather than unrelated filesystem
reads. Each snapshot includes:

- `snapshot_id`;
- Git HEAD, branch, upstream, ahead/behind, and worktree fingerprints;
- hashes for authoritative sources;
- generation and last-success timestamps;
- freshness and stale state;
- scoped warnings;
- normalized resources;
- derived Meeting Brief and Project Map data.

Reads are byte-bounded before buffering. Git status, diff, fixture payloads,
file previews, search content, and API responses have explicit limits.

### 4.3 Command Plane

The Command Plane exposes named, typed capabilities instead of generic file
mutation.

Every command has two phases:

1. **Prepare** validates the typed payload, expected revisions, schemas,
   references, authority rules, dependency rules, and affected files. It
   returns an exact diff, impact summary, warnings, required confirmations, and
   an expiring one-use command ID.
2. **Apply** rechecks all revisions and hashes, writes same-directory temporary
   files, flushes them, atomically replaces their targets, validates the final
   repository state, and records the result. A failed apply restores the prior
   state.

Prepared commands may also be canceled. Applied commands expose a bounded
restore command when their policy permits it.

### 4.4 Job Plane

Verification actions become declarative job specifications with:

- stable job ID and purpose;
- exact argument vector;
- timeout and byte cap;
- concurrency class;
- permitted worktree state;
- expected artifacts;
- start and end source hashes;
- bounded live output;
- cancellation and persistent result history.

Jobs capture the snapshot they verified. A passing result becomes stale when
its source hashes no longer match.

### 4.5 Audit Journal

Every applied command records:

- command and capability IDs;
- timestamp and local actor label;
- base snapshot and resource revisions;
- validated payload;
- affected resources and files;
- exact before and after hashes;
- applied diff summary;
- validation results;
- success, rollback, restore, or failure state;
- linked restore command when available.

The audit journal is append-only through the application. It is visible in the
dashboard and included in project context returned to Codex.

## 5. Managed Capabilities

### 5.1 Initial capabilities

- `work.create`
- `work.update`
- `work.transition`
- `risk.create`
- `risk.update`
- `risk.archive`
- `action.create`
- `action.update`
- `action.complete`
- `decision.append`
- `scope.append_or_transition`
- `research.create_or_update`
- `fixture.create_or_update`
- `document.create_from_template`
- `document.patch_registered_fields`
- `artifact.archive`
- `artifact.restore`

Accepted decisions are not silently rewritten. A decision change appends a new
record linked through the existing supersession/change authority.

Work-state transitions enforce owner/reviewer requirements, allowed states,
dependency closure, gate evidence, and downstream impact checks.

### 5.2 Archival and deletion

Archival produces a tombstone or moves an eligible artifact into a registered
archive location. The prepare response lists inbound references and blocks the
operation when policy requires preservation.

Physical deletion is not an initial public capability. Governed evidence,
accepted decisions, audit records, and gate history are never physically
deleted through the dashboard.

## 6. API Contract

The server standardizes success and error envelopes. Every successful response
contains a top-level generation timestamp, snapshot ID when applicable, data,
and warnings. Every error contains a stable code, user-safe message, optional
field errors, and relevant resource references.

Primary read routes:

- `GET /api/capabilities`
- `GET /api/snapshot`
- `GET /api/meeting-brief`
- `GET /api/project-map`
- `GET /api/resources/{kind}`
- `GET /api/resources/{kind}/{id}`
- `GET /api/search?query=...`
- `GET /api/files`
- `GET /api/files/{path}` through encoded query/path handling
- `GET /api/jobs`
- `GET /api/jobs/{id}`
- `GET /api/audit`
- `GET /api/audit/{id}`

Primary command routes:

- `POST /api/commands/prepare`
- `POST /api/commands/{id}/apply`
- `POST /api/commands/{id}/cancel`
- `POST /api/commands/{id}/restore`
- `GET /api/commands/{id}`

Primary job routes:

- `POST /api/jobs/{job_id}/runs`
- `POST /api/job-runs/{run_id}/cancel`
- `GET /api/job-runs/{run_id}`

The server validates `Host` and `Origin` for mutating requests and requires a
short-lived local session capability for command and job POST requests. It
continues to bind only to loopback.

## 7. Information Architecture

### 7.1 Meeting Brief

The primary screen is ordered for a shared team meeting:

1. project title, milestone, date, freshness, and meeting-mode action;
2. compact health strip: explicit progress, decisions needed, open risks, and
   last verification state;
3. today's focus with owner, status, gate, next step, and direct edit/evidence
   actions;
4. attention queue for blockers, unassigned work, stale verification, overdue
   actions, and decisions required;
5. active work flow grouped by state;
6. meeting agenda, notes, decisions, risks, and assigned actions;
7. project passage route;
8. recent changes and audit activity.

Inventory counts are secondary. They do not represent project health unless a
trend, expectation, or anomaly makes them actionable.

### 7.2 Project Map

The Project Map connects:

- milestones and work packages;
- decisions and scope rules;
- dependencies and risks;
- files and registered documents;
- tests and fixtures;
- gate evidence and audits;
- commits and working changes.

Selecting a node shows its authority, status, owner, dependencies, inbound and
outbound references, affected files, tests, risks, and recent activity.

The same normalized subgraph is available as JSON so Codex can request a
bounded context package instead of rediscovering the repository from scratch.

### 7.3 Expert views

The navigation is reorganized into fewer top-level groups while preserving all
current capabilities:

- **Overview:** Meeting Brief, Passage, Attention
- **Plan:** Work, Risks, Actions, Dependencies
- **Records:** Decisions, Scope, Research
- **Repository:** Files, Project Map, Fixtures
- **Verification:** Jobs, Audit History
- **Git:** History, Working Changes

All destinations remain reachable on mobile through a five-item bottom bar plus
an accessible “More” sheet. No destination is hidden by CSS position.

## 8. Editing Experience

### 8.1 Quick editor

A right-side drawer edits compact structured records such as status, owner, due
date, next step, risk severity, action assignee, and meeting notes.

The drawer shows:

- record identity and authority;
- field-level validation;
- dirty state;
- affected-resource count;
- prepare-diff action;
- cancel behavior with unsaved-change protection.

### 8.2 Full editor

Complex documents and multi-section resources use a full-screen workspace with:

- structured fields;
- live source preview;
- relationships and impact panel;
- change history;
- validation results;
- prepared diff and confirmation step.

Raw source editing is not the default. When a registered field supports source
text, it is still bounded to that field and validated through its serializer.

### 8.3 Diff confirmation

Before apply, the user sees:

- every affected file;
- semantic field changes;
- unified text diff;
- reference and dependency impact;
- validators to be run;
- warnings and irreversible consequences;
- whether the command is restorable.

No prepared command applies automatically.

## 9. Visual and Motion System

The existing Captain's Chart visual language remains, with increased meeting
readability and hierarchy.

- Deep Atlantic and Quarterdeck remain the main surfaces.
- Parchment remains the primary text color.
- Compass Brass marks selection, authority, progress, and focus.
- Signal Coral marks risks and failures.
- Success gains a distinct accessible green used with icons and text.
- Body and metadata sizes increase; projection-critical information is never
  rendered as 8–9 px text.

Motion communicates state:

- view entry: 180–220 ms opacity and small vertical translation;
- drawer entry: approximately 240 ms with a restrained easing curve;
- refreshed values: short cross-fade and bounded highlight;
- command progress: explicit step transitions;
- success and failure: icon, text, and state-color transition.

There is no continuous decorative motion. With `prefers-reduced-motion`, scale
and translation are removed and updates become immediate or use only a short
opacity change.

## 10. Error, Conflict, and Recovery Behavior

### 10.1 Stale and disconnected data

The last successful snapshot remains visible. The UI marks it stale, shows the
last successful time, and distinguishes refresh failure from missing data.

### 10.2 Revision conflicts

If a resource changes after an editor opens, apply is rejected. The user's draft
is preserved and the UI offers:

- current-vs-draft comparison;
- reload current state;
- copy draft values into a new command;
- cancel without losing the saved local draft.

The system never silently overwrites a newer revision.

### 10.3 Validation failures

Errors identify the invalid field or rule, affected resource, and a direct path
to the blocking dependency or reference. Technical error codes remain
available in details but do not replace actionable Turkish guidance.

### 10.4 Apply failures

Atomic apply either completes all validated writes or restores every affected
target. The resulting audit record states whether rollback succeeded. A failed
rollback blocks further commands and presents concrete recovery instructions.

### 10.5 Successful changes

Success is persistent rather than toast-only. The audit timeline shows the
command, affected resources, validations, timestamp, and restore action.

## 11. Accessibility and Responsive Contract

- Every control is keyboard reachable and uses native semantics.
- Active navigation exposes `aria-current`.
- View changes update the document title, announce the new view, and move focus
  to the main heading when appropriate.
- Drawers and dialogs trap focus, close with Escape, and restore focus.
- Table headers use scopes; record rows use actual buttons or links.
- Touch targets are at least 44 by 44 CSS pixels, including source actions.
- Status uses text and icons in addition to color.
- All views work at 200% zoom without horizontal page scrolling.
- Mobile navigation reaches every destination.
- Reduced motion follows the contract in Section 9.

## 12. Security and Resource Limits

- Bind to `127.0.0.1` only.
- Validate Host and Origin on mutation and job requests.
- Use a short-lived local session capability for POST commands.
- Canonicalize every repository path and reject symlink escape.
- Route all fixture and document reads through the path boundary.
- Enforce byte limits while reading, not after full buffering.
- Stream and truncate job output during execution.
- Bound request concurrency and expensive repository scans.
- Use direct argument arrays with `shell=False`.
- Terminate full process groups on timeout or cancel.
- Clear active job state in `finally` paths.
- Persist bounded job and audit histories.
- Never expose environment secrets or unrelated filesystem paths.

## 13. Testing Strategy

### 13.1 Authority and source tests

- Registry schemas, stable IDs, references, and authority rules
- Markdown, CSV, and JSON serialization round trips
- Missing, malformed, oversized, and invalid UTF-8 sources
- Canonical path, traversal, absolute path, NUL, binary, and symlink cases
- Cross-source conflict and dependency-cycle detection

### 13.2 Command tests

- Exact capability and field allow-lists
- Prepare diff and impact accuracy
- Expired, reused, canceled, and unknown command IDs
- Revision conflict and stale-hash rejection
- Atomic multi-file success
- Partial-write failure and complete rollback
- Archival, inbound-reference protection, restore, and audit persistence
- No mutation before explicit apply

### 13.3 Job tests

- Exact command specifications and shell-free execution
- Bounded live output during execution
- UTF-8-safe truncation
- Timeout and full process-tree termination
- Cancellation and active-state cleanup
- Persistent results and snapshot provenance
- Repository immutability for declared read-only jobs

### 13.4 API tests

- Standard success and error envelopes
- Body, media type, query, and route validation
- Host, Origin, and local-session protection
- Partial warnings and unaffected-view independence
- Snapshot freshness and stale responses
- Search across IDs, headings, titles, paths, and text

### 13.5 Browser tests

- Desktop, tablet, and mobile navigation reachability
- Meeting Brief and Project Map rendering
- Quick editor, full editor, dirty state, diff, apply, and restore
- Validation and revision-conflict recovery
- Keyboard order, focus restoration, Escape, announcements, and 200% zoom
- Reduced-motion and normal-motion behavior
- Refresh failure, stale data, empty states, and disconnected server

### 13.6 End-to-end meeting flow

The primary acceptance scenario is:

1. open a fresh Meeting Brief;
2. identify the current focus, open risks, and decisions required;
3. record a decision and assign an action owner;
4. transition a work package;
5. inspect and approve the prepared diff;
6. reload and confirm persisted data and audit history;
7. open Project Map and verify updated relationships;
8. run verification and confirm the result is tied to the new snapshot;
9. restore an eligible change and verify repository consistency.

The flow is repeated for validation failure, stale revision, server failure,
timeout, and reduced-motion modes.

## 14. Completion Criteria

The implementation is complete only when:

- the Meeting Brief communicates the current project state within 30 seconds;
- all current and new views are reachable on desktop and mobile;
- no write occurs without prepare, diff, and explicit apply;
- conflicting edits never overwrite silently;
- every applied change has a persistent audit record;
- eligible changes can be restored;
- Project Map exposes plan-to-evidence relationships visually and as JSON;
- verification results identify the exact snapshot they tested;
- normal motion is fluid and reduced-motion mode is fully usable;
- all project-audit and repository tests pass with a known working Node runtime;
- live browser verification passes for the primary meeting and edit flows.

## 15. Migration Strategy

The existing read-only surface remains usable while the new layers are added.

1. Harden path, buffering, action cleanup, envelopes, and file-reference
   previewability.
2. Introduce Authority Registry and coherent snapshots without changing the
   existing UI contract.
3. Add Meeting Brief, normalized search, Project Map, and responsive navigation.
4. Add Command Plane with one bounded work-record capability and audit journal.
5. Expand commands to risks, actions, decisions, scope, research, fixtures, and
   registered documents.
6. Add persistent jobs, browser tests, motion polish, and full acceptance flows.

Each step keeps the repository inspectable and testable. Mutation capabilities
are enabled only after their authority, rollback, and audit tests pass.
