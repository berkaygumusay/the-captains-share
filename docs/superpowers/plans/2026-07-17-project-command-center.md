# Project Command Center Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the read-only Project Audit Desk into a meeting-ready, source-aware Project Command Center with a Meeting Brief, Project Map, controlled CRUD, diff confirmation, rollback, audit history, and persistent verification provenance.

**Architecture:** Keep the localhost-only Python server and browser-native JavaScript surface. Add an Authority Registry above all repository sources, derive coherent Meeting Brief and Project Map snapshots through a read plane, and route every mutation through a two-phase prepare/apply Command Service with revision checks, atomic writes, and an append-only audit journal. Retain the existing read-only views while replacing their generic presentation incrementally.

**Tech Stack:** Python 3 standard library, `unittest`, `http.server`, browser-native ES modules, semantic HTML, CSS custom properties and animations, Git CLI read operations, JSON/CSV/Markdown repository sources.

## Global Constraints

- Work only on branch `codex/project-command-center`.
- The server binds to `127.0.0.1` only.
- The browser application has no frontend build step and loads only local assets.
- No arbitrary repository file PUT, PATCH, DELETE, shell input, or executable input.
- No Git reset, checkout, merge, rebase, force, automatic commit, or automatic push.
- Every mutation requires prepare, exact diff, explicit apply, revision recheck, atomic write, and audit record.
- Accepted decisions append a linked successor; they are never silently rewritten.
- Archival is the default destructive action; governed history and gate evidence are not physically deleted.
- All path, file, fixture, diff, process-output, request, response, and concurrency boundaries are explicit and tested.
- UI copy is Turkish; stable IDs, paths, source values, fixture, Watch, Articles, Captain's Share, Crown Pressure, and Git remain unchanged.
- All views remain keyboard reachable, usable at 200% zoom, available on mobile, and compatible with `prefers-reduced-motion`.
- Tests must use a known working Node runtime for ES-module checks; skipped JavaScript contract tests do not count as completion.

---

## Planned File Structure

### Backend modules

- `tools/project_audit/authority.py` — declarative resource policies and capability lookup.
- `tools/project_audit/safe_io.py` — byte-bounded reads, atomic multi-file replacement, backup, and rollback.
- `tools/project_audit/project_state.py` — coherent snapshot IDs, Meeting Brief, search index, and Project Map graph.
- `tools/project_audit/resource_store.py` — schema-aware JSON/CSV/Markdown resource load and serialization.
- `tools/project_audit/commands.py` — prepare/apply/cancel/restore command lifecycle and optimistic locking.
- `tools/project_audit/audit.py` — append-only JSONL audit journal and bounded reads.
- `tools/project_audit/jobs.py` — declarative verification jobs, bounded live output, cancellation, and history.
- `tools/project_audit/server.py` — HTTP routing, envelopes, local session capability, Host/Origin validation.
- `tools/project_audit/snapshot.py` — compatibility read endpoints delegating to the new read plane.

### Frontend modules

- `tools/project_audit/static/dom.js` — safe element creation, linked text, focus, and announcement helpers.
- `tools/project_audit/static/state.js` — current snapshot, freshness, active view, command, and job state.
- `tools/project_audit/static/meeting-brief.js` — Meeting Brief and attention queue rendering.
- `tools/project_audit/static/project-map.js` — relationship graph, filters, selection, and Codex context panel.
- `tools/project_audit/static/editor.js` — quick editor, full editor, dirty state, prepare diff, apply, conflicts, and restore.
- `tools/project_audit/static/jobs.js` — persistent job cards and live run output.
- `tools/project_audit/static/app.js` — navigation and view orchestration only.
- `tools/project_audit/static/index.html` — reorganized semantic shell and mobile navigation.
- `tools/project_audit/static/styles.css` — Meeting Brief, Project Map, editor, responsive, and motion styling.

### Repository data and tests

- `docs/production/project-command-center.json` — schema-versioned risks, actions, and meeting notes.
- `docs/production/project-command-audit.jsonl` — append-only command history.
- `docs/production/project-command-job-history.json` — bounded persistent verification history.
- `tests/project_audit/test_safe_io.py`
- `tests/project_audit/test_authority.py`
- `tests/project_audit/test_project_state.py`
- `tests/project_audit/test_resource_store.py`
- `tests/project_audit/test_commands.py`
- `tests/project_audit/test_audit.py`
- `tests/project_audit/test_jobs.py`
- `tests/project_audit/test_server.py`
- `tests/project_audit/test_static_contract.py`
- `tests/project_audit/test_browser_contract.py`

---

### Task 1: Harden Existing Read and Process Boundaries

**Files:**
- Create: `tools/project_audit/safe_io.py`
- Create: `tests/project_audit/test_safe_io.py`
- Modify: `tools/project_audit/paths.py`
- Modify: `tools/project_audit/snapshot.py`
- Modify: `tools/project_audit/actions.py`
- Modify: `tests/project_audit/test_snapshot.py`
- Modify: `tests/project_audit/test_actions.py`

**Interfaces:**
- Consumes: `RepositoryPaths.resolve_text_path(relative: str) -> Path`.
- Produces: `read_limited_bytes(path: Path, limit: int) -> LimitedBytes`, `atomic_replace_many(changes: Mapping[Path, bytes]) -> AtomicWriteResult`, and `RepositoryPaths.resolve_registered_file(relative: str, suffixes: set[str]) -> Path`.

- [ ] **Step 1: Write failing bounded-read, symlink, rollback, and action-cleanup tests**

```python
def test_read_limited_bytes_never_buffers_past_limit(self) -> None:
    path = self.repo / "docs" / "large.md"
    path.write_bytes(b"x" * 4096)
    result = read_limited_bytes(path, 128)
    self.assertEqual(len(result.data), 128)
    self.assertTrue(result.truncated)
    self.assertEqual(result.total_size, 4096)

def test_fixture_symlink_escape_is_rejected(self) -> None:
    outside = Path(self.temp.name) / "outside.json"
    outside.write_text('{"id":"outside"}', encoding="utf-8")
    link = self.repo / "prototypes" / "combat" / "fixtures" / "escape.json"
    link.symlink_to(outside)
    payload = ProjectSnapshotBuilder(RepositoryPaths(self.repo)).fixtures()
    self.assertEqual(payload["data"], [])
    self.assertEqual(payload["warnings"][0]["code"], "PATH_OUTSIDE_REPOSITORY")

def test_atomic_replace_many_rolls_back_when_second_replace_fails(self) -> None:
    first = self.repo / "docs" / "one.md"
    second = self.repo / "docs" / "two.md"
    first.write_text("one", encoding="utf-8")
    second.write_text("two", encoding="utf-8")
    with self.assertRaises(AtomicWriteError):
        atomic_replace_many(
            {first: b"ONE", second: b"TWO"},
            replacer=FailOnTarget(second),
        )
    self.assertEqual(first.read_text(encoding="utf-8"), "one")
    self.assertEqual(second.read_text(encoding="utf-8"), "two")

def test_unexpected_action_failure_clears_active_run(self) -> None:
    runner = ActionRunner(self.repo, action_specs={"bad": [sys.executable, "-c", "print('ok')"]})
    runner._execute_process = lambda command: (_ for _ in ()).throw(UnicodeError("decode"))
    failed = self._wait(runner, runner.start("bad").run_id)
    self.assertEqual(failed.state, "failed")
    self.assertIsNotNone(runner.start("bad").run_id)
```

- [ ] **Step 2: Run focused tests and verify the new contracts fail**

Run:

```bash
python3 -m unittest tests.project_audit.test_safe_io tests.project_audit.test_snapshot tests.project_audit.test_actions -v
```

Expected: FAIL because `safe_io`, registered fixture containment, rollback, and guaranteed action cleanup do not exist.

- [ ] **Step 3: Implement bounded reads, registered-file resolution, atomic rollback, and `finally` cleanup**

```python
@dataclass(frozen=True)
class LimitedBytes:
    data: bytes
    total_size: int
    truncated: bool


def read_limited_bytes(path: Path, limit: int) -> LimitedBytes:
    if limit <= 0:
        raise ValueError("READ_LIMIT_INVALID")
    total_size = path.stat().st_size
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    return LimitedBytes(data[:limit], total_size, len(data) > limit or total_size > limit)


def atomic_replace_many(
    changes: Mapping[Path, bytes],
    *,
    replacer: Callable[[Path, Path], None] = os.replace,
) -> AtomicWriteResult:
    ordered = [(Path(path), content) for path, content in sorted(changes.items(), key=lambda item: str(item[0]))]
    originals = {path: path.read_bytes() for path, _ in ordered}
    staged: dict[Path, Path] = {}
    replaced: list[Path] = []
    try:
        for path, content in ordered:
            descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            staged[path] = Path(name)
        for path, _ in ordered:
            replacer(staged[path], path)
            replaced.append(path)
        return AtomicWriteResult(tuple(replaced), False)
    except Exception as error:
        for path in reversed(replaced):
            path.write_bytes(originals[path])
        raise AtomicWriteError("ATOMIC_REPLACE_FAILED") from error
    finally:
        for staged_path in staged.values():
            staged_path.unlink(missing_ok=True)
```

Update `ProjectSnapshotBuilder.file_detail()` to call `read_limited_bytes()` and update `fixtures()` to resolve every JSON source through `resolve_registered_file()`. Wrap all `ActionRunner._execute()` terminal-state and `_active_run_id` updates in `finally`, converting unexpected errors into a failed record.

- [ ] **Step 4: Run the focused and full suites**

Run:

```bash
python3 -m unittest tests.project_audit.test_safe_io tests.project_audit.test_snapshot tests.project_audit.test_actions -v
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected: focused tests PASS; full suite reports at least 139 passing tests and no JavaScript-contract skip when invoked with the bundled Node path.

- [ ] **Step 5: Commit the hardened boundary**

```bash
git add tools/project_audit/safe_io.py tools/project_audit/paths.py tools/project_audit/snapshot.py tools/project_audit/actions.py tests/project_audit/test_safe_io.py tests/project_audit/test_snapshot.py tests/project_audit/test_actions.py
git commit -m "fix: harden project audit read boundaries"
```

---

### Task 2: Add the Authority Registry and Managed Project Data

**Files:**
- Create: `tools/project_audit/authority.py`
- Create: `tools/project_audit/resource_store.py`
- Create: `docs/production/project-command-center.json`
- Create: `tests/project_audit/test_authority.py`
- Create: `tests/project_audit/test_resource_store.py`

**Interfaces:**
- Consumes: `RepositoryPaths`, `read_limited_bytes()`.
- Produces: `ResourcePolicy`, `AuthorityRegistry.policy(kind)`, `ResourceStore.list(kind)`, `ResourceStore.get(kind, resource_id)`, `ResourceStore.serialize(kind, records)`, and `ResourceRevision`.

- [ ] **Step 1: Write failing policy, schema, serialization, and revision tests**

```python
def test_registry_exposes_only_named_capabilities(self) -> None:
    registry = default_authority_registry()
    self.assertEqual(registry.policy("decisions").commands, frozenset({"decision.append"}))
    self.assertIn("work.transition", registry.policy("work").commands)
    with self.assertRaisesRegex(AuthorityError, "RESOURCE_KIND_NOT_REGISTERED"):
        registry.policy("arbitrary-files")

def test_command_center_json_has_stable_schema(self) -> None:
    store = ResourceStore(RepositoryPaths(self.repo), test_registry())
    payload = store.document("command-center")
    self.assertEqual(payload["schema_version"], 1)
    self.assertEqual(payload["risks"], [])
    self.assertEqual(payload["actions"], [])
    self.assertEqual(payload["meeting_notes"], [])

def test_csv_round_trip_preserves_header_and_quoting(self) -> None:
    records = self.store.list("decisions")
    encoded = self.store.serialize("decisions", records)
    self.assertEqual(encoded, (self.repo / "docs/production/decision-log.csv").read_bytes())

def test_revision_changes_when_source_bytes_change(self) -> None:
    first = self.store.revision("work")
    self.append_dependency_row("M0W3-01")
    second = self.store.revision("work")
    self.assertNotEqual(first.sha256, second.sha256)
```

- [ ] **Step 2: Run registry/store tests and verify failure**

Run:

```bash
python3 -m unittest tests.project_audit.test_authority tests.project_audit.test_resource_store -v
```

Expected: FAIL because the registry, resource store, and command-center document do not exist.

- [ ] **Step 3: Implement immutable policies and deterministic stores**

```python
@dataclass(frozen=True)
class ResourcePolicy:
    kind: str
    path: str
    format: str
    id_field: str
    collection: Optional[str]
    mutable_fields: frozenset[str]
    commands: frozenset[str]
    max_bytes: int = 1_048_576
    archival: str = "forbidden"


class AuthorityRegistry:
    def __init__(self, policies: Iterable[ResourcePolicy]):
        policy_list = tuple(policies)
        self._policies = {policy.kind: policy for policy in policy_list}
        if len(self._policies) != len(policy_list):
            raise AuthorityError("RESOURCE_KIND_DUPLICATED")

    def policy(self, kind: str) -> ResourcePolicy:
        try:
            return self._policies[kind]
        except KeyError as error:
            raise AuthorityError("RESOURCE_KIND_NOT_REGISTERED") from error


@dataclass(frozen=True)
class ResourceRevision:
    kind: str
    path: str
    sha256: str


def revision_for(kind: str, path: Path) -> ResourceRevision:
    return ResourceRevision(kind, path.as_posix(), hashlib.sha256(path.read_bytes()).hexdigest())
```

Create `project-command-center.json` with the exact initial payload:

```json
{
  "schema_version": 1,
  "risks": [],
  "actions": [],
  "meeting_notes": [],
  "archive": []
}
```

Register `work`, `decisions`, `scope`, `research`, `risks`, `actions`, `meeting-notes`, and `fixtures` with explicit field and capability allow-lists. Serialize CSV with its original field order and `lineterminator="\n"`; serialize JSON with UTF-8, two-space indentation, stable insertion order, and a terminal newline.

- [ ] **Step 4: Run registry/store and full tests**

Run:

```bash
python3 -m unittest tests.project_audit.test_authority tests.project_audit.test_resource_store -v
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected: PASS with deterministic byte-for-byte round trips and no existing snapshot regression.

- [ ] **Step 5: Commit the authority layer**

```bash
git add tools/project_audit/authority.py tools/project_audit/resource_store.py docs/production/project-command-center.json tests/project_audit/test_authority.py tests/project_audit/test_resource_store.py
git commit -m "feat: add project authority registry"
```

---

### Task 3: Build Coherent Project State, Meeting Brief, Search, and Project Map APIs

**Files:**
- Create: `tools/project_audit/project_state.py`
- Create: `tests/project_audit/test_project_state.py`
- Modify: `tools/project_audit/snapshot.py`
- Modify: `tools/project_audit/server.py`
- Modify: `tests/project_audit/test_server.py`

**Interfaces:**
- Consumes: `AuthorityRegistry`, `ResourceStore`, existing Git/source adapters.
- Produces: `ProjectStateBuilder.snapshot()`, `meeting_brief()`, `project_map()`, `search(query)`, and routes `/api/capabilities`, `/api/snapshot`, `/api/meeting-brief`, `/api/project-map`, `/api/search`.

- [ ] **Step 1: Write failing state, relationship, search, and envelope tests**

```python
def test_snapshot_id_changes_with_authoritative_source(self) -> None:
    first = self.builder.snapshot()["snapshot_id"]
    self.append_dependency_row("M0W3-01")
    second = self.builder.snapshot()["snapshot_id"]
    self.assertNotEqual(first, second)

def test_meeting_brief_orders_attention_by_actionability(self) -> None:
    brief = self.builder.meeting_brief()
    self.assertEqual(brief["attention"][0]["kind"], "blocker")
    self.assertIn("owner", brief["focus"])
    self.assertIn("verification", brief["health"])

def test_project_map_connects_work_to_decision_file_test_and_evidence(self) -> None:
    graph = self.builder.project_map()
    edge_types = {edge["type"] for edge in graph["edges"]}
    self.assertTrue({"depends_on", "authorized_by", "implemented_in", "verified_by"}.issubset(edge_types))

def test_search_matches_stable_id_heading_path_and_text(self) -> None:
    kinds = {item["match_kind"] for item in self.builder.search("M0W2")}
    self.assertTrue({"stable_id", "heading", "path", "text"}.intersection(kinds))

def test_new_routes_have_one_standard_envelope(self) -> None:
    status, _, payload = self.request("/api/meeting-brief")
    self.assertEqual(status, 200)
    self.assertEqual(set(payload), {"ok", "generated_at", "snapshot_id", "data", "warnings"})
```

- [ ] **Step 2: Run state/server tests and verify failure**

Run:

```bash
python3 -m unittest tests.project_audit.test_project_state tests.project_audit.test_server -v
```

Expected: FAIL because normalized state and the new routes do not exist.

- [ ] **Step 3: Implement coherent snapshot IDs and bounded graph/search projections**

```python
def _snapshot_id(head: str, revisions: Sequence[ResourceRevision], worktree: str) -> str:
    digest = hashlib.sha256()
    digest.update(head.encode("utf-8"))
    digest.update(worktree.encode("utf-8"))
    for revision in sorted(revisions, key=lambda item: item.kind):
        digest.update(revision.kind.encode("utf-8"))
        digest.update(revision.sha256.encode("ascii"))
    return digest.hexdigest()[:24]


class ProjectStateBuilder:
    def meeting_brief(self) -> dict[str, Any]:
        snapshot = self.snapshot()
        work = snapshot["resources"]["work"]
        attention = sorted(
            self._attention_items(snapshot),
            key=lambda item: (item["priority"], item.get("due_date") or "9999-12-31", item["id"]),
        )
        return {
            "snapshot_id": snapshot["snapshot_id"],
            "freshness": snapshot["freshness"],
            "health": self._health(snapshot),
            "focus": self._current_focus(work),
            "attention": attention,
            "workflow": self._workflow(work),
            "passage": snapshot["passage"],
            "recent_activity": self._recent_activity(snapshot),
        }
```

Represent graph nodes as `{id, kind, label, state, source}` and edges as `{source, target, type}`. Deduplicate by `(kind, id)` and `(source, target, type)`. Bound search to 100 results and return `{id, type, label, source, match_kind, excerpt}` without exposing unregistered files.

- [ ] **Step 4: Run state, server, and full suites**

Run:

```bash
python3 -m unittest tests.project_audit.test_project_state tests.project_audit.test_server -v
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected: PASS; every new endpoint uses the standardized top-level envelope.

- [ ] **Step 5: Commit the read plane**

```bash
git add tools/project_audit/project_state.py tools/project_audit/snapshot.py tools/project_audit/server.py tests/project_audit/test_project_state.py tests/project_audit/test_server.py
git commit -m "feat: expose project command center state"
```

---

### Task 4: Build the Meeting Brief Shell, Responsive Navigation, and Motion Foundation

**Files:**
- Create: `tools/project_audit/static/dom.js`
- Create: `tools/project_audit/static/state.js`
- Create: `tools/project_audit/static/meeting-brief.js`
- Modify: `tools/project_audit/static/index.html`
- Modify: `tools/project_audit/static/app.js`
- Modify: `tools/project_audit/static/styles.css`
- Modify: `tests/project_audit/test_static_contract.py`
- Create: `tests/project_audit/test_browser_contract.py`

**Interfaces:**
- Consumes: `/api/meeting-brief`, existing `api.js`, `file-references.js`.
- Produces: `renderMeetingBrief(root, brief, actions)`, `appState`, accessible grouped navigation, mobile More sheet, stale banner, and shared motion tokens.

- [ ] **Step 1: Write failing shell and executable browser-contract tests**

```python
def test_all_views_remain_reachable_on_mobile(self) -> None:
    self.assertNotIn(".nav-item:nth-of-type(n+6)", self.css)
    self.assertIn('id="more-navigation"', self.html)
    for view in ("overview", "work", "risks", "actions", "dependencies", "decisions", "scope", "research", "files", "project-map", "fixtures", "jobs", "audit", "git-history", "working-changes"):
        self.assertIn(f'data-view="{view}"', self.html)

def test_navigation_exposes_current_view_and_main_focus_contract(self) -> None:
    self.assertIn('aria-current="page"', self.app)
    self.assertIn("focusViewHeading", self.app)
    self.assertIn("announceViewChange", self.app)

def test_meeting_brief_has_required_sections(self) -> None:
    module = (STATIC / "meeting-brief.js").read_text(encoding="utf-8")
    for marker in ("renderHealthStrip", "renderFocus", "renderAttention", "renderWorkflow", "renderPassage", "renderRecentActivity"):
        self.assertIn(marker, module)
```

- [ ] **Step 2: Run static/browser contracts and verify failure**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract tests.project_audit.test_browser_contract -v
```

Expected: FAIL because the modular shell, Meeting Brief, and mobile More navigation do not exist.

- [ ] **Step 3: Implement the modular shell and Meeting Brief**

```javascript
export function renderMeetingBrief(root, brief, actions) {
  const page = element("section", "meeting-brief page-enter");
  page.append(
    renderHealthStrip(brief.health),
    renderFocus(brief.focus, actions),
    renderAttention(brief.attention, actions),
    renderWorkflow(brief.workflow, actions),
    renderPassage(brief.passage),
    renderRecentActivity(brief.recent_activity),
  );
  root.replaceChildren(page);
}

export function setActiveNavigation(view) {
  document.querySelectorAll("[data-view]").forEach((button) => {
    const active = button.dataset.view === view;
    button.classList.toggle("is-active", active);
    if (active) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  });
}
```

Add exact motion tokens and reduced-motion overrides:

```css
:root {
  --motion-fast: 160ms;
  --motion-view: 210ms;
  --motion-drawer: 240ms;
  --ease-out: cubic-bezier(.22, 1, .36, 1);
}
.page-enter { animation: page-enter var(--motion-view) var(--ease-out) both; }
@keyframes page-enter { from { opacity: 0; transform: translateY(8px); } }
@media (prefers-reduced-motion: reduce) {
  .page-enter { animation: none; }
  *, *::before, *::after { scroll-behavior: auto !important; transition-duration: 0.01ms !important; }
}
```

Replace mobile hidden navigation with five primary items and a native dialog More sheet containing every secondary destination. Increase projection-critical metadata to at least 12px and keep every control at least 44px.

- [ ] **Step 4: Run UI contracts and the full suite**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract tests.project_audit.test_browser_contract -v
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected: PASS; no destination is hidden by positional CSS.

- [ ] **Step 5: Commit the Meeting Brief shell**

```bash
git add tools/project_audit/static/dom.js tools/project_audit/static/state.js tools/project_audit/static/meeting-brief.js tools/project_audit/static/index.html tools/project_audit/static/app.js tools/project_audit/static/styles.css tests/project_audit/test_static_contract.py tests/project_audit/test_browser_contract.py
git commit -m "feat: build meeting-ready project brief"
```

---

### Task 5: Add Project Map, Global Search, and Source-Aware Expert Views

**Files:**
- Create: `tools/project_audit/static/project-map.js`
- Modify: `tools/project_audit/static/app.js`
- Modify: `tools/project_audit/static/index.html`
- Modify: `tools/project_audit/static/styles.css`
- Modify: `tests/project_audit/test_static_contract.py`
- Modify: `tests/project_audit/test_browser_contract.py`

**Interfaces:**
- Consumes: `/api/project-map`, `/api/search`, shared DOM/state helpers.
- Produces: `renderProjectMap(root, graph, actions)`, `renderSearchResults(results)`, relationship navigation, Codex context copy, deliberate expert-view column definitions.

- [ ] **Step 1: Write failing Project Map and search behavior contracts**

```python
def test_project_map_module_has_selection_and_context_contract(self) -> None:
    module = (STATIC / "project-map.js").read_text(encoding="utf-8")
    for marker in ("renderProjectMap", "selectNode", "connectedEdges", "renderNodeInspector", "copyCodexContext"):
        self.assertIn(marker, module)

def test_global_search_uses_normalized_search_api_and_request_ordering(self) -> None:
    self.assertIn("/api/search?query=", self.app)
    self.assertIn("searchRequestId", self.app)
    self.assertIn("match_kind", self.app)
    self.assertNotIn("/api/files?query=", self.search_handler_source())

def test_record_views_define_columns_per_resource_kind(self) -> None:
    for kind in ("work", "decisions", "dependencies", "scope", "research"):
        self.assertIn(f'{kind}: [', self.app)
```

- [ ] **Step 2: Run UI contracts and verify failure**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract tests.project_audit.test_browser_contract -v
```

Expected: FAIL because map rendering, normalized search, and deliberate record columns do not exist.

- [ ] **Step 3: Implement bounded SVG-free graph layout and ordered search**

```javascript
export function connectedEdges(graph, nodeId) {
  return graph.edges.filter((edge) => edge.source === nodeId || edge.target === nodeId);
}

export function renderProjectMap(root, graph, actions) {
  const shell = element("section", "project-map page-enter");
  const canvas = element("div", "map-canvas");
  graph.nodes.forEach((node) => {
    const button = element("button", `map-node map-node-${node.kind}`, node.label);
    button.dataset.nodeId = node.id;
    button.addEventListener("click", () => actions.selectNode(node.id));
    canvas.append(button);
  });
  shell.append(canvas, renderNodeInspector(graph, graph.selected_node_id, actions));
  root.replaceChildren(shell);
}

let searchRequestId = 0;
async function performSearch(query) {
  const requestId = ++searchRequestId;
  const payload = await api.get(`/api/search?query=${encodeURIComponent(query)}`);
  if (requestId !== searchRequestId) return;
  renderSearchResults(payload.data);
}
```

Use CSS grid lanes grouped by node kind rather than a physics engine. This keeps the graph deterministic, keyboard navigable, and dependency-free. Render relationship buttons in the inspector so every connected node remains reachable without relying on visual lines.

- [ ] **Step 4: Run UI contracts and full tests**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract tests.project_audit.test_browser_contract -v
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected: PASS with Project Map and search markers; existing file-reference behavior remains intact.

- [ ] **Step 5: Commit Project Map and search**

```bash
git add tools/project_audit/static/project-map.js tools/project_audit/static/app.js tools/project_audit/static/index.html tools/project_audit/static/styles.css tests/project_audit/test_static_contract.py tests/project_audit/test_browser_contract.py
git commit -m "feat: add project map and global search"
```

---

### Task 6: Implement Prepare/Apply Commands, Optimistic Locking, Atomic Writes, and Audit History

**Files:**
- Create: `tools/project_audit/audit.py`
- Create: `tools/project_audit/commands.py`
- Create: `docs/production/project-command-audit.jsonl`
- Create: `tests/project_audit/test_audit.py`
- Create: `tests/project_audit/test_commands.py`
- Modify: `tools/project_audit/resource_store.py`
- Modify: `tools/project_audit/server.py`
- Modify: `tests/project_audit/test_server.py`

**Interfaces:**
- Consumes: `AuthorityRegistry`, `ResourceStore`, `atomic_replace_many()`.
- Produces: `PreparedCommand`, `CommandRecord`, `CommandService.prepare(payload)`, `apply(command_id)`, `cancel(command_id)`, `restore(command_id)`, `AuditJournal.append(record)`, and command API routes.

- [ ] **Step 1: Write failing prepare/apply/conflict/rollback/audit tests**

```python
def test_prepare_returns_diff_without_mutating_repository(self) -> None:
    before = self.source.read_bytes()
    prepared = self.service.prepare({
        "capability": "work.transition",
        "kind": "work",
        "resource_id": "M0W3-01",
        "expected_revision": self.store.revision("work").sha256,
        "changes": {"status": "in_progress", "owner": "Berkay"},
    })
    self.assertIn("-planned", prepared.unified_diff)
    self.assertIn("+in_progress", prepared.unified_diff)
    self.assertEqual(self.source.read_bytes(), before)

def test_apply_rejects_stale_revision_and_preserves_draft(self) -> None:
    prepared = self.prepare_work_transition()
    self.append_dependency_row("M0W3-99")
    with self.assertRaisesRegex(CommandError, "RESOURCE_REVISION_CONFLICT"):
        self.service.apply(prepared.command_id)
    self.assertEqual(self.service.get(prepared.command_id).state, "conflict")

def test_apply_writes_all_files_and_appends_audit_record(self) -> None:
    prepared = self.prepare_work_transition()
    applied = self.service.apply(prepared.command_id)
    self.assertEqual(applied.state, "applied")
    self.assertEqual(self.store.get("work", "M0W3-01")["status"], "in_progress")
    audit = self.journal.get(applied.audit_id)
    self.assertEqual(audit["before_hashes"], prepared.before_hashes)
    self.assertEqual(audit["state"], "applied")

def test_decision_change_appends_successor(self) -> None:
    command = self.prepare_decision_change("DEC-0001", "Updated rule")
    self.service.apply(command.command_id)
    records = self.store.list("decisions")
    self.assertEqual(records[-1]["changes_decision_id"], "DEC-0001")
```

- [ ] **Step 2: Run command/audit/server tests and verify failure**

Run:

```bash
python3 -m unittest tests.project_audit.test_commands tests.project_audit.test_audit tests.project_audit.test_server -v
```

Expected: FAIL because command preparation, audit persistence, and mutation routes do not exist.

- [ ] **Step 3: Implement named command lifecycle and local POST protection**

```python
@dataclass(frozen=True)
class PreparedCommand:
    command_id: str
    capability: str
    kind: str
    resource_id: str
    expected_revisions: dict[str, str]
    before_hashes: dict[str, str]
    changes: dict[str, Any]
    affected_files: tuple[str, ...]
    unified_diff: str
    warnings: tuple[str, ...]
    expires_at: str
    state: str = "prepared"


class CommandService:
    def apply(self, command_id: str) -> CommandRecord:
        prepared = self._require_state(command_id, "prepared")
        with self._lock:
            self._check_expiry(prepared)
            self._check_revisions(prepared.expected_revisions)
            serialized = self._serialize_changes(prepared)
            try:
                result = atomic_replace_many(serialized)
                self._validate_final_state(prepared)
            except Exception as error:
                record = self._record_failure(prepared, error)
                raise CommandError(record.error_code) from error
            audit_id = self._audit_applied(prepared, result)
            return self._record_applied(prepared, audit_id)
```

Server POST handlers must require all three checks before reading the command payload:

```python
def _require_local_mutation(self) -> None:
    if self.headers.get("Host") not in self.server.allowed_hosts:
        raise RequestError("HOST_NOT_ALLOWED")
    origin = self.headers.get("Origin")
    if origin not in self.server.allowed_origins:
        raise RequestError("ORIGIN_NOT_ALLOWED")
    if self.headers.get("X-Project-Session") != self.server.session_capability:
        raise RequestError("SESSION_CAPABILITY_INVALID")
```

Add `GET /api/session`, which returns the short-lived session capability only
to the same browser origin. `api.js` retains it in memory, never in
`localStorage` or `sessionStorage`, and adds `X-Project-Session` to command and
job POST requests. The server emits no CORS allow headers, rejects non-local
`Host`, and rejects non-local `Origin` before command preparation or apply.

Persist audit records as one UTF-8 JSON object per line with sorted keys and a terminal newline. Bound audit listing to the newest 200 records.

- [ ] **Step 4: Run command, audit, server, and full suites**

Run:

```bash
python3 -m unittest tests.project_audit.test_commands tests.project_audit.test_audit tests.project_audit.test_server -v
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected: PASS; GET routes remain mutation-free and every command POST without the local capability fails.

- [ ] **Step 5: Commit the command plane**

```bash
git add tools/project_audit/audit.py tools/project_audit/commands.py tools/project_audit/resource_store.py tools/project_audit/server.py docs/production/project-command-audit.jsonl tests/project_audit/test_audit.py tests/project_audit/test_commands.py tests/project_audit/test_server.py
git commit -m "feat: add controlled project commands"
```

---

### Task 7: Add Quick Editor, Full Editor, Diff Confirmation, Conflict Recovery, and Restore UI

**Files:**
- Create: `tools/project_audit/static/editor.js`
- Modify: `tools/project_audit/static/api.js`
- Modify: `tools/project_audit/static/app.js`
- Modify: `tools/project_audit/static/meeting-brief.js`
- Modify: `tools/project_audit/static/project-map.js`
- Modify: `tools/project_audit/static/index.html`
- Modify: `tools/project_audit/static/styles.css`
- Modify: `tests/project_audit/test_static_contract.py`
- Modify: `tests/project_audit/test_browser_contract.py`

**Interfaces:**
- Consumes: command API, Meeting Brief actions, Project Map selection.
- Produces: `openQuickEditor()`, `openFullEditor()`, `prepareCommand()`, `renderDiffConfirmation()`, `applyPreparedCommand()`, `renderConflict()`, `restoreCommand()`.

- [ ] **Step 1: Write failing editor lifecycle and accessibility contracts**

```python
def test_editor_has_dirty_prepare_apply_conflict_and_restore_states(self) -> None:
    editor = (STATIC / "editor.js").read_text(encoding="utf-8")
    for marker in ("dirty", "prepareCommand", "renderDiffConfirmation", "applyPreparedCommand", "RESOURCE_REVISION_CONFLICT", "renderConflict", "restoreCommand"):
        self.assertIn(marker, editor)

def test_editor_uses_native_form_and_dialog_semantics(self) -> None:
    self.assertIn('id="quick-editor"', self.html)
    self.assertIn('id="diff-confirmation"', self.html)
    self.assertIn('aria-describedby="editor-status"', self.html)
    self.assertIn("beforeunload", self.editor)
    self.assertIn("restoreEditorFocus", self.editor)

def test_destructive_action_copy_says_archive_not_delete(self) -> None:
    combined = self.html + self.editor
    self.assertIn("Arşivle", combined)
    self.assertNotIn("Kalıcı olarak sil", combined)
```

- [ ] **Step 2: Run UI contracts and verify failure**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract tests.project_audit.test_browser_contract -v
```

Expected: FAIL because editor modules and dialogs do not exist.

- [ ] **Step 3: Implement editor state machine and two-step command interaction**

```javascript
const editorState = {
  mode: "closed",
  kind: null,
  resourceId: null,
  expectedRevision: null,
  original: null,
  draft: null,
  prepared: null,
  dirty: false,
};

export async function prepareCommand() {
  setEditorMode("preparing");
  const prepared = await api.command("/api/commands/prepare", {
    capability: capabilityFor(editorState.kind, editorState.draft),
    kind: editorState.kind,
    resource_id: editorState.resourceId,
    expected_revision: editorState.expectedRevision,
    changes: changedFields(editorState.original, editorState.draft),
  });
  editorState.prepared = prepared;
  setEditorMode("confirming");
  renderDiffConfirmation(prepared);
}

export async function applyPreparedCommand() {
  setEditorMode("applying");
  try {
    const record = await api.command(`/api/commands/${editorState.prepared.command_id}/apply`, {});
    editorState.dirty = false;
    renderApplied(record);
  } catch (error) {
    if (error.code === "RESOURCE_REVISION_CONFLICT") renderConflict(error, editorState.draft);
    else renderCommandFailure(error);
  }
}
```

The quick editor uses a right-side native dialog for compact fields. The full editor is a dedicated view with structured fields, live registered-source preview, relationships, history, and impact. Both preserve drafts on conflict and server failure. They warn before closing when dirty, restore focus, and never call apply from a prepare success callback.

- [ ] **Step 4: Run UI contracts, full tests, and live editor smoke flow**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract tests.project_audit.test_browser_contract -v
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tools/run_project_audit.py --port 8877
```

Expected: automated suites PASS. In the browser, change a risk owner, inspect the exact diff, apply it, reload, confirm the audit entry, and restore it.

- [ ] **Step 5: Commit the editing experience**

```bash
git add tools/project_audit/static/editor.js tools/project_audit/static/api.js tools/project_audit/static/app.js tools/project_audit/static/meeting-brief.js tools/project_audit/static/project-map.js tools/project_audit/static/index.html tools/project_audit/static/styles.css tests/project_audit/test_static_contract.py tests/project_audit/test_browser_contract.py
git commit -m "feat: add project record editing workflow"
```

---

### Task 8: Replace Volatile Actions with Persistent Jobs and Complete End-to-End Verification

**Files:**
- Create: `tools/project_audit/jobs.py`
- Create: `tools/project_audit/static/jobs.js`
- Create: `docs/production/project-command-job-history.json`
- Create: `tests/project_audit/test_jobs.py`
- Modify: `tools/project_audit/actions.py`
- Modify: `tools/project_audit/server.py`
- Modify: `tools/project_audit/static/app.js`
- Modify: `tools/project_audit/static/index.html`
- Modify: `tools/project_audit/static/styles.css`
- Modify: `tests/project_audit/test_server.py`
- Modify: `tests/project_audit/test_browser_contract.py`
- Modify: `docs/project-audit-desk.md`
- Modify: `README.md`

**Interfaces:**
- Consumes: snapshot IDs, local session capability, existing test and verifier commands.
- Produces: `JobSpec`, `JobRun`, `JobRunner.start()`, `cancel()`, `get()`, `list_runs()`, persistent provenance, job API routes, and jobs UI.

- [ ] **Step 1: Write failing bounded-live-output, cancellation, provenance, and persistence tests**

```python
def test_running_job_exposes_bounded_partial_output(self) -> None:
    run = self.runner.start("stream")
    self.wait_until(lambda: self.runner.get(run.run_id).output)
    running = self.runner.get(run.run_id)
    self.assertEqual(running.state, "running")
    self.assertLessEqual(len(running.output.encode("utf-8")), 128)

def test_cancel_terminates_process_group_and_clears_active_state(self) -> None:
    run = self.runner.start("slow")
    canceled = self.runner.cancel(run.run_id)
    self.assertEqual(canceled.state, "canceled")
    self.assertIsNotNone(self.runner.start("slow").run_id)

def test_job_result_records_source_snapshot_and_becomes_stale(self) -> None:
    run = self.wait(self.runner.start("tests"))
    self.assertEqual(run.snapshot_id, self.state.snapshot()["snapshot_id"])
    self.append_dependency_row("M0W3-99")
    self.assertTrue(self.runner.get(run.run_id).stale)

def test_job_history_survives_runner_restart(self) -> None:
    completed = self.wait(self.runner.start("tests"))
    restarted = JobRunner(self.repo, self.state, history_path=self.history_path)
    self.assertEqual(restarted.get(completed.run_id).state, "passed")
```

- [ ] **Step 2: Run jobs/server/UI contracts and verify failure**

Run:

```bash
python3 -m unittest tests.project_audit.test_jobs tests.project_audit.test_server tests.project_audit.test_browser_contract -v
```

Expected: FAIL because persistent jobs, cancellation, and snapshot provenance do not exist.

- [ ] **Step 3: Implement job specs, bounded streaming, process-group cancellation, persistence, and UI**

```python
@dataclass(frozen=True)
class JobSpec:
    job_id: str
    title: str
    argv: tuple[str, ...]
    timeout_seconds: float
    output_limit: int
    concurrency_class: str
    read_only: bool


def _append_bounded_tail(current: bytes, chunk: bytes, limit: int) -> tuple[bytes, bool]:
    combined = current + chunk
    if len(combined) <= limit:
        return combined, False
    return combined[-limit:], True


def _persist_run(path: Path, run: JobRun) -> None:
    records = [record for record in _read_history(path) if record["run_id"] != run.run_id]
    records.append(run.to_dict())
    bounded = records[-200:]
    payload = json.dumps(bounded, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
    atomic_replace_many({path: payload})
```

The reader thread updates the in-memory running record after every bounded chunk. Timeout and cancel send `SIGTERM` to the process group, wait one second, then send `SIGKILL` to the process group. Cleanup and history persistence execute in `finally`. Jobs UI keeps active runs visible across navigation and shows started/finished time, command identity, return code, duration, snapshot ID, stale state, bounded output, cancel action, and last-known-good result.

Initialize `docs/production/project-command-job-history.json` with exactly:

```json
[]
```

- [ ] **Step 4: Run every automated and live acceptance check**

Run:

```bash
PATH=/Users/berkay/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin:$PATH python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tools/verify_m0_week2.py
git diff --check
git status --short
python3 tools/run_project_audit.py --port 8877
```

Expected:

- All Python and JavaScript contract tests PASS with no skip.
- Week 2 verifier exits 0.
- `git diff --check` emits no output.
- Working tree contains only intentional command-center changes.
- Live Meeting Brief identifies focus, attention, health, and freshness within 30 seconds.
- Mobile navigation reaches every view.
- Project Map exposes connected authority and copies bounded Codex context.
- Prepare does not mutate; apply mutates only registered sources; conflict preserves the draft; restore reverses an eligible command.
- Normal motion is fluid; reduced-motion removes translation and scale.
- Tests job streams output, survives navigation, records its snapshot, and becomes stale after a source change.

- [ ] **Step 5: Update operator documentation and commit completion**

```bash
git add tools/project_audit/jobs.py tools/project_audit/actions.py tools/project_audit/server.py tools/project_audit/static/jobs.js tools/project_audit/static/app.js tools/project_audit/static/index.html tools/project_audit/static/styles.css docs/production/project-command-job-history.json tests/project_audit/test_jobs.py tests/project_audit/test_server.py tests/project_audit/test_browser_contract.py docs/project-audit-desk.md README.md
git commit -m "feat: complete project command center workflow"
```

---

## Final Review Gate

- [ ] Confirm all eight task commits are on `codex/project-command-center`.
- [ ] Confirm `git diff --check` is clean.
- [ ] Confirm the full suite runs with the bundled working Node and has no skip.
- [ ] Confirm the Week 2 verifier exits 0.
- [ ] Confirm localhost Host/Origin/session protections through negative API tests.
- [ ] Confirm a full prepare/apply/conflict/restore lifecycle in the live browser.
- [ ] Confirm desktop, tablet, 320px mobile, 200% zoom, keyboard-only, and reduced-motion behavior.
- [ ] Confirm Project Map and Meeting Brief JSON provide bounded Codex context.
- [ ] Confirm operator documentation describes mutation safety, audit, recovery, and job provenance.
