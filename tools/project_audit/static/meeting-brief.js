import { element, list, valueOrUnknown } from "./dom.js";

const STATUS_LABELS = {
  accepted: "kabul edildi",
  blocked: "bloke",
  complete: "tamamlandı",
  completed: "tamamlandı",
  done: "tamamlandı",
  incomplete: "açık",
  in_progress: "seyirde",
  not_run: "çalıştırılmadı",
  "passed/fresh": "geçti · güncel",
  "passed/stale": "geçti · eski kaynak",
  failed: "başarısız",
  running: "çalışıyor",
  pending: "bekliyor",
  unknown: "bilinmiyor",
};

function statusLabel(value) {
  const normalized = String(valueOrUnknown(value)).toLowerCase();
  return STATUS_LABELS[normalized] || valueOrUnknown(value);
}

export function localizeFocusLabel(value) {
  return value === "No active work" ? "Aktif iş yok" : valueOrUnknown(value);
}

function sectionHead(kicker, title, description) {
  const head = element("header", "brief-section-head");
  const copy = element("div");
  copy.append(element("p", "section-kicker", kicker), element("h2", "", title));
  if (description) copy.append(element("p", "section-description", description));
  head.append(copy);
  return head;
}

export function renderHealthStrip(health = {}) {
  const strip = element("section", "health-strip", "");
  strip.setAttribute("aria-label", "Proje sağlık özeti");
  const progress = health.progress || {};
  const decisions = health.decisions || {};
  const metrics = [
    [`${valueOrUnknown(progress.complete)} / ${valueOrUnknown(progress.total)}`, "Tamamlanan iş"],
    [`${valueOrUnknown(decisions.accepted)} / ${valueOrUnknown(decisions.total)}`, "Kabul edilen karar"],
    [valueOrUnknown(health.open_risks), "Açık risk"],
    [statusLabel(health.verification), "Son doğrulama"],
  ];
  metrics.forEach(([value, label]) => {
    const item = element("div", "health-metric");
    item.append(element("strong", "", value), element("span", "", label));
    strip.append(item);
  });
  return strip;
}

export function renderFocus(focus = {}, actions = {}) {
  const section = element("section", "brief-focus passage-anchor");
  section.dataset.passageStage = "focus";
  const hasFocus = focus.id !== null && focus.id !== undefined && String(focus.id).trim() !== "";
  if (!hasFocus) {
    section.append(sectionHead("01 · Bugünkü rota", "Toplantı odağı"));
    const empty = element("div", "focus-empty");
    empty.append(
      element("h3", "", "Aktif iş yok"),
      element("p", "", "Yetkili iş kaydı seçildiğinde toplantı odağı burada görünecek."),
    );
    section.append(empty);
    return section;
  }
  section.append(sectionHead("01 · Bugünkü rota", "Toplantı odağı", "Önce bu işin çıkış kararını netleştirin."));
  const identity = element("div", "focus-identity");
  identity.append(element("span", "domain-id", valueOrUnknown(focus.id)), element("h3", "", localizeFocusLabel(focus.label)));
  const facts = element("dl", "focus-facts");
  [["Sahip", focus.owner], ["Durum", statusLabel(focus.status)], ["Kapı", focus.gate], ["Sonraki adım", focus.next_step]].forEach(([term, value]) => {
    facts.append(element("dt", "", term), element("dd", "", valueOrUnknown(value)));
  });
  const controls = element("div", "brief-actions");
  const work = element("button", "primary-button", "İş kaydına git");
  work.type = "button";
  work.addEventListener("click", () => actions.navigate?.("work"));
  const edit = element("button", "quiet-button", "Hızlı düzenle");
  edit.type = "button";
  edit.dataset.editorKind = "work";
  edit.dataset.editorId = focus.id;
  edit.addEventListener("click", () => actions.openQuickEditor?.("work", focus.id, edit));
  controls.append(work, edit);
  section.append(identity, facts, controls);
  return section;
}

function attentionKind(kind) {
  return {
    blocker: "Bloke iş",
    overdue_action: "Gecikmiş aksiyon",
    pending_decision: "Karar gerekli",
    stale_verification: "Eski doğrulama",
    unassigned: "Sahipsiz iş",
  }[kind] || valueOrUnknown(kind);
}

export function renderAttention(attention, actions = {}) {
  const section = element("section", "brief-attention passage-anchor");
  section.dataset.passageStage = "attention";
  section.append(sectionHead("02 · Dikkat nöbeti", "Şimdi konuşulması gerekenler", "Yalnızca karar veya atama gerektiren sinyaller."));
  const items = list(attention);
  if (!items.length) {
    section.append(element("p", "brief-empty", "Toplantıyı durduran açık bir dikkat kaydı yok."));
    return section;
  }
  const queue = element("ol", "attention-queue");
  items.forEach((item) => {
    const row = element("li", `attention-item attention-${item.kind || "unknown"}`);
    const copy = element("div");
    copy.append(element("p", "attention-kind", attentionKind(item.kind)), element("h3", "", valueOrUnknown(item.label)));
    const meta = element("p", "attention-meta", `${valueOrUnknown(item.id)} · Sahip: ${valueOrUnknown(item.owner)}`);
    copy.append(meta);
    const button = element("button", "quiet-button", "Kayda git");
    button.type = "button";
    const target = item.kind === "pending_decision" ? "decisions" : item.kind === "overdue_action" ? "actions" : "work";
    button.addEventListener("click", () => actions.navigate?.(target));
    row.append(copy, button);
    queue.append(row);
  });
  section.append(queue);
  return section;
}

export function renderWorkflow(workflow = {}, actions = {}) {
  const section = element("section", "brief-workflow");
  section.append(sectionHead("Akış", "Aktif iş güvertesi", "Durumlara göre gruplanmış yetkili iş kayıtları."));
  const groups = element("div", "workflow-groups");
  const entries = Object.entries(workflow && typeof workflow === "object" ? workflow : {});
  if (!entries.length) groups.append(element("p", "brief-empty", "Aktif iş kaydı bulunamadı."));
  entries.forEach(([state, records]) => {
    const group = element("section", "workflow-group");
    const recordsList = list(records);
    group.append(element("p", "workflow-state", statusLabel(state)), element("strong", "workflow-count", recordsList.length));
    const names = element("ul");
    recordsList.slice(0, 4).forEach((record) => names.append(element("li", "", valueOrUnknown(record.work_id || record.label || record.title))));
    group.append(names);
    const button = element("button", "text-button", "Tüm işleri aç");
    button.type = "button";
    button.addEventListener("click", () => actions.navigate?.("work"));
    group.append(button);
    groups.append(group);
  });
  section.append(groups);
  return section;
}

export function renderPassage(passage, actions = {}) {
  const section = element("section", "brief-passage passage-anchor");
  section.dataset.passageStage = "route";
  section.append(sectionHead("03 · Geçiş hattı", "Passage Rail", "Odağı karar kanıtına ve sonraki geçide bağlayan rota."));
  const rail = element("ol", "passage-rail");
  const records = list(passage);
  const current = records.findIndex((item) => item.state !== "complete");
  records.forEach((item, index) => {
    const state = item.state === "complete" ? "is-complete" : index === current ? "is-current" : "is-ahead";
    const stop = element("li", `passage-stop ${state}`);
    stop.append(element("span", "passage-marker", item.state === "complete" ? "✓" : String(index + 1)));
    const button = element("button", "passage-label", valueOrUnknown(item.label));
    button.type = "button";
    button.addEventListener("click", () => actions.openEvidence?.(item.label, item.evidence, button));
    stop.append(button, element("span", "passage-state", statusLabel(item.state)));
    rail.append(stop);
  });
  if (!records.length) rail.append(element("li", "brief-empty", "Geçiş rotası kaydedilmemiş."));
  section.append(rail);
  return section;
}

export function renderRecentActivity(activity) {
  const section = element("section", "brief-recent");
  section.append(sectionHead("Seyir defteri", "Son hareketler", "Toplantıdan önce değişen commit ve kayıtlar."));
  const listNode = element("ul", "recent-list");
  const records = list(activity);
  records.slice(0, 8).forEach((item) => {
    const row = element("li");
    const label = item.subject || item.label || item.message || item.short_hash || item.hash;
    row.append(element("span", "recent-label", valueOrUnknown(label)));
    row.append(element("span", "recent-meta", item.date || item.author || item.short_hash || "Git"));
    listNode.append(row);
  });
  if (!records.length) listNode.append(element("li", "brief-empty", "Yakın tarihli hareket yok."));
  section.append(listNode);
  return section;
}

export function renderMeetingBrief(root, brief, actions = {}) {
  const page = element("section", "meeting-brief page-enter");
  page.append(
    renderHealthStrip(brief.health),
    renderFocus(brief.focus, actions),
    renderAttention(brief.attention, actions),
    renderWorkflow(brief.workflow, actions),
    renderPassage(brief.passage, actions),
    renderRecentActivity(brief.recent_activity),
  );
  root.replaceChildren(page);
}
