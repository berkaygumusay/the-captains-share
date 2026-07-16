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

document.querySelector("#refresh-button").addEventListener("click", refreshOverview);
document.querySelectorAll("[data-close-dialog]").forEach((button) => button.addEventListener("click", () => {
  document.querySelector(`#${button.dataset.closeDialog}`).close();
}));
drawer.addEventListener("close", () => lastDialogTrigger?.focus());
document.querySelector("#search-button").addEventListener("click", (event) => {
  lastDialogTrigger = event.currentTarget; document.querySelector("#global-search").showModal(); document.querySelector("#search-input").focus();
});
document.querySelector("#global-search").addEventListener("close", () => lastDialogTrigger?.focus());

refreshOverview();
