import { api, ApiError } from "./api.js";
import { clear, element, openModalDialog, showExclusiveModal, valueOrUnknown } from "./dom.js";

const WORK_TRANSITIONS = {
  planned: ["in_progress", "blocked"],
  in_progress: ["blocked", "complete"],
  blocked: ["in_progress"],
  complete: [],
};

const RESOURCE_IDS = { work: "work_id", decisions: "decision_id" };
const IMPLEMENTED_CAPABILITIES = { work: "work.transition", decisions: "decision.append" };
const DECISION_FIELDS = [
  "status", "category", "title", "decision", "rule_class", "owner", "reviewer",
  "source_artifact", "approved_at", "changes_decision_id",
];

export const editorState = {
  mode: "closed",
  presentation: null,
  kind: null,
  resourceId: null,
  expectedRevision: null,
  original: null,
  draft: null,
  prepared: null,
  dirty: false,
  trigger: null,
  fullRoot: null,
  history: [],
  relationships: [],
  conflictCurrent: null,
  conflictRevision: null,
};

let callbacks = { announce() {}, onApplied() {} };
let suppressQuickCloseReset = false;
let controlsBound = false;
let fullCloseArmed = false;

const quickDialog = () => document.querySelector("#quick-editor");
const diffDialog = () => document.querySelector("#diff-confirmation");
const quickBody = () => document.querySelector("#quick-editor-body");
const editorStatus = () => document.querySelector("#editor-status");
const diffStatus = () => document.querySelector("#diff-status");

export function configureEditor(next = {}) {
  callbacks = { ...callbacks, ...next };
  bindEditorControls();
}

function idFor(record, kind) {
  return record?.[RESOURCE_IDS[kind]];
}

async function freshResource(kind, resourceId) {
  const snapshot = await api.get("/api/snapshot");
  const revision = snapshot.revisions.find((revision) => revision.kind === kind);
  const records = Array.isArray(snapshot.resources?.[kind]) ? snapshot.resources[kind] : [];
  const record = records.find((candidate) => idFor(candidate, kind) === resourceId);
  if (!revision?.sha256 || !record) throw new ApiError("RESOURCE_NOT_FOUND", "Yetkili güncel kayıt bulunamadı.", 404);
  return { snapshot, revision: revision.sha256, record };
}

function resetEditorState() {
  Object.assign(editorState, {
    mode: "closed", presentation: null, kind: null, resourceId: null,
    expectedRevision: null, original: null, draft: null, prepared: null,
    dirty: false, trigger: null, fullRoot: null, history: [], relationships: [],
    conflictCurrent: null, conflictRevision: null,
  });
}

export function restoreEditorFocus() {
  const fallback = editorState.kind && editorState.resourceId
    ? document.querySelector(`[data-editor-kind="${editorState.kind}"][data-editor-id="${editorState.resourceId}"]`)
    : null;
  const target = editorState.trigger?.isConnected ? editorState.trigger : fallback;
  target?.focus?.({ preventScroll: true });
}

export function guardEditorNavigation() {
  if (editorState.presentation !== "full" || !editorState.dirty) return true;
  fullCloseArmed = true;
  const status = document.querySelector("#full-editor-status");
  const close = document.querySelector("[data-close-full-editor]");
  if (status) status.textContent = "Kaydedilmemiş taslak korunuyor. Ayrılmak için ‘Taslağı bırak ve kapat’ düğmesini seç.";
  if (close) {
    close.textContent = "Taslağı bırak ve kapat";
    close.focus({ preventScroll: true });
  }
  return false;
}

function setStatus(message, error = false) {
  const node = editorStatus();
  if (!node) return;
  node.textContent = message;
  node.classList.toggle("is-error", error);
}

function labelField(name, label, control, hint = "") {
  const wrapper = element("label", "editor-field");
  wrapper.append(element("span", "editor-field-label", label), control);
  if (hint) wrapper.append(element("small", "editor-field-hint", hint));
  control.name = name;
  return wrapper;
}

function inputControl(value = "", type = "text") {
  const input = element("input");
  input.type = type;
  input.value = valueOrUnknown(value) === "bilinmiyor" ? "" : String(value ?? "");
  input.autocomplete = "off";
  input.maxLength = 512;
  return input;
}

function textareaControl(value = "") {
  const textarea = element("textarea");
  textarea.value = String(value ?? "");
  textarea.maxLength = 3000;
  textarea.rows = 5;
  return textarea;
}

function bindDirty(form, statusNode = editorStatus(), onDraftChange = null) {
  const markDirty = () => {
    editorState.dirty = true;
    fullCloseArmed = false;
    if (statusNode) statusNode.textContent = "Kaydedilmemiş taslak değişiklikleri var.";
  };
  form.addEventListener("input", () => {
    markDirty();
    onDraftChange?.();
  });
  form.addEventListener("change", () => {
    markDirty();
    onDraftChange?.();
  });
}

function renderWorkForm(record, draft = record) {
  const body = quickBody();
  clear(body);
  const identity = element("section", "editor-identity");
  identity.append(
    element("p", "editor-authority", "Yetki · work.transition"),
    element("h3", "", `${record.work_id} · ${record.deliverable}`),
    element("p", "editor-revision", `Güncel revizyon · ${editorState.expectedRevision}`),
  );
  body.append(identity);
  const transitions = WORK_TRANSITIONS[record.status] || [];
  if (!transitions.length) {
    const explanation = element("p", "unsupported-editor-callout", "Düzenleme bu sürümde kapalı: bu iş durumu için izin verilen bir sonraki geçiş yok.");
    explanation.id = "work-transition-unavailable";
    body.append(explanation);
    document.querySelector("[data-prepare-command]").disabled = true;
    setStatus("Bu kayıt yalnızca görüntülenebilir.");
    return;
  }
  document.querySelector("[data-prepare-command]").disabled = false;
  const formGrid = element("div", "editor-form-grid");
  const status = element("select");
  status.required = true;
  transitions.forEach((state) => {
    const option = element("option", "", state);
    option.value = state;
    option.selected = draft.status === state;
    status.append(option);
  });
  const owner = inputControl(draft.owner); owner.required = true;
  const reviewer = inputControl(draft.reviewer); reviewer.required = true;
  formGrid.append(
    labelField("status", "Sonraki durum", status, `${record.status} durumundan izin verilen geçiş`),
    labelField("owner", "Sahip", owner),
    labelField("reviewer", "İnceleyen", reviewer),
  );
  body.append(formGrid);
  bindDirty(document.querySelector("#quick-editor-form"));
}

export async function openQuickEditor(kind, resourceId, trigger) {
  if (kind !== "work") {
    callbacks.announce("Düzenleme bu sürümde kapalı.", true);
    return false;
  }
  const currentDialog = openModalDialog();
  if (currentDialog && currentDialog !== quickDialog()) {
    showExclusiveModal(quickDialog());
    return false;
  }
  const preserved = editorState.mode === "conflict-closed" && editorState.kind === kind && editorState.resourceId === resourceId
    ? structuredClone(editorState.draft) : null;
  const fresh = await freshResource(kind, resourceId);
  Object.assign(editorState, {
    mode: "editing", presentation: "quick", kind, resourceId,
    expectedRevision: fresh.revision, original: structuredClone(fresh.record),
    draft: preserved || structuredClone(fresh.record), prepared: null, dirty: Boolean(preserved),
    trigger: trigger || document.activeElement, fullRoot: null,
  });
  document.querySelector("#quick-editor-title").textContent = "İş geçişini düzenle";
  renderWorkForm(editorState.original, editorState.draft);
  setStatus("Güncel yetkili kayıt yüklendi. Değişiklik henüz hazırlanmadı.");
  if (!showExclusiveModal(quickDialog())) return false;
  quickDialog().querySelector("select, input")?.focus();
  return true;
}

function decisionDraft(predecessor) {
  const date = new Date().toISOString().slice(0, 10);
  const suffix = crypto.randomUUID().slice(0, 8).toUpperCase();
  return {
    decision_id: `${predecessor.decision_id}-REV-${date.replaceAll("-", "")}-${suffix}`,
    status: "accepted", category: predecessor.category || "product", title: "",
    decision: "", rule_class: predecessor.rule_class || "[P]", owner: predecessor.owner || "",
    reviewer: predecessor.reviewer || "", source_artifact: predecessor.source_artifact || "",
    approved_at: date, changes_decision_id: predecessor.decision_id,
  };
}

function renderDecisionForm(root, history = editorState.history, relationships = editorState.relationships) {
  const draft = editorState.draft;
  const page = element("section", "full-editor page-enter");
  const head = element("header", "full-editor-head");
  const copy = element("div");
  copy.append(element("p", "eyebrow", "decision.append · Yetkili ardıl kayıt"), element("h2", "", "Karar değişikliğini kaydet"), element("p", "", "Kabul edilmiş kararı yeniden yazmaz; predecessor bağlantılı benzersiz bir ardıl karar ekler."));
  const close = element("button", "quiet-button", "Editörü kapat"); close.type = "button"; close.dataset.closeFullEditor = "";
  head.append(copy, close); page.append(head);
  const rail = element("ol", "change-step-rail"); rail.setAttribute("aria-label", "Değişiklik adımları");
  ["1 Taslak", "2 Farkı incele", "3 Uygula"].forEach((label, index) => rail.append(element("li", `change-step ${index === 0 ? "is-current" : ""}`, label)));
  page.append(rail);
  const layout = element("div", "editor-layout");
  const form = element("form", "full-editor-form"); form.id = "full-editor-form";
  const fields = [
    ["decision_id", "Yeni benzersiz karar ID", inputControl(draft.decision_id)],
    ["status", "Durum", inputControl(draft.status)],
    ["category", "Kategori", inputControl(draft.category)],
    ["title", "Başlık", inputControl(draft.title)],
    ["decision", "Karar", textareaControl(draft.decision)],
    ["rule_class", "Kural sınıfı", inputControl(draft.rule_class)],
    ["owner", "Sahip", inputControl(draft.owner)],
    ["reviewer", "İnceleyen", inputControl(draft.reviewer)],
    ["source_artifact", "Kabul kanıtı / kaynak eser", inputControl(draft.source_artifact)],
    ["approved_at", "Kabul tarihi", inputControl(draft.approved_at, "date")],
  ];
  fields.forEach(([name, label, control]) => {
    control.required = true;
    if (name === "decision_id") control.pattern = "[A-Za-z0-9][A-Za-z0-9._-]{0,127}";
    form.append(labelField(name, label, control));
  });
  const predecessor = inputControl(draft.changes_decision_id); predecessor.readOnly = true;
  predecessor.required = true;
  form.append(labelField("changes_decision_id", "Değiştirdiği karar", predecessor, "Predecessor bağlantısı salt okunurdur."));
  const status = element("p", "editor-status", "On alan ve yeni karar kimliği hazırlanmayı bekliyor."); status.id = "full-editor-status"; status.setAttribute("aria-live", "polite");
  const prepare = element("button", "primary-button", "Farkı hazırla"); prepare.type = "button"; prepare.dataset.prepareCommand = "";
  form.append(status, prepare);
  const context = element("aside", "editor-context");
  context.append(
    element("p", "editor-authority", "Kayıt etkisi"),
    element("h3", "", "Kaynak ve ilişkiler"),
    element("p", "", `Yetkili kaynak: docs/production/decision-log.csv`),
    element("p", "", `Güncel revizyon: ${editorState.expectedRevision}`),
    element("p", "", "Etki: bir ardıl karar eklenir; mevcut kabul edilmiş satır korunur."),
    element("p", "", "Doğrulamalar: yetki, şema, revision ve final-state."),
  );
  const previewTitle = element("h3", "", "Canlı kaynak önizlemesi");
  const preview = element("pre", "editor-source-preview");
  const historyTitle = element("h3", "", "Değişiklik geçmişi");
  const historyList = element("ul", "editor-history");
  history.slice(0, 4).forEach((record) => historyList.append(element("li", "", `${record.audit_id} · ${record.state} · ${record.timestamp}`)));
  if (!history.length) historyList.append(element("li", "", "Bu predecessor için komut geçmişi yok."));
  const relationshipTitle = element("h3", "", "İlişkiler ve etki");
  const relationshipList = element("ul", "editor-history");
  relationships.slice(0, 8).forEach((item) => relationshipList.append(element("li", "", `${item.type} · ${item.otherLabel}`)));
  if (!relationships.length) relationshipList.append(element("li", "", "Kayıtlı doğrudan ilişki yok."));
  context.append(previewTitle, preview, relationshipTitle, relationshipList, historyTitle, historyList);
  layout.append(form, context); page.append(layout); root.replaceChildren(page);
  const updatePreview = () => {
    const values = Object.fromEntries(new FormData(form).entries());
    editorState.draft = { ...editorState.draft, ...values };
    preview.textContent = JSON.stringify(editorState.draft, null, 2);
  };
  bindDirty(form, status, updatePreview);
  updatePreview();
  prepare.addEventListener("click", () => prepareCommand());
  close.addEventListener("click", closeFullEditor);
}

export async function openFullEditor(kind, resourceId, trigger, root) {
  if (kind !== "decisions") {
    callbacks.announce("Düzenleme bu sürümde kapalı.", true);
    return false;
  }
  const preserved = editorState.mode === "conflict-closed" && editorState.kind === kind && editorState.resourceId === resourceId
    ? structuredClone(editorState.draft) : null;
  const [fresh, auditRecords, graph] = await Promise.all([
    freshResource(kind, resourceId),
    api.get("/api/audit").catch(() => []),
    api.get("/api/project-map").catch(() => ({ nodes: [], edges: [] })),
  ]);
  const history = auditRecords.filter((record) => record.validated_payload?.resource_id === resourceId);
  const nodeId = `decisions:${resourceId}`;
  const nodes = new Map((graph.nodes || []).map((node) => [node.id, node]));
  const relationships = (graph.edges || []).filter((edge) => edge.source === nodeId || edge.target === nodeId).map((edge) => {
    const otherId = edge.source === nodeId ? edge.target : edge.source;
    return { type: edge.type, otherId, otherLabel: nodes.get(otherId)?.label || otherId };
  });
  Object.assign(editorState, {
    mode: "editing", presentation: "full", kind, resourceId,
    expectedRevision: fresh.revision, original: structuredClone(fresh.record),
    draft: preserved || decisionDraft(fresh.record), prepared: null, dirty: Boolean(preserved),
    trigger: trigger || document.activeElement, fullRoot: root, history, relationships,
  });
  renderDecisionForm(root, history, relationships);
  root.querySelector("input")?.focus();
  return true;
}

function readDraft() {
  const form = editorState.presentation === "quick"
    ? document.querySelector("#quick-editor-form")
    : document.querySelector("#full-editor-form");
  if (!form) return editorState.draft;
  const values = Object.fromEntries(new FormData(form).entries());
  if (editorState.kind === "work") return { ...editorState.draft, status: values.status, owner: values.owner, reviewer: values.reviewer };
  return { ...editorState.draft, ...values };
}

function commandPayload() {
  let payload;
  if (editorState.kind === "work") {
    payload = {
      capability: IMPLEMENTED_CAPABILITIES.work, kind: "work", resource_id: editorState.resourceId,
      expected_revision: editorState.expectedRevision,
      changes: { status: editorState.draft.status, owner: editorState.draft.owner, reviewer: editorState.draft.reviewer },
    };
  } else {
    const changes = Object.fromEntries(DECISION_FIELDS.map((field) => [field, editorState.draft[field]]));
    payload = {
      capability: IMPLEMENTED_CAPABILITIES.decisions, kind: "decisions", resource_id: editorState.draft.decision_id,
      expected_revision: editorState.expectedRevision, changes,
    };
  }
  if (new TextEncoder().encode(JSON.stringify(payload)).byteLength > 3800) {
    throw new ApiError("COMMAND_PAYLOAD_TOO_LARGE", "Taslak komut sınırını aşıyor; metni kısalt.", 400);
  }
  return payload;
}

function closeQuickForDiff() {
  if (!quickDialog().open) return;
  suppressQuickCloseReset = true;
  quickDialog().close();
  suppressQuickCloseReset = false;
}

export async function prepareCommand(options = {}) {
  if (!options.preserveDraft) editorState.draft = readDraft();
  editorState.mode = "preparing";
  setStatus("Kesin fark hazırlanıyor…");
  const fullStatus = document.querySelector("#full-editor-status");
  if (fullStatus) fullStatus.textContent = "Kesin fark hazırlanıyor…";
  try {
    const form = editorState.presentation === "quick" ? document.querySelector("#quick-editor-form") : document.querySelector("#full-editor-form");
    if (form && !form.reportValidity()) {
      editorState.mode = "editing";
      throw new ApiError("EDITOR_FIELDS_REQUIRED", "Zorunlu alanları tamamla.", 400);
    }
    const prepared = await api.command("/api/commands/prepare", commandPayload());
    editorState.prepared = prepared;
    editorState.mode = "confirming";
    closeQuickForDiff();
    renderDiffConfirmation(prepared);
    return prepared;
  } catch (error) {
    if (error.code === "RESOURCE_REVISION_CONFLICT") {
      closeQuickForDiff();
      showExclusiveModal(diffDialog());
      await renderConflict(error, editorState.draft);
      return null;
    }
    editorState.mode = "editing";
    const message = commandErrorMessage(error);
    setStatus(message, true);
    if (fullStatus) fullStatus.textContent = message;
    return null;
  }
}

function stepRail(active = 1) {
  const rail = element("ol", "change-step-rail"); rail.setAttribute("aria-label", "Değişiklik adımları");
  ["1 Taslak", "2 Farkı incele", "3 Uygula"].forEach((label, index) => rail.append(element("li", `change-step ${index < active ? "is-complete" : index === active ? "is-current" : ""}`, label)));
  return rail;
}

function renderSemanticChanges(prepared) {
  const section = element("section", "semantic-changes"); section.append(element("h3", "", "Alan değişiklikleri"));
  const list = element("dl");
  Object.entries(prepared.changes || {}).forEach(([field, after]) => {
    const isAppend = prepared.capability === "decision.append";
    const before = isAppend ? "yeni kayıt" : editorState.original?.[field] ?? "yeni kayıt";
    if (!isAppend && before === after) return;
    list.append(element("dt", "", field.replaceAll("_", " ")), element("dd", "", `${valueOrUnknown(before)} → ${valueOrUnknown(after)}`));
  });
  section.append(list); return section;
}

export function renderDiffConfirmation(prepared, options = {}) {
  const content = document.querySelector("#diff-content"); clear(content);
  const summary = element("div", "diff-summary");
  summary.append(
    element("span", "diff-command-id", prepared.command_id),
    element("span", "", `${(prepared.affected_files || []).length} etkilenen dosya`),
    element("span", "", prepared.expires_at ? `Geçerlilik: ${new Date(prepared.expires_at).toLocaleTimeString("tr-TR")}` : "Kısa süreli komut"),
  );
  const files = element("section", "affected-files"); files.append(element("h3", "", "Etkilenen kaynaklar"));
  const fileList = element("ul"); (prepared.affected_files || []).forEach((path) => fileList.append(element("li", "", path))); files.append(fileList);
  const validators = element("p", "validation-line", "Doğrulamalar · yetki · şema · revision · final-state");
  const restorable = element("p", "restorable-line", prepared.capability === "work.transition" || prepared.restore_of ? "Uygulama sonrası bu sunucu oturumunda geri alınabilir." : "Bu değişiklik otomatik geri almaya uygun değil.");
  const warnings = element("ul", "diff-warnings"); (prepared.warnings || []).forEach((warning) => warnings.append(element("li", "", warning)));
  const diff = element("pre", "diff-paper"); diff.textContent = prepared.unified_diff || "Metinsel fark üretilmedi.";
  content.append(summary, renderSemanticChanges(prepared), files, validators, restorable, warnings, diff);
  const existingRail = diffDialog().querySelector(".change-step-rail"); existingRail?.replaceWith(stepRail(1));
  diffStatus().textContent = options.restore ? "Geri alma farkı hazır; kaynak henüz değiştirilmedi." : "Fark hazır; kaynak henüz değiştirilmedi.";
  document.querySelector("[data-edit-draft]").hidden = Boolean(options.restore);
  document.querySelector("[data-apply-command]").hidden = false;
  document.querySelector("[data-apply-command]").disabled = false;
  showExclusiveModal(diffDialog());
  document.querySelector("[data-apply-command]").focus();
}

function commandErrorMessage(error) {
  const messages = {
    RESOURCE_REVISION_CONFLICT: "Kaynak sen editörü açtıktan sonra değişti.",
    WORK_TRANSITION_INVALID: "Seçilen durum geçişine bu kayıttan izin verilmiyor.",
    WORK_ASSIGNMENT_REQUIRED: "Bu geçiş için sahip ve inceleyen zorunlu.",
    DECISION_ACCEPTANCE_EVIDENCE_REQUIRED: "Kabul edilmiş karar için sahip, inceleyen, kaynak ve tarih zorunlu.",
    RESOURCE_ID_DUPLICATED: "Yeni karar ID benzersiz olmalı.",
    REQUEST_TIMED_OUT: "Sunucu yanıtı belirsiz; komut durumu denetleniyor.",
  };
  return `${messages[error?.code] || error?.message || "Komut tamamlanamadı."}${error?.code ? ` · ${error.code}` : ""}`;
}

async function reconcileApply(error) {
  const commandId = editorState.prepared?.command_id;
  if (!commandId) throw error;
  try {
    const record = await api.get(`/api/commands/${encodeURIComponent(commandId)}`);
    if (["applied", "restored"].includes(record.state)) return renderApplied(record);
    if (record.state === "prepared") {
      editorState.mode = "confirming";
      diffStatus().textContent = "Sunucu komutu uygulamamış. Yeniden uygulamak için açıkça onayla.";
      document.querySelector("[data-apply-command]").disabled = false;
      return null;
    }
    renderCommandFailure(new ApiError(record.error_code || "COMMAND_STATE_INVALID", "Komut terminal durumda.", 409));
    return null;
  } catch (lookupError) {
    renderCommandFailure(lookupError);
    return null;
  }
}

export async function applyPreparedCommand() {
  if (!editorState.prepared) return null;
  editorState.mode = "applying";
  diffStatus().textContent = "Komut uygulanıyor; bu adımı tekrarlama…";
  document.querySelector("[data-apply-command]").disabled = true;
  try {
    const record = await api.command(`/api/commands/${encodeURIComponent(editorState.prepared.command_id)}/apply`, {});
    return renderApplied(record);
  } catch (error) {
    if (error.code === "RESOURCE_REVISION_CONFLICT") return await renderConflict(error, editorState.draft);
    if (error.code === "REQUEST_TIMED_OUT" || error.status === 0) return reconcileApply(error);
    renderCommandFailure(error);
    return null;
  }
}

function conflictFields(current, draft) {
  const preferred = editorState.kind === "work"
    ? ["status", "owner", "reviewer"]
    : ["decision_id", ...DECISION_FIELDS];
  return [...new Set(preferred)].filter((field) => field in (current || {}) || field in (draft || {}));
}

function conflictComparison(current, draft) {
  const section = element("section", "conflict-comparison");
  section.append(element("h4", "", "Güncel kayıt ve korunan taslak"));
  const headings = element("div", "conflict-comparison-head");
  headings.append(element("strong", "", "Alan"), element("strong", "", "Güncel kayıt"), element("strong", "", "Taslak"));
  section.append(headings);
  conflictFields(current, draft).forEach((field) => {
    const row = element("div", "conflict-field");
    row.dataset.conflictField = field;
    row.dataset.changed = String(String(current?.[field] ?? "") !== String(draft?.[field] ?? ""));
    row.append(
      element("strong", "", field.replaceAll("_", " ")),
      element("span", "", valueOrUnknown(current?.[field])),
      element("span", "", valueOrUnknown(draft?.[field])),
    );
    section.append(row);
  });
  return section;
}

function returnFromConflict(strategy) {
  const preserved = structuredClone(editorState.draft);
  const current = structuredClone(editorState.conflictCurrent || editorState.original);
  editorState.original = current;
  editorState.expectedRevision = editorState.conflictRevision || editorState.expectedRevision;
  editorState.draft = strategy === "current"
    ? (editorState.kind === "decisions" ? decisionDraft(current) : structuredClone(current))
    : preserved;
  editorState.prepared = null;
  editorState.mode = "editing";
  editorState.dirty = strategy !== "current";
  if (diffDialog().open) diffDialog().close();
  if (editorState.presentation === "quick") {
    renderWorkForm(editorState.original, editorState.draft);
    setStatus(strategy === "current" ? "Güncel kayıt yüklendi; yeni geçişi seç." : "Taslak güncel revizyona taşındı; düzenleyip farkı açıkça hazırla.");
    showExclusiveModal(quickDialog());
    quickDialog().querySelector("select, input")?.focus();
  } else if (editorState.presentation === "full" && editorState.fullRoot) {
    renderDecisionForm(editorState.fullRoot);
    const status = document.querySelector("#full-editor-status");
    if (status) status.textContent = strategy === "current" ? "Güncel kayıt yüklendi; yeni ardıl kararı düzenle." : "Taslak güncel revizyona taşındı; farkı açıkça hazırla.";
    editorState.fullRoot.querySelector("input")?.focus();
  }
}

function closeConflictKeepingDraft() {
  editorState.mode = "conflict-closed";
  if (diffDialog().open) diffDialog().close();
  restoreEditorFocus();
}

export async function renderConflict(error, draft = editorState.draft) {
  editorState.mode = "conflict";
  editorState.conflictCurrent = null;
  editorState.conflictRevision = null;
  const content = document.querySelector("#diff-content"); clear(content);
  const panel = element("section", "editor-conflict");
  const isRestore = editorState.presentation === "restore";
  panel.append(
    element("p", "editor-authority", "Revision çakışması"),
    element("h3", "", isRestore ? "Geri alma artık güvenli değil" : "Daha yeni kaynak bulundu"),
    element("p", "", isRestore ? "Uygulamadan sonra kaynak yeniden değişti. Bu ters fark yeniden hazırlanamaz; denetim geçmişinden güncel durumu incele." : "Taslağın korundu. Güncel kayıtla alan alan karşılaştırıp nasıl devam edeceğini seç."),
  );
  let current = editorState.original;
  if (!isRestore) {
    try {
      const fresh = await freshResource(editorState.kind, editorState.resourceId);
      current = fresh.record;
      editorState.conflictCurrent = structuredClone(fresh.record);
      editorState.conflictRevision = fresh.revision;
      panel.append(conflictComparison(current, draft));
    } catch (freshError) {
      panel.append(element("p", "editor-status is-error", `Güncel kayıt okunamadı · ${commandErrorMessage(freshError)}`));
    }
  }
  const draftView = element("pre", "conflict-draft"); draftView.textContent = JSON.stringify(draft, null, 2); panel.append(draftView);
  const actions = element("div", "editor-actions");
  const copy = element("button", "quiet-button", "Taslağı kopyala"); copy.type = "button"; copy.dataset.copyDraft = "";
  copy.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(JSON.stringify(draft, null, 2)); diffStatus().textContent = "Taslak panoya kopyalandı."; }
    catch { diffStatus().textContent = "Taslak kopyalanamadı; ekranda korunuyor."; }
  });
  actions.append(copy);
  if (!isRestore) {
    const load = element("button", "quiet-button", "Güncel kaydı yükle"); load.type = "button"; load.dataset.loadCurrent = "";
    load.disabled = !editorState.conflictCurrent;
    load.addEventListener("click", () => returnFromConflict("current"));
    const carry = element("button", "primary-button", "Taslağı güncel kayda taşı ve düzenle"); carry.type = "button"; carry.dataset.carryDraft = "";
    carry.disabled = !editorState.conflictCurrent;
    carry.addEventListener("click", () => returnFromConflict("draft"));
    const close = element("button", "quiet-button", "Kapat, taslağı koru"); close.type = "button"; close.dataset.closeConflict = "";
    close.addEventListener("click", closeConflictKeepingDraft);
    actions.prepend(load, carry);
    actions.append(close);
  }
  panel.append(actions); content.append(panel);
  diffStatus().textContent = commandErrorMessage(error);
  document.querySelector("[data-apply-command]").hidden = true;
  document.querySelector("[data-edit-draft]").hidden = !isRestore;
  return null;
}

export function renderCommandFailure(error) {
  editorState.mode = "failure";
  const content = document.querySelector("#diff-content"); clear(content);
  const panel = element("section", "editor-failure");
  panel.append(element("p", "editor-authority", "Komut uygulanmadı"), element("h3", "", "Taslak korunuyor"), element("p", "", commandErrorMessage(error)), element("p", "", "Kaynakta doğrulanmış bir değişiklik yok. Taslağa dönüp yeniden hazırlayabilirsin."));
  content.append(panel); diffStatus().textContent = "Uygulama başarısız; taslak korunuyor.";
  document.querySelector("[data-apply-command]").disabled = false;
}

async function renderApplied(record) {
  editorState.mode = record.state;
  editorState.dirty = false;
  fullCloseArmed = false;
  if (diffDialog().open) diffDialog().close();
  const region = document.querySelector("#command-result-region"); clear(region);
  const success = element("section", "editor-success");
  success.append(element("strong", "", record.state === "restored" ? "Değişiklik geri alındı." : "Değişiklik uygulandı."), element("span", "", `Denetim ${record.audit_id || "oluşturulamadı"} · ${record.command_id}`));
  if (record.audit_id) {
    const audit = element("button", "quiet-button", "Denetim kaydını aç");
    audit.type = "button";
    audit.dataset.openAudit = record.audit_id;
    audit.addEventListener("click", () => callbacks.openAudit?.(record.audit_id));
    success.append(audit);
  }
  region.append(success);
  callbacks.announce(record.state === "restored" ? "Geri alma uygulandı." : "Değişiklik uygulandı.");
  try { await callbacks.onApplied?.(record); }
  catch { callbacks.announce("Değişiklik uygulandı; görünüm yenilenemedi. Denetim kaydı korunuyor.", true); }
  restoreEditorFocus();
  return record;
}

export async function restoreCommand(commandId, trigger) {
  editorState.trigger = trigger || document.activeElement;
  editorState.mode = "preparing-restore";
  try {
    const prepared = await api.command(`/api/commands/${encodeURIComponent(commandId)}/restore`, {});
    Object.assign(editorState, {
      presentation: "restore", kind: prepared.kind, resourceId: prepared.resource_id,
      original: {}, draft: prepared.changes || {}, prepared, dirty: false, mode: "confirming",
    });
    renderDiffConfirmation(prepared, { restore: true });
    return prepared;
  } catch (error) {
    callbacks.announce(commandErrorMessage(error), true);
    throw error;
  }
}

async function editPreparedDraft() {
  if (editorState.prepared?.command_id) {
    try { await api.command(`/api/commands/${encodeURIComponent(editorState.prepared.command_id)}/cancel`, {}); }
    catch (error) { callbacks.announce(commandErrorMessage(error), true); }
  }
  if (diffDialog().open) diffDialog().close();
  if (editorState.presentation === "restore") {
    restoreEditorFocus();
    resetEditorState();
    return;
  }
  editorState.prepared = null; editorState.mode = "editing";
  if (editorState.presentation === "quick") {
    renderWorkForm(editorState.original, editorState.draft);
    showExclusiveModal(quickDialog());
  } else if (editorState.presentation === "full" && editorState.fullRoot) {
    renderDecisionForm(editorState.fullRoot);
    editorState.fullRoot.querySelector("input")?.focus();
  }
}

function discardQuickEditor() {
  editorState.dirty = false;
  quickDialog().close();
}

function requestQuickClose() {
  if (editorState.dirty) {
    setStatus("Kaydedilmemiş değişiklik var. Çıkmak için ‘Taslağı bırak’ı seç.", true);
    return;
  }
  quickDialog().close();
}

function closeFullEditor() {
  if (editorState.dirty && !fullCloseArmed) {
    fullCloseArmed = true;
    const status = document.querySelector("#full-editor-status");
    const close = document.querySelector("[data-close-full-editor]");
    if (status) status.textContent = "Kaydedilmemiş değişiklik var. Taslağı bırakmak için aynı düğmeyi yeniden seç.";
    if (close) close.textContent = "Taslağı bırak ve kapat";
    return;
  }
  editorState.dirty = false;
  fullCloseArmed = false;
  const focusSelector = `[data-editor-kind="${editorState.kind}"][data-editor-id="${editorState.resourceId}"]`;
  editorState.fullRoot?.replaceChildren(element("section", "empty-state", "Karar editörü kapatıldı."));
  const root = editorState.fullRoot;
  resetEditorState();
  Promise.resolve(callbacks.onEditorClosed?.(root)).then(() => {
    document.querySelector(focusSelector)?.focus({ preventScroll: true });
  });
}

window.addEventListener("beforeunload", (event) => {
  if (!editorState.dirty) return;
  event.preventDefault();
  event.returnValue = "";
});

function bindEditorControls() {
  if (controlsBound || !quickDialog() || !diffDialog()) return;
  controlsBound = true;
  quickDialog().addEventListener("cancel", (event) => {
    if (!editorState.dirty) return;
    event.preventDefault();
    setStatus("Kaydedilmemiş değişiklik var. Çıkmak için ‘Taslağı bırak’ı seç.", true);
  });
  quickDialog().addEventListener("close", () => {
    if (suppressQuickCloseReset || editorState.mode !== "editing") return;
    restoreEditorFocus();
    resetEditorState();
  });
  diffDialog().addEventListener("cancel", (event) => {
    event.preventDefault();
    diffStatus().textContent = "Hazırlanan fark uygulanmadı. Taslağa dön veya açıkça uygula.";
  });
  document.querySelector("[data-editor-close]").addEventListener("click", requestQuickClose);
  document.querySelector("[data-discard-editor]").addEventListener("click", discardQuickEditor);
  document.querySelector("#quick-editor [data-prepare-command]").addEventListener("click", () => prepareCommand());
  diffDialog().addEventListener("click", (event) => {
    if (event.target.closest("[data-apply-command]")) applyPreparedCommand();
    else if (event.target.closest("[data-close-diff]") && editorState.mode === "conflict") closeConflictKeepingDraft();
    else if (event.target.closest("[data-edit-draft], [data-close-diff]")) editPreparedDraft();
  });
}
