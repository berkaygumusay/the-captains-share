from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest

from tools.project_audit.server import create_server


ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "tools" / "project_audit" / "static"
STATE_MODULE = (STATIC / "state.js").as_uri()
MEETING_BRIEF_MODULE = (STATIC / "meeting-brief.js").as_uri()
PROJECT_MAP_MODULE = (STATIC / "project-map.js").as_uri()
EDITOR_MODULE = (STATIC / "editor.js").as_uri()
JOBS_MODULE = (STATIC / "jobs.js").as_uri()
PLAYWRIGHT = Path("/Applications/ChatGPT.app/Contents/Resources/cua_node/lib/node_modules/playwright")
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


class BrowserContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        bundled = Path("/Applications/ChatGPT.app/Contents/Resources/cua_node/bin/node")
        cls.node = os.environ.get("PROJECT_AUDIT_NODE") or (str(bundled) if bundled.is_file() else shutil.which("node"))
        if not cls.node:
            raise AssertionError("Browser contracts require the bundled Node.js runtime")
        probe = subprocess.run([cls.node, "--version"], capture_output=True, text=True)
        if probe.returncode != 0:
            raise AssertionError("Browser contracts require a working Node.js runtime")
        if not PLAYWRIGHT.is_dir() or not CHROME.is_file():
            raise AssertionError("Browser contracts require bundled Playwright and local Chrome")
        cls.server = create_server(ROOT, port=0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def run_module(self, script: str) -> object:
        completed = subprocess.run(
            [self.node, "--input-type=module", "--eval", script],
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(completed.stdout)

    def run_browser(self, script: str) -> object:
        completed = subprocess.run(
            [self.node, "--eval", script],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if completed.returncode != 0:
            self.fail(completed.stderr or completed.stdout or "Headless browser contract failed")
        return json.loads(completed.stdout)

    def test_app_state_tracks_view_brief_and_freshness(self) -> None:
        result = self.run_module(
            f'''import {{ appState, beginView, receiveMeetingBrief }} from {json.dumps(STATE_MODULE)};
beginView("risks");
receiveMeetingBrief({{snapshot_id: "snap-1", freshness: {{state: "partial"}}, warnings: [{{code: "SOURCE_PARTIAL"}}]}});
console.log(JSON.stringify(appState));'''
        )
        self.assertEqual(result["view"], "risks")
        self.assertEqual(result["brief"]["snapshot_id"], "snap-1")
        self.assertEqual(result["freshness"]["state"], "partial")
        self.assertEqual(result["warnings"][0]["code"], "SOURCE_PARTIAL")

    def test_state_rejects_non_object_meeting_brief_payload(self) -> None:
        result = self.run_module(
            f'''import {{ receiveMeetingBrief }} from {json.dumps(STATE_MODULE)};
try {{ receiveMeetingBrief([]); console.log(JSON.stringify({{accepted: true}})); }}
catch (error) {{ console.log(JSON.stringify({{accepted: false, message: error.message}})); }}'''
        )
        self.assertFalse(result["accepted"])
        self.assertIn("meeting brief", result["message"].lower())

    def test_secondary_view_marks_more_as_the_mobile_current_location(self) -> None:
        result = self.run_module(
            f'''const makeButton = (view) => {{
  const button = {{
    dataset: {{view}}, attributes: {{}}, classes: [],
    setAttribute(name, value) {{ this.attributes[name] = value; }},
    removeAttribute(name) {{ delete this.attributes[name]; }}
  }};
  button.classList = {{toggle(name, active) {{ if (active) button.classes.push(name); }}}};
  return button;
}};
const overview = makeButton("overview");
const actions = makeButton("actions");
const more = makeButton(undefined);
globalThis.document = {{
  querySelectorAll() {{ return [overview, actions]; }},
  getElementById() {{ return more; }}
}};
const {{ setActiveNavigation }} = await import({json.dumps(STATE_MODULE)});
setActiveNavigation("actions");
const secondaryActions = {{attributes: {{...actions.attributes}}}};
const secondaryMore = {{attributes: {{...more.attributes}}, classes: [...more.classes]}};
setActiveNavigation("overview");
console.log(JSON.stringify({{secondaryActions, secondaryMore, primaryMore: more}}));'''
        )
        self.assertEqual(result["secondaryActions"]["attributes"]["aria-current"], "page")
        self.assertEqual(result["secondaryMore"]["attributes"].get("aria-current"), "page")
        self.assertNotIn("aria-pressed", result["secondaryMore"]["attributes"])
        self.assertIn("is-context-active", result["secondaryMore"]["classes"])
        self.assertNotIn("aria-current", result["primaryMore"]["attributes"])
        self.assertNotIn("aria-pressed", result["primaryMore"]["attributes"])

    def test_no_active_work_focus_label_is_localized_without_mutating_data(self) -> None:
        result = self.run_module(
            f'''import * as brief from {json.dumps(MEETING_BRIEF_MODULE)};
const source = {{label: "No active work"}};
console.log(JSON.stringify({{
  available: typeof brief.localizeFocusLabel === "function",
  label: brief.localizeFocusLabel?.(source.label), source
}}));'''
        )
        self.assertTrue(result["available"])
        self.assertEqual(result["label"], "Aktif iş yok")
        self.assertEqual(result["source"]["label"], "No active work")

    def test_all_javascript_modules_parse_in_the_browser_runtime(self) -> None:
        for path in sorted(STATIC.glob("*.js")):
            completed = subprocess.run(
                [self.node, "--check", str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, f"{path.name}: {completed.stderr}")

    def test_project_map_relationship_helper_is_direction_aware(self) -> None:
        result = self.run_module(
            f'''import {{ connectedEdges }} from {json.dumps(PROJECT_MAP_MODULE)};
const graph = {{edges: [
  {{source: "work:A", target: "decisions:D", type: "authorized_by"}},
  {{source: "test:T", target: "work:A", type: "verifies"}},
  {{source: "work:B", target: "file:F", type: "implemented_in"}}
]}};
console.log(JSON.stringify(connectedEdges(graph, "work:A")));'''
        )
        self.assertEqual([edge["direction"] for edge in result], ["outgoing", "incoming"])
        self.assertEqual([edge["other_node_id"] for edge in result], ["decisions:D", "test:T"])

    def test_job_summary_merge_is_server_authoritative_and_orders_external_runs(self) -> None:
        result = self.run_module(
            f'''globalThis.window = {{}};
const {{ mergeJobSummary }} = await import({json.dumps(JOBS_MODULE)});
const state = {{specs: [], runs: [
  {{run_id:"LOCAL",job_id:"tests",state:"running",started_at:"2026-01-01T00:00:00Z",stale:false}},
  {{run_id:"KNOWN",job_id:"tests",state:"passed",started_at:"2026-01-01T01:00:00Z",stale:false}}
], lastKnownGood: {{tests:{{run_id:"KNOWN"}}}}, details:new Map([["KNOWN",{{run_id:"KNOWN",output:"kept",stale:false}}]])}};
mergeJobSummary(state, {{specs:[{{job_id:"tests"}}], runs:[
  {{run_id:"EXTERNAL",job_id:"tests",state:"passed",started_at:"2026-01-01T03:00:00Z",stale:false}},
  {{run_id:"KNOWN",job_id:"tests",state:"passed",started_at:"2026-01-01T01:00:00Z",stale:true}}
], last_known_good:{{tests:null}}}});
console.log(JSON.stringify({{ids:state.runs.map(r=>r.run_id),known:state.runs.find(r=>r.run_id==="KNOWN"),local:state.runs.find(r=>r.run_id==="LOCAL"),lkg:state.lastKnownGood.tests,detail:state.details.get("KNOWN")}}));'''
        )
        self.assertEqual(result["ids"], ["EXTERNAL", "KNOWN", "LOCAL"])
        self.assertTrue(result["known"]["stale"])
        self.assertEqual(result["local"]["state"], "running")
        self.assertIsNone(result["lkg"])
        self.assertEqual(result["detail"]["output"], "kept")
        self.assertTrue(result["detail"]["stale"])

    def test_real_headless_project_map_selection_mobile_fit_and_search_ordering(self) -> None:
        brief = {
            "snapshot_id": "map-browser-contract",
            "freshness": {"state": "fresh", "stale": False, "generated_at": "2026-07-17T10:00:00Z"},
            "warnings": [],
            "health": {"progress": {"complete": 1, "total": 2}, "decisions": {"accepted": 1, "total": 1}, "open_risks": 0, "verification": "not_run"},
            "focus": {"id": "M0W3-01", "label": "Komuta merkezi", "owner": "Berkay", "status": "in_progress", "gate": "M0", "next_step": "Haritayı doğrula"},
            "attention": [], "workflow": {}, "passage": [], "recent_activity": [],
        }
        graph = {
            "snapshot_id": "map-browser-contract",
            "freshness": {"state": "fresh", "stale": False},
            "warnings": [],
            "nodes": [
                {"id": "work:M0W3-01", "kind": "work", "label": "Komuta merkezi", "state": "in_progress", "source": "docs/production/dependency-register.csv"},
                {"id": "work:DONE-01", "kind": "work", "label": "Tamamlanan iş", "state": "complete", "source": "docs/production/dependency-register.csv"},
                {"id": "decisions:DEC-001", "kind": "decisions", "label": "Yerel otorite", "state": "accepted", "source": "docs/production/decision-log.csv"},
                {"id": "test:tests/test_map.py", "kind": "test", "label": "tests/test_map.py", "state": "recorded", "source": "tests/test_map.py"},
                {"id": "scope:SCOPE-ISOLATED", "kind": "scope", "label": "Bağımsız kapsam", "state": "keep", "source": "docs/production/scope-register.csv"},
            ],
            "edges": [
                {"source": "work:M0W3-01", "target": "decisions:DEC-001", "type": "authorized_by"},
                {"source": "work:M0W3-01", "target": "test:tests/test_map.py", "type": "verified_by"},
                {"source": "decisions:DEC-001", "target": "scope:SCOPE-ISOLATED", "type": "sourced_from"},
            ],
            "limits": {"nodes": 1000, "edges": 3000}, "truncation": {"nodes": 0, "edges": 0},
        }
        script = f'''const {{ chromium }} = require({json.dumps(str(PLAYWRIGHT))});
(async () => {{
  const browser = await chromium.launch({{headless: true, executablePath: {json.dumps(str(CHROME))}}});
  const context = await browser.newContext({{viewport: {{width: 390, height: 844}}, reducedMotion: "reduce"}});
  await context.grantPermissions(["clipboard-read", "clipboard-write"], {{origin: {json.dumps(self.base)}}});
  const page = await context.newPage();
  page.setDefaultTimeout(5000);
  await page.route("**/api/meeting-brief", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(brief)}}})}}));
  await page.route("**/api/files**", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{data: [], warnings: []}}}})}}));
  await page.route("**/api/project-map", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(graph)}}})}}));
  await page.route("**/api/search**", async route => {{
    const query = new URL(route.request().url()).searchParams.get("query");
    if (query === "ilk") await new Promise(resolve => setTimeout(resolve, 180));
    const data = query === "M0W2-02" ? [
      {{id: "TEXT-01", type: "research", label: "Metin eşleşmesi", source: "docs/research/research-register.csv", match_kind: "text", excerpt: "{{\\\"owner\\\": \\\"Berkay\\\", \\\"finding\\\": \\\"Ham JSON görünmemeli\\\"}}"}},
      {{id: "PATH-01", type: "work", label: "Yol eşleşmesi", source: "docs/production/dependency-register.csv", match_kind: "path", excerpt: "yetkili yol"}},
      {{id: "HEADING-01", type: "decisions", label: "Başlık eşleşmesi", source: "docs/production/decision-log.csv", match_kind: "heading", excerpt: "başlık"}},
      {{id: "STABLE-OTHER", type: "work", label: "Başka Stable ID", source: "docs/production/dependency-register.csv", match_kind: "stable_id", excerpt: "başka kimlik"}},
      {{id: "M0W2-02", type: "work", label: "Tam iş paketi", source: "docs/production/dependency-register.csv", match_kind: "stable_id", excerpt: "{{\\\"work_id\\\": \\\"M0W2-02\\\", \\\"deliverable\\\": \\\"Komuta merkezi\\\"}}"}},
    ] : [{{id: "OLD", type: "work", label: "Eski sonuç", source: "docs/production/dependency-register.csv", match_kind: "text", excerpt: "eski"}}];
    await route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data}})}});
  }});
  await page.goto({json.dumps(self.base + "/?view=project-map")}, {{waitUntil: "networkidle"}});
  await page.waitForSelector('.map-node[data-node-id="work:M0W3-01"]');
  const focusedCount = await page.locator(".map-node").count();
  await page.locator('.map-node[data-node-id="decisions:DEC-001"]').focus();
  await page.keyboard.press("Enter");
  const hiddenSecondHop = await page.locator('.map-node[data-node-id="scope:SCOPE-ISOLATED"]').count();
  await page.locator('.relationship-button[data-node-id="scope:SCOPE-ISOLATED"]').click();
  const secondHop = await page.evaluate(() => ({{
    inspectorSelected: document.querySelector(".map-node-inspector")?.dataset.selectedNodeId,
    focusTag: document.activeElement?.tagName,
    focusInsideInspector: document.querySelector(".map-node-inspector")?.contains(document.activeElement),
  }}));
  await page.locator('.map-mode-button[data-mode="all"]').click();
  const allCount = await page.locator(".map-node").count();
  await page.locator('.map-node[data-node-id="work:M0W3-01"]').click();
  const eligibleWork = await page.evaluate(() => ({{
    actions: [...document.querySelectorAll('.map-node-inspector [data-editor-kind]')].map(node => ({{kind: node.dataset.editorKind, id: node.dataset.editorId, label: node.textContent.trim(), disabled: node.disabled}})),
  }}));
  await page.locator('.map-node[data-node-id="work:DONE-01"]').click();
  const completedWork = await page.evaluate(() => ({{
    actions: document.querySelectorAll('.map-node-inspector [data-editor-kind]').length,
    text: document.querySelector('.map-node-inspector')?.textContent || "",
  }}));
  await page.locator('.map-node[data-node-id="decisions:DEC-001"]').click();
  const decisionAction = await page.evaluate(() => ({{
    actions: [...document.querySelectorAll('.map-node-inspector [data-editor-kind]')].map(node => ({{kind: node.dataset.editorKind, id: node.dataset.editorId, label: node.textContent.trim(), disabled: node.disabled}})),
  }}));
  await page.locator('.map-node[data-node-id="scope:SCOPE-ISOLATED"]').click();
  const selected = await page.evaluate(() => ({{
    pressed: document.querySelector('.map-node[data-node-id="scope:SCOPE-ISOLATED"]').getAttribute("aria-pressed"),
    inspector: document.querySelector(".map-node-inspector")?.textContent || "",
    pageFits: document.documentElement.scrollWidth <= window.innerWidth,
    laneFits: [...document.querySelectorAll(".map-lane")].every(lane => lane.scrollWidth <= lane.clientWidth),
    animations: [".project-map", ".map-node"].map(selector => getComputedStyle(document.querySelector(selector)).animationName),
  }}));
  await page.locator("#search-button").click();
  await page.locator("#search-input").fill("ilk");
  await page.locator("#search-input").fill("  M0W2-02  ");
  await page.waitForSelector('.search-result[data-result-id="M0W2-02"]');
  await page.waitForTimeout(220);
  const search = await page.evaluate(() => ({{
    ids: [...document.querySelectorAll(".search-result")].map(node => node.dataset.resultId),
    kinds: [...document.querySelectorAll(".search-match-kind")].map(node => node.textContent),
    first: (() => {{
      const button = document.querySelector(".search-result");
      const labelled = (button.getAttribute("aria-labelledby") || "").split(/\\s+/).filter(Boolean).map(id => document.getElementById(id)?.textContent || "").join(" ");
      const described = (button.getAttribute("aria-describedby") || "").split(/\\s+/).filter(Boolean).map(id => document.getElementById(id)?.textContent || "").join(" ");
      return {{labelled, described, text: button.textContent, excerpt: button.querySelector(".search-result-excerpt")?.textContent || ""}};
    }})(),
  }}));
  await browser.close();
  console.log(JSON.stringify({{selected, search, focusedCount, hiddenSecondHop, secondHop, allCount, eligibleWork, completedWork, decisionAction}}));
}})().catch(error => {{ console.error(error); process.exit(1); }});'''
        result = self.run_browser(script)
        self.assertEqual(result["selected"]["pressed"], "true")
        self.assertIn("Bağımsız kapsam", result["selected"]["inspector"])
        self.assertIn("Gelen ilişkiler", result["selected"]["inspector"])
        self.assertTrue(result["selected"]["pageFits"])
        self.assertTrue(result["selected"]["laneFits"])
        self.assertEqual(result["selected"]["animations"], ["none", "none"])
        self.assertEqual(result["focusedCount"], 3)
        self.assertEqual(result["hiddenSecondHop"], 0)
        self.assertEqual(result["secondHop"]["inspectorSelected"], "scope:SCOPE-ISOLATED")
        self.assertNotEqual(result["secondHop"]["focusTag"], "BODY")
        self.assertTrue(result["secondHop"]["focusInsideInspector"])
        self.assertEqual(result["allCount"], 5)
        self.assertEqual(result["eligibleWork"]["actions"], [{"kind": "work", "id": "M0W3-01", "label": "Hızlı düzenle", "disabled": False}])
        self.assertEqual(result["completedWork"]["actions"], 0)
        self.assertIn("geçiş", result["completedWork"]["text"].lower())
        self.assertEqual(result["decisionAction"]["actions"], [{"kind": "decisions", "id": "DEC-001", "label": "Ardıl karar oluştur", "disabled": False}])
        self.assertEqual(result["search"]["ids"], ["M0W2-02", "STABLE-OTHER", "HEADING-01", "PATH-01", "TEXT-01"])
        self.assertEqual(result["search"]["kinds"], ["Stable ID", "Stable ID", "Başlık", "Kaynak yolu", "Metin"])
        self.assertLess(len(result["search"]["first"]["labelled"]), 80)
        self.assertNotIn("dependency-register", result["search"]["first"]["labelled"])
        self.assertIn("dependency-register", result["search"]["first"]["described"])
        self.assertNotIn("{", result["search"]["first"]["excerpt"])
        self.assertNotIn('"', result["search"]["first"]["excerpt"])
        self.assertNotIn("Eski sonuç", result["search"]["first"]["text"])

    def test_real_headless_quick_editor_requires_prepare_then_apply_and_preserves_conflict_draft(self) -> None:
        brief = {
            "snapshot_id": "editor-browser-contract",
            "freshness": {"state": "fresh", "stale": False, "generated_at": "2026-07-18T10:00:00Z"},
            "warnings": [],
            "health": {"progress": {"complete": 0, "total": 1}, "decisions": {"accepted": 0, "total": 0}, "open_risks": 0, "verification": "not_run"},
            "focus": {"id": "WORK-01", "label": "Komuta masasını kur", "owner": "Producer", "reviewer": "QA", "status": "planned", "gate": "M0", "next_step": "Hazırla"},
            "attention": [], "workflow": {}, "passage": [], "recent_activity": [],
        }
        snapshot = {
            "snapshot_id": "editor-browser-contract", "warnings": [],
            "revisions": [{"kind": "work", "sha256": "rev-work-1"}],
            "resources": {"work": [{"work_id": "WORK-01", "deliverable": "Komuta masasını kur", "owner": "Producer", "reviewer": "QA", "status": "planned", "depends_on": "none", "blocks": "none", "milestone": "M0"}]},
        }
        script = f'''const {{ chromium }} = require({json.dumps(str(PLAYWRIGHT))});
(async () => {{
  const browser = await chromium.launch({{headless: true, executablePath: {json.dumps(str(CHROME))}}});
  const context = await browser.newContext({{viewport: {{width: 1280, height: 900}}, reducedMotion: "reduce"}});
  await context.grantPermissions(["clipboard-read", "clipboard-write"], {{origin: {json.dumps(self.base)}}});
  const page = await context.newPage();
  page.setDefaultTimeout(5000);
  let prepareCount = 0; let applyCount = 0; let snapshotCount = 0; let briefCount = 0; const prepareRevisions = [];
  await page.route("**/api/meeting-brief", route => {{ briefCount += 1; return briefCount === 1
    ? route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(brief)}}})}})
    : route.fulfill({{status: 503, contentType: "application/json", body: JSON.stringify({{ok: false, error: {{code: "PROJECT_STATE_BUSY", message: "refresh unavailable"}}}})}}); }});
  await page.route("**/api/files**", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{data: [], warnings: []}}}})}}));
  await page.route("**/api/session", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{capability: "session-1", expires_at: "2099-01-01T00:00:00Z"}}}})}}));
  await page.route("**/api/audit", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: [{{audit_id: "AUD-2", command_id: "CMD-3", capability: "work.transition", timestamp: "2026-07-18T10:01:00Z", state: "applied", affected_files: ["docs/production/dependency-register.csv"], affected_resources: [{{kind: "work", resource_id: "WORK-01"}}], validated_payload: {{kind: "work", resource_id: "WORK-01", changes: {{status: "blocked"}}}}, validation_results: ["authority", "schema", "revision", "final-state"], restore_of: null}}]}})}}));
  await page.route("**/api/snapshot", route => {{
    snapshotCount += 1;
    const current = structuredClone({json.dumps(snapshot)});
    if (snapshotCount >= 3) {{ current.revisions[0].sha256 = "rev-work-3"; current.resources.work[0].status = "in_progress"; current.resources.work[0].owner = "Server owner"; }}
    route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: current}})}});
  }});
  await page.route("**/api/commands/prepare", async route => {{
    prepareCount += 1;
    const posted = route.request().postDataJSON();
    prepareRevisions.push(posted.expected_revision);
    if ([1, 3].includes(prepareCount)) await route.fulfill({{status: 409, contentType: "application/json", body: JSON.stringify({{ok: false, error: {{code: "RESOURCE_REVISION_CONFLICT", message: "revision moved before prepare"}}}})}});
    else await route.fulfill({{status: 201, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{command_id: `CMD-${{prepareCount}}`, capability: posted.capability, kind: posted.kind, resource_id: posted.resource_id, changes: posted.changes, state: "prepared", affected_files: ["docs/production/dependency-register.csv"], unified_diff: "--- a/dependency-register.csv\\n+++ b/dependency-register.csv\\n-planned\\n+in_progress", warnings: [], expires_at: "2099-01-01T00:00:00Z"}}}})}});
  }});
  await page.route("**/api/commands/*/apply", async route => {{
    applyCount += 1;
    if (applyCount === 1) await route.fulfill({{status: 409, contentType: "application/json", body: JSON.stringify({{ok: false, error: {{code: "RESOURCE_REVISION_CONFLICT", message: "revision moved"}}}})}});
    else await route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{command_id: "CMD-3", audit_id: "AUD-2", capability: "work.transition", kind: "work", resource_id: "WORK-01", changes: {{status: "in_progress", owner: "Captain", reviewer: "QA"}}, state: "applied", applied_at: "2026-07-18T10:01:00Z", affected_files: ["docs/production/dependency-register.csv"]}}}})}});
  }});
  await page.goto({json.dumps(self.base)}, {{waitUntil: "networkidle"}});
  const trigger = page.locator('[data-editor-kind="work"][data-editor-id="WORK-01"]');
  await trigger.focus(); await trigger.click();
  await page.locator('#quick-editor [name="status"]').selectOption("in_progress");
  await page.locator('#quick-editor [name="owner"]').fill("Captain");
  await page.keyboard.press("Control+K");
  await page.locator("#search-button").evaluate(node => node.click());
  await page.locator("#more-navigation-button").evaluate(node => node.click());
  const modalQuick = await page.evaluate(() => ({{open: [...document.querySelectorAll("dialog[open]")].map(node => node.id), focusInside: document.querySelector("#quick-editor").contains(document.activeElement)}}));
  await page.evaluate(() => {{ document.documentElement.style.zoom = "2"; }});
  const zoomQuick = await page.evaluate(() => ({{
    pageFits: document.documentElement.scrollWidth <= document.documentElement.clientWidth,
    controls: [...document.querySelectorAll('#quick-editor button, #quick-editor input, #quick-editor select')].filter(node => node.offsetParent !== null).map(node => ({{w: node.getBoundingClientRect().width, h: node.getBoundingClientRect().height}})),
    animation: getComputedStyle(document.querySelector("#quick-editor")).animationName,
  }}));
  await page.evaluate(() => {{ document.documentElement.style.zoom = "1"; }});
  await page.locator('#quick-editor [data-prepare-command]').click();
  await page.waitForSelector(".editor-conflict");
  const prepareConflict = await page.evaluate(() => ({{
    draft: document.querySelector(".conflict-draft")?.textContent || "",
    comparison: [...document.querySelectorAll(".conflict-comparison [data-conflict-field]")].map(row => ({{field: row.dataset.conflictField, changed: row.dataset.changed, text: row.textContent}})),
    labels: [...document.querySelectorAll(".editor-conflict button")].map(node => node.textContent.trim()),
  }}));
  await page.locator("[data-carry-draft]").click();
  await page.waitForSelector("#quick-editor[open]");
  const carried = await page.evaluate(() => ({{owner: document.querySelector('#quick-editor [name="owner"]').value, prepareCount: document.querySelector("#diff-confirmation").open}}));
  if (prepareCount !== 1) throw new Error("carrying draft prepared implicitly");
  await page.locator('#quick-editor [data-prepare-command]').click();
  await page.waitForFunction(() => document.querySelector("#diff-confirmation")?.open && !!document.querySelector("#diff-confirmation .diff-paper"));
  const preparedOnly = await page.evaluate(() => ({{
    quickOpen: document.querySelector("#quick-editor").open,
    diffOpen: document.querySelector("#diff-confirmation").open,
    rail: [...document.querySelectorAll("#diff-confirmation .change-step")].map(node => node.textContent.trim()),
    diff: document.querySelector("#diff-confirmation .diff-paper")?.textContent || "",
  }}));
  await page.keyboard.press("Control+K");
  await page.locator("#search-button").evaluate(node => node.click());
  const modalDiff = await page.evaluate(() => ({{open: [...document.querySelectorAll("dialog[open]")].map(node => node.id), focusInside: document.querySelector("#diff-confirmation").contains(document.activeElement)}}));
  await page.evaluate(() => {{ document.documentElement.style.zoom = "2"; }});
  const zoomDiff = await page.evaluate(() => {{
    const diff = document.querySelector(".diff-paper");
    return {{
      pageFits: document.documentElement.scrollWidth <= document.documentElement.clientWidth,
      internalOnly: diff.scrollWidth <= diff.clientWidth || ["auto", "scroll"].includes(getComputedStyle(diff).overflowX),
      controls: [...document.querySelectorAll('#diff-confirmation button')].filter(node => node.offsetParent !== null).map(node => ({{w: node.getBoundingClientRect().width, h: node.getBoundingClientRect().height}})),
      animation: getComputedStyle(document.querySelector("#diff-confirmation")).animationName,
    }};
  }});
  await page.evaluate(() => {{ document.documentElement.style.zoom = "1"; }});
  if (applyCount !== 0) throw new Error("prepare applied implicitly");
  await page.locator("#diff-confirmation [data-apply-command]").click();
  await page.waitForSelector(".editor-conflict");
  const conflict = await page.evaluate(() => ({{
    draft: document.querySelector(".conflict-draft")?.textContent || "",
    quickOpen: document.querySelector("#quick-editor").open,
    copyVisible: !!document.querySelector("[data-copy-draft]"),
    text: document.querySelector(".editor-conflict")?.textContent || "",
  }}));
  await page.locator("[data-load-current]").click();
  await page.waitForSelector("#quick-editor[open]");
  const currentLoaded = await page.evaluate(() => ({{owner: document.querySelector('#quick-editor [name="owner"]').value, options: [...document.querySelectorAll('#quick-editor [name="status"] option')].map(node => node.value)}}));
  if (prepareCount !== 2) throw new Error("loading current prepared implicitly");
  await page.locator('#quick-editor [name="status"]').selectOption("blocked");
  await page.locator('#quick-editor [data-prepare-command]').click();
  await page.waitForSelector(".editor-conflict");
  await page.locator("[data-close-diff]").click();
  await page.waitForFunction(() => !document.querySelector("#diff-confirmation").open);
  const headerClosed = await page.evaluate(() => ({{quickOpen: document.querySelector("#quick-editor").open, diffOpen: document.querySelector("#diff-confirmation").open}}));
  await trigger.click();
  await page.waitForSelector("#quick-editor[open]");
  const headerReopened = await page.evaluate(() => ({{owner: document.querySelector('#quick-editor [name="owner"]').value, revision: document.querySelector("#quick-editor .editor-revision")?.textContent || ""}}));
  await page.locator('#quick-editor [data-prepare-command]').click();
  await page.waitForFunction(() => document.querySelector("#diff-confirmation")?.open && !document.querySelector(".editor-conflict") && !!document.querySelector(".diff-paper"));
  if (applyCount !== 1) throw new Error("reprepare applied implicitly");
  await page.locator("#diff-confirmation [data-apply-command]").click();
  await page.waitForSelector(".editor-success");
  const applied = await page.evaluate(() => ({{
    success: document.querySelector(".editor-success")?.textContent || "",
    quickOpen: document.querySelector("#quick-editor").open,
    diffOpen: document.querySelector("#diff-confirmation").open,
    pageFits: document.documentElement.scrollWidth <= window.innerWidth,
  }}));
  await page.locator("[data-open-audit]").click();
  await page.waitForSelector('[data-audit-id="AUD-2"]');
  const auditOpen = await page.evaluate(() => ({{count: document.querySelectorAll(".audit-card").length, focused: document.activeElement?.dataset.auditId, title: document.title, announcement: document.querySelector("#view-announcer")?.textContent || ""}}));
  await page.locator('[data-view="overview"]').first().click();
  await page.waitForSelector('[data-editor-kind="work"][data-editor-id="WORK-01"]');
  await trigger.click();
  await page.locator('#quick-editor [name="owner"]').fill("Unsaved captain");
  await page.keyboard.press("Escape");
  const dirtyClose = await page.evaluate(() => ({{open: document.querySelector("#quick-editor").open, status: document.querySelector("#editor-status").textContent, value: document.querySelector('#quick-editor [name="owner"]').value}}));
  await page.locator("#quick-editor [data-discard-editor]").click();
  const restoredFocus = await page.evaluate(() => document.activeElement?.dataset.editorId);
  await browser.close();
  console.log(JSON.stringify({{modalQuick, zoomQuick, prepareConflict, carried, preparedOnly, modalDiff, zoomDiff, conflict, currentLoaded, headerClosed, headerReopened, prepareRevisions, applied, auditOpen, dirtyClose, restoredFocus, counts: {{prepareCount, applyCount, snapshotCount}}}}));
}})().catch(error => {{ console.error(error); process.exit(1); }});'''
        result = self.run_browser(script)
        self.assertEqual(result["modalQuick"]["open"], ["quick-editor"])
        self.assertTrue(result["modalQuick"]["focusInside"])
        self.assertTrue(result["zoomQuick"]["pageFits"])
        self.assertTrue(all(item["w"] >= 44 and item["h"] >= 44 for item in result["zoomQuick"]["controls"]))
        self.assertEqual(result["zoomQuick"]["animation"], "none")
        self.assertIn("Captain", result["prepareConflict"]["draft"])
        self.assertIn("Güncel kaydı yükle", result["prepareConflict"]["labels"])
        self.assertIn("Taslağı güncel kayda taşı ve düzenle", result["prepareConflict"]["labels"])
        self.assertIn("Taslağı kopyala", result["prepareConflict"]["labels"])
        self.assertTrue(any(row["field"] == "owner" and row["changed"] == "true" for row in result["prepareConflict"]["comparison"]))
        self.assertEqual(result["carried"]["owner"], "Captain")
        self.assertFalse(result["preparedOnly"]["quickOpen"])
        self.assertTrue(result["preparedOnly"]["diffOpen"])
        self.assertEqual(result["preparedOnly"]["rail"], ["1 Taslak", "2 Farkı incele", "3 Uygula"])
        self.assertIn("-planned", result["preparedOnly"]["diff"])
        self.assertEqual(result["modalDiff"]["open"], ["diff-confirmation"])
        self.assertTrue(result["modalDiff"]["focusInside"])
        self.assertTrue(result["zoomDiff"]["pageFits"])
        self.assertTrue(result["zoomDiff"]["internalOnly"])
        self.assertTrue(all(item["w"] >= 44 and item["h"] >= 44 for item in result["zoomDiff"]["controls"]))
        self.assertEqual(result["zoomDiff"]["animation"], "none")
        self.assertIn("Captain", result["conflict"]["draft"])
        self.assertFalse(result["conflict"]["quickOpen"])
        self.assertTrue(result["conflict"]["copyVisible"])
        self.assertIn("Taslağın korundu", result["conflict"]["text"])
        self.assertEqual(result["currentLoaded"]["owner"], "Server owner")
        self.assertEqual(result["currentLoaded"]["options"], ["blocked", "complete"])
        self.assertEqual(result["headerClosed"], {"quickOpen": False, "diffOpen": False})
        self.assertEqual(result["headerReopened"]["owner"], "Server owner")
        self.assertIn("rev-work-3", result["headerReopened"]["revision"])
        self.assertEqual(result["prepareRevisions"][-1], "rev-work-3")
        self.assertIn("Denetim AUD-2", result["applied"]["success"])
        self.assertFalse(result["applied"]["quickOpen"])
        self.assertFalse(result["applied"]["diffOpen"])
        self.assertTrue(result["applied"]["pageFits"])
        self.assertEqual(result["auditOpen"]["count"], 1)
        self.assertEqual(result["auditOpen"]["focused"], "AUD-2")
        self.assertIn("Denetim geçmişi", result["auditOpen"]["title"])
        self.assertTrue(result["dirtyClose"]["open"])
        self.assertIn("Kaydedilmemiş", result["dirtyClose"]["status"])
        self.assertEqual(result["dirtyClose"]["value"], "Unsaved captain")
        self.assertEqual(result["restoredFocus"], "WORK-01")
        self.assertEqual(result["counts"], {"prepareCount": 4, "applyCount": 2, "snapshotCount": 6})

    def test_real_headless_restore_is_two_step_and_unsupported_map_node_has_no_edit_affordance(self) -> None:
        brief = {"snapshot_id": "restore-browser-contract", "freshness": {"state": "fresh", "stale": False}, "warnings": [], "health": {}, "focus": {"id": None, "label": "No active work"}, "attention": [], "workflow": {}, "passage": [], "recent_activity": []}
        graph = {"snapshot_id": "restore-browser-contract", "freshness": {"state": "fresh", "stale": False}, "warnings": [], "nodes": [{"id": "risks:RISK-01", "kind": "risks", "label": "Kaynak riski", "state": "open", "source": "docs/production/project-command-center.json"}], "edges": []}
        audit = {"audit_id": "AUD-1", "command_id": "CMD-1", "capability": "work.transition", "timestamp": "2026-07-18T10:00:00Z", "state": "applied", "affected_files": ["docs/production/dependency-register.csv"], "affected_resources": [{"kind": "work", "resource_id": "WORK-01"}], "validated_payload": {"kind": "work", "resource_id": "WORK-01", "changes": {"status": "in_progress"}}, "validation_results": ["authority", "schema", "revision", "final-state"], "restore_of": None}
        script = f'''const {{ chromium }} = require({json.dumps(str(PLAYWRIGHT))});
(async () => {{
  const browser = await chromium.launch({{headless: true, executablePath: {json.dumps(str(CHROME))}}});
  const page = await browser.newPage({{viewport: {{width: 390, height: 844}}, reducedMotion: "reduce"}});
  page.setDefaultTimeout(5000);
  let restoreCount = 0; let applyCount = 0;
  await page.route("**/api/meeting-brief", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(brief)}}})}}));
  await page.route("**/api/files**", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{data: [], warnings: []}}}})}}));
  await page.route("**/api/session", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{capability: "session-1", expires_at: "2099-01-01T00:00:00Z"}}}})}}));
  await page.route("**/api/project-map", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(graph)}}})}}));
  await page.route("**/api/audit", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: [{json.dumps(audit)}]}})}}));
  await page.route("**/api/commands/CMD-1", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{command_id: "CMD-1", state: "applied", capability: "work.transition", restored_by: null}}}})}}));
  await page.route("**/api/commands/CMD-1/restore", async route => {{ restoreCount += 1; await route.fulfill({{status: 201, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{command_id: "CMD-R1", capability: "artifact.restore", kind: "work", resource_id: "WORK-01", state: "prepared", restore_of: "CMD-1", affected_files: ["docs/production/dependency-register.csv"], changes: {{restore_command_id: "CMD-1"}}, unified_diff: "--- current\\n+++ restored\\n-in_progress\\n+planned", warnings: []}}}})}}); }});
  await page.route("**/api/commands/CMD-R1/apply", async route => {{ applyCount += 1; if (applyCount === 1) await route.fulfill({{status: 409, contentType: "application/json", body: JSON.stringify({{ok: false, error: {{code: "RESOURCE_REVISION_CONFLICT", message: "restore state moved"}}}})}}); else await route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{command_id: "CMD-R1", audit_id: "AUD-R1", state: "restored", restore_of: "CMD-1", affected_files: ["docs/production/dependency-register.csv"]}}}})}}); }});
  await page.route("**/api/commands/CMD-R1/cancel", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{command_id: "CMD-R1", state: "canceled"}}}})}}));
  await page.goto({json.dumps(self.base + "/?view=project-map")}, {{waitUntil: "networkidle"}});
  await page.waitForSelector(".map-node-inspector");
  const unsupported = await page.evaluate(() => ({{text: document.querySelector(".map-node-inspector").textContent, editCount: document.querySelectorAll(".map-node-inspector [data-editor-kind]").length, pageFits: document.documentElement.scrollWidth <= window.innerWidth}}));
  await page.locator("#more-navigation-button").click();
  await page.locator('#more-navigation [data-view="audit"]').click();
  await page.waitForSelector('[data-restore-command="CMD-1"]');
  await page.locator('[data-restore-command="CMD-1"]').click();
  await page.waitForSelector("#diff-confirmation[open]");
  const prepared = await page.evaluate(() => ({{diff: document.querySelector("#diff-confirmation .diff-paper")?.textContent || "", status: document.querySelector("#diff-status")?.textContent || ""}}));
  if (applyCount !== 0) throw new Error("restore applied implicitly");
  await page.locator("#diff-confirmation [data-apply-command]").click();
  await page.waitForSelector(".editor-conflict");
  const restoreConflict = await page.evaluate(() => ({{text: document.querySelector(".editor-conflict")?.textContent || "", reprepare: document.querySelectorAll("[data-reprepare-command]").length}}));
  await page.locator("[data-close-diff]").click();
  await page.waitForFunction(() => !document.querySelector("#diff-confirmation").open);
  await page.locator('[data-restore-command="CMD-1"]').click();
  await page.waitForSelector("#diff-confirmation[open]");
  await page.locator("#diff-confirmation [data-apply-command]").click();
  await page.waitForSelector(".editor-success");
  const success = await page.locator(".editor-success").textContent();
  await browser.close();
  console.log(JSON.stringify({{unsupported, prepared, restoreConflict, success, restoreCount, applyCount}}));
}})().catch(error => {{ console.error(error); process.exit(1); }});'''
        result = self.run_browser(script)
        self.assertIn("Düzenleme bu sürümde kapalı", result["unsupported"]["text"])
        self.assertEqual(result["unsupported"]["editCount"], 0)
        self.assertTrue(result["unsupported"]["pageFits"])
        self.assertIn("+planned", result["prepared"]["diff"])
        self.assertIn("Geri alma farkı hazır", result["prepared"]["status"])
        self.assertIn("Geri alma artık güvenli değil", result["restoreConflict"]["text"])
        self.assertEqual(result["restoreConflict"]["reprepare"], 0)
        self.assertIn("Denetim AUD-R1", result["success"])
        self.assertEqual((result["restoreCount"], result["applyCount"]), (2, 2))

    def test_real_headless_full_decision_editor_posts_exact_successor_schema_without_apply(self) -> None:
        brief = {"snapshot_id": "decision-editor-contract", "freshness": {"state": "fresh", "stale": False}, "warnings": [], "health": {}, "focus": {"id": None, "label": "No active work"}, "attention": [], "workflow": {}, "passage": [], "recent_activity": []}
        decision = {"decision_id": "DEC-001", "status": "accepted", "category": "product", "title": "Current rule", "decision": "Keep current", "rule_class": "[P]", "owner": "Director", "reviewer": "QA", "source_artifact": "docs/plan.md", "approved_at": "2026-07-17", "changes_decision_id": ""}
        successor = {**decision, "decision_id": "DEC-002", "title": "Second rule", "changes_decision_id": "DEC-001"}
        snapshot = {"snapshot_id": "decision-editor-contract", "warnings": [], "revisions": [{"kind": "decisions", "sha256": "rev-decisions-1"}], "resources": {"decisions": [decision, successor]}}
        script = f'''const {{ chromium }} = require({json.dumps(str(PLAYWRIGHT))});
(async () => {{
  const browser = await chromium.launch({{headless: true, executablePath: {json.dumps(str(CHROME))}}});
  const page = await browser.newPage({{viewport: {{width: 1200, height: 900}}, reducedMotion: "reduce"}}); page.setDefaultTimeout(5000);
  let posted = null; let applyCount = 0; let prepareCount = 0; const pageErrors = []; page.on("pageerror", error => pageErrors.push(error.message));
  await page.route("**/api/meeting-brief", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(brief)}}})}}));
  await page.route("**/api/files**", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{data: [], warnings: []}}}})}}));
  await page.route("**/api/session", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{capability: "session-1", expires_at: "2099-01-01T00:00:00Z"}}}})}}));
  await page.route("**/api/snapshot", route => route.fulfill({{status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(snapshot)}}})}}));
  await page.route("**/api/commands/prepare", async route => {{ prepareCount += 1; posted = route.request().postDataJSON(); if (prepareCount === 1) await route.fulfill({{status: 409, contentType: "application/json", body: JSON.stringify({{ok: false, error: {{code: "RESOURCE_ID_DUPLICATED", message: "duplicate decision id"}}}})}}); else await route.fulfill({{status: 201, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{command_id: "CMD-D1", capability: "decision.append", kind: "decisions", resource_id: posted.resource_id, state: "prepared", changes: posted.changes, affected_files: ["docs/production/decision-log.csv"], unified_diff: "--- decisions\\n+++ decisions\\n+DEC-004,accepted", warnings: []}}}})}}); }});
  await page.route("**/api/commands/*/apply", route => {{ applyCount += 1; route.abort(); }});
  await page.goto({json.dumps(self.base)}, {{waitUntil: "networkidle"}});
  await page.locator('[data-view="decisions"]').first().click();
  await page.waitForSelector('[data-editor-kind="decisions"][data-editor-id="DEC-002"]');
  await page.locator('[data-editor-kind="decisions"][data-editor-id="DEC-002"]').click();
  await page.locator('#full-editor-form [name="decision_id"]').fill("DEC-003");
  await page.locator('#full-editor-form [name="title"]').fill("Updated rule");
  await page.locator('#full-editor-form [name="decision"]').fill("Use the updated rule");
  await page.locator('[data-view="work"]').first().click();
  await page.goBack();
  const blocked = await page.evaluate(() => ({{full: !!document.querySelector(".full-editor"), url: location.search, close: document.querySelector("[data-close-full-editor]")?.textContent || ""}}));
  await page.locator("[data-close-full-editor]").click();
  await page.waitForSelector('[data-editor-kind="decisions"][data-editor-id="DEC-002"]');
  await page.waitForFunction(() => document.activeElement?.dataset.editorId === "DEC-002");
  const discardedFocus = await page.evaluate(() => ({{url: location.search, editor: document.activeElement?.dataset.editorId || null}}));
  await page.locator('[data-editor-kind="decisions"][data-editor-id="DEC-002"]').click();
  await page.locator('#full-editor-form [name="decision_id"]').fill("DEC-003");
  await page.locator('#full-editor-form [name="title"]').fill("Updated rule");
  await page.locator('#full-editor-form [name="decision"]').fill("Use the updated rule");
  const livePreview = await page.locator(".editor-source-preview").textContent();
  await page.evaluate(() => {{ document.documentElement.style.zoom = "2"; }});
  const zoomFull = await page.evaluate(() => ({{
    pageFits: document.documentElement.scrollWidth <= document.documentElement.clientWidth,
    controls: [...document.querySelectorAll('.full-editor button, .full-editor input, .full-editor textarea')].filter(node => node.offsetParent !== null).map(node => ({{w: node.getBoundingClientRect().width, h: node.getBoundingClientRect().height}})),
    animation: getComputedStyle(document.querySelector(".full-editor")).animationName,
  }}));
  await page.evaluate(() => {{ document.documentElement.style.zoom = "1"; }});
  const before = await page.evaluate(() => ({{full: !!document.querySelector(".full-editor"), predecessorReadonly: document.querySelector('[name="changes_decision_id"]').readOnly, context: document.querySelector(".editor-context").textContent}}));
  await page.locator('#full-editor-form [data-prepare-command]').click();
  await page.waitForFunction(() => document.querySelector("#full-editor-status")?.textContent.includes("RESOURCE_ID_DUPLICATED"));
  const duplicate = await page.evaluate(() => ({{status: document.querySelector("#full-editor-status").textContent, id: document.querySelector('[name="decision_id"]').value, full: !!document.querySelector(".full-editor")}}));
  await page.locator('#full-editor-form [name="decision_id"]').fill("DEC-004");
  await page.locator('#full-editor-form [data-prepare-command]').click();
  await page.waitForSelector("#diff-confirmation[open]");
  const result = await page.evaluate(() => ({{diff: document.querySelector(".diff-paper").textContent, pageFits: document.documentElement.scrollWidth <= window.innerWidth}}));
  await browser.close(); console.log(JSON.stringify({{blocked, discardedFocus, livePreview, zoomFull, before, duplicate, result, posted, applyCount, prepareCount, pageErrors}}));
}})().catch(error => {{ console.error(error); process.exit(1); }});'''
        result = self.run_browser(script)
        self.assertTrue(result["blocked"]["full"])
        self.assertIn("view=decisions", result["blocked"]["url"])
        self.assertIn("Taslağı bırak", result["blocked"]["close"])
        self.assertIn("view=decisions", result["discardedFocus"]["url"])
        self.assertEqual(result["discardedFocus"]["editor"], "DEC-002")
        self.assertTrue(result["before"]["full"])
        self.assertTrue(result["before"]["predecessorReadonly"])
        self.assertIn("decision-log.csv", result["before"]["context"])
        self.assertIn("Canlı kaynak önizlemesi", result["before"]["context"])
        self.assertIn("İlişkiler ve etki", result["before"]["context"])
        self.assertIn("Değişiklik geçmişi", result["before"]["context"])
        self.assertIn("DEC-003", result["livePreview"])
        self.assertIn("Updated rule", result["livePreview"])
        self.assertTrue(result["zoomFull"]["pageFits"])
        self.assertTrue(all(item["w"] >= 44 and item["h"] >= 44 for item in result["zoomFull"]["controls"]))
        self.assertEqual(result["zoomFull"]["animation"], "none")
        self.assertTrue(result["duplicate"]["full"])
        self.assertEqual(result["duplicate"]["id"], "DEC-003")
        self.assertIn("RESOURCE_ID_DUPLICATED", result["duplicate"]["status"])
        self.assertEqual(result["posted"]["capability"], "decision.append")
        self.assertEqual(result["posted"]["resource_id"], "DEC-004")
        self.assertEqual(result["posted"]["expected_revision"], "rev-decisions-1")
        self.assertEqual(set(result["posted"]["changes"]), {"status", "category", "title", "decision", "rule_class", "owner", "reviewer", "source_artifact", "approved_at", "changes_decision_id"})
        self.assertEqual(result["posted"]["changes"]["changes_decision_id"], "DEC-002")
        self.assertEqual(result["applyCount"], 0)
        self.assertEqual(result["prepareCount"], 2)
        self.assertEqual(result["pageErrors"], [])
        self.assertIn("+DEC-004", result["result"]["diff"])
        self.assertTrue(result["result"]["pageFits"])

    def test_real_headless_mobile_accessibility_and_layout_contract(self) -> None:
        brief = {
            "snapshot_id": "browser-contract",
            "freshness": {"state": "fresh", "stale": False, "generated_at": "2026-07-17T10:00:00Z"},
            "warnings": [],
            "health": {
                "progress": {"complete": 0, "total": 0},
                "decisions": {"accepted": 0, "total": 0},
                "open_risks": 0,
                "verification": "not_run",
            },
            "focus": {"id": None, "label": "No active work", "owner": "", "status": "unknown", "gate": "", "next_step": ""},
            "attention": [],
            "workflow": {},
            "passage": [
                {"label": f"Geçiş {index}", "state": "complete" if index < 3 else "incomplete", "evidence": {"path": "README.md"}}
                for index in range(1, 8)
            ],
            "recent_activity": [],
        }
        script = f'''const {{ chromium }} = require({json.dumps(str(PLAYWRIGHT))});
(async () => {{
  const browser = await chromium.launch({{headless: true, executablePath: {json.dumps(str(CHROME))}}});
  const context = await browser.newContext({{viewport: {{width: 390, height: 844}}, reducedMotion: "reduce"}});
  const page = await context.newPage();
  await page.route("**/api/meeting-brief", route => route.fulfill({{
    status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {json.dumps(brief)}}})
  }}));
  await page.route("**/api/files**", route => route.fulfill({{
    status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{data: [], warnings: []}}}})
  }}));
  await page.route("**/api/snapshot", route => route.fulfill({{
    status: 200, contentType: "application/json", body: JSON.stringify({{ok: true, data: {{resources: {{actions: []}}, warnings: []}}}})
  }}));
  await page.goto({json.dumps(self.base)}, {{waitUntil: "networkidle"}});
  await page.waitForSelector(".meeting-brief");
  const overview = await page.evaluate(() => {{
    const search = document.querySelector("#search-button").getBoundingClientRect();
    const rail = document.querySelector(".passage-rail");
    const loading = document.createElement("span");
    loading.className = "loading-compass";
    document.body.append(loading);
    const animationNames = [".meeting-brief", ".passage-marker"].map(selector => getComputedStyle(document.querySelector(selector)).animationName);
    animationNames.push(getComputedStyle(loading).animationName);
    loading.remove();
    return {{
      search: {{width: search.width, height: search.height, labelVisible: getComputedStyle(document.querySelector(".search-label")).display !== "none"}},
      animations: animationNames,
      empty: {{
        text: document.querySelector(".focus-empty")?.textContent || "",
        domainIds: document.querySelectorAll(".brief-focus .domain-id").length,
        facts: document.querySelectorAll(".brief-focus .focus-facts").length,
        actions: document.querySelectorAll(".brief-focus .brief-actions").length,
      }},
      passage: {{count: rail.children.length, unclipped: rail.scrollWidth <= rail.clientWidth, widths: [...rail.children].map(node => node.getBoundingClientRect().width)}},
      pageFits: document.documentElement.scrollWidth <= window.innerWidth,
      announcer: {{width: getComputedStyle(document.querySelector("#view-announcer")).width, position: getComputedStyle(document.querySelector("#view-announcer")).position}},
    }};
  }});
  const more = page.locator("#more-navigation-button");
  await more.click();
  const dialogFocused = await page.evaluate(() => document.querySelector("#more-navigation").contains(document.activeElement));
  await page.keyboard.press("Escape");
  await page.waitForFunction(() => !document.querySelector("#more-navigation").open);
  const escapeFocus = await page.evaluate(() => document.activeElement?.id);
  await more.click();
  await page.locator('#more-navigation [data-view="actions"]').click();
  await page.waitForFunction(() => document.title.startsWith("Aksiyonlar"));
  const secondary = await page.evaluate(() => ({{
    title: document.title,
    moreCurrent: document.querySelector("#more-navigation-button").getAttribute("aria-current"),
    moreVisible: document.querySelector("#more-navigation-button").getBoundingClientRect().width > 0,
    dialogOpen: document.querySelector("#more-navigation").open,
    headingFocused: document.activeElement?.id === "view-title",
    emptyText: document.querySelector("#main-content")?.textContent || "",
  }}));
  await browser.close();
  console.log(JSON.stringify({{overview, dialogFocused, escapeFocus, secondary}}));
}})().catch(error => {{ console.error(error); process.exit(1); }});'''
        result = self.run_browser(script)
        self.assertGreaterEqual(result["overview"]["search"]["width"], 44)
        self.assertGreaterEqual(result["overview"]["search"]["height"], 44)
        self.assertTrue(result["overview"]["search"]["labelVisible"])
        self.assertEqual(result["overview"]["animations"], ["none", "none", "none"])
        self.assertIn("Aktif iş yok", result["overview"]["empty"]["text"])
        self.assertIn("Yetkili iş kaydı", result["overview"]["empty"]["text"])
        self.assertEqual(result["overview"]["empty"]["domainIds"], 0)
        self.assertEqual(result["overview"]["empty"]["facts"], 0)
        self.assertEqual(result["overview"]["empty"]["actions"], 0)
        self.assertEqual(result["overview"]["passage"]["count"], 7)
        self.assertTrue(result["overview"]["passage"]["unclipped"])
        self.assertTrue(all(width > 0 for width in result["overview"]["passage"]["widths"]))
        self.assertTrue(result["overview"]["pageFits"])
        self.assertEqual(result["overview"]["announcer"], {"width": "1px", "position": "absolute"})
        self.assertTrue(result["dialogFocused"])
        self.assertEqual(result["escapeFocus"], "more-navigation-button")
        self.assertEqual(result["secondary"]["title"], "Aksiyonlar · The Captain's Share")
        self.assertEqual(result["secondary"]["moreCurrent"], "page")
        self.assertTrue(result["secondary"]["moreVisible"])
        self.assertFalse(result["secondary"]["dialogOpen"])
        self.assertTrue(result["secondary"]["headingFocused"])
        self.assertIn("Kayıtlı aksiyon yok.", result["secondary"]["emptyText"])
        self.assertNotIn("filtreyi temizle", result["secondary"]["emptyText"])

    def test_jobs_persist_across_navigation_poll_serially_and_remain_mobile_accessible(self) -> None:
        brief = {
            "snapshot_id": "jobs-browser", "freshness": {"state": "fresh", "stale": False}, "warnings": [],
            "health": {"progress": {"complete": 0, "total": 0}, "decisions": {"accepted": 0, "total": 0}, "open_risks": 0, "verification": "running"},
            "focus": {"id": None, "label": "No active work", "owner": "", "status": "unknown", "gate": "", "next_step": ""},
            "attention": [], "workflow": {}, "passage": [], "recent_activity": [],
        }
        specs = [
            {"job_id": "tests", "title": "Test paketi", "argv": ["/python", "-m", "unittest"], "timeout_seconds": 60, "output_limit": 131072, "concurrency_class": "verification", "read_only": True},
            {"job_id": "week2-verifier", "title": "Week 2 doğrulayıcısı", "argv": ["/python", "tools/verify_m0_week2.py"], "timeout_seconds": 60, "output_limit": 131072, "concurrency_class": "verification", "read_only": True},
        ]
        old = {"run_id": "JOB-OLD", "job_id": "tests", "title": "Test paketi", "state": "passed", "started_at": "2026-07-18T09:00:00Z", "finished_at": "2026-07-18T09:00:01Z", "duration_seconds": 1, "returncode": 0, "output_truncated": False, "snapshot_id": "snap-old", "finished_snapshot_id": "snap-old", "source_changed_during_run": False, "stale": False, "read_only": True}
        script = f'''const {{ chromium }} = require({json.dumps(str(PLAYWRIGHT))});
(async () => {{
  const browser = await chromium.launch({{headless:true,executablePath:{json.dumps(str(CHROME))}}});
  const context = await browser.newContext({{viewport:{{width:320,height:760}},reducedMotion:"reduce"}});
  const page = await context.newPage(); page.setDefaultTimeout(6000);
  const brief = {json.dumps(brief)}, specs = {json.dumps(specs)}, old = {json.dumps(old)};
  let active=0,maxActive=0,run1Polls=0,canceled=false;
  const full = (base, output) => ({{...base,argv:specs.find(s=>s.job_id===base.job_id).argv,output,source_hashes:{{a:"1"}},finished_source_hashes:{{a:"1"}},concurrency_class:"verification"}});
  await page.route("**/api/**", async route => {{
    const request=route.request(), url=new URL(request.url()), path=url.pathname, method=request.method();
    const reply=data=>route.fulfill({{status:200,contentType:"application/json",body:JSON.stringify({{ok:true,data}})}});
    if(path==="/api/session") return reply({{capability:"x".repeat(40),expires_at:"2099-01-01T00:00:00Z"}});
    if(path==="/api/meeting-brief") return reply(brief);
    if(path==="/api/files") return reply({{data:[],warnings:[]}});
    if(path==="/api/jobs"&&method==="GET") {{ const recent={{...old,run_id:"JOB-RUN1",state:"passed",started_at:"2026-07-18T10:00:00Z",finished_at:"2026-07-18T10:00:01Z",snapshot_id:"snap-new",finished_snapshot_id:"snap-new"}}; return reply({{specs,runs:run1Polls>1?[recent,old]:[old],last_known_good:{{tests:run1Polls>1?recent:old,"week2-verifier":null}}}}); }}
    if(path==="/api/job-runs/JOB-OLD") return reply(full(old,"persisted output"));
    if(path==="/api/jobs/tests/runs"&&method==="POST") return reply(full({{...old,run_id:"JOB-RUN1",state:"running",started_at:"2026-07-18T10:00:00Z",finished_at:null,duration_seconds:null,returncode:null,snapshot_id:"snap-new",finished_snapshot_id:null}},"başladı"));
    if(path==="/api/job-runs/JOB-RUN1") {{ active++; maxActive=Math.max(maxActive,active); await new Promise(r=>setTimeout(r,35)); run1Polls++; active--; const done=run1Polls>1; return reply(full({{...old,run_id:"JOB-RUN1",state:done?"passed":"running",started_at:"2026-07-18T10:00:00Z",finished_at:done?"2026-07-18T10:00:01Z":null,duration_seconds:done?1:null,returncode:done?0:null,snapshot_id:"snap-new",finished_snapshot_id:done?"snap-new":null}},done?"all green":"still running")); }}
    if(path==="/api/jobs/week2-verifier/runs"&&method==="POST") return reply(full({{...old,run_id:"JOB-RUN2",job_id:"week2-verifier",title:"Week 2 doğrulayıcısı",state:"running",finished_at:null,duration_seconds:null,returncode:null}},"verifying"));
    if(path==="/api/job-runs/JOB-RUN2"&&method==="GET") return reply(full({{...old,run_id:"JOB-RUN2",job_id:"week2-verifier",title:"Week 2 doğrulayıcısı",state:canceled?"canceled":"running",returncode:null}},"verifying"));
    if(path==="/api/job-runs/JOB-RUN2/cancel"&&method==="POST") {{ canceled=true; return reply(full({{...old,run_id:"JOB-RUN2",job_id:"week2-verifier",title:"Week 2 doğrulayıcısı",state:"canceled",returncode:null}},"canceled")); }}
    return route.fulfill({{status:404,contentType:"application/json",body:JSON.stringify({{ok:false,error:{{code:"MOCK_MISSING",message:path}}}})}});
  }});
  await page.goto({json.dumps(self.base + "/?view=jobs")}); await page.waitForSelector(".job-card");
  const persisted=await page.locator(".job-card").first().textContent();
  await page.locator(".job-card").first().getByRole("button",{{name:"Yeni koşu başlat"}}).click();
  await page.locator('.mobile-nav-item[data-view="overview"]').click(); await page.waitForSelector(".meeting-brief");
  await page.waitForTimeout(1250); const awayStayed=await page.locator(".meeting-brief").count()===1;
  await page.locator("#more-navigation-button").click(); await page.locator('#more-navigation [data-view="jobs"]').click();
  await page.waitForFunction(()=>document.querySelector(".job-card")?.textContent.includes("all green"));
  const returned=await page.locator(".job-card").first().textContent();
  const verifier=page.locator(".job-card").nth(1); await verifier.getByRole("button",{{name:"Yeni koşu başlat"}}).click();
  const cancel=verifier.getByRole("button",{{name:"Koşuyu iptal et"}}); await cancel.focus(); await page.keyboard.press("Enter"); await page.waitForFunction(()=>document.querySelectorAll(".job-card")[1]?.textContent.includes("İptal edildi"));
  const layout=await page.evaluate(()=>({{fits:document.documentElement.scrollWidth<=innerWidth,buttons:[...document.querySelectorAll(".job-card button")].every(b=>b.getBoundingClientRect().height>=44),font:parseFloat(getComputedStyle(document.querySelector(".job-provenance dd")).fontSize),animation:getComputedStyle(document.querySelector(".job-card")).animationName,logs:[...document.querySelectorAll('.job-log')].map(n=>[n.getAttribute('role'),n.getAttribute('aria-live')]),polite:document.querySelector('.job-live-state').getAttribute('aria-live')}}));
  await browser.close(); console.log(JSON.stringify({{persisted,returned,awayStayed,maxActive,canceled,layout}}));
}})().catch(e=>{{console.error(e);process.exit(1)}});'''
        result = self.run_browser(script)
        self.assertIn("persisted output", result["persisted"])
        self.assertIn("all green", result["returned"])
        self.assertIn("Son bilinen iyi koşu", result["returned"])
        self.assertTrue(result["awayStayed"])
        self.assertEqual(result["maxActive"], 1)
        self.assertTrue(result["canceled"])
        self.assertTrue(result["layout"]["fits"])
        self.assertTrue(result["layout"]["buttons"])
        self.assertGreaterEqual(result["layout"]["font"], 12)
        self.assertEqual(result["layout"]["animation"], "none")
        self.assertTrue(all(item == ["log", "off"] for item in result["layout"]["logs"]))
        self.assertEqual(result["layout"]["polite"], "polite")

    def test_real_temp_repository_job_persists_restarts_and_fits_at_200_percent(self) -> None:
        root_before = subprocess.run(
            ["git", "status", "--porcelain"], cwd=ROOT, check=True, capture_output=True, text=True
        ).stdout
        self.addCleanup(
            lambda: self.assertEqual(
                subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, check=True, capture_output=True, text=True).stdout,
                root_before,
            )
        )
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary) / "repo"
            repo.mkdir()
            shutil.copytree(ROOT / "docs", repo / "docs")
            shutil.copytree(ROOT / "prototypes", repo / "prototypes")
            (repo / "tests").mkdir()
            (repo / "tests" / "test_job_acceptance.py").write_text(
                "import unittest\nclass Acceptance(unittest.TestCase):\n    def test_real_job(self): self.assertTrue(True)\n",
                encoding="utf-8",
            )
            (repo / "tools").mkdir()
            shutil.copy2(ROOT / "tools" / "verify_m0_week2.py", repo / "tools" / "verify_m0_week2.py")
            history = repo / "docs" / "production" / "project-command-job-history.json"
            history.write_text("[]\n", encoding="utf-8")
            audit = repo / "docs" / "production" / "project-command-audit.jsonl"
            audit.write_text("", encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "jobs@example.test"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Jobs Acceptance"], cwd=repo, check=True)
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-qm", "fixture"], cwd=repo, check=True)

            server = create_server(repo, port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{server.server_port}"
            try:
                script = f'''const {{chromium}}=require({json.dumps(str(PLAYWRIGHT))});
(async()=>{{const browser=await chromium.launch({{headless:true,executablePath:{json.dumps(str(CHROME))}}});
const context=await browser.newContext({{viewport:{{width:640,height:900}},reducedMotion:"reduce"}});const page=await context.newPage();page.setDefaultTimeout(15000);
await page.goto({json.dumps(base + "/?view=jobs")});await page.waitForSelector(".job-card");
await page.locator(".job-card").first().getByRole("button",{{name:"Yeni koşu başlat"}}).click();
await page.waitForFunction(()=>document.querySelector(".job-card")?.textContent.includes("Geçti"));
await page.evaluate(()=>{{document.documentElement.style.zoom="2";}});await page.waitForTimeout(100);
const result=await page.evaluate(()=>({{text:document.querySelector(".job-card")?.textContent||"",fits:document.documentElement.scrollWidth<=innerWidth,buttons:[...document.querySelectorAll(".job-card button")].every(node=>node.getBoundingClientRect().height>=44),zoom:getComputedStyle(document.documentElement).zoom}}));
await browser.close();console.log(JSON.stringify(result));}})().catch(e=>{{console.error(e);process.exit(1)}});'''
                first = self.run_browser(script)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)
            self.assertIn("Geçti", first["text"])
            self.assertIn("Ran 1 test", first["text"])
            self.assertTrue(first["fits"])
            self.assertTrue(first["buttons"])
            self.assertEqual(first["zoom"], "2")
            changed = subprocess.run(["git", "status", "--porcelain"], cwd=repo, check=True, capture_output=True, text=True).stdout.splitlines()
            self.assertEqual(changed, [" M docs/production/project-command-job-history.json"])

            restarted = create_server(repo, port=0)
            restarted_thread = threading.Thread(target=restarted.serve_forever, daemon=True)
            restarted_thread.start()
            restarted_base = f"http://127.0.0.1:{restarted.server_port}"
            try:
                script = f'''const {{chromium}}=require({json.dumps(str(PLAYWRIGHT))});(async()=>{{const browser=await chromium.launch({{headless:true,executablePath:{json.dumps(str(CHROME))}}});const page=await browser.newPage({{viewport:{{width:320,height:760}}}});page.setDefaultTimeout(10000);await page.goto({json.dumps(restarted_base + "/?view=jobs")});await page.waitForFunction(()=>document.querySelector(".job-card")?.textContent.includes("Ran 1 test"));const text=await page.locator(".job-card").first().textContent();await browser.close();console.log(JSON.stringify({{text}}));}})().catch(e=>{{console.error(e);process.exit(1)}});'''
                second = self.run_browser(script)
            finally:
                restarted.shutdown()
                restarted.server_close()
                restarted_thread.join(timeout=2)
            self.assertIn("Son bilinen iyi koşu", second["text"])
            self.assertIn("Ran 1 test", second["text"])


if __name__ == "__main__":
    unittest.main()
