"""CLAUDE review arms for HORUS #489 R4 (horus_r23_seed_sweep.py refusal guard).

Attacks the CONTROL, not the sweep. For each mutation of the R4 sweep, the
control horus_r23_seed_sweep_control.py must go red and name the arm(s) whose
guard the mutation removed. A mutation the control still passes is a hole in the
control, not a defect of the sweep -- unless the mutation was inert, which is why
every mutation also asserts that the sweep source actually changed.

Usage: python3 -I -B claude_rev_489_r4_refusal_arms.py <lane-dir> [r3-sweep.py]
Exit 0 only if every arm behaves as required. Exit 2 if an input is missing.

Correction 2026-12-18, from the same Codex finding on #518 that was accepted for
claude_rev_489_r5_bool_cost_control.py: an arm was scored on `not quiet` -- every
REQUIRED arm failed -- which does not say that only those arms failed. The review
record claims each mutation fires "exactly the arms it should and no others", and
that claim was read off the printed column rather than enforced here. A mutation
that broke every arm would have passed. The test is now set equality, so the script
asserts what the record claims.
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

if len(sys.argv) < 2:
    print('refused: need the lane directory holding horus_r23_seed_sweep{,_control}.py')
    sys.exit(2)
LANE = Path(sys.argv[1]).resolve()
R3 = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
NEED = ['horus_r23_seed_sweep.py', 'horus_r23_seed_sweep_control.py',
        'horus_r23_structural_threshold.py']
missing = [n for n in NEED if not (LANE / n).is_file()]
if missing or (R3 is not None and not R3.is_file()):
    print('refused: missing', missing or [str(R3)])
    sys.exit(2)

SWEEP = (LANE / 'horus_r23_seed_sweep.py').read_text()

GUARD = ("    if sorted(tab) != list(range(230, 240)) or any(len(tab[k]) != 19 for k in tab):\n"
         "        print('refused: table is not seeds 230..239 with 19 costs each; no verdict', sorted(tab))\n"
         "        return 2\n")
assert GUARD in SWEEP, 'guard text not found; the subject moved, re-derive the mutations'

def sub(old, new):
    def f(s):
        assert old in s, 'mutation text absent: ' + old[:48]
        return s.replace(old, new, 1)
    return f

MUT = [
 # name,                      mutate,                                             arms that MUST turn FAIL
 ('M1 guard removed entirely', sub(GUARD, ''),                                    ['E', 'F', 'G', 'H']),
 ('M2 refusal exits 1 not 2',  sub('        return 2\n', '        return 1\n'),   ['E', 'F', 'G', 'H']),
 ('M3 key check only',         sub(" or any(len(tab[k]) != 19 for k in tab)", ""),['H']),
 ('M4 row-length check only',  sub("sorted(tab) != list(range(230, 240)) or ", ""), ['E', 'F', 'G']),
 ('M5 plateau test dropped',   sub("if not 6 <= t <= 8 or 9 in plateau:", "if not 6 <= t <= 8:"), ['C']),
 ('M6 selection range widened',sub("if not 6 <= t <= 8 or 9 in plateau:", "if not 0 <= t <= 18 or 9 in plateau:"), ['D']),
 ('M7 claim line silenced',    sub("    print('claim:", "    _ = ('claim:"),       ['A', 'B', 'C', 'D']),
 ('M8 refusal prints a claim', sub("        return 2\n",
                                   "        print('claim: selected in 6..8 and 9 off the plateau on every seed: True violating seeds []')\n        return 2\n"),
                                                                                  ['E', 'F', 'G', 'H']),
]

def run_control(sweep_src, tag):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for f in LANE.iterdir():
            if f.is_file():
                shutil.copy2(f, d / f.name)
        (d / 'horus_r23_seed_sweep.py').write_text(sweep_src)
        p = subprocess.run([sys.executable, '-I', '-B', 'horus_r23_seed_sweep_control.py'],
                           cwd=d, capture_output=True, text=True, timeout=300)
        return p.returncode, p.stdout

def arm_status(out):
    st = {}
    for line in out.splitlines():
        m = re.match(r'^([A-H]) .*\b(PASS|FAIL)$', line)
        if m:
            st[m.group(1)] = m.group(2)
    return st

ok = True
rc0, out0 = run_control(SWEEP, 'M0')
base_st = arm_status(out0)
good0 = rc0 == 0 and set(base_st) == set('ABCDEFGH') and all(v == 'PASS' for v in base_st.values())
ok &= good0
print('M0 unmutated R4           rc', rc0, 'arms', ''.join(sorted(base_st)),
      'all PASS' if good0 else 'UNEXPECTED', 'PASS' if good0 else 'FAIL')

for name, f, must in MUT:
    try:
        src = f(SWEEP)
    except AssertionError as e:
        print(name, '-> INERT (text absent):', e, 'FAIL'); ok = False; continue
    if src == SWEEP:
        print(name, '-> INERT (source unchanged) FAIL'); ok = False; continue
    rc, out = run_control(src, name)
    st = arm_status(out)
    fired = [a for a in sorted(st) if st[a] == 'FAIL']
    quiet = [a for a in must if st.get(a) != 'FAIL']
    extra = [a for a in fired if a not in must]
    good = rc != 0 and set(fired) == set(must)
    ok &= good
    print(name, '-> control rc', rc, 'required-FAIL', ''.join(must),
          'fired', ''.join(fired) or '-', 'silent', ''.join(quiet) or '-',
          'unrequested', ''.join(extra) or '-', 'PASS' if good else 'FAIL')

if R3 is not None:
    rc, out = run_control(R3.read_text(), 'R3')
    st = arm_status(out)
    want_fail = ['E', 'F', 'G', 'H']
    quiet = [a for a in want_fail if st.get(a) != 'FAIL']
    fired = [a for a in sorted(st) if st[a] == 'FAIL']
    extra = [a for a in fired if a not in want_fail]
    crash = 'crash' in out
    good = rc != 0 and set(fired) == set(want_fail) and crash
    ok &= good
    print('R3 sweep (pre-guard)      -> control rc', rc, 'EFGH silent', ''.join(quiet) or '-',
          'unrequested', ''.join(extra) or '-', 'crash-reported', crash,
          'PASS' if good else 'FAIL')

print('ARMS', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
