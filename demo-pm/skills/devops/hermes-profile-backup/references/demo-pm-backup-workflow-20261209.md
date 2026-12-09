# demo-pm backup run — 2026-12-09

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**:
remote HEAD was `c2936a31286e` at Step 2 and is the commit's parent.
Main commit: `62d6b7a27f03cd08379050d5311cb38aaf72aee1`
URL: https://github.com/OnePlusNDev/hermes-config/commit/62d6b7a27f03cd08379050d5311cb38aaf72aee1
Diff: **8 M, 0 A, 0 D** against parent `c2936a31286e` — no `D` set this run.

## Pre-flight
- `gh auth status` -> active account **`OnePlusNTester`** (`push=false` on
  `OnePlusNDev/hermes-config`), and `GITHUB_TOKEN` **not set** in the cron env
  (`echo ${GITHUB_TOKEN:+yes}` -> empty) -> `gh auth switch --user OnePlusNDev`
  -> `OnePlusNDev` / `push=true`. **27th keyring flip in the record** (12-08 logged
  the 26th); no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`,
  `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` -> **0** matches;
  `api_key:` with a non-empty value -> **0** matches; all **15** `api_key:` lines are `''`;
  the only `key_env` occurrence is the doc comment at line 695
  -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the
  diff (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`,
  `AGENT_NAME`, `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never
  uploaded; no `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (8 M, 0 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py b509e47d6e08` (read-only, ONCE,
redirected to `/tmp/char_20261209.log` then sliced); per-file counts computed with
`scripts/count-diff-lines-per-file.py /tmp/char_20261209.log` (NOT eyeballed):
`jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +13/-0,
`demo-pm-github-api/SKILL.md` +2/-0, `skill-md-at-cap.md` +13/-3,
`hermes-profile-diagnostics/SKILL.md` +1/-1, `cleanup-run-endpoints-and-counts.md` +25/-0
(`+66/-16` across the 8 files in TOTAL).

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `62d6b7a27f03`):
  task-polling `completed` 8066->**8114** (+48), config-backup 169->**170** (`last_run_at`
  2026-12-08T20:09:12.204725+08:00, `last_status: ok`), memory-cleanup 169->**170**
  (`last_run_at` 2026-12-08T21:04:28.856323+08:00), `updated_at`
  2026-12-09T20:02:54.331004+08:00; `MEMORY.md` / `USER.md` header 2026-12-07 -> **2026-12-08**;
  `ARCHIVE.md` +13 = the 12-08 21:0x cleanup section: consolidation op
  `b1e673af-3f80-4add-8766-fe2c9c19b540` `completed` **+542 ms**, `deduplicated=false`,
  **52 units** (world 28 / observation 19 / experience 5), links 1,150
  (temporal 430 / semantic 696 / entity 24), documents 3, counter 134->135; two reflect passes
  (primary **116,193 / 6,597**, verdict 「过期事实约占样本 2/3」, gate `AFFIRMATIVE` -> disambig
  **79,158 / 4,248**) again found **no new archivable object** — the two named 06-17 sub-items
  were already `state=invalidated` on 12-04, `memory list` shows 52/52 `state=valid`,
  `z.ai`/`GLM`/`api.z.ai` matched **0 facts**, `86400` = 3 hits (1 derived observation
  `aec4ca2e-…` + 2 deliberate experience annotations `90c31289-…` / `ba89e518-…`, an
  id-identical set to 12-07 — third consecutive day the marker set is stable), so **no PATCH,
  no document change**; sessions **8,427 / 3,982 / 6,928** vs 8,377 / 3,932 / 6,878
  -> **+50 / +50 / +50** (modal shape restored); primary also quantified redundancy as
  「同一事实普遍存 4–8 份等价副本，可压缩 40%–60%」 — merge-only, nothing executed.
- **4 carry-over doc edits** since the 12-08 push: `demo-pm-github-api/SKILL.md` +2 (two
  triage run-log entries: the 12-08 23:30 round and the 12-09 00:01 round, both textbook
  `pm_fetch.sh` + `pm_parse.py` runs returning 四证一致 `[SILENT]` — 5 open issues all on
  `OnePlusNBoss`, zero-task account `OnePlusNDev` 5 B, `search total_count=0`);
  `skill-md-at-cap.md` +13/-3 (the **16th** consecutive `skill_view` reflex, dump
  **110,225 chars**; new note: `search_files(target='files', pattern='SKILL.md',
  path='.../skills')` maps every skill in ONE call because it matches the real FILE name —
  searching the skill NAME can never match a directory); `hermes-profile-diagnostics/SKILL.md`
  +1/-1 (expected marker set as of 2026-12-08, stable for three consecutive runs);
  `cleanup-run-endpoints-and-counts.md` +25/-0 (12-08 = fifth consecutive phantom-target day;
  primary generalised the creation-age false positive from 「N 条」 to a **percentage**;
  parser note: the item payload has **no usable `content` field** — count markers by scanning
  `json.dumps(item, ensure_ascii=False)`).

## Preflight
- Local files (after excludes): **314**; preflight remote HEAD `b509e47d6e08`, 333 blobs
- Preflight diff: `Modified: 8, New: 0, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**
- No `D` set -> no curator-archive verification needed this run.
- A sibling advanced the remote between preflight (`b509e47d6e08`) and Step 2
  (`c2936a31286e`); Step 3 printed the identical `8 M / 0 A / 0 D`, and the commit was
  built on `c2936a31286e` (the script re-reads HEAD at Step 2, so the advance was absorbed).
- Pre-push guard re-executed in the SAME shell call as the script:
  `GUARD: login=OnePlusNDev push=true` — no blob 404 possible.

## Execution notes
- 8 blobs uploaded (SHAs `d9729351b98d`, `317541bde4c1`, `b090a18fe2f6`, `4919bce421c1`,
  `28643b7048bb`, `e543c3450b47`, `43c29093c637`, `1620a45e49da`), subtree `20e1071cf4e5`,
  top tree `50baf1f45aab`, commit `62d6b7a27f03`, **ref PATCH first-try** — remote HEAD was
  still `c2936a31286e` at Step 7, no 422 race.
- No network flakiness through the main commit; the `mkdtemp` payload fix held; 0 of 1 plain
  re-run budget spent. The follow-up's outcome is NOT asserted here (this note ships inside it)
  — gate on the closing preflight reading `Modified: 0, New: 0, Deleted: 0`.
- Disk healthy this run.

## Post-push remote verification
- Remote HEAD `62d6b7a27f03`; total blobs **333**, `demo-pm` blobs = **314**
  (== local file count 314); by top dir: demo-pm 314, demo-dev 5, demo-tester 8, tester-01 5,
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
`2026-12-08` -> `2026-12-09` (same-length swap; SKILL.md at its 100 K cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-09 --prev-date 2026-12-08 --expected-bytes <measured>`.
