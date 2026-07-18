export function element(tag, className = "", text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

export function clear(node) {
  node.replaceChildren();
}

export function valueOrUnknown(value) {
  return value === null || value === undefined || value === "" ? "bilinmiyor" : String(value);
}

export function list(value) {
  return Array.isArray(value) ? value : [];
}

export function openModalDialog() {
  return [...document.querySelectorAll("dialog[open]")][0] || null;
}

export function showExclusiveModal(dialog) {
  const current = openModalDialog();
  if (current && current !== dialog) {
    const focused = current.contains(document.activeElement)
      ? document.activeElement
      : current.querySelector("button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex='0']");
    focused?.focus?.({ preventScroll: true });
    return false;
  }
  if (!dialog.open) dialog.showModal();
  return true;
}
