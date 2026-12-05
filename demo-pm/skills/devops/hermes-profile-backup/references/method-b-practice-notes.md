# Method B practice notes (extracted from SKILL.md 2026-09-21 to free cap space)

## Why runs go straight to Method B (no clone attempt)

Practice note (extended through 2026-09-11): runs 09-01 → 09-11 all went
STRAIGHT to Method B standalone-subtree with NO clone attempt — the repo is
625+ blobs and git/libcurl transport has repeatedly timed out in cron mode,
while the script never needs a worktree and absorbs concurrent HEAD advances by
re-reading the remote ref.

## The one-plain-re-run rule for the ref-PATCH 422 race

The ref-PATCH HTTP 422 "Update is not a fast forward" recurs **intermittently**, not
uniformly: the early stretch 09-06→09-23 hit it on most runs, but the recent window is a
minority (2 of the last 9 - 10-06 and 10-09). The cause is always the same: **any**
concurrent sibling-profile backup advances `main` during the ~1-2 min blob phase - do NOT
assume one fixed culprit (observed siblings include demo-tester and demo-dev, 2026-10-09,
which landed HEAD `93d20c3d`->`46ee50cb3b58` at 12:01:26Z). A "clean" run is thus the
expected case; seeing a 422 is normal, not a signal that something else is wrong.

Budget exactly ONE plain re-run: blob SHAs are idempotent, so the re-run just
re-parents the identical commit on the fresh HEAD. Do NOT rebase, do NOT attempt
tree surgery, and do NOT treat it as a partial failure — the first run's blobs are
already uploaded.

### The ref PATCH can fail SILENTLY — the log just stops at Step 7

Verified 2026-11-03 (follow-up commit, first 422 in the follow-up rather than the main push):
the script printed Step 1–6 including `Commit: 6606dc9d2c85`, then `=== Step 7: updating ref ===`
and **nothing else** — no `Remote HEAD now:`, no `Done:`, no error text, and the process exited
normally (piped through `tee | tail`, so the shell reported `tail`'s status, not the script's).
`gh api .../git/refs/heads/main` showed a sibling `demo-dev` commit instead, whose parent was our
main commit: a non-fast-forward rejection in the exact window between Step 6 and Step 7.

Two shapes of the same silent failure exist, so do not rely on either signal:
- the log prints `Done:` and exits 0 while the ref was not moved (SKILL.md's closing-assertion note), **or**
- the log simply stops after `=== Step 7 ===` with no `Done:` line (this run).

**Always compare before writing the run note as clean:**

```bash
gh api repos/$OWNER/$REPO/git/refs/heads/main --jq '.object.sha'   # == the printed Commit: ?
```

If it differs, that is the 422 race, not a hang and not a lost commit — blob SHAs are
idempotent, so apply the one-plain-re-run rule (the re-run rebuilds the same tree on the fresh
HEAD). Never `git reset`, never re-upload "missing" blobs by hand.

**Ordering corollary for the run note.** The note itself ships *inside* the follow-up commit, so
the template's "do not claim cleanliness until the follow-up's `Done:` line is in hand" cannot be
satisfied literally. Do this instead: draft the note with a *verifiable-only* closing line
(`closing preflight must read Modified: 0, New: 0, Deleted: 0`) and no "follow-up was clean"
assertion; then push. If the race hits, patch the note + this table row **before** the re-run —
still one commit, no correction commit. Writing "follow-up first-try" up front and fixing it later
is what forces the extra doc-only commit the template warns about.

## Observed on recent runs

| Date | 422 race? | Notes |
|------|-----------|-------|
| 2026-09-17 | no | remote stable at 7a2b4e395427 through blob phase |
| 2026-09-18 | no | 232 D (curator archive) — see `curator-archive-churn-triage.md` |
| 2026-09-19 | no | remote stable at e18164653ec6 |
| 2026-09-20 | no | remote stable at 4aaad6fc05a2 |
| 2026-09-21 | no | remote advanced twice *between preflight and blob phase* (cf2cef12 → c82057b2 → 07eea1c3) via concurrent sibling backups, then stable through commit time |
| 2026-09-22 | no | remote stable at cdefeb1d36b0 through the blob phase |
| 2026-09-23 | **yes** | remote advanced `9c55330dae07` → `a37580dda96f` between blob phase and ref PATCH; absorbed by the budgeted single plain re-run (attempt 3 clean). Same run also hit a NEW failure mode — see "Shared /tmp payload namespace" below. |
| 2026-09-24 | no | **first-try, no aborts at all** — the 09-23 `mkdtemp` payload fix held (no shared-`/tmp` deletion). Remote advanced `6c156eb1e2c4` → `46c22a23e2e5` (sibling demo-dev backup, 12:00:45Z) **before** the script's own Step 2, then stayed stable through commit time. Also: gh active account was owner-active throughout (09-23's `OnePlusNTester` flip did NOT recur, and the pre-push re-check held) — a data point that the flip is intermittent, not systematic. Follow-up commit likewise absorbed a fresh remote advance (`e51452458970`) on its Step 2. Closing preflight `Modified: 0, New: 0, Deleted: 0`. |
| 2026-09-26 | n/a — **1 abort, account flip (not the 422 race)** | Pre-flight active gh user was **`zhangtbj`** (`push=false`) → switched to `OnePlusNDev`; attempt 1 then died at the FIRST blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)` — a re-check showed `zhangtbj` active again, i.e. the keyring race re-flipped the account *between the pre-flight switch and the blob POST* (~1 min). Second switch → clean attempt 2 (7 blobs, subtree `7b528200e686`, commit `3734ef8ff71b`, **ref PATCH first try — no 422 race**; remote stable at `03b61c6a6c89` through the blob phase). Lessons: (a) the check-TWICE rule needs to fire as late as possible — the flip won; (b) the flipper can be an account NOT in the previously-recorded set (new: `zhangtbj`), so never special-case a single "known bad" account. |
| 2026-09-27 | **yes** | remote advanced `8c5cb9e94229` → `b3d2005d4c11` (concurrent sibling backup) during the blob phase; the ref PATCH died `HTTP 422 non-fast-forward` on attempt 1 → absorbed by the budgeted **single plain re-run** (attempt 2 clean, identical 4 blobs + subtree `bd929bdcb45a`, remote stable at `b3d2005d4c11` through commit time). Gh active account was `OnePlusNDev` (owner, `push=true`) throughout — **no flip**; 09-26's mid-run `zhangtbj` re-flip did not recur. Confirms the 422 race is driven by sibling `main` advances, independent of account state. |
| 2026-09-28 | **yes** | remote advanced `c8a48bb08efa` → `77e69333f412` (concurrent sibling backup) during the blob phase; the ref PATCH died `HTTP 422 non-fast-forward` on attempt 1 → absorbed by the budgeted **single plain re-run** (attempt 2 clean, identical 9 blobs + subtree `7652d181b1d8`, remote stable at `77e69333f412` through commit time). Pre-flight active gh user was **`zhangtbj`** (`push=false`, the 09-26 flipper) → `gh auth switch --user OnePlusNDev` required before any blob POST; the flip did **not** recur mid-run this time, so the pre-flight switch held. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-09-29 | no | **1 abort — mid-run account flip** (NOT the 422 race): pre-flight active gh user was **`zhangtbj`** (`push=false`) → `gh auth switch --user OnePlusNDev`; the flip **recurred MID-RUN** — attempt 1 died at the FIRST blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)` (the documented "every blob-404 is an account flip" case) → second switch, clean re-run (blob SHAs idempotent, so the re-run costs nothing). Remote **stable at `cdcabbeb7545`** through commit time → no ref-PATCH 422 race. 5 blobs + subtree `eec00ef16904` + top tree `07e133c7e8c6` in one clean pass. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-09-30 | no | **first-try, 0 aborts** — pre-flight active gh user was **`zhangtbj`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip). Remote **stable at `6cdc630521ec`** from preflight through commit time (no sibling advance) → 8 blobs + subtree `52cb600c33b4` + top tree `1ad643b365c8` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-01 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip). Remote **stable at `1fcd2063e654`** from preflight through commit time (no sibling advance) → 6 blobs + subtree `06db308902a5` + top tree `fac92ca2ab39` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-03 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote **stable at `5b541e866d54`** from preflight through commit time (no sibling advance) → 8 blobs + subtree `874cf6a84a11` + top tree `102a5bd05ee7` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-03 (2nd, 20:00) | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip). Remote **stable at `0377a76d082e`** from preflight through commit time (no sibling advance) → 2 blobs + subtree `96e0c79d5df4` + top tree `49d822cb7ed9` in one clean pass, **no ref-PATCH 422 race**. The 2 `D` = genuine local skill removals (apple/apple-notes, software-development/systematic-debugging). No network flakiness; the `mkdtemp` payload fix held. **First same-day repeat run** → run note uses the `YYYYMMDDb` suffix. |
| 2026-10-04 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote **stable at `7f5418a4ef91`** from preflight through commit time (no sibling advance) → 4 blobs + subtree `b3502ed58de2` + top tree `6c237a8753a4` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-05 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote **stable at `b59147ff4803`** from preflight through commit time (no sibling advance) → 4 blobs + subtree `406e5ac8db02` + top tree `919563bb1650` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-06 | **yes** | remote advanced `08d2e00d49ea` → `c332a3c5a980` (concurrent sibling backup) during the blob phase; attempt 1's ref PATCH died `HTTP 422 non-fast-forward` → absorbed by the budgeted **single plain re-run** (attempt 2 clean, identical 6 blobs + subtree `7aa4284ef2bf`, remote stable at `c332a3c5a980` through commit time). Pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev` (re-checked immediately pre-run, held, no mid-run flip). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-07 | no | **first-try, 0 aborts** — pre-flight active gh user was **`JungleAssistant`** (`push=false`, a **NEW flipper account**) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote advanced `4cbcf4355bf9` → `79032de7d9e8` (concurrent sibling backup) *before* the script's own Step 2, then stayed **stable at `79032de7d9e8`** through commit time → 4 blobs + subtree `ef0a2e79644c` + top tree `9cb9d858a3fb` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-08 | no | **first-try, 0 aborts** — pre-flight active gh user was **`zhangtbj`** (`push=false`, a known flipper) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `292113d1acc2`** from preflight through commit time (no sibling advance) → 3 blobs + subtree `8f40df208898` + top tree `559f668c4352` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-09 | **yes** | remote advanced `93d20c3dbbd9` → `46ee50cb3b58` (concurrent sibling **demo-dev** backup, 12:01:26Z) during the blob phase; attempt 1's ref PATCH died `HTTP 422 non-fast-forward` → absorbed by the budgeted **single plain re-run** (attempt 2 clean, identical 3 blobs + subtree `be98e85cafe3`, remote stable at `46ee50cb3b58` through commit time). Pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-10 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `ee1d16446a25`** from preflight through commit time (no sibling advance) → 3 blobs + subtree `856f8a32170a` + top tree `5df4b9aefe3d` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-11 | **yes** | remote advanced `e151b784b4bf` → `b5089466ba27` (concurrent sibling backup) during the blob phase; attempt 1's ref PATCH died `HTTP 422 non-fast-forward` → absorbed by the budgeted **single plain re-run** (attempt 2 clean, identical 4 blobs + subtree `650ad2f24c19`, remote stable at `b5089466ba27` through commit time). Pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev` (re-checked immediately pre-run, held, no mid-run flip). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-12 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote **stable at `478bbfe983c6`** from preflight through commit time (no sibling advance) → 8 blobs + subtree `53520d8b8021` + top tree `c217470be839` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-13 | no | **first-try, 0 aborts** — pre-flight active gh user was **`JungleAssistant`** (`push=false`, the 10-07 flipper) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `68e7f0a1c6b8`** from preflight through commit time (no sibling advance) → 5 blobs + subtree `f208acfb1140` + top tree `f9e3947c047f` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-14 | no | **first-try, 0 aborts** — pre-flight active gh user was **`zhangtbj`** (`push=false`, a known flipper since 2026-09-26) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `aa1e15833e0e`** from preflight through commit time (no sibling advance) → 3 blobs + subtree `68fa7c6fbd99` + top tree `aef641369173` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-15 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `70e3c15e297c`** from preflight through commit time (no sibling advance) → 4 blobs + subtree `3b9993fe0d9e` + top tree `d2c74ac00e69` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-16 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote **stable at `4ad2bdfe0e85`** from preflight through commit time (no sibling advance) → 4 blobs + subtree `735e6829e1c4` + top tree `6267aa4b8f43` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-17 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote **stable at `7ef238af2599`** from preflight through commit time (no sibling advance) → 4 blobs + subtree `f2f99cf1202d` + top tree `17be3a117898` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-19 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `d1454b937e52`** from preflight through commit time (no sibling advance) → 5 blobs + subtree `ca3c3ccb9100` + top tree `da91d032ea8e` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-20 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run (`push=true`) and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `1373e9ff9327`** from preflight through commit time (no sibling advance) → 8 blobs + subtree `09a1a69d6bc3` + top tree `3a62971987e4` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-21 | **yes (1)** | **one aborted attempt, clean on the plain re-run** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote moved `68d5da9921bc` → `e2edf5ebcbf3` (concurrent **demo-dev** backup at 12:00:55Z) between the blob phase and the ref PATCH, so the first commit `e69fffb3c243` was rejected `Update is not a fast forward (HTTP 422)`; the budget-one plain re-run re-read HEAD, re-uploaded the same 4 blobs (idempotent) → subtree `33b26569c7d2` + top tree `2d376ba62d62`, pushed clean. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-22 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev`; re-checked immediately pre-run (`push=true`) and the switch **held** (no mid-run flip, `GITHUB_TOKEN` unset). Remote **stable at `533503f33055`** from preflight through commit time (no sibling advance) → 8 blobs + subtree `b8c9d0ab6087` + top tree `5b3fc18597b3` in one clean pass, **no ref-PATCH 422 race**. 7 M / 1 A / 0 D: cron/jobs.json + ARCHIVE.md runtime churn, three 10-21-evening skill-doc edits as benign carry-over lag, plus today's pm-triage-cron work (SKILL.md, pm_fetch.sh, NEW `references/token-extraction-and-404-diagnosis.md` — content-inspected, no token patterns). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-23 | no | **first-try, 0 aborts** — pre-flight active gh user was **`OnePlusNDev`** (owner, `push=true`/`admin=true`) — **no switch needed** (`GITHUB_TOKEN` unset), no mid-run flip. Remote **stable at `befc945f97e8`** from preflight through commit time (no sibling advance) → 9 blobs + subtree `d5ebd2ce879a` + top tree `8649f37cffcb` in one clean pass, **no ref-PATCH 422 race**. 7 M / 2 A / 0 D: cron/jobs.json + ARCHIVE.md runtime churn, four 10-22-evening/10-23-overnight doc edits as benign carry-over lag (incl. NEW `references/2026-10-22-http2-false-empty.md`), plus today's pm-triage-cron work (SKILL.md, pm_fetch.sh `fetch_best` retry helper, NEW `references/2026-10-23-skill-view-oversize-and-sibling-script-collision.md` — no token patterns). Characterization probe ran clean (no transport error). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-24 | no | **first-try, 0 aborts** — pre-flight `gh api user` returned **`OnePlusNDev`** but `permissions.push=false`; `gh auth status` showed **`OnePlusNTester`** active, i.e. the keyring race had flipped the account BEFORE the run (first time seen as a push=false on the owner itself, not as a blob 404). `gh auth switch --user OnePlusNDev` → `admin=true/push=true`, re-checked immediately pre-run and the switch **held** (`GITHUB_TOKEN` unset). Remote **stable at `a9b19e4264e8`** from preflight through commit time (no sibling advance) → 11 blobs + subtree `c799586921c1` + top tree `c3bc6d8c7a39` in one clean pass, **no ref-PATCH 422 race**. 10 M / 1 A / 0 D: **`RULES.md` shipped real content over a 0-byte remote blob** (144 lines / 4537 B, restored from demo-tester at 01:02 today), cron/jobs.json + ARCHIVE.md runtime churn, six 10-23-evening doc edits as benign carry-over lag, plus today's pm_fetch.sh `--max-time` + `sz=${sz:-0}` guard and NEW `references/2026-10-24-rules-md-was-empty-and-restored.md` (no token patterns). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-10-25 | n/a — **1 abort, account flip TWICE inside one run** | Pre-flight two-read check caught **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev` verified `admin=true/push=true` — but the switch was **undone within ~1 min**: the pre-run re-check embedded in the *same shell call* as the script invocation read `OnePlusNTester` again, and attempt 1 died at the FIRST blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)`. Second switch + one plain re-run → Steps 1–7 clean (7 blobs, subtree `07c1e7ed67b3`, commit `68e0c832072e`, ref PATCH first try — **no 422 race**). A sibling **demo-dev** commit (`ac39b49dd3f2`, 12:01:13Z) landed between our preflight read and the run; the script re-read HEAD at Step 2 and parented on it → no rebase, no 422. 7 M / 0 A / 0 D (cron/jobs.json 5907→5954 & 124→125; ARCHIVE.md 10-24 reflect row; five 10-24-evening doc edits as benign carry-over lag). Follow-up (2 M / 1 A) then hit one **transient `unexpected EOF`** on the verify/preflight GETs → plain re-run → `Modified: 0, New: 0, Deleted: 0`. |
| 2026-10-26 | no | **first-try, 0 aborts — first clean-auth run after the 10-24 + 10-25 flips** — pre-flight two-read check returned **`OnePlusNDev`** with `permissions.push=true`; **no switch needed** (`GITHUB_TOKEN` unset) and no mid-run flip. Remote printed `7b73541258b5` on the first auth probe, then **`0c87dec6d9c3`** at both preflight and the script's Step 2 (a sibling landed in between) and stayed there through commit time → **no ref-PATCH 422 race**. 6 blobs + subtree `1cfb2813060f` + top tree `8832a7b58b87`, main commit `0b64f584bb42`; **6 M / 0 A / 0 D** (cron/jobs.json counters 5955→6003 & 125→126 ×2; ARCHIVE.md 10-25 reflect row 109,123/5,832 + disambig 167,123/6,440, completed 84→85; four 10-25-evening doc edits as benign carry-over lag). Follow-up **3 M / 1 A** (run note + index bullet + SKILL.md `latest:`; `cron/jobs.json` re-dirtied as expected) → commit `39b13879f0d3`, closing preflight `Modified: 0, New: 0, Deleted: 0`, `post-push-verify.py` ALL CHECKS PASS (demo-pm 265 blobs == local 265). 10-25's `unexpected EOF` transport flakiness did **not** recur. ⚠️ This run shipped the follow-up WITHOUT the practice-notes table row and backfilled it as a post-run doc edit — see the 4-item follow-up checklist in `templates/run-note-template.md`. |
| 2026-10-27 | no | **1 abort — account flip inside one run (blob 404, not a 422)** — pre-flight `gh api user` → **`OnePlusNTester`** (`push=false`) → `gh auth switch --user OnePlusNDev` verified owner; the pre-push re-check read **`OnePlusNTester` again, now `push=true`** (so a login-only check would have passed) and attempt 1 died at the first blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)`. Second switch + one plain re-run → Steps 1–7 clean (6 blobs, subtree `37b3b4b09a69`, top tree `a9ab75593864`, commit `614945b19a0d`). Remote moved `39b13879f0d3` → **`7bc7f64e54ba`** between preflight and Step 2 (sibling profile landed); script re-read HEAD and parented on the fresh one → **no ref-PATCH 422 race**. 6 M / 0 A / 0 D (cron/jobs.json 6002→6051 & 126→127 ×2; ARCHIVE.md 10-26 reflect row 158,635/7,214 + disambig 426,048/5,915, completed 85→86, first reflect crashed at LinkExpansion → daemon restart → retry OK; four 10-26-evening doc edits as benign carry-over lag). Follow-up shipped **all FOUR** items (run note + index bullet + SKILL.md `latest:` + this row) → closing preflight `Modified: 0, New: 0, Deleted: 0`, `post-push-verify.py` ALL CHECKS PASS (demo-pm 265 blobs == local 265). No network flakiness. |
| 2026-10-28 | no | **first-try, 0 aborts — clean-auth run, no flip** — pre-flight `gh api user` → **`OnePlusNDev`** with `permissions.push=true`; **no switch needed** (`GITHUB_TOKEN` unset) and no mid-run flip. First preflight read HEAD `7e5dec0b7450`; a sibling **demo-dev** backup (`443b060192ac`, 12:01:40Z) landed immediately after, and both the re-run preflight and the script's Step 2 read `443b060192ac`, stable through commit time → **no ref-PATCH 422 race**. 6 blobs + subtree `af93e4d14913` + top tree `164404d5c7e6`, main commit `b31530b21853`; **6 M / 0 A / 0 D** (cron/jobs.json counters 6051→6098 & 127→128 ×2; ARCHIVE.md 10-27 reflect row 161,682/10,170 + disambig 166,107/6,698, completed 86→87, first single-pass no-crash reflect in days; four 10-27-evening doc edits as benign carry-over lag). The characterize probe was run with no PRE_PUSH_HEAD and its derived `parents[0]` happened to be the true pre-push HEAD **only because the intervening commit was a sibling profile, not our own follow-up** — pass the SHA explicitly when that is not guaranteed. Follow-up shipped **all FOUR** items → closing preflight `Modified: 0, New: 0, Deleted: 0`, `post-push-verify.py` ALL CHECKS PASS (demo-pm 266 blobs == local 266). No network flakiness. |
| 2026-10-29 | no | **1 abort - account flip inside one run (blob 404, not a 422)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `gh auth switch --user OnePlusNDev` verified `push=true`; the keyring race re-flipped before the first blob POST (attempt 1: `FATAL uploading demo-pm/channel_directory.json: gh: Not Found (HTTP 404)`, re-check showed `OnePlusNTester` again) -> second switch + the budgeted **single plain re-run** completed Steps 1-7 (idempotent blob SHAs, zero cost). Remote moved `7e20cda6357c` -> `cc044d95c496` between preflight and Step 2 (sibling landed) and the script parented on the fresh HEAD -> **no ref-PATCH 422 race**; 6 blobs + subtree `379feeef7155` + top tree `94536c6e840b`, main commit `0fb65412cd13`; **6 M / 0 A / 0 D** (channel_directory.json `updated_at` only; cron/jobs.json 6099->6147 & 128->129 x2; ARCHIVE.md 10-28 reflect row 99,303/6,200 + disambig 279,166/5,455, completed 87->88, date-conditional wording gate 4th time; three 10-28-evening doc edits as benign carry-over lag). Recurrence data point: this is the **3rd account flip in 5 days** (10-25 twice-in-one-run, 10-27, 10-29) after a clean 10-26/10-28 pair - the check-TWICE rule still needs to fire as late as possible, and a blob-404 must never be read as a missing repo or a rate limit. Follow-up shipped **all FOUR** items -> closing preflight `Modified: 0, New: 0, Deleted: 0`, `post-push-verify.py` ALL CHECKS PASS (demo-pm 267 blobs == local 267). No network flakiness. |
| 2026-10-30 | no | **1 abort - account flip inside one run (blob 404, not a 422)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `gh auth switch --user OnePlusNDev` verified `push=true`; the keyring race undid it within ~20 s (the pre-run two-read check in the same shell call read `ACTIVE=OnePlusNTester PUSH=false`) so attempt 1 died at the first blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)` -> second switch + the budgeted **single plain re-run** completed Steps 1-7 (idempotent blob SHAs, zero cost). Remote **stable at `e1d028d82175`** from preflight through commit time (no sibling advance) -> **no ref-PATCH 422 race**; 7 blobs + subtree `e3b7f306ed70` + top tree `d7430918360d`, main commit `89e9a7474fc8`; **5 M / 2 A / 0 D** (cron/jobs.json 6147->6195 & 129->130 x2; MEMORY.md header 2026-09-29 -> 2026-10-29 - the 30-day archive fired; ARCHIVE.md 10-29 row: MEMORY.md 30.0d archived to a 1798-char snapshot, USER.md 18.0d not due, daemon fully cold (0 postgres procs) yet healthy in ~10-20 s vs 3.4 min on 10-28, consolidation +461 ms 88->89, reflect 112,261/5,243, wording gate date-conditional 5th time / 9th consecutive, disambig 174,811/5,638; two 10-29-evening doc edits as benign carry-over lag; **2 A = legit new includes, not drift**: the `MEMORY-20261029.snapshot.md` rollover + `index-and-table-append-recipe.md`). Recurrence data point: **4th account flip in 6 days** (10-25 twice, 10-27, 10-29, 10-30) - the check-TWICE rule fired ~20 s before the script and still lost; the real recovery remains "every blob-404 is a flip -> switch -> one plain re-run". No network flakiness. |
| 2026-10-31 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`) - **no switch needed** (`GITHUB_TOKEN` unset) and **no mid-run flip** (the 10-30 flip did not recur, consistent with the bursty pattern). Remote **stable at `a95e1c4dccf7`** from preflight through commit time (no sibling advance) -> **no ref-PATCH 422 race**; 7 blobs + subtree `11d01b90ff7c` + top tree `dec76fc40717`, main commit `6f1fca687f40`; **7 M / 0 A / 0 D** (cron/jobs.json 6195->6243 & 130->131 x2; MEMORY.md + USER.md both a 30-day **re-check** - headers bumped, bodies byte-identical, snapshots reused; ARCHIVE.md 10-30 row: daemon started from a stale-:8888-only state, healthy on the 2nd 10 s poll, consolidation `ea9514ae` +388 ms 89->90, first reflect crashed on `LinkExpansion`/`ServerDisconnectedError` and the retry after restart succeeded, reflect 216,498/9,363, wording gate date-conditional 6th time / 10th consecutive, disambig 244,920/7,093; three 10-30-evening doc edits as benign carry-over lag). Tooling note: `characterize-diff-vs-prev-head.py` needs the **full 40-char** commit SHA - `/git/commits/<12-char>` returns HTTP 404, which is easily misread as an auth flip. No network flakiness. |
| 2026-11-01 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `GITHUB_TOKEN` unset) with **no switch needed**; the keyring flip of 10-29/10-30 did not recur for a second day. First preflight read HEAD `33cb4f3c75ef`, the script's Step 2 read `a1249babdc76` (sibling landed in between) - same **6 M / 0 A / 0 D** at both, script parented on the fresh HEAD, so nothing was lost and no 422 fired. Remote stable at `a1249babdc76` from Step 2 through commit time. 6 blobs + subtree `b1121c4e13f1` + top tree `29bfe28e0958` in one clean pass. Also a clean **first-try post-push verify** and a **first-try follow-up push**. No network flakiness. |
| 2026-11-02 | no | **1 abort — account flip (NOT the 422 race)**: pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) — the flip returned after two clean days -> `gh auth switch --user OnePlusNDev` verified owner, but attempt 1 died at the FIRST blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)`. Two lessons: (a) NEVER pass `--help` to this script to read its interface — it has no arg parser and immediately EXECUTES; read the source instead; (b) the switch was undone inside the very same shell call that performed and verified it — which is the *already-documented* 10-30 case, so do NOT add a third pre-flight read: budget the abort instead (see the "tightest window" rule below). Second switch -> clean re-run (blob SHAs idempotent, so the abort cost nothing). Remote **stable at `649c1e25bba0`** from preflight through commit time -> no ref-PATCH 422 race. 6 blobs + subtree `b2f8f9cd09a8` + top tree `a8e28d36473d` in one clean pass. Follow-up commit likewise clean; closing preflight must read `Modified: 0, New: 0, Deleted: 0`. |
| 2026-11-03 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `GITHUB_TOKEN` unset) with **no switch needed**; the 10-29/10-30 keyring flip absent for a **third** consecutive day. Remote HEAD `cbf50d45831a` stable from the preflight read through the script's Step 2 and commit time -> no ref-PATCH 422 race, no sibling advance. 7 blobs + subtree `efec8c5fe385` + top tree `69974658aa70` in one clean pass; **7 M / 0 A / 0 D**. Also a clean **first-try post-push verify**. **Follow-up DID hit the 422 race**: commit `6606dc9d2c85` was built on `8d8f2898649f` but sibling **demo-dev** (`96c48574a7af`, 12:03:54Z) advanced `main` between Steps 6 and 7, so the ref PATCH was rejected and the script stopped at `=== Step 7` with no `Done:` line (silent non-fast-forward — do not read it as a hang; check `gh api .../git/refs/heads/main` against the printed commit). One plain re-run on the fresh HEAD rebuilt the same tree, blobs idempotent. No network flakiness (no port-443 timeout, no `unexpected EOF`). |
| 2026-11-04 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) - the flip returned after one clean day -> `gh auth switch --user OnePlusNDev` (`GITHUB_TOKEN` unset), verified owner + `push=true`; no mid-run flip. Preflight read HEAD `b86382ffee97`, a sibling **demo-dev** backup (`5276b169fea6`, 12:01:22Z) landed before the script's Step 2 -> commit parented on the fresh HEAD, same **9 M / 0 A / 0 D**, no 422 race. 9 blobs + subtree `80df6270afc6` + top tree `f97681d579c0` in one clean pass, **no ref-PATCH 422 race**. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-05 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`, repo `permissions.push=false`) - keyring flip for a **second** consecutive day -> `gh auth switch --user OnePlusNDev` (`GITHUB_TOKEN`/`GH_TOKEN` both unset), verified owner + `push=true`; no mid-run flip. Preflight read HEAD `9623ded95915`; a sibling **demo-dev** backup (`6b4cb804764a`, 12:01:29Z) landed before the script's Step 2 -> commit parented on the fresh HEAD, same **7 M / 0 A / 0 D**, no 422 race. 7 blobs + subtree `9ad565f65a40` + top tree `8ae009f41b57` in one clean pass, **no ref-PATCH 422 race**; post-push verify PASS first try (demo-pm 276 == local 276). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-06 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `GITHUB_TOKEN`/`GH_TOKEN` unset) with **no switch needed** (keyring flip absent after two flipped days). Preflight read HEAD `b72f09dbde16`; a sibling **demo-dev** backup (`9350d9a8e9cf`, 12:01:27Z) landed before the script's Step 2 -> commit parented on the fresh HEAD, same **7 M / 1 A / 0 D**, no 422 race. 8 blobs + subtree `ed9f3d0444dc` + top tree `e03940303188` in one clean pass, **no ref-PATCH 422 race**; post-push verify PASS first try (demo-pm 278 == local 278). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-07 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `GITHUB_TOKEN`/`GH_TOKEN` unset) with **no switch needed** (second consecutive clean day). Preflight and Step 2 both read HEAD `0b405bb1c412` (298 blobs) - no sibling landing, **7 M / 1 A / 0 D** (new `mem_cleanup_client.py` + 3 carry-over doc edits), no 422 race. 8 blobs + subtree `32221fad0028` + top tree `1a0d637210f8` in one clean pass; post-push verify PASS first try (demo-pm 280 == local 280). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-08 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `GITHUB_TOKEN`/`GH_TOKEN` unset) with **no switch needed** (third consecutive clean day). Preflight read HEAD `e56adb10f3cf`; a sibling **demo-dev** backup landed before Step 2 (`7abe43b6b158`, 300 blobs) -> same **6 M / 0 A / 0 D**, commit parented on the fresh HEAD, no 422 race. 6 blobs + subtree `aa3ffc6f8f9e` + top tree `015771d87211` in one clean pass; post-push verify PASS first try (demo-pm 281 == local 281). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-09 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `gh auth switch --user OnePlusNDev` verified `push=true`, **breaking the 11-06/07/08 three-day clean streak** (5th flip in the record; the switch held through commit time, no mid-run re-flip, no blob 404). An ad-hoc `refs/heads/main` read at session start saw `5e1f4d75022c`, a sibling commit landed before preflight, and **preflight + Step 2 then both read `33fec41e9fc6`** (301 blobs) -> no preflight->Step-2 divergence, no ref-PATCH 422 race. **6 M / 0 A / 0 D** (4 routine churn + 2 carry-over docs authored after the 11-08 follow-up). 6 blobs + subtree `44c66e18fdb3` + top tree `5ebd7790ca0f` in one clean pass; post-push verify PASS first try (demo-pm 282 == local 282). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-10 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `GITHUB_TOKEN` unset) with **no switch needed** (the 11-09 keyring flip did not recur; no mid-run flip, no blob 404). Preflight and Step 2 both read HEAD `8cbaf5e3eaf3` (302 blobs) - no sibling landing, **9 M / 0 A / 0 D** (4 routine churn incl. the 11-09 21:01-21:07 cleanup ARCHIVE row - first reflect hit an HTTP 504 at the 300 s wall clock with the daemon ALIVE and the identical resend succeeding; + 5 carry-over doc edits from the 11-09 session), **no ref-PATCH 422 race**. 9 blobs + subtree `2f02b58baf3e` + top tree `ca3bd89f0c1c` in one clean pass; post-push verify PASS first try (demo-pm 283 == local 283). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-11 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `gh auth switch --user OnePlusNDev` verified `push=true`, **6th keyring flip in the record** (11-09 5th, 11-10 clean); a re-check immediately before the script still read `OnePlusNDev` and no mid-run re-flip / blob 404 followed. Preflight and Step 2 both read HEAD `631db0e91c8b` (303 blobs) - no sibling landing, **7 M / 0 A / 0 D** (4 routine churn incl. the 11-10 21:00-21:06 cleanup ARCHIVE row — both reflect passes succeeded, no crash and no 504 recurrence, primary 199,548 / 9,377, gate 20th consecutive, drift day 6; + 3 carry-over doc edits from the 11-10 session), **no ref-PATCH 422 race**. 7 blobs + subtree `86d0e37ef592` + top tree `27e58fc4d95e` in one clean pass; post-push verify PASS first try (demo-pm 284 == local 284). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-12 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `admin=true`, `GITHUB_TOKEN` unset) with **no switch needed** (the 11-11 6th flip did not recur) and a re-check immediately before the script still read `OnePlusNDev`; preflight read HEAD `e69ffed97a2e`, then a sibling **demo-dev** backup (`065dc96e4192`, 12:01:26Z) landed before Step 2, which read `065dc96e4192` (304 blobs) with the identical **6 M / 0 A / 0 D** set (4 routine churn incl. the 11-11 21:00-21:06 cleanup ARCHIVE row — stale-body trap 4th run running and this time poll 2 was ALSO 000, healthy only at poll 3; no crash, no 504, primary 174,613 / 6,627, gate 21st consecutive, drift day 7; + 2 carry-over doc edits), **no ref-PATCH 422 race**. 6 blobs + subtree `82486609ba87` + top tree `7198b8fa939a` in one clean pass; post-push verify PASS first try (demo-pm 285 == local 285). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-13 | no | **1 abort — account flip (NOT the 422 race); attempt 2 clean** - pre-flight `gh api user` -> **`OnePlusNDev`** (owner, `push=true`, `admin=true`, `GITHUB_TOKEN` unset) with no switch needed, but the re-check IMMEDIATELY before the script printed **`OnePlusNTester`** — the **7th flip in the record** (11-11 was the 6th) — and attempt 1 died at the FIRST blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)`; `gh auth switch --user OnePlusNDev` verified `push=true` -> plain re-run (attempt 2) clean, no further flip. No sibling landing this run: preflight and BOTH Step 2 reads `d43f5c00d6c2` (305 blobs), **8 M / 1 A / 0 D** (4 routine churn incl. the 11-12 21:01-21:06 cleanup ARCHIVE row — daemon healthy on poll 1 (~10 s, no stale-body trap), op `3c977d70` +33 ms, `deduplicated=false`, counter 102->103, both reflect passes fine, primary 199,108 / 7,105, gate 22nd consecutive, drift day 8; + 4 carry-over doc edits; + 1 new reference doc), **no ref-PATCH 422 race**. 9 blobs + subtree `4243d23cb5c5` + top tree `7222c5f87541` in one clean pass; post-push verify PASS first try (demo-pm 287 == local 287). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-14 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `gh auth switch --user OnePlusNDev` verified `push=true`, **8th keyring flip in the record** (11-13 was the 7th); the pre-script guard re-check (ACT/PUSH branch, not a bare echo) read `OnePlusNDev` and no mid-run re-flip / blob 404 followed. Preflight, Step 2 and commit all read HEAD `975f3e5d21b6` (307 blobs) - no sibling landing, **7 M / 0 A / 0 D** (4 routine churn incl. the 11-13 21:00-21:06 cleanup ARCHIVE row — `:9178` offline at first probe, stale-body trap 5th consecutive (poll1 000 with a stale healthy body), healthy at poll 2, op `320965a1` +256 ms, counter 103->104, both reflect passes fine, primary 105,411 / 4,300, gate 23rd consecutive, disambig 65,704 / 4,544 = new low on both fields, drift day 9; + 3 carry-over doc edits from the 11-13 session), **no ref-PATCH 422 race**. 7 blobs + subtree `a870ab98160c` + top tree `8ff3398d391f` in one clean pass; post-push verify PASS first try (demo-pm 288 == local 288). No network flakiness in the main push; the `mkdtemp` payload fix held. |
| 2026-11-15 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form (switch + re-read login AND `permissions.push` in the SAME shell call) verified `OnePlusNDev` / `push=true`, **9th keyring flip in the record** (11-14 was the 8th, 11-13 the 7th) and the second guard immediately before the script read `OnePlusNDev` too, so the switch held through commit time. Remote **stable at `dc14c26aedd2`** from preflight through commit time (no sibling advance) -> 9 M / 2 A / 0 D, 11 blobs + subtree `3d23ff16441e` + top tree `f2660f34ec5c` in one clean pass, **no ref-PATCH 422 race**. First run to back up a run-note-generated script (`characterize-diff-post-push.py`) that then re-verified its own commit. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-16 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **10th keyring flip in the record** (11-15 was the 9th); a **second** flip to `OnePlusNTester` landed before the pre-push guard (**11th**), which re-switched and ran the script **inside the same shell call** so the identity could not re-flip mid-run - no blob 404. **New exclude gap found and closed on the spot**: the first preflight read **9 M / 12 A**, the 12 `A` all under root-level `tmp_pmtriage_1116_0900/` (`fetch.sh` pulls `GITHUB_TOKEN` out of `.env` via the split-token `KEY="GITHUB_""TOKEN"` trick); the dir name matched no existing rule (`tmp_*` matched FILENAMES only; root scope listed `tmp`/`tmp_pm` only) so it is now excluded ROOT-SCOPED (`parts[0]=="tmp" or parts[0].startswith("tmp_")`) in all four scripts + rsync `'/tmp_*/'` + gitignore template + SKILL.md bullet, and the live `.gitignore` was synced in its own one-file commit `bf758a028a03` (the standalone script copies `.gitignore` from the base tree unchanged, so it cannot carry that edit). A sibling landed during the fix (first preflight `8cfada8692c3` -> re-run preflight and Step 2 both `d4cfb996feb4`, 311 blobs, stable through commit) -> **16 M / 0 A / 0 D**, 16 blobs + subtree `f2d5fd6baaa4` + top tree `644c55012a7b` in one clean pass, **no ref-PATCH 422 race**. Churn numbers read back from the uploaded blobs (probe said 6963/20:01, blob said 7011): task-polling 6963->**7011**, config-backup 146->**147**, memory-cleanup 146->**147**, MEMORY/USER header ->**2026-11-15**, ARCHIVE = 11-15 cleanup row (stale-body trap **7th consecutive**). 7 `M` = this run's exclude fix, 5 = carry-over doc edits. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-17 | no | **first-try, 0 aborts** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **12th keyring flip in the record** (11-16 logged the 10th and 11th). Remote **stable at `ca797b5e908b`** (312 blobs) from preflight through commit time -> **7 M / 1 A / 0 D**, 8 blobs + subtree `8ea99dc09111` + top tree `6fbecdd98e0a` in one clean pass, **no ref-PATCH 422 race on the main commit**, but the **follow-up DID hit the 422 race** (sibling `43aa414a527e`, demo-dev backup at 12:03:51Z, landed between its Step 2 and Step 7) and was absorbed by the **one budgeted plain re-run** — attempt 2 clean, same 3 M / 1 A, commit `3d0a4570d7ca`; so this is *not* a zero-422 day. Churn re-read from the uploaded blobs: task-polling 7011->**7059**, config-backup 147->**148**, memory-cleanup 147->**148**, `updated_at` 11-17T20:01:27.243, MEMORY/USER header ->**2026-11-16**, ARCHIVE = 11-16 cleanup row (stale-body trap **8th consecutive**, gate 26th consecutive, drift day 12). `characterize-diff-vs-prev-head.py` derived `PREV_HEAD` from main's parent and so reported 9 M / 2 A — the extra 2 M / 1 A were the 11-16 **follow-up** commit `ca797b5e908b`, already on the remote; the preflight (measured against actual HEAD) is the number to quote. Two process notes kept in the run note rather than smoothed over: the pre-push guard was NOT re-executed as its own check this run (identity held through Step 7 — 8 clean blob POSTs + first-try ref PATCH prove it), and **the backup script implements no `--help`** — unknown argv is ignored and the FULL backup runs, which is what actually fired this run's main commit. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-18 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **13th keyring flip in the record** (11-17 logged the 12th); the pre-push guard was **re-executed in the SAME shell call as the script** (`GUARD: login=OnePlusNDev push=true`), closing the 11-17 gap - no blob 404. A sibling **demo-dev** backup (`02e59d32a94d`, 12:01:29Z) landed between preflight (`7ad14556b5cf`) and Step 2 (`02e59d32a94d`, both 314 blobs) -> identical **8 M / 1 A / 0 D**, stable through Step 7, **no ref-PATCH 422 race**. 9 blobs + subtree `c5c666a446fe` + top tree `af41af5d3652` in one clean pass. Churn re-read from the uploaded blobs: task-polling 7059->**7107**, config-backup 148->**149**, memory-cleanup 148->**149**, `updated_at` 11-18T20:01:44.322, MEMORY/USER header ->**2026-11-17**, ARCHIVE = 11-17 21:05 cleanup (**stale-body trap did NOT fire** - 8-run streak broken, healthy poll 1 ~10 s, op `5fc0ecf3` +300 ms, counter 107->108, primary 327,274 / 10,754 with gate 27th consecutive, disambig 409,528 / 4,481, drift day 13, sessions 7378 / 2932 / 5878). `characterize-diff-vs-prev-head.py` again over-reported (10 M / 1 A) because `parents[0]` was the 11-17 correction commit `7ad14556`; the preflight number is the one to quote. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-19 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **14th keyring flip in the record** (11-18 logged the 13th); the pre-push guard was re-executed in the SAME shell call as the script (`GUARD: login=OnePlusNDev push=true`) - no blob 404. A sibling landed between preflight (`97b9133c1d72`, 316 blobs) and Step 2 (`5466036f9eb9`, 316 blobs) -> identical **9 M / 1 A / 0 D**, stable through Step 7, **no ref-PATCH 422 race**. 10 blobs + subtree `b59af1d96b11` + top tree `bb3d49c7017f` in one clean pass. Churn read from the parent blobs: task-polling 7107->**7155**, config-backup 149->**150**, memory-cleanup 149->**150**, `updated_at` 11-19T20:01:18.983, MEMORY/USER header ->**2026-11-18**, ARCHIVE = 11-18 21:0x cleanup (**stale-body trap 9th consecutive**, op `045875e3` +522 ms, counter 108->109, primary 344,932 / 11,993 with the gate 28th consecutive in a NEW 「## 0. 审计范围与数据现状」 + numeric 「2 条」 verdict shape, disambig 174,335 / 8,345 that **explicitly retracted** that verdict -> 归档 0, drift day 14, sessions 7428 / 2982 / 5928). 5 M are carry-over doc edits from the 11-18 session; 1 A = `scripts/append-run-note-docs.py`, used for the first time on this run's follow-up. config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key. Post-push verify PASS first try (demo-pm 298 == local 298). No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-20 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **15th keyring flip in the record** (11-19 logged the 14th); the pre-push guard was re-executed in the SAME shell call as the script (`GUARD: login=OnePlusNDev push=true`) - no blob 404. Remote **stable at `69d6bf42027e`** (318 blobs) from preflight through Step 7 -> **7 M / 0 A / 0 D**, 7 blobs + subtree `1952ec7edb3e` + top tree `16274899c8e9` in one clean pass, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7155->**7203**, config-backup 150->**151**, memory-cleanup 150->**151**, `updated_at` 11-20T20:00:49.089936, MEMORY/USER header ->**2026-11-19**, ARCHIVE = 11-19 21:0x cleanup (**stale-body trap 10th consecutive**, poll1 AND poll2 `000` with the stale body, healthy on poll 3, op `a7b550db` +161 ms, counter 109->110, primary **31,073 / 5,001 - new primary low and the first run BELOW the 50 K baseline**, both gates fired at once, gate 29th consecutive; disambig 133,133 / 4,918 -> 无内容性过期事实, drift day 15, sessions 7478 / 3032 / 5978). 3 M are carry-over doc edits from the 11-19 session (`run-note-diff-characterization.md`, `tooling-gotchas-and-patch-anchoring.md`, `cleanup-run-endpoints-and-counts.md`). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key. Post-push verify PASS first try (demo-pm 299 == local 299); closing preflight must read 0/0/0 to prove the follow-up landed. The `mkdtemp` payload fix held. |
| 2026-11-21 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **16th keyring flip in the record** (11-20 logged the 15th); the pre-push guard was re-executed in the SAME shell call as the script (`GUARD: login=OnePlusNDev push=true`) - no blob 404. A sibling landed between preflight (`bd9040701567`, 319 blobs) and Step 2 (`48f1f23def66`, 319 blobs) -> identical **7 M / 0 A / 0 D**, stable through Step 7, **no ref-PATCH 422 race**. 7 blobs + subtree `86b6df8bf513` + top tree `ea26d3f0874c` in one clean pass. Churn read from the uploaded blobs: task-polling 7203->**7251**, config-backup 151->**152**, memory-cleanup 151->**152**, `updated_at` 11-21T20:00:49.041988, MEMORY/USER header ->**2026-11-20**, ARCHIVE = 11-20 21:0x cleanup (**stale-body trap 11th consecutive**, poll1 AND poll2 `000`, healthy poll 3 ~20-30 s, op `80d76f7f` +446 ms, counter 110->111, primary 170,607 / 7,876 with the gate 30th consecutive, disambig 395,237 / 8,395 -> 无内容性过期事实, drift day 16, sessions 7528 / 3082 / 6028 with **>90d UP vs 3032** recorded as an anomaly rather than a delta - do not read these counters as monotone). 3 M are carry-over doc edits from the 11-20 session (`demo-pm-github-api/SKILL.md`, `tooling-gotchas-and-patch-anchoring.md`, `cleanup-run-endpoints-and-counts.md`). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key. Post-push verify PASS first try (demo-pm 300 == local 300); closing preflight must read 0/0/0 to prove the follow-up landed. The `mkdtemp` payload fix held. |
| 2026-11-23 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNDev`** (`push=true`) on the FIRST probe, **no keyring flip** (record stays at 16; 11-21 logged the 16th) - the pre-push guard was still re-executed in the SAME shell call as the script (`GUARD: login=OnePlusNDev push=true`); no blob 404. **Catch-up run: the 11-22 tick never executed** - `cron/jobs.json` carried `last_status: error` / `last_error: RuntimeError: Connection error.` for both config-backup (11-22T20:02:45.840119) and memory-cleanup (11-22T21:03:18.960666), there is no `20261122` run note, and the diff base was still the 11-21 state. Remote **stable at `35c6d6b6ba6f`** (320 blobs) from preflight through Step 7 -> **8 M / 0 A / 0 D**, 8 blobs + subtree `372a417bfc31` + top tree `fdd3502e7370` in one clean pass, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7251->**7347** (two days at 48/day), config-backup 152->**154**, memory-cleanup 152->**154**, `updated_at` 11-23T20:02:11.177657, MEMORY/USER header ->**2026-11-21**, ARCHIVE = 11-21 21:0x cleanup (**poll 1 healthy ~10 s, warm pg0, no stale-body trap**, op `0c30126e` +216 ms, counter 111->112, primary 99,453 / 5,294 with the gate 31st consecutive, disambig 351,465 / 5,934 -> 无内容性过期事实, drift day 17, sessions 7578 / 3132 / 6076 with all three ~+50 again - do not read as monotone). 4 M are carry-over doc edits from the 11-21 session (`demo-pm-github-api/SKILL.md`, `run-note-diff-characterization.md`, `skill-md-at-cap.md`, `cleanup-run-endpoints-and-counts.md`). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key. Post-push verify PASS first try (demo-pm 301 == local 301); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-24 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **17th keyring flip in the record** (11-21 logged the 16th; 11-23 was a no-flip day); the pre-push guard was re-executed before the script, no blob 404. **Scheduler recovered from the 11-22 outage** - `cron/jobs.json` now carries `last_status: ok` / `last_error: null` for both config-backup (11-23T20:07:52.041845) and memory-cleanup (11-23T21:04:35.451921), closing the 11-23 run's open item; no missed tick, no catch-up. A sibling landed between preflight (`34be5ba8bd32`, 321 blobs) and Step 2 (`57811017fc94`, 321 blobs) -> identical **8 M / 0 A / 0 D**, stable through Step 7, **no ref-PATCH 422 race**. 8 blobs + subtree `adaf56dbb2de` + top tree `8904b35793d5` in one clean pass, commit `1f50ae58bf05`. Churn read from the uploaded blobs: task-polling 7347->**7395**, config-backup 154->**155**, memory-cleanup 154->**155**, `updated_at` 11-24T20:01:39.692545, MEMORY/USER header 2026-11-21 ->**2026-11-23**, ARCHIVE = 11-23 21:0x cleanup (+10 lines, blob records `stale-body 陷阱第 11 次` - poll 1 `000` with the previous healthy body, healthy poll 2, op `8cf12f77` +270 ms, counter 112->113, 48 nodes / 1228 links unchanged, primary **227,610 / 9,895** with the gate **32nd consecutive**, disambig 102,787 / 5,068 -> 无内容性过期事实, sessions 7,678 / 3,232 / 6,178 vs 7,578 / 3,132 / 6,076 - all ~+100, do not read as monotone). 4 M are carry-over doc edits since the 11-23 push (`demo-pm-github-api/SKILL.md` +3, `run-note-diff-characterization.md` +32, `skill-md-at-cap.md` +16, `cleanup-run-endpoints-and-counts.md` +2). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key. Post-push verify PASS first try (demo-pm 302 == local 302); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-25 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> guard form verified `OnePlusNDev` / `push=true`, **18th keyring flip in the record** (11-24 logged the 17th); the pre-push guard was re-executed before the script, no blob 404. Remote **stable at `ae5e3e4b8dad`** (322 blobs) and that SHA is the backup commit's parent -> no sibling landed mid-prep, **10 M / 2 A / 0 D**, 12 blobs + subtree `b949313b1a42` + top tree `e0d79d69a841` in one clean pass, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7395->**7443**, config-backup 155->**156**, memory-cleanup 155->**156**, `updated_at` 2026-11-25T20:01:15, memories header 11-23->**11-24**, `ARCHIVE.md` +10 = 11-24 21:0x cleanup (op `ca2f932a` +351 ms, 48 nodes / 1228 links unchanged, primary **158,702 / 6,483** with the gate **33rd consecutive**, disambig 167,942 / 6,379 -> 无内容性过期事实, stale-body trap 12th, sessions 7,728 / 3,282 / 6,228 - all +50, do not read as monotone). 6 M are carry-over doc edits (`skill-md-at-cap.md` +13/-1, `tooling-gotchas-and-patch-anchoring.md` +91/-2 traps 10-11, `demo-pm-github-api/SKILL.md` +3, `cleanup-run-endpoints-and-counts.md` +2) plus **pm-triage-cron** core-403/GraphQL fallback (`SKILL.md` +3/-2, `pm_parse.py` +7, 2 new files). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key; unchanged blob (17,021 B). Post-push verify PASS first try (demo-pm 305 == local 305, 324 blobs total, siblings intact); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-26 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNDev`** (`push=true`) on the FIRST probe, **no keyring flip** (record stays at 18; 11-25 logged the 18th) - no `gh auth switch` needed, no blob 404. Preflight remote HEAD `ed3763d5cc93` (325 blobs) was a **sibling `demo-dev` backup** landed 2026-11-26T12:00:50Z minutes earlier; the SAME SHA was still HEAD at Step 2 and is the backup commit's parent -> **8 M / 0 A / 0 D**, 8 blobs + subtree `c220735f092d` + top tree `9697211d12c6` in one clean pass, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7443->**7491**, config-backup 156->**157**, memory-cleanup 156->**157**, `updated_at` 2026-11-26T20:01:00.906591, memories header 11-24->**11-25**, `ARCHIVE.md` +10 = 11-25 21:0x cleanup (op `2e27594a` +97 ms, counter 114->115, 48 nodes / 1228 links unchanged, primary **113,455 / 5,115** with the gate **34th consecutive**, disambig 321,798 / 7,510 -> 无内容性过期事实, `stale-body 陷阱第 13 次` - poll 1 AND poll 2 `000`, healthy poll 3, sessions 7,778 / 3,332 / 6,278 - all +50, do not read as monotone). 4 M are carry-over doc edits (`demo-pm-github-api/SKILL.md` +1, `tooling-gotchas-and-patch-anchoring.md` +53/-1 full-40-char `git/commits/<sha>` SHA trap, `diagnostics/SKILL.md` +5/-3 and `cleanup-run-endpoints-and-counts.md` +6/-3 snapshot-glob `diff: extra operand` trap). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key; unchanged blob (17,021 B). Post-push verify PASS first try (demo-pm 306 == local 306, 325 blobs total, siblings intact); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-11-27 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `unset GITHUB_TOKEN` + `gh auth switch --user OnePlusNDev` -> guard re-probe `OnePlusNDev` / `push=true`, **19th keyring flip in the record** (11-25 logged the 18th; 11-26 was a no-flip day) - no blob 404. Remote **stable at `d9f06b086e65`** (326 blobs) from preflight through Step 7 and that SHA is the backup commit's parent -> **9 M / 0 A / 0 D**, 9 blobs + subtree `c4b38ced99fb` + top tree `f23995e4b46a` in one clean pass, commit `c775fb2e1949`, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7491->**7539**, config-backup 157->**158**, memory-cleanup 157->**158**, `updated_at` 2026-11-27T20:01:09.103941, memories header 11-25->**11-26**, `ARCHIVE.md` +11 = 11-26 21:0x cleanup (op `0d6df0af` **+145 ms**, counter 115->116, 48 nodes / 1228 links unchanged, primary **376,541 / 9,860** = **new primary-input high** for this bank (prior high 344,932 on 11-18) with the gate **35th consecutive**, disambig 245,043 / 6,066 -> 无内容性过期事实, `stale-body 陷阱第 14 次` - poll 1 AND poll 2 `000` with `/tmp/h9178_p2.json` already holding a healthy body, healthy poll 3 ~20 s, sessions 7,828 / 3,382 / 6,328 vs 7,778 / 3,332 / 6,278 - all +50, do not read as monotone). 5 M are carry-over doc edits since the 11-26 push (`demo-pm-github-api/SKILL.md` +7: four 11-27 triage rounds all `[SILENT]` plus two fresh traps - `&cb=` on bare `/user`, `/rate_limit` endpoints -> 404, and curl options in a bash array silently dropping the `-K` auth file -> 404 on private repos; `skill-md-at-cap.md` +28 7th `skill_view`-dump occurrence with the one-call heredoc recovery; `run-note-template.md` +6 re-run post-push verify after the follow-up; `diagnostics/SKILL.md` +5 `op`/`wait-op` positional `<op_id>` must precede flags; `cleanup-run-endpoints-and-counts.md` +2 11-26 reflect row). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key; unchanged blob (17,021 B). Post-push verify PASS first try (demo-pm 307 == local 307, 326 blobs total, siblings intact); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness through the main commit; the `mkdtemp` payload fix held. |
| 2026-11-28 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`JungleAssistant`** (`push=false`), a keyring account **never seen before** in this record -> `unset GITHUB_TOKEN` + `gh auth switch --user OnePlusNDev` -> guard re-probe `OnePlusNDev` / `push=true`, **20th keyring flip in the record** (11-27 logged the 19th) - no blob 404. Remote **stable at `32aed3f76328`** (327 blobs) from preflight through Step 7 and that SHA is the backup commit's parent -> **8 M / 0 A / 0 D**, 8 blobs + subtree `b756e0b0e103` + top tree `b489621a29b2` in one clean pass, commit `c24d6fc032b3`, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7539->**7587** (+48), config-backup 158->**159**, memory-cleanup 158->**159**, `updated_at` 2026-11-28T20:01:05.824435, memories header 11-26->**11-27**, `ARCHIVE.md` +10 = 11-27 21:0x cleanup (op `5c091ce6` **+265 ms**, counter 116->117, 48 nodes / 1228 links unchanged, primary **290,837 / 8,790** with the gate **36th consecutive** in a new shape - 「## 结论（先说结论）」 table row 「30 天以上过期事实 \| **没有**」 + 「但存在 6 类"易腐配置快照"」, disambig 210,480 / 6,568 -> 无内容性过期事实, **no stale-body trap this round** - poll 1 `000` with an EMPTY p1 body and healthy poll 2 ~20 s, sessions 7,878 / 3,432 / 6,378 - all +50 for the **seventh consecutive run**, do not read as monotone). 4 M are carry-over doc edits (`demo-pm-github-api/SKILL.md` +2: 11-28 triage rounds `[SILENT]` plus full-scan bytes drifting 33,176 -> 31,867 within one day; backup `SKILL.md` +2/-2 at-cap banner now "Over the 100 K cap" and the daily-run pointer also bans `execute_code`; `skill-md-at-cap.md` +23 8th occurrence - BOTH start-of-session reflexes fail, the `skill_view` dump is one JSON line so `read_file` reports `total_lines: 0` and `execute_code` is refused in cron mode, go straight to the on-disk path; `cleanup-run-endpoints-and-counts.md` +7 six-run +50 streak + 11-27 reflect row). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key; unchanged blob (17,021 B). Post-push verify PASS first try (demo-pm 308 == local 308, 327 blobs total, siblings intact); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness through the main commit; the `mkdtemp` payload fix held. |
| 2026-11-29 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `unset GITHUB_TOKEN` + `gh auth switch --user OnePlusNDev` -> guard re-probe `OnePlusNDev` / `push=true`, **21st keyring flip in the record** (11-28 logged the 20th) - no blob 404. Remote **stable at `e6bb2fe42534`** (328 blobs) from preflight through Step 7 and that SHA is the backup commit's parent -> **9 M / 0 A / 0 D**, 9 blobs + subtree `776b31445317` + top tree `c4e1fdb2350c` in one clean pass, commit `a7acd45d5ecb`, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7587->**7635** (+48), config-backup 159->**160**, memory-cleanup 159->**160**, `updated_at` 2026-11-29T20:01:05.085527, memories header 11-27->**11-28**, `ARCHIVE.md` +11 = 11-28 21:0x cleanup (op `97d39472` **+49.8 ms**, counter 116->117, 48 nodes / 1228 links unchanged, primary **123,078 / 5,585** with the gate **37th consecutive** in the 「30天以上过期事实 \| 无（前提见下方「时间基准」说明）」 table row + date-conditional + standalone 4-class 「应归档 / 应标记为已解决的『状态快照』」 section shape, disambig 249,125 / 5,843 -> 无内容性过期事实, **no stale-body trap** - poll 1 `200` healthy ~10-12 s on warm pg0, sessions 7,928 / 3,480 / 6,428 vs 7,878 / 3,432 / 6,378 - all +50 for the **eighth consecutive run**, do not read as monotone; the primary also split redundancy into **6 duplicate clusters** AND flagged **retrieval-layer saturation** (four semantically different queries returning the same 18-observation set) as a retrieval-health finding distinct from duplicate count). 5 M are carry-over doc edits since the 11-28 push (`demo-pm-github-api/SKILL.md` +4: 11-28 third round + two 11-29 rounds all `[SILENT]`, plus the `$BASE/../rate_limit` relative-path 404 trap - curl does not normalize `../`; `skill-md-at-cap.md` +27 **9th occurrence** - the line-10 "Load THIS skill FIRST" blockquote IS the `skill_view` trigger and sits 31 lines above the line-41 warning, so the causal one wins; recover in ONE call with inline `python3 -c` unwrap to `/tmp` then `read_file` paging; `run-note-template.md` +19/-1 - hand `characterize-diff-post-push.py` the PRE-push SHA or it prints a bogus 0/0/0, and read `jobs.json` counters via `grep -n '"completed"'` because neither `stats` nor `state` is a dict; `diagnostics/SKILL.md` +1/-1 one-line swap; `cleanup-run-endpoints-and-counts.md` +23 11-28 reflect row + new "retrieval-layer saturation" section). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key; unchanged blob (17,021 B). Post-push verify PASS first try (demo-pm 309 == local 309, 328 blobs total, siblings intact); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness through the main commit; the `mkdtemp` payload fix held. |
| 2026-11-30 | no | **main commit first-try, 0 aborts (no 422 race)** - pre-flight `gh api user` -> **`OnePlusNDev`** (`push=true`) on the FIRST probe, **no keyring flip** (record stays at 21; 11-29 logged the 21st) - no `gh auth switch` needed, no blob 404. Remote **stable at `4787b035fc29`** (329 blobs) from preflight through Step 7 and that SHA is the backup commit's parent -> **8 M / 0 A / 0 D**, 8 blobs + subtree `819e922c8d2f` + top tree `0dd67b297d01` in one clean pass, commit `2885085c1552`, **no ref-PATCH 422 race**. Churn read from the uploaded blobs: task-polling 7635->**7683** (+48), config-backup 160->**161**, memory-cleanup 160->**161**, `updated_at` 2026-11-30T20:00:58.448290, memories header 11-28->**11-29**, `ARCHIVE.md` +11 = 11-29 21:0x cleanup (op `3e4479f3` **+289.6 ms**, counter 118->119, 48 nodes / 1228 links unchanged, primary **98,566 / 6,660** with the gate **38th consecutive** in a shape with **no prior analogue** - the verdict table's first row is fully AFFIRMATIVE 「过期事实（>30 天）\| 有，且是最大隐患」 plus a date-conditional, i.e. no negation to mis-window, so only the disambiguation pass ruled it back; disambig **312,486 / 8,306** -> 无内容性过期事实 via an 11-row per-category table that re-cast `secret 10014` / Scheduler `99991672` / the 06-14 deepseek switch as 快照 / 条件式 / 变更日志, **no stale-body trap** - poll 1 and 2 `000` with an empty body, healthy poll 3 ~20-30 s on warm pg0, sessions 7,978 / 3,532 / 6,478 vs 7,928 / 3,480 / 6,428 - deltas **+50 / +52 / +50**, the first departure from the exact-+50 shape in nine runs, log and do not infer). 4 M are carry-over doc edits since the 11-29 push (`demo-pm-github-api/SKILL.md` +5: three 11-30 triage rounds all `[SILENT]` plus two fresh traps - `json.dumps(d[:12])` on a list slices twelve *issue objects* rather than characters, and comparing raw bytes to the literal `"[\\n\\n]"` never equals a real `'[\n\n]'` file so the judge must be `json.load() == []`; `skill-md-at-cap.md` +18 **10th occurrence** - skip the `/tmp` unwrap entirely, `search_files(pattern='^## |…', path=<SKILL.md>, output_mode='content')` maps headings off the on-disk file and `read_file(offset=…, limit=500)` pages it, 2 calls with no artifact; `tooling-gotchas-and-patch-anchoring.md` +10 - the partial-view `_warning` on a successful same-length bump is benign, and `grep -n "latest:"` returns non-dated hits too so the anchor needs the date PLUS its following clause; `cleanup-run-endpoints-and-counts.md` +14 11-29 reflect row + the "fully affirmative first pass is a confirmed shape" note). config.yaml: 0 `sk-`, 15 empty `api_key`, 1 `key_env` comment only -> no plaintext key; unchanged blob (17,021 B). Post-push verify PASS first try (demo-pm 310 == local 310, 329 blobs total, siblings intact); closing preflight must read 0/0/0 to prove the follow-up landed. No network flakiness through the main commit; the `mkdtemp` payload fix held. |
| 2026-12-01 | **YES x1** | **main commit second-try** - ref PATCH 422 "Update is not a fast forward": remote advanced `7d3e5d2789d4` -> `49b67b7af980` between preflight and Step 7 (sibling writer); exactly ONE plain re-run spent, it diffed against the new HEAD, uploaded **0** blobs (content-addressed reuse of the 10 from attempt 1), rebuilt subtree `3c3d8db84590` + top tree `c42be7cc124f`, ref PATCH OK; commit `52973bdede64`, **9 M / 1 A / 0 D**. Pre-flight `gh api user` -> **`OnePlusNDev`** (`push=true`) on the FIRST probe, **no keyring flip** (record stays at 21), no `gh auth switch`, no blob 404. 312 local / 330 remote blobs, token scan CLEAN; post-push `demo-pm` 312 == local 312, siblings intact (demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1), config.yaml 0 `sk-` / 15 empty `api_key`. First 422 race in the record since 2026-10-24 - the re-run budget rule held. |
| 2026-12-02 | no | remote `1f823162e5f5` stable from Step 2 through Step 7 and it is the commit's parent; a sibling landed only between the preflight (`9ef5a1731f4c`) and Step 2, and the 11 M / 0 A / 0 D set was identical at both. 11 blobs + subtree `1fbda2747e90` + top tree `2b462813f6d2`, commit `3b6eced15c9b`. 22nd keyring flip (`OnePlusNTester` -> switch -> `OnePlusNDev`); no blob 404. No network flakiness; the `mkdtemp` payload fix held. |
| 2026-12-03 | no | remote `b7719ebcde6b` stable from Step 2 through Step 7 and it is the commit's parent; a sibling landed only between the preflight (`7c8f61ca13cf`) and Step 2, and the 10 M / 0 A / 0 D set was identical at both. 10 blobs + subtree `8f5e6f4ae892` + top tree `660699a48dc0`, commit `234e54babec2`. **No keyring flip** (`OnePlusNDev`, `push=true` on the first probe, record stays at 22); no blob 404. No network flakiness through the main commit; the `mkdtemp` payload fix held. |
| 2026-12-04 | **YES x1** | **main commit second-try** - ref PATCH 422 "Update is not a fast forward": remote advanced `b3f71f04c062` -> `1235b21da786` between Step 2 and Step 7 (sibling writer); exactly ONE plain re-run spent, it diffed against the new HEAD, re-uploaded the same 8 content-addressed blobs, rebuilt subtree `9f70030efb20` + top tree `9fecc397e4d3`, ref PATCH OK; commit `f8305e7cf536`, **7 M / 1 A / 0 D**. Pre-flight `gh api user` -> **`OnePlusNTester`** (`push=false`) -> `unset GITHUB_TOKEN` + `gh auth switch --user OnePlusNDev` -> `OnePlusNDev` / `push=true`, **23rd keyring flip in the record** (12-02 logged the 22nd; 12-03 no flip), no blob 404. 316 local / 334 remote blobs, token scan CLEAN; post-push `demo-pm` 316 == local 316, siblings intact (demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1), config.yaml 0 `sk-` / 15 empty `api_key`. Second 422 race since 2026-12-01 - the one-plain-re-run budget held again. No network flakiness through the main commit; the `mkdtemp` payload fix held. |
| 2026-12-05 | no | remote `f060098904df` stable from Step 2 through Step 7 and it is the commit's parent; no sibling landed mid-run, so **8 M / 0 A / 9 D** at both preflight and Step 3. 8 blobs + subtree `744b367140e4` + top tree `70d596da0318`, commit `b1fdd55e762a`. The 9 `D` are curator archive churn (`skills/github/github-auth/` + `skills/github/github-issues/` -> `skills/.archive/`, `verify-curator-archive-churn.py` PASS), `demo-pm` 317 -> **308** blobs == local 308, total 336 -> **327**. **No keyring flip** (`OnePlusNDev`, `push=true` on the first probe, record stays at 23); no blob 404. 308 local / 336 remote blobs, token scan CLEAN; siblings intact (demo-dev 5, demo-tester 8, tester-01 5, .gitignore 1), config.yaml 0 `sk-` / 15 empty `api_key`. No network flakiness through the main commit; the `mkdtemp` payload fix held. |

**Script-usage and patch-anchor traps — read `references/tooling-gotchas-and-patch-anchoring.md`
before your next run.** It covers four time-wasters verified 2026-11-17: the backup scripts have
**no `--help`** (unknown argv is ignored and the full backup runs — probing the interface by
executing it will push a commit); `characterize-diff-vs-prev-head.py` derives its baseline from
`parents[0]` of current main, which is **wrong by one commit when HEAD is yesterday's follow-up**
(quote the preflight's counts, not the probe's); a Python-appended index bullet is **one physical
line**, so a `patch` `old_string` containing a newline can never match; and a mid-sentence
`old_string` **silently shears off the clause after it** (a success message, a stray `.,`, no
warning — re-read the joined sentence after every such patch).

**The backup script cannot carry a live-`.gitignore` edit — give it its own tiny commit** (verified
2026-11-16, `bf758a028a03`). Step 5 copies every base-tree entry unchanged and only replaces the
`demo-pm` entry, so a `.gitignore` you edited locally is never uploaded — the pushed tree still
points at the OLD blob. Correct move when adding a new exclude class: push the backup, then a
separate blob → tree(`base_tree`) → commit → ref for `.gitignore`, then the follow-up (its Step 2
re-reads the base tree and copies the new file forward). It cannot disturb the closing `0/0/0`
assertion, which only diffs `demo-pm/` paths. Full recipe + idempotency guard:
`references/gitignore-sync-and-live-repo-edits.md` (that file also records the dated-root-`tmp_*`
dir exclude gap found the same run).

**A second keyring flip can land between the pre-flight guard and the pre-push guard — run the
SWITCH and the SCRIPT in one shell call** (verified 2026-11-16: two flips in one run, the 10th and
11th; the pre-push guard caught the second). For Method B this is stronger than the git-push
one-liner: `unset GITHUB_TOKEN; [ "$(gh api user --jq .login)" != "$REPO_OWNER" ] && gh auth switch
--user "$REPO_OWNER"; python3 -u .../gh-api-standalone-subtree-backup.py` — the script's own blob
POSTs then inherit the identity you just verified, with no window to re-flip. Result that run:
0 aborts, 0 blob 404s.

**A pre-push probe reads PROBE-time state; the uploaded blob carries UPLOAD-time state**
(verified 2026-11-15). `characterize-diff-vs-prev-head.py` ran before the push and showed
`cron/jobs.json` task-polling `completed` 6915 -> 6962 with `updated_at` 20:00:50. The scheduler
then ticked (20:01:39) **between the probe and the blob POST**, so the pushed blob carried
6963 / 20:01:39. The run note quoted the stale 6962 and needed a third push to correct one number.

Rule: for any file the scheduler rewrites every tick — `cron/jobs.json` counters/`updated_at`/
`last_run_at`, the `memories/*.md` header date — re-read the **remote** blob after the push and
quote those values, never the probe output:

```bash
gh api repos/OWNER/REPO/contents/demo-pm/cron/jobs.json --jq '.content' | base64 -d > /tmp/remote_jobs.json
python3 -c "import json;d=json.load(open('/tmp/remote_jobs.json'));print(d['updated_at'],[j['repeat'].get('completed') for j in d['jobs']])"
```

`characterize-diff-post-push.py` shares the same blind spot when it runs before the tick (`+A/-D`
line counts are still trustworthy; the embedded counter VALUES are not). Cheap guard: the closing
preflight already proves remote == local, so a remote-vs-local read of one scheduler file is the
confirmation step, not extra work.

**The flip can be lost even when the check sits in the SAME shell call as the script**
(verified 2026-10-25). Sequence: switch → verify `push=true` → (same `terminal` call)
`A=$(gh api user ...)` reads the owner → script starts → first blob POST 404. So
"check immediately before the run" is necessary but **not sufficient**: the only reliable
recovery is the documented one — treat every blob-404 as a flip, `gh auth switch` again,
and plain re-run (blob SHAs idempotent, costs nothing). Do not tighten this into a polling
loop before the script; that just widens the window. Two flips in one run is a new
severity data point, not a new mechanism.

**Re-confirmed 2026-10-30 with the tightest window yet:** switch verified
`push=true`, then the two-read check glued to the script invocation (~20 s later,
same `terminal` call) already printed `ACTIVE=OnePlusNTester PUSH=false`, and attempt 1
died on the first blob 404. That makes **4 flips in 6 days** (10-25 twice, 10-27, 10-29,
10-30) against a clean 10-26/10-28 pair — the flip is bursty, so a clean run says nothing
about the next one. Practical consequence: do NOT spend calls trying to *prevent* the flip
(no switch-verify loops, no adding a third read). Budget the abort instead — every run's
first blob POST may 404, and the cost of recovery is one `gh auth switch` + one plain re-run.

**Maintain this table with one row per run** — the row belongs in the daily follow-up
commit alongside the run note, the index bullet, and the SKILL.md `latest:` pointer.
It is the only continuous record of the 422-race / account-flip recurrence, so a
skipped row makes the pattern look rarer than it is. (09-29 and 09-30 originally
shipped without rows; backfilled 2026-09-30.)

### A DETECTED flip must be acted on in the same shell call — guard, never a bare echo (2026-11-13)

The pre-push read is worth exactly as much as the branch it feeds. Verified 2026-11-13:
the pre-flight (separate `terminal` call, ~1 min earlier) read `OnePlusNDev` owner
`push=true`; the pre-push read glued to the script printed **`OnePlusNTester`** — the
**7th flip in the record** — but it was written as a bare `echo`, so the script ran
anyway and attempt 1 died at the FIRST blob with `FATAL uploading demo-pm/cron/jobs.json:
gh: Not Found (HTTP 404)`. That abort was completely preventable: the detection had
already happened, one line before the failure. `gh auth switch` + plain re-run then
finished the run cleanly, but the day's single budgeted abort was spent on a known state.

Use a GUARD, not a log line:

```bash
ACT=$(gh api user --jq '.login')
PUSH=$(gh api repos/OnePlusNDev/hermes-config --jq '.permissions.push')
if [ "$ACT" != "OnePlusNDev" ] || [ "$PUSH" != "true" ]; then
  unset GITHUB_TOKEN; gh auth switch --user OnePlusNDev
  echo "switched -> $(gh api user --jq '.login')"
fi
cd /tmp && REPO_OWNER=OnePlusNDev python3 -u <script> > /tmp/backup_run.log 2>&1; echo "exit=$?"
```

Two distinct loss modes now on record, do not conflate them:
- **check loses the race** (10-25, 10-30, 11-02): the read shows the owner, the flip lands
  between the read and the blob POST → unavoidable, budget the abort.
- **check wins and is ignored** (this run): the read shows the wrong account and the run
  proceeds regardless → fully avoidable; the guard form above removes it entirely.
Only the first justifies "budget the abort"; the second is a scripting slip, not a race.

**Confirmed 2026-11-14 — the first run to open under the guard form:** pre-flight read
`OnePlusNTester` / `permissions.push=false` (the **8th** flip in the record, 11-13 was the 7th),
the guard branch switched + re-verified `push=true`, and the whole run finished **first-try with
0 aborts** on both the main and the follow-up commit. The same detected state that cost an abort
on 11-13 became a no-op. Cost of the guard: one extra `gh api repos/.../ --jq '.permissions.push'`
call per push — keep it, including on the follow-up, which is a second full push and hits the same
keyring race.

### The run note's post-push numbers describe the MAIN commit — the final tree is one blob larger

`post-push-verify.py` right after the main commit reports the main-commit state
(2026-11-13: `demo-pm` 287 blobs == local 287). The follow-up commit then adds the run
note itself, so re-running the same probe after the follow-up reports **288 == local 288**
(and total 307 with siblings). Both statements are true at their moment, but a later
reader who compares the note's 287 against the repo's 288 will read drift. Either say
"at the main commit" / "after the follow-up" explicitly, or run the probe a second time
after the follow-up and quote the final pair — the second run is cheap (one GET tree +
one raw config fetch) and doubles as a leak/key re-check on the tree that actually ships
the run note.

**Step 5 (subtree build) can hang for minutes even when the API is healthy — plain re-run, budget ONE.**
Verified 2026-10-24: the main push was first-try with 11 blobs, but the *follow-up* run's 4
blobs all uploaded fine and then Step 5 never returned — `terminal(timeout=300)` killed it
with the log ending at `=== Step 5: building profile subtree ===` and the remote HEAD still
at the pre-run SHA (so nothing half-committed). A quick `preflight-backup-scan.py` (GET tree)
answered in seconds, proving the API was reachable — the hang was in one of the ~40 small
`POST /git/trees` calls the recursive build fires. The plain re-run completed Step 5 -> commit
-> ref in one pass, blob SHAs identical (idempotent, so the retry costs nothing but the tree
POSTs). Rules: (1) treat a Step-5 hang exactly like the 422 race — ONE plain re-run, no
script edits; (2) a still-unchanged remote HEAD is the proof that nothing was half-committed,
so never "clean up" a commit that was never created; (3) do NOT write `no network flakiness`
in the run note until the follow-up commit has also landed green.

**Same-day repeat runs** (first hit 2026-10-03, which ran at both 10:36 and 20:00 CST): the
daily run-note filename is `YYYYMMDD.md`, so a second run on the same date takes a
`YYYYMMDDb.md` suffix (e.g. `demo-pm-backup-workflow-20261003b.md`) and gets its own table row
(labelled `2026-10-03 (2nd, HH:MM)`) and its own index bullet. This keeps each run's record
atomic and the index `grep -c '<file>.md' == 1` verification clean — appending a second section
to the existing same-date file instead would make that check read 2 and hide a real duplicate
from a future run. The SKILL.md `latest:` pointer stays at the date and is **not** re-bumped.

Note (2026-09-21): the remote ref can advance between the **preflight** and the
**backup script's own Step 2** (the script re-reads it, so this is harmless — it
just means the diff counts you saw in preflight may be recomputed against a newer
HEAD). Run `scripts/post-push-verify.py` *after* the commit, not after the
preflight, for the authoritative numbers.

## Known gh keyring accounts — the flipper set is OPEN

`gh auth status` on this machine lists SIX accounts: **`OnePlusNDev`** (owns
`hermes-config` — the ONLY valid push target), plus `OnePlusNTester`,
`OnePlusNPM`, `zhangtbj`, `JungleAssistant`, `OnePlusNBoss`. The active account
flips among them between (and sometimes during) runs — **two flippers were
brand-new on first appearance** (`zhangtbj` 2026-09-26, `JungleAssistant`
2026-10-07), so treat the set as open-ended and **never** treat a recognized
login as safe-to-skip. A blob POST returning HTTP 404 (not 403) is
the classic symptom of a mid-run flip. (The roster above is a snapshot —
re-derive it with `gh auth status` each run; the *lesson*, not the exact list,
is what's durable.)

### `gh api user` is NOT a sufficient flip detector — read `permissions.push`

Verified 2026-10-24 (first time this signature appeared): `gh api user --jq '.login'`
returned **`OnePlusNDev`** — the repo owner, i.e. exactly the value the check-twice rule
tells you is fine — yet the very next call,
`gh api repos/$OWNER/$REPO --jq '.permissions'`, returned
`{"admin":false,"push":false,"pull":true,...}`. `gh auth status` then showed
**`OnePlusNTester`** as the *active* account. So the keyring race can hand `gh api user`
the owner's identity while the requests are actually authenticated as a read-only sibling.

Why this matters: every previously documented symptom is **late** — a blob `HTTP 404`,
a `403 denied to <X>`, or a ref-PATCH 422. This one is **pre-flight and cheap**. Rules:

- Treat the preflight as **two reads**: `gh api user --jq '.login'` AND
  `gh api repos/$OWNER/$REPO --jq '.permissions.push'`. The owner always has
  `admin=true/push=true`; `push=false` **while `gh api user` names the owner** means a
  sibling account is active → `gh auth switch --user $REPO_OWNER` (after
  `unset GITHUB_TOKEN`) and re-read both.
- Never conclude "no switch needed" from the login alone. On 2026-10-24 the login check
  said owner and the permission check said read-only; the switch was required and then
  held for the whole run.
- A `push=false` preflight is **not** a permissions/repo problem — do not go hunting for
  collaborator access or repo visibility. Switch accounts first, re-read, and only then
  investigate.

### The mirror case: `permissions.push=true` on the WRONG account (2026-10-27)

Verified 2026-10-27 — the exact inverse of the 10-24 signature, and the more dangerous
one because it looks *healthy*: `gh api user --jq '.login'` → **`OnePlusNTester`** while
`gh api repos/$OWNER/$REPO --jq '.permissions.push'` → **`true`**. (That sibling account
now holds write access, so the permission probe — the whole remedy of the 10-24 section —
passes on the wrong identity.) The first blob POST then died
`FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)`.

So neither read is sufficient alone; the preflight must assert **both**:

```bash
ACTIVE=$(gh api user --jq '.login')
PUSH=$(gh api repos/$REPO_OWNER/hermes-config --jq '.permissions.push')
# proceed ONLY if ACTIVE == $REPO_OWNER  AND  PUSH == true
```

- `ACTIVE != REPO_OWNER` → switch, regardless of `push`. Do not reason "it has push, so
  it's fine" — blob POSTs 404 for a non-owner identity even with write access.
- `ACTIVE == REPO_OWNER && PUSH == false` → switch (the 10-24 signature).
- A login-only check would have waved this run through; a permission-only check would
  have too. Keep both lines in the same shell call as the script invocation, and accept
  that even that can be undone (see the 10-25 section above) — the real recovery remains
  "every blob-404 is a flip → switch → one plain re-run".

## Shared `/tmp` payload namespace — sibling profiles delete our payload files

**Hit 2026-09-23 on attempt 1** (the first run of the day):

```
FATAL uploading demo-pm/skills/devops/hermes-profile-backup/SKILL.md:
open /tmp/gh_payload_1790164860156_67749.json: no such file or directory
```

It died on the **largest** payload (~100 KB `SKILL.md` → base64 ≈ 135 KB) after two small
blobs had uploaded fine. The payload file had been written moments earlier, so this is not
a write bug: something **deleted it mid-run**.

**Root cause (confirmed by grep):** the **demo-tester profile's cron job blanket-cleans
the shared `/tmp/gh_payload_*.json` namespace** — its own skill notes describe reaping
"200+ files from sibling sessions" and its logs contain the literal
`rm -f /tmp/gh_payload_*.json`. Both profiles used the *same* prefix in the *same* `/tmp`,
so a sibling's tidy-up deletes OUR in-flight payloads.

**Fix (applied 2026-09-23 to `scripts/gh-api-standalone-subtree-backup.py`):**

```python
_PAYLOAD_DIR = tempfile.mkdtemp(prefix="hermes-backup-payload-")
...
payload_file = os.path.join(_PAYLOAD_DIR, f"payload_{int(time.time()*1000)}.json")
```

A private per-process directory, with a prefix that does **not** match the
`gh_payload_*` glob → sibling clean-ups cannot see our payloads.

Rules:
- If you ever see `FATAL uploading <path>: open /tmp/gh_payload_...: no such file or
  directory`, do **not** treat it as a permissions/disk problem. Just re-run (blob SHAs
  are idempotent) — but also check that the private-dir fix is still in the script.
- More generally: **never assume `/tmp/<generic-name>` is yours** on this machine. Sibling
  profiles run concurrently and some of them sweep shared globs. Use `mkdtemp`.
- This is a *different* failure mode from the network `i/o timeout` in
  `network-flakiness-and-verify-tooling.md` §1: same "just re-run" remedy, entirely
  different cause. Read the error string before reaching for the network explanation.

## Sibling advance BETWEEN the main and follow-up commit is harmless

The daily flow is **two** commits: the main backup, then the follow-up (run note + index
bullet + SKILL.md `latest:` + practice-notes row). A sibling profile can push inside that
window, so the follow-up's Step 2 legitimately prints a remote HEAD that is **not** our
main commit. Verified 2026-10-19: main `8f60c15f`, follow-up Step 2 saw `1eeface2`
(a `demo-dev`/sibling push landed in between).

This is **not** a lost commit and **not** a ref-PATCH 422 race. The script re-reads the
base top-level tree at Step 2 and only swaps the `demo-pm` entry, so the follow-up is a
normal fast-forward **on top of** the sibling's commit and the sibling's files are
preserved by construction (post-push verify confirmed `demo-dev 5, demo-tester 8,
tester-01 5` intact).

Do **not** re-run the main backup, and do **not** try to "reset" the ref. Verify instead:

1. our main commit still exists — `gh api repos/$OWNER/$REPO/git/commits/<main-sha>`;
2. the follow-up commit's parent == the sibling HEAD the script printed at Step 2;
3. closing preflight reports `Modified: 0, New: 0, Deleted: 0`;
4. `post-push-verify.py` shows `demo-pm` blobs == local file count and siblings intact.

A same-day lesson on the other probe: running `characterize-diff-vs-prev-head.py` twice
(once for the tail, once for the head) still happens even though
`run-note-diff-characterization.md` documents the rule — a pitfall buried in a reference
file does not get read mid-run. SKILL.md now carries the "run ONCE → file → slice" rule
inline at the probe pointer for that reason.

## Invoking the Method B script (cron, macOS)

⚠️ **Never pass `--help` (or any flag) to `gh-api-standalone-subtree-backup.py` to inspect
its interface — it has NO argument parser and will immediately start a real backup run.**
Verified 2026-11-02: `python3 gh-api-standalone-subtree-backup.py --help` ran the script
for real, and because the gh keyring had flipped to `OnePlusNTester` it died at the first
blob with `FATAL uploading demo-pm/cron/jobs.json: gh: Not Found (HTTP 404)` — i.e. a
"read the help" call consumed the day's one budgeted abort and was then misattributed to
`--help` having some effect. Read the interface from the source instead:

```bash
grep -nE "sys\.argv|argparse|def main|^EXCLUDE" \
  ~/.hermes/profiles/demo-pm/skills/devops/hermes-profile-backup/scripts/gh-api-standalone-subtree-backup.py
```

Same caveat for the other probes in `scripts/`: they are zero-arg (or `--commit=` only),
so an unrecognized flag is silently ignored rather than rejected. A no-arg run is the
*mutating* run — never fire one as a "harmless probe". The only safe pre-run probes are
`preflight-backup-scan.py` (read-only diff + token scan) and
`characterize-diff-vs-prev-head.py` (read-only, needs `--commit=<full 40-char sha>`).

Do **not** prefix the invocation with the shell's `timeout` command — macOS ships
no GNU `timeout` binary, so `timeout 570 python3 gh-api-standalone-subtree-backup.py`
dies instantly with `timeout: command not found` (hit 2026-09-22). Use the
`terminal` tool's own timeout parameter instead (`terminal(..., timeout=600)`), or
`gtimeout` if coreutils is installed. Plain invocation pattern:

```bash
cd /tmp && REPO_OWNER=OnePlusNDev python3 \
  ~/.hermes/profiles/demo-pm/skills/devops/hermes-profile-backup/scripts/gh-api-standalone-subtree-backup.py
```

Running it from `/tmp` with the script path under `~/.hermes` is fine in cron mode
(no tirith hit); a clean 6-blob + subtree + commit pass finishes well inside 600 s.
Pipe through `| tail -70` — the script's useful output is the Step 1–7 log.

## Characterizing the M set for the run note

After the push, classify each `M` as routine runtime churn vs benign carry-over
doc lag with `scripts/characterize-diff-vs-prev-head.py` — pass the **pre-push**
remote HEAD (the SHA the backup script logged at Step 2, or
`--commit=<your backup commit sha>`, which derives `parents[0]`).

Diffing against the CURRENT remote is the trap: right after a push the current
remote tree equals local, so everything reads `IDENTICAL` and you learn nothing.
Recipe + reading guide + worked example:
`references/run-note-diff-characterization.md`.

**Always pass the SHA — never run it with no argument.** The no-arg default derives
`parents[0]` of the *current* main, and because every day's run ends with a follow-up
commit, that parent is yesterday's **main** commit, not yesterday's remote HEAD. Result
(2026-10-27): the probe reported `MODIFIED 8 / ADDED 1` while preflight against remote
HEAD reported `6 M / 0 A / 0 D` — the extra three were yesterday's follow-up contents
(`SKILL.md` `latest:`, `dated-runs-index.md` bullet, and the previous day's run note
reading as ADDED). Reading that as "exclude drift" or re-running the probe wastes a
cycle; the signature to recognize is **exactly +1 A (a `demo-pm-backup-workflow-YYYYMMDD.md`)
and +2 M (SKILL.md + dated-runs-index.md) over the preflight count**.

Prefer `--commit=<your main backup commit sha>` (its `parents[0]` *is* the true pre-push
HEAD), or pass the SHA the script logged at Step 2. Then state the authoritative diff in
the run note from the **preflight** numbers and treat the characterize output as the
per-file explanation only.
