---
name: hindsight-daemon-recovery
description: Restart Hindsight daemon when HF model download timeouts prevent startup, using HF_HUB_OFFLINE=1 to bypass stale validation.
---

# Hindsight Daemon Recovery

## Problem
Hindsight daemon fails to start because HuggingFace model download validation times out, even when models are fully cached locally (~/.cache/huggingface/hub/).

## Root Cause
- `huggingface_hub` insists on HEAD-requesting remote files to verify cached snapshots
- When `huggingface.co` is unreachable (network issue, rate limit), these requests timeout and retry (5 retries, 1s-16s backoff = ~31s per model)
- The daemon blocks startup until all model verifications pass

## Solution: HF_HUB_OFFLINE=1 + Correct Python Environment

Set `HF_HUB_OFFLINE=1` to skip remote validation and use cached models directly. **Use `hindsight-embed` from the hermes-agent venv** — the uv-managed binary may lack the tiktoken BPE cache and fail with SSL errors before it even reaches HF model validation:

```bash
# ✅ Correct: use hermes-agent venv's hindsight-embed
~/.hermes/hermes-agent/venv/bin/hindsight-embed -p <profile_name> daemon start
```

```bash
# ❌ May fail: uv-managed binary (tiktoken BPE SSL download)
/Users/oneplusn/.cache/uv/archive-v0/.../bin/hindsight-embed daemon start
# → [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred — can't download cl100k_base
```

### Step 0 — Verify the env file has a real API key

The env file at `~/.hindsight/profiles/<profile>.env` may be a template with `***` as placeholder. Check before starting:

```bash
grep HINDSIGHT_API_LLM_API_KEY ~/.hindsight/profiles/<profile>.env
# → If output is `HINDSIGHT_API_LLM_API_KEY=***` → the file is a template, not configured!
# → The actual key must be filled in from a working profile's env file
```

To fix a template env file, copy env vars from a profile that works (e.g. `hermes`):

```bash
# Copy hermes env as base, then adjust port and model
cp ~/.hindsight/profiles/hermes.env ~/.hindsight/profiles/<profile>.env
sed -i '' 's/HINDSIGHT_API_PORT=9177/HINDSIGHT_API_PORT=<desired_port>/' ~/.hindsight/profiles/<profile>.env
sed -i '' 's/HINDSIGHT_API_LLM_MODEL=glm-4-flash/HINDSIGHT_API_LLM_MODEL=<desired_model>/' ~/.hindsight/profiles/<profile>.env
```

### Step 1 — Source env vars and start

**⚠️ ALWAYS pass `-p <profile>`.** `hindsight-embed daemon start` does NOT accept `--port`, but the actual port comes from the PROFILE registration (selected via `-p`), NOT from `HINDSIGHT_API_PORT` in the env file. Observed failure (2026-08-01): sourced demo-pm.env (which contains `HINDSIGHT_API_PORT=9178`) but ran `daemon start` WITHOUT `-p` → daemon booted on :8888 (default/global profile), printed "✓ Daemon started successfully!", then the wrapper exited and the daemon crashed — no listener on 8888 OR 9178. Correct:

```bash
# Source env vars then start — -p <profile> is REQUIRED, not optional
env $(cat ~/.hindsight/profiles/<profile>.env | grep -v "^#" | xargs) \
  ~/.hermes/hermes-agent/venv/bin/hindsight-embed -p <profile> daemon start
```

Pre-flight ground truth — check the profile's registered port and whether a daemon is already running:

```bash
hindsight-embed profile list -o json   # per-profile: port, daemon_running (bool)
```

**Cleaner variant — start via a launcher script file (cron-safe, no key on the command line).** Instead of interpolating env vars into the shell command, write a small script and run it with `terminal(background=true)`:

```bash
#!/bin/bash
set -e
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HINDSIGHT_EMBED_DAEMON_IDLE_TIMEOUT=86400
set -a
. <(grep -v '^#' ~/.hindsight/profiles/<profile>.env | grep -v '^$')
set +a
exec ~/.hermes/hermes-agent/venv/bin/hindsight-embed -p <profile> daemon start
```

Process-substitution sourcing reads the real API key from the file at runtime — the key never appears in the shell command string, so terminal `***` masking can't corrupt it (the `env $(cat ... | xargs)` inline variant puts the key into argv, which the terminal tool may mask). Verified 2026-08-03: demo-pm daemon healthy on :9178 ~10s after launch with this pattern.

**Ready-made launcher (demo-pm):** the same script is saved at `~/.hermes/profiles/demo-pm/scripts/start_hindsight_daemon.sh` — reuse it instead of recreating: run with `terminal(background=true)` → `bash ~/.hermes/profiles/demo-pm/scripts/start_hindsight_daemon.sh`, then poll `curl -s http://127.0.0.1:9178/health` until healthy. Re-verified 2026-08-06 (healthy in ~10s). Note: a sibling subagent may rewrite this file — read it before relying on it if the content looks different.

⚠️ The `HINDSIGHT_EMBED_DAEMON_IDLE_TIMEOUT=86400` export in that launcher is **overridden** by the profile env file (demo-pm.env sets `300`), and re-exporting it *after* the `. env` source does **not** help — verified 2026-09-12: the daemon still ran `--idle-timeout 300`. It's harmless for a cleanup run (reflect + consolidate finish in seconds, well inside the 5-min window). To actually change it, patch the value in the env file. See `hermes-profile-diagnostics/references/memory-maintenance.md` → idle-timeout pitfall.

### Step 1b — Verify AFTER the banner, on the PROFILE's port

**⚠️ "Daemon started successfully!" is NOT proof the daemon survived.** The wrapper can print the banner and exit while the daemon dies shortly after (wrong port, crash). Never trust the banner — verify the listener and health on the profile's own port:

```bash
lsof -i :<profile_port>                # demo-pm = 9178; must show a LISTEN entry
curl -s http://127.0.0.1:<profile_port>/health   # {"status":"healthy","database":"connected"}
```

Only after both pass is the daemon actually usable. PG init can still take 30-60s after the listener appears.

## Verifying Cached Models
Both required models must be fully downloaded:
```bash
ls ~/.cache/huggingface/hub/models--BAAI--bge-small-en-v1.5/snapshots/*/
ls ~/.cache/huggingface/hub/models--cross-encoder--ms-marco-MiniLM-L-6-v2/snapshots/*/
```
Each should have a non-empty snapshot directory with model files (~88MB for cross-encoder, ~33MB for BGE).

## Profile Port Mapping
| Profile | Port | Status |
|---------|------|--------|
| demo-pm | 9178 | Managed via hindsight-embed |
| hermes  | 9177 | Managed via hindsight-embed |

## Post-Start Health Check
```bash
# Create CLI profile first (one-time)
hindsight profile create <name> --api-url http://localhost:<port>

# Then use
hindsight -p <name> health
hindsight -p <name> bank list
hindsight -p <name> memory recall <bank_id> <query>
hindsight -p <name> memory reflect <bank_id> <prompt>
```

## Crash: daemon dies mid-reflect on macOS (MPS / Metal SIGTRAP)

**Symptom (verified 2026-12-03):** daemon starts healthy, consolidation works, but the first `memory reflect` dies ~2 s in with CLI `Internal server error (500)` / `Service temporarily unavailable`. Port :9178 disappears; log ends at `Using LinkExpansion graph retriever` followed by a `multiprocessing.resource_tracker` shutdown warning. No Python traceback in `demo-pm.log`.

**Diagnose** — check for a crash report instead of the log:

```bash
ls -t ~/Library/Logs/DiagnosticReports | head -5          # python3.11-YYYY-MM-DD-HHMMSS.ips
# Parse it: exception EXC_BREAKPOINT / SIGTRAP, faulting thread "metal gpu stream",
# frames MPSGraphExecutable … mlir::mps::… → PyTorch MPS graph compilation crash.
```

**Fix** — force the local embeddings + reranker onto CPU in `~/.hindsight/profiles/<profile>.env`, then restart:

```bash
HINDSIGHT_API_EMBEDDINGS_LOCAL_FORCE_CPU=1
HINDSIGHT_API_RERANKER_LOCAL_FORCE_CPU=1
```

Verify in the log after restart: `Embeddings: forcing CPU mode` and `Reranker: forcing CPU mode (HINDSIGHT_API_RERANKER_LOCAL_FORCE_CPU=1)`. Reflect then completes without crashing (slightly slower, negligible for a 50-fact bank).

## Pitfalls

- **tiktoken `cl100k_base` SSL download can kill a fresh start at stage 1 (verified 2026-12-14, demo-pm).** Even with the hermes-agent venv's `hindsight-embed`, the 9178 child died with `requests.exceptions.SSLError … openaipublic.blob.core.windows.net/encodings/cl100k_base.tiktoken` while the `hindsight-embed -p demo-pm daemon start` wrapper stayed hung (no listener, no log line after the LLM-client init). The tokenizer cache lives at `$TMPDIR/data-gym-cache/9b5ad71b2ce5302211f9c61530b329a4922fc6a4` (1,688,112 B); if a sibling daemon (e.g. `:9177`) is starting around the same time it downloads/repopulates that cache. Recovery: `process(action='kill')` the stuck wrapper, confirm the cache file exists, relaunch the launcher → healthy on poll 3 (~20 s, warm pg0). Don't wait out the wrapper's 180 s watchdog when the child process is already gone (`ps -Ao pid,etime,command | grep 'port 9178'` empty).
- **Daemon startup can take 30-60s depending on model loading**; use `terminal(background=true)` + poll
- After the daemon starts with `HF_HUB_OFFLINE=1`, it runs normally until stopped or idle-timeout
- The `hindsight-embed daemon stop` command may report "not running" even when the daemon is active — check with `ps aux | grep hindsight-api` for confidence
- **Two-stage startup failure**: The daemon may fail in TWO successive stages — first tiktoken BPE SSL download (fails before HF check), then HuggingFace model timeout (fails during model init). The `HF_HUB_OFFLINE=1` fix only addresses stage 2. For stage 1, use the hermes-agent venv's hindsight-embed binary (it has cl100k_base cached) rather than the uv-managed one.
- **Env file may be a template**: Check `HINDSIGHT_API_LLM_API_KEY` in the env file — if it shows `***`, the file was never configured. Copy from a working profile's env (see Step 0 above).
- **Boot-storm / cold-start can take ~7 min — do NOT kill prematurely** (verified 2026-10-04): when several profile cron jobs fire together (demo-dev / hermes / demo-pm), the shared embedded PG and CPU contend, and a single :9178 cold start (PG cold + migrations + LLM verification + local embedding/reranker model load) can stretch from the usual ~10-30s to **~7 min**. Two things make it *look* dead when it is not: (1) the daemon writes **no log line at all until after the embeddings model finishes loading**, so `demo-pm.log` mtime looks frozen; (2) the process sits in `U` (uninterruptible) state during model/PG I/O. Both are normal, not a deadlock. `kill -9` mid-start **interrupts a start that would otherwise have succeeded** (observed: killed a daemon at 21:19 that had just gone healthy at 21:17:44). Wait at least **8-10 min**, polling `curl :9178/health`, before concluding it is stuck. To verify progress without killing, run `sample <pid> 2 -file /tmp/x.sample` — frames in `read`/`open`/model import = actively loading; a true hang parks entirely in `_pthread_cond_wait`/lock acquire with no I/O.
- **Concurrent cron storm creates phantom "no listener" readings**: multiple `hindsight-api` daemons (9177 x2, 8888 x2, 9178) can spawn within seconds from different profile jobs; ports flap 000→200 as instances start/die. Don't chase each PID — pick the ONE demo-pm `--port 9178` process, leave it alone, and poll health until it reports 200.
- **Poll `/health` into a UNIQUE filename every run — a fixed `/tmp/h9178_p1.json` gives false "healthy" readings.** `curl -s -o /tmp/h9178_p1.json` leaves the previous run's body on disk when the connection fails (`000`), so `cat` shows `{"status":"healthy",...}` from yesterday while the daemon is still down. Two safe patterns: (a) branch on the HTTP code, not the file — `code=$(curl -s -m 5 -o /tmp/h9178_$(date +%H%M%S)_$i.json -w '%{http_code}' …); [ "$code" = 200 ] && break`; or (b) include a run-specific suffix in every poll filename. Verified 2026-12-12 (demo-pm): polls 1–4 returned `000` with empty bodies, poll 5 returned 200 after ~20 s — with a fixed filename those first four would have looked healthy.
