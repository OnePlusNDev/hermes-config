#!/bin/bash
# Guarded Method-B backup runner for the demo-pm -> hermes-config push.
#
# Why this exists
# ---------------
# Every daily run needs the SAME three-call dance hand-written again:
#   unset GITHUB_TOKEN           (it overrides `gh auth switch` -> silent no-op)
#   switch to the repo owner      (the active account flips constantly on this box)
#   verify permissions.push       (login == owner is NOT proof: a read-only
#                                  sibling keyring account can serve the request)
# and then run the subtree script with the guard in the SAME shell call.
# Transcribing that wrapper by hand each run is where drift creeps in, so it
# lives here. Verified 2026-12-09: `GUARD: login=OnePlusNDev push=true`, main
# commit first-try, no blob 404 (27th recorded keyring flip).
#
# Usage
# -----
#   bash scripts/run-backup-with-guard.sh                    # main commit
#   bash scripts/run-backup-with-guard.sh --script /tmp/x.py  # follow-up re-run
#
# Runs the standalone subtree script straight out of this skill dir by default:
# it has no WORKTREE constant, so there is no stale-path hazard and no need to
# copy it to /tmp first. (That copy-then-patch advice applies ONLY to
# gh-api-incremental-push-subtree.py, which does embed a clone path.)
#
# Judge success from the log's final `Remote HEAD now:` / `Done:` line AND the
# printed SCRIPT_EXIT -- never from `2>&1 | tail` output (piping reorders a
# stderr FATAL ahead of all stdout Steps, making a clean run look like a crash).
#
# What the guard does NOT protect against (verified 2026-12-11): a Step-7
# `FATAL ref update: gh: Update is not a fast forward (HTTP 422)`. That is a
# sibling profile landing a commit during the ~1 min blob phase, not an identity
# problem -- the guard line will still read login=owner push=true. Response is
# the documented ONE plain re-run of this same command (blob SHAs are
# content-addressed, so attempt 2 re-uploads nothing and re-parents the commit);
# do not reboot the auth guard, do not rebase, do not treat it as partial failure.
#
# Complementary predicate (verified 2026-12-13) -- compare the PREFLIGHT head with
# Step 2's head:
#   * DIFFERENT -> the sibling landed BEFORE the blob phase, so Step 2 re-parents
#     onto it and Step 7 has nothing to collide with. Expect a first-try ref PATCH
#     and spend 0 of the re-run budget (12-13: 9d7585ef61f9 -> da79ec346f55, landed
#     first-try after two consecutive 422 days). Characterizing the M set against
#     the preflight head stays valid -- it is content-identical across both bases.
#   * EQUAL -> the mid-blob collision is still live; keep the one re-run armed.
#   * DIFFERENT and Step 3's M/A/D set ALSO changed -> NOT the benign race: suspect
#     an EXCLUDE-set gap or a sibling writing under demo-pm/. Stop and investigate;
#     never push a superset you cannot explain.
#
# Two numbers that look like drift but are not:
#   * Blob count after the FOLLOW-UP commit is local_count + 1 (the run note
#     itself ships in that commit). A post-push-verify reading 315 right after a
#     main commit that verified 314 is correct, not a leak.
#   * Characterizing the M set against the PREFLIGHT head stays valid even when
#     a sibling advances the ref before Step 2 -- the M set is content-identical
#     (verified 2026-12-09: preflight b509e47d6e08, Step 2 c2936a31286e, both
#     read 8 M / 0 A / 0 D).

set -u

OWNER="${REPO_OWNER:-OnePlusNDev}"
REPO="${REPO_NAME:-hermes-config}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT="$HERE/gh-api-standalone-subtree-backup.py"

while [ $# -gt 0 ]; do
  case "$1" in
    --script) SCRIPT="$2"; shift 2 ;;
    --owner)  OWNER="$2";  shift 2 ;;
    -h|--help) sed -n '2,40p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "FATAL: unknown arg: $1"; exit 64 ;;
  esac
done

[ -f "$SCRIPT" ] || { echo "FATAL: script not found: $SCRIPT"; exit 66; }

unset GITHUB_TOKEN

ACTIVE=$(gh api user --jq '.login' 2>/dev/null)
if [ "$ACTIVE" != "$OWNER" ]; then
  gh auth switch --user "$OWNER" >/dev/null 2>&1
fi
LOGIN=$(gh api user --jq '.login' 2>/dev/null)
PUSH=$(gh api "repos/$OWNER/$REPO" --jq '.permissions.push' 2>/dev/null)
echo "GUARD: login=$LOGIN push=$PUSH script=$(basename "$SCRIPT")"

if [ "$LOGIN" != "$OWNER" ]; then
  echo "FATAL: active account is $LOGIN, expected $OWNER (keyring re-flip? re-run)"
  exit 9
fi
if [ "$PUSH" != "true" ]; then
  echo "FATAL: no push permission on $OWNER/$REPO"
  exit 9
fi

REPO_OWNER="$OWNER" REPO_NAME="$REPO" python3 -u "$SCRIPT"
RC=$?
echo "SCRIPT_EXIT=$RC"
exit $RC
