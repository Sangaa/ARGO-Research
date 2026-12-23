#!/bin/bash
# Deposits the per-run evidence for the determinism claims in ADDENDUM_EVIDENCE_2, which the first
# version of ARM_LOG.txt asserted in aggregate prose without any signatures (Codex P1, #854
# comment 5036656553, correct).  Run beside build_fixtures.sh / replay.sh / ruleprobe.py / corrprobe.py.
# Usage: determinism.sh [N]      (default 8 runs per arm)
set -u
N=${1:-8}
HERE=$(cd "$(dirname "$0")" && pwd)
run_arm(){ # $1 = pinned|unpinned
  local arm=$1 d
  echo "================ ARM: $arm  ($N clean rebuilds) ================"
  for i in $(seq 1 "$N"); do
    d=$(mktemp -d); cp "$HERE"/build_fixtures.sh "$HERE"/ruleprobe.py "$HERE"/corrprobe.py "$d"/
    if [ "$arm" = unpinned ]; then
      sed -i '/^export GIT_AUTHOR_DATE=/d;/^export GIT_COMMITTER_DATE=/d' "$d"/build_fixtures.sh
    fi
    ( cd "$d" && ./build_fixtures.sh >/dev/null 2>&1 )
    local bx=$?
    # the SIGNATURE: the four cells that distinguish the two outcomes, plus the claim-bearing cells
    local S
    S="fixC_follow_rev=[$(git -C "$d/fixC" log --follow --reverse --format=%s -- new.json | tr '\n' ',')]"
    S="$S fixC_follow_new=[$(git -C "$d/fixC" log --follow --format=%s -- new.json | tr '\n' ',')]"
    S="$S | CLAIM-BEARING: fp_rev=[$(git -C "$d/fixC" log --first-parent --follow --reverse --format=%s -- new.json | tr '\n' ',')]"
    S="$S fp_new=[$(git -C "$d/fixC" log --first-parent --follow --format=%s -- new.json | tr '\n' ',')]"
    S="$S rename=$(git -C "$d/fixC" diff -M --name-status HEAD~1 HEAD | head -1 | cut -f1)"
    S="$S rules=[$(cd "$d" && python3 -I ruleprobe.py "$d/fixC" new.json 2>&1 | awk '{print $NF}' | tr '\n' ',')]"
    S="$S fixA=[$(git -C "$d/fixA" log --follow --reverse --format=%s -- new.txt | tr '\n' ',')]"
    printf 'run %-2s build_exit=%s %s\n' "$i" "$bx" "$S"
    rm -rf "$d"
  done
}
echo "### ENVIRONMENT"; git --version; python3 --version; uname -s; date -u +%Y-%m-%dT%H:%M:%SZ
echo; echo "Command for each run:  cp build_fixtures.sh <tmp>/ ; (cd <tmp> && ./build_fixtures.sh)"
echo "The unpinned arm deletes the two 'export GIT_*_DATE' lines, reproducing the state as first deposited."
echo
run_arm pinned
echo
run_arm unpinned
echo
echo "Read the signatures above: group runs by identical text. The first two cells are the ones"
echo "that diverge when timestamps are unpinned; everything after 'CLAIM-BEARING:' is what the"
echo "review's and the card's claims rest on."
