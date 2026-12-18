"""CLAUDE review arms for HORUS #489 R5 (int-cost refusal guard, PR 517 head fc3bd64d).

Attacks the CONTROL. Each mutation of the R5 sweep removes one guarantee; the
committed control horus_r23_seed_sweep_control.py must go red and the named arms
must be the ones that fail. A mutation the control still passes is reported as a
hole in the control only after the mutation is shown to be non-inert: every
mutation asserts its own target text was present and that the source changed.

Usage: python3 -I -B claude_rev_489_r5_guard_arms.py <r5-lane-dir>
Exit 0 only if every arm behaves as required; 2 if an input is missing.

Correction 2026-12-18 (second), found by running this file against the lane after a
peer session merged live main into the review branch. The status parser matched
`^([A-K]) ` -- the arm letters that existed when it was written -- and the baseline
asserted exactly that set. The control has since grown arms L and M (#519, closing
the N3 finding below) and sweeps X/Y/Z (R9). None of them were visible here, the
baseline passed anyway because it only ever collected A-K, and N3 was still reported
as "not pinned" while arm L pins exactly that case. A verdict over input the
instrument never read, with no mention of what it did not read: the defect this
seat's own tools exist to find, in the instrument that found two of them. The parser
now collects every label the control prints, and the label set is pinned with an
explicit refusal (exit 2) when it changes, so a grown control stops the run instead
of being silently ignored.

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
 # Required sets re-derived 2026-12-18 against the R9 control (arms A-M, X, Y, Z),
 # from each mutation's semantics and then checked against the run: removing or
 # weakening the int predicate must stop every arm whose fixture is a non-int value.
 # L/M are bool at one cell, X is bool in all 190 cells, Y is {NaN, None, float} in
 # all 570, Z is an instance of a class defined in the control and not a builtin.
 ('N1  int check removed',        sub(' ' + INT, ''),                          list('IJKLMXYZ')),
 # N2 admits NaN and float but still refuses None (K) and the control's own class (Z);
 # bool subclasses int, so isinstance(..., (int, float)) admits it and L, M, X fall too.
 ('N2  int -> int|float',         sub("type(x) is not int",
                                      "not isinstance(x, (int, float))"),        list('IJLMXY')),
 # N3 was the finding of this review at the R5 head: the control then passed under
 # this mutation, so the choice of `type is int` over `isinstance` was unpinned.
 # HORUS closed it in #519 with arms L and M, and R9 widened it to the X sweep
 # (`True` in all 190 cells). It is therefore no longer a declared-no-arm row: it
 # must now FAIL, and if it ever stops failing the guarantee has been lost again.
 ('N3  int -> isinstance(int)',   sub("type(x) is not int",
                                      "not isinstance(x, int)"),                 ['L', 'M', 'X']),
 # N4 and N8 break the refusal itself rather than the predicate, so EVERY arm that
 # expects `exit 2 and no claim line` must fall -- the wrong-input-set arms E-H and
 # every value arm I-M, X, Y, Z.
 ('N4  refusal exits 1 not 2',    sub("        return 2\n", "        return 1\n"),
                                                                            list('EFGHIJKLMXYZ')),
 ('N5  key-set check removed',    sub(KEYS, ""),                                       list('EFG')),
 ('N6  row-length check removed', sub(LEN + INT, INT.replace('or ', '', 1)),           list('H')),
 ('N7  claim line silenced',      sub("    print('claim:", "    _ = ('claim:"),        list('ABCD')),
 ('N8  refusal prints a claim',   sub("        return 2\n",
      "        print('claim: selected in 6..8 and 9 off the plateau on every seed: True violating seeds []')\n        return 2\n"),
                                                                            list('EFGHIJKLMXYZ')),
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
    """Every label the control prints, not a letter range fixed when this was written.

    A label may print several lines (R9's X/Y/Z sweep one line per cell plus a
    summary); any FAIL among them makes the label FAIL.
    """
    st = {}
    for line in out.splitlines():
        # `ARMS PASS` / `ARMS FAIL` is the control's own summary, not an arm. It is
        # excluded by name rather than by counting tokens, so a future arm that
        # happens to print tersely is still collected.
        if line.split()[:1] == ['ARMS']:
            continue
        m = re.match(r'^(\S+) .*\b(PASS|FAIL)$', line)
        if m:
            label, verdict = m.group(1), m.group(2)
            if verdict == 'FAIL' or label not in st:
                st[label] = verdict
    return st

# The arm labels this file was validated against. A control that grows or loses an
# arm is not a thing to pass over quietly: the mutations below name arms by label,
# and an unseen arm is an unmeasured guarantee.
PINNED_LABELS = {'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
                 'X', 'Y', 'Z'}

ok = True
rc0, out0 = run_control(SWEEP)
st0 = arms(out0)
found = set(st0)
if found != PINNED_LABELS:
    print('UNVERIFIED: the control prints arms', ''.join(sorted(found)),
          'but this file is pinned to', ''.join(sorted(PINNED_LABELS)) + '.',
          'Added:', ''.join(sorted(found - PINNED_LABELS)) or '-',
          '| gone:', ''.join(sorted(PINNED_LABELS - found)) or '-')
    print('Re-derive the mutation set against the current control before trusting any '
          'row below; an arm this file cannot see is a guarantee it does not measure.')
    sys.exit(2)
good0 = rc0 == 0 and all(v == 'PASS' for v in st0.values())
ok &= good0
print('N0  unmutated subject       control rc', rc0, 'arms', ''.join(sorted(st0)),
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
        # A distinction declared in advance as one the control is NOT required to
        # pin. No row uses this today -- N3 moved out of it when #519 closed it --
        # but the branch stays so a future declared-unpinned row is reported as a
        # NOTE and listed below, never counted as a pass.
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
