# demo-pm backup run — 2026-12-03

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts** (no ref-PATCH
422 race).
Main commit: `234e54babec2dcae2f78259f118214eb382be3e5`
URL: https://github.com/OnePlusNDev/hermes-config/commit/234e54babec2dcae2f78259f118214eb382be3e5
Diff: **10 M, 0 A, 0 D** against the Step-2 HEAD `b7719ebcde6b`.

## Pre-flight
- `gh api user` → **`OnePlusNDev`** (`permissions.push=true`) on the FIRST probe — **no keyring
  flip** (record stays at 22; 12-02 logged the 22nd) → no `gh auth switch`, no blob 404.
- Repo root confirms target: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{16,}` → **0** matches;
  `api_key: '<non-empty>'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is a comment (line 695)
  → **no plaintext key found, no `key_env` replacement needed**; `config.yaml` not in the diff
  (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no
  `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (10 M, 0 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/plaintext-key-scan-notes.md
M  demo-pm/skills/devops/hermes-profile-backup/templates/run-note-template.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 7c8f61ca13cf` (read-only, ONCE,
redirected then sliced) — `MODIFIED 10 / ADDED 0 / DELETED 0`; the backup script's own Step 3
against the newer HEAD `b7719ebcde6b` printed the identical 10 M / 0 A / 0 D set.
Per-file: `jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +11,
`demo-pm-github-api/SKILL.md` +4, backup `SKILL.md` +1/-1, `plaintext-key-scan-notes.md` +15,
`run-note-template.md` +18/-1, `diagnostics/SKILL.md` +7,
`cleanup-run-endpoints-and-counts.md` +9.

- **4 routine runtime churn** (numbers re-read from the uploaded blob at `234e54ba`):
  task-polling `completed` 7779→**7827** (+48), config-backup 163→**164** (`last_run_at`
  2026-12-02T20:05:46.544863, `last_status: ok`), memory-cleanup 163→**164**
  (`last_run_at` 2026-12-02T21:03:46.774999, `last_status: ok`), `updated_at`
  2026-12-03T20:00:48.396279; `MEMORY.md` / `USER.md` header 2026-12-01 → **2026-12-02**;
  `ARCHIVE.md` = the 12-02 21:0x cleanup (+11 lines): op `9e26f95d-bf12-4ff4-9499-4a40baa907c7`
  **+374 ms** (back in the normal band), `deduplicated=false`, 48 units / 1,228 links unchanged,
  `operations_by_status.completed` 121→**122**, primary **174,652 / 8,423** with the wording gate
  **41st consecutive** (「## 记忆健康度评估结论」 opening + verdict row 「过期事实（>30 天） | **0 条**」
  — negation *after* the keyword — plus the 「若系统真实『当前时间』已明显晚于 06-17，则整个库会一并
  跨过 30 天线」 date-conditional and a 建议动作 item 「**删除**『原始记忆 ↔ 观察』双份中的冗余一方」),
  disambig **189,295 / 6,575** → 「无内容性过期事实」 via a 5-section per-type check (AppID/群 ID/OpenID、
  端口与守护进程、LLM key/端点、处理规则/协作铁律、边界项), `secret 10014` = 一次性故障状态快照
  (no archivable object → 现网复核), Scheduler `99991672` = 条件限定过渡期规则, **LLM key drift day 27**,
  no crash / no 504, both passes first-try; **all daemons down at the first probe — including the
  global :8888** (`lsof` empty for 9177/9178/9179/9180/8888, no `hindsight-api` in `ps`) →
  launcher healthy on **poll 4 (~30 s)**, the 180 s watchdog never fired (no false negative this
  time); sessions **8,128 / 3,682 / 6,628** vs 8,078 / 3,632 / 6,578 → **+50 on all three**,
  the modal shape.
- **6 carry-over doc edits** made since the 12-02 push: `demo-pm-github-api/SKILL.md` +158
  (three 12-03 triage rounds — 06:30, mid-day, evening — all `[SILENT]`; plus three fresh traps:
  **whole-round `curl: (35) SSL_ERROR_SYSCALL` was a broken IPv6 egress, not auth** — `-4`
  returned 403 immediately, so add `ipv4` to the curl config; **a curlrc boolean must be a bare
  key** (`ipv4`, not `ipv4 = true`) or every `-K` request dies with
  `option -K: error encountered when reading a file`; and a **`/rate_limit` that never lands**
  should be re-fired once or twice, not cause a whole-round re-run or an auth diagnosis);
  `plaintext-key-scan-notes.md` +15 (a new "why the pattern carries `_`/`-` and starts at `{16,}`"
  section — `sk-proj-…` / `sk-svcacct-…` break at the first hyphen and would scan CLEAN); `run-note-template.md` +18/-1 (second preflight optional; characterize base must be
  the preflight SHA, quoted alongside the Step-2 SHA); `diagnostics/SKILL.md` +7 (**a cleanup run is
  never `[SILENT]`** — the 41st 「无过期事实」 verdict still produces header bump + ARCHIVE row +
  op record + session counts); `cleanup-run-endpoints-and-counts.md` +9 (12-02 reflect row + the
  "fully dead daemon fleet still starts in ~30 s" startup calibration); backup `SKILL.md` +1/-1
  (the security-check snippet's `sk-` pattern widened to `[A-Za-z0-9_-]{16,}` in place).

## Preflight
- Local files (after excludes): **314**; preflight remote HEAD `7c8f61ca13cf` (333 total repo
  blobs; `demo-pm` 314 at that SHA)
- Preflight diff: `Modified: 10, New: 0, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**
- A sibling landed between this preflight and Step 2 (`7c8f61ca13cf` → `b7719ebcde6b`); the
  re-derived diff at Step 2 was the **identical 10 M / 0 A / 0 D**, and `b7719ebcde6b` is the
  backup commit's parent.

## Execution notes
- Remote HEAD was `b7719ebcde6b` at blob-phase start and **stayed there through commit time** →
  **no ref-PATCH 422 race**; the ref PATCH succeeded on the first attempt.
- No network flakiness through the main commit; the `mkdtemp` payload fix held.
- 10 blobs uploaded, subtree `8f5e6f4ae892bf28eba308c56febfcb1cac311f4`, top tree
  `660699a48dc07ad37635467460c3826152aa7afa`, commit + ref in one clean pass.
- Closing preflight must read `Modified: 0, New: 0, Deleted: 0` to prove the follow-up landed.

## Post-push remote verification
- Remote HEAD `234e54babec2`; total blobs **333**, `demo-pm` blobs = **314** (== local file
  count 314); by top dir: demo-pm 314, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1 →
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
`2026-12-02` → `2026-12-03` (same-length swap; SKILL.md 100,873 B, at cap), pushed with the same
standalone-subtree script. Bullet and row written by `scripts/append-run-note-docs.py`
(expect `INDEX count=1` / `ROW count=1`), then gated on
`scripts/verify-followup-docs.py --date 2026-12-03 --prev-date 2026-12-02 --expected-bytes 100873`.
Pre-follow-up preflight read `Modified: 3, New: 1, Deleted: 0` (SKILL.md, dated-runs-index.md,
method-b-practice-notes.md + this note; no cron tick in between).
