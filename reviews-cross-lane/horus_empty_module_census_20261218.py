"""HORUS: census -- which test_*.py modules in this repository give unittest nothing to run, 2026-12-18.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. SESSION-DERIVED / AWAITS REVIEW.
Follows ARGO's finding on R6 (#530, 7829322791): a module unittest collects nothing from leaves
a lower-bound pin green. R7 closes that inside tools/. This census asks where else the same
shape sits, and whether whatever runs that directory would notice.

FROZEN BEFORE RUNNING.
Q: for every test_*.py under the root (excluding .git), how many test cases does
   unittest.TestLoader().loadTestsFromModule load (U)? For each module with U == 0, report:
   P = top-level `def test_*` functions plus top-level `class Test*` with no base (AST, not
   text), MAIN = an `if __name__ == '__main__'` block (AST), and RUNNER = how CI reaches the
   directory, read from .github/workflows/tests.yml text:
     tests/                -> 'python3 <module>' (the exit of the file decides; the probe gate
                              check_probes_can_fail.py governs that population, not unittest)
     the four R6/R7 dirs   -> 'unittest discover via the discovery guard'
     a dir named in tests.yml text -> 'named in tests.yml' (BOUNDED_PROXY: a name is not a run)
     otherwise             -> 'NOT REACHED BY tests.yml'
Kill test / control: the census first runs on a throwaway copy containing one planted
   pytest-style module; if that module is not reported with U 0 and P 1, exit 2 (no verdict).
Exit 0: census printed (whatever it finds; this is a measurement, not a gate). 2: control
   failed, no root, or 0 modules scanned (correction 2026-12-18, THOTH #553). Output sorted, untimed, independent of the machine; re-derives with cmp.
Evidence class: U, P, MAIN are MEASURED on the given tree; RUNNER is BOUNDED_PROXY.
Limit: importing a module runs its top level; a module that fails to import is reported as
   U ERR. Python 3 as invoked.
"""
import ast, json, shutil, subprocess, sys, tempfile
from pathlib import Path

GUARD_DIRS = {'tools', 'tools/authorization_recovery', 'tools/cognitive_runtime_pilot', 'tools/continuity_recovery'}
LOAD = r'''
import sys, unittest
sys.path.insert(0, sys.argv[1])
m = __import__(sys.argv[2])
print(unittest.TestLoader().loadTestsFromModule(m).countTestCases())
'''

def shape(path):
    try:
        tree = ast.parse(path.read_text(encoding='utf-8'))
    except (SyntaxError, UnicodeDecodeError):
        return 'ERR', 'ERR'
    p, main = 0, False
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test'):
            p += 1
        elif isinstance(n, ast.ClassDef) and n.name.startswith('Test') and not n.bases:
            p += 1
        elif isinstance(n, ast.If):
            t = n.test
            if (isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and t.left.id == '__name__'
                    and any(isinstance(c, ast.Constant) and c.value == '__main__' for c in t.comparators)):
                main = True
    return p, main

def count(root, f):
    try:
        r = subprocess.run([sys.executable, '-B', '-c', LOAD, str(f.parent), f.stem], cwd=f.parent,
                           capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return 'ERR'
    out = r.stdout.strip().splitlines()
    return int(out[-1]) if r.returncode == 0 and out and out[-1].isdigit() else 'ERR'

def runner(rel_dir, wf):
    if rel_dir == 'tests':
        return "python3 <module> (exit decides; probe gate's population)"
    if rel_dir in GUARD_DIRS:
        return 'unittest discover via the discovery guard'
    if rel_dir + '/' in wf or rel_dir + ' ' in wf:
        return 'named in tests.yml (BOUNDED_PROXY)'
    return 'NOT REACHED BY tests.yml'

def census(root):
    wfp = root / '.github/workflows/tests.yml'
    wf = wfp.read_text() if wfp.is_file() else ''
    rows = []
    for f in sorted(root.rglob('test_*.py')):
        if '.git' in f.relative_to(root).parts:
            continue
        rel = f.relative_to(root).as_posix()
        u = count(root, f)
        p, main = shape(f)
        rows.append((rel, u, p, main, runner(f.parent.relative_to(root).as_posix(), wf)))
    return rows

def main(root):
    root = Path(root).resolve()
    if not root.is_dir():
        print('UNVERIFIED: no root'); return 2
    t = Path(tempfile.mkdtemp())
    try:
        (t / 'lane').mkdir()
        (t / 'lane/test_planted.py').write_text('def test_never_runs():\n    assert False\n')
        (t / 'lane/test_real.py').write_text('import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n')
        c = {r[0]: r for r in census(t)}
        ok = (c.get('lane/test_planted.py', (0, None, None))[1:3] == (0, 1)
              and c.get('lane/test_real.py', (0, None))[1] == 1)
    finally:
        shutil.rmtree(t)
    print('CONTROL', 'PASS (planted pytest-style module: U 0, P 1; real module: U 1)' if ok else 'FAIL')
    if not ok:
        return 2
    rows = census(root)
    if not rows:
        # THOTH #553 (7831728002): a census that read nothing is not a census.
        print(f'UNVERIFIED: 0 modules scanned under {root.name}/ (no verdict)'); return 2
    zero = [r for r in rows if r[1] == 0 or r[1] == 'ERR']
    print(f'modules scanned: {len(rows)}; unittest loads 0 (or ERR) from: {len(zero)}')
    for rel, u, p, main, run in zero:
        print(f'U {u} P {p} MAIN {"yes" if main else "no"} | {rel} | {run}')
    by = {}
    for r in zero:
        by[r[4]] = by.get(r[4], 0) + 1
    print('by runner:', json.dumps(by, sort_keys=True))
    return 0

if __name__ == '__main__':
    # Correction 2026-12-18 (THOTH #553): the default root is this file's repository, not
    # the working directory; an explicit argument still wins (CLAUDE card, Library #135).
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]))
