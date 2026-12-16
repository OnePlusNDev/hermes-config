# demo-pm backup run — 2026-12-16

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**.
Main commit: `c559c88e010b053f221749fd55d62118bd0f0de8` (parent `8f4852969793`)
URL: https://github.com/OnePlusNDev/hermes-config/commit/c559c88e010b053f221749fd55d62118bd0f0de8
Diff: **7 M, 0 A, 0 D**.

## Pre-flight
- Guarded runner printed **`GUARD: login=OnePlusNDev push=true script=gh-api-standalone-subtree-backup.py`**;
  no re-auth, no blob 404.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`,
  `tester-01` (post-push blob split: .gitignore 1, demo-dev 5, demo-pm 325, demo-tester 8, tester-01 5).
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
M  demo-pm/skills/devops/hermes-profile-backup/scripts/count-diff-lines-per-file.py
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/phantom-archive-target.md
```
Characterized against pre-push HEAD `8f4852969793` with `scripts/characterize-diff-vs-prev-head.py`
(clean first run, exit 0) and per-file counts computed with `scripts/count-diff-lines-per-file.py`:
`jobs.json` +10/-10, `MEMORY.md` +1/-1, `USER.md` +1/-1, `ARCHIVE.md` +9/-0,
`network-flakiness-and-verify-tooling.md` +43/-0, `count-diff-lines-per-file.py` +27/-5,
`phantom-archive-target.md` +2/-1 (**TOTAL 7 files, +93/-18**; equality holds:
`TOTAL files == preflight Modified` = 7).

- **4 routine runtime churn** (numbers re-read from the uploaded blobs): task-polling `completed`
  8402 -> **8450** (+48), config-backup 176 -> **177**, memory-cleanup 176 -> **177**, `updated_at`
  2026-12-16T20:02:06.921457+08:00; `last_status: ok` for all three (`last_run_at` task-polling
  2026-12-16T20:02:06.918473, config-backup 2026-12-15T20:22:31.370897, memory-cleanup
  2026-12-15T21:02:26.664830); `MEMORY.md` / `USER.md` header 2026-12-14 -> **2026-12-15**;
  `ARCHIVE.md` +9 = the 12-15 cleanup bullets: `:9178` offline on first probe -> launcher start ->
  poll1 `000` empty body, **poll2 `000` yet `/tmp/h9178_p2.json` already held a healthy body
  (stale-body trap: judge by status code)** -> **poll3 `200 healthy` (~30 s, warm pg0)**; banks
  `demo-pm-memory` 52 facts, `last_document_at` 2026-12-03; consolidation op
  `6756a8e5-b85f-42a7-87bc-30e9caf935e5` `completed` **+329.4 ms** (13:00:58.715 -> .045), `deduplicated=false`,
  52 nodes / 1,150 links / 3 documents unchanged, `operations_by_status.completed` 141 -> **142**;
  two reflect passes (primary **118,639 / 6,261** -> disambig **117,990 / 5,634**, verdict
  「有，但有且仅有 1 处确凿、1 处需复核的内容性过期」 — still the 06-17 pair: `--daemon --idle-timeout 86400`
  and z.ai GLM / `api.z.ai` route); **no PATCH (ninth consecutive phantom-target day)**, 52/52
  `state=valid`, `z.ai` / `GLM` / `api.z.ai` **0**, `86400` = **3**, `10014` = **2**, sorted-id
  SHA1[:12] `acca75296155` (fourth identical day); sessions **8,777 / 4,330 / 7,276** vs
  8,727 / 4,282 / 7,228 (+50 / +48 / +48, off the modal +50 shape — recorded, not inferred).
- **3 carry-over doc edits** since the 12-15 push: `network-flakiness-and-verify-tooling.md` +43
  (new §8: characterize probe dying on its LAST file made `count-diff-lines-per-file.py` print
  a misleading `+0/-0`; per-file contents-API fallback + empty-prev-file trap; new §9: `jobs.json`
  re-dirties between attempt 1 and the 422 re-run); `count-diff-lines-per-file.py` +27/-5
  (implements the FAILED-FETCH GUARD — no-hunk section tagged, WARN + exit 1);
  `phantom-archive-target.md` +2/-1 (status 2026-12-14 -> **2026-12-15**, 10 -> **11** consecutive
  0-archive runs, adds 12-15 table row).

## Preflight
- Local files (after excludes): **325**; preflight remote HEAD `a71abce48f48`, 344 total repo blobs
- Preflight diff: `Modified: 7, New: 0, Deleted: 0` — **no new exclude gaps**; no `D` set, so no
  curator-archive verification needed this run.
- Token scan on upload candidates: **CLEAN - no full token patterns**.
- HEAD history: preflight read `a71abce48f48`; a sibling advanced the ref to `8f4852969793` before
  Step 2 (same 7 M / 0 A / 0 D) — sibling landed BEFORE the blob phase, so Step 2 re-parented onto
  it and Step 7 had nothing to collide with (the benign case noted in `run-backup-with-guard.sh`).

## Execution notes
- Step 2 HEAD `8f4852969793` (344 blobs), 7 blobs uploaded, subtree
  `21b2c02e38c45ab820257e01ff02ea1664e690f4`, top tree `ade3bff915f9ec87c273190330d57a09aeb8486a`,
  commit `c559c88e010b`, ref PATCH first-try.
- **0 of 1 re-run budget spent**.

## Post-push remote verification
- Remote HEAD `c559c88e010b`; total blobs **344**, `demo-pm` blobs = **325** (== local file count 325);
  by top dir: demo-pm 325, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1 -> siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check -> **NONE**; temp/diagnostic script check -> **NONE**
- `scripts/post-push-verify.py` -> **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + `dated-runs-index.md` bullet + `method-b-practice-notes.md` table row (written by
`scripts/append-run-note-docs.py`, expect `INDEX count=1` / `ROW count=1`) + SKILL.md `latest:`
pointer `2026-12-15` -> `2026-12-16` (same-length swap; SKILL.md 101,004 B before and after).
Gated on `scripts/verify-followup-docs.py --date 2026-12-16 --prev-date 2026-12-15
--expected-bytes 101004`.
