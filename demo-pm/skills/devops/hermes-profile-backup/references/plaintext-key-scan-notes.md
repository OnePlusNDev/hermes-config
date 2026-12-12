# Pre-backup plaintext-key scan — patterns, steady state, false positives

Cron backup jobs mandate: BEFORE any upload, check `config.yaml` for a plaintext
`api_key` (incl. an `sk-` prefix). If a real one is found, replace it with a
`key_env` reference BEFORE backing up. This note is the concrete recipe behind
the "Pre-Backup Security Check" section of SKILL.md.

## Scan command set (run all five, in order)
```bash
cd ~/.hermes/profiles/demo-pm
grep -nE 'sk-[A-Za-z0-9_-]{16,}' config.yaml || echo "NO sk- matches"             # task-mandated
grep -nE 'api_key' config.yaml                                                     # list every api_key line
grep -nE "api_key: *['\"]?[^'\"]{4,}" config.yaml || echo "NO non-empty api_key"   # non-empty values
grep -nE 'key_env' config.yaml                                                     # env-var refs
grep -niE '(token|secret|password) *:' config.yaml || echo NONE                    # other secret fields
```

## Why the pattern carries `_` and `-` and starts at `{16,}` (verified 2026-12-02)

`sk-[A-Za-z0-9]{20,}` — the form still quoted in SKILL.md's inline snippet and in the
run-note template's placeholder — **cannot match the modern key formats**:
`sk-proj-…`, `sk-svcacct-…`, `sk-ant-api03-…` all break the character class at the first
hyphen, so only the tail *after* the last hyphen would have to supply 20+ alphanumerics.
A real `sk-proj-…` key sitting in `config.yaml` would therefore scan **CLEAN** under the
narrow form — a silent miss on the one check this job is mandated to perform.

Always scan with the command-set form above, `sk-[A-Za-z0-9_-]{16,}`: the `_`/`-` closes
the format gap and the lower `{16,}` bound still avoids matching a bare `sk-` in prose.
Cost of the wider class is nil — 2026-12-02 ran it against the live config and got
**0** matches with the usual 15 empty `api_key` lines. If a future edit "simplifies" the
pattern back to `[A-Za-z0-9]{20,}`, that is a regression, not a cleanup.

## Steady state for demo-pm (verified 2026-09-19)
- `sk-` matches: **0**
- `api_key:` lines: **15**, ALL `''` (empty) → only a NON-EMPTY match is a finding
- `password: ''` / `secret: ''`: empty, not findings
- `key_env`: the ONLY hit is a **doc comment** (config.yaml ~line 695:
  `# For custom OpenAI-compatible endpoints, add base_url and key_env.`) — it is NOT an
  active config field. ⚠️ Do not report it as a "key_env reference" and do not treat it as a
  migration target. (Earlier run notes that counted "1 × `key_env` reference" were counting
  this same comment — the count is a false positive, not a finding.)

## If a REAL plaintext key is found (the mandated replacement)
1. Move the secret into the profile's `.env` (e.g. `DEEPSEEK_API_KEY=sk-...`). `.env` is
   always excluded from the backup, so it is the correct home for the secret.
2. Clear the config field: set `api_key: ''` in config.yaml.
3. Point the provider at the env var via the provider block's `key_env:` field (the same
   field the line-695 comment names). Confirm the exact placement against the live provider
   block before editing — do not guess top-level vs provider-nested.
4. Re-run the scan to confirm 0 non-empty `api_key` values, then proceed with the backup.

## Why this is a manual gate
GitHub push protection does NOT reliably catch a plaintext key in `config.yaml`, and the
backup uploads `config.yaml` verbatim — so this scan is the real gate for the mandated check.

## Second, DIFFERENT scan: "upload candidates" (per-commit token scan)

The two scans are not interchangeable. The five greps above are the **task-mandated
config.yaml** check (always run, always quotable). The upload-candidate scan is over the
files a commit will push, and it is what produces the run note's
`Token scan on upload candidates: CLEAN` line.

**Pitfall (verified 2026-12-11): `scripts/preflight-backup-scan.py` prints NO token-scan
section when the diff is empty** — it returns early with `NO CHANGES - nothing to do`. That is
exactly the state right after a successful main commit, i.e. when you draft the run note. So
running it there gives you nothing to quote, and hand-writing a throwaway scanner in `/tmp`
each run is the alternative trap (the 2026-11-19 `-u` / `$$` / sibling-overwrite hazards).

Use the bundled probe instead — same three patterns, same placeholder filtering, so its CLEAN
means the same thing as preflight's CLEAN:

```bash
python3 scripts/scan-token-patterns.py \
  cron/jobs.json memories/MEMORY.md memories/USER.md memories/archive/ARCHIVE.md \
  <every other path in the commit's M/A set>
# -> "<path>: ghp=0 hex=0 b64=0" per file, then "VERDICT: CLEAN"
```

Order that works: run the backup -> `post-push-verify.py` -> scan-token-patterns.py over the
commit's `M`/`A` set -> draft the note quoting both. If the set is non-empty (follow-up
commit), plain `preflight-backup-scan.py` is enough and prints the section itself.

