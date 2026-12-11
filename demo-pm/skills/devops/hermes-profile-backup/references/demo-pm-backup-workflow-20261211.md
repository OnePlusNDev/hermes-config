# demo-pm backup run — 2026-12-11

## Result
**Method B (standalone subtree, no clone)** — main commit **SECOND-TRY: one ref-PATCH 422
"Update is not a fast forward"** (remote advanced `9d6220be601f` -> `e25fcecd438d` mid-run;
exactly ONE plain re-run spent, it re-uploaded the same 7 content-addressed blobs and landed
first-try).
Main commit: `a7fa473a2cf5831a03c8c75909fc3ec6c03b82ac`
URL: https://github.com/OnePlusNDev/hermes-config/commit/a7fa473a2cf5831a03c8c75909fc3ec6c03b82ac
Diff: **7 M, 0 A, 0 D** against parent `e25fcecd438d`.

## Pre-flight
- `gh auth status` -> active account **`OnePlusNTester`** (`push=false` on `OnePlusNDev/hermes-config`)
  with **`GITHUB_TOKEN` unset in the cron env** (nothing to clear) -> `gh auth switch --user OnePlusNDev`
  -> `OnePlusNDev` (`push=true`), **28th keyring flip in the record** (12-10 logged the 27th and was a
  no-flip day). The guarded runner re-verified in the SAME shell call as the script:
  `GUARD: login=OnePlusNDev push=true script=gh-api-standalone-subtree-backup.py` — no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`,
  `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` -> **0** matches;
  `api_key:` with a non-empty value -> **0** matches; all **15** `api_key:` lines are `''`;
  the only `key_env` occurrence is the doc comment at line 695
  -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the
  diff (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no `auth.json` /
  `auth.lock` / `state.db*` in tree.

## Diff (7 M, 0 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/run-note-diff-characterization.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py e25fcecd438d` (read-only, redirected to
`/tmp/chardiff_20261211.log`); per-file counts COMPUTED with `scripts/count-diff-lines-per-file.py`
(NOT eyeballed): `jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +11/-0,
`demo-pm-github-api/SKILL.md` +1/-0, `run-note-diff-characterization.md` +26/-0,
`cleanup-run-endpoints-and-counts.md` +12/-0 (**+62/-12** across the 7 files in TOTAL).

- **4 routine runtime churn** (numbers re-read from the uploaded blobs at `a7fa473a2cf5`):
  task-polling `completed` 8162->**8210** (+48), config-backup 171->**172**, memory-cleanup
  171->**172**, `updated_at` 2026-12-11T20:02:42.779370+08:00; `last_status: ok` for all three
  (`last_run_at` task-polling 2026-12-11T20:02:42.778672, config-backup 2026-12-10T20:10:16,
  memory-cleanup 2026-12-10T21:04:45); `MEMORY.md` / `USER.md` header 2026-12-09 -> **2026-12-10**;
  `ARCHIVE.md` +11 = the 12-10 cleanup section: `:9178` offline at first probe, launcher
  **poll1 `000` with the previous healthy body still on disk (stale-body trap recurred) -> poll2
  `200 healthy` ~15-20 s** (warm pg0); consolidation op `6c59ba57-d73a-46d8-bf54-7bb31ccb6d97`
  `completed` **+1,019.6 ms**, `deduplicated=false`, 52 units / 1,150 links / 3 documents unchanged,
  counter 136->**137**; both reflects first-try, no crash / no 504: primary **71,014 / 4,501**
  「过期事实（>30 天）是，约 20+ 条」 gate `AFFIRMATIVE` -> disambig **268,970 / 10,461**
  「存在内容性过期事实，但只有 1 条半」, and it **splits the GLM item**: base/provider invalidated on
  12-03, while the key value itself is an unverified blank (12-03 carries no key prefix) ->
  「状态不明、待现网复核」 rather than expired; 52/52 `state=valid`, `z.ai` / `GLM` / `api.z.ai`
  **0**, `86400` = **3** (id-identical marker set to 12-07..12-09, **fourth** consecutive day)
  -> no PATCH, no document change (7th consecutive phantom-target day); sessions
  **8,527 / 4,082 / 7,028** vs 8,477 / 4,032 / 6,978 -> **+50 / +50 / +50**.
- **3 carry-over doc edits** since the 12-10 push: `demo-pm-github-api/SKILL.md` +1 (the
  12-11 11:00 triage round: textbook `pm_fetch.sh` + `pm_parse.py`, 四证一致 `[SILENT]`,
  5 open issues all on `OnePlusNBoss`); `run-note-diff-characterization.md` +26 (new section
  「a plain `EOF` usually deserves ONE re-run」 — distinguishing transport-down from a single
  `EOF` on one blob, plus two guards: a crashed log's `TOTAL: N files` must be cross-checked
  against the preflight `Modified: N`, and usability is judged from the log's last line);
  `cleanup-run-endpoints-and-counts.md` +12 (the 12-10 reflect row: seventh consecutive
  phantom target, the GLM key-value split, +1,019.6 ms consolidation, sessions 8527|4082|7028).

## Preflight
- Local files (after excludes): **317**; preflight remote HEAD `9d6220be601f`, 336 blobs;
  Step 2 re-read **`e25fcecd438d`**, 336 blobs (sibling advance, absorbed by the script)
- Preflight diff: `Modified: 7, New: 0, Deleted: 0` — **no new exclude gaps**; no `D` set, so no
  curator-archive verification needed this run.
- Token scan on the 7 upload candidates (equivalent pattern set to
  `scripts/preflight-backup-scan.py`: `ghp_` / `gho_` / `sk-` full, hex-encoded, base64-encoded):
  **CLEAN** — 0 hits in every file.

## Execution notes
- Attempt 1: preflight and Step 2 both `9d6220be601f` (336 blobs); 7 blobs uploaded, subtree
  `856b077aa8828e8728ee0b361046e8838a31f086`, top tree `069f7f3ad763038f9c8d1dbecbd20a8181bd6a8b`,
  commit `5852731c822a8e1904e1b08104c39453dd0198c6` -> Step 7 `422` (a sibling advanced `main`
  during the ~1 min blob phase).
- Attempt 2: Step 2 `e25fcecd438d`, identical Step 3 set, subtree
  `856b077aa8828e8728ee0b361046e8838a31f086` (content-identical, same blobs), top tree
  `3a18d58191b4b143a3c616c1be035dfa953d3c30`, commit `a7fa473a2cf5`, **ref PATCH first-try** —
  remote HEAD was still `e25fcecd438d` at Step 7.
- 1 of 1 plain re-run budget spent on the main commit; no other network flakiness.
  The follow-up's outcome is NOT asserted here (this note ships inside it) — gate on the closing
  preflight reading `Modified: 0, New: 0, Deleted: 0`.
- Disk healthy this run.

## Post-push remote verification
- Remote HEAD `a7fa473a2cf5`; total blobs **336**, `demo-pm` blobs = **317** (== local file count
  317); by top dir: demo-pm 317, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1
  -> siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) -> **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) -> **NONE**
- `scripts/post-push-verify.py` -> **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer `2026-12-10` ->
`2026-12-11` (same-length swap; SKILL.md at its 100 K cap). Pushed with the same
standalone-subtree script via `scripts/run-backup-with-guard.sh`. Bullet and row written by
`scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-11 --prev-date 2026-12-10 --expected-bytes <measured>`.
