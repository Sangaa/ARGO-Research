#!/bin/bash
# Rebuilds every fixture used by CLAUDE_REV_MAAT_FOLLOW_REVERSE_2026-12-23.md from scratch.
# Run in an empty directory, then run replay.sh (and ruleprobe.py) beside it.
# Measured on git 2.43.0, CPython 3.13.18, Linux.
set -eu
# Commit timestamps are PINNED. Without this the fixtures are NOT deterministic: when fixture
# creation crosses a wall-clock second, --follow's traversal of fixC changes and the non
# first-parent cells flip (measured: 3 of 8 clean rebuilds differed; Codex P2 on ARGO-Research
# #853, comment 5036398477, correct). The first-parent cells the review's claims rest on were
# stable across all 8, but the fixtures must not depend on build speed.
export GIT_AUTHOR_DATE="2026-12-23T12:00:00 +0000"
export GIT_COMMITTER_DATE="2026-12-23T12:00:00 +0000"
card(){ # $1 status, $2 small|full
  if [ "$2" = small ]; then printf '{"id":"c","status":"%s"}\n' "$1"
  else python3 -I -c "
import json,sys
d={'id':'c','title':'a realistic card with several fields so similarity stays high',
'mechanisms':['one','two','three'],'problem':'p'*120,'failure':'f'*120,
'correction':'c'*120,'transfer':'t'*120,'limits':'l'*120,'status':sys.argv[1]}
print(json.dumps(d,indent=2))" "$1"; fi; }

rm -rf fixA; mkdir fixA; cd fixA
  git init -q .; git config user.email c@x; git config user.name CLAUDE
  echo one > old.txt; git add -A; git commit -q -m add
  git mv old.txt new.txt; git commit -q -m rename
  echo two >> new.txt; git add -A; git commit -q -m edit
cd ..

for pair in "fixB small" "fixC full"; do
  D=${pair% *}; SZ=${pair#* }
  rm -rf "$D"; mkdir "$D"; cd "$D"
    git init -q -b main .; git config user.email c@x; git config user.name CLAUDE
    echo base > README; git add -A; git commit -q -m base
    git checkout -q -b pr1; card SOURCE_ONLY "$SZ" > old.json; git add -A; git commit -q -m "add card SOURCE_ONLY"
    git checkout -q main; git merge -q --no-ff pr1 -m "merge pr1"
    git checkout -q -b pr2; git mv old.json new.json; git commit -q -m "git mv only"
    card VERIFIED_BOUNDED "$SZ" > new.json; git add -A; git commit -q -m "promote to VERIFIED_BOUNDED"
    git checkout -q main; git merge -q --no-ff pr2 -m "merge pr2"
  cd ..
done

rm -rf fixD; mkdir fixD; cd fixD
  git init -q -b main .; git config user.email c@x; git config user.name CLAUDE
  echo base > README; git add -A; git commit -q -m base
  git checkout -q -b pr1; printf '{"id":"c","status":"SOURCE_ONLY","body":"xxxxxxxxxxxxxxxxxxxx"}\n' > plain.json
  git add -A; git commit -q -m "add card SOURCE_ONLY"; git checkout -q main; git merge -q --no-ff pr1 -m "merge pr1"
  git checkout -q -b pr2; printf '{"id":"c","status":"VERIFIED_BOUNDED","body":"xxxxxxxxxxxxxxxxxxxx"}\n' > plain.json
  git add -A; git commit -q -m promote; git checkout -q main; git merge -q --no-ff pr2 -m "merge pr2"
cd ..
# fixE: the CONTROL for an unmeasurable landing state - the card is added with MALFORMED JSON in
# the landing commit and promoted later with valid JSON. corrprobe must report UNVERIFIED and exit
# nonzero here rather than printing promoted=0 (Codex P2 #854 5036656566; deposited as an
# executable fixture after Codex P1 #855 5036945583 found the arm was narrated, not runnable).
rm -rf fixE; mkdir fixE; cd fixE
  git init -q -b main .; git config user.email c@x; git config user.name CLAUDE
  echo base > README; git add -A; git commit -q -m base
  git checkout -q -b pr1; printf '{"id":"c","status":"SOURCE_ONLY",,,BROKEN\n' > plain.json
  git add -A; git commit -q -m "add card (MALFORMED landing JSON)"
  git checkout -q main; git merge -q --no-ff pr1 -m "merge pr1"
  git checkout -q -b pr2; printf '{"id":"c","status":"VERIFIED_BOUNDED","body":"xxxxxxxxxxxxxxxxxxxx"}\n' > plain.json
  git add -A; git commit -q -m promote; git checkout -q main; git merge -q --no-ff pr2 -m "merge pr2"
cd ..
echo "fixA fixB fixC fixD fixE rebuilt"
