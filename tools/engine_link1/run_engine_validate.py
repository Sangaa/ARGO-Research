#!/usr/bin/env python3
"""Mutation controls for run_engine.py's own controls (Codex review of #568).

1. Plan rebuilt from observed rows (the defect Codex reproduced): the
   'one observation missing' breakage must then pass stage B -- i.e. the
   control can tell the fixed engine from the defective one.
2. A kernel that ACCEPTS a tampered receipt: the tamper control must then
   report kernel_refused False, so it cannot print CAUGHT for that reason.
3. (CLAUDE #586) a stage-C defect makes the Library control read STOPPED EARLIER.
4. (E7, ARGO on #628) main --controls with that accepting kernel must print
   the tamper control NOT CAUGHT and exit non-zero: main() USES kernel_refused.
5. The main() arm must be able to fail: with main()'s kernel_refused lines deleted
   (located by AST inside main) the main() arm goes false.
7. (ARGO on #664, 7843423389) stage C's next.task == 'T2' had no control. The
   'decision names another task' control must stop at C with ONLY that condition
   false (exit 0, receipt matching, next = T0), and with that one condition removed
   from engine() (located by AST, confirmed applied) main --controls must print the
   control NOT CAUGHT and exit non-zero.
8. (HORUS on Research #130, 8089998381) stage D's query_source was a literal. With the ledger
   sending other words, the real engine must report UNKNOWN and stop UNVERIFIED at D; a mutant
   whose query_provenance() always says DESIGNER_FIXED must pass D with the false label.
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

# 5. E7 (ARGO test on #628, 7840352871): arm 3 shows engine() REPORTS
#    kernel_refused False; nothing showed that main() USES it. Run main --controls
#    with a kernel that accepts only the refused (tampered) receipt: the tamper
#    control must read NOT CAUGHT and main must exit non-zero. The wrapper counts
#    the calls it altered, so an arm whose mutation never took effect cannot pass.
def main_uses_kernel_refusal(source, tag):
    m = load(source, tag)
    real_cd = m.stage_cd_decision
    altered = {'n': 0}
    def accept_refusal(*a, **k):
        rc, out = real_cd(*a, **k)
        if out.get('status') == 'RECONCILE_COMMAND_RECEIPTS':
            altered['n'] += 1
            out = dict(out, status='CONTINUE_ELIGIBLE_WORK',
                       command_receipts=[dict(out['command_receipts'][0], status='LOCAL_RECEIPT_BYTES_MATCH',
                                              needs_reconciliation=False)])
            rc = 0
        return rc, out
    m.stage_cd_decision = accept_refusal
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mrc = m.main(['--research', str(R), '--library', str(L), '--controls'])
    tl = [l for l in buf.getvalue().splitlines() if l.startswith('CONTROL tampered receipted stdout')]
    return altered['n'] == 1 and len(tl) == 1 and tl[0].endswith('NOT CAUGHT') and mrc != 0, altered['n'], tl, mrc

ok, n, tl, mrc = main_uses_kernel_refusal(src, 'mut_main_kernel')
print('accepting kernel -> main --controls: tamper NOT CAUGHT, rc != 0 (altered %d call, rc %s):' % (n, mrc), ok)
bad += [] if ok else ['main-uses-kernel-refusal']

# 6. The main() arm must be able to fail: delete the main() lines that read kernel_refused
#    (located by AST inside main, not by text order) and the main() arm must go false.
import ast
tree = ast.parse(src)
fn = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == 'main'][0]
hits = [n_ for n_ in ast.walk(fn) if isinstance(n_, ast.If) and ast.unparse(n_.test) == "'tamper' in kw"]
if len(hits) != 1:
    # The guard the main() arm protects is not where it was (or is gone): report, do not crash.
    print('M1 locator: main() has %d "if \'tamper\' in kw" blocks, expected 1: False' % len(hits))
    bad += ['main-arm-guard-not-found']
else:
    lines = src.splitlines(keepends=True)
    m1_src = ''.join(lines[:hits[0].lineno - 1] + lines[hits[0].end_lineno:])
    assert m1_src != src and "crep.get('kernel_refused')" not in m1_src
    ok6, n6, tl6, mrc6 = main_uses_kernel_refusal(m1_src, 'mut_m1')
    ok = (not ok6) and n6 == 1 and bool(tl6) and tl6[0].endswith(' CAUGHT') and not tl6[0].endswith('NOT CAUGHT')
    print('M1 (main ignores kernel_refused) -> main() arm false, tamper line reads CAUGHT:', ok)
    bad += [] if ok else ['main-arm-cannot-fail']

# 7. ARGO on #664 (7843423389): the stage-C condition next.task == 'T2' survived removal.
rc7, st7, rep7 = real.engine(R, L, other_first=True)
c7 = rep7['stages'].get('C', {})
ok = ((rc7, st7) == (1, 'C') and c7.get('exit') == 0 and c7.get('receipt_status') == 'LOCAL_RECEIPT_BYTES_MATCH'
      and c7.get('needs_reconciliation') is False and (c7.get('next') or {}).get('task') == 'T0')
print("other task first -> stopped at C with exit 0, receipt matching, next T0 (only the T2 condition false):", ok)
bad += [] if ok else ['t2-control-isolates']
cond = "and (out.get('next') or {}).get('task') == 'T2'"
eng = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == 'engine'][0]
seg = ''.join(src.splitlines(keepends=True)[eng.lineno - 1:eng.end_lineno])
if seg.count(cond) != 1 or src.count(cond) != 1:
    print('T2 locator: condition found %d times in engine(), %d in file, expected 1: False' % (seg.count(cond), src.count(cond)))
    bad += ['t2-guard-not-found']
else:
    m7_src = src.replace(cond, '', 1)
    assert m7_src != src and cond not in m7_src
    m7 = load(m7_src, 'mut_t2')
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mrc7 = m7.main(['--research', str(R), '--library', str(L), '--controls'])
    tl7 = [l for l in buf.getvalue().splitlines() if l.startswith('CONTROL decision names another task')]
    ok = len(tl7) == 1 and tl7[0].endswith('NOT CAUGHT') and mrc7 != 0
    print('T2 condition removed -> control NOT CAUGHT, main rc != 0 (%s, rc %s):' % (tl7, mrc7), ok)
    bad += [] if ok else ['t2-arm-cannot-fail']

# 8. HORUS on Research #130 (8089998381): query_source was a literal, so a layer that writes the query
#    would still be reported DESIGNER_FIXED. A wrapper makes the ledger send other words (as a query-writing
#    layer would; words that still hit cards, so only the label can stop D); the real engine must then report query_source UNKNOWN and stop UNVERIFIED (rc 2) at D.
#    The mutant whose query_provenance() always returns DESIGNER_FIXED (located by AST, confirmed applied)
#    must, under the same wrapper, pass D with the false label: the arm can tell the two apart.
def written_query_run(module):
    real_cd, swapped = module.stage_cd_decision, {'n': 0}
    def layer_writes_query(*a, **k):
        saved, module.QUERY = module.QUERY, 'receipt judge'
        try:
            swapped['n'] += 1
            return real_cd(*a, **k)
        finally:
            module.QUERY = saved
    module.stage_cd_decision = layer_writes_query
    rc_, st_, rep_ = module.engine(R, L)
    return rc_, st_, rep_['stages'].get('D', {}), swapped['n']

rc0, st0, rep0 = real.engine(R, L)
d0 = rep0['stages'].get('D', {})
ok = (rc0, st0) == (0, None) and d0.get('query_source') == 'DESIGNER_FIXED' and d0.get('query') == real.QUERY
print('clean run -> rc 0, query_source DESIGNER_FIXED derived from the query actually answered:', ok)
bad += [] if ok else ['query-source-clean']
rc8, st8, d8, n8 = written_query_run(load(src, 'qsrc_real'))
ok = n8 == 1 and (rc8, st8) == (2, 'D') and d8.get('query_source') == 'UNKNOWN' and d8.get('query') == 'receipt judge'
print('ledger sends other words -> UNVERIFIED at D, query_source UNKNOWN (rc %s, stage %s, %s):' % (rc8, st8, d8.get('query_source')), ok)
bad += [] if ok else ['query-source-derived']
qp = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == 'query_provenance']
rets = [n_ for n_ in ast.walk(qp[0]) if isinstance(n_, ast.Return)] if len(qp) == 1 else []
if len(qp) != 1 or not rets:
    print('query_provenance locator: %d functions found, expected 1: False' % len(qp))
    bad += ['query-source-guard-not-found']
else:
    last = max(rets, key=lambda n_: n_.lineno)   # the final return, not the except branch
    lines = src.splitlines(keepends=True)
    seg = lines[last.lineno - 1]
    m8_src = ''.join(lines[:last.lineno - 1]) + seg[:last.col_offset] + "return 'DESIGNER_FIXED'\n" + ''.join(lines[last.end_lineno:])
    assert m8_src != src
    rcm, stm, dm, nm = written_query_run(load(m8_src, 'qsrc_mut'))
    ok = nm == 1 and (rcm, stm) == (0, None) and dm.get('query_source') == 'DESIGNER_FIXED' and dm.get('query') == 'receipt judge'
    print('mutant provenance always DESIGNER_FIXED -> passes D with the false label (rc %s):' % rcm, ok)
    bad += [] if ok else ['query-source-arm-cannot-fail']

print('RESULT=%s' % ('DISCRIMINATING' if not bad else 'NOT_DISCRIMINATING ' + ','.join(bad)))
sys.exit(1 if bad else 0)
