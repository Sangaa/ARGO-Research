#!/bin/sh
# THOTH hand-search receipt for the 2026-12-30 six-cases line (MAAT load-board record).
# usage: sh 2026-12-30-six-cases-hand-search.sh <ARGO-Library clone with history>
# Runs on a git-archive copy of Library 5cadf877 (the lock MAAT's record used), never the working tree.
set -eu
LIB=$1; T=$(mktemp -d); git -C "$LIB" archive 5cadf877 cards tools/search.py | tar -x -C "$T"
echo "library=5cadf877 search_blob=$(git -C "$LIB" rev-parse 5cadf877:tools/search.py) python=$(python3 -c 'import sys;print(sys.version.split()[0])') os=$(uname -s)"
for q in "relayed human report written as result" "partial result not proof of success" "human asked to repeat done action" "busy channel addressed request missed"; do
  echo "## search.py --limit 5 \"$q\""
  python3 -I "$T/tools/search.py" --root "$T" --limit 5 "$q" | python3 -c 'import sys,json
for l in sys.stdin:
    l=l.strip()
    if l.startswith("{"):
        j=json.loads(l); print(j["score"], j["id"], j.get("status",""))'
done
P='relayed|second-hand|secondhand|hearsay|partial result|partial run|not proof of success|already done|asked again'
echo "## grep -l -i -E '$P' cards/*.json"
(cd "$T" && grep -l -i -E "$P" cards/*.json | sed 's#cards/##') || true
rm -rf "$T"
