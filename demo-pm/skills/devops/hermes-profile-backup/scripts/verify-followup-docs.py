#!/usr/bin/env python3
"""Verify the daily demo-pm backup follow-up doc edits in ONE call.

Four follow-up items plus the two structural traps a bare `grep -c` misses:

  1. run note      references/<profile>-backup-workflow-<YYYYMMDD>.md exists
  2. index bullet  dated-runs-index.md mentions <YYYYMMDD>.md exactly once
  3. practice row  method-b-practice-notes.md has exactly one "| <date> |" row,
                   and that row sits INSIDE the table: the line before it must
                   end with " |". Catches the 2026-10-20 corruption where the
                   row was inserted after the blank line that ends the table --
                   a naive presence grep still returns 1 while the row renders
                   as a loose paragraph.
  4. SKILL.md      "latest: <date>" appears exactly once AND "latest: <prev>"
                   appears ZERO times. Catches the 2026-09-11 corruption where
                   both the new and the stale pointer survived (a skim reads
                   the new one and moves on).

Optional --expected-bytes: SKILL.md must keep the same byte size (same-length
swap at the 100 K cap). Omit when you deliberately changed its length.

Usage:
  python3 scripts/verify-followup-docs.py --date 2026-11-30 \
      --prev-date 2026-11-29 --expected-bytes 100877

Exit 0 = every check passed, the follow-up is shippable.
Exit 1 = failures listed; do NOT push.
Read-only: this script never writes.
"""
import argparse
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SKILL_MD = BASE / "SKILL.md"
INDEX = BASE / "references" / "dated-runs-index.md"
PRACTICE = BASE / "references" / "method-b-practice-notes.md"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="YYYY-MM-DD of this run")
    ap.add_argument("--prev-date", required=True,
                    help="YYYY-MM-DD the SKILL.md pointer is moving from")
    ap.add_argument("--expected-bytes", type=int, default=None,
                    help="expected SKILL.md byte size (same-length swap guard)")
    ap.add_argument("--profile", default="demo-pm")
    args = ap.parse_args()

    compact = args.date.replace("-", "")
    failures = []

    def check(ok, label, detail=""):
        print("[{}] {}{}".format("PASS" if ok else "FAIL", label,
                                 ": " + detail if detail else ""))
        if not ok:
            failures.append(label)

    note = BASE / "references" / "{}-backup-workflow-{}.md".format(args.profile, compact)
    size = note.stat().st_size if note.exists() else 0
    check(note.exists() and size > 0, "run note exists",
          "{} ({} B)".format(note.name, size))

    index_txt = INDEX.read_text(encoding="utf-8")
    n = index_txt.count("{}.md".format(compact))
    check(n == 1, "index bullet appended exactly once", "count={}".format(n))

    lines = PRACTICE.read_text(encoding="utf-8").splitlines()
    hits = [i for i, ln in enumerate(lines) if ln.startswith("| {} |".format(args.date))]
    if len(hits) != 1:
        check(False, "practice row present exactly once", "count={}".format(len(hits)))
    else:
        check(True, "practice row present exactly once", "line {}".format(hits[0] + 1))
        prev = lines[hits[0] - 1] if hits[0] > 0 else ""
        inside = prev.rstrip().endswith("|")
        check(inside, "practice row sits inside the table",
              "previous line ends with ' |'" if inside
              else "previous line is NOT a table row -> row landed outside the table")

    skill_txt = SKILL_MD.read_text(encoding="utf-8")
    cur = skill_txt.count("latest: {}".format(args.date))
    old = skill_txt.count("latest: {}".format(args.prev_date))
    check(cur == 1, "SKILL.md latest pointer moved",
          "latest: {} count={}".format(args.date, cur))
    check(old == 0, "no stale latest pointer",
          "latest: {} count={}".format(args.prev_date, old))

    if args.expected_bytes is not None:
        actual = len(SKILL_MD.read_bytes())
        check(actual == args.expected_bytes, "SKILL.md byte size unchanged",
              "{} B (expected {})".format(actual, args.expected_bytes))

    print()
    if failures:
        print("RESULT: {} check(s) FAILED -> do NOT push".format(len(failures)))
        return 1
    print("RESULT: ALL CHECKS PASS -> shippable")
    return 0


if __name__ == "__main__":
    sys.exit(main())
