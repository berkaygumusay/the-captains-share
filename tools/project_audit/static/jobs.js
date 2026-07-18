import { clear, element, valueOrUnknown } from "./dom.js";

const TERMINAL_STATES = new Set(["passed", "failed", "canceled", "timed_out", "interrupted"]);
const STATE_LABELS = {
  running: "Çalışıyor",
  passed: "Geçti",
  failed: "Başarısız",
  canceled: "İptal edildi",
  timed_out: "Zaman aşımı",
  interrupted: "Sunucu yeniden başladı",
};

export function mergeJobSummary(state, summary) {
  state.specs = summary.specs || [];
  const serverRuns = summary.runs || [];
  const serverIds = new Set(serverRuns.map((run) => run.run_id));
  const localActive = state.runs.filter((run) => run.state === "running" && !serverIds.has(run.run_id));
  state.runs = [...serverRuns, ...localActive].sort((left, right) =>
    String(right.started_at || "").localeCompare(String(left.started_at || "")) ||
    String(right.run_id).localeCompare(String(left.run_id))
  );
  serverRuns.forEach((run) => {
    const detail = state.details.get(run.run_id);
    if (detail) state.details.set(run.run_id, { ...detail, ...run });
  });
  state.lastKnownGood = { ...(summary.last_known_good || {}) };
  return state;
}

export function createJobsController(client, timers = window) {
  const state = { specs: [], runs: [], lastKnownGood: {}, details: new Map(), errors: new Map() };
  const listeners = new Set();
  const polling = new Map();
  const emit = () => listeners.forEach((listener) => listener(state));
  const merge = (record) => {
    state.details.set(record.run_id, record);
    const index = state.runs.findIndex((item) => item.run_id === record.run_id);
    if (index < 0) state.runs.unshift(record);
    else state.runs[index] = { ...state.runs[index], ...record };
  };
  const delay = (milliseconds) => new Promise((resolve) => timers.setTimeout(resolve, milliseconds));

  async function poll(runId) {
    if (polling.has(runId)) return polling.get(runId);
    const task = (async () => {
      let failures = 0;
      while (true) {
        try {
          const record = await client.get(`/api/job-runs/${encodeURIComponent(runId)}`);
          merge(record); state.errors.delete(runId); failures = 0; emit();
          if (TERMINAL_STATES.has(record.state)) {
            if (record.state === "passed" && !record.stale && !record.source_changed_during_run) {
              state.lastKnownGood[record.job_id] = record; emit();
            }
            return record;
          }
          await delay(500);
        } catch (error) {
          state.errors.set(runId, error); emit();
          failures += 1;
          await delay(Math.min(4000, 500 * (2 ** Math.min(failures, 3))));
        }
      }
    })().finally(() => polling.delete(runId));
    polling.set(runId, task);
    return task;
  }

  return {
    state,
    subscribe(listener) { listeners.add(listener); listener(state); return () => listeners.delete(listener); },
    async load() {
      const summary = await client.get("/api/jobs");
      mergeJobSummary(state, summary);
      emit();
      await Promise.all(state.specs.map(async (spec) => {
        const latest = state.runs.find((run) => run.job_id === spec.job_id);
        if (!latest || latest.state === "running") return;
        try { merge(await client.get(`/api/job-runs/${encodeURIComponent(latest.run_id)}`)); }
        catch (error) { state.errors.set(latest.run_id, error); }
      }));
      emit();
      state.runs.filter((run) => run.state === "running").forEach((run) => poll(run.run_id));
      return state;
    },
    async start(jobId) {
      const record = await client.post(`/api/jobs/${encodeURIComponent(jobId)}/runs`, {});
      merge(record); emit(); poll(record.run_id); return record;
    },
    async cancel(runId) {
      const record = await client.post(`/api/job-runs/${encodeURIComponent(runId)}/cancel`, {});
      merge(record); emit(); return record;
    },
    poll,
  };
}

let singleton;
export function jobsController(client) {
  if (!singleton) singleton = createJobsController(client);
  return singleton;
}

function timestamp(value) {
  if (!value) return "—";
  const parsed = new Date(value);
  return Number.isNaN(parsed.valueOf()) ? "—" : parsed.toLocaleString("tr-TR");
}

function stateBadge(run) {
  const copy = run ? (STATE_LABELS[run.state] || run.state) : "Çalıştırılmadı";
  const badge = element("span", `job-state job-state-${run?.state || "not-run"}`, copy);
  if (run?.stale) badge.append(document.createTextNode(" · eski kaynak"));
  return badge;
}

function provenance(run) {
  const box = element("dl", "job-provenance");
  [
    ["Başlangıç", timestamp(run.started_at)],
    ["Bitiş", timestamp(run.finished_at)],
    ["Süre", run.duration_seconds == null ? "—" : `${run.duration_seconds.toFixed?.(2) ?? run.duration_seconds} sn`],
    ["Dönüş kodu", run.returncode == null ? "—" : run.returncode],
    ["Başlangıç kaynağı", run.snapshot_id || "—"],
    ["Bitiş kaynağı", run.finished_snapshot_id || "—"],
    ["Güncellik", run.stale ? "Eski" : "Güncel"],
    ["Koşu", run.run_id],
  ].forEach(([term, value]) => box.append(element("dt", "", term), element("dd", "", value)));
  return box;
}

export function renderJobs(root, controller, announce = () => {}) {
  let disposed = false;
  const draw = (state) => {
    if (disposed || !root.isConnected) return;
    clear(root);
    const intro = element("section", "jobs-intro page-enter");
    intro.append(
      element("p", "section-kicker", "Sınırlandırılmış yerel doğrulama"),
      element("h2", "", "Test ve doğrulama merkezi"),
      element("p", "", "Yalnızca önceden tanımlı, salt-okunur işler çalışır. Komut, argüman veya ortam değişkeni girilemez."),
    );
    root.append(intro);
    const grid = element("section", "job-grid page-enter");
    state.specs.forEach((spec) => {
      const runs = state.runs.filter((run) => run.job_id === spec.job_id);
      const latest = runs[0];
      const detail = latest && (state.details.get(latest.run_id) || latest);
      const card = element("article", "job-card");
      const header = element("header", "job-card-head");
      const heading = element("div");
      heading.append(element("p", "eyebrow", "İzin verilen iş"), element("h2", "", spec.title));
      header.append(heading, stateBadge(detail)); card.append(header);
      card.append(element("p", "job-description", spec.description || (spec.job_id === "tests" ? "Tüm Python unit testlerini çalıştırır." : "Week 2 doğrulama aracını çalıştırır.")));
      const contract = element("dl", "job-contract");
      contract.append(
        element("dt", "", "Komut"), element("dd", "", (spec.argv || []).join(" ")),
        element("dt", "", "Sınırlar"), element("dd", "", `${spec.timeout_seconds} sn · ${spec.output_limit} bayt çıktı · salt-okunur`),
      );
      card.append(contract);
      const actions = element("div", "job-actions");
      const start = element("button", "primary-button", detail?.state === "running" ? "Çalışıyor…" : "Yeni koşu başlat");
      start.type = "button"; start.disabled = detail?.state === "running";
      start.addEventListener("click", async () => {
        start.disabled = true;
        try { await controller.start(spec.job_id); announce(`${spec.title} başlatıldı.`); }
        catch (error) { start.disabled = false; announce(error.message || "İş başlatılamadı.", true); }
      });
      actions.append(start);
      if (detail?.state === "running") {
        const cancel = element("button", "job-cancel", "Koşuyu iptal et"); cancel.type = "button";
        cancel.addEventListener("click", async () => {
          cancel.disabled = true;
          try { await controller.cancel(detail.run_id); announce(`${spec.title} iptal edildi.`); }
          catch (error) { cancel.disabled = false; announce(error.message || "İş iptal edilemedi.", true); }
        });
        actions.append(cancel);
      }
      card.append(actions);
      const live = element("p", "job-live-state", detail ? `${STATE_LABELS[detail.state] || detail.state}${state.errors.has(detail.run_id) ? " · bağlantı yeniden deneniyor" : ""}` : "Henüz koşu yok");
      live.setAttribute("aria-live", "polite"); card.append(live);
      if (detail) {
        card.append(provenance(detail));
        const log = element("pre", "job-log", detail.output || "Çıktı bekleniyor…");
        log.setAttribute("role", "log"); log.setAttribute("aria-live", "off"); log.tabIndex = 0;
        card.append(log);
        if (detail.output_truncated) card.append(element("p", "job-note", "Çıktı güvenlik sınırına göre kısaltıldı; son bölüm gösteriliyor."));
        if (detail.source_changed_during_run) card.append(element("p", "job-note job-warning", "Kaynaklar koşu sırasında değişti; sonuç doğrulama kanıtı olarak güncel değil."));
      }
      const good = state.lastKnownGood[spec.job_id];
      const known = element("p", "job-known-good", good ? `Son bilinen iyi koşu: ${timestamp(good.finished_at)} · ${good.run_id}` : "Güncel kaynaklar için bilinen başarılı koşu yok.");
      card.append(known);
      if (runs.length > 1) {
        const history = element("details", "job-history"); history.append(element("summary", "", `Geçmiş (${runs.length})`));
        const list = element("ol"); runs.forEach((run) => { const item = element("li"); item.append(stateBadge(run), document.createTextNode(` ${timestamp(run.started_at)} · ${valueOrUnknown(run.duration_seconds)} sn`)); list.append(item); });
        history.append(list); card.append(history);
      }
      grid.append(card);
    });
    root.append(grid);
  };
  const unsubscribe = controller.subscribe(draw);
  controller.load().catch((error) => { announce(error.message || "İşler yüklenemedi.", true); });
  return () => { disposed = true; unsubscribe(); };
}
