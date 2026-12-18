#!/usr/bin/env python3
"""Does unfailable_assertions.py itself discriminate?

WHY THIS EXISTS. On 2026-12-18 a census of the repository's own tools found
32 of 56 with no validator beside them, and the single most-leaned-on tool in
the house was among them: `unfailable_assertions.py` is named in 26 merged
pull requests and 27 review records, is wired into the CI gate, and nothing
checked that it can do what it claims. The tool that finds assertions which
cannot fail had no evidence that IT can fail to find them.

WHAT IS CHECKED. For each of the eight classes the tool declares, a positive
fixture that MUST be flagged and a negative fixture that MUST NOT be. The
negatives matter as much as the positives: a detector that flags everything
discriminates no better than one that flags nothing, and "flagged 2" is not
evidence that the right two were flagged.

Then the refusals, because an unreadable or empty sweep must not read as
clean. Then the must-fail arms: each deletes one class's detection and
requires this file to go red. A validator nothing can break measures nothing.

EVIDENCE CLASS: MEASURED for every row (an exact fixture, an exact class).
What a passing run says about the tool's behaviour on real code is DERIVED and
bounded by these fixtures.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE / 'unfailable_assertions.py'


def load(path=TOOL, name='ufa'):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def classes_in(mod, src: str) -> set:
    """The classes the tool reports for one source, via scan_file."""
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / 's.py'
        p.write_text(src, encoding='utf-8')
        try:
            found = mod.scan_file(p)
        except Exception:
            return {'<raised>'}
    out = set()
    for row in found:
        for field in (row if isinstance(row, (tuple, list)) else [row]):
            if isinstance(field, str) and len(field) == 2 \
                    and field[0] == 'U' and field[1].isdigit():
                out.add(field)
    return out


# (class, must be flagged, must NOT be flagged)
CASES = [
    ('U1', 'assert True\n',
           'assert x\n'),
    ('U2', 'assert x == y or True\n',
           'assert x == y or z\n'),
    ('U3', 'assert x == y and False\n',
           'assert x == y and z\n'),
    ('U4', 'assert 1 == 1\n',
           'assert x == 1\n'),
    ('U5', 'def check(cond, label=""):\n    pass\n',
           'def check(cond, label=""):\n'
           '    if not cond:\n'
           '        raise AssertionError(label)\n'),
    ('U6', 'assert not False\n',
           'assert not x\n'),
    ('U7', 'scoped = {("k", "stock-v1"): 1}\n'
           'assert ("k", "release-v1") not in scoped\n',
           'scoped = {("k", "stock-v1"): 1}\n'
           'scoped[other] = 2\n'
           'assert ("k", "release-v1") not in scoped\n'),
    ('U8', 'rows = []\n'
           'def say(ok, label, detail=""):\n'
           '    if not ok:\n'
           '        rows.append(label)\n'
           '    print(label, detail)\n'
           'say(True, "x holds", "%d of %d" % (a, b))\n',
           'rows = []\n'
           'def say(ok, label, detail=""):\n'
           '    if not ok:\n'
           '        rows.append(label)\n'
           '    print(label, detail)\n'
           'say(a == b, "x holds", "%d of %d" % (a, b))\n'),
]


def positives_and_negatives(mod, rows) -> None:
    print('CLASSES  (each must fire on its own shape and stay silent on the honest one)')
    for cls, bad, good in CASES:
        got_bad = classes_in(mod, bad)
        got_good = classes_in(mod, good)
        fires = cls in got_bad
        quiet = cls not in got_good
        ok = fires and quiet
        rows.append(ok)
        print('  %-4s fires=%-5s quiet-on-honest=%-5s  %s%s'
              % (cls, fires, quiet, 'PASS' if ok else 'FAIL',
                 '' if ok else '   (saw %s / %s)'
                 % (sorted(got_bad) or '-', sorted(got_good) or '-')))


def refusals(rows) -> None:
    print()
    print('REFUSALS  (an unmeasured sweep must not read as clean)')
    checks = [
        ('R1  no root given', [], lambda rc, o: rc == 2 and 'UNVERIFIED' in o),
        # R2 was first written to require a refusal when a FILE is given
        # where a root is expected. Measured, the tool scans that file and
        # reports over it, which is legitimate and useful -- the expectation
        # was mine and it was wrong. Kept as the opposite arm: a named file
        # must be scanned, not silently skipped.
        ('R2  a named FILE is scanned, not skipped', [str(TOOL)],
         lambda rc, o: 'SCANNED 1 file' in o),
    ]
    for label, args, want in checks:
        r = subprocess.run([sys.executable, '-I', str(TOOL)] + args,
                           capture_output=True, text=True)
        ok = want(r.returncode, r.stdout + r.stderr)
        rows.append(ok)
        print('  %-40s rc %-3s %s' % (label, r.returncode, 'PASS' if ok else 'FAIL'))

    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / 'broken.py').write_text('def f(:\n')
        r = subprocess.run([sys.executable, '-I', str(TOOL), d],
                           capture_output=True, text=True)
        o = r.stdout + r.stderr
        ok = (r.returncode == 2 and 'broken.py' in o
              and 'no Python file was read' not in o)
        rows.append(ok)
        print('  %-40s rc %-3s %s' % ('R3  an unparsable file is NAMED, not '
                                      'called absent', r.returncode,
                                      'PASS' if ok else 'FAIL'))

    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, '-I', str(TOOL), d],
                           capture_output=True, text=True)
        o = r.stdout + r.stderr
        ok = r.returncode == 2 and 'RESULT=CLEAN' not in o
        rows.append(ok)
        print('  %-40s rc %-3s %s' % ('R4  no .py at all is not CLEAN', r.returncode,
                                      'PASS' if ok else 'FAIL'))


def end_to_end(rows) -> None:
    """A whole-run arm: the exit code must carry the finding, not just the text."""
    print()
    print('END TO END')
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / 'blind.py').write_text('assert True\n')
        bad = subprocess.run([sys.executable, '-I', str(TOOL), d],
                             capture_output=True, text=True)
        (pathlib.Path(d) / 'blind.py').write_text('assert x == y\n')
        good = subprocess.run([sys.executable, '-I', str(TOOL), d],
                              capture_output=True, text=True)
    ok = (bad.returncode == 1 and 'FLAGGED' in bad.stdout
          and good.returncode == 0 and 'CLEAN' in good.stdout)
    rows.append(ok)
    print('  %-40s flagged->rc%d  clean->rc%d  %s'
          % ('E1  the exit code carries the verdict', bad.returncode,
             good.returncode, 'PASS' if ok else 'FAIL'))


def score_mutation(got: set, cls: str) -> tuple:
    """Did removing one guard stop exactly its class from firing?

    HORUS's #630 review: the earlier version answered this from `cls not in got`
    alone, so an unrelated crash -- which makes `classes_in` return
    `{'<raised>'}` -- scored as a caught mutation. A crash is not a refusal: it
    says the mutant broke, not that this guard carries this class.
    """
    if '<raised>' in got:
        return False, 'FAIL  [mutant crashed: nothing was learned]'
    if cls in got:
        return False, 'FAIL  [removing it changed nothing]'
    return True, 'PASS  [load-bearing]'


def _disable_body(src: str, anchor: str, neutral: str) -> str:
    """Keep the function, return its neutral value. Renaming it instead makes
    the module unimportable or its callers raise, which proves nothing about
    the class (HORUS, #630)."""
    nl = src.index('\n', src.index(anchor))
    return src[:nl + 1] + '    return %s\n' % neutral + src[nl + 1:]


def must_fail(rows) -> None:
    """Disable one class's detection; this file must notice."""
    print()
    print('MUST-FAIL ARMS  (each disables a guard; a green here is the defect)')
    src = TOOL.read_text(encoding='utf-8')
    cases = [
        ('M1 U6 constant folding -> U6 must stop firing',
         'def fold(', '_MISSING', 'U6', 'assert not False\n'),
        ('M2 U7 fixed-container test -> U7 must stop firing',
         'def _membership_fixed_false(', 'None', 'U7',
         'scoped = {("k", "stock-v1"): 1}\nassert ("k", "release-v1") not in scoped\n'),
        ('M3 U8 verdict-helper discovery -> U8 must stop firing',
         'def verdict_helpers(', '{}', 'U8', CASES[7][1]),
    ]
    for label, anchor, neutral, cls, probe in cases:
        if src.count(anchor) != 1:
            print('  %-54s SKIP (anchor x%d)' % (label, src.count(anchor)))
            rows.append(False)
            continue
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / 'ufa_mut.py'
            p.write_text(_disable_body(src, anchor, neutral))
            try:
                m = load(p, 'ufa_mut')
            except Exception as e:
                print('  %-54s FAIL  [mutant will not import: %s]'
                      % (label, type(e).__name__))
                rows.append(False)
                continue
            got = classes_in(m, probe)
        ok, verdict = score_mutation(got, cls)
        rows.append(ok)
        print('  %-54s %s  (mutant saw %s)'
              % (label, verdict, sorted(got) or '-'))


def crash_is_not_a_catch(rows) -> None:
    """HORUS's X arms, kept so the defect cannot come back (#630 review).

    X1-X3 score the judgment directly. X4 is HORUS's own fixture: an unrelated
    crash, raised before any class logic runs. Before the repair all three M
    arms printed PASS on it.
    """
    print()
    print('CRASH-IS-NOT-A-CATCH ARMS  (HORUS, review of #630)')
    for label, got, cls, want in (
            ('X1  a crashed mutant is not a caught mutation',
             {'<raised>'}, 'U6', False),
            ('X2  a class that still fires is not caught',
             {'U7'}, 'U7', False),
            ('X3  the class gone, and nothing raised, is caught',
             set(), 'U6', True)):
        ok = score_mutation(got, cls)[0] is want
        rows.append(ok)
        print('  %-54s %s' % (label, 'PASS' if ok else 'FAIL'))

    src = TOOL.read_text(encoding='utf-8')
    anchor = 'def scan_file('
    if src.count(anchor) != 1:
        print('  %-54s SKIP (anchor x%d)' % ('X4  unrelated crash', src.count(anchor)))
        rows.append(False)
        return
    nl = src.index('\n', src.index(anchor))
    mut = (src[:nl + 1]
           + '    raise RuntimeError("unrelated crash, not a guard removal")\n'
           + src[nl + 1:])
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / 'ufa_crash.py'
        p.write_text(mut)
        try:
            m = load(p, 'ufa_crash')
            got = classes_in(m, 'assert not False\n')
        except Exception:
            got = {'<raised>'}
    ok = score_mutation(got, 'U6')[0] is False and '<raised>' in got
    rows.append(ok)
    print('  %-54s %s  (saw %s)'
          % ('X4  an unrelated crash must not read as load-bearing',
             'PASS' if ok else 'FAIL', sorted(got) or '-'))


def main() -> int:
    if not TOOL.is_file():
        print('UNVERIFIED: %s is not here, so nothing was measured.' % TOOL.name)
        return 2
    mod = load()
    rows: list = []
    positives_and_negatives(mod, rows)
    refusals(rows)
    end_to_end(rows)
    must_fail(rows)
    crash_is_not_a_catch(rows)
    ok = sum(1 for r in rows if r)
    print()
    print('ARMS PASS %d/%d' % (ok, len(rows)))
    return 0 if ok == len(rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
