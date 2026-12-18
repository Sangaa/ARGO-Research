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


def must_fail(rows) -> None:
    """Delete one class's detection; this file must notice."""
    print()
    print('MUST-FAIL ARMS  (each deletes a guard; a green here is the defect)')
    src = TOOL.read_text(encoding='utf-8')
    cases = [
        ('M1 U6 constant folding -> U6 must stop firing',
         'def fold(', 'def _fold_disabled(', 'U6', 'assert not False\n'),
        ('M2 U7 fixed-container test -> U7 must stop firing',
         'def _membership_fixed_false(', 'def _mff_disabled(', 'U7',
         'scoped = {("k", "stock-v1"): 1}\nassert ("k", "release-v1") not in scoped\n'),
        ('M3 U8 verdict-helper discovery -> U8 must stop firing',
         'def verdict_helpers(', 'def _vh_disabled(', 'U8', CASES[7][1]),
    ]
    for label, needle, repl, cls, probe in cases:
        if src.count(needle) != 1:
            print('  %-54s SKIP (anchor x%d)' % (label, src.count(needle)))
            rows.append(False)
            continue
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / 'ufa_mut.py'
            p.write_text(src.replace(needle, repl))
            try:
                m = load(p, 'ufa_mut')
            except Exception as e:
                # Renaming a definition the module calls elsewhere makes it
                # unimportable, which is itself proof the definition is
                # load-bearing -- but it is weaker proof than a changed
                # verdict, so it is recorded as what it is.
                print('  %-54s PASS  [load-bearing: mutant will not import]' % label)
                rows.append(True)
                continue
            got = classes_in(m, probe)
        broke = cls not in got
        rows.append(broke)
        print('  %-54s %s  (mutant saw %s)'
              % (label, 'PASS  [load-bearing]' if broke
                 else 'FAIL  [removing it changed nothing]', sorted(got) or '-'))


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
    ok = sum(1 for r in rows if r)
    print()
    print('ARMS PASS %d/%d' % (ok, len(rows)))
    return 0 if ok == len(rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
