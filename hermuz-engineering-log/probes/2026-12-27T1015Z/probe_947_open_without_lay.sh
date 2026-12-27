#!/bin/sh
# HERMUZ probe for Research #947 (merge 5df24be0, measured on main 584cbaa1).
# Question from ARGO (#130 8117022489): when the engine cannot be laid, close still refuses. Is that the #931 door again?
# Usage: sh probe_947_open_without_lay.sh <Research checkout at main> <Library clone>
set -u
R=$1; LIB=$2; T=$(mktemp -d); U=$T/use.json
cd "$R" || exit 2
P=hermuz-e9-eligibility-rule/pool_v3.py
cp "$P" "$T/pool.bak"
run() { echo "\$ $*"; python3 -I -B engine-use/use_engine.py "$@" 2>&1 | tail -1; }
echo "== 1. control: lay works, open, then close --stopped"
run open --use $U --seat HERMUZ --work probe --need "probe need" --relevant-if "never" --plan "probe" --library "$LIB"
run close --use $U --library "$LIB" --changed nothing --without nothing --stopped "probe control"
rm -f $U
echo "== 2. the engine cannot be laid (one byte added to the pinned rule file)"
echo "#" >> "$P"
run open --use $U --seat HERMUZ --work probe --need "probe need" --relevant-if "never" --plan "probe" --library "$LIB"
run ask --use $U --library "$LIB" --question "probe question" --code "" --word probe --why probe
run close --use $U --library "$LIB" --changed nothing --without nothing --stopped "engine cannot be laid"
echo "== 3. restored: the same use closes"
cp "$T/pool.bak" "$P"
run close --use $U --library "$LIB" --changed nothing --without nothing --stopped "engine cannot be laid"
echo "== 4. wrong library path"
run replay --use engine-use/uses/2026-12-27__hermuz-triage-check.json --library /nonexistent
git status --short
rm -rf "$T"
