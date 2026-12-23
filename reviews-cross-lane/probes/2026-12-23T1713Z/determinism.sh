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
  HEADS=""
  echo "================ ARM: $arm  ($N clean rebuilds) ================"
  for i in $(seq 1 "$N"); do
    d=$(mktemp -d); cp "$HERE"/build_fixtures.sh "$HERE"/ruleprobe.py "$HERE"/corrprobe.py "$d"/
    if [ "$arm" = unpinned ]; then
      sed -i '/^export GIT_AUTHOR_DATE=/d;/^export GIT_COMMITTER_DATE=/d' "$d"/build_fixtures.sh
    fi
    ( cd "$d" && ./build_fixtures.sh >/dev/null 2>&1 )
    local bx=$?
    # the SIGNATURE. Every cell any claim rests on is in here, for EVERY fixture, including
    # corrprobe (the prescribed correction) with its exit status - the earlier version ran only
    # ruleprobe on fixC and omitted fixB and fixD, while the addendum claimed "all claim-bearing
    # cells" were covered (Codex P1, #855 comment 5036945575, correct).
    local S="" f p rc
    S="UNPINNED_SENSITIVE: fixC_follow_rev=[$(git -C "$d/fixC" log --follow --reverse --format=%s -- new.json | tr '\n' ',')]"
    S="$S fixC_follow_new=[$(git -C "$d/fixC" log --follow --format=%s -- new.json | tr '\n' ',')]"
    S="$S || CLAIM-BEARING:"
    S="$S fixA(rev=[$(git -C "$d/fixA" log --follow --reverse --format=%s -- new.txt | tr '\n' ',')]"
    S="$S new=[$(git -C "$d/fixA" log --follow --format=%s -- new.txt | tr '\n' ',')])"
    for f in fixB fixC fixD fixE; do
      p=new.json; [ "$f" = fixD ] && p=plain.json; [ "$f" = fixE ] && p=plain.json
      S="$S $f(fp_rev=[$(git -C "$d/$f" log --first-parent --follow --reverse --format=%s -- "$p" | tr '\n' ',')]"
      S="$S fp_new=[$(git -C "$d/$f" log --first-parent --follow --format=%s -- "$p" | tr '\n' ',')]"
      S="$S rename=$(git -C "$d/$f" diff -M --name-status HEAD~1 HEAD | head -1 | cut -f1)"
      ( cd "$d" && python3 -I ruleprobe.py "$d/$f" "$p" >/tmp/.det.r 2>&1 ); rc=$?
      S="$S rules_rc=$rc rules=[$(awk '{print $NF}' /tmp/.det.r | tr '\n' ',')]"
      ( cd "$d" && python3 -I corrprobe.py "$d/$f" "$p" >/tmp/.det.c 2>&1 ); rc=$?
      S="$S corr_rc=$rc corr=[$(grep -E 'landing status|promoted|skips, OLD' /tmp/.det.c | tr -s ' ' | tr '\n' ',')])"
    done
    # Normalise the per-run temporary directory out of the signature: it is where the run lived,
    # not what the run measured. Without this every run looks distinct for no reason.
    S=${S//$d/<RUN_DIR>}
    # Also normalise commit SHAs: in the UNPINNED arm they necessarily differ (different
    # timestamps -> different commits), and leaving them in makes every unpinned run look like a
    # different OUTCOME when only its identities changed. The signature compares what was
    # MEASURED; SHA stability is reported separately below.
    S=$(printf '%s' "$S" | sed -E 's/\b[0-9a-f]{7,40}\b/<SHA>/g')
    HEADS="$HEADS$(for f in fixA fixB fixC fixD fixE; do git -C "$d/$f" rev-parse HEAD; done | tr '\n' ' ')
"
    printf 'run %-2s build_exit=%s %s\n' "$i" "$bx" "$S"
    rm -rf "$d"
  done
  echo "  distinct fixture HEAD sets across the $N runs of this arm: $(printf '%s' "$HEADS" | sort -u | grep -c . )"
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
