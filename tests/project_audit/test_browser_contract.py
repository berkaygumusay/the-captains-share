from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import threading
import unittest

from tools.project_audit.server import create_server


ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "tools" / "project_audit" / "static"
STATE_MODULE = (STATIC / "state.js").as_uri()
MEETING_BRIEF_MODULE = (STATIC / "meeting-brief.js").as_uri()
PROJECT_MAP_MODULE = (STATIC / "project-map.js").as_uri()
PLAYWRIGHT = Path("/Applications/ChatGPT.app/Contents/Resources/cua_node/lib/node_modules/playwright")
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


class BrowserContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        bundled = Path("/Applications/ChatGPT.app/Contents/Resources/cua_node/bin/node")
        cls.node = os.environ.get("PROJECT_AUDIT_NODE") or shutil.which("node")
        if not cls.node and bundled.is_file():
            cls.node = str(bundled)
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
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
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
  console.log(JSON.stringify({{selected, search, focusedCount, hiddenSecondHop, secondHop, allCount}}));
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
        self.assertEqual(result["allCount"], 4)
        self.assertEqual(result["search"]["ids"], ["M0W2-02", "STABLE-OTHER", "HEADING-01", "PATH-01", "TEXT-01"])
        self.assertEqual(result["search"]["kinds"], ["Stable ID", "Stable ID", "Başlık", "Kaynak yolu", "Metin"])
        self.assertLess(len(result["search"]["first"]["labelled"]), 80)
        self.assertNotIn("dependency-register", result["search"]["first"]["labelled"])
        self.assertIn("dependency-register", result["search"]["first"]["described"])
        self.assertNotIn("{", result["search"]["first"]["excerpt"])
        self.assertNotIn('"', result["search"]["first"]["excerpt"])
        self.assertNotIn("Eski sonuç", result["search"]["first"]["text"])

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


if __name__ == "__main__":
    unittest.main()
