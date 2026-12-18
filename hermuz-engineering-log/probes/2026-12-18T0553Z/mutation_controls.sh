#!/usr/bin/env bash
# HERMUZ 2026-12-18T0553Z: three mutations of interrupt_probe.py; each must turn
# tests/test_engine_recovery_interrupt.py red; the unmutated copy must pass.
# Usage: bash mutation_controls.sh <ARGO-Research checkout>
set -u
R=$1; T=$(mktemp -d); mkdir -p $T/tests; cp -r $R/tools $T/; cp $R/tests/test_engine_recovery_interrupt.py $T/tests/
run(){ python3 $T/tests/test_engine_recovery_interrupt.py >/dev/null 2>&1; echo $?; }
F=$T/tools/engine_recovery/interrupt_probe.py; cp $F $F.orig; bad=0
sed -i 's/obs = observe(work, policy)/obs = observe(work, "receipt_absence")/' $F
m=$(run); echo "M1 effect-read removed -> test exit $m"; [ "$m" = 0 ] && bad=1; cp $F.orig $F
python3 - "$F" <<'EOF'
import sys;p=sys.argv[1];s=open(p).read()
s=s.replace('''            if obs["outcome"] == "APPLIED":
                settle(work, led, parent, attempt_id, "DONE")''','''            if obs["outcome"] == "APPLIED":
                pass''');open(p,'w').write(s)
EOF
m=$(run); echo "M2 kernel settle on APPLIED removed -> test exit $m"; [ "$m" = 0 ] && bad=1; cp $F.orig $F
sed -i 's/    return \[r for r in rows if r\["effect_id"\] == EID and (attempt is None or r\["attempt"\] == attempt)\]/    return [r for r in rows if r["effect_id"] == EID and (attempt is None or r["attempt"] == attempt)][:1]/' $F
m=$(run); echo "M3 counter capped at 1 -> test exit $m"; [ "$m" = 0 ] && bad=1; cp $F.orig $F
cmp -s $F $F.orig || bad=1
m=$(run); echo "M0 unmutated -> test exit $m"; [ "$m" != 0 ] && bad=1
rm -rf $T; exit $bad
