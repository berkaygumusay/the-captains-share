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
