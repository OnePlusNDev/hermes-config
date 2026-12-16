# Network flakiness, retry discipline, and verify-tooling gotchas

Companion to `scripts/preflight-backup-scan.py` (pre-push) and
`scripts/post-push-verify.py` (post-push). Verified 2026-09-16 on a run that
required three attempts and produced one false FAIL from the verifier itself.

## 1. A mid-phase `i/o timeout` is NOT a partial failure — plain re-run

2026-09-16: attempts 1 and 2 aborted with
`dial tcp 20.205.243.168:443: i/o timeout` — the first on the LAST blob POST,
the second on the initial `git/trees/<sha>?recursive=1` GET. Attempt 3 uploaded
all 8 blobs and pushed first-try, no intervention.

Rules:
- Blob SHAs are idempotent. A re-run re-uploads only what is missing and
  re-parents the same commit on the current HEAD. Re-running is the whole fix.
- Do NOT treat it as a partial backup: no rebase, no tree surgery, no manual
  re-parent, no "recovery" commit.
- Do NOT abandon the run and report failure — the first attempts already
  uploaded blobs successfully.
- A `FATAL ... i/o timeout` line can appear BEFORE the successful step lines in
  the captured output (stderr/stdout interleaving). Read the whole tail before
  concluding which phase died.

## 2. `curl https://api.github.com` returning `000` is not evidence of failure

Same moment as the timeouts above, `curl` returned `000` three times in a row
while `gh api repos/<owner>/<repo>/git/refs/heads/main` answered 5/5 retries
immediately afterwards. `curl`'s TLS/transport path in cron mode is simply less
reliable than `gh`'s here.

Use this as the go/no-go probe before deciding the network is down:

```
for i in 1 2 3 4 5; do gh api repos/<owner>/<repo>/git/refs/heads/main --jq '.object.sha[:12]'; done
```

5/5 answers means connectivity is fine — re-run the backup script. Only if `gh`
also fails repeatedly is it a real outage.

## 3. Verify-probe bug: `/contents/` needs `--jq .content`, not `--jq .`

`scripts/post-push-verify.py` false-FAILed on its first execution with
`[FAIL] config.yaml decodes: Incorrect padding`. Root cause: its `gh()` helper
hardcoded `--jq "."`, so the `/repos/{o}/{r}/contents/{path}` call returned the
whole JSON envelope (`{"content": ..., "encoding": "base64", ...}`) and the
script base64-decoded THAT instead of the `content` field.

Fix applied: `gh()` takes a `jq="."` parameter; the config.yaml call passes
`jq=".content"`.

Triage rule for any `Incorrect padding` / garbage-decode in a verify probe:
check the `--jq` filter BEFORE believing the leak claim. Confirm by hand —
`gh api repos/{o}/{r}/contents/{path} --jq '.content'` — then base64-decode and
compare byte-for-byte against the local file. A real leak and a decode bug look
identical from the probe's exit code.

## 4a. Attributing a ref-PATCH 422: list recent commits, and get the endpoint right

After `FATAL ref update: ... (HTTP 422 Update is not a fast forward)`, the plain
re-run fix is documented — but the **run note / practice-notes row** also needs the
cause. List the last few commits and name the sibling run that advanced HEAD:

```bash
gh api "repos/$OWNER/$REPO/commits?per_page=4" \
  --jq '.[] | "\(.sha[0:12]) \(.commit.author.date) \(.commit.message | split("\n")[0])"'
```

Endpoint gotcha (hit 2026-10-21): **`/git/commits?per_page=4` returns HTTP 404
`{"message":"Not Found"}`** — the list endpoint is `/commits`, not `/git/commits`.
A 404 here looks like a missing repo or an auth/account problem; it is neither,
just the wrong path.

⚠️ **Correction (verified 2026-11-12): `/git/commits/<sha>` is NOT reliably valid either —
an abbreviated SHA 404s.** Both `gh api .../git/commits/065dc96e4192` and
`.../git/commits/e69ffed97a2e` returned `{"message":"Not Found"}` (twice each), right after
the SAME SHAs appeared as `sha[0:12]` in the `/commits` list — so the objects existed and the
path form was the problem. Do **not** escalate to "repo/account broken" or start re-authing on
a 404 from `/git/commits/<anything>`. Use the list endpoint and match on the prefix:

```bash
gh api "repos/$OWNER/$REPO/commits?per_page=5" \
  --jq '.[] | "\(.sha[0:12])  \(.commit.author.date)  \(.commit.message | split("\n")[0])"'
```

**Same call attributes a sibling that landed between preflight and Step 2** (not just a 422):
2026-11-12 the preflight read `e69ffed97a2e`, Step 2 read `065dc96e4192` — the list showed
`065dc96e4192 backup: demo-dev profile config (2026-11-12)` at 12:01:26Z, i.e. a sibling cron
between the two probes. Quote BOTH SHAs in the run note (template rule), and name the sibling
from this call rather than guessing from the profile name.

Verified 2026-10-21: preflight saw HEAD `68d5da9921bc`, the first commit `e69fffb3c243`
was rejected 422, and `/commits` showed `e2edf5ebcbf3 backup: demo-dev profile config
(2026-10-21)` at 12:00:55Z — i.e. a sibling profile's cron landed ~2 min before our
ref PATCH. That is the fastest and only authoritative way to say *which* run beat us
(and it confirms the loss is a race, not a bad tree).

## 5. Size numbers: characters vs bytes

Run notes have quoted remote `config.yaml` as `16835` since ~09-15. That is a
**character** count from `len(str)`, not bytes — the file holds CJK comments.
True byte length is **17021**. The 186-char gap is the multi-byte savings.

Rule: when reporting or comparing file sizes, use `len(bytes)`. A `len(str)`
figure derived from `decode("utf-8", "replace")` will silently under-report and
make two identical files look different in size while their blob SHA matches.
Blob SHA equality is the authoritative identity check — trust it over any
size arithmetic.

## 6. A mid-script `unexpected EOF` leaves partial-looking output — re-run, never report FAIL

Verified 2026-10-25, on the **closing** probes (after a clean follow-up push), both
scripts died mid-run with a transport EOF while auth was demonstrably fine:

- `preflight-backup-scan.py` exited **1** having printed only
  `Local files (after excludes): 264` — the fatal line was
  `GH API error: Get ".../git/trees/<sha>?recursive=1": unexpected EOF`
- `post-push-verify.py` exited **1** after its structural checks had already
  **PASSed** (`demo-pm blobs: 264`, siblings intact), dying on
  `GH API FAIL .../contents/demo-pm/config.yaml: ... EOF`

At that moment `gh api user` → `OnePlusNDev`, `permissions.push=true`, and a 3×
`git/refs/heads/main` probe answered 3/3. Plain re-runs of both scripts: preflight
`Modified: 0, New: 0, Deleted: 0`; verify **ALL CHECKS PASS**.

Rules:
- `EOF` / `unexpected EOF` / `connection reset` = **transport**, not a verification
  verdict. A non-zero exit from either probe is not by itself evidence of anything.
- A **truncated preflight** (only `Local files…` printed) must never be read as
  "no changes" *or* as a diff failure — it never reached the diff.
- A **partial verify** that PASSed structure and then EOF'd is not a leak/FAIL:
  do not push a correction commit and do not start tree surgery. Re-run the probe.
- Keep the go/no-go probe from §2 (3–5× `git/refs/heads/main`) as the gate; only a
  repeated `gh` failure means a real outage. `curl` remains the wrong probe.
- Same remedy as §1 and the Step-5 hang: ONE plain re-run. Probing is cheap; a
  speculative "recovery" commit is not.

## 7. All-HTTPS egress outage: `GUARD: login=` EMPTY is transport, NOT a keyring flip (2026-12-14)

The guarded runner exited 9 with:

```
GUARD: login= push= script=gh-api-standalone-subtree-backup.py
FATAL: active account is , expected OnePlusNDev (keyring re-flip? re-run)
```

An **empty** login means `gh api user` itself never answered. A keyring flip shows a
wrong-but-NON-EMPTY login (`OnePlusNTester`). Do NOT run `gh auth switch` / `gh auth login`
on the empty-login line.

`gh auth status` compounds the confusion: during the outage it printed
`X Failed to log in to github.com account ... (keyring) — The token in keyring is invalid`
for EVERY stored account. The tokens were fine. Never re-auth/logout on that message while
HTTPS is down — probe the transport first.

Triage (all observed this run):
- `curl -sS -o /dev/null -w '%{http_code} err=%{errormsg}\n' --max-time 20 https://api.github.com/rate_limit`
  -> `000 err=LibreSSL SSL_connect: SSL_ERROR_SYSCALL`. Same on github.com AND example.com
  (so it is egress, not GitHub). Python `urllib` -> `SSLEOFError`.
- `socket.create_connection(("api.github.com", 443))` SUCCEEDS with laddr `198.18.0.1`
  (TUN fake-IP range) -> TCP accepted by the local TUN client (Clash Verge / verge-mihomo was
  running); the tunnel is flapping, not DNS. Neither `-4`, `env -u SSL_CERT_FILE` (value was
  the normal `/private/etc/ssl/cert.pem`), nor `-x http://127.0.0.1:10808` helped
  (`invalid version in initial SOCKS5 response` — not an HTTP/SOCKS proxy).
- Recovery probe (bounded, ~90 s):
  `for i in 1 2 3 4 5 6; do code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 https://api.github.com/rate_limit); echo try$i=$code; [ "$code" = 200 ] && break; sleep 15; done`
  -> 200 on try 6. Immediately re-ran the guard -> clean first-try commit.
- Cost: **0 API mutations, 0 of the 1-re-run budget spent** (that budget is for the ref-PATCH
  422 race only; a transport outage before any API write is not an abort).

While the link flaps, retry in a loop rather than once: `characterize-diff-vs-prev-head.py`
died twice on `gh api .../git/blobs/<sha>` EOFs and succeeded on attempt 3 with
`for i in 1 2 3; do python3 -u ... > log 2>&1 && break; sleep 5; done`.

Exit-code trap: `python3 preflight-backup-scan.py 2>&1 | tail -30` returns **tail's** exit
code (0) even when the probe died on `GH API error: ... EOF`. Judge by the output containing
a `Modified: ...` line, never by `$?` of a piped call.

## 8. Characterize probe dies on its LAST file -> count script reports `+0/-0` for it (2026-12-15)

`characterize-diff-vs-prev-head.py <pre_push_sha>` fetched 6 of 7 blobs, then crashed on the
last one (`subprocess.TimeoutExpired: gh api .../git/blobs/<sha>` after 120 s). Runs 2 and 3
died earlier, on the `git/trees/<sha>?recursive=1` GET (`EOF`) — so the retry loop from §7
is not always enough on a flapping link.

**Trap:** `count-diff-lines-per-file.py /tmp/chardiff_<date>.log` still exits 0 on that
truncated log and prints a row for the uncharacterized file as **`+0/-0`** (its section has no
hunks). Blindly pasting that TOTAL under-counts the diff AND would state "no change" for a
file that really changed (`hindsight-daemon-recovery/SKILL.md` was +1/-0 that day).
Always check the log's tail for a `Traceback` before quoting counts; the log's own header
(`MODIFIED N`) is the number of files that must each have a `--- prev / +++ local` pair.

**Per-file fallback (cheap, no auth needed, works when the tree endpoint is what's failing):**
fetch just that blob via the contents API with a retry loop and diff locally:

```bash
for i in 1 2 3 4 5; do
  gh api "repos/$OWNER/$REPO/contents/demo-pm/<path>?ref=<PRE_PUSH_SHA>" --jq .content > /tmp/b64.txt \
    && [ -s /tmp/b64.txt ] && break
  sleep 8
done
base64 -d < /tmp/b64.txt > /tmp/prev.md
diff -u /tmp/prev.md ~/.hermes/profiles/demo-pm/<path> | head -80
diff -u /tmp/prev.md ~/.hermes/profiles/demo-pm/<path> | grep -c '^+[^+]'   # +A
diff -u /tmp/prev.md ~/.hermes/profiles/demo-pm/<path> | grep -c '^-[^-]'   # -D
```

Gotcha: the retry guard must test the output **non-empty** (`[ -s /tmp/b64.txt ]`), not just
the exit code — a failing `gh api` piped into `base64 -d` produced an empty `/tmp/prev.md`
that then diffed as "everything added" (`@@ -0,0 +1,152 @@`). An empty prev file means the
fetch failed, not that the remote file was empty.

## 9. `cron/jobs.json` can re-dirty BETWEEN attempt 1 and the 422 re-run (2026-12-15)

The notes cover jobs.json re-dirtying between the main commit and the follow-up. On a 422 day
it also re-dirties between **attempt 1 and the budgeted re-run**: that run's `jobs.json` blob
changed `3f8da872ecba` -> `88a0f8de5123` while the other 6 blob SHAs were byte-identical, and
the diff shape stayed `7 M / 0 A / 0 D`. So a differing blob SHA on the re-run is expected
churn for `cron/jobs.json`, not a sign that something else moved — quote the attempt-1 blob
SHA and the attempt-2 blob SHA in the run note so the next reader sees it was churn.
