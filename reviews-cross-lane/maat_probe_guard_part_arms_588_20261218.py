#!/usr/bin/env python3
"""MAAT probe, 2026-12-18 cycle 0753Z: two false EVERY_PART_COVERED inputs for
CLAUDE's tools/guard_part_arms.py (Research PR #588, head bae5979a).

SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (scheduled cycle),
SESSION_ID=MAAT-cycle-20261218-0753 (self-claimed).

Usage: python3 -I maat_probe_guard_part_arms_588_20261218.py PATH/TO/guard_part_arms.py
Builds two throwaway git repos in a temp dir and runs the tool on each.

F1 precedence: subject `return (a or b) and c and d`. The validator never tests c
   (an honest drop-c mutant `(a or b) and d` stays green; arm F1_HONEST shows it).
   The tool's drop-c mutant is `a or b and d` (kept operands joined without
   parentheses = a or (b and d)), which the validator catches, so c is reported
   covered.
F2 skipped-but-pass: two identical `return a and b` guards are skipped as not
   rewritable in place; the remaining guard is covered; result line says
   EVERY_PART_COVERED with exit 0 while 4 of 6 parts were never measured.

Exit 0 = both defects reproduced (tool says EVERY_PART_COVERED / exit 0 on both);
1 = at least one did not reproduce (the defect is fixed or the probe is wrong);
2 = could not run.
"""
import os, subprocess, sys, tempfile
from pathlib import Path

F1_SUBJ = "def f(a, b, c, d):\n    return (a or b) and c and d\n"
F1_HONEST = "def f(a, b, c, d):\n    return (a or b) and d\n"
F1_VAL = ("import sys; sys.path.insert(0, '.')\nfrom subj import f\n"
          "assert f(1, 0, 1, 0) == 0\nassert f(1, 0, 1, 1) == 1\n"
          "assert f(0, 1, 1, 1) == 1\nassert f(0, 0, 1, 1) == 0\nprint('green')\n")
F2_SUBJ = ("def g(a, b):\n    return a and b\ndef h(a, b):\n    return a and b\n"
           "def k(x, y):\n    return x or y\n")
F2_VAL = ("import sys; sys.path.insert(0, '.')\nfrom subj import k\n"
          "assert k(1, 0) == 1 and k(0, 1) == 1\nprint('green')\n")


def repo(root, subj, val):
    root.mkdir()
    (root / 'subj.py').write_text(subj)
    (root / 'val.py').write_text(val)
    g = ['git', '-C', str(root), '-c', 'user.email=m@a', '-c', 'user.name=maat']
    subprocess.run(['git', 'init', '-q', str(root)], check=True)
    subprocess.run(g + ['add', '-A'], check=True)
    subprocess.run(g + ['commit', '-qm', 'fixture'], check=True)


def run_tool(tool, root):
    p = subprocess.run([sys.executable, '-I', str(tool), 'subj.py', '--cwd', '.',
                        '--validator', sys.executable, '-B', 'val.py'],
                       cwd=root, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
    res = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
    return p.returncode, (res[-1] if res else '(no RESULT line)'), p.stdout


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        print('UNVERIFIED: give the path of guard_part_arms.py'); return 2
    tool = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        repo(td / 'f1', F1_SUBJ, F1_VAL)
        repo(td / 'f2', F2_SUBJ, F2_VAL)
        h = td / 'honest'; h.mkdir()
        (h / 'subj.py').write_text(F1_HONEST); (h / 'val.py').write_text(F1_VAL)
        hrc = subprocess.run([sys.executable, '-B', 'val.py'], cwd=h,
                             capture_output=True).returncode
        print('F1_HONEST drop-c mutant under the validator: rc %d (0 = c is untested)' % hrc)
        if hrc != 0:
            print('UNVERIFIED: the fixture does not do what it claims'); return 2
        out = []
        for name in ('f1', 'f2'):
            rc, res, full = run_tool(tool, td / name)
            print('%s tool rc %d | %s' % (name.upper(), rc, res))
            for l in full.splitlines():
                if l.startswith(('covered', 'UNCOVERED', 'SKIPPED')):
                    print('    ' + l)
            out.append(rc == 0 and 'EVERY_PART_COVERED' in res)
    ok = all(out)
    print('RESULT %s' % ('BOTH_FALSE_PASSES_REPRODUCED' if ok else 'NOT_ALL_REPRODUCED %r' % out))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
