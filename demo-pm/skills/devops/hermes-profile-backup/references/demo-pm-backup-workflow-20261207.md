# demo-pm backup run — 2026-12-07

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**:
remote HEAD stayed `1b0fbf6d99a0` from Step 2 through Step 7 and is the commit's parent.
Main commit: `f66b7a4e42958cc062e33f800ba0fa985566b6ea`
URL: https://github.com/OnePlusNDev/hermes-config/commit/f66b7a4e42958cc062e33f800ba0fa985566b6ea
Diff: **10 M, 2 A, 0 D** against parent `1b0fbf6d99a0` — no `D` set this run.

## Pre-flight
- `gh auth status` -> active account **`OnePlusNTester`** (`push=false`), and
  `GITHUB_TOKEN` **not set** in the cron env (`env | grep -c GITHUB_TOKEN` -> 0; no override to clear)
  -> `gh auth switch --user OnePlusNDev` -> `OnePlusNDev` / `push=true`.
  **25th keyring flip in the record** (12-06 logged the 24th); no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`
  (remote HEAD at session start was the sibling `backup: demo-dev profile config (2026-12-07)` at 12:01:40Z).
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` -> **0** matches;
  `api_key: '<non-empty>'` -> **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is the doc comment at line 695
  -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the diff
  (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no
  `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (10 M, 2 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/run-note-diff-characterization.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
M  demo-pm/skills/devops/pm-triage-cron/SKILL.md
A  demo-pm/skills/devops/pm-triage-cron/references/disk-full-recovery.md
A  demo-pm/skills/devops/pm-triage-cron/scripts/pm_free_disk.sh
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 1b0fbf6d99a0` (read-only, ONCE,
redirected to `/tmp/char_20261207.log` then sliced); per-file counts computed with
`scripts/count-diff-lines-per-file.py /tmp/char_20261207.log` (NOT eyeballed):
`jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +14/-0,
`demo-pm-github-api/SKILL.md` +7/-2, `run-note-diff-characterization.md` +28/-0,
`skill-md-at-cap.md` +8/-4, `hermes-profile-diagnostics/SKILL.md` +2/-1,
`cleanup-run-endpoints-and-counts.md` +18/-0, `pm-triage-cron/SKILL.md` +1/-1
(`+90/-20` across the 10 files in TOTAL).

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `f66b7a4e`):
  task-polling `completed` 7971->**8018** (+47), config-backup 167->**168** (`last_run_at`
  2026-12-06T20:05:29.356172+08:00, `last_status: ok`), memory-cleanup 167->**168** (`last_run_at`
  2026-12-06T21:03:15.915265+08:00), `updated_at` 2026-12-07T20:01:49.195809+08:00; `MEMORY.md` /
  `USER.md` header 2026-12-05 -> **2026-12-06**; `ARCHIVE.md` +14 = the 12-06 21:0x cleanup section:
  consolidation op `7e9db265-…` `completed` **+205 ms**, `deduplicated=false`, **52 units**
  (world 28 / observation 19 / experience 5), links 1,150 (temporal 430 / semantic 696 / entity 24),
  documents 3, counter 132->133; two reflect passes (primary **131,048 / 6,712**, gate `AFFIRMATIVE`
  -> disambig **221,966 / 8,466**) again found **no new archivable object** — the 2 items they name
  were already soft-archived on 12-04 (`b195f147-…` / `4af2f83b-…`), `memory list` shows 52/52
  `state=valid`, `z.ai`/`GLM` matched **0 facts**, so **no PATCH, no document change**. Sessions
  **8,328 / 3,882 / 6,828** vs 8,278 / 3,832 / 6,778 -> **+50 on all three**, the modal shape.
- **6 carry-over doc edits** since the 12-06 push: `demo-pm-github-api/SKILL.md` +7 (the 12-06 and
  three 12-07 triage run-log entries, incl. the `$$`-differs-between-`terminal()`-calls pitfall and
  the ENOSPC full-disk round); `run-note-diff-characterization.md` +28 (new section: the counter takes
  the DIFF LOG FILE, not a SHA — passing the SHA dies with `FileNotFoundError`); `skill-md-at-cap.md`
  +8/-4 (the `skill_view` reflex fired a **fourteenth** consecutive run, dump 110,125 chars);
  `hermes-profile-diagnostics/SKILL.md` +2/-1 (new pitfall bullet: disk 100% full masquerades as
  everything else); `cleanup-run-endpoints-and-counts.md` +18 (12-06 = third consecutive day of the
  same phantom target; decisive proof is a zero-hit *content* grep, never another reflect);
  `pm-triage-cron/SKILL.md` +1/-1 (pointer switched to the new `disk-full-recovery.md`).
- **2 legitimate new include-list files** (not exclude drift): `pm-triage-cron/references/
  disk-full-recovery.md` and `pm-triage-cron/scripts/pm_free_disk.sh` — the 12-07 full-disk recovery
  recipe and its cleanup script (both ASCII, no tokens; token scan CLEAN).

## Preflight
- Local files (after excludes): **312**; preflight remote HEAD `1b0fbf6d99a0` (329 total repo
  blobs; `demo-pm` **310** at that SHA — 12-06 main + follow-up = 310)
- Preflight diff: `Modified: 10, New: 2, Deleted: 0`
- No `D` set -> no curator-archive verification needed this run.
- Token scan on upload candidates: **CLEAN - no full token patterns**

## Execution notes
- Preflight and Step 2 both read `1b0fbf6d99a0`; 12 blobs uploaded (SHAs `3f0de43a8065`,
  `e4137f60c23e`, `ef2dea7bbc01`, `a10ffe0230f1`, `26dcbe577d0b`, `c1655458c2cf`, `1c42a4469e3c`,
  `c6408e634690`, `04b2f322a58c`, `46eb14f67eca`, `3b8f2e49b5b6`, `c07c3354bd56`), subtree
  `f15316ed07b1`, top tree `f55517758c7d`, commit `f66b7a4e4295`, **ref PATCH first-try** — remote
  HEAD was still `1b0fbf6d99a0` at Step 7.
- Pre-push guard re-executed in the SAME shell call as the script:
  `GUARD: login=OnePlusNDev push=true` — no blob 404 possible.
- No network flakiness during the main commit; the `mkdtemp` payload fix held; no plain re-run
  spent (0 of 1 budget). The follow-up's outcome is NOT asserted here (this note ships inside it) —
  gate on the closing preflight reading `Modified: 0, New: 0, Deleted: 0`.
- Disk was healthy this run (`/System/Volumes/Data` 77%, 1.7 TiB free) after the 12-07 triage-day
  ENOSPC event (see `pm-triage-cron/references/disk-full-recovery.md`).

## Post-push remote verification
- Remote HEAD `f66b7a4e4295`; total blobs **331**, `demo-pm` blobs = **312**
  (== local file count 312); by top dir: demo-pm 312, demo-dev 5, demo-tester 8, tester-01 5,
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
`2026-12-06` -> `2026-12-07` (same-length swap; SKILL.md 100,873 B, at cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-07 --prev-date 2026-12-06 --expected-bytes 100873`.
