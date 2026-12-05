# demo-pm backup run — 2026-12-05

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**:
remote HEAD stayed `f060098904df` from Step 2 through Step 7 and is the commit's parent.
Main commit: `b1fdd55e762a7bedd238ac655fc4ae01907a5620`
URL: https://github.com/OnePlusNDev/hermes-config/commit/b1fdd55e762a7bedd238ac655fc4ae01907a5620
Diff: **8 M, 0 A, 9 D** against parent `f060098904df` — the 9 `D` are curator-archived bundled
skills (see below), not an exclude gap.

## Pre-flight
- `gh api user` → **`OnePlusNDev`** on the FIRST probe — **no keyring flip** (record stays at 23;
  12-04 logged the 23rd), no `gh auth switch`, no blob 404.
- Repo root confirms target: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` → **0** matches;
  `api_key: '<non-empty>'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is a comment (line 695)
  → **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the diff
  (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no
  `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (8 M, 0 A, 9 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
D  demo-pm/skills/github/github-auth/SKILL.md
D  demo-pm/skills/github/github-auth/references/cron-scanner-exfil-curl.md
D  demo-pm/skills/github/github-auth/scripts/gh-env.sh
D  demo-pm/skills/github/github-issues/SKILL.md
D  demo-pm/skills/github/github-issues/references/hermes-cron-polling.md
D  demo-pm/skills/github/github-issues/references/pm-triage-cron-workflow.md
D  demo-pm/skills/github/github-issues/scripts/pm-triage-runner.py
D  demo-pm/skills/github/github-issues/templates/bug-report.md
D  demo-pm/skills/github/github-issues/templates/feature-request.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py f060098904df` (read-only, ONCE,
redirected then sliced); per-file counts computed with `scripts/count-diff-lines-per-file.py`
(NOT eyeballed): `jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +17/-0,
`demo-pm-github-api/SKILL.md` +6/-0, `skill-md-at-cap.md` +18/-0,
`hermes-profile-diagnostics/SKILL.md` +3/-1 (`+80/-13` across the 8 files in TOTAL).

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `b1fdd55e`):
  task-polling `completed` 7875→**7923** (+48), config-backup 165→**166** (`last_run_at`
  2026-12-04T20:11:15.573234, `last_status: ok`), memory-cleanup 165→**166**
  (`last_run_at` 2026-12-04T21:04:09.762069, `last_status: ok`), `updated_at`
  2026-12-05T20:00:58.796763; `MEMORY.md` / `USER.md` header 2026-12-03 → **2026-12-04**;
  `ARCHIVE.md` +17 = the 12-04 21:0x cleanup section: pre-archive consolidation op `d1646841-…`
  completed +300 ms at 54 units / 1,306 links; two reflect passes (primary **68,777 / 5,073**,
  wording gate `AFFIRMATIVE` → disambig **60,562 / 5,070**) returned the **first
  「非无内容性过期事实」 flip in 42 runs** — two 06-17 facts were overturned by the 12-03
  runtime document, so they were **soft-archived** via `PATCH /memories/<id>`
  `state=invalidated` (native "Curate memory unit", reversible), 54→**50 units**
  (world 28 / observation 17 / experience 5), links 1,306→**1,150**; archived facts
  `b195f147-…` (z.ai GLM key/endpoint) and `4af2f83b-…` (`--idle-timeout 86400` startup
  snapshot). Sessions **8,228 / 3,782 / 6,728** vs 8,178 / 3,732 / 6,678 → **+50 on all three**,
  the modal shape. `MEMORY.md`'s `+1/-1` is the header line plus the pointer to that
  `invalidate` record in ARCHIVE.
- **3 carry-over doc edits** since the 12-04 push: `demo-pm-github-api/SKILL.md` +6 (four 12-05
  triage rounds, 06:00 / 10:30 / midday / evening, all `[SILENT]` with `33176B×4` and
  `PM_assigned=[]` on `OnePlusNBoss` (5 open: #7/#6(PR)/#5/#4/#2), `core_remaining`
  4969 / 4900 / 4906 / 4976, zero-task account `OnePlusNDev` `5B`, `search total_count=0`; new
  trap recorded: a green round printed `SUSPECT` because the predicate tested
  `len(items) > 5` — item COUNT vs the 5-byte broken-response test, which needs
  `len(open(p,'rb').read())`); `skill-md-at-cap.md` +18 (recovery-at-a-glance table: the
  `skill_view` reflex fired for the **twelfth** consecutive run — budget one wasted call,
  recover with `jq -r '.content'` or a `python3 -c` char-offset slice, never `read_file` on the
  JSON dump and never `execute_code` in cron); `hermes-profile-diagnostics/SKILL.md` +3/-1 and
  `cleanup-run-endpoints-and-counts.md` +24/-0 (the `PATCH /memories/<id>` native soft-archive
  path documented — world/experience only, observations rejected, `{"state":"valid"}` reverts,
  never on creation age or on a merge suggestion).

## Preflight
- Local files (after excludes): **308**; preflight remote HEAD `f060098904df` (336 total repo
  blobs; `demo-pm` 317 at that SHA — 12-04 main 316 + the follow-up run note)
- Preflight diff: `Modified: 8, New: 0, Deleted: 9`
- `D` set = **curator archive churn**, not an exclude gap: `skills/github/github-auth/` (3 files)
  and `skills/github/github-issues/` (6 files) were archived to `skills/.archive/` (excluded by
  design), so the remote tree legitimately drops those 9 blobs → `demo-pm` 317 → **308**.
  Gated with `scripts/verify-curator-archive-churn.py /tmp/preflight-20261205.log` → **PASS**
  on all three checks (confined to `demo-pm/skills/`, archive twin present missing=0, classifies
  as bundled not_bundled=0 / name_unresolved=0).
- Token scan on upload candidates: **CLEAN - no full token patterns**

## Execution notes
- Preflight and Step 2 both read `f060098904df`; 8 blobs uploaded (SHAs `c985182a1866`,
  `62de71923ed2`, `a8fe1bbd5553`, `62ae48726302`, `b12c8c0eb90d`, `ba92ea0c563a`,
  `92550c62ca08`, `5b70333faaa6`), subtree `744b367140e4`, top tree `70d596da0318`, commit
  `b1fdd55e762a`, **ref PATCH first-try** — remote HEAD was still `f060098904df` at Step 7.
- Pre-push guard re-executed in the SAME shell call as the script:
  `GUARD: login=OnePlusNDev push=true` — no blob 404 possible.
- No network flakiness; the `mkdtemp` payload fix held; no plain re-run spent (0 of 1 budget).
- Closing preflight must read `Modified: 0, New: 0, Deleted: 0` to prove the follow-up landed.

## Post-push remote verification
- Remote HEAD `b1fdd55e762a`; total blobs **327** (336 − 9 archived), `demo-pm` blobs = **308**
  (== local file count 308); by top dir: demo-pm 308, demo-dev 5, demo-tester 8, tester-01 5,
  .gitignore 1 → siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) → **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) → **NONE**
- `scripts/post-push-verify.py` → **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer
`2026-12-04` → `2026-12-05` (same-length swap; SKILL.md 100,873 B, at cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-05 --prev-date 2026-12-04 --expected-bytes 100873`.
