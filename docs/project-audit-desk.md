# Project audit desk

The project audit desk is a localhost-only, read-only view of the current
repository. It reads plans, scorecards, registers, fixtures, files, and Git
metadata directly from disk. It is development tooling and is not part of the
game runtime.

## Start and stop

From the repository root:

```bash
python3 tools/run_project_audit.py
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). Stop the server with
`Ctrl-C` in the terminal that started it.

If port 8765 is busy, choose another local port:

```bash
python3 tools/run_project_audit.py --port 8877
```

## What updates automatically

Opening or refreshing the chart rereads documentation, CSV registers, JSON
fixtures, the tracked file list, and read-only Git metadata. Refresh does not
run executable evidence. Every metric links to the source used to calculate it;
when a source does not record a value, the UI shows `unknown` rather than zero.

## Safe actions

The server accepts exactly two executable action names:

- `tests` runs Python unittest discovery under `tests/`.
- `week2-verifier` runs `tools/verify_m0_week2.py`.

It also opens a validated repository text file through the operating system and
copies paths in the browser. It has no arbitrary command, edit, delete, stage,
commit, push, merge, checkout, or reset action. Verification commands run one at
a time with a 60-second timeout and a 128 KiB output cap.

## Warnings and failures

- A malformed Markdown, CSV, or JSON source creates a scoped warning; unrelated
  views continue to load.
- A missing Git executable degrades Git views without blocking document and
  content views.
- A timed-out audit is stopped and retains its bounded partial output.
- A failed editor launcher reports the local failure and leaves the file
  unchanged.
- Text previews are limited to repository files with approved text extensions;
  binary, missing, traversal, and symlink-escape paths are rejected.
- If the browser loses the local server, restart the command and refresh the
  page. Existing values must be treated as stale until a successful read.

## Security boundary

The HTTP server binds to `127.0.0.1`, canonicalizes every requested path below
the repository root, uses direct process argument arrays without a shell, and
does not expose repository mutation operations. Do not proxy or publish this
local development tool.
