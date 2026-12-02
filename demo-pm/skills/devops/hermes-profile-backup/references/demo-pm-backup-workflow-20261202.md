# demo-pm backup run — 2026-12-02

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts** (no ref-PATCH
422 race).
Main commit: `3b6eced15c9b19360f1ea98acba9904886ceeb9e`
URL: https://github.com/OnePlusNDev/hermes-config/commit/3b6eced15c9b19360f1ea98acba9904886ceeb9e
Diff against pre-push HEAD `1f823162e5f5`: **11 M, 0 A, 0 D**.

## Pre-flight
- `gh api user` → **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev` →
  `OnePlusNDev`, `permissions.push=true` — **22nd keyring flip in the record** (11-29 logged the
  21st; 11-30 and 12-01 were no-flip days). No blob 404.
- Repo root confirms target: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{10,}` → **0** matches;
  `api_key: '<non-empty>'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is a comment (line 695)
  → **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the diff
  (blob unchanged, 17,021 B).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no
  `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (11 M, 0 A, 0 D)
```
M  demo-pm/channel_directory.json
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-backup/templates/run-note-template.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 9ef5a1731f4c` (read-only, ONCE,
redirected then sliced) — `MODIFIED 11 / ADDED 0 / DELETED 0`; the backup script's own Step 3
against the newer HEAD `1f823162e5f5` printed the identical 11 M / 0 A / 0 D set.
Per-file: `channel_directory.json` +1/-1, `jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1,
`ARCHIVE.md` +11, `demo-pm-github-api/SKILL.md` +6, backup `SKILL.md` +1/-1,
`skill-md-at-cap.md` +15, `run-note-template.md` +10, `diagnostics/SKILL.md` +2/-2,
`cleanup-run-endpoints-and-counts.md` +19/-1.

- **5 routine runtime churn** (numbers re-read from the uploaded blob):
  task-polling `completed` 7731→**7779** (+48), config-backup 162→**163** (`last_run_at`
  2026-12-01T20:24:40.342293, `last_status: ok`), memory-cleanup 162→**163**
  (`last_run_at` 2026-12-01T21:16:01.582374, `last_status: ok`), `updated_at`
  2026-12-02T20:00:57.342429; `channel_directory.json` `updated_at`
  2026-10-29T09:23 → **2026-12-02T14:44**; `MEMORY.md` / `USER.md` header 2026-11-30 →
  **2026-12-01**; `ARCHIVE.md` = the 12-01 21:0x cleanup (+11 lines) — op
  `ae63033e-f40b-4d06-8d7f-42612834ea28` **+1,338 ms, the slowest consolidation recorded yet**
  (prior band +22 ms … +522 ms), `deduplicated=false`, 48 units / 1,228 links unchanged,
  `operations_by_status.completed` 120→**121**, primary **170,470 / 5,590** with the wording gate
  **40th consecutive** (shape: 「## 记忆健康度评估结论」 opening + 「## 一、过期事实（30 天以上）：无」
  heading — negation *after* the keyword — plus a date-conditional premise and a trailing
  「处置优先级建议」 table), disambig **380,919 / 8,483** → 「无内容性过期事实」 via a 7-row category
  table (all 「有效，保留」), `secret 10014` re-cast as 「状态未知 → 实测核验，非归档」, **LLM key
  drift day 26**, no crash / no 504, both passes first-try; **daemon launch took ~9 min and the
  launcher itself printed 「Daemon Failed (Timeout)」 at 180 s — a false negative** (new
  calibration, see the diagnostics reference); sessions **8,078 / 3,632 / 6,578** vs
  8,028 / 3,582 / 6,528 → **+50 on all three**, the modal shape.
- **6 carry-over doc edits** made since the 12-01 push: `demo-pm-github-api/SKILL.md` +6
  (`/rate_limit` core quota lives in `resources.core`, not top level, so `rl.get("core")` returns
  `None`; plus three 12-02 triage rounds all `[SILENT]` with `core_remaining` 4967 / 4968 / 4974);
  `skill-md-at-cap.md` +15 (11th occurrence — `jq -r '.content'` is the cheapest one-call unwrap);
  `run-note-template.md` +10 (**never write a predicted number into the note — measure, then
  quote**; the 12-01 note shipped a predicted `4/1` while the measured pre-follow-up preflight
  read `3/1/0`, costing a correction commit `9ef5a173`); `diagnostics/SKILL.md` +2/-2 and
  `cleanup-run-endpoints-and-counts.md` +19/-1 (the 180 s watchdog false negative, the 12-01
  reflect row, and the `mem_cleanup_client.py` three-call recipe that also returns
  `deduplicated`); backup `SKILL.md` +1/-1 (the tail line's `Latest:` → `Sample:` reword).

## Preflight
- Local files (after excludes): **313**; preflight remote HEAD `9ef5a1731f4c` (332 total repo
  blobs; `demo-pm` 313 at that SHA)
- Preflight diff: `Modified: 11, New: 0, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**
- A sibling landed between this preflight and Step 2 (`9ef5a1731f4c` → `1f823162e5f5`); the
  re-derived diff at Step 2 was the **identical 11 M / 0 A / 0 D**, and `1f823162e5f5` is the
  backup commit's parent.

## Execution notes
- Remote HEAD was `1f823162e5f5` at blob-phase start and **stayed there through commit time** →
  **no ref-PATCH 422 race**; the ref PATCH succeeded on the first attempt.
- No network flakiness through the main commit; the `mkdtemp` payload fix held.
- 11 blobs uploaded, subtree `1fbda2747e90899d9eff3e98a4793ea50374fef6`, top tree
  `2b462813f6d26b9f9948c908958c52af9b7249d9`, commit + ref in one clean pass.
- Closing preflight must read `Modified: 0, New: 0, Deleted: 0` to prove the follow-up landed.

## Post-push remote verification
- Remote HEAD `3b6eced15c9b`; total blobs **332**, `demo-pm` blobs = **313** (== local file
  count 313); by top dir: demo-pm 313, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1 →
  siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) → **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) → **NONE**
- `scripts/post-push-verify.py` → **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer
`2026-12-01` → `2026-12-02` (same-length swap; SKILL.md 100,877 B, at cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-02 --prev-date 2026-12-01 --expected-bytes 100877`.
Pre-follow-up preflight read `Modified: 3, New: 1, Deleted: 0` (SKILL.md, dated-runs-index.md,
method-b-practice-notes.md + this note; no cron tick in between).
