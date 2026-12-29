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
9. (MAAT on Research #907, 8097940135, P1) a layer that writes its words into QUERY itself, at module level
   before engine(), must leave query_source UNKNOWN (rc 2 at D); a mutant comparing against the live QUERY
   instead of the load-time _DESIGNED_QUERY must pass D with the false label.
10. (WASL on KOP #959, 8098194814, P2) a Library that answers with cards but does not echo the query must give
   UNKNOWN (rc 2 at D) while the nonexistent-revision control stays BROKEN at D; a mutant that defaults the
   missing echo to the designed query must pass D with query null.
11. (HORUS on Research #130, 8097074687) when the engine cannot run (rc 2 at A, as on a shallow clone) every
   control must read NOT RUN, never NOT CAUGHT; with that branch removed they read NOT CAUGHT.
0. (CLAUDE on Research #1004, narrowing 2) every arm below reads a verdict off main() or engine(), so
   the unmutated main --controls must first give its known-good result in the same process and paths:
   exit 0, six CONTROL lines all CAUGHT, ENGINE=RUNS. Otherwise nothing is scored: RESULT=UNVERIFIED,
   exit 2 (a red the environment supplies is not a mutant noticed; SEMER's and CLAUDE's red-baseline cards).
6b. (CLAUDE on #1004, narrowing 1) when the field is read outside the located block, the deletion arm
   reports main-arm-guard-not-isolated instead of crashing on an assert.
Run: python3 -I run_engine_validate.py --research R --library L
Exit: 0 DISCRIMINATING, 1 NOT_DISCRIMINATING, 2 UNVERIFIED (baseline not green).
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

import io, contextlib


def baseline(source, tag):
    """Arm 0: the unmutated main --controls in this process and these paths."""
    m = load(source, tag)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            brc = m.main(['--research', str(R), '--library', str(L), '--controls'])
    except Exception as e:  # a crash is not a green baseline
        return False, 'raised %s' % type(e).__name__
    out = buf.getvalue().splitlines()
    cl = [l for l in out if l.startswith('CONTROL ')]
    ok = (brc == 0 and len(cl) == 6 and all(l.endswith(' CAUGHT') and not l.endswith('NOT CAUGHT') for l in cl)
          and 'ENGINE=RUNS' in out)
    return ok, 'rc %s, %d CONTROL lines, %d CAUGHT, ENGINE=RUNS %s' % (
        brc, len(cl), sum(1 for l in cl if l.endswith(' CAUGHT') and not l.endswith('NOT CAUGHT')), 'ENGINE=RUNS' in out)


ok0, why0 = baseline(src, 'baseline')
print('baseline: unmutated main --controls -> rc 0, 6 CAUGHT, ENGINE=RUNS (%s):' % why0, ok0)
if not ok0:
    print('RESULT=UNVERIFIED baseline-not-green')
    sys.exit(2)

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
    if m1_src == src or "crep.get('kernel_refused')" in m1_src:
        # main() reads the field outside the located block too: deleting the block does not remove
        # the consumer, so this arm cannot say what it claims. Report, do not crash (#1004, narrowing 1).
        print('M1 locator: kernel_refused is still read in main() after deleting the located block: False')
        bad += ['main-arm-guard-not-isolated']
    else:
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

# 9. MAAT P1: the layer writes into QUERY itself, before engine(), and leaves it there.
def qp_segment(source):
    t = ast.parse(source)
    f = [x for x in t.body if isinstance(x, ast.FunctionDef) and x.name == 'query_provenance']
    return (f[0].lineno, f[0].end_lineno) if len(f) == 1 else None

def module_query_run(source, tag):
    m = load(source, tag)
    m.QUERY = 'receipt judge'
    rc_, st_, rep_ = m.engine(R, L)
    return rc_, st_, rep_['stages'].get('D', {})

rc9, st9, d9 = module_query_run(src, 'p1_real')
ok = (rc9, st9) == (2, 'D') and d9.get('query_source') == 'UNKNOWN' and d9.get('query') == 'receipt judge'
print('QUERY rewritten at module level -> UNVERIFIED at D, UNKNOWN (rc %s, stage %s):' % (rc9, st9), ok)
bad += [] if ok else ['p1-real']
span = qp_segment(src)
lines = src.splitlines(keepends=True)
fseg = ''.join(lines[span[0] - 1:span[1]]) if span else ''
if not span or fseg.count('_DESIGNED_QUERY') < 2:
    print('P1 locator: _DESIGNED_QUERY not found in query_provenance: False'); bad += ['p1-guard-not-found']
else:
    m9_src = ''.join(lines[:span[0] - 1]) + fseg.replace('_DESIGNED_QUERY', 'QUERY') + ''.join(lines[span[1]:])
    assert m9_src != src and '_DESIGNED_QUERY' not in ''.join(m9_src.splitlines(keepends=True)[span[0] - 1:span[1]])
    rcm, stm, dm = module_query_run(m9_src, 'p1_mut')
    ok = (rcm, stm) == (0, None) and dm.get('query_source') == 'DESIGNER_FIXED' and dm.get('query') == 'receipt judge'
    print('mutant compares live QUERY -> passes D with the false label (rc %s):' % rcm, ok)
    bad += [] if ok else ['p1-arm-cannot-fail']

# 10. WASL P2: the Library answers with cards but drops the query echo.
def no_echo_run(source, tag):
    m = load(source, tag)
    real_cd, dropped = m.stage_cd_decision, {'n': 0}
    def drop_echo(*a, **k):
        rc_, out = real_cd(*a, **k)
        e = out.get('experience')
        if isinstance(e, dict) and 'query' in e:
            dropped['n'] += 1
            out = dict(out, experience={k_: v for k_, v in e.items() if k_ != 'query'})
        return rc_, out
    m.stage_cd_decision = drop_echo
    rc_, st_, rep_ = m.engine(R, L)
    return rc_, st_, rep_['stages'].get('D', {}), dropped['n']

rc10, st10, d10, n10 = no_echo_run(src, 'p2_real')
ok = n10 == 1 and (rc10, st10) == (2, 'D') and d10.get('query_source') == 'UNKNOWN' and d10.get('query') is None \
     and d10.get('status') == 'LEXICAL_CANDIDATES' and bool(d10.get('cards'))
print('cards returned without the query echo -> UNVERIFIED at D, UNKNOWN (rc %s, stage %s, dropped %d):' % (rc10, st10, n10), ok)
bad += [] if ok else ['p2-real']
rcn, stn, _ = real.engine(R, L, lib_rev='0' * 40)
ok = (rcn, stn) == (1, 'D')
print('nonexistent Library revision still BROKEN at D (rc %s, stage %s):' % (rcn, stn), ok)
bad += [] if ok else ['p2-no-answer-broken']
p2_line = "answered = None if did_answer else _DESIGNED_QUERY"
if src.count(p2_line) != 1:
    print('P2 locator: %d lines found, expected 1: False' % src.count(p2_line)); bad += ['p2-guard-not-found']
else:
    rcm, stm, dm, nm = no_echo_run(src.replace(p2_line, 'answered = _DESIGNED_QUERY', 1), 'p2_mut')
    ok = nm == 1 and (rcm, stm) == (0, None) and dm.get('query_source') == 'DESIGNER_FIXED' and dm.get('query') is None
    print('mutant defaults the missing echo -> passes D with query null (rc %s):' % rcm, ok)
    bad += [] if ok else ['p2-arm-cannot-fail']

# 11. HORUS: an engine that cannot run must not make the controls read NOT CAUGHT.
def unrunnable_controls(source, tag):
    m = load(source, tag)
    m.engine = lambda *a, **k: (2, 'A', {'stages': {'A': {'ok': None, 'error': 'forced: cannot run'}}})
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mrc = m.main(['--research', str(R), '--library', str(L), '--controls'])
    return mrc, [l for l in buf.getvalue().splitlines() if l.startswith('CONTROL ')]

rc11, cl11 = unrunnable_controls(src, 'nr_real')
ok = rc11 == 2 and len(cl11) == 6 and all('NOT RUN (engine UNVERIFIED at A)' in l for l in cl11)
print('engine cannot run -> 6 controls NOT RUN, rc 2 (rc %s):' % rc11, ok)
bad += [] if ok else ['not-run-real']
nr = ("            elif crc == 2:\n")
i = src.find(nr)
j = src.find("            elif crc == 1 and cstage", i)
if src.count(nr) != 1 or j < 0:
    print('NOT RUN locator: branch not found: False'); bad += ['not-run-guard-not-found']
else:
    rcm, clm = unrunnable_controls(src[:i] + src[j:], 'nr_mut')
    ok = len(clm) == 6 and all(l.endswith('NOT CAUGHT') for l in clm)
    print('NOT RUN branch removed -> controls read NOT CAUGHT:', ok)
    bad += [] if ok else ['not-run-arm-cannot-fail']

print('RESULT=%s' % ('DISCRIMINATING' if not bad else 'NOT_DISCRIMINATING ' + ','.join(bad)))
sys.exit(1 if bad else 0)
