#!/bin/bash
# HORUS r23: full-output per cell. usage: cells.sh <research clone with pin> <workdir> <outdir>
set -u
R=$1; W=$2; O=$3; rm -rf "$W" "$O"; mkdir -p "$W" "$O"
git -C "$R" archive 52ec37d35a98940d30ff63fcefb7581c2e1f96d1 | (mkdir -p "$W/base" && tar -x -C "$W/base")
for f in tools/verdict_only_comparison.py:f8f0e80edccc7630a5600abaad7b46ac5fee60b9 tools/verdict_only_comparison_validate.py:74a0dc8d2eb7cd25cbda125491d13001e65e3b62; do
  p=${f%%:*}; want=${f##*:}; got=$(git hash-object "$W/base/$p"); [ "$got" = "$want" ] || { echo "PIN MISMATCH $p $got"; exit 2; }
done
mut() { d=$1; shift
  python3 -I - "$d/tools/verdict_only_comparison.py" "$@" <<'PY'
import sys,ast
p=sys.argv[1]; s=open(p).read()
for old in sys.argv[2:]:
    assert s.count(old)==1,(old,s.count(old))
    ind=old[:len(old)-len(old.lstrip())]
    s=s.replace(old,ind+"if False:")
ast.parse(s); open(p,"w").write(s)
PY
}
run() { (cd "$2" && python3 -B tools/verdict_only_comparison_validate.py >"$O/$1.raw" 2>&1); echo "$1 rc=$?"
  sed -E 's#/tmp/tmp[A-Za-z0-9_]+#/tmp/TMP#g' "$O/$1.raw" > "$O/$1.norm"; }
full() { cp -a "$W/base" "$W/$1"; }
toolsonly() { mkdir -p "$W/$1"; cp -a "$W/base/tools" "$W/$1/tools"; }
F1='    if not files:'; F2='            if not found and not walk_errors:'; FP='    if flagged:'
full B0; run B0 "$W/B0"; toolsonly B1; run B1 "$W/B1"; full B2; run B2 "$W/B2"
full M1; mut "$W/M1" "$F1"; run M1 "$W/M1"; full M2; mut "$W/M2" "$F2"; run M2 "$W/M2"
toolsonly M1T; mut "$W/M1T" "$F1"; run M1T "$W/M1T"; toolsonly M2T; mut "$W/M2T" "$F2"; run M2T "$W/M2T"
full MP; mut "$W/MP" "$FP"; run MP "$W/MP"; run MP_again "$W/MP"
full M12; mut "$W/M12" "$F1" "$F2"; run M12 "$W/M12"
cd "$O"; for c in B0 B1 B2 M1 M2 M1T M2T MP M12; do echo "$c norm=$(sha256sum < $c.norm | cut -c1-12)"; done
cmp -s MP.raw MP_again.raw; echo "E4 raw cmp exit=$?"; cmp -s MP.norm MP_again.norm; echo "E4 norm cmp exit=$?"
