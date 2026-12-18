#!/bin/sh
# HERMUZ real-kill review of Research #608. Run from an ARGO-Research checkout of
# branch hermuz/cycle-2026-12-18T0953Z (or main after it merges), with PR #608 fetched:
#   git fetch origin pull/608/head:pr608
# Writes into $OUT (default: a new temp dir). Python 3.13.18 was used.
set -u
OUT=${OUT:-$(mktemp -d)}
git show 0804b4583548e5ea3477e486bbd125372977725b:tools/cognitive_runtime_pilot/runtime.py > "$OUT/runtime_608.py"
# expected blob 58115bc063cb2f3561c1714b0d78b74a5a082a52
git hash-object "$OUT/runtime_608.py"
python3 -I - "$OUT" <<'PY'
import sys
P = sys.argv[1]; s = open(P + '/runtime_608.py').read()
old = """            if self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone():
                raise ValueError('effect intent exists; close it through reconcile_effect')
"""
assert s.count(old) == 1
open(P + '/runtime_608_mut_intent.py', 'w').write(s.replace(old, ''))
i = s.index('def _effect_claim'); j = s.index('finite_clock(now)', i)
open(P + '/runtime_608_mut_effclaim_clock.py', 'w').write(s[:j] + 'pass' + s[j + len('finite_clock(now)'):])
PY
for v in 608 608_mut_intent; do
  ENGINE_RECOVERY_RUNTIME="$OUT/runtime_$v.py" python3 -I -B tools/engine_recovery/interrupt_probe.py harness > "$OUT/run_$v.txt" 2>&1
  echo "$v exit=$?"; tail -3 "$OUT/run_$v.txt"
done
python3 -I -B tools/engine_recovery/interrupt_probe.py harness > "$OUT/run_main.txt" 2>&1; echo "main exit=$?"
# SEMER's _effect_claim clock gap, reproduced independently:
python3 -I -B - "$OUT/runtime_608_mut_effclaim_clock.py" "$OUT/runtime_608.py" <<'PY'
import importlib.util, os, sys, tempfile
for path in sys.argv[1:]:
    spec = importlib.util.spec_from_file_location("rt", path); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
    r = R.Runtime(os.path.join(tempfile.mkdtemp(), 'e.db')); r.enqueue('T', 'b', 'append', {}); c = r.claim('b', 10.0, ttl=5)
    try:
        r.prepare_effect(c, 'fx', {'a': 1}, float('nan')); print(os.path.basename(path), 'WROTE an intent at now=nan')
    except ValueError as e:
        print(os.path.basename(path), 'refused:', e)
PY
