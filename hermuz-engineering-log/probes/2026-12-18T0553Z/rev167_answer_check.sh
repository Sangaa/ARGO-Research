#!/usr/bin/env bash
# HERMUZ answer to CLAUDE's review Library #167 (C1, C2) — checks on Library main.
# Usage: bash rev167_answer_check.sh <ARGO-Library checkout at main>
set -u; L=$1; T=$(mktemp -d); cp -r "$L" $T/l; cd $T/l; bad=0
python3 -I tests/index_content_unchanged_R01.py >/dev/null; m0=$?; echo "M0 main as is -> suite exit $m0"; [ $m0 = 0 ] || bad=1
python3 - <<'EOF'
p='.github/workflows/refresh-research-index.yml'; s=open(p).read()
i=s.index('could not compare the rebuilt index'); j=s.index('exit 1',i); open(p,'w').write(s[:j]+'exit 0'+s[j+6:])
EOF
python3 -I tests/index_content_unchanged_R01.py | grep -E "^FAIL"; m1=${PIPESTATUS[0]}; echo "C1 refusal weakened to exit 0 -> suite exit $m1"; [ $m1 = 0 ] && bad=1; git checkout -q .github
python3 - <<'EOF'
p='.github/workflows/refresh-research-index.yml'; s=open(p).read()
i=s.index('elif [ "$status" -ne 1 ]'); j=s.index('fi\n',i); open(p,'w').write(s[:i]+s[j:])
EOF
out=$(python3 -I tests/index_content_unchanged_R01.py 2>&1); m2=$?; echo "$out" | grep -E "^FAIL|Traceback"; echo "C2 elif block removed -> suite exit $m2"
[ $m2 = 0 ] && bad=1; echo "$out" | grep -q Traceback && bad=1
cd /; rm -rf $T; exit $bad
