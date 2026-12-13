# Characterizing the M set for the run note (why each file changed)

Every daily run note carries a Diff section, and the useful part is the *reason*
each file changed — "routine runtime churn" vs "benign carry-over lag" (a doc
edit written AFTER the previous run's follow-up push, so that run's
`Modified: 0, New: 0, Deleted: 0` assertion legitimately did not hold).
Getting this wrong turns a normal ordering quirk into a phantom "lost commit".

The run-note template asks for this classification. Since 2026-09-27 it is a
script (`scripts/characterize-diff-vs-prev-head.py`) rather than eyeballed SHAs.

## The trap: never diff against the CURRENT remote

Right after a successful push the current remote tree EQUALS local — so any
"compare local against remote" probe reports every file `IDENTICAL` and you learn
nothing.

Verified 2026-09-27: a naive `gh api repos/O/R/contents/<path>` fetch (no `ref=`)
returned the content we had *just pushed* for all 4 files and printed
`IDENTICAL (unexpected)` for each. You must name the HEAD that was current
BEFORE your commit — i.e. the parent of your backup commit.

## Run it

```bash
cd /tmp && REPO_OWNER=OnePlusNDev python3 -u \
  ~/.hermes/profiles/demo-pm/skills/devops/hermes-profile-backup/scripts/characterize-diff-vs-prev-head.py \
  <PRE_PUSH_HEAD>              # or --commit=<your_backup_commit_sha>
```

`<PRE_PUSH_HEAD>` is the SHA the backup script logged as `Remote HEAD:` at
Step 2 of the clean attempt — and also `parents[0]` of your backup commit, which
`--commit=` derives for you. With no argument it derives `parents[0]` of the
current remote `main` and prints a warning (correct only when no sibling commit
landed after yours).

**Pass the FULL 40-char SHA — a short SHA 404s, and the 404 looks exactly like an
account flip.** Verified 2026-10-31: `--commit=6f1fca687f40` (the 12-char form every
other `gh` command in these notes accepts) died with

```
RuntimeError: gh api repos/OnePlusNDev/hermes-config/git/commits/6f1fca687f40 failed:
gh: Not Found (HTTP 404)
```

`/git/commits/{sha}` does **not** expand abbreviated SHAs, while
`/git/refs/heads/main --jq .object.sha` prints the full 40 — so the value you have
in hand from a log line is usually the short one and needs the full SHA copied from
the backup script's own `Commit:` line (`6f1fca687f406494b16f15ffa6a02bc1b2c89d2f`).
Before diagnosing any 404 in the probe as an auth/keyring flip, re-try with the full
SHA and confirm with `gh api user --jq .login` — a genuine flip also 404s, so only
the full-SHA retry distinguishes them (this run: user was `OnePlusNDev` all along,
no flip, and the full-SHA call exited 0 immediately).

## Pick the anchor AFTER the push — a preflight SHA can be stale

The authoritative anchor is `parents[0]` of your backup commit. Prefer
`--commit=<main_commit_sha>` **after** the backup script returns over any SHA you
read during preflight, because `main` can advance between preflight and the
script's Step 2 (it routinely does — sibling profiles back up on their own cron).

Verified 2026-09-29: the preflight HEAD was `8122b94d9407`, but a concurrent
sibling backup advanced `main` to `cdcabbeb7545` before the script's Step 2 — so
the script logged `Remote HEAD: cdcabbeb7545` and the commit's parent was
`cdcabbeb7545`, while the preflight log still said `8122b94d9407`.

Characterizing against the preflight SHA is only *usually* harmless: that day the
sibling commit did not touch `demo-pm/`, so both anchors yielded the same `5 M`.
But if the sibling commit HAD touched `demo-pm/`, the M set would be computed
against the wrong tree and could misclassify or omit a file. **When the preflight
SHA and the script's Step-2 SHA differ, re-run with `--commit=<main_sha>` and
cite the `parents[0]` value in the run note.**

Rule of thumb: read the script's `Remote HEAD:` line (Step 2) as it runs; if it
differs from the preflight value, cite BOTH and say which anchor produced the
classification — never quote a single SHA as if it were the only HEAD that day.

**A session-start refs read is NOT an anchor (verified 2026-11-09).** The first
`gh api .../git/refs/heads/main --jq .object.sha` of the run — the one taken to
confirm owner/repo before the security scan — returned `5e1f4d75022c`; a minute
later the preflight read `33fec41e9fc6` because a sibling commit landed in the
gap, and preflight + Step 2 then agreed with each other. Two rules follow:
never cite that opening read in the run note (it may match no commit at all), and
do NOT treat its disagreement with the preflight as a preflight→Step-2 divergence
worth disclosing — the divergence that matters is strictly preflight vs Step 2.

**If you already ran the probe with the preflight SHA, do NOT re-run it**
(verified 2026-11-08, reconciling this section with the run-ONCE rule below).
Sibling profiles back up only their own subtree, so a sibling commit does not
touch a single `demo-pm/` blob: every `M` file is byte-identical at the preflight
HEAD and at the sibling-advanced Step-2 HEAD, and the reported M/A/D set is
correct as printed. Re-running to "fix" the anchor costs a second full pass (one
blob GET per changed file) for a byte-identical answer. What the run note must do
instead is disclose the divergence in one line and state that the shape matched at
each:

> Characterized ONCE pre-push with `characterize-diff-vs-prev-head.py <preflight_sha>`
> → exit 0, `MODIFIED 6 / ADDED 0 / DELETED 0` … plus, in the Execution notes,
> "Preflight read `<preflight_sha>`; the script's Step 2 read `<step2_sha>` — a
> sibling landed in between. The file set and diff shape were identical at each
> (6 M / 0 A / 0 D) and the script parented the commit on the fresh HEAD."

That day: preflight `e56adb10f3cf`, Step 2 `7abe43b6b158` (demo-dev backup, 300
blobs), both `6 M / 0 A / 0 D`, no 422 race. The failure mode to avoid is citing
one SHA silently — tomorrow's reader then sees a baseline that does not match any
commit and suspects a lost push.

Expect `ADDED 0` in steady state — but a non-zero `ADDED` has **two** causes, and
the script's printed hint names only one of them:

1. **Exclude drift** — the script's `EXCLUDE_*` sets have drifted out of sync
   with the backup script's. Re-sync them; not a real diff.
2. **A legitimately new local file** — most commonly the monthly 30-day memory
   archive rollover creating `memories/archive/USER-<YYYYMMDD>.snapshot.md` or
   `memories/archive/MEMORY-<YYYYMMDD>.snapshot.md` (with the matching `ARCHIVE.md`
   row and a `最后更新` bump in the live file). Those snapshots ARE in the include
   list, so the `A` is correct and must be backed up — do **not** "fix" an
   EXCLUDE set to make it vanish. Both memory files roll over independently at
   their own 30-day windows, so expect one `A` roughly monthly: USER.md rolled
   2026-10-11, MEMORY.md rolled 2026-10-29 (next USER window 2026-11-10, next
   MEMORY window ~2026-11-28).

Distinguish by path: an `A` under `memories/archive/` named `*-<date>.snapshot.md`
is category 2 (intended content); an `A` under `tmp*/`, a `*_cache.json`, a root
`health*`/`*.sh` diagnostic, or anything matching a live `EXCLUDE_*` prefix is
category 1 (drift). Verified 2026-10-12: `ADDED 1
demo-pm/memories/archive/USER-20261011.snapshot.md` was the 30-day USER.md
rollover (USER.md's 最后更新 moved 2026-09-11 → 2026-10-11 the same run), **not** an
exclude mismatch — the script's "check EXCLUDE sync" hint is a false alarm here.

3. **A new doc authored by ANOTHER cron job between runs** — nearly always a
   `references/*.md` under a *sibling* skill's directory, because each skill's own
   cron writes its lessons into its own `references/`. Verified 2026-10-17:
   `A demo-pm/skills/devops/pm-triage-cron/references/cron-run-pitfalls.md`
   (2,369 B — the `/tmp` fixed-filename sibling collision + `COUNT:0` crosscheck
   pitfall) appeared in the window between the 10-16 follow-up push and the 10-17
   preflight. It is intended content: back it up, do **not** add an exclude.
   The one extra step vs category 2: it lives under a sibling skill, so read the
   file before upload (`grep -nE 'token|sk-|ghp_|api_key|\.env' <file>`). A triage
   transcript very often quotes a `grep "^GITHUB_TOKEN=..." .env` recipe — a
   variable NAME mention is fine (the preflight token scan passes it, since that
   scan matches full token *values*), a value or a `.env` dump is not.
   Classify it in the run note as "new reference doc, content inspected", e.g.
   2026-10-17's note.
   **Same shape inside THIS skill (verified 2026-10-30):** a `references/*.md`
   authored *after* the previous day's follow-up push also arrives as `A` the next
   morning — that run's recipe file (`references/index-and-table-append-recipe.md`)
   showed up on 10-30 alongside the legitimate `memories/archive/MEMORY-20261029.snapshot.md`.
   `A 2` in one preflight is therefore not automatically drift: check each path
   against categories 2/3 before touching an `EXCLUDE_*` set.

4. **A new SCRIPT under a sibling skill's `scripts/` (verified 2026-11-07).** Same
   shape as category 3, in `.py` form: that run's `A` was
   `demo-pm/skills/devops/hermes-profile-diagnostics/scripts/mem_cleanup_client.py`
   (3,438 B), and it arrived alongside an `M .../hermes-profile-diagnostics/SKILL.md`
   hunk that ADDED the pointer row documenting it. That **pair** is the signature of
   intended content — a skill's own cron documenting its own new helper. Accept it.
   Two cheap checks, because `.py` is also the shape of the temp diagnostics the
   exclude sets are built to catch:
   (a) the owning skill's SKILL.md gained a pointer/reference line for the script —
   visible as a `+` hunk in that skill's `M` block; with no pointer, treat the
   script as suspect and investigate before backing it up;
   (b) content-inspect it (`grep -nE '\.env|TOKEN|API_KEY|token' <file>`) — expect no
   `.env` open and no token value; a `--url`/`--bank` flag helper is normal.
   ⚠️ Do NOT "fix" it with a new `EXCLUDE_PREFIX` entry: that set matches at any
   depth, so a `mem_*`-style prefix would silently delete a legit skill script on
   the next run — the 2026-08-28 blanket-prefix data-loss shape. Skill scripts are
   include-list content, the same class as `references/*.md`.

**Sanity arithmetic beats the presence/absence of `A`:** local count must equal
remote-at-PREV_HEAD count + `New` (`270 == 268 + 2`, 2026-10-30). If that identity
holds and every new path is explained, there is no exclude gap — no matter what
the script's hint says.

## Run it ONCE — write the diff to a file, then slice it

The probe prints a full unified diff per `M` file, so its stdout is routinely
thousands of lines and gets cut by `| head -60` / `| tail -70`. Do **not** run it
twice to see the head and then the tail: every execution re-reads the remote
tree, GETs a blob for each changed file, and (with no argument) derives
`parents[0]`. A second run doubles the API traffic and wall time for information
you already had.

Verified 2026-10-18: a clean 5-M run cost two full passes (~5 redundant blob
GETs) purely because the first output was piped through `tail -70` instead of
being kept.

**Repeat offence 2026-10-19** — same shape (`| tail -45`, then a second run with
`sed -n '1,40p'`). The rule was already written here, which is the point: a
pitfall that lives only in a reference file does not get read mid-run. SKILL.md's
probe pointer now carries the rule inline; keep it there.

Correct shape — dump to your private mkdtemp dir first, then read slices:

```bash
TMPD=$(mktemp -d /tmp/char-XXXXXX)
REPO_OWNER=OnePlusNDev python3 -u <skill>/scripts/characterize-diff-vs-prev-head.py \
  > "$TMPD/char.txt" 2>&1
grep -n '^--- M ' "$TMPD/char.txt"     # indexes every file's hunk block
```

Then `read_file`/`sed -n` only the block you need. (`>` into `/tmp` is fine; a
shell redirect into a `~/.hermes` path trips `tirith:dotfile_overwrite`.)

## Reading the output

- `M <path>  hint: runtime churn ...` — `cron/jobs.json` counters/timestamps and
  `memories/` archive rows. Expected every single day; say so in the note.
- `M <path>  hint: doc edit - benign carry-over lag ...` — a `*.md` under
  `skills/`. Confirm from the printed hunks that it is a lesson/pointer added
  *after* the previous push, then write "carry-over lag, not a lost commit" in
  the run note. If the hunk is older than the last push, something else is going
  on — investigate before claiming lag.
- Anything not matching those two hints — read the actual hunks before writing.

## 2026-09-27 worked example (4 M, 0 A, 0 D)

| File | Hunks | Verdict |
|------|-------|---------|
| `cron/jobs.json` | `completed` +48/+1/+1, `next_run_at`/`last_run_at` → 2026-09-27, `updated_at` today | runtime churn |
| `memories/archive/ARCHIVE.md` | one new 2026-09-26 hindsight reflect row (bank 48 nodes/1228 links, op `6abdae47`) | runtime churn |
| `skills/devops/demo-pm-github-api/SKILL.md` | the account-flip 404 lesson, "更狠的一次（2026-09-26 备份轮实测）" | carry-over lag |
| `skills/devops/hermes-profile-backup/SKILL.md` | "A switch can be undone within a minute — by an account you have never seen." | carry-over lag |

Conclusion written into the note: the last two were written after the 09-26
follow-up push, so 09-26's `0/0/0` closing assertion legitimately did not hold —
ordering, not a lost commit.

## 2026-09-29 worked example (5 M, 0 A, 0 D — and the anchor divergence)

| File | Hunks | Verdict |
|------|-------|---------|
| `cron/jobs.json` | `completed` +48/+1/+1, `next_run_at`/`last_run_at` → 2026-09-29, `updated_at` today | runtime churn |
| `memories/archive/ARCHIVE.md` | one new 2026-09-28 hindsight reflect row (bank 48 nodes/1228 links, op `4fb36962`) | runtime churn |
| `skills/devops/demo-pm-github-api/SKILL.md` | 09-29 filter-sanity lesson (a zero-task account beats `OnePlusNBoss` as a filter-validity probe) | carry-over lag |
| `skills/devops/hermes-profile-backup/SKILL.md` | the `skill_view`-truncation disambiguation ("read_file the on-disk SKILL.md, not the tmp dump") | carry-over lag |
| `references/skill-md-at-cap.md` | 09-28 status figure + the "Which file to `read_file`" trap section | carry-over lag |

This is the run that motivated the anchor section above: the preflight HEAD was
`8122b94d9407`, a concurrent sibling backup advanced `main` to `cdcabbeb7545`
before the script's Step 2, and the commit's parent was `cdcabbeb7545`. Both
anchors produced the same 5 M only because the sibling commit stayed outside
`demo-pm/`.

Note the SKILL.md hunk is `+11` chars and the pointer bump is same-length
(`2026-09-28` → `2026-09-29`), which is how a `latest:` bump fits under the 100K
cap when headroom is ~25 chars — see `references/skill-md-at-cap.md`.

## When the probe dies mid-run — mtime + commit-timestamp fallback (2026-10-22)

Verified 2026-10-22: the probe printed the `cron/jobs.json` block fine, then died on
ARCHIVE.md's blob GET:

```
RuntimeError: gh api repos/.../git/blobs/2157014b8a28 failed:
Get "...": net/http: TLS handshake timeout
```

That is transport flakiness in the *throwaway diagnostic*, NOT a failed backup — the push
had already succeeded (`Done:` + `exit=0`). Do not loop the probe to "make it finish", and
do not describe the run as failed. Classify the remaining `M` files from two cheap
independent signals instead:

1. **Local mtime** — `ls -lT <file> [<file>...]` (macOS `-T` adds seconds).
2. **Previous run's commit times** —
   ```bash
   gh api "repos/$OWNER/$REPO/commits?per_page=6" \
     --jq '.[] | (.sha[0:12] + "  " + .commit.author.date + "  " + (.commit.message|split("\n")[0]))'
   ```
   A demo-pm day leaves TWO commits: `backup: demo-pm <date>` (main) then the follow-up.

Decision rule: mtime **after** the previous run's *follow-up* commit ⇒ carry-over lag (that
run's `0/0/0` legitimately did not hold). mtime *between* main and follow-up ⇒ look closer.
mtime today and well before this run's own push ⇒ fresh same-day work, say so.

### Distinguish it from the cheap case: a plain `EOF` usually deserves ONE re-run (2026-12-10)

Not every mid-run death needs the mtime fallback. Two different failure shapes, two different
responses:

| Symptom | Response |
|---|---|
| `TLS handshake timeout` / repeated transport errors on the SAME blob (2026-10-22) | transport is down for the probe — fall back to mtime + commit timestamps above |
| a single `RuntimeError: ... failed: Get "https://api.github.com/...": EOF` after some files printed | **one plain re-run of the probe** (no argument change), then use that log |

2026-12-10: the probe printed `jobs.json`, `MEMORY.md`, `USER.md` then died with
`gh api .../git/blobs/4919bce421c1 failed: Get "...": EOF` — `exit=1`, 82 lines of log. A plain
re-run exited 0 and characterized all 8 `M` files. This does **not** violate the run-ONCE rule
above: that rule forbids re-running to dodge `head`/`tail` truncation of an already-complete
output, not recovering from a crash. It costs one extra pass, touches no push state, and spends
none of the push script's plain-re-run budget.

Two guards when you take this route:
- **A crashed log silently yields a wrong TOTAL.** `count-diff-lines-per-file.py` on the partial
  log printed `TOTAL: 4 files, +12/-12` for a run whose preflight said `Modified: 8` — the
  counter cannot tell a truncated log from a short one. Always cross-check `TOTAL: N files`
  against the preflight `Modified: N` before quoting counts in the note.
- Judge usability from the last line, not the exit code alone: a log ending in `=== done ===`
  (with `exit=0`) is usable; one ending in a `Traceback` is partial — discard its numbers even
  if the earlier per-file blocks look correct.

2026-10-22 numbers: previous main `8d647b38` 12:03:24Z, follow-up `8a2cb72b78dd` 12:05:28Z
(= 20:05:28 CST). `network-flakiness-and-verify-tooling.md` mtime 20:05:56 — **28 s** after
the follow-up push ⇒ carry-over lag; same verdict for the two 21:05 diagnostics docs; the
`pm-triage-cron` files (mtime 17:31 today) were fresh same-day work. All matched the hints
the probe had already printed before it died.

## Trap: `gh api commits?path=<file>` after the push answers with YOUR OWN commit

`gh api "repos/O/R/commits?path=demo-pm/<file>&per_page=1"` returns the *newest* commit
touching that path — which, immediately after your push, is today's backup commit. Every
`M` file then echoes the same today SHA and you learn nothing about when it last changed
*before* this run. Verified 2026-10-22: four files all answered
`83e91837ceb3  2026-10-22T12:10:53Z  backup: demo-pm 2026-10-22`.

If you genuinely need per-file remote history, pin it to the pre-push tree:

```bash
gh api "repos/$OWNER/$REPO/commits?path=demo-pm/<file>&sha=<PRE_PUSH_HEAD>&per_page=1"
```

Otherwise skip it — the mtime-vs-previous-commit-timestamp route above costs one call
instead of N.

## Do not hand-roll the probe (2026-11-19)

That run's note was characterized by a throwaway `/tmp` script (`parents[0]` → tree
`?recursive=1` → per-file blob GET → `difflib.unified_diff(n=0)`), written because the
SKILL.md pointer was skimmed past. It produced exactly what
`scripts/characterize-diff-vs-prev-head.py --commit=<full main sha>` already produces, at the
cost of a new script that had to be debugged mid-run (see the `gh api` argv trap in
`tooling-gotchas-and-patch-anchoring.md` §8).

**Run the probe first.** Hand-rolling is justified in only two cases: (a) the probe already died
on transport flakiness and you need the remaining files, or (b) you need something it does not
print — e.g. per-file `+N/-N` counts, which `unified_diff(..., n=0)` gives you (skip `+++`, `---`,
`@@` lines when counting). If you do hand-roll, feed it the file list from the **preflight / tree
diff**, never a list you typed: a typed list silently omits a file the moment the M set changes.

Two mechanics worth reusing either way:
- `gh api repos/O/R/git/blobs/<sha> --jq .content | base64 -d` returns the raw bytes with no JSON
  envelope — no Python-side base64 needed, and it streams straight to a temp file for `diff`/difflib.
- The correct baseline is `parents[0]` of the **main** commit, which equals the `Remote HEAD:` line
  the backup script printed at Step 2 — so one `--commit=<full 40-char main sha>` reproduces the
  whole exercise, siblings included.

## Confirmed: `append-run-note-docs.py` in production (2026-11-19)

First real use on the follow-up. Output shape to expect (exit 0):

```
INDEX: appended bullet
ROW: inserted after line 121
INDEX count=1
ROW count=1
OK
```

Order matters — the writer runs **before** the follow-up push (write dated note → write
bullet/row `.txt` files → run the writer → bump SKILL.md `latest:` → push → closing preflight
`0/0/0`). Running it after the push would leave an uncommitted index edit behind, which the next
morning surfaces as a phantom `A`/`M` pair in the preflight.

## `count-diff-lines-per-file.py` takes the DIFF LOG FILE, not a SHA (2026-12-06)

The two diff tools in `scripts/` have **different argument shapes** and it is easy to
assume they match:

```bash
characterize-diff-vs-prev-head.py  <SHA | --commit=<full sha>>   # SHA in
count-diff-lines-per-file.py       /tmp/char-YYYYMMDD.log        # LOG FILE in
```

Verified 2026-12-06: passing the SHA to the counter dies immediately with

```
FileNotFoundError: [Errno 2] No such file or directory: '9b44ae97c50c'
```

— it is `open(sys.argv[1])`, so the SHA is treated as a filename. The correct hand-off
is the redirect target you already made for the ONCE rule above:

```bash
python3 <skill>/scripts/characterize-diff-vs-prev-head.py 9b44ae97c50c > /tmp/char-20261206.log
python3 <skill>/scripts/count-diff-lines-per-file.py /tmp/char-20261206.log
# demo-pm/cron/jobs.json: +10/-10 … TOTAL: 7 files, +63/-14
```

Rule of thumb: the counter is a **pass 2** over pass-1 output, never an independent
probe — if you find yourself wanting to give it a SHA, you skipped the characterize step.

**TOTAL counts only files WITH hunks — never `Modified + New` (verified 2026-12-12).** A new `A`
file has no prev blob, so the characterize log prints `(new file - no prev blob)` and the counter
skips it. On a `8 M / 1 A` day the counter therefore ends `TOTAL: 8 files, +74/-12` while the
preflight listed 9 paths. That is correct arithmetic, not a dropped file: the identity to check is
`TOTAL files == preflight Modified`, and `preflight Modified + New == paths listed`. Getting this
wrong in the other direction is the dangerous one — an 8-file TOTAL against `Modified: 8` looks
fine even when a 9th `M` hunk was truncated away, which is why the guard above pins the comparison
to `Modified` (the crash-truncation case) and this line pins the `A` explanation separately.

## A `(+1/-1)` hunk whose two lines look IDENTICAL — the edit is past the 300-char clip (2026-11-21)

`characterize-diff-post-push.py` clips each diff line at 300 chars. The long single-line bullets in
`demo-pm-github-api/SKILL.md` (the account-drift paragraph is ~1 KB on one physical line) therefore
print an `-`/`+` pair that, as displayed, is byte-identical — you see `(+1/-1)` and no visible change.
Do **not** guess what changed, and do not re-run the probe (it will print the same clip).

Fetch the old blob and diff only that line with `difflib.SequenceMatcher`; it prints just the edited
span with ~60 chars of context on each side:

```python
import subprocess, base64, json, difflib
p = "<local file>"
local = open(p).read().split("\n")[LINE_NO - 1]
sha = subprocess.check_output(["gh","api",
      "repos/OnePlusNDev/hermes-config/contents/<repo path>?ref=<PREV_SHA>","--jq",".sha"]).decode().strip()
blob = json.loads(subprocess.check_output(["gh","api",
       "repos/OnePlusNDev/hermes-config/git/blobs/"+sha]))
remote = base64.b64decode(blob["content"]).decode("utf-8").split("\n")[LINE_NO - 1]
for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None, remote, local).get_opcodes():
    if tag != "equal":
        print(tag, repr(remote[max(0,i1-60):i2+60]), "->", repr(local[max(0,j1-60):j2+60]))
```

The `?ref=<PREV_SHA>` matters — a bare `contents/<path>` returns the blob you just pushed and reports
every line equal. 2026-11-21 result: the hunk appended a new 2026-11-20 复核 clause to the drift
bullet (which is exactly what the run note then described). Keeping this to one blob GET + one
stdout line is cheaper than widening `--max-lines`, which only multiplies the clip.

Corollary for the run note: when the visible hunk proves nothing, describe the file by the sentence
you found with this probe ("+1/-1: appends the 2026-11-20 复核 note that the pre-check-and-switch is
standing practice") rather than writing an unverified "text tweak".

## A diff base older than yesterday's run note = a MISSED TICK, not a sibling (2026-11-23)

`cron/jobs.json` is the only place the scheduler records whether last night's run actually ran.
When the pre-push diff base is more than one day stale — the newest
`references/demo-pm-backup-workflow-YYYYMMDD.md` is two days old, or the pre-push HEAD still
carries state you already described in that older note — do NOT write the usual "a sibling landed
between preflight and Step 2" story, and do NOT assume the previous backup pushed. Check the job
records first:

```bash
gh api repos/OnePlusNDev/hermes-config/contents/demo-pm/cron/jobs.json --jq .content \
  | base64 -d | grep -nE '"(next_run_at|last_run_at|last_status|last_error)"'
```

`last_status: "error"` + `last_error: "RuntimeError: Connection error."` against BOTH the
config-backup and the memory-cleanup job, with no run note for that date and no new
`memories/archive/ARCHIVE.md` section, is the signature of a missed tick — verified 2026-11-23:
the 11-22 20:02 and 21:03 ticks both failed, and the 11-23 run had to catch up.

Consequences to record in the note — none of them are failures of THIS run:
- the `M` set carries N days of churn at once (task-polling `repeat.completed` +96 = two days at
  48/day; config-backup / memory-cleanup counters +2 each). Write "two days at 48/day", not
  "+96 since yesterday".
- `MEMORY.md` / `USER.md` header dates move by N days, and `ARCHIVE.md` holds the section for the
  last day that DID execute — not yesterday's.
- put it in the Result headline: `main commit FIRST-TRY ... ; this run is the catch-up for the
  failed <date> tick`, so tomorrow's reader does not hunt for a missing commit.
- leave the scheduler diagnosis as an open item for the next run. It is scheduler outbound
  connectivity, not the backup path: the same script pushed clean minutes later in the same hour,
  which is exactly the evidence that separates "our push broke" from "the tick never fired".


