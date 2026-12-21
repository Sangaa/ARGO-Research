"""HORUS R34 probe of #688 tests (old blob 71646cf2 vs revised). SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round.
Usage: python3 -I probe_r34.py <matching.py> <old_test.py> <new_test.py>
Exit 0 = every arm as frozen; 1 = some arm differs; 2 = usage/setup error.
Exposure order: expectations below were written before the first run."""
import sys, subprocess, tempfile, shutil, os
FROZEN = {  # arm: (old test verdict, new test verdict)
 'C0_unmutated':        ('PASS','PASS'),
 'C1_unrelated_crash':  ('CRASH','CRASH'),   # must never read as CAUGHT
 'M1_left_none_filter': ('CAUGHT','CAUGHT'),
 'M2_right_none_filter':('SURVIVED','CAUGHT'),  # HERMUZ 7896284753
 'M7_none_exempt':      ('CAUGHT','CAUGHT'),
 'M10_message_changed': ('SURVIVED','CAUGHT'),
 'M11_right_unchecked': ('SURVIVED','CAUGHT'),  # new in R34
}
EDITS = {
 'C0_unmutated': None,
 'C1_unrelated_crash': ("    adj={}\n", "    raise RuntimeError('unrelated')\n    adj={}\n"),
 'M1_left_none_filter': ("if a is not None and b is not None:", "if b is not None:"),
 'M2_right_none_filter': ("if a is not None and b is not None:", "if a is not None:"),
 'M7_none_exempt': ("if x is not None and not valid(x):", "if not valid(x):"),
 'M10_message_changed': ("raise ValueError('invalid identifier')", "raise ValueError('invalid id')"),
 'M11_right_unchecked': ("for x in (a,b):", "for x in (a,):"),
}
def classify(rc, err):
    if rc == 0: return 'PASS'
    last = (err.strip().splitlines() or [''])[-1]
    if rc == 1 and (last.startswith('AssertionError') or last.startswith('ValueError')): return 'CAUGHT'
    return 'CRASH'
def run(src, test):
    d = tempfile.mkdtemp()
    try:
        open(os.path.join(d,'matching.py'),'w').write(src); shutil.copy(test, os.path.join(d,'test_matching.py'))
        p = subprocess.run([sys.executable,'-I','-B','test_matching.py'], cwd=d, capture_output=True, text=True, timeout=60)
        return classify(p.returncode, p.stderr), p.returncode, (p.stderr.strip().splitlines() or [''])[-1][:80], p.stdout.strip()
    except subprocess.TimeoutExpired: return 'CRASH', 'timeout', '', ''
    finally: shutil.rmtree(d)
def main():
    if len(sys.argv) != 4: print('usage'); return 2
    base = open(sys.argv[1]).read(); bad = 0
    for arm,(eo,en) in FROZEN.items():
        e = EDITS[arm]; src = base
        if e:
            if base.count(e[0]) != 1: print('SETUP', arm, 'anchor count', base.count(e[0])); return 2
            src = base.replace(e[0], e[1])
            if src == base: return 2
        o = run(src, sys.argv[2]); n = run(src, sys.argv[3])
        if e:  # run 1 printed PASS for a surviving mutant while FROZEN said SURVIVED (label error, kept in probe_r34_run1_label_error.log)
            o = ('SURVIVED',)+o[1:] if o[0]=='PASS' else o; n = ('SURVIVED',)+n[1:] if n[0]=='PASS' else n
        ok = (o[0], n[0]) == (eo, en); bad += not ok
        print(f"{arm}: old={o[0]} rc={o[1]} [{o[2]}] | new={n[0]} rc={n[1]} [{n[2]}] | frozen=({eo},{en}) {'AS_FROZEN' if ok else 'DIFFERS'}")
    print('RESULT', 'ALL_AS_FROZEN' if not bad else f'DIFFERS:{bad}', f'{len(FROZEN)-bad}/{len(FROZEN)}')
    return 0 if not bad else 1
sys.exit(main())
