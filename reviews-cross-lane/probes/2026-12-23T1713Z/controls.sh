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
# Arm 2's mutation must be CONFIRMED by successful setup, not by a failure that looks like it.
# If the commit or the blob cannot be retrieved, git show fails, python gets empty input and
# raises JSONDecodeError - which the first version read as "the malformed-JSON mutation is live".
# Codex reproduced that by swapping fixE for an empty repository and still getting ALL_ARMS_FIRED
# (#856 comment 5037280783, correct). Each setup step is now checked on its own.
check_arm2_setup(){ # $1 = fixture dir; prints OK/FAIL, returns nonzero on any setup failure
  local d=$1 sha blob
  sha=$(git -C "$d" log --first-parent --format='%H %s' main 2>/dev/null | awk '/merge pr1$/{print $1; exit}')
  if [ -z "$sha" ]; then echo "  SETUP FAIL ($d): landing commit 'merge pr1' did not resolve"; return 1; fi
  if ! git -C "$d" cat-file -e "$sha:plain.json" 2>/dev/null; then
    echo "  SETUP FAIL ($d): blob $sha:plain.json could not be retrieved"; return 1; fi
  blob=$(git -C "$d" show "$sha:plain.json" 2>/dev/null)
  if [ -z "$blob" ]; then echo "  SETUP FAIL ($d): landing blob retrieved but EMPTY"; return 1; fi
  if printf '%s' "$blob" | python3 -I -c 'import json,sys; json.load(sys.stdin)' 2>/dev/null; then
    echo "  MUTATION INERT ($d): landing JSON parses; arm not scored"; return 1; fi
  echo "  setup OK ($d): landing commit ${sha:0:7} resolved, blob retrieved, non-empty, unparseable"
  return 0
}
if ! check_arm2_setup fixE; then BAD=$((BAD+1)); else
expect "fixE corrprobe must exit 1" 1 python3 -I corrprobe.py "$HERE/fixE" plain.json
fi
echo
echo "=== ARM 4: the setup check above must itself reject a fixture that was never built ==="
echo "  (Codex's reproduction: an EMPTY repository in place of fixE used to score as ALL_ARMS_FIRED)"
rm -rf .arm4 && mkdir .arm4 && git init -q -b main .arm4
if check_arm2_setup .arm4; then echo "  FAIL arm 4: an empty repository passed the setup check"; BAD=$((BAD+1));
else echo "  OK   arm 4: the empty repository was rejected before any arm was scored"; fi
rm -rf .arm4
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
