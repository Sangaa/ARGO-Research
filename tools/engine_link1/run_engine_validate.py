#!/usr/bin/env python3
"""Mutation controls for run_engine.py's own controls (Codex review of #568).

1. Plan rebuilt from observed rows (the defect Codex reproduced): the
   'one observation missing' breakage must then pass stage B -- i.e. the
   control can tell the fixed engine from the defective one.
2. A kernel that ACCEPTS a tampered receipt: the tamper control must then
   report kernel_refused False, so it cannot print CAUGHT for that reason.
Run: python3 -I run_engine_validate.py --research R --library L
"""
import argparse, importlib.util, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent


def load(src, name):
    spec = importlib.util.spec_from_loader(name, loader=None)
    m = importlib.util.module_from_spec(spec)
    exec(compile(src, name, 'exec'), m.__dict__)
    return m


a = argparse.ArgumentParser(); a.add_argument('--research', required=True); a.add_argument('--library', required=True)
args = a.parse_args()
R, L = pathlib.Path(args.research).resolve(), pathlib.Path(args.library).resolve()
src = (HERE / 'run_engine.py').read_text()
bad = []

real = load(src, 'real')
rc, st, rep = real.engine(R, L, drop_row=True)
ok = (rc, st) == (1, 'B') and rep['stages']['B']['missing'] == 1
print('real engine, one observation missing -> stopped at B with missing=1:', ok); bad += [] if ok else ['real-missing']

old_plan = src.replace(
    "    plan = Plan(tuple(Requirement(json.loads(k)[0], 1, 0) for k in sorted(FROZEN)),\n"
    "                tuple(Case(json.loads(k)[0], k, True) for k in sorted(FROZEN)))",
    "    plan = Plan(tuple(Requirement(g, 1, 0) for g in sorted({json.loads(r['key'])[0] for r in rows})),\n"
    "                tuple(Case(json.loads(r['key'])[0], r['key'], True) for r in rows))")
assert old_plan != src
m1 = load(old_plan, 'mut_plan')
rc, st, rep = m1.engine(R, L, drop_row=True)
ok = rep['stages'].get('B', {}).get('ok') is True
print('mutant plan-from-rows lets the missing observation pass B (so the control discriminates):', ok); bad += [] if ok else ['mut-plan']

m2 = load(src, 'mut_kernel')
orig = m2.stage_cd_decision
calls = {'n': 0}
def accepting(*a, **k):
    calls['n'] += 1
    rc, out = orig(*a, **k)
    if calls['n'] == 1:   # the kernel-side check on the tampered receipt
        out = dict(out, status='CONTINUE_ELIGIBLE_WORK',
                   command_receipts=[dict(out['command_receipts'][0], status='LOCAL_RECEIPT_BYTES_MATCH', needs_reconciliation=False)])
        rc = 0
    return rc, out
m2.stage_cd_decision = accepting
rc, st, rep = m2.engine(R, L, tamper=True)
ok = rep.get('kernel_refused') is False
print('mutant kernel accepting a tampered receipt -> kernel_refused False:', ok); bad += [] if ok else ['mut-kernel']

# 4. CLAUDE #586 IMPROVE: with a stage-C defect, the Library-revision control
#    must say STOPPED EARLIER at C, not NOT CAUGHT.
import io, contextlib
m3 = load(src.replace("and out.get('unverified_completion_attempts') == ['a1'],",
                      "and out.get('unverified_completion_attempts') == ['NEVER'],"), 'mut_stage_c')
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    m3.main(['--research', str(R), '--library', str(L), '--controls'])
line = [l for l in buf.getvalue().splitlines() if 'nonexistent Library revision' in l]
ok = bool(line) and 'STOPPED EARLIER at C' in line[0]
print('stage-C defect -> Library control reads STOPPED EARLIER at C:', ok); bad += [] if ok else ['stopped-earlier']

print('RESULT=%s' % ('DISCRIMINATING' if not bad else 'NOT_DISCRIMINATING ' + ','.join(bad)))
sys.exit(1 if bad else 0)
