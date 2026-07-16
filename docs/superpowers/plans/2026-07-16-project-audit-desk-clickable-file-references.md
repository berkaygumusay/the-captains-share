# Project Audit Desk Clickable File References Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make every recognized repository file name or path in dashboard metadata open the existing safe content preview, including embedded references and optional line numbers.

**Architecture:** Add one pure ES module for file indexing and deterministic reference tokenization. Integrate it into the existing vanilla-JavaScript UI with DOM-created buttons, an ambiguity chooser, and line-aware previews; keep the server and security boundary unchanged.

**Tech Stack:** Browser-native ES modules, HTML/CSS DOM APIs, Python `unittest`, Node.js native ES-module runtime for pure-module tests

## Global Constraints

- Do not change `/api/files`, `/api/file`, server routing, repository path validation, or allowed preview extensions.
- Do not use `innerHTML`, dynamic code execution, browser storage, or a new package dependency.
- Link only references resolved from the `/api/files` response.
- Preserve source previews and executable audit output verbatim and noninteractive.
- Exact paths resolve directly; unique basenames resolve directly; ambiguous basenames open a chooser.
- Support one-based `:line` suffixes and keep surrounding punctuation outside the button.
- All interactive references use native buttons and remain keyboard accessible.
- If the file index cannot load, render ordinary text and keep the rest of the dashboard operational.

---

### Task 1: Build and test the pure file-reference resolver

**Files:**
- Create: `tools/project_audit/static/file-references.js`
- Create: `tests/project_audit/test_file_references.py`
- Modify: `tests/project_audit/test_static_contract.py`

**Interfaces:**
- Produces: `createFileReferenceIndex(files: Array<string | {path: string}>): FileReferenceIndex`
- Produces: `tokenizeFileReferences(value: unknown, index: FileReferenceIndex): Array<TextToken | ReferenceToken>`
- `TextToken`: `{kind: "text", text: string}`
- `ReferenceToken`: `{kind: "reference", text: string, candidate: string, paths: string[], line: number | null}`

- [ ] **Step 1: Write failing resolver tests**

Create `tests/project_audit/test_file_references.py`. Resolve Node from
`PROJECT_AUDIT_NODE` first, then `PATH`; skip only when no working Node exists.
Invoke the module with `node --input-type=module --eval` and assert:

```python
from __future__ import annotations

import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MODULE = (ROOT / "tools/project_audit/static/file-references.js").as_uri()


class FileReferenceModuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.node = os.environ.get("PROJECT_AUDIT_NODE") or shutil.which("node")
        if not cls.node:
            raise unittest.SkipTest("working Node.js is unavailable")
        probe = subprocess.run([cls.node, "--version"], capture_output=True, text=True)
        if probe.returncode != 0:
            raise unittest.SkipTest("working Node.js is unavailable")

    def tokenize(self, text: str) -> list[dict[str, object]]:
        script = f'''import {{ createFileReferenceIndex, tokenizeFileReferences }} from {json.dumps(MODULE)};
const index = createFileReferenceIndex([
  {{path: "README.md"}},
  {{path: ".gitignore"}},
  {{path: "docs/design/game-flow-spec.md"}},
  {{path: "docs/archive/shared.md"}},
  {{path: "notes/shared.md"}}
]);
console.log(JSON.stringify(tokenizeFileReferences({json.dumps(text)}, index)));
'''
        completed = subprocess.run(
            [self.node, "--input-type=module", "--eval", script],
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(completed.stdout)

    def test_exact_path_and_line_preserve_punctuation(self) -> None:
        tokens = self.tokenize("See (docs/design/game-flow-spec.md:646), now.")
        reference = next(token for token in tokens if token["kind"] == "reference")
        self.assertEqual(reference, {
            "kind": "reference",
            "text": "docs/design/game-flow-spec.md:646",
            "candidate": "docs/design/game-flow-spec.md",
            "paths": ["docs/design/game-flow-spec.md"],
            "line": 646,
        })
        self.assertEqual("".join(token["text"] for token in tokens), "See (docs/design/game-flow-spec.md:646), now.")

    def test_unique_and_ambiguous_basenames(self) -> None:
        unique = next(token for token in self.tokenize("README.md") if token["kind"] == "reference")
        ambiguous = next(token for token in self.tokenize("shared.md") if token["kind"] == "reference")
        self.assertEqual(unique["paths"], ["README.md"])
        self.assertEqual(ambiguous["paths"], ["docs/archive/shared.md", "notes/shared.md"])

    def test_extensionless_known_file_and_false_positive(self) -> None:
        tokens = self.tokenize("Open .gitignore but not missing.md or docs/.")
        references = [token for token in tokens if token["kind"] == "reference"]
        self.assertEqual([token["candidate"] for token in references], [".gitignore"])
```

- [ ] **Step 2: Run resolver tests and verify RED**

Run:

```bash
PROJECT_AUDIT_NODE=/Users/berkay/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node \
python3 -m unittest tests.project_audit.test_file_references -v
```

Expected: ERROR because `file-references.js` does not exist.

- [ ] **Step 3: Implement the pure resolver module**

Create `tools/project_audit/static/file-references.js` with:

```javascript
function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function pathOf(file) {
  return typeof file === "string" ? file : file?.path;
}

export function createFileReferenceIndex(files) {
  const paths = [...new Set(files.map(pathOf).filter((path) => typeof path === "string" && path.length))].sort();
  const byBasename = new Map();
  paths.forEach((path) => {
    const basename = path.split("/").at(-1);
    const matches = byBasename.get(basename) || [];
    matches.push(path);
    byBasename.set(basename, matches);
  });
  const candidates = [...new Set([...paths, ...byBasename.keys()])].sort((left, right) => right.length - left.length || left.localeCompare(right));
  const pattern = candidates.length
    ? new RegExp(`(^|[^A-Za-z0-9_./-])(${candidates.map(escapeRegExp).join("|")})(?::([1-9][0-9]*))?(?=$|[^A-Za-z0-9_./-])`, "g")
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
    const paths = index.paths.has(candidate) ? [candidate] : [...(index.byBasename.get(candidate) || [])];
    const referenceText = `${candidate}${line === null ? "" : `:${line}`}`;
    tokens.push({ kind: "reference", text: referenceText, candidate, paths, line });
    cursor = start + referenceText.length;
  }
  if (cursor < text.length) tokens.push({ kind: "text", text: text.slice(cursor) });
  return tokens.length ? tokens : [{ kind: "text", text }];
}
```

- [ ] **Step 4: Run resolver tests and verify GREEN**

Run the Step 2 command again.

Expected: 3 tests pass with no failures or errors.

- [ ] **Step 5: Extend the static safety contract**

Update `tests/project_audit/test_static_contract.py` to load the new module in
`setUp`, include it in the injection/storage forbidden scan, and assert its
pure exports:

```python
self.file_references = (STATIC / "file-references.js").read_text(encoding="utf-8")

def test_file_reference_module_contract_is_present(self) -> None:
    for marker in ("createFileReferenceIndex", "tokenizeFileReferences", "new RegExp", "matchAll"):
        self.assertIn(marker, self.file_references)
```

Change the combined safety string to:

```python
combined = self.api + self.app + self.file_references
```

- [ ] **Step 6: Commit the resolver**

```bash
git add tools/project_audit/static/file-references.js tests/project_audit/test_file_references.py tests/project_audit/test_static_contract.py
git commit -m "feat: resolve repository file references"
```

---

### Task 2: Link references across dashboard views and add line-aware preview

**Files:**
- Modify: `tools/project_audit/static/app.js`
- Modify: `tools/project_audit/static/styles.css`
- Modify: `tests/project_audit/test_static_contract.py`

**Interfaces:**
- Consumes: `createFileReferenceIndex` and `tokenizeFileReferences` from Task 1.
- Produces: `appendLinkedText(node, value)`, `linkedTextElement(tag, className, value)`, `openFileChoices(paths, trigger, line)`, and `openFileDetail(path, trigger, line = null)`.

- [ ] **Step 1: Write failing integration contract tests**

Extend `test_file_reference_module_contract_is_present` to:

```python
def test_file_reference_module_contract_is_present(self) -> None:
    for marker in ("createFileReferenceIndex", "tokenizeFileReferences", "new RegExp", "matchAll"):
        self.assertIn(marker, self.file_references)
    self.assertIn('from "./file-references.js"', self.app)
    for marker in (
        "appendLinkedText",
        "linkedTextElement",
        "openFileChoices",
        "source-line-target",
        'openFileDetail(record.path, button)',
    ):
        self.assertIn(marker, self.app + self.css)
```

Also assert global search no longer navigates to the Files view:

```python
self.assertNotIn('navigate("files")', self.app)
```

- [ ] **Step 2: Run focused static tests and verify RED**

Run:

```bash
python3 -m unittest tests.project_audit.test_static_contract -v
```

Expected: FAIL because the integration functions, styles, and direct search-preview call do not exist.

- [ ] **Step 3: Load the file index and add shared DOM renderers**

At the top of `app.js`, import Task 1 and initialize an empty index:

```javascript
import { createFileReferenceIndex, tokenizeFileReferences } from "./file-references.js";

let fileReferenceIndex = createFileReferenceIndex([]);
let fileIndexLoaded = false;
```

Add:

```javascript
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
  if (!drawer.open) drawer.showModal();
}

function rememberDialogTrigger(trigger) {
  if (!drawer.open) lastDialogTrigger = trigger;
}
```

Call `await ensureFileIndex()` inside `navigate` after loading `lastOverview`
and before invoking the view renderer. The catch inside `ensureFileIndex`
preserves the plain-text fallback.

- [ ] **Step 4: Add ambiguity chooser and line-aware file preview**

Add:

```javascript
function openFileChoices(paths, trigger, line) {
  rememberDialogTrigger(trigger);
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
    return { preview, target: null, lineCount: null };
  }
  let target = null;
  const lines = text.split("\n");
  lines.forEach((line, index) => {
    const number = index + 1;
    const row = element("span", number === requestedLine ? "source-line source-line-target" : "source-line", line || " ");
    row.dataset.line = String(number);
    preview.append(row);
    if (number === requestedLine) target = row;
  });
  return { preview, target, lineCount: lines.length };
}
```

Change `openFileDetail` to accept `line = null`, preserve the outer drawer
trigger through `rememberDialogTrigger`, render `lineAwarePreview`, show an
out-of-range note when necessary, call `showDrawer`, and then:

```javascript
if (target) window.requestAnimationFrame(() => target.scrollIntoView({ block: "center" }));
```

- [ ] **Step 5: Apply linked rendering to every metadata surface**

Use `linkedTextElement` instead of `element(..., text)` for dynamic overview
labels/summaries, passage and risk summaries, warning messages, table cells,
record detail values, and fixture purposes.

In `openEvidence`, render the evidence path with `appendLinkedText`; when it is
an exact previewable path, add an explicit `İçeriği görüntüle` button that calls
`openFileDetail(path, button, evidence?.line || null)`.

Change `renderTable` cell construction to:

```javascript
const cell = linkedTextElement("td", "", record[column.key]);
```

Change `openRecord` values to linked `<dd>` elements.

Render Git status and diff with a new `linked-pre` element passed through
`appendLinkedText`; do not use that renderer in `openFileDetail` or action logs.

Change global search result activation to:

```javascript
button.addEventListener("click", () => {
  document.querySelector("#global-search").close();
  openFileDetail(record.path, button);
});
```

- [ ] **Step 6: Add restrained interaction and line styles**

Append to `styles.css`:

```css
.file-reference { display: inline; min-height: 0; padding: 0; color: #d7b86f; border: 0; border-bottom: 1px dotted currentColor; border-radius: 0; background: transparent; font: inherit; text-align: inherit; }
.file-reference:hover { color: var(--parchment); border-bottom-style: solid; }
.file-choice-list { display: grid; gap: 8px; }
.file-choice { width: 100%; justify-content: flex-start; padding: 10px 12px; color: #b9c8c5; border: 1px solid var(--line); background: #0f2226; font: 11px var(--utility); text-align: left; }
.linked-pre { max-height: 55vh; overflow: auto; padding: 16px; color: #b8d1ca; border: 1px solid #354d4e; border-radius: 8px; background: #0d1e22; white-space: pre-wrap; overflow-wrap: anywhere; font: 11px/1.6 var(--utility); }
.source-line { display: block; min-height: 1.6em; padding-left: 4.5em; position: relative; }
.source-line::before { position: absolute; left: 0; width: 3.5em; color: #607a78; content: attr(data-line); text-align: right; }
.source-line-target { color: var(--parchment); background: rgba(215,168,78,.16); outline: 1px solid rgba(215,168,78,.45); }
```

Native button focus continues to use the existing `:focus-visible` rule.

- [ ] **Step 7: Run focused and complete automated verification**

Run:

```bash
PROJECT_AUDIT_NODE=/Users/berkay/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node \
python3 -m unittest tests.project_audit.test_file_references tests.project_audit.test_static_contract -v

PROJECT_AUDIT_NODE=/Users/berkay/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node \
python3 -m unittest discover -s tests -p 'test_*.py'

git diff --check
```

Expected: all focused tests and the complete suite pass; diff check exits `0`.

- [ ] **Step 8: Verify live browser interactions**

On `http://127.0.0.1:8765` verify:

1. An evidence path opens its file preview.
2. A decision/register field containing an embedded exact path opens preview.
3. Global search opens preview directly.
4. Git output renders recognized paths as buttons.
5. A `path:line` reference highlights and centers the requested line.
6. An ambiguous basename shows full-path candidates.
7. No console warning or error is produced.

- [ ] **Step 9: Commit the UI integration**

```bash
git add tools/project_audit/static/app.js tools/project_audit/static/styles.css tests/project_audit/test_static_contract.py
git commit -m "feat: preview file references across audit desk"
```
