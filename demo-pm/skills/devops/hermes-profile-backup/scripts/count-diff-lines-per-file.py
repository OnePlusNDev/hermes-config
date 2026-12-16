#!/usr/bin/env python3
"""Aggregate per-file +added/-removed line counts from a characterize-diff log.

Why this exists (verified 2026-12-03): the run note asks for per-file `+A/-D`
counts, but `characterize-diff-vs-prev-head.py` prints raw unified diffs where a
single long wrapped bullet line reads like dozens of additions. Eyeballing that
output produced `+158` for a file whose measured count was `+4`, and `+17/-1`
for one that was `+18/-1` - two false numbers in an already-drafted note.

Usage:
  python3 scripts/characterize-diff-vs-prev-head.py <PRE_PUSH_HEAD> > /tmp/chardiff_<date>.log
  python3 scripts/count-diff-lines-per-file.py /tmp/chardiff_<date>.log

Prints one `path: +A/-D` line per `--- M <path>` section plus a TOTAL line.
Sections are bounded by the next `--- M ` header, so `--- prev` / `+++ local`
and hunk headers (`@@ ... @@`) are ignored. Counting is per line, so a diff whose
*content* is a markdown `----` rule or `++++` line is skipped (rare in these
logs; if the total looks low, count by hand for that file).

FAILED-FETCH GUARD (verified 2026-12-15): a `--- M <path>` section with NO `@@`
hunk header means the characterize probe died on that file (transient gh blob
timeout) and the log is truncated. Such a section would otherwise print a
misleading `+0/-0` and quietly under-count the TOTAL. Those rows are tagged
`  [NO HUNKS - section truncated?]`, a WARN line is printed, and the script
exits 1. Re-fetch that file's blob via the contents API and diff it locally
(recipe: references/network-flakiness-and-verify-tooling.md §8).
"""
import re
import sys


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[-6], file=sys.stderr)
        return 2
    cur = None
    add = rem = 0
    hunk = False
    rows = []
    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = re.match(r"^--- M (\S+)", line)
            if m:
                if cur:
                    rows.append((cur, add, rem, hunk))
                cur = m.group(1)
                add = rem = 0
                hunk = False
                continue
            if cur is None:
                continue
            if line.startswith("--- prev") or line.startswith("+++ local"):
                hunk = True
                continue
            if line.startswith("+++") or line.startswith("---"):
                continue
            if line.startswith("@@"):
                hunk = True
                continue
            if line.startswith("+"):
                add += 1
            elif line.startswith("-"):
                rem += 1
    if cur:
        rows.append((cur, add, rem, hunk))
    incomplete = [p for p, _, _, h in rows if not h]
    for p, a, r, h in rows:
        print(f"{p}: +{a}/-{r}" + ("" if h else "  [NO HUNKS - section truncated?]"))
    print(f"TOTAL: {len(rows)} files, +{sum(a for _, a, _, _ in rows)}/-{sum(r for _, _, r, _ in rows)}")
    if incomplete:
        print("WARN: no-hunk section(s) - log truncated, do NOT quote this TOTAL as-is:")
        for p in incomplete:
            print(f"  {p}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
