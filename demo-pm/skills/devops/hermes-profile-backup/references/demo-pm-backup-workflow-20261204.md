# demo-pm backup run — 2026-12-04

## Result
**Method B (standalone subtree, no clone)** — main commit **SECOND-TRY: one ref-PATCH 422
`Update is not a fast forward`** (remote advanced `b3f71f04c062` → `1235b21da786` mid-run;
exactly ONE plain re-run spent, it re-uploaded the same 8 blobs and landed first-try).
Main commit: `f8305e7cf5365217b15d4a191d9c5a1a87a4bdf6`
URL: https://github.com/OnePlusNDev/hermes-config/commit/f8305e7cf5365217b15d4a191d9c5a1a87a4bdf6
Diff: **7 M, 1 A, 0 D** against parent `1235b21da786`.

## Pre-flight
- `gh api user` → **`OnePlusNTester`** (`push=false`) → `unset GITHUB_TOKEN` +
  `gh auth switch --user OnePlusNDev` → **`OnePlusNDev` / `push=true`**, **23rd keyring flip in
  the record** (12-02 logged the 22nd; 12-03 was a no-flip day) → no blob 404.
- Repo root confirms target: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` → **0** matches;
  `api_key: '<non-empty>'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is a comment (line 695)
  → **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the diff
  (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no
  `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (7 M, 1 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/templates/run-note-template.md
M  demo-pm/skills/devops/hindsight-daemon-recovery/SKILL.md
A  demo-pm/skills/devops/hermes-profile-backup/scripts/count-diff-lines-per-file.py
```
Characterized with `scripts/characterize-diff-vs-prev-head.py b3f71f04c062` (read-only, ONCE,
redirected then sliced); per-file counts computed with `scripts/count-diff-lines-per-file.py`
(NOT eyeballed): `jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +10/-0,
`demo-pm-github-api/SKILL.md` +5/-0, `run-note-template.md` +10/-0,
`hindsight-daemon-recovery/SKILL.md` +23/-1 (TOTAL 7 files, +60/-13).

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `f8305e7c`):
  task-polling `completed` 7827→**7875** (+48), config-backup 164→**165** (`last_run_at`
  2026-12-03T20:09:26.449283, `last_status: ok`), memory-cleanup 164→**165**
  (`last_run_at` 2026-12-03T21:05:47.207332, `last_status: ok`), `updated_at`
  2026-12-04T20:01:26.001984; `MEMORY.md` / `USER.md` header 2026-12-02 → **2026-12-03**;
  `ARCHIVE.md` +10 = the 12-03 21:0x cleanup: consolidation op `f80a5afa-…` (completed, 0
  processed), re-run op `0d6ee01a-…` (completed, 3 s), `/stats` `operations_by_status`
  completed **126** / processing 1 (statistical residue, `operation list` 20/20 completed, no
  pending entity), primary **389,189 / 11,277** read 「全库 48 facts 100% 超 30 天」 as expiry —
  disambig **108,577 / 6,585** corrected it to 「创建时间早 ≠ 内容过期」 and left only ONE
  archivable item (the 06-17 `--idle-timeout 86400` process snapshot); `retain-files` wrote 5
  new 12-03 facts → `bank stats` 48 → **54 units** (world 30 / observation 19 / experience 5),
  links 1,228 → **1,306**, documents 2 → **3**, old snapshot facts left `valid` (not deleted).
  **Crash this round:** reflect died ~2 s in with `SIGTRAP` / `EXC_BREAKPOINT` on the
  `metal gpu stream` thread (`MPSGraphExecutable … mlir::mps` = PyTorch MPS graph compilation);
  fixed by writing `HINDSIGHT_API_EMBEDDINGS_LOCAL_FORCE_CPU=1` +
  `HINDSIGHT_API_RERANKER_LOCAL_FORCE_CPU=1` to `~/.hindsight/profiles/demo-pm.env`; both
  reflect passes then completed, no crash. Sessions **8,178 / 3,732 / 6,678** vs
  8,128 / 3,682 / 6,628 → **+50 on all three**, the modal shape.
- **3 carry-over doc edits** since the 12-03 push: `demo-pm-github-api/SKILL.md` +5 (four 12-04
  triage rounds all `[SILENT]`, all `33176B×4` / 5 open issues on `OnePlusNBoss`; three fresh
  traps — an inline `curl … | python3` pipeline trips tirith `curl_pipe_shell` HIGH (cron has no
  approver, so the round hangs: `curl -o` to disk + a separate `python3` read); a self-written
  predicate inverted (`if len(dv) < 10: SUSPECT`) flagged a fully-green round because the
  zero-task account is *supposed* to return an empty body — empty is the proof the filter works;
  and the curl output file is `all_$i.json` while the parser read `all1.json` →
  `FileNotFoundError`); `run-note-template.md` +10 (per-file `+A/-D` counts and occurrence
  ordinals must be COMPUTED, never eyeballed — the 12-03 note shipped `+158` for a `+4` file);
  `hindsight-daemon-recovery/SKILL.md` +23/-1 (new 「Crash: daemon dies mid-reflect on macOS
  (MPS / Metal SIGTRAP)」 section: diagnose via `~/Library/Logs/DiagnosticReports/*.ips`, fix via
  the two `FORCE_CPU=1` vars, verify the two forcing-CPU log lines).
- **1 new file**: `scripts/count-diff-lines-per-file.py` (aggregates per-file `+A/-D` from a
  characterize log).

## Preflight
- Local files (after excludes): **316**; preflight remote HEAD `b3f71f04c062` (334 total repo
  blobs; `demo-pm` 315 at that SHA)
- Preflight diff: `Modified: 7, New: 1, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**
- The `A` is today's `count-diff-lines-per-file.py`, written after the 12-03 follow-up push — a
  legitimately NEW include-list script, not exclude drift.

## Execution notes
- First attempt: preflight and Step 2 both read `b3f71f04c062`; 8 blobs uploaded (SHAs
  `438a1193cd65`, `3a00788dab53`, `4003f109be9e`, `3707792e30df`, `1ba548fd9697`, `c7a29d33828b`,
  `6de18cb515d5`, `c97a1cd31290`), subtree `9f70030efb20`, top tree `17ec11e102c0`, commit
  `409ef41df206` — then **Step 7 ref PATCH `HTTP 422 Update is not a fast forward`**: a sibling
  advanced main to `1235b21da786` between Step 2 and Step 7.
- Exactly ONE plain re-run (the budgeted remedy; blobs are content-addressed and idempotent):
  Step 2 read `1235b21da786`, Step 3 printed the **identical 7 M / 1 A / 0 D**, 8 blobs
  re-uploaded (same SHAs), subtree `9f70030efb20`, top tree `9fecc397e4d3`, commit
  `f8305e7cf536`, ref PATCH first-try.
- No network flakiness through the main commit; the `mkdtemp` payload fix held.
- Closing preflight must read `Modified: 0, New: 0, Deleted: 0` to prove the follow-up landed.

## Post-push remote verification
- Remote HEAD `f8305e7cf536`; total blobs **335**, `demo-pm` blobs = **316** (== local file
  count 316); by top dir: demo-pm 316, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1 →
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
`2026-12-03` → `2026-12-04` (same-length swap; SKILL.md 100,873 B, at cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-04 --prev-date 2026-12-03 --expected-bytes 100873`.
