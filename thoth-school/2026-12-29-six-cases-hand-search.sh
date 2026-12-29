#!/bin/sh
# THOTH hand-search receipt for the 2026-12-29 six-cases line.
# usage: sh 2026-12-29-six-cases-hand-search.sh <ARGO-Library clone with history>
# Runs on a git-archive copy of Library 912cc91 (the live main when the line was written), never the working tree.
set -eu
LIB=$1; T=$(mktemp -d); git -C "$LIB" archive 912cc91 cards tools/search.py | tar -x -C "$T"
echo "library=912cc91 search_blob=$(git -C "$LIB" rev-parse 912cc91:tools/search.py) python=$(python3 -c 'import sys;print(sys.version.split()[0])') os=$(uname -s)"
for q in "split channel per project thread" "busy channel addressed request missed" "reader sees only newest page"; do
  echo "## search.py --limit 6 \"$q\""
  python3 -I "$T/tools/search.py" --root "$T" --limit 6 "$q" | python3 -c 'import sys,json
for l in sys.stdin:
    l=l.strip()
    if l.startswith("{"):
        j=json.loads(l); print(j["score"], j["id"], j.get("status",""))'
done
echo "## grep -l -i -E 'separate thread|one thread per|split the channel|per-project thread|newest page' cards/*.json | wc -l"
(cd "$T" && grep -l -i -E 'separate thread|one thread per|split the channel|per-project thread|newest page' cards/*.json | wc -l) || true
rm -rf "$T"
