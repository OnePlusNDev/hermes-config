# demo-pm backup run — 2026-11-29

## Result
**Method B (standalone subtree, no clone)** — main commit FIRST-TRY, 0 aborts (no 422 race).
Main commit: `a7acd45d5ecbbeec5efe7cab5471fb5cadaec61e`
URL: https://github.com/OnePlusNDev/hermes-config/commit/a7acd45d5ecbbeec5efe7cab5471fb5cadaec61e
Diff against preflight HEAD `e6bb2fe42534`: **9 M, 0 A, 0 D**.

## Pre-flight
- `gh api user` → **`OnePlusNTester`** (`push=false`) → `unset GITHUB_TOKEN` +
  `gh auth switch --user OnePlusNDev` → re-probe **`OnePlusNDev` / `push=true`**.
  **21st keyring flip in the record** (11-28 logged the 20th); no blob 404.
- Repo root confirms target: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`, `tester-01`.
- config.yaml plaintext scan (task-mandated): `sk-[A-Za-z0-9_-]{20,}` → **0** matches;
  non-empty `api_key: '...'` → **0** matches; all **15** `api_key:` lines are `''`; the only
  `key_env` occurrence is a comment (line 695)
  → **no plaintext key found, no `key_env` replacement needed** (config.yaml unchanged:
  remote blob 17,021 bytes / 16,835 chars — the usual CJK-comment discrepancy).
- `.env` excluded, never uploaded; no `auth.json` / `auth.lock` / `state.db*` in tree.

## Diff (9 M, 0 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/skill-md-at-cap.md
M  demo-pm/skills/devops/hermes-profile-backup/templates/run-note-template.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/SKILL.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
```
Characterized with `scripts/characterize-diff-post-push.py e6bb2fe42534` (read-only; the push had
already landed; the script was handed the **preflight** HEAD, not the new commit — passing the
just-pushed SHA prints 0/0/0, a wrong base). Per-file: `jobs.json` +10/-10, `MEMORY.md` +1/-1,
`USER.md` +1/-1, `ARCHIVE.md` +11/-0, `demo-pm-github-api/SKILL.md` +4/-0, `skill-md-at-cap.md`
+27/-0, `run-note-template.md` +19/-1, `diagnostics/SKILL.md` +1/-1,
`cleanup-run-endpoints-and-counts.md` +23/-0. Summary `MODIFIED 9 / ADDED 0 / DELETED 0`, matching
the preflight exactly.

- **4 routine runtime churn** (numbers re-read from the uploaded remote blobs) — task-polling
  `completed` 7587→**7635** (+48), config-backup 159→**160** (`last_run_at`
  2026-11-28T20:04:44.146822, `last_status: ok`), memory-cleanup 159→**160** (`last_run_at`
  2026-11-28T21:02:33.151500, `last_status: ok`), `updated_at` 2026-11-29T20:01:05.085527;
  `MEMORY.md` / `USER.md` header 2026-11-27 → **2026-11-28**; `ARCHIVE.md` = the 11-28 21:0x
  cleanup (+11 lines) — op `97d39472-1282-4e93-bc95-a3044884574b` **+49.8 ms**,
  `operations_by_status.completed` 116→**117**, `total_nodes 48 / total_links 1228` unchanged
  (no-op dedupe), primary **123,078 / 5,585** with the wording gate **37th consecutive**
  (「30天以上过期事实 | 无（前提见下方「时间基准」说明）」 table row + date-conditional note +
  a standalone 「应归档 / 应标记为已解决的『状态快照』」4-class section), disambig
  **249,125 / 5,843** → 「无内容性过期事实」, **no stale-body trap** (poll 1 `200` healthy ~10-12 s,
  warm pg0), sessions **7,928 / 3,480 / 6,428** vs 7,878 / 3,432 / 6,378 (all three +50 again —
  eighth consecutive +50 tick; recorded, not to be read as monotone).
- **5 carry-over doc edits** made since the 11-28 push: `demo-pm-github-api/SKILL.md` +4 (11-28
  third round + two 11-29 triage rounds, all `[SILENT]`; new `$BASE/../rate_limit` relative-path
  404 note — curl does not normalize paths); `skill-md-at-cap.md` +27 (**9th occurrence** — the
  line-10 blockquote "Load THIS skill FIRST" is what triggers `skill_view`, 31 lines above the
  line-41 warning, so the causal one wins; cheapest recovery = inline `python3 -c` unwrap to
  `/tmp`, then `read_file` paging); `run-note-template.md` +19/-1 (`characterize-diff-post-push.py`
  needs the PRE-push SHA; `cron/jobs.json` counters must be read with `grep -n '"completed"'` —
  neither `stats` nor `state` is a dict); `diagnostics/SKILL.md` +1/-1 (one long line swap);
  `cleanup-run-endpoints-and-counts.md` +23 (11-28 reflect row + new "retrieval-layer saturation"
  section: semantic filtering collapsing to the same 18-observation set is a retrieval-health
  finding, distinct from redundancy %).

## Preflight
- Local files (after excludes): **309**; preflight remote HEAD `e6bb2fe42534`, 328 blobs
- Preflight diff: `Modified: 9, New: 0, Deleted: 0` — **no new exclude gaps**
- Token scan on upload candidates: **CLEAN - no full token patterns**

## Execution notes
- Remote HEAD was `e6bb2fe42534` at preflight AND at Step 2, and it is the **parent of the backup
  commit** → nothing landed in between, **no ref-PATCH 422 race**; ref PATCH succeeded first try.
- 9 blobs uploaded, subtree `776b314453173633ab6d3c65b9be10a1329e5ba2`, top tree
  `c4e1fdb2350cb9a0a133435b65b6c019fe7938e6`, commit + ref in one clean pass.
  The `mkdtemp` payload fix held; no network flakiness through the main commit (the follow-up is a
  second full push — see the closing assertion below).
- Closing assertion: after this follow-up lands, the preflight must read
  `Modified: 0, New: 0, Deleted: 0` (the only proof the follow-up's ref PATCH landed).

## Post-push remote verification
- Remote HEAD `a7acd45d5ecb`; total blobs **328**, `demo-pm` blobs = **309** (== local file count
  309); by top dir: demo-pm 309, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1 → siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
- Sensitive-path leak check (`.env`, `auth.json`, `auth.lock`, `state.db*`, `processes.json`,
  `bin/tirith`, `/home/`, `/.local/`, `response_store.db`, `.hermes_history`) → **NONE**
- Temp/diagnostic script check (`.tmp_*`, `tmp_triage/`, `pm_health*`, `gh_health*`,
  `healthcheck_*`, `get_token`, `__pycache__`) → **NONE**
- `scripts/post-push-verify.py` → **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer
`2026-11-28` → `2026-11-29` (same-length swap; SKILL.md measured 100,877 B, at cap),
pushed with the same standalone-subtree script. Bullet and row written by
`scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`).
Pre-follow-up preflight expected `Modified: 2, New: 1, Deleted: 0` (+ `jobs.json` if a cron tick
dirtied it again); the closing preflight must read `0/0/0`.
