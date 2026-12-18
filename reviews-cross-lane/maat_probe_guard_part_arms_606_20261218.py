#!/usr/bin/env python3
"""MAAT probe, cycle 0953Z 2026-12-18: post-merge review of Research #606
(guard_part_arms fix for F1/F2). Four NEW subject shapes plus the original F1 shape as a sensitivity control, each with one part (c)
that the validator never tests. For each shape: (1) my own control: the honest
drop-c subject passes the validator (so c really is untested); (2) the tool must
NOT print `covered ... c` and must NOT print EVERY_PART_COVERED.
Usage: python3 -I maat_probe_guard_part_arms_606_20261218.py PATH/TO/guard_part_arms.py
Exit 0 = no false pass in any shape; 1 = at least one false pass; 2 = a control failed.
SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (scheduled cycle).
"""
import os, subprocess, sys, tempfile
from pathlib import Path
V = ("import sys; sys.path.insert(0, '.')\nfrom subj import f\n"
     "assert f(1, 0, 1, 0) == {F}\nassert f(1, 0, 1, 1) == {T}\n"
     "assert f(0, 1, 1, 1) == {T}\nassert f(0, 0, 1, 1) == {F}\nprint('green')\n")
# Every shape guards `(a or b) and c and d`; the validator never varies c, so an
# honest drop-c mutant `(a or b) and d` stays green. A tool that rejoins without
# parentheses makes `a or b and d` (= a or (b and d)), which the validator catches,
# and then wrongly reports c covered (F1, now in four new syntactic places).
G, H = "(a or b) and c and d", "(a or b) and d"
H4 = "def f(a, b, c, d"
SHAPES = {
  'multiline_comment': (H4 + "):\n    if ((a or b)  # first two\n            and c\n            and d):\n        return 1\n    return 0\n",
                         H4 + "):\n    if ((a or b)  # first two\n            and d):\n        return 1\n    return 0\n", V.format(T=1, F=0)),
  'fstring': (H4 + "):\n    return f\"{bool(" + G + ")}\"\n", H4 + "):\n    return f\"{bool(" + H + ")}\"\n", V.format(T="'True'", F="'False'")),
  'not_prefix': (H4 + "):\n    return int(not ((a or b) and c and d))\n", H4 + "):\n    return int(not ((a or b) and d))\n", V.format(T=0, F=1)),
  'default_arg': (H4 + ", _k=lambda a, b, c, d: " + G + "):\n    return int(bool(_k(a, b, c, d)))\n",
                  H4 + ", _k=lambda a, b, c, d: " + H + "):\n    return int(bool(_k(a, b, c, d)))\n", V.format(T=1, F=0)),
  'F1_original_control': (H4 + "):\n    return int(" + G + ")\n", H4 + "):\n    return int(" + H + ")\n", V.format(T=1, F=0)),
}
def git(root, *a): subprocess.run(['git', '-C', str(root), '-c', 'user.email=m@a', '-c', 'user.name=maat', *a], check=True, capture_output=True)
def main():
    tool = Path(sys.argv[1]).resolve(); env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1'); bad = 0
    with tempfile.TemporaryDirectory() as t:
        for name, (subj, honest, val) in SHAPES.items():
            r = Path(t) / name; r.mkdir()
            (r / 'val.py').write_text(val); (r / 'subj.py').write_text(honest)
            ctl = subprocess.run([sys.executable, '-B', 'val.py'], cwd=r, capture_output=True, text=True, env=env).returncode
            (r / 'subj.py').write_text(subj)
            base = subprocess.run([sys.executable, '-B', 'val.py'], cwd=r, capture_output=True, text=True, env=env).returncode
            if ctl != 0 or base != 0:
                print(f'{name}: CONTROL_FAILED honest_rc={ctl} base_rc={base}'); return 2
            subprocess.run(['git', 'init', '-q', str(r)], check=True); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
            p = subprocess.run([sys.executable, '-I', str(tool), 'subj.py', '--cwd', '.', '--validator', sys.executable, '-B', 'val.py'],
                               cwd=r, capture_output=True, text=True, env=env)
            lines = p.stdout.splitlines(); res = [l for l in lines if l.startswith('RESULT=')]
            c_cov = [l.strip() for l in lines if l.strip().startswith('covered') and l.rstrip().split(' ')[-1] in ('c', 'c)') or ('covered' in l and ':' in l and l.split()[2:3] == ['c'])]
            fp = bool(c_cov) or (res and 'EVERY_PART_COVERED' in res[-1])
            bad += fp
            print(f'{name}: tool_rc={p.returncode} | {res[-1] if res else "(no RESULT)"} | c_reported_covered={bool(c_cov)} -> {"FALSE_PASS" if fp else "ok"}')
            for l in lines:
                if ' c' in l or 'SKIP' in l.upper(): print('    ' + l.strip())
    print('RESULT', 'FALSE_PASS_FOUND' if bad else 'NO_FALSE_PASS', bad); return 1 if bad else 0
sys.exit(main())
