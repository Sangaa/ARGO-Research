"""HORUS review probe: test modules under tools/ that CI never runs, and one that
silently drops tests when run directly.

Usage: python3 -I -B horus_rev_tools_tests_20261217.py <ARGO-Research root>
Exit 0 = measured, no main-before-tests module; 1 = at least one found;
2 = UNVERIFIED (no root, no workflow read, or no candidate found).

Part 1 (census): every tools/**/test_*.py; is it named in a workflow run step?
Run each by the unittest loader and directly as a script; print both counts.
Part 2 (structure): any module whose top-level `if __name__ == '__main__':`
block precedes a later TestCase class or test_* function (direct run never
reaches what follows). Same check as main_before_tests() below, also applied
by the validate file to fixtures.
"""
import ast, re, subprocess, sys
from pathlib import Path

def is_main_guard(n):
    t = getattr(n, 'test', None)
    return (isinstance(n, ast.If) and isinstance(t, ast.Compare) and isinstance(t.left, ast.Name)
            and t.left.id == '__name__' and len(t.comparators) == 1
            and isinstance(t.comparators[0], ast.Constant) and t.comparators[0].value == '__main__')

def main_before_tests(src):
    body = ast.parse(src).body
    for i, n in enumerate(body):
        if is_main_guard(n):
            later = [m.name for m in body[i + 1:]
                     if (isinstance(m, ast.ClassDef) and any(getattr(b, 'attr', getattr(b, 'id', '')).endswith('TestCase') for b in m.bases))
                     or (isinstance(m, ast.FunctionDef) and m.name.startswith('test'))]
            if later:
                return n.lineno, later
    return None

def count(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300)
    m = re.findall(r'^Ran (\d+) tests?', p.stderr + p.stdout, re.M)
    return (int(m[-1]) if m else None), p.returncode

def main(argv):
    if len(argv) != 2:
        print('UNVERIFIED: no root named'); return 2
    root = Path(argv[1]).resolve()
    wfs = sorted((root / '.github' / 'workflows').glob('*.yml'))
    if not wfs:
        print('UNVERIFIED: no workflow file read'); return 2
    wf = '\n'.join(w.read_text() for w in wfs)
    cands = sorted(root.glob('tools/**/test_*.py'))
    if not cands:
        print('UNVERIFIED: no tools/**/test_*.py found'); return 2
    found = 0
    total = 0
    print('%-62s %-8s %-6s %-6s %s' % ('module', 'in CI', 'loader', 'direct', 'structure'))
    for c in cands:
        rel = c.relative_to(root).as_posix()
        loader, lrc = count([sys.executable, '-B', '-c',
            'import sys,unittest;sys.path.insert(0,".");sys.exit(not unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName("%s")).wasSuccessful())' % c.stem], c.parent)
        direct, drc = count([sys.executable, '-B', c.name], c.parent)
        mb = main_before_tests(c.read_text())
        found += bool(mb)
        total += loader or 0
        s = 'main@%d before %s' % (mb[0], ','.join(mb[1])) if mb else 'ok'
        print('%-62s %-8s %-6s %-6s %s' % (rel, 'yes' if (rel in wf or c.name in wf) else 'NO', '%s%s' % (loader, '' if lrc == 0 else '!'), '%s%s' % (direct, '' if drc == 0 else '!'), s))
    print('modules %d, tests by loader %d, named in a workflow step %d, main-before-tests %d'
          % (len(cands), total, sum((c.relative_to(root).as_posix() in wf or c.name in wf) for c in cands), found))
    return 1 if found else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
