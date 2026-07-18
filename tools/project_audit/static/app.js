import { api, ApiError } from "./api.js";
import { createFileReferenceIndex, tokenizeFileReferences } from "./file-references.js";
import { clear, element, showExclusiveModal, valueOrUnknown } from "./dom.js";
import { configureEditor, guardEditorNavigation, openFullEditor, openQuickEditor, restoreCommand } from "./editor.js";
import { renderMeetingBrief } from "./meeting-brief.js";
import { renderProjectMap } from "./project-map.js";
import { appState, beginView, receiveMeetingBrief, setActiveNavigation } from "./state.js";

const content = document.querySelector("#main-content");
const statusBanner = document.querySelector("#status-banner");
const connectionLabel = document.querySelector("#connection-label");
const drawer = document.querySelector("#evidence-drawer");
const drawerTitle = document.querySelector("#drawer-title");
const drawerContent = document.querySelector("#drawer-content");
let lastOverview = null;
let lastBrief = null;
let lastDialogTrigger = null;
let fileReferenceIndex = createFileReferenceIndex([]);
let fileIndexLoaded = false;
let searchRequestId = 0;
let searchResultDomId = 0;
let focusedAuditId = null;

async function ensureFileIndex() {
  if (fileIndexLoaded) return;
  try {
    const payload = await api.get("/api/files");
    fileReferenceIndex = createFileReferenceIndex(payload.data);
    fileIndexLoaded = true;
  } catch {
    fileReferenceIndex = createFileReferenceIndex([]);
  }
}

function appendLinkedText(node, value) {
  tokenizeFileReferences(valueOrUnknown(value), fileReferenceIndex).forEach((token) => {
    if (token.kind === "text") {
      node.append(document.createTextNode(token.text));
      return;
    }
    const button = element("button", "file-reference", token.text);
    button.type = "button";
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      if (token.paths.length === 1) openFileDetail(token.paths[0], button, token.line);
      else openFileChoices(token.paths, button, token.line);
    });
    node.append(button);
  });
  return node;
}

function linkedTextElement(tag, className, value) {
  return appendLinkedText(element(tag, className), value);
}

function showDrawer() {
  return showExclusiveModal(drawer);
}

function beginDrawer(trigger) {
  const wasOpen = drawer.open;
  if (!showDrawer()) return false;
  if (!wasOpen) lastDialogTrigger = trigger;
  return true;
}

function evidenceButton(label, evidence) {
  const button = element("button", "source-button", label);
  button.type = "button";
  button.addEventListener("click", () => openEvidence(label, evidence, button));
  return button;
}

function openEvidence(title, evidence, trigger) {
  if (!beginDrawer(trigger)) return false;
  drawerTitle.textContent = title;
  clear(drawerContent);
  const path = evidence?.path || "not recorded";
  drawerContent.append(element("p", "eyebrow", "Yetkili kaynak"));
  const reference = evidence?.line ? `${path}:${evidence.line}` : path;
  drawerContent.append(linkedTextElement("h3", "", path === "not recorded" ? "kaydedilmemiş" : reference));
  const copy = element("button", "primary-button", "Kaynak yolunu kopyala");
  copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(path); announce(`${path} kopyalandı`); }
    catch { announce("Yol kopyalanamadı.", true); }
  });
  drawerContent.append(copy);
  if (fileReferenceIndex.paths.has(path)) {
    const preview = element("button", "icon-button", "İçeriği görüntüle");
    preview.addEventListener("click", () => openFileDetail(path, preview, evidence?.line || null));
    drawerContent.append(preview);
  }
  if (path !== "not recorded" && path !== "unknown" && path !== "." && !path.endsWith("/")) {
    const open = element("button", "icon-button", "Editörde aç");
    open.addEventListener("click", async () => {
      try {
        const result = await api.post("/api/open-file", { path });
        announce(result.state === "opened" ? `${path} açıldı` : result.message || `${path} açılamadı`, result.state !== "opened");
      } catch (error) { announce(error.message || "Dosya açılamadı.", true); }
    });
    drawerContent.append(open);
  }
  showDrawer();
}

function renderOverview(overview) {
  lastOverview = overview;
  clear(content);
  const routeCard = element("section", "route-card");
  const routeHead = element("div", "route-card-head");
  routeHead.append(element("h2", "", "Güncel ilerleme"));
  routeHead.append(element("span", "", `Okundu ${new Date(overview.generated_at).toLocaleTimeString("tr-TR")}`));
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
  condition.append(element("p", "panel-label", "Geminin durumu"));
  const metrics = element("div", "condition-grid");
  [
    [overview.counts.test_definitions, "Test tanımları", { path: "tests/" }],
    [overview.counts.fixtures, "Golden fixture'lar", { path: "prototypes/" }],
    [overview.counts.tracked_files, "Takip edilen dosyalar", { path: "." }],
  ].forEach(([value, label, evidence]) => {
    const metric = element("div", "metric");
    metric.append(element("strong", "", valueOrUnknown(value)));
    metric.append(element("span", "", label));
    metric.append(evidenceButton("Kaynağı incele", evidence));
    metrics.append(metric);
  });
  condition.append(metrics); grid.append(condition);

  const next = element("section", "panel"); next.append(element("p", "panel-label", "Sıradaki emir"));
  const nextBody = element("div", "next-order");
  nextBody.append(linkedTextElement("h2", "", overview.next_work?.label || "Sıradaki emir kaydedilmemiş"));
  nextBody.append(linkedTextElement("p", "", overview.next_work?.summary || "Master plan başka bir paket belirtmiyor."));
  if (overview.next_work?.evidence) nextBody.append(evidenceButton("Yetkili kaynağı aç", overview.next_work.evidence));
  next.append(nextBody); grid.append(next);

  const journal = element("section", "panel"); journal.append(element("p", "panel-label", "Kaptan günlüğü"));
  const journalList = element("ul", "journal-list");
  overview.passage.slice(0, 7).forEach((item) => {
    const displayState = item.state === "complete" ? "tamamlandı" : item.state === "incomplete" ? "tamamlanmadı" : item.state;
    const row = element("li"); row.append(linkedTextElement("span", "", item.label)); row.append(element("span", `state-${item.state}`, displayState)); journalList.append(row);
  });
  journal.append(journalList); grid.append(journal);

  const evidence = element("section", "panel"); evidence.append(element("p", "panel-label", "Son kanıtlar"));
  const evidenceList = element("ul", "evidence-list");
  (overview.latest_evidence.length ? overview.latest_evidence : [{ label: "Kayıtlı kanıt yok", state: "bilinmiyor", source: { path: "unknown" } }]).forEach((item) => {
    const row = element("li"); row.append(linkedTextElement("span", "", item.label)); row.append(evidenceButton(item.state, item.source)); evidenceList.append(row);
  });
  evidence.append(evidenceList); grid.append(evidence); content.append(grid);

  const repo = overview.repository;
  connectionLabel.textContent = `${repo.branch} · ${repo.clean ? "temiz" : "çalışma değişiklikleri"}`;
  showWarnings(overview.warnings || []);
}

function setViewHeading(title, eyebrow = "Canlı repo") {
  document.querySelector("#view-title").textContent = title;
  document.querySelector("#view-eyebrow").textContent = eyebrow;
  document.title = `${title} · The Captain's Share`;
}

function focusViewHeading() {
  document.querySelector("#view-title").focus({ preventScroll: true });
}

function announceViewChange(title) {
  const region = document.querySelector("#view-announcer");
  region.textContent = `${title} görünümü açıldı`;
  window.setTimeout(() => { if (region.textContent === `${title} görünümü açıldı`) region.textContent = ""; }, 1200);
}

function showFreshness(brief) {
  const freshness = brief?.freshness || {};
  const warnings = Array.isArray(brief?.warnings) ? brief.warnings : [];
  if (!freshness.stale && freshness.state !== "partial" && !warnings.length) {
    statusBanner.hidden = true;
    return;
  }
  statusBanner.hidden = false;
  clear(statusBanner);
  const generated = freshness.generated_at
    ? new Date(freshness.generated_at).toLocaleTimeString("tr-TR")
    : "bilinmiyor";
  statusBanner.append(element("strong", "", "Kısmi / eski proje görünümü. "));
  statusBanner.append(document.createTextNode(`Son okuma: ${generated}. `));
  warnings.forEach((warning, index) => {
    if (index) statusBanner.append(document.createTextNode(" · "));
    appendLinkedText(statusBanner, `${warning.code}: ${warning.message}`);
  });
}

function renderCurrentBrief() {
  renderMeetingBrief(content, lastBrief, { navigate, openEvidence, openQuickEditor });
  showFreshness(lastBrief);
  connectionLabel.textContent = lastBrief.freshness?.stale ? "Kısmi proje görünümü" : "Canlı proje görünümü";
}

function renderPassage() {
  clear(content);
  const list = element("section", "record-list");
  (lastOverview?.passage || []).forEach((item, index) => {
    const card = element("article", "record-card");
    const number = element("span", "record-index", String(index + 1).padStart(2, "0"));
    const body = element("div"); body.append(linkedTextElement("p", "eyebrow", `${item.track} · ${item.state}`)); body.append(linkedTextElement("h2", "", item.label)); body.append(linkedTextElement("p", "record-summary", item.summary));
    card.append(number, body, evidenceButton("Kanıt", item.evidence)); list.append(card);
  });
  content.append(list);
}

function renderRisks() {
  clear(content);
  const risks = (lastOverview?.passage || []).filter((item) => item.state !== "complete");
  const warnings = lastOverview?.warnings || [];
  if (!risks.length && !warnings.length) { content.append(emptyState("Açıkça kaydedilmiş bir risk yok.")); return; }
  const list = element("section", "record-list");
  risks.forEach((item) => {
    const card = element("article", "record-card risk-card");
    card.append(element("span", "risk-signal", "!"));
    const body = element("div"); body.append(element("p", "eyebrow", "Tamamlanmamış iş paketi")); body.append(linkedTextElement("h2", "", item.label)); body.append(linkedTextElement("p", "record-summary", item.summary));
    card.append(body, evidenceButton("Yetkili kaynak", item.evidence)); list.append(card);
  });
  warnings.forEach((warning) => {
    const card = element("article", "record-card risk-card"); card.append(element("span", "risk-signal", "!"));
    const body = element("div"); body.append(element("p", "eyebrow", warning.code)); body.append(linkedTextElement("h2", "", warning.message)); card.append(body); list.append(card);
  });
  content.append(list);
}

function emptyState(message) {
  const state = element("section", "empty-state"); state.append(element("h2", "", "Kayıt bulunamadı")); state.append(element("p", "", message)); return state;
}

function textFilter(label, onInput) {
  const wrap = element("label", "filter-field"); wrap.append(element("span", "", label));
  const input = element("input"); input.type = "search"; input.value = new URLSearchParams(location.search).get("query") || ""; input.addEventListener("input", onInput); wrap.append(input); return { wrap, input };
}

function renderTable(records, columns, onOpen, emptyMessage = "Daha fazla kayıt görmek için etkin aramayı veya filtreyi temizle.", extraActions = null) {
  if (!records.length) return emptyState(emptyMessage);
  const wrap = element("div", "table-wrap"); const table = element("table", "data-table"); const head = element("thead"); const headRow = element("tr");
  columns.forEach((column) => { const cell = element("th", "", column.label); cell.scope = "col"; headRow.append(cell); });
  if (onOpen || extraActions) { const actionHead = element("th", "", "İşlem"); actionHead.scope = "col"; headRow.append(actionHead); }
  head.append(headRow); table.append(head); const body = element("tbody");
  records.forEach((record) => {
    const row = element("tr");
    columns.forEach((column) => { const cell = linkedTextElement("td", "", record[column.key]); cell.dataset.label = column.label; row.append(cell); });
    if (onOpen || extraActions) {
      const actionCell = element("td", "table-actions"); actionCell.dataset.label = "İşlem";
      if (onOpen) {
        const open = element("button", "table-record-button", "Kaydı incele"); open.type = "button";
        open.addEventListener("click", () => onOpen(record, open)); actionCell.append(open);
      }
      (extraActions?.(record) || []).forEach((action) => actionCell.append(action));
      row.append(actionCell);
    }
    body.append(row);
  });
  table.append(body); wrap.append(table); return wrap;
}

async function renderFiles() {
  clear(content); const toolbar = element("div", "view-toolbar");
  const search = textFilter("Yolları filtrele", async () => {
    updateUrl({ query: search.input.value }, false);
    const payload = await api.get(`/api/files?query=${encodeURIComponent(search.input.value)}`);
    results.replaceChildren(renderFileResults(payload.data));
  });
  toolbar.append(search.wrap); content.append(toolbar); const results = element("section"); content.append(results);
  const payload = await api.get(`/api/files?query=${encodeURIComponent(search.input.value)}`); results.append(renderFileResults(payload.data));
}

function renderFileResults(records) {
  return renderTable(records, [{ key: "path", label: "Yol" }, { key: "suffix", label: "Tür" }, { key: "size", label: "Bayt" }], (record, trigger) => openFileDetail(record.path, trigger));
}

function openFileChoices(paths, trigger, line = null) {
  if (!beginDrawer(trigger)) return false;
  drawerTitle.textContent = "Dosya seç";
  clear(drawerContent);
  drawerContent.append(element("p", "eyebrow", "Birden fazla eşleşme"));
  const list = element("div", "file-choice-list");
  paths.forEach((path) => {
    const button = element("button", "file-choice", path);
    button.type = "button";
    button.addEventListener("click", () => openFileDetail(path, button, line));
    list.append(button);
  });
  drawerContent.append(list);
  showDrawer();
}

function lineAwarePreview(text, requestedLine) {
  const preview = element("pre", "source-preview");
  if (requestedLine === null) {
    preview.textContent = text;
    return { preview, target: null };
  }
  let target = null;
  text.split("\n").forEach((line, index) => {
    const number = index + 1;
    const row = element("span", number === requestedLine ? "source-line source-line-target" : "source-line", line || " ");
    row.dataset.line = String(number);
    preview.append(row);
    if (number === requestedLine) target = row;
  });
  return { preview, target };
}

async function openFileDetail(path, trigger, line = null) {
  if (!beginDrawer(trigger)) return false;
  const payload = await api.get(`/api/file?path=${encodeURIComponent(path)}`);
  drawerTitle.textContent = path; clear(drawerContent);
  drawerContent.append(element("p", "eyebrow", payload.data.truncated ? "Önizleme kısaltıldı" : "Tam önizleme"));
  const { preview, target } = lineAwarePreview(payload.data.text, line);
  if (line !== null && !target) drawerContent.append(element("p", "status-banner", `İstenen ${line}. satır mevcut önizlemenin dışında.`));
  drawerContent.append(preview);
  const actions = element("div", "drawer-actions");
  const copy = element("button", "icon-button", "Yolu kopyala"); copy.addEventListener("click", () => copyPath(path));
  const open = element("button", "primary-button", "Editörde aç"); open.addEventListener("click", () => openEditor(path)); actions.append(copy, open); drawerContent.append(actions); showDrawer();
  if (target) window.requestAnimationFrame(() => target.scrollIntoView({ block: "center" }));
}

async function copyPath(path) { try { await navigator.clipboard.writeText(path); announce(`${path} kopyalandı`); } catch { announce("Yol kopyalanamadı.", true); } }
async function openEditor(path) { try { const result = await api.post("/api/open-file", { path }); announce(result.state === "opened" ? `${path} açıldı` : result.message, result.state !== "opened"); } catch (error) { announce(error.message, true); } }

async function renderRecords(kind) {
  clear(content); const payload = await api.get(`/api/records?kind=${encodeURIComponent(kind)}`); const records = payload.data;
  const keys = records.length ? Object.keys(records[0]).slice(0, 5) : [];
  content.append(renderTable(records, keys.map((key) => ({ key, label: key.replaceAll("_", " ") })), (record, trigger) => openRecord(record, trigger)));
  showWarnings(payload.warnings || []);
}

async function renderProjectRecords(kind) {
  clear(content);
  const snapshot = await api.get("/api/snapshot");
  const config = EXPERT_VIEW_CONFIG[kind];
  const sourceRecords = Array.isArray(snapshot.resources?.[config.resourceKind])
    ? snapshot.resources[config.resourceKind]
    : [];
  const records = config.select(sourceRecords);
  const header = element("section", "expert-view-head page-enter");
  const heading = element("div");
  heading.append(
    element("p", "eyebrow", "Yetkili kaynak"),
    element("h2", "", config.description),
    element("p", "expert-source", config.source),
  );
  const sourceButton = evidenceButton("Kaynağı incele", { path: config.source });
  const headActions = element("div", "expert-head-actions"); headActions.append(sourceButton);
  if (!["work", "decisions"].includes(kind)) {
    const explanation = element("p", "unsupported-edit", "Düzenleme bu sürümde kapalı; bu kayıtlar yalnızca yetkili kaynaktan okunur.");
    explanation.id = `unsupported-${kind}-editor`;
    headActions.append(explanation);
  }
  header.append(heading, headActions);
  const editorActions = kind === "work" ? (record) => {
      const allowed = { planned: ["in_progress", "blocked"], in_progress: ["blocked", "complete"], blocked: ["in_progress"], complete: [] }[record.status] || [];
      const edit = element("button", "table-record-button", allowed.length ? "Hızlı düzenle" : "Geçiş yok");
      edit.type = "button"; edit.dataset.editorKind = "work"; edit.dataset.editorId = record.work_id;
      if (!allowed.length) { edit.disabled = true; edit.setAttribute("aria-describedby", "unsupported-editor-explanation"); }
      else edit.addEventListener("click", () => openQuickEditor("work", record.work_id, edit).catch((error) => announce(error.message, true)));
      return [edit];
    } : kind === "decisions" ? (record) => {
      const successor = element("button", "table-record-button", "Ardıl karar oluştur"); successor.type = "button";
      successor.dataset.editorKind = "decisions"; successor.dataset.editorId = record.decision_id;
      successor.addEventListener("click", () => openFullEditor("decisions", record.decision_id, successor, content).catch((error) => announce(error.message, true)));
      return [successor];
    } : null;
  content.append(header, renderTable(records, config.columns, (record, trigger) => openRecord(record, trigger), config.emptyMessage, editorActions));
  showWarnings(snapshot.warnings || []);
}

const EXPERT_VIEW_CONFIG = {
  work: {
    resourceKind: "work",
    source: "docs/production/dependency-register.csv",
    description: "Teslimat, sahiplik ve geçiş durumu",
    emptyMessage: "Kayıtlı iş paketi yok.",
    columns: [
      { key: "work_id", label: "İş ID" }, { key: "deliverable", label: "Teslimat" },
      { key: "status", label: "Durum" }, { key: "owner", label: "Sahip" },
      { key: "milestone", label: "Kilometre taşı" }, { key: "reviewer", label: "İnceleyen" },
    ],
    select: (records) => records,
  },
  risks: {
    resourceKind: "risks",
    source: "docs/production/project-command-center.json",
    description: "Açık risklerin etkisi ve sahipliği",
    emptyMessage: "Kayıtlı açık risk yok.",
    columns: [
      { key: "risk_id", label: "Risk ID" }, { key: "title", label: "Risk" },
      { key: "severity", label: "Şiddet" }, { key: "status", label: "Durum" },
      { key: "owner", label: "Sahip" }, { key: "work_ids", label: "Etkilenen işler" },
    ],
    select: (records) => records,
  },
  actions: {
    resourceKind: "actions",
    source: "docs/production/project-command-center.json",
    description: "Atanmış aksiyonlar ve teslim tarihleri",
    emptyMessage: "Kayıtlı aksiyon yok.",
    columns: [
      { key: "action_id", label: "Aksiyon ID" }, { key: "title", label: "Aksiyon" },
      { key: "status", label: "Durum" }, { key: "owner", label: "Sahip" },
      { key: "due_date", label: "Termin" }, { key: "work_ids", label: "Bağlı işler" },
    ],
    select: (records) => records,
  },
  dependencies: {
    resourceKind: "work",
    source: "docs/production/dependency-register.csv",
    description: "İş paketleri arasındaki geçiş ve blokajlar",
    emptyMessage: "Bağımlılık veya blokaj kaydı yok.",
    columns: [
      { key: "work_id", label: "İş ID" }, { key: "deliverable", label: "Teslimat" },
      { key: "depends_on", label: "Bağımlı olduğu" }, { key: "blocks", label: "Blokladığı" },
      { key: "status", label: "Durum" }, { key: "owner", label: "Sahip" },
    ],
    select: (records) => records.filter((record) =>
      !["", "none", "bilinmiyor"].includes(String(record.depends_on || "").toLocaleLowerCase("tr-TR"))
      || !["", "none", "bilinmiyor"].includes(String(record.blocks || "").toLocaleLowerCase("tr-TR"))),
  },
  decisions: {
    resourceKind: "decisions",
    source: "docs/production/decision-log.csv",
    description: "Karar otoritesi ve kaynak izi",
    emptyMessage: "Kayıtlı karar yok.",
    columns: [
      { key: "decision_id", label: "Karar ID" }, { key: "title", label: "Başlık" },
      { key: "status", label: "Durum" }, { key: "rule_class", label: "Kural sınıfı" },
      { key: "owner", label: "Sahip" }, { key: "source_artifact", label: "Kaynak eser" },
    ],
    select: (records) => records,
  },
  scope: {
    resourceKind: "scope",
    source: "docs/production/scope-register.csv",
    description: "Ürün sınırları ve karar bağlantıları",
    emptyMessage: "Kayıtlı kapsam maddesi yok.",
    columns: [
      { key: "scope_id", label: "Kapsam ID" }, { key: "item", label: "Kapsam maddesi" },
      { key: "status", label: "Durum" }, { key: "release", label: "Sürüm" },
      { key: "decision_id", label: "Karar" }, { key: "owner", label: "Sahip" },
    ],
    select: (records) => records,
  },
  research: {
    resourceKind: "research",
    source: "docs/research/research-register.csv",
    description: "Araştırma bulguları ve ürün etkisi",
    emptyMessage: "Kayıtlı araştırma yok.",
    columns: [
      { key: "research_id", label: "Araştırma ID" }, { key: "question", label: "Soru" },
      { key: "status", label: "Durum" }, { key: "finding", label: "Bulgu" },
      { key: "decision_id", label: "Karar" }, { key: "owner", label: "Sahip" },
    ],
    select: (records) => records,
  },
};

async function renderProjectMapView() {
  clear(content);
  const graph = await api.get("/api/project-map");
  renderProjectMap(content, graph, {
    announce,
    openSource: (node, trigger) => openEvidence(node.label, { path: node.source }, trigger),
    openQuickEditor: (kind, resourceId, trigger) => openQuickEditor(kind, resourceId, trigger).catch((error) => announce(error.message, true)),
    openFullEditor: (kind, resourceId, trigger) => openFullEditor(kind, resourceId, trigger, content).catch((error) => announce(error.message, true)),
  });
  showFreshness(graph);
}

function auditSummary(record) {
  const resource = record.affected_resources?.[0];
  return `${resource?.kind || "kayıt"}:${resource?.resource_id || "bilinmiyor"} · ${record.state}`;
}

async function restoreAvailability(record, controls) {
  if (record.state !== "applied" || record.capability !== "work.transition" || record.restore_of) return;
  try {
    const command = await api.get(`/api/commands/${encodeURIComponent(record.command_id)}`);
    if (command.state !== "applied" || command.capability !== "work.transition" || command.restored_by) {
      controls.textContent = command.restored_by ? `Bu değişiklik ${command.restored_by} ile geri alındı.` : "Bu komut artık geri almaya uygun değil.";
      return;
    }
    const restore = element("button", "primary-button", "Değişikliği geri al"); restore.type = "button";
    restore.dataset.restoreCommand = record.command_id;
    restore.addEventListener("click", () => restoreCommand(record.command_id, restore).catch((error) => announce(error.message, true)));
    controls.replaceChildren(restore);
  } catch {
    controls.textContent = "Bu sunucu oturumunda geri alma verisi yok";
  }
}

async function renderAuditHistory() {
  clear(content);
  const records = await api.get("/api/audit");
  const visibleRecords = focusedAuditId ? records.filter((record) => record.audit_id === focusedAuditId) : records;
  if (!visibleRecords.length) { content.append(emptyState(focusedAuditId ? `${focusedAuditId} denetim kaydı bulunamadı.` : "Henüz kalıcı komut denetimi yok.")); return; }
  const timeline = element("section", "audit-timeline page-enter");
  visibleRecords.forEach((record) => {
    const card = element("article", `audit-card audit-${record.state}`);
    card.dataset.auditId = record.audit_id;
    card.tabIndex = -1;
    const head = element("div", "audit-card-head");
    const copy = element("div");
    copy.append(element("p", "editor-authority", `${record.capability} · ${record.audit_id}`), element("h2", "", auditSummary(record)), element("p", "audit-time", new Date(record.timestamp).toLocaleString("tr-TR")));
    head.append(copy, element("span", "audit-state", record.state)); card.append(head);
    const details = element("details", "audit-details"); details.append(element("summary", "", "Doğrulama ve kaynak ayrıntıları"));
    const files = element("p", "", `Dosyalar: ${(record.affected_files || []).join(", ") || "kaydedilmemiş"}`);
    const validations = element("p", "", `Doğrulamalar: ${(record.validation_results || []).join(" · ") || "kaydedilmemiş"}`);
    const changes = element("pre", "audit-changes"); changes.textContent = JSON.stringify(record.validated_payload?.changes || {}, null, 2);
    details.append(files, validations, changes); card.append(details);
    const controls = element("div", "audit-actions", record.capability === "work.transition" && record.state === "applied" ? "Geri alma uygunluğu denetleniyor…" : "Bu kayıt için geri alma sunulmuyor.");
    card.append(controls); timeline.append(card); restoreAvailability(record, controls);
  });
  content.append(timeline);
}

function openRecord(record, trigger) {
  if (!beginDrawer(trigger)) return false;
  drawerTitle.textContent = record.decision_id || record.work_id || record.risk_id || record.action_id || record.scope_id || record.research_id || "Kayıt"; clear(drawerContent);
  const dl = element("dl", "record-detail"); Object.entries(record).forEach(([key, value]) => { dl.append(element("dt", "", key.replaceAll("_", " "))); dl.append(linkedTextElement("dd", "", value)); }); drawerContent.append(dl); showDrawer();
}

async function renderFixtures() {
  clear(content); const payload = await api.get("/api/fixtures"); const grid = element("section", "fixture-grid");
  payload.data.forEach((fixture) => {
    const card = element("article", "fixture-card"); card.append(element("p", "eyebrow", fixture.domain)); card.append(element("h2", "", fixture.id)); card.append(linkedTextElement("p", "record-summary", fixture.purpose));
    const button = element("button", "source-button", "Fixture'ı incele"); button.addEventListener("click", () => { if (!beginDrawer(button)) return; drawerTitle.textContent = fixture.id; clear(drawerContent); drawerContent.append(element("pre", "source-preview", JSON.stringify(fixture.raw, null, 2))); drawerContent.append(evidenceButton("Kaynak yolu", { path: fixture.path })); showDrawer(); }); card.append(button); grid.append(card);
  }); content.append(grid); showWarnings(payload.warnings || []);
}

function actionPanel(action, title, description) {
  const panel = element("article", "action-card"); panel.append(element("p", "eyebrow", "İzin verilen yerel işlem")); panel.append(element("h2", "", title)); panel.append(element("p", "record-summary", description));
  const button = element("button", "primary-button", `${title} çalıştır`); const state = element("p", "action-state", "Bu oturumda çalıştırılmadı"); const log = element("pre", "action-log", ""); log.hidden = true;
  button.addEventListener("click", async () => {
    button.disabled = true; state.textContent = "Çalışıyor · 00:00"; log.hidden = false; log.textContent = "Başlatılıyor…";
    try {
      const started = await api.post("/api/actions", { action });
      const final = await api.pollAction(started.run_id, (record) => { state.textContent = `${record.state === "passed" ? "geçti" : record.state} · ${record.duration_seconds ?? "…"}s`; log.textContent = record.output || "Çıktı bekleniyor…"; if (record.output_truncated) state.textContent += " · çıktı kısaltıldı"; });
      announce(`${title}: ${final.state === "passed" ? "geçti" : final.state}`, final.state !== "passed");
    } catch (error) { state.textContent = error.code === "REQUEST_TIMED_OUT" ? "İstek zaman aşımına uğradı" : error.message; announce(state.textContent, true); }
    finally { button.disabled = false; }
  }); panel.append(button, state, log); return panel;
}

function renderTests() {
  clear(content); const grid = element("section", "action-grid");
  grid.append(actionPanel("tests", "test paketi", "Tüm Python unit testlerini bul ve çalıştır."));
  grid.append(actionPanel("week2-verifier", "Week 2 doğrulayıcısı", "Tüm ekonomi, grievance ve vote fixture'larını yeniden hesapla.")); content.append(grid);
}

async function renderGitHistory() {
  clear(content); const payload = await api.get("/api/git/log?limit=50");
  content.append(renderTable(payload.data, [{ key: "short_hash", label: "Commit" }, { key: "subject", label: "Açıklama" }, { key: "author", label: "Yazar" }, { key: "date", label: "Tarih" }], openRecord)); showWarnings(payload.warnings || []);
}

async function renderWorkingChanges() {
  clear(content); const [status, diff] = await Promise.all([api.get("/api/git/status"), api.get("/api/git/diff")]);
  const grid = element("section", "action-grid"); const statusPanel = element("article", "panel"); statusPanel.append(element("p", "panel-label", "Git durumu")); statusPanel.append(linkedTextElement("pre", "linked-pre", status.data.text || "Çalışma ağacı temiz"));
  const diffPanel = element("article", "panel"); diffPanel.append(element("p", "panel-label", "Stage edilmemiş fark")); diffPanel.append(linkedTextElement("pre", "linked-pre", diff.data.text || "Stage edilmemiş değişiklik yok")); grid.append(statusPanel, diffPanel); content.append(grid);
}

const VIEW_CONFIG = {
  overview: ["Toplantı özeti", renderCurrentBrief],
  work: ["İşler", () => renderProjectRecords("work")],
  risks: ["Açık riskler", () => renderProjectRecords("risks")],
  actions: ["Aksiyonlar", () => renderProjectRecords("actions")],
  dependencies: ["Bağımlılıklar", () => renderProjectRecords("dependencies")],
  decisions: ["Kararlar", () => renderProjectRecords("decisions")],
  scope: ["Kapsam", () => renderProjectRecords("scope")],
  research: ["Araştırma", () => renderProjectRecords("research")],
  files: ["Dosyalar ve içerikleri", renderFiles],
  "project-map": ["Proje haritası", renderProjectMapView],
  fixtures: ["Fixture gezgini", renderFixtures],
  jobs: ["İşler ve testler", renderTests],
  audit: ["Denetim geçmişi", renderAuditHistory],
  "git-history": ["Git geçmişi", renderGitHistory],
  "working-changes": ["Çalışma değişiklikleri", renderWorkingChanges],
};

function renderDeferredView(title, message) {
  clear(content);
  const state = element("section", "empty-state page-enter");
  state.append(element("h2", "", title), element("p", "", message));
  content.append(state);
}

function updateUrl(changes, push = true) {
  const params = new URLSearchParams(location.search); Object.entries(changes).forEach(([key, value]) => value ? params.set(key, value) : params.delete(key));
  const url = `${location.pathname}?${params.toString()}`; if (push) history.pushState({}, "", url); else history.replaceState({}, "", url);
}

async function navigate(view, push = true) {
  if (!guardEditorNavigation()) return;
  const resolvedView = VIEW_CONFIG[view] ? view : "overview";
  if (resolvedView !== "audit") focusedAuditId = null;
  const config = VIEW_CONFIG[resolvedView];
  beginView(resolvedView);
  setViewHeading(config[0]);
  setActiveNavigation(resolvedView);
  if (push) updateUrl({ view: resolvedView });
  const more = document.querySelector("#more-navigation");
  if (more.open) more.close();
  clear(content); content.append(element("section", "loading-state", "Güncel kaynaklar okunuyor…"));
  try {
    if (!lastBrief) lastBrief = receiveMeetingBrief(await api.get("/api/meeting-brief"));
    await ensureFileIndex();
    await config[1]();
    focusViewHeading();
    announceViewChange(config[0]);
  }
  catch (error) { renderError(error); }
}

async function openAuditRecord(auditId) {
  focusedAuditId = auditId;
  await navigate("audit");
  const card = content.querySelector(`[data-audit-id="${CSS.escape(auditId)}"]`);
  card?.focus({ preventScroll: true });
  const announcer = document.querySelector("#view-announcer");
  if (announcer) announcer.textContent = `Denetim ${auditId} açıldı.`;
}

const MATCH_KIND_LABELS = {
  stable_id: "Stable ID",
  path: "Kaynak yolu",
  heading: "Başlık",
  text: "Metin",
};

const MATCH_KIND_PRIORITY = { stable_id: 0, heading: 1, path: 2, text: 3 };

function rankSearchResults(records, query) {
  const needle = query.trim().toLocaleLowerCase("tr-TR");
  return [...records].sort((left, right) => {
    const leftExact = String(left.id || "").trim().toLocaleLowerCase("tr-TR") === needle ? 0 : 1;
    const rightExact = String(right.id || "").trim().toLocaleLowerCase("tr-TR") === needle ? 0 : 1;
    if (leftExact !== rightExact) return leftExact - rightExact;
    const byKind = (MATCH_KIND_PRIORITY[left.match_kind] ?? 9) - (MATCH_KIND_PRIORITY[right.match_kind] ?? 9);
    if (byKind) return byKind;
    const byId = String(left.id || "").localeCompare(String(right.id || ""), "tr");
    if (byId) return byId;
    const byType = String(left.type || "").localeCompare(String(right.type || ""), "tr");
    return byType || String(left.source || "").localeCompare(String(right.source || ""), "tr");
  });
}

function readableExcerpt(value) {
  const bounded = String(value || "Eşleşen kaynak kaydı").slice(0, 240);
  return bounded
    .replace(/[{}\[\]"]/g, " ")
    .replace(/\\[nrt]/g, " ")
    .replace(/\s*[:,]\s*/g, " · ")
    .replace(/(?:\s*·\s*)+/g, " · ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 180) || "Eşleşen kaynak kaydı";
}

const SEARCH_TARGET_VIEWS = {
  work: "work", decisions: "decisions", scope: "scope", research: "research",
  risks: "risks", actions: "actions", fixtures: "fixtures", file: "files",
  test: "project-map", evidence: "project-map", "project-links": "project-map",
  "meeting-notes": "overview", "master-plan": "overview",
};

async function openSearchResult(record) {
  document.querySelector("#global-search").close();
  const targetView = SEARCH_TARGET_VIEWS[record.type] || "overview";
  await navigate(targetView);
  if (record.type === "file") {
    await openFileDetail(record.source, document.querySelector("#search-button"));
    return;
  }
  openEvidence(record.label || record.id, { path: record.source }, document.querySelector("#search-button"));
}

function renderSearchResults(records, query = "") {
  const results = document.querySelector("#search-results");
  clear(results);
  results.removeAttribute("aria-busy");
  if (!Array.isArray(records) || !records.length) {
    results.append(element("p", "search-empty", "Bu aramayla eşleşen kayıt yok."));
    return;
  }
  rankSearchResults(records, query).forEach((record) => {
    const button = element("button", "search-result");
    button.type = "button";
    button.dataset.resultId = record.id;
    const domId = ++searchResultDomId;
    const labelId = `search-result-label-${domId}`;
    const kindId = `search-result-kind-${domId}`;
    const sourceId = `search-result-source-${domId}`;
    const excerptId = `search-result-excerpt-${domId}`;
    const heading = element("span", "search-result-head");
    const label = element("strong", "", record.label || record.id); label.id = labelId;
    const kind = element("span", "search-match-kind", MATCH_KIND_LABELS[record.match_kind] || record.match_kind); kind.id = kindId;
    const source = element("span", "search-result-source", `${record.type} · ${record.source}`); source.id = sourceId;
    const excerpt = element("span", "search-result-excerpt", readableExcerpt(record.excerpt)); excerpt.id = excerptId;
    heading.append(label, kind);
    button.setAttribute("aria-labelledby", `${labelId} ${kindId}`);
    button.setAttribute("aria-describedby", `${sourceId} ${excerptId}`);
    button.append(heading, source, excerpt);
    button.addEventListener("click", () => openSearchResult(record).catch((error) => announce(error.message || "Arama sonucu açılamadı.", true)));
    results.append(button);
  });
  if (records.length >= 100) results.append(element("p", "search-limit", "İlk 100 eşleşme gösteriliyor; sorguyu daralt."));
}

async function performSearch(query) {
  const requestId = ++searchRequestId;
  const results = document.querySelector("#search-results");
  clear(results);
  const normalized = query.trim();
  if (!normalized) { results.removeAttribute("aria-busy"); results.append(element("p", "", "Projede aramak için yaz.")); return; }
  results.setAttribute("aria-busy", "true");
  results.append(element("p", "search-pending", "Yetkili kayıtlar taranıyor…"));
  try {
    const records = await api.get(`/api/search?query=${encodeURIComponent(normalized)}`);
    if (requestId !== searchRequestId) return;
    renderSearchResults(records, normalized);
  } catch (error) {
    if (requestId !== searchRequestId) return;
    clear(results);
    results.removeAttribute("aria-busy");
    results.append(element("p", "", error.message));
  }
}

function restoreDialogFocus() { lastDialogTrigger?.focus(); }

function showWarnings(warnings) {
  if (!warnings.length) { statusBanner.hidden = true; return; }
  statusBanner.hidden = false;
  clear(statusBanner);
  warnings.forEach((warning, index) => {
    if (index) statusBanner.append(document.createTextNode(" · "));
    appendLinkedText(statusBanner, `${warning.code}: ${warning.message}`);
  });
}

function renderError(error) {
  clear(content);
  const section = element("section", "error-state");
  section.append(element("h2", "", "Harita okunamadı"));
  section.append(element("p", "", error instanceof ApiError ? `${error.code}: ${error.message}` : "Yerel denetim sunucusuna ulaşılamıyor."));
  const retry = element("button", "primary-button", "Tekrar dene"); retry.addEventListener("click", refreshOverview); section.append(retry); content.append(section);
  connectionLabel.textContent = "Harita duraklatıldı";
}

function showRefreshFailure(error) {
  statusBanner.hidden = false;
  clear(statusBanner);
  statusBanner.append(element("strong", "", "Yenileme tamamlanamadı. "));
  statusBanner.append(document.createTextNode("Son başarılı görünüm korunuyor. "));
  statusBanner.append(document.createTextNode(error instanceof ApiError ? `${error.code}: ${error.message}` : "Yerel sunucuya ulaşılamıyor."));
  connectionLabel.textContent = "Son başarılı görünüm";
}

async function refreshOverview() {
  document.querySelector("#refresh-button").disabled = true;
  try {
    lastBrief = receiveMeetingBrief(await api.get("/api/meeting-brief"));
    await navigate(appState.view, false);
  }
  catch (error) {
    if (lastBrief) showRefreshFailure(error);
    else renderError(error);
  }
  finally { document.querySelector("#refresh-button").disabled = false; }
}

function announce(message, isError = false) {
  const region = document.querySelector("#toast-region");
  const toast = element("div", isError ? "status-banner" : "panel", message); region.append(toast);
  window.setTimeout(() => toast.remove(), 3000);
}

document.querySelector("#refresh-button").addEventListener("click", refreshOverview);
document.querySelectorAll("[data-view]").forEach((button) => button.addEventListener("click", () => {
  if (button.dataset.view === "audit") focusedAuditId = null;
  navigate(button.dataset.view);
}));
document.querySelector("#more-navigation-button").addEventListener("click", (event) => {
  if (showExclusiveModal(document.querySelector("#more-navigation"))) lastDialogTrigger = event.currentTarget;
});
document.querySelectorAll("[data-close-dialog]").forEach((button) => button.addEventListener("click", () => {
  document.querySelector(`#${button.dataset.closeDialog}`).close();
}));
drawer.addEventListener("close", restoreDialogFocus);
document.querySelector("#search-button").addEventListener("click", (event) => {
  if (showExclusiveModal(document.querySelector("#global-search"))) {
    lastDialogTrigger = event.currentTarget;
    document.querySelector("#search-input").focus();
  }
});
document.querySelector("#global-search").addEventListener("close", restoreDialogFocus);
document.querySelector("#more-navigation").addEventListener("close", restoreDialogFocus);
document.querySelector("#search-input").addEventListener("input", (event) => performSearch(event.target.value));
window.addEventListener("popstate", () => {
  const requestedView = new URLSearchParams(location.search).get("view") || "overview";
  if (!guardEditorNavigation()) {
    updateUrl({ view: appState.view }, false);
    return;
  }
  navigate(requestedView, false);
});
window.addEventListener("keydown", (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    const trigger = document.activeElement;
    if (showExclusiveModal(document.querySelector("#global-search"))) {
      lastDialogTrigger = trigger;
      document.querySelector("#search-input").focus();
    }
  }
  if (event.key === "Escape") document.querySelectorAll("dialog[open]:not(#quick-editor):not(#diff-confirmation)").forEach((dialog) => dialog.close());
});

configureEditor({
  announce,
  openAudit: openAuditRecord,
  async onApplied() {
    lastBrief = receiveMeetingBrief(await api.get("/api/meeting-brief"));
    await navigate(appState.view, false);
  },
  async onEditorClosed() {
    await navigate(appState.view, false);
  },
});

navigate(new URLSearchParams(location.search).get("view") || "overview", false);
