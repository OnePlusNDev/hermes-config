# demo-pm backup run — 2026-12-14

## Result
**Method B (standalone subtree, no clone)** — main commit **FIRST-TRY, 0 aborts (no 422 race)**.
Main commit: `2a22e0e7485fb5f396f7d357a1813e5a5518c270` (parent `65d584b227f6`)
URL: https://github.com/OnePlusNDev/hermes-config/commit/2a22e0e7485fb5f396f7d357a1813e5a5518c270
Diff: **15 M, 1 A, 0 D** (15 modified files, 1 new file, 0 deletions).
Extra commit: `843ba6880ec2` — repo-root `.gitignore` sync (`**/ghwrap.sh`).

## Pre-flight
- Guarded runner printed **`GUARD: login=OnePlusNDev push=true script=gh-api-standalone-subtree-backup.py`**
  on the successful call; earlier probe `gh api user` already read `OnePlusNDev` — **no switch needed**
  (third consecutive no-flip opener); no blob 404.
- **Network outage (new, resolved)**: at 20:0x ALL HTTPS egress failed (`curl (35) SSL_ERROR_SYSCALL`
  on api.github.com / github.com / example.com; `gh api user` → `EOF`; first guard call exited 9 with
  `GUARD: login=` empty — NOT a keyring flip). TCP connected (laddr 198.18.0.1 = TUN fake-IP), TLS
  handshake cut; Clash Verge / verge-mihomo was running. 6×15 s curl probe came back `200` on try 6;
  the guard call immediately after succeeded. Preflight also hit one transient `gh api` EOF before that.
- Repo root siblings intact before and after: `.gitignore`, `demo-dev`, `demo-pm`, `demo-tester`,
  `tester-01`.
- **config.yaml plaintext scan (task-mandated, done BEFORE any upload):**
  `sk-[A-Za-z0-9_-]{8,}` -> **0** matches; `api_key:` lines -> **15**, all `''`
  (non-empty quoted or bare value -> **0**); only `key_env` occurrence is the doc comment at
  line 695 -> **no plaintext key found, no `key_env` replacement needed**; `config.yaml` is not in
  the diff (blob unchanged, 17,021 B / 16,835 chars).
- `.env` (296 B; `GITHUB_USERNAME`, `GITHUB_EMAIL`, `GITHUB_TOKEN`, `GATEWAY_PORT`, `AGENT_NAME`,
  `AGENT_ROLE`, `DEEPSEEK_API_KEY`, `TERMINAL_ENV`) excluded, never uploaded; no `auth.json` /
  `auth.lock` / `state.db*` in the tree.
- **EXCLUDE gap found and closed: `ghwrap.sh`** — new root-level file (271 B, created 08:30 today,
  mode 100755) that reads `GITHUB_TOKEN` from `.env` via the split-token trick and `export GH_TOKEN`;
  preflight flagged it as `A demo-pm/ghwrap.sh`. Same class as `get_token.sh` (root `.sh` that reads
  `.env` and extracts a token) -> excluded in all four scripts' `EXCLUDE_NAMES` (`preflight-backup-scan.py`,
  `characterize-diff-vs-prev-head.py`, `gh-api-standalone-backup.py`, `gh-api-standalone-subtree-backup.py`),
  `post-push-verify.py` `TEMP_PAT` (`ghwrap`), `templates/gitignore-template.txt` (`**/ghwrap.sh`),
  `references/method-a-rsync-excludes.md` (`--exclude 'ghwrap.sh'`), SKILL.md get_token bullet, and the
  live repo `.gitignore` (separate commit `843ba6880ec2`). Local file count 324 -> 323 after the patch.

## Diff (15 M, 1 A, 0 D)
```
M  demo-pm/cron/jobs.json
M  demo-pm/memories/MEMORY.md
M  demo-pm/memories/USER.md
M  demo-pm/memories/archive/ARCHIVE.md
M  demo-pm/skills/devops/demo-pm-github-api/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/SKILL.md
M  demo-pm/skills/devops/hermes-profile-backup/references/method-a-rsync-excludes.md
M  demo-pm/skills/devops/hermes-profile-backup/scripts/characterize-diff-vs-prev-head.py
M  demo-pm/skills/devops/hermes-profile-backup/scripts/gh-api-standalone-backup.py
M  demo-pm/skills/devops/hermes-profile-backup/scripts/gh-api-standalone-subtree-backup.py
M  demo-pm/skills/devops/hermes-profile-backup/scripts/post-push-verify.py
M  demo-pm/skills/devops/hermes-profile-backup/scripts/preflight-backup-scan.py
M  demo-pm/skills/devops/hermes-profile-backup/scripts/run-backup-with-guard.sh
M  demo-pm/skills/devops/hermes-profile-backup/templates/gitignore-template.txt
M  demo-pm/skills/devops/hermes-profile-diagnostics/references/cleanup-run-endpoints-and-counts.md
A  demo-pm/skills/devops/hermes-profile-backup/references/skill-maintenance-write-limits.md
```
Characterized with `scripts/characterize-diff-vs-prev-head.py 65d584b227f6` (read-only, redirected
to `/tmp/chardiff_20261214.log`; two transient gh-api EOFs, third attempt exit 0); per-file counts
COMPUTED with `scripts/count-diff-lines-per-file.py`: `jobs.json` +10/-10, `MEMORY.md` +1/-1,
`USER.md` +1/-1, `ARCHIVE.md` +6/-0, `demo-pm-github-api/SKILL.md` +2/-0,
`hermes-profile-backup/SKILL.md` +2/-2, `method-a-rsync-excludes.md` +1/-0,
`characterize-diff-vs-prev-head.py` +1/-1, `gh-api-standalone-backup.py` +1/-0,
`gh-api-standalone-subtree-backup.py` +1/-1, `post-push-verify.py` +1/-1,
`preflight-backup-scan.py` +1/-1, `run-backup-with-guard.sh` +12/-0,
`gitignore-template.txt` +1/-0, `cleanup-run-endpoints-and-counts.md` +14/-0
(**TOTAL 15 files, +55/-18** — equality holds: `TOTAL files == preflight Modified` = 15, and
`Modified + New` = 16 = paths listed; the `A` file has no hunks).

- **4 routine runtime churn** (numbers re-read from the uploaded blobs): task-polling `completed`
  8306 -> **8354** (+48), config-backup 174 -> **175**, memory-cleanup 174 -> **175**, `updated_at`
  2026-12-14T20:02:27.375692+08:00; `last_status: ok` for all three (`last_run_at` task-polling
  2026-12-14T20:02:27.374417, config-backup 2026-12-13T20:11:06.013342, memory-cleanup
  2026-12-13T21:04:31.552786); `MEMORY.md` / `USER.md` header 2026-12-12 -> **2026-12-13**;
  `ARCHIVE.md` +6 = the 12-13 cleanup bullets (appended under the `## 2026-12-12` heading): daemon
  `:9178` offline on first probe (only global `:8888` serving demo-dev/active/hermes) -> launcher
  poll1/poll2 `000` with stale healthy bodies, poll3 no file, **poll4 `200 healthy` (~40 s, warm
  pg0)**; consolidation op `5330ccfb-94be-4e53-b3ee-42514dbe82a5` `completed` **+225 ms**
  (13:02:34.468 -> .693), `deduplicated=false`, 52 units / 1,150 links / 3 documents unchanged,
  `operations_by_status.completed` 139 -> **140**; primary **47,830 / 5,832** (first below the 50 K
  baseline) -> disambig **115,494 / 7,082** 「无内容性过期事实」; 52/52 `state=valid`, `z.ai` / `GLM` /
  `api.z.ai` **0**, `86400` = **3**, `10014` = **2**, sorted-id SHA1[:12] `acca75296155` (identical
  to 12-12) -> no PATCH; sessions **8,677 / 4,232 / 7,178** = +50 each vs 8,627 / 4,182 / 7,128.
- **3 carry-over doc edits** since the 12-13 push: `demo-pm-github-api/SKILL.md` +2 (two 12-14
  triage rounds 02:30 & 05:01, both `VERDICT: SILENT`); `cleanup-run-endpoints-and-counts.md` +14
  (the 12-13 reflect row: ninth phantom-target day, id digest byte-identical -> one grep enough);
  `run-backup-with-guard.sh` +12 (the 12-13 preflight-vs-Step-2 head predicate comment).
- **7 EXCLUDE-gap fix files + 1 SKILL.md edit** (this run): the `ghwrap.sh` exclusion above.
- **1 new file**: `references/skill-maintenance-write-limits.md` (skill_manage refuses ANY file
  over 100,000 chars — new prose goes to a new small `references/<topic>.md`; legitimately-new skill
  doc, NOT EXCLUDE drift).

## Preflight
- Local files (after excludes): **323**; preflight remote HEAD `65d584b227f6`, 341 total repo blobs
  (322 demo-pm blobs)
- Preflight diff: `Modified: 15, New: 1, Deleted: 0` — **no new exclude gaps after the fix**; no `D`
  set, so no curator-archive verification needed this run.
- Token scan on upload candidates: **CLEAN - no full token patterns**.
- HEAD history: first preflight read `a1b508848771`; a sibling advanced the ref to `65d584b227f6`
  before the second preflight (identical 15 M / 1 A / 0 D after the exclude fix), and Step 2 read
  `65d584b227f6` — preflight and Step 2 agree, no preflight->Step-2 divergence.

## Execution notes
- Step 2 HEAD `65d584b227f6` (341 blobs) stayed through Step 7 -> **no ref-PATCH 422 race**;
  16 blobs uploaded, subtree `63158833d81bec293a0f125bcf1e8c1c97d29d0c`, top tree
  `88ecd5b8fef84ab4b9af78d0bc99f55c3657a564`, commit `2a22e0e7485f`, ref PATCH first-try.
- **0 of 1 re-run budget spent**; the only failure was the transport outage before the guard could
  read `gh api user` (no API mutation had happened).
- Extra `.gitignore` commit `843ba6880ec2` landed between main and follow-up (base_tree preserves
  everything else; the follow-up copies the new `.gitignore` forward).

## Post-push remote verification
- Remote HEAD at verification `2a22e0e7485f`; total blobs **342**, `demo-pm` blobs = **323** (== local
  file count 323); by top dir: demo-pm 323, demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1
  -> siblings intact
- Remote `demo-pm/config.yaml`: **0** `sk-` matches; `api_key` lines = **15**, non-empty = **0**
  (16,835 chars / 17,021 bytes)
- Sensitive-path leak check -> **NONE**; temp/diagnostic script check -> **NONE** (ghwrap now covered)
- `scripts/post-push-verify.py` -> **ALL CHECKS PASS** on the first execution.

## Follow-up commit (this session)
Run note + index bullet + practice-notes table row + SKILL.md `latest:` pointer `2026-12-13` ->
`2026-12-14` (plus the ghwrap exclude-list line; SKILL.md now 101,004 B, expected-bytes omitted).
Pushed with the same standalone-subtree script via `scripts/run-backup-with-guard.sh`. Bullet and
row written by `scripts/append-run-note-docs.py` (expect `INDEX count=1` / `ROW count=1`), then
gated on `scripts/verify-followup-docs.py --date 2026-12-14 --prev-date 2026-12-13`.
