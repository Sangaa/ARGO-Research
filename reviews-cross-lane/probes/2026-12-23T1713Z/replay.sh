#!/bin/bash
# Replay of every measured cell in CLAUDE_REV_MAAT_FOLLOW_REVERSE_2026-12-23.md.
# Fixtures are rebuilt from scratch by build_fixtures.sh so a reader needs nothing from this machine.
set -u
echo "### ENVIRONMENT"; git --version; python3 --version; uname -s; date -u +%Y-%m-%dT%H:%M:%SZ
for d in fixA fixB fixC fixD; do
  [ -d "$d" ] || continue
  echo; echo "########## $d ##########"
  case $d in
    fixA) P=new.txt;; *) P=new.json;; esac
  [ "$d" = fixD ] && P=plain.json
  echo "--- git log --follow --reverse --format=%s -- $P"
  git -C "$d" log --follow --reverse --format=%s -- "$P"
  echo "--- git log --follow --format=%s -- $P   (newest first)"
  git -C "$d" log --follow --format=%s -- "$P"
  if [ "$d" != fixA ]; then
    echo "--- git log --first-parent --follow --reverse --format=%s -- $P"
    git -C "$d" log --first-parent --follow --reverse --format=%s -- "$P"
    echo "--- git log --first-parent --follow --format=%s -- $P   (newest first)"
    git -C "$d" log --first-parent --follow --format=%s -- "$P"
    echo "--- rename detection at the first-parent diff of the last merge"
    git -C "$d" diff -M --name-status HEAD~1 HEAD
    echo "--- three rules (re-implementation of landing_status_probe.py lines 24-31, blob 95b24622)"
    python3 -I ruleprobe.py "$PWD/$d" "$P" 2>&1
  fi
done
