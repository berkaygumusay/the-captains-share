# Project Audit Desk Design

**Status:** User-approved design  
**Product:** The Captain's Share  
**Surface:** Localhost-only project inspection dashboard  
**Date:** 2026-07-16

## 1. Purpose

The Project Audit Desk gives the project owner one visual place to inspect the
current repository, understand completed and upcoming work, trace claims to
their evidence, inspect files and content, and run approved local verification
commands. It is a project-control tool, not part of the game runtime.

The dashboard answers four questions in order:

1. Where is the project in its milestone passage?
2. Is the repository and its executable evidence healthy?
3. What work and risks are next?
4. Which source file, record, fixture, test, or commit proves each claim?

## 2. Approved Decisions

- Repository information is read live when the page loads and when the user
  refreshes it.
- Expensive tests and verification tools run only after an explicit user action.
- The UI supports safe local actions but does not edit project content or alter
  Git state.
- The visual direction is **Captain's Chart**: milestones are a voyage route,
  repository health is ship condition, evidence is kept in the log and locker,
  and project history is the captain's journal.
- The implementation uses one Python local server with modular HTML, CSS, and
  browser-native JavaScript. It requires no frontend framework or build step.

## 3. Scope

### 3.1 Included

- Live project overview and milestone route
- Markdown, CSV, JSON, file-tree, and Git inspection
- Decision, dependency, scope, research, fixture, test, and audit views
- Repository-wide search across IDs, paths, headings, and textual content
- Read-only Git status, history, and diff inspection
- Explicit test and verifier execution with bounded output
- Open a repository file in an allow-listed local editor
- Copy an absolute or repository-relative path
- Responsive desktop, tablet, and mobile layouts
- Keyboard navigation and reduced-motion behavior

### 3.2 Excluded

- Editing, creating, deleting, moving, staging, committing, pushing, or merging
  repository content
- Free-form terminal or shell input
- Branch, issue, pull-request, or task mutations
- Authentication, remote hosting, telemetry, or multi-user collaboration
- Game runtime, Godot, LLM, or production backend integration
- Invented completion percentages inferred from prose

## 4. Architecture

The system is one localhost-only process with three bounded layers.

```text
Repository sources
  Markdown / CSV / JSON / Git / Python tests
        |
        v
Python audit server
  source adapters -> normalized summaries -> JSON API
  allow-listed command runner -> bounded run results
        |
        v
Browser dashboard
  overview -> drill-down views -> evidence drawers -> safe actions
```

### 4.1 Python audit server

The server binds only to `127.0.0.1`. It serves static dashboard assets and a
small JSON API. Responsibilities are separated into:

- repository-root discovery and path validation;
- Markdown, CSV, JSON, filesystem, and Git adapters;
- normalized summary builders;
- an allow-listed command runner;
- short-lived in-memory read and run-result caches;
- consistent error envelopes and output limits.

No request accepts an arbitrary executable, argument vector, working directory,
or shell fragment.

### 4.2 Browser dashboard

The browser uses semantic HTML, CSS custom properties, and modular JavaScript.
Client modules own navigation, data fetching, rendering, filters, drawers,
action state, and error presentation independently. The browser never reads the
filesystem directly and never constructs shell commands.

### 4.3 Data flow

- Initial page load requests current summary data.
- Manual refresh repeats read-only scans; it never launches tests.
- Each response includes generation time, source state, warnings, and normalized
  values.
- Tests and verifiers are separate explicit actions.
- Run state progresses through `idle`, `running`, `passed`, `failed`, or
  `timed_out`.
- A failed source adapter yields a scoped warning while unrelated views continue
  to function.

## 5. Security and Mutation Boundary

- Resolve and canonicalize every requested path below the configured repository
  root.
- Reject `..` traversal, absolute path injection, null bytes, and symlink escape.
- Preview only allow-listed textual extensions within byte and line limits.
- Run only named actions registered by the server.
- Use direct process argument arrays; never invoke a shell.
- Apply a fixed timeout, output byte cap, and concurrent-run limit.
- Terminate a timed-out child process and retain its bounded partial output.
- Git endpoints use read-only operations only.
- Editor launch receives only a validated repository path.
- API error messages do not expose unrelated environment values or secrets.
- The server provides no write, delete, stage, commit, push, merge, reset, or
  arbitrary-command endpoint.

## 6. Information Architecture

### 6.1 Quarterdeck

**Captain's Chart** is the landing screen. It contains:

- current branch, upstream relationship, and worktree state;
- the milestone voyage route;
- latest closed package and next explicit work package;
- tracked file, fixture, test, warning, and open-risk summaries;
- latest commits, audit evidence, and gate outcomes;
- refresh and project-open actions.

**Passage Plan** shows milestone and work-package records with status, owner,
reviewer, dependencies, gates, and source evidence.

**Open Risks** collects explicit incomplete, planned, rejected, warning, and
blocked records. It does not infer risk from undocumented prose.

### 6.2 Ship's Archive

**Files & Contents** provides a categorized file tree, search, metadata, heading
outline, bounded text preview, copy-path action, and editor-open action.

**Decisions** renders the decision log with stable IDs, state, category, rule
class, owner, reviewer, authority, source, date, and supersession links.

**Dependencies** renders work IDs, deliverables, dependencies, blockers,
milestones, estimates, status, and cut fallbacks.

**Scope and Research** expose scope decisions, content targets/floors, research
questions, primary sources, findings, product implications, and decision links.

### 6.3 Evidence Locker

**Fixture Explorer** groups JSON content by domain and displays IDs, purpose,
versions, outcomes, important normalized fields, referenced IDs, source path,
and raw JSON.

**Tests** shows discovered test count and the most recent session result, start
time, duration, exit status, command identity, and bounded output.

**Audit Records** links scorecards, desk audits, fixture totals, gate approvals,
limitations, and the verifier action.

### 6.4 Captain's Log

**Git History** displays current branch, upstream, ahead/behind state, recent
commits, authorship metadata, and changed-path summaries.

**Working Changes** displays status and read-only diffs. It provides no staging,
discard, commit, or branch controls.

### 6.5 Global search

`Command/Control + K` opens search. It matches stable IDs, relative paths,
document headings, record titles, and indexed textual content. Results name
their type and source and open the corresponding view or evidence drawer.

## 7. Authoritative Data Mapping

| Repository source | Extracted authority | Dashboard destination |
|---|---|---|
| Master plan, scorecards, dependency register | Milestones, packages, explicit status, owners, gates | Captain's Chart, Passage Plan, Open Risks |
| Decision, scope, and research CSV registers | Stable records, states, authority, links | Decisions, Scope, Research |
| Prototype and fixture JSON | Counts, IDs, versions, purposes, outcomes, references | Content Catalog, Fixture Explorer |
| Git status, log, diff, and tracked files | Branch, upstream, cleanliness, commits, paths, diff statistics | Ship's Condition, Captain's Log |
| Unit-test discovery and approved verifier | Test count, exit status, duration, bounded output, fixture totals | Tests, Audit Runs, Latest Evidence |
| Repository file tree | Relative path, type, size, modified time, headings, preview | Files & Contents, Global Search |

All displayed metrics link to the records used to compute them. When no source
supports a value, the UI displays `unknown` or `not recorded`; it does not guess.

## 8. Visual System

The visual language is a disciplined nautical instrument table rather than a
generic admin dashboard.

- **Deep Atlantic:** `#17292D` — primary chart surface
- **Quarterdeck:** `#102125` — navigation and recessed panels
- **Parchment:** `#E9E2CF` — primary text and document surfaces
- **Compass Brass:** `#D7A84E` — current passage, focus, and approved evidence
- **Sea Glass:** `#607A78` — dividers, secondary states, and metadata
- **Signal Coral:** `#D47B63` — warnings and failed evidence

Georgia or another locally available maritime editorial serif is used for
titles. The system monospace stack is used for IDs, evidence, timestamps, test
output, and compact metadata. UI labels use a legible system sans-serif.

The signature element is the milestone passage: an evidence-backed route whose
ports represent explicit package and milestone gates. Grid lines are restrained
and support the chart metaphor without reducing contrast.

## 9. Interaction Contract

- Metric cards, route nodes, warnings, and table rows open a right-side evidence
  drawer.
- The drawer identifies source files and records and exposes appropriate
  read-only actions.
- Refresh has a visible loading state and preserves the last successful value
  until the new read resolves.
- Running an approved command locks duplicate triggers and shows elapsed time.
- Command output updates in a bounded viewport without blocking navigation.
- Completion records exit state, duration, summary, timestamp, and bounded log.
- Copy path confirms the exact copied value.
- Open file reports success or a concrete local-editor error.
- Filters are represented in the URL so a view can be refreshed without losing
  context.

## 10. Errors, Empty States, and Freshness

- A malformed source warning names the file, parser, and failed operation.
- If earlier valid data exists, it remains visible but is marked stale.
- Git failure degrades Git views without disabling documentation and content
  inspection.
- A disconnected browser displays a persistent `Chart paused` banner and marks
  existing values stale.
- A timed-out action is stopped and retains partial bounded output.
- Empty search and filter results explain the active constraint and provide a
  `Clear filters` action.
- Every view displays its last successful read or run time.

## 11. Responsive and Accessibility Contract

- Desktop uses a persistent navigation rail and a two-column chart.
- Tablet reduces the chart to one content column while retaining the rail.
- Mobile replaces the rail with compact bottom navigation and renders tables as
  labeled record cards.
- Interactive targets are at least 44 by 44 CSS pixels on touch layouts.
- Every action is keyboard reachable and has a visible focus state.
- Status always combines text or iconography with color.
- Drawers trap focus while open, close with Escape, and return focus to their
  trigger.
- Reduced-motion preference disables route, count, and drawer transitions.
- Content remains usable at 200% browser zoom without horizontal page scrolling.

## 12. Test Strategy

### 12.1 Server tests

- Adapter tests for representative Markdown, CSV, JSON, file-tree, and Git data
- Normalization and summary tests
- Repository-root and path-security tests
- Allow-list, timeout, concurrent-run, and output-cap tests
- API success, partial-warning, failure, and unavailable-source tests

### 12.2 Browser tests

- Navigation, filters, URL state, search, and evidence drawer behavior
- Refresh and action lifecycle states
- Error, empty, stale, disconnected, failed, and timed-out presentations
- Keyboard order, focus management, Escape behavior, and reduced motion
- Desktop, tablet, and mobile layout acceptance

### 12.3 Repository integration tests

- Load the actual current repository without undocumented fixture setup.
- Verify that the overview's counts and states match authoritative sources.
- Verify that every overview metric reaches an evidence source.
- Verify that no registered endpoint or control mutates repository or Git state.

## 13. Version 1 Acceptance Criteria

1. One documented local command starts the audit desk.
2. The overview reflects current repository data without a generated snapshot.
3. Every displayed project-health metric links to source evidence.
4. Milestone completion uses explicit status or gate evidence only.
5. File, decision, dependency, scope, research, fixture, audit, test, and Git
   views load independently.
6. Approved tests and the Week 2 verifier run with visible bounded results.
7. File opening, path copying, Git log, and Git diff work without mutations.
8. Malformed or missing sources produce scoped warnings rather than a blank UI.
9. Path traversal, symlink escape, arbitrary command execution, and excessive
   output are rejected by automated tests.
10. Desktop and mobile layouts pass keyboard, focus, zoom, and reduced-motion
    acceptance checks.

## 14. Delivery Boundary

The first implementation delivers the localhost application, its tests, and
concise startup documentation. It does not publish or remotely host the audit
desk. A future package may add more adapters or richer visualization only after
the source authority and mutation boundary remain intact.
