# Project command center

The command center is a localhost-only meeting and project-operations hub. It
reads plans, scorecards, governed registers, fixtures, files, Git metadata,
audit records, and verification provenance directly from the repository. It is
development tooling and is not part of the game runtime.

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

Opening or refreshing the hub rereads its registered sources. The Meeting Brief
shows focus, attention, progress, decisions, open risks, freshness, and one of
`passed/fresh`, `passed/stale`, `failed`, `running`, or `not_run` for
verification. Refresh never starts executable evidence. Every metric links to
its authority source; an unrecorded value is unknown, never an invented zero.

## Controlled changes and recovery

Supported edits use a two-phase prepare/apply flow. Prepare validates a bounded
payload and displays the exact semantic and file diff without mutation. Apply
rechecks the source revision, writes registered files atomically, and appends an
audit record. Conflicts preserve the draft. Eligible work transitions can be
restored from their audit record. Unsupported create, edit, archive, delete, or
restore capabilities remain visibly disabled; there is no generic filesystem
editor.

The audit journal is
`docs/production/project-command-audit.jsonl`. Do not hand-edit it while the
server is running. A malformed, replaced, symlinked, oversized, or concurrently
changed journal fails the command plane closed with a recovery-required error.
Stop the server, preserve the suspect file, repair or restore it from a trusted
copy, then restart. The server never silently resets an untrusted history.

## Persistent verification jobs

The server accepts exactly two declarative job IDs:

- `tests` runs Python unittest discovery under `tests/`.
- `week2-verifier` runs `tools/verify_m0_week2.py`.

The allowlist is fixed in code. Requests contain exactly `{}`; callers cannot
supply a command, arguments, shell text, working directory, or environment.
Jobs run from the repository root with a secret-free environment, closed stdin,
no shell, a 60-second timeout, a 128 KiB output tail, and one shared
`verification` concurrency slot. Output is live and bounded. Cancel and timeout
terminate the entire process group (TERM, one-second grace, then KILL if still
alive).

Each run records start/end time, return code, duration, start/end snapshot,
normalized source hashes, source-change state, freshness, and bounded output in
`docs/production/project-command-job-history.json`. Up to 200 records and 16 MiB
are retained. The history file and its atomic-write siblings are excluded from
job input hashes, so recording a run cannot make itself stale. Other source or
job-code changes do. The Jobs screen keeps polling across navigation without
overlapping requests and displays the last known successful run for current
sources.

If a later source-provenance scan is temporarily unavailable, a completed run
is still returned from persistent history with its bounded output, marked
`stale`, and accompanied by `JOB_PROVENANCE_UNAVAILABLE`. This is degraded
evidence, not a network retry or a fresh verification result.

On restart, a disk record left as `running` becomes terminal `interrupted`; a
stored PID is never signaled. Server shutdown cancels process groups that this
server instance actually started. If job history is malformed, oversized,
symlinked, replaced, or fails an atomic precondition, the job plane responds
`503 JOB_HISTORY_RECOVERY_REQUIRED` and does not auto-reset. Stop the server,
preserve the file for diagnosis, restore a trusted canonical JSON array, and
restart.

Only one live server may own a job-history directory. Ownership is held with an
OS lock for the server lifetime and is released during shutdown even when job
cleanup reports an error. A second server fails closed; it cannot reinterpret a
live run as interrupted or signal a stored PID. History reads and atomic
replacement use the held canonical parent directory descriptor. If any parent
path is renamed or replaced by a symlink, its device/inode identity no longer
matches and the job plane enters the same recovery-required state without
writing through the replacement path.

## Warnings and failures

- A malformed Markdown, CSV, or JSON source creates a scoped warning; unrelated
  views continue to load.
- A missing Git executable degrades Git views without blocking document and
  content views.
- A timed-out or canceled job retains its bounded partial output and provenance.
- A failed editor launcher reports the local failure and leaves the file
  unchanged.
- Text previews are limited to repository files with approved text extensions;
  binary, missing, traversal, and symlink-escape paths are rejected.
- If the browser loses the local server, restart the command and refresh the
  page. Existing values must be treated as stale until a successful read.

## Security boundary

The HTTP server binds to `127.0.0.1`, canonicalizes every requested path below
the repository root, and requires a matching Host, same origin, and short-lived
in-memory session capability for mutations and job requests. It uses direct
process argument arrays without a shell. There are no stage, commit, push,
merge, checkout, reset, arbitrary command, or arbitrary environment routes.
The legacy `/api/actions` execution route is disabled. Do not proxy or publish
this local development tool.
