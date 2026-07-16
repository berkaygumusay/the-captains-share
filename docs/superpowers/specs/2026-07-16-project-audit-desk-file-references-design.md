# Project Audit Desk File Reference Interaction Design

## Goal

Make every repository file name or path shown as dashboard metadata clickable
and open the existing safe file-content preview. Recognize embedded references
without changing authoritative source values or rendering arbitrary HTML.

## Scope

Link file references in:

- the file table and global search results;
- evidence and authority paths;
- overview, passage, decision, dependency, scope, and research metadata;
- fixture source paths;
- Git status and diff output.

Do not link text inside a file-content preview or executable audit output.
Those surfaces remain verbatim so source and command evidence are not altered.

## Reference recognition

Load the previewable repository file list once from `/api/files` and build:

- an exact relative-path index;
- a basename index containing every matching relative path.

Recognize references shaped as an exact relative path, a basename, or either
form followed by a one-based `:line` suffix. A candidate becomes interactive
only when it resolves against the loaded index.

- An exact path resolves directly.
- A basename with one match resolves directly.
- A basename with multiple matches opens a candidate chooser in the drawer.
- A missing, directory-only, binary, or otherwise non-previewable candidate
  remains ordinary text.
- Punctuation adjacent to a reference remains outside the interactive label.

## Interaction

Use a shared client-side renderer that appends text nodes and real `button`
elements. Do not use `innerHTML`. File-reference buttons support mouse, touch,
keyboard focus, and Enter/Space through native button behavior.

Resolved references call the existing `/api/file?path=...` endpoint and reuse
the file-detail drawer. A reference with `:line` renders the preview as numbered
lines, marks the requested line, and scrolls that line into view after the
drawer opens. An out-of-range positive line opens the file normally and shows
that the requested line is outside the available preview.

An ambiguous basename opens the same drawer with a list of full candidate
paths. Selecting one candidate opens that file preview and preserves any line
suffix.

Global search results open the matched file preview directly instead of first
navigating to the file table. Existing file-table row activation remains
supported.

## Architecture

Keep the change client-side. A focused `file-references.js` module owns the
file index, tokenization, and deterministic resolution. `app.js` owns DOM
rendering, ambiguity selection, API calls, and line-aware preview.
`styles.css` adds restrained inline file-reference and selected-line styles.
The server, path security rules, API envelopes, and repository parsers remain
unchanged.

File-index loading participates in initial dashboard loading. If `/api/files`
fails, normal dashboard views continue to render with plain, noninteractive
metadata and the existing scoped error handling; no guessed path becomes a
link.

## Verification

Static contract tests lock the no-`innerHTML` boundary and shared reference
renderer. Python tests invoke Node's native ES-module runtime against the pure
`file-references.js` exports to cover exact paths, unique basenames, ambiguous
basenames, `:line`, punctuation, and false positives without adding a package
or dependency. The complete Python suite and live localhost dashboard must pass.
Manual browser verification covers overview evidence, a record field, global
search, Git output, ambiguous selection, and highlighted line navigation.
