export const appState = {
  view: "overview",
  brief: null,
  freshness: { state: "unknown", stale: false },
  warnings: [],
};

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
}
