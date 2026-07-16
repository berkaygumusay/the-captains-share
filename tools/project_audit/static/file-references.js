function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function pathOf(file) {
  return typeof file === "string" ? file : file?.path;
}

export function createFileReferenceIndex(files) {
  const paths = [...new Set(
    files.map(pathOf).filter((path) => typeof path === "string" && path.length),
  )].sort();
  const byBasename = new Map();
  paths.forEach((path) => {
    const basename = path.split("/").at(-1);
    const matches = byBasename.get(basename) || [];
    matches.push(path);
    byBasename.set(basename, matches);
  });
  const candidates = [...new Set([...paths, ...byBasename.keys()])].sort(
    (left, right) => right.length - left.length || left.localeCompare(right),
  );
  const pattern = candidates.length
    ? new RegExp(
        `(^|[^A-Za-z0-9_./-])(${candidates.map(escapeRegExp).join("|")})(?::([1-9][0-9]*))?(?=$|[^A-Za-z0-9_./-])`,
        "g",
      )
    : null;
  return { paths: new Set(paths), byBasename, pattern };
}

export function tokenizeFileReferences(value, index) {
  const text = value === null || value === undefined ? "" : String(value);
  if (!index?.pattern || !text) return [{ kind: "text", text }];
  const tokens = [];
  let cursor = 0;
  for (const match of text.matchAll(index.pattern)) {
    const prefix = match[1] || "";
    const start = match.index + prefix.length;
    if (start > cursor) tokens.push({ kind: "text", text: text.slice(cursor, start) });
    const candidate = match[2];
    const line = match[3] ? Number(match[3]) : null;
    const paths = index.paths.has(candidate)
      ? [candidate]
      : [...(index.byBasename.get(candidate) || [])];
    const referenceText = `${candidate}${line === null ? "" : `:${line}`}`;
    tokens.push({ kind: "reference", text: referenceText, candidate, paths, line });
    cursor = start + referenceText.length;
  }
  if (cursor < text.length) tokens.push({ kind: "text", text: text.slice(cursor) });
  return tokens.length ? tokens : [{ kind: "text", text }];
}
