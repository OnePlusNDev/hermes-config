# demo-pm backup run — 2026-12-08

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**:
remote HEAD was `f6e590e20ae5` at Step 2 and is the commit's parent.
Main commit: `190c42bf8c19c73ee3f36a64b3eb26a00b303c43`
URL: https://github.com/OnePlusNDev/hermes-config/commit/190c42bf8c19c73ee3f36a64b3eb26a00b303c43
Diff: **7 M, 0 A, 0 D** against parent `f6e590e20ae5` — no `D` set this run.

## Pre-flight
- `gh auth status` -> active account **`OnePlusNTester`** (`push=false`), and
  `GITHUB_TOKEN` **not set** in the cron env (`env | grep -c GITHUB_TOKEN` -> 0)
  -> `gh auth switch --user OnePlusNDev` -> `OnePlusNDev` / `push=true`.
  **26th keyring flip in the record** (12-07 logged the 25th); no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` -> **0** matches;
  `api_key: '<non-empty>'` -> **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is the doc comment at line 695
  -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the diff
  (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no
  `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (7 M, 0 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 464a8394dffe` (read-only, ONCE,
redirected to `/tmp/char_20261208.log` then sliced); per-file counts computed with
`scripts/count-diff-lines-per-file.py /tmp/char_20261208.log` (NOT eyeballed):
`jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +13/-0,
`skill-md-at-cap.md` +20/-3, `hermes-profile-diagnostics/SKILL.md` +1/-1,
`cleanup-run-endpoints-and-counts.md` +20/-0 (`+66/-16` across the 7 files in TOTAL).

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `190c42bf8c19`):
  task-polling `completed` 8018->**8066** (+48), config-backup 168->**169** (`last_run_at`
  2026-12-07T20:07:21.720556+08:00, `last_status: ok`), memory-cleanup 168->**169** (`last_run_at`
  2026-12-07T21:02:54.135350+08:00), `updated_at` 2026-12-08T20:02:56.092010+08:00; `MEMORY.md` /
  `USER.md` header 2026-12-06 -> **2026-12-07**; `ARCHIVE.md` +13 = the 12-07 21:0x cleanup section:
  consolidation op `a9cce46a-f510-499b-8b37-f651076533f5` `completed` **+214 ms**,
  `deduplicated=false`, **52 units** (world 28 / observation 19 / experience 5), links 1,150
  (temporal 430 / semantic 696 / entity 24), documents 3, counter 133->134; two reflect passes
  (primary **66,259 / 4,749**, gate `AFFIRMATIVE` -> disambig **85,940 / 5,020**) again found
  **no new archivable object** — `memory list` shows 52/52 `state=valid`, `z.ai`/`GLM` matched
  **0 facts**, `86400` = 3 hits (1 derived observation + 2 deliberate experience annotations),
  so **no PATCH, no document change**. Sessions **8,377 / 3,932 / 6,878** vs 8,328 / 3,882 / 6,828
  -> **+49 / +50 / +50** (first `+49` on total; logged, not inferred).
- **3 carry-over doc edits** since the 12-07 push: `skill-md-at-cap.md` +20/-3 (the 15th
  consecutive `skill_view` reflex, dump **110,175 chars**; new note: the fast locator is
  `find ~/.hermes -type d -name hermes-profile-backup` — `search_files(target='files')` matches
  FILE names so it can never find a skill DIRECTORY); `hermes-profile-diagnostics/SKILL.md` +1/-1
  (expected marker set as of 2026-12-07: `z.ai`/`GLM`/`api.z.ai` = 0, `86400` = 3 hits);
  `cleanup-run-endpoints-and-counts.md` +20 (12-07 = fourth consecutive phantom target; the
  expected `86400` hit count is **3, not 2**).

## Preflight
- Local files (after excludes): **313**; preflight remote HEAD `464a8394dffe`, 332 blobs
- Preflight diff: `Modified: 7, New: 0, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**
- No `D` set -> no curator-archive verification needed this run.
- A sibling advanced the remote between preflight and Step 2 (`464a8394dffe` -> `f6e590e20ae5`);
  Step 3 printed the identical `7 M / 0 A / 0 D`, and the commit was built on `f6e590e20ae5`.

## Execution notes
- 7 blobs uploaded (SHAs `02ef78331c15`, `6896b77f5c01`, `803ba5a29dd7`, `eeba955bb68c`,
  `d40cc664781a`, `35dbfd8eb8d1`, `c798c0af822c`), subtree `f391e4840800`, top tree
  `a4a0f83d7b66`, commit `190c42bf8c19`, **ref PATCH first-try** — remote HEAD was still
  `f6e590e20ae5` at Step 7, no 422 race.
- Pre-push guard re-executed in the SAME shell call as the script:
  `GUARD: login=OnePlusNDev push=true` — no blob 404 possible.
- No network flakiness through the main commit; the `mkdtemp` payload fix held; 0 of 1 plain
  re-run budget spent. The follow-up's outcome is NOT asserted here (this note ships inside it) —
  gate on the closing preflight reading `Modified: 0, New: 0, Deleted: 0`.
- Disk healthy this run.

## Post-push remote verification
- Remote HEAD `190c42bf8c19`; total blobs **332**, `demo-pm` blobs = **313**
  (== local file count 313); by top dir: demo-pm 313, demo-dev 5, demo-tester 8, tester-01 5,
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
`2026-12-07` -> `2026-12-08` (same-length swap; SKILL.md 100,873 B, at cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-08 --prev-date 2026-12-07 --expected-bytes 100873`.
