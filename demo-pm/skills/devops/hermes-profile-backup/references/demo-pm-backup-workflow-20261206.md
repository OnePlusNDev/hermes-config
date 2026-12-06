# demo-pm backup run — 2026-12-06

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**:
remote HEAD stayed `9b44ae97c50c` from Step 2 through Step 7 and is the commit's parent.
Main commit: `1301902b03cb9c3216abc889222c4daeb3690355`
URL: https://github.com/OnePlusNDev/hermes-config/commit/1301902b03cb9c3216abc889222c4daeb3690355
Diff: **7 M, 0 A, 0 D** against parent `9b44ae97c50c` — no `D` set this run.

## Pre-flight
- `gh auth status` → active account **`OnePlusNTester`** (`push=false`), and
  `GITHUB_TOKEN` **not set** in the cron env (`env | grep -c GITHUB_TOKEN` → 0; no override to clear)
  → `gh auth switch --user OnePlusNDev` → `OnePlusNDev` / `push=true`.
  **24th keyring flip in the record** (12-05 logged the 23rd, a no-flip day); no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` → **0** matches;
  `api_key: '<non-empty>'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is the doc comment at line 695
  → **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the diff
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
M  demo-pm/skills/devops/hermes-profile-backup/references/curator-archive-churn-triage.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 9b44ae97c50c` (read-only, ONCE,
redirected to `/tmp/char-20261206.log` then sliced); per-file counts computed with
`scripts/count-diff-lines-per-file.py /tmp/char-20261206.log` (NOT eyeballed):
`jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +14/-0,
`curator-archive-churn-triage.md` +7/-0, `skill-md-at-cap.md` +10/-2,
`cleanup-run-endpoints-and-counts.md` +20/-0 (`+63/-14` across the 7 files in TOTAL).

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `1301902b`):
  task-polling `completed` 7923→**7971** (+48), config-backup 166→**167** (`last_run_at`
  2026-12-05T20:09:37.973696, `last_status: ok`), memory-cleanup 166→**167** (`last_run_at`
  2026-12-05T21:02:37.755989), `updated_at` 2026-12-06T20:01:05.854306; `MEMORY.md` / `USER.md`
  header 2026-12-04 → **2026-12-05**; `ARCHIVE.md` +14 = the 12-05 21:0x cleanup section:
  consolidation op `cc296872-…` `completed` **+35 ms**, `deduplicated=false`, **52 units**
  (world 28 / observation 19 / experience 5), links 1,150, documents 3, counter 131→132;
  two reflect passes (primary **71,236 / 5,994**, gate `AFFIRMATIVE` → disambig **71,401 / 5,015**)
  returned 「基本成立」 with **no new archivable object** — the 2 items they point at were already
  soft-archived on 12-04 (`b195f147-…` / `4af2f83b-…`), and `memory list` shows 52/52 `state=valid`,
  so **no PATCH, no document change** (residual text survives only in the 06-17 doc chunk and two
  deliberate experience annotations). Bank drift 50→**52** came from consolidation deriving 2 new
  observations off the 12-03 doc, not from writes. Sessions **8,278 / 3,832 / 6,778**
  vs 8,228 / 3,782 / 6,728 → **+50 on all three**, the modal shape.
- **3 carry-over doc edits** since the 12-05 push: `curator-archive-churn-triage.md` +7 (12-05
  became the **3rd** curator-archive event, a *small* 9-file `D` set; key refinement recorded —
  run `verify-curator-archive-churn.py` on ANY `D` set under `skills/`, however small, because a
  9-file deletion looks like plausible content churn and eyeballing it would go wrong);
  `skill-md-at-cap.md` +10/-2 (the `skill_view` reflex fired a **thirteenth** consecutive run
  (2026-11-10 → 2026-12-05), dump 110,075 chars truncated mid-§Pre-Backup-Security-Check; recovery
  cost 3 calls via the on-disk path — `ls <skill-dir>` → `wc -l SKILL.md` → `read_file(offset=1,
  limit=260)` + `read_file(offset=1285)`; heading greps optional); `hermes-profile-diagnostics/
  cleanup-run-endpoints-and-counts.md` +20 (the run AFTER a real invalidation keeps reporting the
  same items — expect it, do not re-flip; `hindsight memory list -o json` returns
  `{"items": […], "limit", "offset", "total"}`, parse `items`, `d.get('data')` looks empty).

## Preflight
- Local files (after excludes): **309**; preflight remote HEAD `9b44ae97c50c` (328 total repo
  blobs; `demo-pm` **309** at that SHA — 12-05 main 308 + the follow-up run note)
- Preflight diff: `Modified: 7, New: 0, Deleted: 0`
- No `D` set → no curator-archive verification needed this run.
- Token scan on upload candidates: **CLEAN - no full token patterns**

## Execution notes
- ⚠️ A **sibling profile's backup landed mid-morning**: `gh api .../git/refs/heads/main` read
  `7fe094d797` at session start (12-05 follow-up) but preflight, seconds later, read
  `9b44ae97c50c` = `backup: demo-dev profile config (2026-12-06)` at 12:01:05Z. Harmless — the
  preflight and Step 2 both used `9b44ae97c50c`, so the diff base was consistent and no 422 race
  followed. Lesson: treat the repo as multi-writer, always re-read HEAD at Step 2 rather than
  trusting an earlier probe.
- Preflight and Step 2 both read `9b44ae97c50c`; 7 blobs uploaded (SHAs `a73578dd338d`,
  `af979624a586`, `7f30dcf87ecf`, `4ed5523298cd`, `aa89367a83f5`, `57ed7f21f948`,
  `f015de2205c1`), subtree `11a35b2f0dd5`, top tree `d86a84fd6b1c`, commit
  `1301902b03cb`, **ref PATCH first-try** — remote HEAD was still `9b44ae97c50c` at Step 7.
- Pre-push guard re-executed in the SAME shell call as the script:
  `GUARD: login=OnePlusNDev push=true` — no blob 404 possible.
- No network flakiness; the `mkdtemp` payload fix held; no plain re-run spent (0 of 1 budget).
- Closing preflight must read `Modified: 0, New: 0, Deleted: 0` to prove the follow-up landed.

## Post-push remote verification
- Remote HEAD `1301902b03cb`; total blobs **328**, `demo-pm` blobs = **309**
  (== local file count 309); by top dir: demo-pm 309, demo-dev 5, demo-tester 8, tester-01 5,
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
`2026-12-05` → `2026-12-06` (same-length swap; SKILL.md 100,873 B, at cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-06 --prev-date 2026-12-05 --expected-bytes 100873`.
