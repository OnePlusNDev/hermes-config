# demo-pm backup run — 2026-11-30

## Result
**Method B (standalone subtree, no clone)** — main commit FIRST-TRY, 0 aborts (no 422 race).
Main commit: `2885085c155258ed90d8f67e66e082d4a3bbf1c1`
URL: https://github.com/OnePlusNDev/hermes-config/commit/2885085c155258ed90d8f67e66e082d4a3bbf1c1
Diff against preflight HEAD `4787b035fc29`: **8 M, 0 A, 0 D**.

## Pre-flight
- `gh api user` → **`OnePlusNDev`** (`push=true`) on the FIRST probe — **no keyring flip**
  (record stays at 21; 11-29 logged the 21st). No `gh auth switch` needed, no blob 404.
- Repo root confirms target: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9]{20,}` → **0** matches;
  non-empty `api_key: '...'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is a comment (line 695)
  → **no plaintext key found, no `key_env` replacement needed** (config.yaml unchanged:
  remote blob 17,021 bytes / 16,835 chars — the usual CJK-comment discrepancy).
- `.env` excluded, never uploaded; no `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (8 M, 0 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-backup/references/tooling-gotchas-and-patch-anchoring.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 4787b035fc29` (read-only, pre-push
run) — `MODIFIED 8 / ADDED 0 / DELETED 0`, matching preflight exactly. Per-file: `jobs.json`
+10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +11/-0, `demo-pm-github-api/SKILL.md`
+5/-0, `skill-md-at-cap.md` +18/-0, `tooling-gotchas-and-patch-anchoring.md` +10/-0,
`cleanup-run-endpoints-and-counts.md` +14/-0.

- **3 routine runtime churn + 1 archive row** (numbers re-read from the uploaded remote blobs) —
  task-polling `completed` 7635→**7683** (+48), config-backup 160→**161** (`last_run_at`
  2026-11-29T20:04:35.117767, `last_status: ok`), memory-cleanup 160→**161** (`last_run_at`
  2026-11-29T21:03:39.594852, `last_status: ok`), `updated_at`
  2026-11-30T20:00:58.448290; `MEMORY.md` / `USER.md` header 2026-11-28 → **2026-11-29**;
  `ARCHIVE.md` = the 11-29 21:0x cleanup (+11 lines) — op `3e4479f3-c5d4-47c1-8767-ad0803307c30`
  **+289.6 ms**, `operations_by_status.completed` 118→**119**, `total_nodes 48 / total_links 1228`
  unchanged (no-op dedupe), primary **98,566 / 6,660** with the wording gate **38th consecutive**
  (a shape with no prior analogue: the verdict table's first row is fully AFFIRMATIVE
  「过期事实（>30 天）| 有，且是最大隐患」 + date-conditional 「若今天已晚于 2026-07-17 …」 +
  处置建议，so the disambiguation pass was the only thing that ruled it back), disambig
  **312,486 / 8,306** → 「无内容性过期事实」 (11-row per-category table; `secret 10014` /
  Scheduler `99991672` / the 06-14 deepseek switch re-cast as 快照 / 条件式 / 变更日志),
  **no stale-body trap** (poll 1 and 2 `000` with an empty body, healthy poll 3 ~20–30 s, warm pg0),
  sessions **7,978 / 3,532 / 6,478** vs 7,928 / 3,480 / 6,428 → deltas **+50 / +52 / +50**, the
  first departure from the exact-+50 shape in nine runs (log, do not infer).
- **4 carry-over doc edits** made since the 11-29 push: `demo-pm-github-api/SKILL.md` +5 (three
  11-30 triage rounds all `[SILENT]` + two new traps: `json.dumps(d[:12])` on a list slices 12
  *issue objects*, not characters; comparing raw bytes to the literal `"[\\n\\n]"` never matches a
  real `'[\n\n]'` file → judge with `json.load() == []`); `skill-md-at-cap.md` +18 (**10th
  occurrence** — skip the `/tmp` unwrap entirely: `search_files(pattern='^## |…',
  path=<SKILL.md>, output_mode='content')` maps headings straight off the on-disk file, then
  `read_file(offset=…, limit=500)` pages it; 2 calls, no artifact); `tooling-gotchas-and-patch-anchoring.md`
  +10 (the partial-view `_warning` on a successful same-length bump is benign; `grep -n "latest:"`
  also returns non-dated hits so the anchor needs the date *plus* its clause);
  `cleanup-run-endpoints-and-counts.md` +14 (11-29 reflect row + the "fully affirmative first pass
  is a confirmed shape" note).

## Preflight
- Local files (after excludes): **310**; preflight remote HEAD `4787b035fc29`, 329 blobs
  (310 `demo-pm` + 19 sibling/.gitignore)
- Preflight diff: `Modified: 8, New: 0, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**

## Execution notes
- Remote HEAD was `4787b035fc29` at preflight AND at Step 2, and it is the **parent of the backup
  commit** → nothing landed in between, **no ref-PATCH 422 race**; ref PATCH succeeded first try.
- 8 blobs uploaded, subtree `819e922c8d2f53ff079485342fbac24b0cd74fd0`, top tree
  `0dd67b297d016961e7f17429e18e083d856be4a2`, commit + ref in one clean pass. The `mkdtemp`
  payload fix held; no network flakiness through the main commit (the follow-up is a second full
  push — see the closing assertion below).
- Closing assertion: after this follow-up lands, the preflight must read
  `Modified: 0, New: 0, Deleted: 0` (the only proof the follow-up's ref PATCH landed).

## Post-push remote verification
- Remote HEAD `2885085c1552`; total blobs **329**, `demo-pm` blobs = **310** (== local file count
  310); by top dir: demo-pm 310, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1 → siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) → **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) → **NONE**
- `scripts/post-push-verify.py` → **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer
`2026-11-29` → `2026-11-30` (same-length swap; SKILL.md measured 100,877 B, at cap),
pushed with the same standalone-subtree script. Bullet and row written by
`scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`).
Pre-follow-up preflight expected `Modified: 3, New: 1, Deleted: 0` (+ `jobs.json` if a cron tick
dirtied it again); the closing preflight must read `0/0/0`.
