"""HORUS: correction R1 to my merged #512 record (MAAT post-hoc review 7813660876), 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. Not a CI change.

FROZEN BEFORE RUNNING. The #512 record said two things MAAT says are too wide:
  S1 "these four commands run all 14 modules and all 100 tests [under tools/]"
  S2 "exits 5 if it finds no test, so a rename cannot make it pass silently"
Claims this probe tests, each must reproduce or the correction is wrong (exit 1):
  C1 population: per directory, tests defined in `hermuz_r*.py` files exist, are a
     second population beside `test_*.py`, and share no defining module with it.
  C2 (mine, found while re-deriving MAAT's 'all passing'): run in the SAME form as
     the #512 list (from repo root, -s D -t D), the attempt_recovery embedded suite
     is NOT green: hermuz_r27's crash tests spawn `python -c "import hermuz_r27"`,
     which resolves only from that directory. From the directory itself it is green.
  C3 S2 holds per directory, not per module: in a fixture directory with two test
     modules, renaming one gives rc 0 with Ran 1 (silent drop); renaming both gives 5.
  C4 control: a pinned expected count per command catches C3's silent drop and
     passes the untouched fixture (so the remedy can both fail and pass).
Exit 0: C1-C4 all reproduce. Exit 1: any does not (named). Exit 2: subject missing
or not at the pinned blobs (no verdict). Output sorted, untimed: re-derives with cmp.
No -I on subprocess runs: -I implies -E, which would drop the PYTHONPATH R14 needs.
"""
import os, re, subprocess, sys, tempfile
from pathlib import Path

PIN = {  # subject identity: my record as merged in #512, and the R27 file C2 is about
    'reviews-cross-lane/HORUS_TOOLS_DISCOVERY_LIST_2026-12-17.md': 'ffce2e601e31412f41164d8bc5afb5d1b449cc60',
    'tools/attempt_recovery/hermuz_r27.py': 'c965abc7b77d6ec79101d18c83a7221d5a17efd2',
}
DIRS = ['tools', 'tools/attempt_recovery', 'tools/authorization_recovery',
        'tools/cognitive_runtime_pilot', 'tools/continuity_recovery', 'tools/receiver_recovery']
LINE = re.compile(r'^(\w+) \(([\w.]+)\)(?: \.\.\. |\n)', re.M)

def blob(p):
    return subprocess.run(['git', 'hash-object', str(p)], capture_output=True, text=True).stdout.strip()

def discover(root, d, pat, cwd=None):
    env = {k: v for k, v in os.environ.items() if k != 'PYTHONPATH'}
    env['PYTHONPATH'] = str(root / 'tools/authorization_recovery')  # R14 imports R10 (README)
    s = '.' if cwd else d
    p = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-v', '-s', s, '-t', s, '-p', pat],
                       cwd=cwd or root, env=env, capture_output=True, text=True, timeout=900)
    mods = {}
    for _name, tid in LINE.findall(p.stderr):
        m = tid.rsplit('.', 2)[0]
        mods[m] = mods.get(m, 0) + 1
    ran = re.findall(r'^Ran (\d+) tests?', p.stderr, re.M)
    fails = sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+) \(([\w.]+)\)', p.stderr, re.M)))
    return p.returncode, int(ran[-1]) if ran else None, mods, fails

def fixture(tmp, names):
    for i, n in enumerate(names):
        (tmp / n).write_text(f'import unittest\nclass T{i}(unittest.TestCase):\n    def test_x(self): self.assertTrue(True)\n')

def main(root):
    root = Path(root).resolve()
    for rel, want in PIN.items():
        if not (root / rel).is_file() or blob(root / rel) != want:
            print('UNVERIFIED: subject missing or not at pinned blob:', rel); return 2
    bad = []
    # C1 + C2
    t_mods, h_mods, tot_t, tot_h = set(), set(), 0, 0
    for d in DIRS:
        rt, nt, mt, _ = discover(root, d, 'test_*.py')
        rh, nh, mh, fh = discover(root, d, 'hermuz_r*.py') if d != 'tools' else (5, 0, {}, [])
        t_mods |= {(d, m) for m in mt}; h_mods |= {(d, m) for m in mh}
        tot_t += nt or 0; tot_h += nh or 0
        print(f'dir {d}: test_*.py rc {rt} ran {nt or 0} | hermuz_r*.py from root rc {rh} ran {nh or 0} failures {len(fh)}',
              ' '.join(f'{a}({b})' for a, b in fh))
        if d == 'tools/attempt_recovery':
            rc2, n2, _, f2 = discover(root, d, 'hermuz_r*.py', cwd=root / d)
            print(f'  same suite from inside {d}: rc {rc2} ran {n2} failures {len(f2)}')
            c2 = rh != 0 and fh and all(b.startswith('hermuz_r27.') for _, b in fh) and rc2 == 0 and n2 == nh
            print('C2 cwd-dependent R27 failures in the #512 list form:', 'REPRODUCED' if c2 else 'NOT REPRODUCED')
            if not c2: bad.append('C2')
    overlap = {m for _, m in t_mods} & {m for _, m in h_mods}
    no_line = sorted(d for d in DIRS if not any(x == d for x, _ in t_mods) and any(x == d for x, _ in h_mods))
    print(f'populations: test_*.py {tot_t} tests in {len(t_mods)} modules; hermuz_r*.py {tot_h} test executions in {len(h_mods)} modules; '
          f'shared defining modules {len(overlap)}; directories with only the second population: {" ".join(no_line)}')
    c1 = tot_h > 0 and not overlap and tot_t == 100
    print('C1 second population beside the 100:', 'REPRODUCED' if c1 else 'NOT REPRODUCED')
    if not c1: bad.append('C1')
    # C3 + C4 in a throwaway fixture
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); fixture(tmp, ['test_a.py', 'test_b.py'])
        r0, n0, _, _ = discover(tmp, '.', 'test_*.py', cwd=tmp)
        (tmp / 'test_b.py').rename(tmp / 'check_b.py')
        r1, n1, _, _ = discover(tmp, '.', 'test_*.py', cwd=tmp)
        (tmp / 'test_a.py').rename(tmp / 'check_a.py')
        r2, n2, _, _ = discover(tmp, '.', 'test_*.py', cwd=tmp)
    print(f'fixture: two modules rc {r0} ran {n0} | one renamed rc {r1} ran {n1} | both renamed rc {r2} ran {n2 or 0}')
    c3 = (r0, n0) == (0, 2) and (r1, n1) == (0, 1) and r2 == 5
    print('C3 one rename passes silently, only a whole-directory rename exits 5:', 'REPRODUCED' if c3 else 'NOT REPRODUCED')
    if not c3: bad.append('C3')
    pin = lambda rc, n: rc == 0 and n == 2  # the remedy: pin the expected count per command
    c4 = pin(r0, n0) and not pin(r1, n1) and not pin(r2, n2)
    print('C4 control, pinned count passes untouched and fails both renames:', 'REPRODUCED' if c4 else 'NOT REPRODUCED')
    if not c4: bad.append('C4')
    print('RESULT', 'PASS' if not bad else 'FAIL ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
