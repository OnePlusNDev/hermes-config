# demo-pm backup run — 2026-12-01

## Result
**Method B (standalone subtree, no clone)** — main commit on the **second** attempt: the first
ref PATCH hit **HTTP 422 "Update is not a fast forward"** (remote HEAD advanced `7d3e5d2789d4` →
`49b67b7af980` between preflight and Step 7); one plain re-run (documented budget: exactly ONE)
uploaded **0** new blobs (idempotent) and landed clean.
Main commit: `52973bdede645abe5a3ab4c550a8b012ddac1bdb`
URL: https://github.com/OnePlusNDev/hermes-config/commit/52973bdede645abe5a3ab4c550a8b012ddac1bdb
Diff against pre-push HEAD `49b67b7af980`: **9 M, 1 A, 0 D**.

## Pre-flight
- `gh api user` → **`OnePlusNDev`** (`push=true`) on the FIRST probe — **no keyring flip**
  (record stays at 21; 11-29 logged the 21st). No `gh auth switch` needed, no blob 404.
- Repo `OnePlusNDev/hermes-config`, default branch `main`; owner matches the active account.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{10,}` → **0** matches;
  non-empty `api_key: '...'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is a comment (line 695) → **no plaintext key found, no replacement
  needed**; config.yaml not in the diff (blob unchanged).
- `.env` excluded, never uploaded; no `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (9 M, 1 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/templates/run-note-template.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/scripts/reflect_quality_check.py
A  demo-pm/skills/devops/hermes-profile-backup/scripts/verify-followup-docs.py
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 49b67b7af980` (read-only, ONCE,
redirected then sliced) — `MODIFIED 9 / ADDED 1 / DELETED 0`, matching preflight exactly.
Per-file: `jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +11,
`demo-pm-github-api/SKILL.md` +6, `run-note-template.md` +18, `diagnostics/SKILL.md` +2,
`cleanup-run-endpoints-and-counts.md` +2, `reflect_quality_check.py` +3, new
`verify-followup-docs.py` (whole file).

- **3 routine runtime churn + 1 archive row** (numbers re-read from the uploaded blobs) —
  task-polling `completed` 7683→**7731** (+48), config-backup 161→**162** (`last_run_at`
  2026-11-30T20:05:34.545880, `last_status: ok`), memory-cleanup 161→**162** (`last_run_at`
  2026-11-30T21:03:05.722567, `last_status: ok`), `updated_at`
  2026-12-01T20:02:26.098377; `MEMORY.md` / `USER.md` header 2026-11-29 → **2026-11-30**;
  `ARCHIVE.md` = the 11-30 21:0x cleanup (+11 lines) — op `f136e119-a8d3-4c62-a0b0-8a5fad89f3cc`
  **+250.1 ms**, `operations_by_status.completed` 119→**120**, 48 units / 1,228 links unchanged,
  daemon healthy on **poll 1** (~10 s, warm pg0 — fastest observed), primary **163,469 / 6,021**
  with the wording gate **39th consecutive** (new shape: the verdict table's first row reads
  「30 天以上过期事实 | **无**」 — negation *after* the keyword — plus a date-conditional premise
  and a 建议动作 list carrying destructive verbs 「**删除**每条事实对应的同义观察物」
  「人工裁定 GLM vs deepseek 并**删除落败方**」), disambig **157,638 / 5,306** → 「无内容性过期事实」
  via a 7-row category table, no crash / no 504, both passes first-try; sessions
  **8,028 / 3,582 / 6,528** vs 7,978 / 3,532 / 6,478 → **+50 on all three**, back to the modal shape.
- **5 carry-over doc edits** made since the 11-30 push: `demo-pm-github-api/SKILL.md` +6 (four
  12-01 triage rounds all `[SILENT]` + the new **core-quota-exhausted → GraphQL fallback** trap:
  `core.remaining=0` sends all four REST issue queries to `403 API rate limit exceeded`, but
  `search` has its own quota → don't wait out the ~1831 s reset, run
  `pm-triage-cron/scripts/pm_gql_fallback.py` (GraphQL = separate 5000-point pool) and remember
  GraphQL `issues` excludes PRs, so 4 vs REST's 5 is expected); `run-note-template.md` +18
  (documents the one-shot `verify-followup-docs.py` gate — four item checks + the two structural
  traps: practice row must follow another table row, `latest: <prev>` must be gone); `diagnostics/SKILL.md`
  +2 and `cleanup-run-endpoints-and-counts.md` +2 (the destructive-verb addition and the 11-30
  reflect row); `reflect_quality_check.py` +3 (`_KW` now also carries `删除 / 清理 / 移除`, because
  since 11-30 the primary can emit a numbered delete recommendation with no 「归档」 word at all).
- **1 new file**: `scripts/verify-followup-docs.py` — consolidates the four follow-up checks +
  the two structural gates into one `--date / --prev-date / --expected-bytes` call (read-only).

## Preflight
- Local files (after excludes): **312**; preflight remote HEAD `7d3e5d2789d4`, 330 blobs
- Preflight diff: `Modified: 9, New: 1, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**

## Execution notes
- **Ref-PATCH 422 race (first abort this record in a while):** preflight saw remote HEAD
  `7d3e5d2789d4`; by Step 7 the remote had advanced to `49b67b7af980` (a sibling/parallel writer
  landed a commit mid-run) → `FATAL ref update: gh: Update is not a fast forward (HTTP 422)`.
  Per the documented budget, exactly **ONE** plain re-run was spent; it diffed against the new
  HEAD, uploaded **0** blobs (content-addressed, so the 10 blobs from attempt 1 were reused),
  rebuilt subtree `3c3d8db84590` + top tree `c42be7cc124f`, and the ref PATCH succeeded.
- `mkdtemp` payload fix held; no network flakiness and no push-protection hits.
- Closing assertion: after this follow-up lands, the preflight must read
  `Modified: 0, New: 0, Deleted: 0`.

## Post-push remote verification
- Remote HEAD `52973bdede64`; `demo-pm` blobs = **312** (== local file count 312); siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) → **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) → **NONE**

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer
`2026-11-30` → `2026-12-01` (same-length swap; SKILL.md measured 100,877 B, at cap),
pushed with the same standalone-subtree script. Bullet and row written by
`scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-01 --prev-date 2026-11-30 --expected-bytes 100877`.
Pre-follow-up preflight read `Modified: 3, New: 1, Deleted: 0` (SKILL.md, dated-runs-index.md,
method-b-practice-notes.md + this note; no cron tick in between); the closing preflight read `0/0/0`.
