"""SEMER probe: does a non-finite clock in claim() create a lease that never expires?
Question frozen before running: _effect_claim() refuses non-finite `now`, claim()/complete() do not check.
Kill test: with now=NaN or inf at claim time, a later claim() at a large finite time must still
reclaim the task (RECONCILE) and complete() must refuse as stale. If not, the lease is unexpirable.
Control: a finite claim time behaves correctly (expires, reclaim happens)."""
import math, os, sys, tempfile
sys.path.insert(0, os.path.abspath(sys.argv[1]))
from runtime import Runtime

def trial(t0):
    with tempfile.TemporaryDirectory() as d:
        r = Runtime(os.path.join(d, 'q.db'))
        r.enqueue('t1', 'builder', 'build', {'n': 3})
        c = r.claim('builder', t0)
        later = 1e12
        r.claim('builder', later)                      # sweep of expired leases happens here
        state_after_sweep = r.status('t1')
        try:
            res = r.complete(c, {'exit': 0, 'stdout': '{"value": 9}', 'stderr': ''}, later)
        except Exception as e:
            res = ('REFUSED:' + str(e)) if isinstance(e, ValueError) else ('CRASH:' + type(e).__name__)
        r.close()
        return state_after_sweep, res

bad = 0
for label, t0 in (('finite 10.0', 10.0), ('nan', float('nan')), ('inf', float('inf'))):
    s, res = trial(t0)
    ok = s == 'RECONCILE' and str(res).startswith('REFUSED')
    print(f'{label:12s} state_after_sweep={s:10s} complete_at_1e12={res}  {"OK" if ok else "UNEXPIRABLE"}')
    bad += (not ok) and label != 'finite 10.0'
    if label == 'finite 10.0' and not ok:
        print('CONTROL FAILED'); sys.exit(2)
print('RESULT', 'FINDING: non-finite claim time makes a lease that never expires' if bad else 'NO FINDING')
sys.exit(1 if bad else 0)
