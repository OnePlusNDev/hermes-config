# demo-pm backup run — 2026-12-15

## Result
**Method B (standalone subtree, no clone)** — main commit landed on attempt 2 after **one budgeted re-run**
(attempt 1 hit the ref-PATCH 422 race; attempt 2 ref PATCH first-try).
Main commit: `9e98a2d289299432d27fc6d1c4b8e87b7244ef78` (parent `b377085dbefb`)
URL: https://github.com/OnePlusNDev/hermes-config/commit/9e98a2d289299432d27fc6d1c4b8e87b7244ef78
Diff: **7 M, 0 A, 0 D**.

## Pre-flight
- Guarded runner printed **`GUARD: login=OnePlusNDev push=true script=gh-api-standalone-subtree-backup.py`**
  on both calls; no re-auth, no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`,
  `tester-01` (post-push blob split: .gitignore 1, demo-dev 5, demo-pm 324, demo-tester 8, tester-01 5).
- **config.yaml plaintext scan (task-mandated, done BEFORE any upload):**
  `sk-[A-Za-z0-9_-]{8,}` -> **0** matches; `api_key:` lines -> **15**, all `''`
  (non-empty quoted or bare value -> **0**); only `key_env` occurrence is the doc comment at
  line 695 -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` is not in
  the diff (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no `auth.json` /
  `auth.lock` / `state.db*` in the tree.

## Diff (7 M, 0 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/hermes-profile-backup/references/network-flakiness-and-verify-tooling.md
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/phantom-archive-target.md
M  demo-pm/skills/devops/hindsight-daemon-recovery/SKILL.md
```
Characterized against pre-push HEAD `ce5c1dc06dd2` with `scripts/characterize-diff-vs-prev-head.py`
(transient gh EOFs: run 1 died on the LAST file's blob, runs 2/3 died on the tree fetch; that file's
blob was fetched via `contents/...?ref=ce5c1dc06dd2` and diffed locally). Per-file counts COMPUTED
with `scripts/count-diff-lines-per-file.py` on the 6-file log, plus the 7th diffed by hand:
`jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +6/-0,
`network-flakiness-and-verify-tooling.md` +41/-0, `phantom-archive-target.md` +3/-1,
`hindsight-daemon-recovery/SKILL.md` +1/-0 (**TOTAL 7 files, +63/-13**; equality holds:
`TOTAL files == preflight Modified` = 7).

- **4 routine runtime churn** (numbers re-read from the uploaded blobs): task-polling `completed`
  8354 -> **8402** (+48), config-backup 175 -> **176**, memory-cleanup 175 -> **176**, `updated_at`
  2026-12-15T20:03:35.496238+08:00; `last_status: ok` for all three (`last_run_at` task-polling
  2026-12-15T20:03:35.494719, config-backup 2026-12-14T20:18:37.443598, memory-cleanup
  2026-12-14T21:06:48.872074); `MEMORY.md` / `USER.md` header 2026-12-13 -> **2026-12-14**;
  `ARCHIVE.md` +6 = the 12-14 cleanup bullets: `:9178` offline on first probe -> launcher's first
  pull at 21:01:39 hit a **tiktoken `cl100k_base` SSL failure** (9178 child exited, wrapper hung) ->
  kill + restart 21:04:20 -> poll1/poll2 `000`, **poll3 `200 healthy` (~20 s, warm pg0)**;
  consolidation op `81bf1d3c-d704-485a-bd5f-cd426f0be891` `completed` **+19.7 ms**
  (13:04:56.999 -> .019), `deduplicated=false`, 52 units / 1,150 links / 3 documents unchanged,
  `operations_by_status.completed` 140 -> **141**; two reflect passes (primary **78,975 / 6,370** ->
  disambig **119,007 / 7,121**, verdict「有，但只有 2 条子断言属于内容性失效」still the 06-17
  snapshot `--idle-timeout 86400` + z.ai GLM items); 52/52 `state=valid`, `z.ai`/`GLM`/`api.z.ai`
  **0**, `86400` = **3**, `10014` = **2**, sorted-id SHA1[:12] `acca75296155` (third identical day)
  -> no PATCH; sessions **8,727 / 4,282 / 7,228** = +50 each vs 8,677 / 4,232 / 7,178.
- **3 carry-over doc edits** since the 12-14 note: `network-flakiness-and-verify-tooling.md` +41
  (new §7: all-HTTPS egress outage — empty `GUARD: login=` is transport not a keyring flip,
  `gh auth status` keyring-invalid noise, bounded curl recovery probe, retry-loop advice);
  `phantom-archive-target.md` +3/-1 (status 2026-12-12 -> **2026-12-14**, 8 -> **10** consecutive
  0-archive runs, adds 12-13 and 12-14 table rows);
  `hindsight-daemon-recovery/SKILL.md` +1/-0 (new pitfall: tiktoken `cl100k_base` SSL download can
  kill a fresh start at stage 1).

## Preflight
- Local files (after excludes): **324**; preflight remote HEAD `ce5c1dc06dd2`, 343 total repo blobs
- Preflight diff: `Modified: 7, New: 0, Deleted: 0` — **no new exclude gaps**; no `D` set, so no
  curator-archive verification needed this run.
- Token scan on upload candidates: **CLEAN - no full token patterns**.

## Execution notes
- **Attempt 1**: Step 2 read `ce5c1dc06dd2` (343 blobs), 7 blobs uploaded (`jobs.json` blob
  `3f8da872ecba`), Step 6 commit `762bcdb1ce1b`, **Step 7 FATAL 422 not a fast forward** — a sibling
  advanced the ref mid-blob-phase. Guard line still `login=OnePlusNDev push=true`.
- **Attempt 2 (the one budgeted re-run, same command)**: Step 2 read **`b377085dbefb`** (343 blobs);
  Step 3 the identical **7 M / 0 A / 0 D** set; 7 blobs uploaded — `jobs.json` re-dirtied between
  attempts so its blob changed `3f8da872ecba` -> `88a0f8de5123` (the other 6 blob SHAs identical);
  subtree `5ae9d0f113d7f94e4fe063f4b7d38784b07b173f`, top tree `7da42c81eb20733bed63e17862f22f8549a42804`,
  commit `9e98a2d28929`, ref PATCH first-try.
- **1 of 1 re-run budget spent**. Separate network flakiness after the push: `gh api` EOF/timeouts
  on the characterize probe and the remote-blob re-reads (retries with sleep got through; transport
  recovered on its own, no auth change). Closing preflight must read `Modified: 0, New: 0, Deleted: 0`.

## Post-push remote verification
- Remote HEAD `9e98a2d28929`; total blobs **343**, `demo-pm` blobs = **324** (== local file count 324);
  by top dir: demo-pm 324, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1 -> siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check -> **NONE**; temp/diagnostic script check -> **NONE**
- `scripts/post-push-verify.py` -> **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + `dated-runs-index.md` bullet + `method-b-practice-notes.md` table row (written by
`scripts/append-run-note-docs.py`, expect `INDEX count=1` / `ROW count=1`) + SKILL.md `latest:`
pointer `2026-12-14` -> `2026-12-15` (same-length swap; SKILL.md 101,004 B before and after).
Gated on `scripts/verify-followup-docs.py --date 2026-12-15 --prev-date 2026-12-14
--expected-bytes 101004`.
