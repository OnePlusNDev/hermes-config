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
"""
import re
import sys


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip().splitlines()[-6], file=sys.stderr)
        return 2
    cur = None
    add = rem = 0
    rows = []
    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = re.match(r"^--- M (\S+)", line)
            if m:
                if cur:
                    rows.append((cur, add, rem))
                cur = m.group(1)
                add = rem = 0
                continue
            if cur is None:
                continue
            if line.startswith("+++") or line.startswith("---"):
                continue
            if line.startswith("+"):
                add += 1
            elif line.startswith("-"):
                rem += 1
    if cur:
        rows.append((cur, add, rem))
    for p, a, r in rows:
        print(f"{p}: +{a}/-{r}")
    print(f"TOTAL: {len(rows)} files, +{sum(a for _, a, _ in rows)}/-{sum(r for _, _, r in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
