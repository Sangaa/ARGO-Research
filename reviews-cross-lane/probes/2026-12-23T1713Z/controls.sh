#!/bin/bash
# The must-fail arms of this deposit, RUN rather than narrated (Codex P1, #855 comment 5036945583).
# Each arm prints its unmutated baseline in the same layout first, then the mutation, then the
# result. Exits 0 only if every arm's baseline passed AND every arm's mutation was caught.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE"
BAD=0
expect(){ # $1 label, $2 expected-exit, $3.. command
  local label=$1 want=$2; shift 2
  "$@" >/tmp/.ctl.out 2>&1; local got=$?
  if [ "$got" = "$want" ]; then echo "  OK   $label (exit $got as required)"
  else echo "  FAIL $label (exit $got, required $want)"; BAD=$((BAD+1)); fi
  sed 's/^/       | /' /tmp/.ctl.out | head -4
}
echo "=== ARM 1: a queried path absent at main must be UNVERIFIED, not a number ==="
echo "  baseline, unmutated, same layout:"
expect "baseline fixB ruleprobe" 0 python3 -I ruleprobe.py "$HERE/fixB" new.json
rm -rf .arm1 && cp -r fixB .arm1 && git -C .arm1 rm -q new.json \
  && git -C .arm1 -c user.email=c@x -c user.name=CLAUDE commit -q -m "remove the queried path"
if git -C .arm1 cat-file -e main:new.json 2>/dev/null; then echo "  !! MUTATION INERT - path still present; arm not scored"; BAD=$((BAD+1));
else echo "  mutation live: new.json absent at main"
  expect "mutated ruleprobe must exit 1" 1 python3 -I ruleprobe.py "$HERE/.arm1" new.json
  expect "mutated corrprobe must exit 1" 1 python3 -I corrprobe.py "$HERE/.arm1" new.json
fi
echo
echo "=== ARM 2: an unmeasurable landing state must be UNVERIFIED, not promoted=0 ==="
echo "  baseline is fixD, the same shape with a READABLE landing state:"
expect "baseline fixD corrprobe" 0 python3 -I corrprobe.py "$HERE/fixD" plain.json
git -C fixE show "$(git -C fixE log --first-parent --format='%H %s' | grep 'merge pr1' | cut -d' ' -f1):plain.json" \
  | python3 -I -c "import json,sys
try: json.load(sys.stdin); print('  !! MUTATION INERT - landing JSON parses'); sys.exit(1)
except json.JSONDecodeError: print('  mutation live: fixE landing JSON unparseable')" || BAD=$((BAD+1))
expect "fixE corrprobe must exit 1" 1 python3 -I corrprobe.py "$HERE/fixE" plain.json
echo
echo "=== ARM 3: the replay must return nonzero when any cell measured nothing ==="
rm -rf .arm3 && mkdir .arm3 && cp build_fixtures.sh replay.sh ruleprobe.py corrprobe.py .arm3/
( cd .arm3 && ./build_fixtures.sh >/dev/null 2>&1 )
expect "baseline replay" 0 bash -c "cd '$HERE/.arm3' && ./replay.sh"
rm -rf .arm3/fixD && cp -r fixE .arm3/fixD    # substitute the unmeasurable landing where replay queries it
expect "replay with an unmeasurable cell must exit 2" 2 bash -c "cd '$HERE/.arm3' && ./replay.sh"
rm -rf .arm1 .arm3
echo
[ "$BAD" -eq 0 ] && { echo "CONTROLS=ALL_ARMS_FIRED  failed=0"; exit 0; }
echo "CONTROLS=FAILED  failed=$BAD"; exit 2
