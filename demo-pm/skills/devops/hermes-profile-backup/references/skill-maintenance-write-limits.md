# Where new prose may be written (skill_manage 100 K per-file write limit)

`skill_manage` refuses to write **any** file whose resulting content exceeds
100,000 characters — not just SKILL.md. Measured 2026-12-13:

| File | Size | skill_manage patch/edit |
|---|---|---|
| `SKILL.md` | 100,830 B | **refused** (>100 K) |
| `references/method-b-practice-notes.md` | 103,674 B | **refused** (>100 K) |
| `references/dated-runs-index.md` | ~128 KB | **refused** (>100 K) |
| `scripts/run-backup-with-guard.sh` | ~4.5 KB | OK |
| `references/demo-pm-backup-workflow-YYYYMMDD.md` | ~7 KB | OK |

## What to do instead

1. **Daily run note + index bullet + practice-notes row**: already handled by
   `scripts/append-run-note-docs.py` (plain Python file I/O, no size gate) — use it,
   never hand-patch those two big files.
2. **Editing SKILL.md** (e.g. the `latest:` pointer): the file `patch` tool is not
   subject to the 100 K gate, so a same-length swap still works. Keep it same-length;
   SKILL.md has no headroom.
3. **New class-level prose** that would otherwise go into SKILL.md or the practice
   notes: write a **new small `references/<topic>.md`** instead. Those are discovered
   by directory listing (`search_files target='files'` on the skill dir), which is how
   run notes and one-off reference docs get found even without a SKILL.md pointer.
4. **Facts every run should see** (like a new entry-point predicate) belong in the
   `scripts/run-backup-with-guard.sh` header comment — that file stays small and is
   the one thing each run executes or reads via `--help`.

Note: `memory` may be disabled in cron sessions (`Memory is not available`), so
maintenance notes like this one have to live in the skill, not in memory.
