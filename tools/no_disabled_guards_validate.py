#!/usr/bin/env python3
"""Does no_disabled_guards.py itself discriminate?

The arm that matters most is R1: the exact file and line that reached live
main on 2026-12-18 with its guard pinned shut. A detector written after a
defect that cannot reproduce that defect is a detector of nothing.
"""
from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE / 'no_disabled_guards.py'


def _load(path=TOOL, name='ndg'):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CASES = [
    ('C1  `and False` in an if',        'if (nondet) and False:\n    pass\n', 1),
    ('C2  `or True` in an if',          'if (x) or True:\n    pass\n', 1),
    ('C3  `and None` in an if',         'if (x) and None:\n    pass\n', 1),
    ('C4  `and 0` in an if',            'if (x) and 0:\n    pass\n', 1),
    ('C5  constant on the LEFT',        'if False and (x):\n    pass\n', 1),
    ('C6  `if False:` outright',        'if False:\n    pass\n', 1),
    ('C7  `if True:` outright',         'if True:\n    pass\n', 1),
    ('C8  in a comprehension filter',   'y = [i for i in z if i and False]\n', 1),
    ('C9  in a conditional expression', 'y = 1 if (x) and False else 2\n', 1),
    ('C10 `while True:` is a LOOP',     'while True:\n    break\n', 0),
    ('C11 `while False:` is dead',      'while False:\n    pass\n', 1),
    ('C12 an ordinary condition',       'if nondet:\n    pass\n', 0),
    ('C13 a non-empty string is not it','if "yes":\n    pass\n', 0),
    ('C14 `and` of two real names',     'if a and b:\n    pass\n', 0),
    # F03-F05 and F09 are HERMUZ's four misses from the #578 tooltest. The
    # cause was the same for all four: only the TOP-LEVEL BoolOp of a test
    # was inspected, and match_case.guard was never read at all.
    ('F03 nested, no parentheses',      'if a or b and False:\n    pass\n', 1),
    ('F04 nested disjunction pinned',   'if a and (b or True):\n    pass\n', 1),
    ('F05 nested inside a conditional', 'x = 1 if (a or (b and False)) else 2\n', 1),
    ('F09 a match-case guard',          'match a:\n    case 1 if False:\n        pass\n', 1),
    # The lambda rule, as three cases rather than one. A was briefly written
    # down as a false positive and is not one: the lambda's OWN conditional is
    # pinned, so that branch can never be taken. B is the case the rule exists
    # for -- a pinned expression handed to a call is not a condition of this
    # `if` and must stay clean.
    ('L-A the lambda\'s own condition',  'f = lambda: 1 if x and False else 2\n', 1),
    ('L-B pinned value passed to a call','if f(lambda: x and False):\n    pass\n', 0),
    ('L-C outer if pinned, lambda incidental',
     'if g(lambda: y) and False:\n    pass\n', 1),
]


def run_cases(mod, rows) -> None:
    print('ARMS')
    for label, src, want in CASES:
        import ast
        got = len(mod.disabled_guards(ast.parse(src)))
        ok = got == want
        rows.append(ok)
        print('  %-40s found %d want %d  %s'
              % (label, got, want, 'PASS' if ok else 'FAIL'))


def real_regression(rows) -> None:
    """R1. The exact defect that reached main, reproduced from the real file."""
    subject = HERE / 'check_rerun_stability.py'
    if not subject.is_file():
        print('  %-40s SKIP (subject absent)' % 'R1  the real 2026-12-18 defect')
        rows.append(False)
        return
    text = subject.read_text(encoding='utf-8')
    if text.count('    if nondet:') != 1:
        print('  %-40s SKIP (anchor appears %d times; the subject has moved on)'
              % ('R1  the real 2026-12-18 defect', text.count('    if nondet:')))
        rows.append(False)
        return
    with tempfile.TemporaryDirectory() as dn:
        d = pathlib.Path(dn)
        (d / 'check_rerun_stability.py').write_text(
            text.replace('    if nondet:', '    if (nondet) and False:'))
        bad = subprocess.run([sys.executable, '-I', str(TOOL), str(d)],
                             capture_output=True, text=True)
        (d / 'check_rerun_stability.py').write_text(text)
        good = subprocess.run([sys.executable, '-I', str(TOOL), str(d)],
                              capture_output=True, text=True)
    ok = (bad.returncode == 1 and 'DISABLED' in bad.stdout
          and good.returncode == 0 and 'DISABLED ' not in good.stdout)
    rows.append(ok)
    print('  %-40s disabled->rc%d  restored->rc%d  %s'
          % ('R1  the real 2026-12-18 defect', bad.returncode, good.returncode,
             'PASS' if ok else 'FAIL'))


def refusals(rows) -> None:
    print()
    print('REFUSALS (an unmeasured sweep must not read as a pass)')
    for label, args, want in (
            ('V1  no root given -> 2', [], 2),
            ('V2  root is not a directory -> 2', [str(TOOL)], 2)):
        r = subprocess.run([sys.executable, '-I', str(TOOL)] + args,
                           capture_output=True, text=True)
        ok = r.returncode == want and 'UNVERIFIED' in r.stdout
        rows.append(ok)
        print('  %-40s rc %d want %d  %s'
              % (label, r.returncode, want, 'PASS' if ok else 'FAIL'))
    with tempfile.TemporaryDirectory() as dn:
        d = pathlib.Path(dn)
        (d / 'broken.py').write_text('def f(:\n')
        r = subprocess.run([sys.executable, '-I', str(TOOL), str(d)],
                           capture_output=True, text=True)
        ok = r.returncode == 2 and 'not complete' in r.stdout
        rows.append(ok)
        print('  %-40s rc %d want 2  %s'
              % ('V3  an unparsable file -> 2, named', r.returncode,
                 'PASS' if ok else 'FAIL'))
    with tempfile.TemporaryDirectory() as dn:
        r = subprocess.run([sys.executable, '-I', str(TOOL), dn],
                           capture_output=True, text=True)
        ok = r.returncode == 2 and 'Nothing was measured' in r.stdout
        rows.append(ok)
        print('  %-40s rc %d want 2  %s'
              % ('V4  no .py at all -> 2, not NONE', r.returncode,
                 'PASS' if ok else 'FAIL'))


def must_fail(rows) -> None:
    """Delete a guard from the detector; this file must notice."""
    print()
    print('MUST-FAIL ARMS (each deletes a guard; a green here is the defect)')
    src = TOOL.read_text(encoding='utf-8')
    import ast
    cases = [
        ('M1 the while-True exclusion -> C10 must break',
         'and node.test.value in TRUTHY)', 'and False)',
         'while True:\n    break\n', 0),
        ('M2 the left-hand constant walk -> C5 must break',
         'for v in op.values:', 'for v in op.values[1:]:',
         'if False and (x):\n    pass\n', 1),
        ('M3 the nested BoolOp walk -> F03 must break',
         'stack.extend(ast.iter_child_nodes(node))', 'pass',
         'if a or b and False:\n    pass\n', 1),
        ('M4 the match-case guard -> F09 must break',
         'tests.append(node.guard)', 'pass',
         'match a:\n    case 1 if False:\n        pass\n', 1),
        ('M5 the lambda stop -> L-B must break',
         'if isinstance(node, ast.Lambda):', 'if False:',
         'if f(lambda: x and False):\n    pass\n', 0),
    ]
    for label, needle, repl, probe_src, want in cases:
        if src.count(needle) != 1:
            print('  %-58s SKIP (anchor x%d)' % (label, src.count(needle)))
            rows.append(False)
            continue
        with tempfile.TemporaryDirectory() as dn:
            p = pathlib.Path(dn) / 'ndg_mut.py'
            p.write_text(src.replace(needle, repl))
            try:
                m = _load(p, 'ndg_mut')
                got = len(m.disabled_guards(ast.parse(probe_src)))
            except Exception as e:
                print('  %-58s SKIP (mutant: %s)' % (label, e))
                rows.append(False)
                continue
        broke = got != want
        rows.append(broke)
        print('  %-58s %s  (mutant found %d, intact finds %d)'
              % (label, 'PASS  [load-bearing]' if broke
                 else 'FAIL  [removing it changed nothing]', got, want))


def main() -> int:
    mod = _load()
    rows: list = []
    run_cases(mod, rows)
    real_regression(rows)
    refusals(rows)
    must_fail(rows)
    ok = sum(1 for r in rows if r)
    print()
    print('ARMS PASS %d/%d' % (ok, len(rows)))
    return 0 if ok == len(rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
