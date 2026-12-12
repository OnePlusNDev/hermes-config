# demo-pm backup run — 2026-12-12

## Result
**Method B (standalone subtree, no clone)** — main commit **SECOND-TRY: one ref-PATCH 422
"Update is not a fast forward"** (a sibling advanced `main` during attempt 1's blob phase;
exactly ONE plain re-run spent, it re-uploaded the same 9 content-addressed blobs and landed
first-try).
Main commit: `b919c981254ff40c29b197696ab0c5cea0bcabaa`
URL: https://github.com/OnePlusNDev/hermes-config/commit/b919c981254ff40c29b197696ab0c5cea0bcabaa
Diff: **8 M, 1 A, 0 D** against parent `6b8b9154cb4c` (preflight base `18e5ccc2791b`).

## Pre-flight
- `gh auth status` -> active account **`OnePlusNTester`** (`push=false` on `OnePlusNDev/hermes-config`)
  with **`GITHUB_TOKEN` unset in the cron env** -> guarded runner switched to `OnePlusNDev`
  (`push=true`), **29th keyring flip in the record**. Same-shell re-verification:
  `GUARD: login=OnePlusNDev push=true script=gh-api-standalone-subtree-backup.py` — no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`,
  `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` -> **0** matches;
  `api_key:` with a non-empty value (single- or double-quoted) -> **0** matches; all **15**
  `api_key:` lines are `''`; the only `key_env` occurrence is the doc comment at line 695
  -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the
  diff (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no `auth.json` /
  `auth.lock` / `state.db*` in tree.

## Diff (8 M, 1 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/plaintext-key-scan-notes.md
M  demo-pm/skills/devops/hermes-profile-backup/scripts/run-backup-with-guard.sh
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
A  demo-pm/skills/devops/hermes-profile-backup/scripts/scan-token-patterns.py
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 18e5ccc2791b` (read-only, redirected
to `/tmp/chardiff_20261212.log`); per-file counts COMPUTED with
`scripts/count-diff-lines-per-file.py` (NOT eyeballed): `jobs.json` +10/-10, `MEMORY.md` +1/-1,
`USER.md` +1/-1, `ARCHIVE.md` +11/-0, `demo-pm-github-api/SKILL.md` +2/-0,
`plaintext-key-scan-notes.md` +28/-0, `run-backup-with-guard.sh` +8/-0,
`cleanup-run-endpoints-and-counts.md` +13/-0 (**+74/-12** across the 8 modified files; the `A`
file has no diff lines by definition).

- **4 routine runtime churn** (numbers re-read from the uploaded blobs at `b919c981254f`):
  task-polling `completed` 8210->**8258** (+48), config-backup 172->**173**, memory-cleanup
  172->**173**, `updated_at` 2026-12-12T20:02:22.932351+08:00; `last_status: ok` for all three
  (`last_run_at` task-polling 2026-12-12T20:02:22.931276, config-backup 2026-12-11T20:14:38.916877,
  memory-cleanup 2026-12-11T21:04:44.641266); `MEMORY.md` / `USER.md` header 2026-12-10 ->
  **2026-12-11**; `ARCHIVE.md` +11 = the 12-11 cleanup section (daemon `:9178` offline at first
  probe -> launcher poll1 `000` with the stale healthy body still on disk -> poll2 `200 healthy`
  ~20 s; consolidation `2854db14-…` `completed` **+503 ms**, `deduplicated=false`, 52 / 1,150 / 3
  unchanged, counter 137->**138**; primary **70,816 / 5,830** disambig **115,849 / 5,264** ->
  「无内容性过期事实」, the two 06-17 values judged 「并非独立的记忆条目」 and already annotated by
  the 12-03 record; 52/52 `state=valid`, `z.ai` / `GLM` / `api.z.ai` **0**, `86400` = **3**
  (id-identical marker set to 12-07..12-10, **fifth** consecutive day) -> no PATCH, no document
  change (8th consecutive phantom-target day); sessions **8,577 / 4,132 / 7,078** vs
  8,527 / 4,082 / 7,028 -> **+50 / +50 / +50**).
- **3 carry-over doc edits** since the 12-11 push: `demo-pm-github-api/SKILL.md` +2 (the 12-11
  22:30 and 12-12 17:31 triage rounds, both `pm_fetch.sh` + `pm_parse.py`, 5 open issues all on
  `OnePlusNBoss`, `VERDICT: SILENT` 四证一致);
  `plaintext-key-scan-notes.md` +28 (new section separating the task-mandated config.yaml scan
  from the per-commit upload-candidate scan, and the pitfall that `preflight-backup-scan.py`
  prints no token section when the diff is empty — use `scripts/scan-token-patterns.py` there);
  `cleanup-run-endpoints-and-counts.md` +13 (the 12-11 reflect row: eighth phantom-target day,
  「并非独立的记忆条目」 wording, +503 ms consolidation, sessions 8577|4132|7078).
- **1 carry-over script edit**: `run-backup-with-guard.sh` +8 (doc-comment block recording that the
  guard does NOT prevent a Step-7 422 and that the response is exactly one plain re-run) — which
  is precisely what happened again this run.
- **1 new file**: `scripts/scan-token-patterns.py` (written 2026-12-11 20:14, i.e. after the
  12-11 follow-up push, so it appears as today's `A`; scan-only helper, no credentials).

## Preflight
- Local files (after excludes): **319**; preflight remote HEAD `18e5ccc2791b`, 337 blobs
- Preflight diff: `Modified: 8, New: 1, Deleted: 0` — **no new exclude gaps** (the `A` is the
  documented legitimately-new skill script, not EXCLUDE drift); no `D` set, so no
  curator-archive verification needed this run.
- Token scan on upload candidates (equivalent pattern set to `scripts/preflight-backup-scan.py`:
  `ghp_` / `gho_` / `sk-` full, hex-encoded, base64-encoded): **CLEAN** — 0 hits in every file.

## Execution notes
- Attempt 1: preflight and Step 2 both `18e5ccc2791b` (337 blobs); 9 blobs uploaded, subtree
  `e82e25b2b108831a2c89da28b80af34c5d61ae71`, top tree `7446829df9939bc54d0be48885bcb317e049433b`,
  commit `639c09eca7ef` (parent `18e5ccc2791b`) -> Step 7 `422` (a sibling advanced `main`
  during the ~1 min blob phase; the guard line still read `login=OnePlusNDev push=true`).
- Attempt 2: identical Step 3 set, same content-addressed blobs, subtree
  `e82e25b2b108831a2c89da28b80af34c5d61ae71` (unchanged), top tree
  `6f4cc8282df2030588efdc411c30130a6dcd72d3`, commit `b919c981254f` (parent `6b8b9154cb4c`,
  the sibling commit), **ref PATCH first-try**.
- 1 of 1 plain re-run budget spent on the main commit; no other network flakiness.
  The follow-up's outcome is NOT asserted here (this note ships inside it) — gate on the closing
  preflight reading `Modified: 0, New: 0, Deleted: 0`.
- Disk healthy this run.

## Post-push remote verification
- Remote HEAD `b919c981254f`; total blobs **338**, `demo-pm` blobs = **319** (== local file count
  319); by top dir: demo-pm 319, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1
  -> siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) -> **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) -> **NONE**
- `scripts/post-push-verify.py` -> **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer `2026-12-11` ->
`2026-12-12` (same-length swap; SKILL.md at its 100 K cap). Pushed with the same
standalone-subtree script via `scripts/run-backup-with-guard.sh`. Bullet and row written by
`scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-12 --prev-date 2026-12-11 --expected-bytes <measured>`.
