#!/bin/bash
# usage: run_tests_yml.sh <library-repo> <ref> <research-repo> <workdir>
# Runs every run: step of the ref's tests.yml on a worktree of <ref>, with the
# research repository cloned at .research-checkout as CI does.
set -u
L=$1; REF=$2; R=$3; W=$4
rm -rf "$W"; git -C "$L" worktree prune
git -C "$L" worktree add -q --detach "$W" "$REF"
git clone -q --depth 1 "file://$(cd "$R"; pwd)" "$W/.research-checkout"
cd "$W"
echo "tree $(git rev-parse HEAD^{tree}) commit $(git rev-parse HEAD)"
python3 tools/check_live_cards.py > ../$(basename $W).cards.out 2>&1; echo "step check_live_cards exit=$?"
python3 tools/check_research_index.py > ../$(basename $W).index.out 2>&1; echo "step check_research_index exit=$?"
export ARGO_RESEARCH_PATH="$W/.research-checkout"
failed=(); skipped=(); n=0
for m in tests/*_R[0-9][0-9].py; do n=$((n+1))
  python3 "$m" > ../out.txt 2>&1; st=$?
  [ $st -ne 0 ] && failed+=("$m:$st")
  grep -qiE '^[[:space:]]*skip' ../out.txt && skipped+=("$m")
done
echo "suites=$n failed=${failed[*]:-none} skipped=${skipped[*]:-none}"
