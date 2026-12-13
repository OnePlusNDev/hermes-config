# demo-pm backup run — 2026-12-13

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts** (no 422 race:
the sibling advance happened *between* preflight and Step 2, i.e. before the blob phase, so the
ref PATCH had nothing to lose against).
Main commit: `3799da12c7430965496e4759450851efd1c7f167` (parent `da79ec346f55`)
URL: https://github.com/OnePlusNDev/hermes-config/commit/3799da12c7430965496e4759450851efd1c7f167
Diff: **7 M, 1 A, 0 D** (against Step-2 HEAD `da79ec346f55`; preflight base `9d7585ef61f9`).

## Pre-flight
- Guarded runner reported **`GUARD: login=OnePlusNDev push=true script=gh-api-standalone-subtree-backup.py`**
  in the same shell call that ran the script — no switch needed, no blob 404 (second consecutive
  no-flip opener after the 12-12 flip).
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`,
  `tester-01`.
- **config.yaml plaintext scan (task-mandated, done BEFORE any upload):**
  `sk-[A-Za-z0-9_-]{8,}` -> **0** matches; `api_key:` lines -> **15**, all `''`
  (non-empty quoted or bare value -> **0**); only `key_env` occurrence is the doc comment at
  line 695 -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` is not in
  the diff (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no `auth.json` /
  `auth.lock` / `state.db*` in the tree.

## Diff (7 M, 1 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/hermes-profile-backup/references/run-note-diff-characterization.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hindsight-daemon-recovery/SKILL.md
A  demo-pm/skills/devops/hermes-profile-diagnostics/references/phantom-archive-target.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 9d7585ef61f9` (read-only, redirected
to `/tmp/chardiff_20261213.log`); per-file counts COMPUTED with
`scripts/count-diff-lines-per-file.py`: `jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1,
`ARCHIVE.md` +13/-1, `run-note-diff-characterization.md` +9/-0,
`hermes-profile-diagnostics/SKILL.md` +11/-2, `hindsight-daemon-recovery/SKILL.md` +1/-0
(**TOTAL 7 files, +46/-15** — equality holds: `TOTAL files == preflight Modified` = 7, and
`Modified + New` = 8 = paths listed; the `A` file has no hunks).

- **4 routine runtime churn** (numbers re-read from the uploaded blobs): task-polling `completed`
  8258 -> **8305** (+47), config-backup 173 -> **174**, memory-cleanup 173 -> **174**,
  `updated_at` 2026-12-13T20:00:30.470669+08:00; `last_status: ok` for all three (`last_run_at`
  task-polling 2026-12-13T19:31:18.928577, config-backup 2026-12-12T20:14:01.800581,
  memory-cleanup 2026-12-12T21:08:22.025506); `MEMORY.md` / `USER.md` header 2026-12-11 ->
  **2026-12-12**; `ARCHIVE.md` +13/-1 = the 12-12 cleanup section (daemon `:9178` offline on first
  probe -> launcher poll1–poll4 `000`, poll5 `200 {"status":"healthy"}` ~20–22 s; consolidation
  `0b9bfe8e-…` `completed` **+484.3 ms**, `deduplicated=false`, 52 / 1,150 / 3 unchanged, counter
  138 -> **139**; primary **123,002 / 7,887** -> disambig **274,434 / 10,798** 判为权威，**本轮应归档 0 条**
  (8th consecutive phantom-target day, now root-caused in the new reference doc); 52/52
  `state=valid`, `z.ai` / `GLM` / `api.z.ai` **0**, `86400` = **3**, `10014` = **2**, sorted-id
  SHA1[:12] = `acca75296155` (sixth id-identical day) -> no PATCH, no document change; sessions
  **8,627 / 4,182 / 7,128** vs 8,577 / 4,132 / 7,078 -> **+50 / +50 / +50**; also corrects the
  earlier mislabel — `auto_prune: true` belongs to the **checkpoints** section, not `snapshots`).
- **3 carry-over doc edits** since the 12-12 push: `run-note-diff-characterization.md` +9 (TOTAL
  counts only files WITH hunks — never `Modified + New`; identity to check is
  `TOTAL files == preflight Modified`); `hermes-profile-diagnostics/SKILL.md` +11/-2 (the
  checkpoints-section correction, the `acca75296155` id-digest check, and the pointer to the new
  phantom-archive-target reference); `hindsight-daemon-recovery/SKILL.md` +1 (poll `/health` into a
  UNIQUE filename — a fixed filename leaves yesterday's `healthy` body on disk after a `000`).
- **1 new file**: `references/phantom-archive-target.md` (root cause of the recurring 「0 archived」
  verdict on `demo-pm-memory` — the two stale sentences live in a mixed-bucket source document with
  no curate path; legitimately-new skill doc, NOT EXCLUDE drift).

## Preflight
- Local files (after excludes): **321**; preflight remote HEAD `9d7585ef61f9`, 339 blobs
- Preflight diff: `Modified: 7, New: 1, Deleted: 0` — **no new exclude gaps**; no `D` set, so no
  curator-archive verification needed this run.
- Token scan on upload candidates (same pattern set as `scripts/preflight-backup-scan.py`:
  `ghp_` / `gho_` / `sk-` full, hex-encoded, base64-encoded): **CLEAN — 0 hits**.

## Execution notes
- Preflight HEAD `9d7585ef61f9` (339 blobs) -> **Step 2 HEAD `da79ec346f55`** (339 blobs): a sibling
  committed between the two reads. Step 3 printed the identical `7 M / 1 A / 0 D` — the M set is
  content-identical, only the parent moved.
- 8 blobs uploaded, subtree `b911875f395e34f7dd496670434678a7fdb4b7b0`, top tree
  `ef587182fd959b9f0e0a226cd0d7cec626dfce71`, commit `3799da12c743`, **ref PATCH first-try**.
- **0 of 1 re-run budget spent** (the sibling advance was absorbed by Step 2's fresh HEAD read,
  not by a 422 re-run); no git/network flakiness; disk healthy this run.
- The follow-up's outcome is NOT asserted here (this note ships inside it) — gate on the closing
  preflight reading `Modified: 0, New: 0, Deleted: 0`.

## Post-push remote verification
- Remote HEAD `3799da12c743`; total blobs **340**, `demo-pm` blobs = **321** (== local file count
  321); by top dir: demo-pm 321, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1
  -> siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) -> **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) -> **NONE**
- `scripts/post-push-verify.py` -> **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer `2026-12-12` ->
`2026-12-13` (same-length swap; SKILL.md at its 100 K cap). Pushed with the same
standalone-subtree script via `scripts/run-backup-with-guard.sh`. Bullet and row written by
`scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-13 --prev-date 2026-12-12 --expected-bytes <measured>`.
