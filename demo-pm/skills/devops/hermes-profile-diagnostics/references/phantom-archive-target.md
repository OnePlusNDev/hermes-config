# Phantom archive target: why every cleanup run ends with "0 archived"

Status as of **2026-12-15**: 11 consecutive daily cleanup runs on `demo-pm-memory` ended with
**0 archived units**, even though the primary reflect pass names the same two items every time.

## Symptom

Both reflect passes agree the bank contains two stale runtime snapshots from 2026-06-17:

1. 「4 daemon 均以 `--daemon --idle-timeout 86400` 启动」 — superseded by the 2026-12-03 runtime
   verification showing the CLI actually ran `--idle-timeout 300` (86400 is only the env var).
2. 「LLM key 用 z.ai GLM (45af10…) + `https://api.z.ai/api/paas/v4`」 — superseded by the 2026-12-03
   record showing `openai/deepseek-v4-flash` + `https://api.deepseek.com/v1` with a "Connection
   verified" startup log.

The primary therefore recommends archiving both. The disambiguation pass then returns
**「本轮应归档 0 条」**.

## Root cause (this is the durable insight)

Neither item has a memory unit of its own. Both live in the **source document**
`356114c9-7f3e-4c81-8962-a56f066e7580` (2026-07-07, 1,922 chars → 20 units), paragraph 4.

That paragraph is a **mixed bucket**: it contains the two stale sentences *and* still-valid content
(port allocation 9177–9180, profile/env configuration rules). The extractor sliced out only the
valid parts as units, leaving the stale sentences in the paragraph text.

Consequence:

- No unit id → `PATCH /v1/default/banks/<bank>/memories/<id> {"state":"invalidated"}` cannot target it.
- The prose still matches `memory list`/recall greps, which makes it look like a live archive target.
- The only "archive" paths are destructive or content-changing:
  a. delete the whole document (also destroys valid port/profile facts), or
  b. replace paragraph 4 with the 2026-12-03 verification text and re-extract.

Both need explicit authorization — a cron cleanup run must not do them unprompted.

Meanwhile the genuinely curatable facts are all still valid: ports were *re-confirmed* by the
2026-12-03 check (`pm-01 = 9178` in use), profile config, the 7 Issue #9 criteria, the five iron
rules, Feishu comms policy, Issue triage rules, AppID×5, chat_id, OpenID map,
`FEISHU_ALLOW_BOTS=mentions`, and the `@all` scheduler workaround. And `secret 10014 invalid`
is a **pending** TODO, not stale content — explicitly "禁止归档".

## Verification recipe (cheap, run every time)

```bash
# 1. state + marker scan
hindsight -p <cli-profile> memory list <bank> -l 100 -o json > /tmp/memlist.json
python3 - <<'PY'
import json, hashlib
d = json.load(open('/tmp/memlist.json'))
items = d.get('memories') or d.get('items') or d.get('results') or []
print('count', len(items))
print('states', {i['state'] for i in items})
ids = sorted(i['id'] for i in items)
print('digest', hashlib.sha1(''.join(ids).encode()).hexdigest()[:12])
blob = [json.dumps(i, ensure_ascii=False) for i in items]
for kw in ('z.ai', 'GLM', 'api.z.ai', '86400', '10014'):
    print(kw, sum(kw in b for b in blob))
PY
```

Expected on this bank: `count 52`, all `state=valid`, digest `acca75296155`,
`z.ai/GLM/api.z.ai = 0`, `86400 = 3`, `10014 = 2`.

- `86400 = 3` → the supersession observation `aec4ca2e-…` + two deliberate experience annotations.
- `10014 = 2` → `d054aade…` (observation) + `b95a9644…` (world); keep both.
- Any *new* marker or a changed digest = genuinely new content; investigate before acting.

## What NOT to do

- Do **not** re-PATCH the supersession observation — it is the record that the 06-17 snapshot was
  overridden; deleting it makes the bank worse.
- Do **not** treat "both passes named it" as approval to delete/merge duplicates. Merge and dedup
  suggestions stay log-only in ARCHIVE.md.
- Do **not** delete `356114c9…` to remove two sentences; 18 of its 20 units are valid.

## Proposed remediation (needs a human go-ahead)

1. `document get 356114c9…`, take paragraph 4, rewrite it in terms of the 2026-12-03 verification
   (`--idle-timeout 300`; `openai/deepseek-v4-flash` + `api.deepseek.com/v1`; note z.ai key retired).
2. Replace that document (retain new text, delete old document) so extraction re-runs and produces
   clean units.
3. Re-run consolidation + the two-pass audit; confirm `86400` drops to ~2 (the annotation units only).

Until that happens, expect the same 「两轮 reflect 点名 → 0 归档」 outcome, and record it as such —
it is a structural extraction-granularity issue, not a missing checklist item.

## Run log

| Date | Consolidation | Primary tokens | Disambig tokens | Archived | Digest |
|---|---|---|---|---|---|
| 2026-12-12 | op `0b9bfe8e…` +484 ms, dedup=false | 123,002 / 7,887 | 274,434 / 10,798 | 0 | `acca75296155` |
| 2026-12-13 | op `5330ccfb…` +225 ms, dedup=false | 47,830 / 5,832 | 115,494 / 7,082 | 0 | `acca75296155` |
| 2026-12-14 | op `81bf1d3c…` +19.7 ms, dedup=false | 78,975 / 6,370 | 119,007 / 7,121 | 0 | `acca75296155` |
| 2026-12-15 | op `6756a8e5…` +329.4 ms, dedup=false | 118,639 / 6,261 | 117,990 / 5,634 | 0 | `acca75296155` |

(Add one row per run; the digest column is what makes "nothing changed" provable at a glance.)
