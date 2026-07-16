import { api, ApiError } from "./api.js";

const content = document.querySelector("#main-content");
const statusBanner = document.querySelector("#status-banner");
const connectionLabel = document.querySelector("#connection-label");
const drawer = document.querySelector("#evidence-drawer");
const drawerTitle = document.querySelector("#drawer-title");
const drawerContent = document.querySelector("#drawer-content");
let lastOverview = null;
let lastDialogTrigger = null;

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }
function valueOrUnknown(value) { return value === null || value === undefined || value === "" ? "unknown" : String(value); }

function evidenceButton(label, evidence) {
  const button = element("button", "source-button", label);
  button.type = "button";
  button.addEventListener("click", () => openEvidence(label, evidence, button));
  return button;
}

function openEvidence(title, evidence, trigger) {
  lastDialogTrigger = trigger;
  drawerTitle.textContent = title;
  clear(drawerContent);
  const path = evidence?.path || "not recorded";
  drawerContent.append(element("p", "eyebrow", "Authoritative source"));
  drawerContent.append(element("h3", "", path));
  if (evidence?.line) drawerContent.append(element("p", "", `Line ${evidence.line}`));
  const copy = element("button", "primary-button", "Copy source path");
  copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(path); announce(`Copied ${path}`); }
    catch { announce("The path could not be copied.", true); }
  });
  drawerContent.append(copy);
  if (path !== "not recorded" && path !== "unknown" && path !== "." && !path.endsWith("/")) {
    const open = element("button", "icon-button", "Open in editor");
    open.addEventListener("click", async () => {
      try {
        const result = await api.post("/api/open-file", { path });
        announce(result.state === "opened" ? `Opened ${path}` : result.message || `Could not open ${path}`, result.state !== "opened");
      } catch (error) { announce(error.message || "The file could not be opened.", true); }
    });
    drawerContent.append(open);
  }
  drawer.showModal();
}

function renderOverview(overview) {
  lastOverview = overview;
  clear(content);
  const routeCard = element("section", "route-card");
  const routeHead = element("div", "route-card-head");
  routeHead.append(element("h2", "", "Current passage"));
  routeHead.append(element("span", "", `Read ${new Date(overview.generated_at).toLocaleTimeString()}`));
  routeCard.append(routeHead);
  const route = element("div", "passage-route");
  const currentIndex = overview.passage.findIndex((item) => item.state !== "complete");
  overview.passage.forEach((item, index) => {
    const stop = element("div", `route-stop ${item.state === "complete" ? "is-complete" : index === currentIndex ? "is-current" : ""}`);
    stop.append(element("span", "route-stop-dot", item.state === "complete" ? "✓" : String(index + 1)));
    const button = element("button", "", item.label);
    button.addEventListener("click", () => openEvidence(item.label, item.evidence, button));
    stop.append(button); route.append(stop);
  });
  routeCard.append(route); content.append(routeCard);

  const grid = element("div", "overview-grid");
  const condition = element("section", "panel");
  condition.append(element("p", "panel-label", "Ship's condition"));
  const metrics = element("div", "condition-grid");
  [
    [overview.counts.test_definitions, "Test definitions", { path: "tests/" }],
    [overview.counts.fixtures, "Golden fixtures", { path: "prototypes/" }],
    [overview.counts.tracked_files, "Tracked files", { path: "." }],
  ].forEach(([value, label, evidence]) => {
    const metric = element("div", "metric");
    metric.append(element("strong", "", valueOrUnknown(value)));
    metric.append(element("span", "", label));
    metric.append(evidenceButton("Inspect source", evidence));
    metrics.append(metric);
  });
  condition.append(metrics); grid.append(condition);

  const next = element("section", "panel"); next.append(element("p", "panel-label", "Next order"));
  const nextBody = element("div", "next-order");
  nextBody.append(element("h2", "", overview.next_work?.label || "No next order recorded"));
  nextBody.append(element("p", "", overview.next_work?.summary || "The master plan does not name another package."));
  if (overview.next_work?.evidence) nextBody.append(evidenceButton("Open authority", overview.next_work.evidence));
  next.append(nextBody); grid.append(next);

  const journal = element("section", "panel"); journal.append(element("p", "panel-label", "Captain's journal"));
  const journalList = element("ul", "journal-list");
  overview.passage.slice(0, 7).forEach((item) => {
    const row = element("li"); row.append(element("span", "", item.label)); row.append(element("span", `state-${item.state}`, item.state)); journalList.append(row);
  });
  journal.append(journalList); grid.append(journal);

  const evidence = element("section", "panel"); evidence.append(element("p", "panel-label", "Latest evidence"));
  const evidenceList = element("ul", "evidence-list");
  (overview.latest_evidence.length ? overview.latest_evidence : [{ label: "No evidence recorded", state: "unknown", source: { path: "unknown" } }]).forEach((item) => {
    const row = element("li"); row.append(element("span", "", item.label)); row.append(evidenceButton(item.state, item.source)); evidenceList.append(row);
  });
  evidence.append(evidenceList); grid.append(evidence); content.append(grid);

  const repo = overview.repository;
  connectionLabel.textContent = `${repo.branch} · ${repo.clean ? "clean" : "working changes"}`;
  showWarnings(overview.warnings || []);
}

function setViewHeading(title, eyebrow = "Live repository") {
  document.querySelector("#view-title").textContent = title;
  document.querySelector("#view-eyebrow").textContent = eyebrow;
}

function renderPassage() {
  clear(content);
  const list = element("section", "record-list");
  (lastOverview?.passage || []).forEach((item, index) => {
    const card = element("article", "record-card");
    const number = element("span", "record-index", String(index + 1).padStart(2, "0"));
    const body = element("div"); body.append(element("p", "eyebrow", `${item.track} · ${item.state}`)); body.append(element("h2", "", item.label)); body.append(element("p", "record-summary", item.summary));
    card.append(number, body, evidenceButton("Evidence", item.evidence)); list.append(card);
  });
  content.append(list);
}

function renderRisks() {
  clear(content);
  const risks = (lastOverview?.passage || []).filter((item) => item.state !== "complete");
  const warnings = lastOverview?.warnings || [];
  if (!risks.length && !warnings.length) { content.append(emptyState("No explicit open risks are recorded.")); return; }
  const list = element("section", "record-list");
  risks.forEach((item) => {
    const card = element("article", "record-card risk-card");
    card.append(element("span", "risk-signal", "!"));
    const body = element("div"); body.append(element("p", "eyebrow", "Incomplete work package")); body.append(element("h2", "", item.label)); body.append(element("p", "record-summary", item.summary));
    card.append(body, evidenceButton("Authority", item.evidence)); list.append(card);
  });
  warnings.forEach((warning) => {
    const card = element("article", "record-card risk-card"); card.append(element("span", "risk-signal", "!"));
    const body = element("div"); body.append(element("p", "eyebrow", warning.code)); body.append(element("h2", "", warning.message)); card.append(body); list.append(card);
  });
  content.append(list);
}

function emptyState(message) {
  const state = element("section", "empty-state"); state.append(element("h2", "", "No records found")); state.append(element("p", "", message)); return state;
}

function textFilter(label, onInput) {
  const wrap = element("label", "filter-field"); wrap.append(element("span", "", label));
  const input = element("input"); input.type = "search"; input.value = new URLSearchParams(location.search).get("query") || ""; input.addEventListener("input", onInput); wrap.append(input); return { wrap, input };
}

function renderTable(records, columns, onOpen) {
  if (!records.length) return emptyState("Clear the active search or filter to see more records.");
  const wrap = element("div", "table-wrap"); const table = element("table", "data-table"); const head = element("thead"); const headRow = element("tr");
  columns.forEach((column) => headRow.append(element("th", "", column.label))); head.append(headRow); table.append(head); const body = element("tbody");
  records.forEach((record) => {
    const row = element("tr"); if (onOpen) { row.tabIndex = 0; row.addEventListener("click", () => onOpen(record, row)); row.addEventListener("keydown", (event) => { if (event.key === "Enter") onOpen(record, row); }); }
    columns.forEach((column) => { const cell = element("td", "", valueOrUnknown(record[column.key])); cell.dataset.label = column.label; row.append(cell); }); body.append(row);
  });
  table.append(body); wrap.append(table); return wrap;
}

async function renderFiles() {
  clear(content); const toolbar = element("div", "view-toolbar");
  const search = textFilter("Filter paths", async () => {
    updateUrl({ query: search.input.value }, false);
    const payload = await api.get(`/api/files?query=${encodeURIComponent(search.input.value)}`);
    results.replaceChildren(renderFileResults(payload.data));
  });
  toolbar.append(search.wrap); content.append(toolbar); const results = element("section"); content.append(results);
  const payload = await api.get(`/api/files?query=${encodeURIComponent(search.input.value)}`); results.append(renderFileResults(payload.data));
}

function renderFileResults(records) {
  return renderTable(records, [{ key: "path", label: "Path" }, { key: "suffix", label: "Type" }, { key: "size", label: "Bytes" }], (record, trigger) => openFileDetail(record.path, trigger));
}

async function openFileDetail(path, trigger) {
  const payload = await api.get(`/api/file?path=${encodeURIComponent(path)}`);
  lastDialogTrigger = trigger; drawerTitle.textContent = path; clear(drawerContent);
  drawerContent.append(element("p", "eyebrow", payload.data.truncated ? "Preview truncated" : "Complete preview"));
  const pre = element("pre", "source-preview", payload.data.text); drawerContent.append(pre);
  const actions = element("div", "drawer-actions");
  const copy = element("button", "icon-button", "Copy path"); copy.addEventListener("click", () => copyPath(path));
  const open = element("button", "primary-button", "Open in editor"); open.addEventListener("click", () => openEditor(path)); actions.append(copy, open); drawerContent.append(actions); drawer.showModal();
}

async function copyPath(path) { try { await navigator.clipboard.writeText(path); announce(`Copied ${path}`); } catch { announce("The path could not be copied.", true); } }
async function openEditor(path) { try { const result = await api.post("/api/open-file", { path }); announce(result.state === "opened" ? `Opened ${path}` : result.message, result.state !== "opened"); } catch (error) { announce(error.message, true); } }

async function renderRecords(kind) {
  clear(content); const payload = await api.get(`/api/records?kind=${encodeURIComponent(kind)}`); const records = payload.data;
  const keys = records.length ? Object.keys(records[0]).slice(0, 5) : [];
  content.append(renderTable(records, keys.map((key) => ({ key, label: key.replaceAll("_", " ") })), (record, trigger) => openRecord(record, trigger)));
  showWarnings(payload.warnings || []);
}

function openRecord(record, trigger) {
  lastDialogTrigger = trigger; drawerTitle.textContent = record.decision_id || record.work_id || record.scope_id || record.research_id || "Record"; clear(drawerContent);
  const dl = element("dl", "record-detail"); Object.entries(record).forEach(([key, value]) => { dl.append(element("dt", "", key.replaceAll("_", " "))); dl.append(element("dd", "", valueOrUnknown(value))); }); drawerContent.append(dl); drawer.showModal();
}

async function renderFixtures() {
  clear(content); const payload = await api.get("/api/fixtures"); const grid = element("section", "fixture-grid");
  payload.data.forEach((fixture) => {
    const card = element("article", "fixture-card"); card.append(element("p", "eyebrow", fixture.domain)); card.append(element("h2", "", fixture.id)); card.append(element("p", "record-summary", fixture.purpose));
    const button = element("button", "source-button", "Inspect fixture"); button.addEventListener("click", () => { lastDialogTrigger = button; drawerTitle.textContent = fixture.id; clear(drawerContent); drawerContent.append(element("pre", "source-preview", JSON.stringify(fixture.raw, null, 2))); drawerContent.append(evidenceButton("Source path", { path: fixture.path })); drawer.showModal(); }); card.append(button); grid.append(card);
  }); content.append(grid); showWarnings(payload.warnings || []);
}

function actionPanel(action, title, description) {
  const panel = element("article", "action-card"); panel.append(element("p", "eyebrow", "Allow-listed local action")); panel.append(element("h2", "", title)); panel.append(element("p", "record-summary", description));
  const button = element("button", "primary-button", `Run ${title}`); const state = element("p", "action-state", "Not run this session"); const log = element("pre", "action-log", ""); log.hidden = true;
  button.addEventListener("click", async () => {
    button.disabled = true; state.textContent = "Running · 00:00"; log.hidden = false; log.textContent = "Starting…";
    try {
      const started = await api.post("/api/actions", { action });
      const final = await api.pollAction(started.run_id, (record) => { state.textContent = `${record.state} · ${record.duration_seconds ?? "…"}s`; log.textContent = record.output || "Waiting for output…"; if (record.output_truncated) state.textContent += " · output truncated"; });
      announce(`${title}: ${final.state}`, final.state !== "passed");
    } catch (error) { state.textContent = error.code === "REQUEST_TIMED_OUT" ? "Request timed out" : error.message; announce(state.textContent, true); }
    finally { button.disabled = false; }
  }); panel.append(button, state, log); return panel;
}

function renderTests() {
  clear(content); const grid = element("section", "action-grid");
  grid.append(actionPanel("tests", "test suite", "Discover and run all Python unit tests."));
  grid.append(actionPanel("week2-verifier", "Week 2 verifier", "Recompute all economy, grievance and vote fixtures.")); content.append(grid);
}

async function renderGitHistory() {
  clear(content); const payload = await api.get("/api/git/log?limit=50");
  content.append(renderTable(payload.data, [{ key: "short_hash", label: "Commit" }, { key: "subject", label: "Subject" }, { key: "author", label: "Author" }, { key: "date", label: "Date" }], openRecord)); showWarnings(payload.warnings || []);
}

async function renderWorkingChanges() {
  clear(content); const [status, diff] = await Promise.all([api.get("/api/git/status"), api.get("/api/git/diff")]);
  const grid = element("section", "action-grid"); const statusPanel = element("article", "panel"); statusPanel.append(element("p", "panel-label", "Git status")); statusPanel.append(element("pre", "source-preview", status.data.text || "Working tree clean"));
  const diffPanel = element("article", "panel"); diffPanel.append(element("p", "panel-label", "Unstaged diff")); diffPanel.append(element("pre", "source-preview", diff.data.text || "No unstaged changes")); grid.append(statusPanel, diffPanel); content.append(grid);
}

const VIEW_CONFIG = {
  overview: ["Captain's chart", () => renderOverview(lastOverview)],
  passage: ["Passage plan", renderPassage], risks: ["Open risks", renderRisks], files: ["Files & contents", renderFiles],
  decisions: ["Decisions", () => renderRecords("decisions")], dependencies: ["Dependencies", () => renderRecords("dependencies")], scope: ["Scope", () => renderRecords("scope")], research: ["Research", () => renderRecords("research")],
  fixtures: ["Fixture explorer", renderFixtures], tests: ["Tests & audits", renderTests], "git-history": ["Git history", renderGitHistory], "working-changes": ["Working changes", renderWorkingChanges],
};

function updateUrl(changes, push = true) {
  const params = new URLSearchParams(location.search); Object.entries(changes).forEach(([key, value]) => value ? params.set(key, value) : params.delete(key));
  const url = `${location.pathname}?${params.toString()}`; if (push) history.pushState({}, "", url); else history.replaceState({}, "", url);
}

async function navigate(view, push = true) {
  const config = VIEW_CONFIG[view] || VIEW_CONFIG.overview; setViewHeading(config[0]);
  document.querySelectorAll(".nav-item").forEach((button) => button.classList.toggle("is-active", button.dataset.view === view)); if (push) updateUrl({ view });
  clear(content); content.append(element("section", "loading-state", "Reading current sources…"));
  try { if (!lastOverview) lastOverview = await api.get("/api/overview"); await config[1](); }
  catch (error) { renderError(error); }
}

async function performSearch(query) {
  const results = document.querySelector("#search-results"); clear(results); if (!query.trim()) { results.append(element("p", "", "Type to search the repository.")); return; }
  try {
    const payload = await api.get(`/api/files?query=${encodeURIComponent(query)}`); if (!payload.data.length) { results.append(emptyState("No paths match this search.")); return; }
    payload.data.slice(0, 30).forEach((record) => { const button = element("button", "search-result", record.path); button.addEventListener("click", () => { document.querySelector("#global-search").close(); navigate("files"); updateUrl({ query: query }, false); }); results.append(button); });
  } catch (error) { results.append(element("p", "", error.message)); }
}

function restoreDialogFocus() { lastDialogTrigger?.focus(); }

function showWarnings(warnings) {
  if (!warnings.length) { statusBanner.hidden = true; return; }
  statusBanner.hidden = false;
  statusBanner.textContent = warnings.map((warning) => `${warning.code}: ${warning.message}`).join(" · ");
}

function renderError(error) {
  clear(content);
  const section = element("section", "error-state");
  section.append(element("h2", "", "The chart could not be read"));
  section.append(element("p", "", error instanceof ApiError ? `${error.code}: ${error.message}` : "The local audit server is unavailable."));
  const retry = element("button", "primary-button", "Try again"); retry.addEventListener("click", refreshOverview); section.append(retry); content.append(section);
  connectionLabel.textContent = "Chart paused";
}

async function refreshOverview() {
  document.querySelector("#refresh-button").disabled = true;
  try { renderOverview(await api.get("/api/overview")); }
  catch (error) { renderError(error); }
  finally { document.querySelector("#refresh-button").disabled = false; }
}

function announce(message, isError = false) {
  const region = document.querySelector("#toast-region");
  const toast = element("div", isError ? "status-banner" : "panel", message); region.append(toast);
  window.setTimeout(() => toast.remove(), 3000);
}

document.querySelector("#refresh-button").addEventListener("click", async () => {
  lastOverview = await api.get("/api/overview");
  const view = new URLSearchParams(location.search).get("view") || "overview";
  await navigate(view, false);
});
document.querySelectorAll(".nav-item").forEach((button) => button.addEventListener("click", () => navigate(button.dataset.view)));
document.querySelectorAll("[data-close-dialog]").forEach((button) => button.addEventListener("click", () => {
  document.querySelector(`#${button.dataset.closeDialog}`).close();
}));
drawer.addEventListener("close", restoreDialogFocus);
document.querySelector("#search-button").addEventListener("click", (event) => {
  lastDialogTrigger = event.currentTarget; document.querySelector("#global-search").showModal(); document.querySelector("#search-input").focus();
});
document.querySelector("#global-search").addEventListener("close", restoreDialogFocus);
document.querySelector("#search-input").addEventListener("input", (event) => performSearch(event.target.value));
window.addEventListener("popstate", () => navigate(new URLSearchParams(location.search).get("view") || "overview", false));
window.addEventListener("keydown", (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    event.preventDefault(); lastDialogTrigger = document.activeElement; document.querySelector("#global-search").showModal(); document.querySelector("#search-input").focus();
  }
  if (event.key === "Escape") document.querySelectorAll("dialog[open]").forEach((dialog) => dialog.close());
});

navigate(new URLSearchParams(location.search).get("view") || "overview", false);
