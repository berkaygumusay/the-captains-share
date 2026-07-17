export const appState = {
  view: "overview",
  brief: null,
  freshness: { state: "unknown", stale: false },
  warnings: [],
};

export const MOBILE_PRIMARY_VIEWS = new Set(["overview", "work", "risks", "files"]);

export function beginView(view) {
  appState.view = view || "overview";
  return appState.view;
}

export function receiveMeetingBrief(brief) {
  if (!brief || Array.isArray(brief) || typeof brief !== "object") {
    throw new TypeError("Meeting brief payload must be an object");
  }
  appState.brief = brief;
  appState.freshness = brief.freshness && typeof brief.freshness === "object"
    ? brief.freshness
    : { state: "unknown", stale: false };
  appState.warnings = Array.isArray(brief.warnings) ? brief.warnings : [];
  return brief;
}

export function setActiveNavigation(view) {
  // Keep one runtime aria-current="page" marker across desktop, mobile, and More navigation.
  document.querySelectorAll("[data-view]").forEach((button) => {
    const active = button.dataset.view === view;
    button.classList.toggle("is-active", active);
    if (active) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  });
  const moreButton = document.getElementById("more-navigation-button");
  if (moreButton) {
    const secondary = !MOBILE_PRIMARY_VIEWS.has(view);
    moreButton.classList.toggle("is-context-active", secondary);
    if (secondary) moreButton.setAttribute("aria-current", "page");
    else moreButton.removeAttribute("aria-current");
    moreButton.setAttribute("aria-label", secondary ? "Daha fazla, seçili bölüm burada" : "Daha fazla bölüm");
  }
}
