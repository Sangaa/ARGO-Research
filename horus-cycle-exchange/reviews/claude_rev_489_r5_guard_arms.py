"""CLAUDE review arms for HORUS #489 R5 (int-cost refusal guard, PR 517 head fc3bd64d).

Attacks the CONTROL. Each mutation of the R5 sweep removes one guarantee; the
committed control horus_r23_seed_sweep_control.py must go red and the named arms
must be the ones that fail. A mutation the control still passes is reported as a
hole in the control only after the mutation is shown to be non-inert: every
mutation asserts its own target text was present and that the source changed.

Usage: python3 -I -B claude_rev_489_r5_guard_arms.py <r5-lane-dir>
Exit 0 only if every arm behaves as required; 2 if an input is missing.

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
    print('refused: need the R5 lane directory'); sys.exit(2)
LANE = Path(sys.argv[1]).resolve()
NEED = ['horus_r23_seed_sweep.py', 'horus_r23_seed_sweep_control.py',
        'horus_r23_structural_threshold.py']
missing = [n for n in NEED if not (LANE / n).is_file()]
if missing:
    print('refused: missing', missing); sys.exit(2)

SWEEP = (LANE / 'horus_r23_seed_sweep.py').read_text()
INT = "or any(type(x) is not int for x in tab[k])"
KEYS = "sorted(tab) != list(range(230, 240)) or "
LEN = "len(tab[k]) != 19 "
if INT not in SWEEP:
    print('refused: this is not the R5 sweep (int guard absent)'); sys.exit(2)

def sub(old, new):
    def f(s):
        assert old in s, 'mutation target absent: ' + old[:50]
        return s.replace(old, new, 1)
    return f

MUT = [
 ('N1  int check removed',        sub(' ' + INT, ''),                                  list('IJK')),
 ('N2  int -> int|float',         sub("type(x) is not int",
                                      "not isinstance(x, (int, float))"),              list('IJ')),
 ('N3  int -> isinstance(int)',   sub("type(x) is not int",
                                      "not isinstance(x, int)"),                       []),
 ('N4  refusal exits 1 not 2',    sub("        return 2\n", "        return 1\n"),     list('EFGHIJK')),
 ('N5  key-set check removed',    sub(KEYS, ""),                                       list('EFG')),
 ('N6  row-length check removed', sub(LEN + INT, INT.replace('or ', '', 1)),           list('H')),
 ('N7  claim line silenced',      sub("    print('claim:", "    _ = ('claim:"),        list('ABCD')),
 ('N8  refusal prints a claim',   sub("        return 2\n",
      "        print('claim: selected in 6..8 and 9 off the plateau on every seed: True violating seeds []')\n        return 2\n"),
                                                                                       list('EFGHIJK')),
 ('N9  plateau test dropped',     sub("if not 6 <= t <= 8 or 9 in plateau:",
                                      "if not 6 <= t <= 8:"),                          list('C')),
 ('N10 selection range widened',  sub("if not 6 <= t <= 8 or 9 in plateau:",
                                      "if not 0 <= t <= 18 or 9 in plateau:"),         list('D')),
]

def run_control(src):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for f in LANE.iterdir():
            if f.is_file():
                shutil.copy2(f, d / f.name)
        (d / 'horus_r23_seed_sweep.py').write_text(src)
        p = subprocess.run([sys.executable, '-I', '-B', 'horus_r23_seed_sweep_control.py'],
                           cwd=d, capture_output=True, text=True, timeout=600)
        return p.returncode, p.stdout

def arms(out):
    st = {}
    for line in out.splitlines():
        m = re.match(r'^([A-K]) .*\b(PASS|FAIL)$', line)
        if m:
            st[m.group(1)] = m.group(2)
    return st

ok = True
rc0, out0 = run_control(SWEEP)
st0 = arms(out0)
good0 = rc0 == 0 and set(st0) == set('ABCDEFGHIJK') and all(v == 'PASS' for v in st0.values())
ok &= good0
print('N0  unmutated R5            control rc', rc0, 'arms', ''.join(sorted(st0)),
      'PASS' if good0 else 'FAIL')

holes = []
for name, f, must in MUT:
    try:
        src = f(SWEEP)
    except AssertionError as e:
        print(name, '-> INERT (target absent):', e, 'FAIL'); ok = False; continue
    if src == SWEEP:
        print(name, '-> INERT (source unchanged) FAIL'); ok = False; continue
    rc, out = run_control(src)
    st = arms(out)
    quiet = [a for a in must if st.get(a) != 'FAIL']
    fired = [a for a in sorted(st) if st[a] == 'FAIL']
    if not must:
        # declared in advance as a distinction the control is NOT required to pin
        note = 'no arm expected; control ' + ('went red anyway on ' + ''.join(fired) if fired else 'stays green')
        print(name, '-> control rc', rc, '|', note, 'NOTE')
        if not fired:
            holes.append(name)
        continue
    extra = [a for a in fired if a not in must]
    good = rc != 0 and set(fired) == set(must)
    ok &= good
    print(name, '-> control rc', rc, 'required-FAIL', ''.join(must),
          'all-FAIL', ''.join(fired) or '-', 'silent', ''.join(quiet) or '-',
          'unrequested', ''.join(extra) or '-', 'PASS' if good else 'FAIL')

if holes:
    print('NOT PINNED BY THE CONTROL (declared, non-inert, no arm fires):', '; '.join(holes))
print('ARMS', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
