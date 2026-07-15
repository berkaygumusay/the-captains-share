# Project Audit Desk Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a localhost-only Captain's Chart dashboard that reads the current repository live, traces every project claim to evidence, and exposes only approved read-only inspection and verification actions.

**Architecture:** A dependency-free Python server binds to `127.0.0.1`, converts Markdown/CSV/JSON/filesystem/Git sources into stable JSON responses, and runs a fixed allow-list of verification commands asynchronously. A modular browser-native HTML/CSS/JavaScript client renders the nautical audit desk, detail views, search, evidence drawers, and action lifecycle without a frontend build step.

**Tech Stack:** Python 3 standard library, `unittest`, semantic HTML, CSS custom properties, browser-native ES modules, Git CLI.

## Global Constraints

- The server binds only to `127.0.0.1` and accepts no host override from HTTP input.
- Repository information is read live on page load and explicit refresh; refresh never launches tests.
- The only executable actions are `tests`, `week2-verifier`, and validated local file opening.
- No API may edit, delete, stage, commit, push, merge, reset, checkout, or otherwise mutate repository or Git state.
- Every requested path is canonicalized below the configured repository root; traversal and symlink escape are rejected.
- Child processes use argument arrays without a shell, one concurrent audit slot, a 60-second timeout, and a 128 KiB combined-output cap.
- The application has no third-party runtime or frontend dependencies and no build step.
- Every metric must link to a source record; unsupported values render as `unknown` or `not recorded`.
- Desktop, tablet, mobile, keyboard, 200% zoom, and reduced-motion behavior are part of Version 1 acceptance.

---

## File Structure

```text
tools/
  run_project_audit.py             # documented executable entry point
  project_audit/
    __init__.py                    # package version and public imports
    paths.py                       # repository-root and path-security boundary
    sources.py                     # Markdown/CSV/JSON/file/Git source adapters
    snapshot.py                    # normalized overview and detail payloads
    actions.py                     # allow-listed asynchronous action runner
    server.py                      # HTTP routes, JSON envelopes, static serving
    static/
      index.html                   # semantic application shell
      styles.css                   # Captain's Chart tokens and responsive layout
      api.js                       # fetch/error/action polling client
      app.js                       # navigation, state, rendering, interactions
tests/
  project_audit/
    __init__.py
    helpers.py                     # isolated temporary-repository fixture
    test_paths.py                  # traversal/symlink/path tests
    test_sources.py                # source adapter tests
    test_snapshot.py               # real payload and authority mapping tests
    test_actions.py                # allow-list/timeout/output/concurrency tests
    test_server.py                 # HTTP/static/API integration tests
    test_static_contract.py        # accessible/responsive UI contract tests
docs/
  project-audit-desk.md            # startup, scope, actions, troubleshooting
```

---

### Task 1: Repository Boundary and Source Adapters

**Files:**
- Create: `tools/project_audit/__init__.py`
- Create: `tools/project_audit/paths.py`
- Create: `tools/project_audit/sources.py`
- Create: `tests/project_audit/__init__.py`
- Create: `tests/project_audit/helpers.py`
- Create: `tests/project_audit/test_paths.py`
- Create: `tests/project_audit/test_sources.py`

**Interfaces:**
- Produces: `RepositoryPaths(root: Path)`, `RepositoryPaths.resolve_text_path(relative: str) -> Path`
- Produces: `read_csv_records(path) -> list[dict[str, str]]`, `read_json(path) -> object`, `read_markdown(path) -> MarkdownDocument`, `list_repository_files(paths) -> list[FileRecord]`, `run_git_read(paths, arguments) -> GitResult`
- Consumes: only Python standard-library types and a repository root supplied by the caller.

- [ ] **Step 1: Write failing path-security tests**

```python
class RepositoryPathsTests(unittest.TestCase):
    def test_accepts_text_file_below_root(self):
        paths = RepositoryPaths(self.repo)
        self.assertEqual(paths.resolve_text_path("docs/plan.md"), self.repo / "docs/plan.md")

    def test_rejects_traversal_absolute_binary_and_symlink_escape(self):
        paths = RepositoryPaths(self.repo)
        for value in ("../secret", "/etc/passwd", "asset.png", "escape/secret.md"):
            with self.subTest(value=value), self.assertRaises(PathAccessError):
                paths.resolve_text_path(value)
```

- [ ] **Step 2: Run the path tests and verify RED**

Run: `python3 -m unittest tests.project_audit.test_paths -v`  
Expected: import failure for `tools.project_audit.paths`.

- [ ] **Step 3: Implement the canonical repository boundary**

```python
TEXT_SUFFIXES = {".md", ".csv", ".json", ".py", ".txt", ".toml", ".yml", ".yaml"}

class RepositoryPaths:
    def __init__(self, root: Path):
        self.root = root.resolve(strict=True)

    def resolve_text_path(self, relative: str) -> Path:
        if not relative or "\x00" in relative or Path(relative).is_absolute():
            raise PathAccessError("INVALID_RELATIVE_PATH")
        candidate = (self.root / relative).resolve(strict=True)
        if not candidate.is_relative_to(self.root):
            raise PathAccessError("PATH_OUTSIDE_REPOSITORY")
        if not candidate.is_file() or candidate.suffix.lower() not in TEXT_SUFFIXES:
            raise PathAccessError("FILE_TYPE_NOT_PREVIEWABLE")
        return candidate
```

- [ ] **Step 4: Write failing adapter tests**

Cover quoted CSV fields, malformed JSON with path-bearing diagnostics, Markdown heading/checklist extraction, stable file ordering, Git success, and Git-unavailable degradation. Assert `FileRecord.path` is always repository-relative and POSIX-formatted.

- [ ] **Step 5: Run adapter tests and verify RED**

Run: `python3 -m unittest tests.project_audit.test_sources -v`  
Expected: missing adapter types and functions.

- [ ] **Step 6: Implement focused source adapters**

Define immutable dataclasses `MarkdownDocument`, `MarkdownHeading`, `ChecklistItem`, `FileRecord`, and `GitResult`. Use `csv.DictReader`, `json.load`, line-based Markdown extraction, stable `path.as_posix()` ordering, and `subprocess.run(["git", *arguments], cwd=root, shell=False, timeout=10, capture_output=True, text=True)`.

- [ ] **Step 7: Run focused tests and static checks**

Run: `python3 -m unittest tests.project_audit.test_paths tests.project_audit.test_sources -v`  
Expected: all tests pass.  
Run: `python3 -m py_compile tools/project_audit/*.py tests/project_audit/*.py`  
Expected: exit 0.

- [ ] **Step 8: Commit Task 1**

```bash
git add tools/project_audit tests/project_audit
git commit -m "feat: add project audit source boundary"
```

---

### Task 2: Normalized Repository Snapshot

**Files:**
- Create: `tools/project_audit/snapshot.py`
- Create: `tests/project_audit/test_snapshot.py`
- Modify: `tools/project_audit/__init__.py`

**Interfaces:**
- Consumes: `RepositoryPaths`, adapter records from Task 1.
- Produces: `ProjectSnapshotBuilder(paths).overview() -> dict[str, object]`
- Produces: `records(kind)`, `fixtures()`, `files(query)`, `file_detail(relative)`, `git_status()`, `git_log(limit)`, and `git_diff(relative)` JSON-ready payloads.

- [ ] **Step 1: Write failing overview authority tests**

```python
def test_overview_uses_explicit_sources_and_links_evidence(self):
    payload = ProjectSnapshotBuilder(RepositoryPaths(repo)).overview()
    self.assertEqual(payload["repository"]["branch"], "main")
    self.assertGreater(payload["counts"]["tracked_files"], 0)
    self.assertTrue(payload["passage"][0]["evidence"]["path"])
    self.assertNotIn("percent_complete", json.dumps(payload))
```

Add real-repository assertions for the current repository: Track A Week 1 and Week 2 are complete, Articles is next, fixture totals equal discovered fixture files, and every overview card includes a source path or explicit `unknown` state.

- [ ] **Step 2: Run snapshot tests and verify RED**

Run: `python3 -m unittest tests.project_audit.test_snapshot -v`  
Expected: missing `ProjectSnapshotBuilder`.

- [ ] **Step 3: Implement normalized summary builders**

Use these payload keys exactly:

```python
{
  "generated_at": "ISO-8601 UTC",
  "repository": {"root", "branch", "upstream", "ahead", "behind", "clean", "warnings"},
  "counts": {"tracked_files", "documents", "prototype_files", "fixtures", "test_definitions"},
  "passage": [{"id", "label", "state", "summary", "evidence"}],
  "next_work": {"label", "summary", "track", "evidence"} | None,
  "latest_evidence": [{"kind", "label", "state", "source"}],
  "warnings": [{"code", "message", "source"}],
}
```

Parse Track A numbered items only from the bounded `Current and Next M0 Work Packages` section. Count Python test definitions with `ast` without importing or running test modules. Discover fixtures by directories named `fixtures`, `grievance-fixtures`, and `vote-fixtures`.

- [ ] **Step 4: Add detail-payload tests**

Assert CSV kinds are restricted to `decisions`, `dependencies`, `scope`, and `research`; file search is case-insensitive; fixture JSON preserves raw content plus summary metadata; Git log caps `limit` to `1..100`; diff paths pass `RepositoryPaths`; oversized previews are truncated with exact flags.

- [ ] **Step 5: Implement detail builders and scoped warnings**

Return envelopes shaped as `{"generated_at", "data", "warnings"}`. A malformed individual file adds `SOURCE_PARSE_FAILED` with its relative path and does not prevent other files from appearing.

- [ ] **Step 6: Run snapshot and regression tests**

Run: `python3 -m unittest tests.project_audit.test_snapshot -v`  
Expected: all snapshot tests pass.  
Run: `python3 -m unittest discover -s tests -p 'test_*.py'`  
Expected: existing 99 tests plus new audit tests pass.

- [ ] **Step 7: Commit Task 2**

```bash
git add tools/project_audit/snapshot.py tools/project_audit/__init__.py tests/project_audit/test_snapshot.py
git commit -m "feat: build live project audit snapshots"
```

---

### Task 3: Allow-Listed Asynchronous Actions

**Files:**
- Create: `tools/project_audit/actions.py`
- Create: `tests/project_audit/test_actions.py`

**Interfaces:**
- Produces: `ActionRunner(root, python_executable=sys.executable, timeout_seconds=60, output_limit=131072)`
- Produces: `start(action_name: str) -> ActionRecord`, `get(run_id: str) -> ActionRecord`
- Produces: `open_file(relative_path: str, paths: RepositoryPaths) -> OpenFileResult`
- Consumes: the validated repository root and Task 1 path boundary.

- [ ] **Step 1: Write failing allow-list and lifecycle tests**

Assert unknown names return `ACTION_NOT_ALLOWED`; `tests` and `week2-verifier` use exact argument arrays; duplicate concurrent starts return `ACTION_ALREADY_RUNNING`; successful, failed, timed-out, and output-truncated records expose exact states and timestamps.

- [ ] **Step 2: Run action tests and verify RED**

Run: `python3 -m unittest tests.project_audit.test_actions -v`  
Expected: missing `ActionRunner`.

- [ ] **Step 3: Implement the action registry and immutable public record**

```python
ACTION_SPECS = {
    "tests": lambda python: [python, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
    "week2-verifier": lambda python: [python, "tools/verify_m0_week2.py"],
}
```

Use one background thread per accepted run and a lock-protected registry. Use `Popen(..., shell=False, start_new_session=True)` and `communicate(timeout=60)`. On timeout terminate the process group, then record `timed_out`. Truncate combined output to the final 131072 UTF-8 bytes and set `output_truncated: true`.

- [ ] **Step 4: Add file-open boundary tests**

Inject the platform opener function in tests. Assert a valid path yields `opened`; traversal and binary paths are rejected before launch; macOS uses `open`, Windows uses `os.startfile`, and Linux uses `xdg-open` without a shell.

- [ ] **Step 5: Implement validated file opening**

Keep file opening separate from verification runs. It accepts only the path returned by `resolve_text_path`, catches launcher errors, and returns stable states `opened`, `unsupported`, or `failed`.

- [ ] **Step 6: Run action tests and regression suite**

Run: `python3 -m unittest tests.project_audit.test_actions -v`  
Expected: all action tests pass.  
Run: `python3 -m unittest discover -s tests -p 'test_*.py'`  
Expected: all tests pass.

- [ ] **Step 7: Commit Task 3**

```bash
git add tools/project_audit/actions.py tests/project_audit/test_actions.py
git commit -m "feat: add safe project audit actions"
```

---

### Task 4: Local HTTP Server and API

**Files:**
- Create: `tools/project_audit/server.py`
- Create: `tools/run_project_audit.py`
- Create: `tests/project_audit/test_server.py`

**Interfaces:**
- Consumes: `ProjectSnapshotBuilder`, `ActionRunner`, `RepositoryPaths`.
- Produces: `create_server(root: Path, port: int = 8765) -> ThreadingHTTPServer`
- Produces endpoints: `/api/overview`, `/api/files`, `/api/file`, `/api/records`, `/api/fixtures`, `/api/git/status`, `/api/git/log`, `/api/git/diff`, `/api/actions`, `/api/actions/{run_id}`, `/api/open-file`.

- [ ] **Step 1: Write failing route and envelope tests**

Start the server on port `0` in a test thread. Assert static `/` loads, JSON routes use UTF-8 and `Cache-Control: no-store`, unknown routes return `404`, malformed parameters return stable `400` codes, and unhandled adapter failures return a sanitized `500 INTERNAL_ERROR` envelope.

- [ ] **Step 2: Run server tests and verify RED**

Run: `python3 -m unittest tests.project_audit.test_server -v`  
Expected: missing server factory.

- [ ] **Step 3: Implement read-only GET routes**

Use `BaseHTTPRequestHandler`, `urllib.parse.urlsplit`, and `parse_qs`. Keep route dispatch in a fixed dictionary. JSON envelopes are:

```json
{"ok": true, "data": {}, "warnings": [], "generated_at": "..."}
{"ok": false, "error": {"code": "...", "message": "..."}}
```

Serve static files only from `tools/project_audit/static` with exact MIME types and no directory listing.

- [ ] **Step 4: Add failing action POST tests**

Assert `/api/actions` accepts only `{"action":"tests"}` or `{"action":"week2-verifier"}`; rejects unknown JSON members, oversized bodies, non-JSON media types, and unknown actions; and returns `202` with a run ID. Assert polling returns the registered record. Assert `/api/open-file` accepts only `{"path":"..."}`.

- [ ] **Step 5: Implement bounded POST parsing and action routes**

Reject request bodies above 4096 bytes before reading them. Require `Content-Type: application/json`. Perform exact-key validation. Do not expose command arguments in writable form.

- [ ] **Step 6: Implement the executable entry point**

`python3 tools/run_project_audit.py` discovers the repository root from the script location, binds `127.0.0.1:8765`, prints exactly one local URL plus a stop hint, and shuts down cleanly on Ctrl-C. Optional CLI `--port` accepts integers `1024..65535` only.

- [ ] **Step 7: Run API tests and regression suite**

Run: `python3 -m unittest tests.project_audit.test_server -v`  
Expected: all server tests pass.  
Run: `python3 -m unittest discover -s tests -p 'test_*.py'`  
Expected: all tests pass.

- [ ] **Step 8: Commit Task 4**

```bash
git add tools/project_audit/server.py tools/run_project_audit.py tests/project_audit/test_server.py
git commit -m "feat: serve project audit API locally"
```

---

### Task 5: Captain's Chart Application Shell

**Files:**
- Create: `tools/project_audit/static/index.html`
- Create: `tools/project_audit/static/styles.css`
- Create: `tools/project_audit/static/api.js`
- Create: `tools/project_audit/static/app.js`
- Create: `tests/project_audit/test_static_contract.py`

**Interfaces:**
- Consumes: Task 4 JSON endpoints.
- Produces: `api.get(path)`, `api.post(path, body)`, `api.pollAction(runId, onUpdate)`.
- Produces: browser routes `overview`, `passage`, `risks`, `files`, `decisions`, `dependencies`, `scope`, `research`, `fixtures`, `tests`, `audits`, `git-history`, and `working-changes`.

- [ ] **Step 1: Write failing semantic and accessibility contract tests**

Parse static source text and assert it contains one `main`, a skip link, labeled primary navigation, live status region, dialog/evidence drawer, global-search dialog, viewport metadata, module script, reduced-motion media query, focus-visible rules, mobile breakpoint, 44px touch minimum, and no external script/style/font URL.

- [ ] **Step 2: Run static contract tests and verify RED**

Run: `python3 -m unittest tests.project_audit.test_static_contract -v`  
Expected: missing static assets.

- [ ] **Step 3: Implement semantic application shell and visual tokens**

Define the approved colors as CSS properties: `--atlantic:#17292d`, `--quarterdeck:#102125`, `--parchment:#e9e2cf`, `--brass:#d7a84e`, `--sea-glass:#607a78`, and `--signal:#d47b63`. Use Georgia for display, system sans for controls, and system monospace for evidence. Build persistent desktop rail, compact mobile bottom navigation, main content, status banner, evidence drawer, search dialog, and toast region.

- [ ] **Step 4: Implement API client and explicit UI states**

`api.js` must throw `ApiError(code, message, status)` for failed envelopes and support abortable GET requests. `app.js` must render `loading`, `ready`, `warning`, `error`, `stale`, and `empty` states with plain-language recovery actions.

- [ ] **Step 5: Implement Captain's Chart overview**

Render branch/upstream state, milestone passage, ship-condition counts, next order, captain's journal, latest evidence, warnings, and generated time. Every metric and route node must include a source-control button that opens the evidence drawer; `unknown` values must never render as zero.

- [ ] **Step 6: Run static and server tests**

Run: `python3 -m unittest tests.project_audit.test_static_contract tests.project_audit.test_server -v`  
Expected: all tests pass.

- [ ] **Step 7: Commit Task 5**

```bash
git add tools/project_audit/static tests/project_audit/test_static_contract.py
git commit -m "feat: build captain chart overview"
```

---

### Task 6: Detail Views, Search, Evidence, and Safe Actions

**Files:**
- Modify: `tools/project_audit/static/app.js`
- Modify: `tools/project_audit/static/styles.css`
- Modify: `tools/project_audit/static/index.html`
- Modify: `tests/project_audit/test_static_contract.py`
- Modify: `tests/project_audit/test_server.py`

**Interfaces:**
- Consumes: all Task 4 endpoints and Task 5 shell helpers.
- Produces: filterable records, file and fixture explorers, Git views, evidence drawer, Command/Control+K search, action cards, and file-open/copy-path controls.

- [ ] **Step 1: Extend failing static behavior contracts**

Assert source contains exact view IDs, URL `history.pushState` and `popstate` handling, `metaKey || ctrlKey` search shortcut, dialog focus restoration, Escape close behavior, clipboard failure handling, action polling, timeout/failure labels, and no calls to `eval`, `Function`, `innerHTML`, or browser storage.

- [ ] **Step 2: Run focused tests and verify RED**

Run: `python3 -m unittest tests.project_audit.test_static_contract -v`  
Expected: missing behavior markers.

- [ ] **Step 3: Implement record, file, fixture, and Git views**

Use DOM node creation and `textContent`, never HTML interpolation. Implement the named Decisions, Dependencies, Scope, Research, Fixture Explorer, Git History, and Working Changes views. Tables use semantic headers on desktop and CSS-generated labeled cards on mobile. Filters serialize to `?view=<id>&query=<value>&state=<value>`. File previews show truncation explicitly. Raw JSON uses escaped text in `pre`.

- [ ] **Step 4: Implement global search and evidence drawer**

Search locally within currently fetched lightweight indexes and fetch file results from `/api/files?query=`. The drawer shows source kind, relative path, stable ID, generated/read time, warnings, and actions allowed for that source. Opening and closing manages focus exactly as specified.

- [ ] **Step 5: Implement action lifecycle and local file controls**

Tests and verifier buttons POST a named action, disable duplicate starts, poll every 500ms, and render elapsed time, final state, duration, summary, and bounded log. Copy path uses `navigator.clipboard.writeText`; editor open POSTs only a validated relative path. Both actions announce success or concrete failure in the live region.

- [ ] **Step 6: Implement responsive and reduced-motion behavior**

At `900px`, collapse the two-column chart and retain compact rail; at `680px`, replace rail with bottom navigation and convert tables to record cards. Use `min-height:44px` for touch controls, `:focus-visible` brass outlines, `@media (prefers-reduced-motion: reduce)` to remove transitions, and width constraints that remain usable at 200% zoom.

- [ ] **Step 7: Run all project-audit tests and full regression suite**

Run: `python3 -m unittest discover -s tests/project_audit -p 'test_*.py' -v`  
Expected: all project-audit tests pass.  
Run: `python3 -m unittest discover -s tests -p 'test_*.py'`  
Expected: all existing and new tests pass.

- [ ] **Step 8: Commit Task 6**

```bash
git add tools/project_audit/static tests/project_audit/test_static_contract.py tests/project_audit/test_server.py
git commit -m "feat: complete project audit interactions"
```

---

### Task 7: Documentation and End-to-End Delivery Gate

**Files:**
- Create: `docs/project-audit-desk.md`
- Modify: `README.md`
- Modify: `.gitignore`
- Modify: `tests/project_audit/test_snapshot.py`

**Interfaces:**
- Consumes: complete server and UI from Tasks 1–6.
- Produces: documented local startup and verified release gate.

- [ ] **Step 1: Add failing real-repository delivery assertions**

Assert the current repository overview returns a cleanly serializable payload, every overview metric has evidence or explicit unknown state, all registered detail kinds load, the static root loads, and a before/after Git status comparison is identical after every GET endpoint and the two verification actions.

- [ ] **Step 2: Run delivery tests and verify any missing integration behavior fails**

Run: `python3 -m unittest tests.project_audit.test_snapshot tests.project_audit.test_server -v`  
Expected: new end-to-end assertions expose any missing integration behavior.

- [ ] **Step 3: Close integration gaps only**

Correct the specific adapters, payload links, route handling, or action results identified by Step 2. Do not add new dashboard features.

- [ ] **Step 4: Write concise operator documentation**

Document:

```text
Start: python3 tools/run_project_audit.py
Open:  http://127.0.0.1:8765
Stop:  Ctrl-C in the server terminal
```

Explain live reads versus explicit executable evidence, the exact safe-action allow-list, localhost-only boundary, source-warning behavior, supported text previews, and troubleshooting for a busy port, missing Git, a failed editor launcher, a timed-out audit, and malformed source data.

- [ ] **Step 5: Add README entry and ignore runtime-only audit artifacts**

Add one `Project audit desk` section linking the operator document. Ignore only `.project-audit/` runtime output if the implementation creates it; do not ignore source, tests, or evidence.

- [ ] **Step 6: Run the complete automated gate**

Run: `python3 -m unittest discover -s tests -p 'test_*.py' -v`  
Expected: all tests pass.  
Run: `python3 tools/verify_m0_week2.py`  
Expected: `M0 Week 2 verification passed: 10 economy fixtures, 5 grievance fixtures, 5 vote fixtures`.  
Run: `python3 -m py_compile tools/run_project_audit.py tools/project_audit/*.py tests/project_audit/*.py`  
Expected: exit 0.  
Run: `git diff --check`  
Expected: exit 0.

- [ ] **Step 7: Run localhost smoke checks**

Start the server, request `/`, `/api/overview`, `/api/records?kind=decisions`, `/api/fixtures`, and `/api/git/status`, and confirm each returns success. Trigger both approved actions, poll them to terminal state, and confirm repository status is unchanged.

- [ ] **Step 8: Perform manual visual acceptance**

Inspect desktop and mobile-width layouts. Verify milestone route, evidence drawer, record filters, global search, tests action, verifier action, focus order, Escape close, 200% zoom, reduced motion, stale/error banners, and output overflow. Record any failure as a test before correcting it.

- [ ] **Step 9: Commit Task 7**

```bash
git add README.md .gitignore docs/project-audit-desk.md tests/project_audit/test_snapshot.py
git commit -m "docs: deliver local project audit desk"
```

- [ ] **Step 10: Final branch review**

Review the complete diff against `docs/superpowers/specs/2026-07-16-project-audit-desk-design.md`. Reject completion if any Version 1 acceptance criterion lacks either an automated assertion or recorded manual check.
