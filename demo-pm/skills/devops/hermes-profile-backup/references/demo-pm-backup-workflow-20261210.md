# demo-pm backup run — 2026-12-10

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**:
remote HEAD was `e80ca11810c3` at Step 2 and is the commit's parent.
Main commit: `ec83cf106e7eb0e18ecaa78c1252fb596726cf89`
URL: https://github.com/OnePlusNDev/hermes-config/commit/ec83cf106e7eb0e18ecaa78c1252fb596726cf89
Diff: **8 M, 1 A, 0 D** against parent `e80ca11810c3` — the `A` is
`skills/devops/hermes-profile-backup/scripts/run-backup-with-guard.sh` (the guarded runner
added on 12-09, never pushed before this run).

## Pre-flight
- `gh auth status` -> active account **`OnePlusNDev`** (`push=true`) already at check time;
  `GITHUB_TOKEN` **not set** in the cron env (`echo ${GITHUB_TOKEN:+yes}` -> empty).
  The guard inside `scripts/run-backup-with-guard.sh` re-verified in the SAME shell call as the
  script: `GUARD: login=OnePlusNDev push=true script=gh-api-standalone-subtree-backup.py`.
  No switch was needed this run (first run since 11-15 where the opener read the owner).
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`,
  `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` -> **0** matches;
  `api_key:` with a non-empty value -> **0** matches; all **15** `api_key:` lines are `''`;
  the only `key_env` occurrence is the doc comment at line 695
  -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the
  diff (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`,
  `AGENT_NAME`, `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded;
  no `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (8 M, 1 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
A  demo-pm/skills/devops/hermes-profile-backup/scripts/run-backup-with-guard.sh
```
Characterized with `scripts/characterize-diff-vs-prev-head.py d100e5e32510` (read-only,
redirected to `/tmp/char_20261210_pm2.log` then sliced); per-file counts computed with
`scripts/count-diff-lines-per-file.py` (NOT eyeballed): `jobs.json` +10/-10, `MEMORY.md`
+1/-1, `USER.md` +1/-1, `ARCHIVE.md` +12/-0, `demo-pm-github-api/SKILL.md` +1/-0,
`hermes-profile-backup/SKILL.md` +2/-2, `skill-md-at-cap.md` +7/-4,
`cleanup-run-endpoints-and-counts.md` +21/-0 (`+55/-18` across the 8 files in TOTAL).
(The first characterize attempt died mid-file on a transient `gh api ... git/blobs/4919bce4`
`EOF` after 3 of 8 files; the single re-run completed. Read-only, so no budget impact.)

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `ec83cf106e7e`):
  task-polling `completed` 8114->**8162** (+48), config-backup 170->**171**,
  memory-cleanup 170->**171**, `updated_at` 2026-12-10T20:03:34.169460+08:00;
  `MEMORY.md` / `USER.md` header 2026-12-08 -> **2026-12-09**; `ARCHIVE.md` +12 = the 12-09
  21:0x cleanup section: daemon launcher **poll1 = `200 healthy` (~9 s)**, consolidation op
  `09573c59-d7b5-4564-ab27-747db01a1c28` `completed` **+264 ms**, `deduplicated=false`,
  52 units / 1,150 links / 3 documents, counter 135->136; both reflect passes first-try
  (primary **113,883 / 4,321**, gate `AFFIRMATIVE` -> disambig **71,372 / 4,387**, 「存在
  内容性失效事实，但仅 2 条」, 失效原因 = 被 12-03 实测记录覆盖而非创建时间早) again found
  **no new archivable object**: 52/52 `state=valid`, `z.ai`/`GLM`/`api.z.ai` **0**,
  `86400` = **3** (id-identical marker set to 12-07/12-08, third consecutive day);
  sessions **8,477 / 4,032 / 6,978** vs 8,427 / 3,982 / 6,928 -> **+50 / +50 / +50**.
- **4 carry-over doc edits** since the 12-09 push: `demo-pm-github-api/SKILL.md` +1 (the
  12-10 14:31 triage run-log entry: textbook `pm_fetch.sh` + `pm_parse.py`, 四证一致
  `[SILENT]`, 5 open issues all on `OnePlusNBoss`); `hermes-profile-backup/SKILL.md` +2/-2
  (line-10 blockquote compacted, plus a pointer to the new guarded runner);
  `skill-md-at-cap.md` +7/-4 (**17th** consecutive `skill_view` reflex, dump 110,225 ->
  **110,275 chars**; new note: the line-10 blockquote was shortened 390 -> 185 chars to buy
  headroom, watch whether the reflex count stops climbing); `cleanup-run-endpoints-and-counts.md`
  +21/-0 (12-09 = sixth consecutive phantom-target day; id-set cross-check is now the
  recommended route instead of a third grep re-derivation).

## Preflight
- Local files (after excludes): **316**; preflight remote HEAD `d100e5e32510`, 334 blobs
- Preflight diff: `Modified: 8, New: 1, Deleted: 0` — **no new exclude gaps**
  (`A` = the new guarded-runner script, a legitimate include)
- Token scan on upload candidates: **CLEAN - no full token patterns**
- No `D` set -> no curator-archive verification needed this run.
- A sibling advanced the remote between preflight (`d100e5e32510`) and Step 2
  (`e80ca11810c3`); Step 3 printed the identical `8 M / 1 A / 0 D`, and the commit was
  built on `e80ca11810c3` (the script re-reads HEAD at Step 2, so the advance was absorbed).

## Execution notes
- 9 blobs uploaded (SHAs `559ddc722551`, `231032f5a4c3`, `5e497a3c9b45`, `5783a4ce9a7c`,
  `cd296a74b6e3`, `e80cacfd6f7c`, `8041d8a31728`, `adcc1088b965`, `3cb097bae753`),
  subtree `999b32464faee5868ea2167ddff332d51234e650`, top tree
  `9d5c2677841f1b1edba9540cf51bbad2b0bfc0a6`, commit `ec83cf106e7e`, **ref PATCH
  first-try** — remote HEAD was still `e80ca11810c3` at Step 7, no 422 race.
- No network flakiness through the main commit (one read-only characterize retry only);
  the `mkdtemp` payload fix held; 0 of 1 plain re-run budget spent. The follow-up's outcome
  is NOT asserted here (this note ships inside it) — gate on the closing preflight reading
  `Modified: 0, New: 0, Deleted: 0`.
- Disk healthy this run (1.4 TiB free).

## Post-push remote verification
- Remote HEAD `ec83cf106e7e`; total blobs **335**, `demo-pm` blobs = **316**
  (== local file count 316); by top dir: demo-pm 316, demo-dev 5, demo-tester 8, tester-01 5,
  .gitignore 1 -> siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) -> **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) -> **NONE**
- `scripts/post-push-verify.py` -> **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer
`2026-12-09` -> `2026-12-10` (same-length swap; SKILL.md at its 100 K cap), pushed with the same
standalone-subtree script via `scripts/run-backup-with-guard.sh`. Bullet and row written by
`scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-10 --prev-date 2026-12-09 --expected-bytes <measured>`.
