#!/usr/bin/env python3
"""Scan explicit files for the same token patterns preflight-backup-scan.py uses.

Why this exists (verified 2026-12-11)
-------------------------------------
`preflight-backup-scan.py` short-circuits with `NO CHANGES - nothing to do` and
therefore prints NO `=== Token scan on upload candidates ===` section when the
diff is empty. That happens in exactly one common situation: right AFTER a
successful main commit, when you still need a "Token scan on upload candidates:
CLEAN" line for the run note. Older notes quote that line every day, so a
future run either invents it (false claim) or hand-writes a throwaway scanner.

Usage
-----
  # default: the 7-ish files of the last main commit, given explicitly
  python3 scripts/scan-token-patterns.py demo-pm/cron/jobs.json \
      demo-pm/memories/MEMORY.md ...

  # paths are relative to the profile dir unless absolute
  python3 scripts/scan-token-patterns.py --base ~/.hermes/profiles/demo-pm a b c

Prints one `<path>: ghp=N hex=N b64=N` line per file plus
`VERDICT: CLEAN` / `VERDICT: HITS [...]`. Exit 0 = clean, 1 = hits.

Patterns and placeholder filtering mirror preflight-backup-scan.py exactly, so a
CLEAN verdict here means the same thing it means there.
"""
import argparse
import base64
import pathlib
import re
import sys

PAT_FULL = re.compile(r"ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}")
PAT_HEX = re.compile(r"6768705f[0-9a-f]{20,}")
PAT_B64 = re.compile(r"R0lUSFVC[0-9A-Za-z+/=]{15,}")
PLACEHOLDER = ("xxx", "...", "xx")


def real(matches, decode_b64=False):
    out = []
    for m in matches:
        if any(p in m for p in PLACEHOLDER):
            continue
        if decode_b64:
            try:
                dec = base64.b64decode(m).decode("utf-8", errors="replace")
            except Exception:
                dec = ""
            if "*" in dec or any(p in dec for p in PLACEHOLDER):
                continue
        out.append(m)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=str(pathlib.Path.home() / ".hermes/profiles/demo-pm"),
                    help="base dir for relative paths (default: demo-pm profile)")
    ap.add_argument("files", nargs="+")
    args = ap.parse_args()
    base = pathlib.Path(args.base).expanduser()
    hits = []
    for f in args.files:
        p = pathlib.Path(f)
        if not p.is_absolute():
            p = base / f
        text = p.read_text(errors="replace")
        m1 = real(PAT_FULL.findall(text))
        m2 = real(PAT_HEX.findall(text))
        m3 = real(PAT_B64.findall(text), decode_b64=True)
        print(f"{f}: ghp={len(m1)} hex={len(m2)} b64={len(m3)}")
        if m1 or m2 or m3:
            hits.append((f, m1[:3], m2[:3], m3[:3]))
    if hits:
        for h in hits:
            print("HIT", h)
        print("VERDICT: HITS")
        return 1
    print("VERDICT: CLEAN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
