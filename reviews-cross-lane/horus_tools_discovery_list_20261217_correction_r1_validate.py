"""Controls for horus_tools_discovery_list_20261217_correction_r1.py: each arm pins exit code AND reason line.
A untouched copy -> 0, 'RESULT PASS'
B my #512 record edited by one byte -> 2, 'UNVERIFIED: subject missing or not at pinned blob'
C one test_*.py module renamed (the 100 become 97) -> 1, 'RESULT FAIL C1'
D tools/attempt_recovery removed, so the pinned R27 file is gone -> 2, the same UNVERIFIED line (no verdict, not a FAIL)
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBE = HERE / 'horus_tools_discovery_list_20261217_correction_r1.py'
REC = 'reviews-cross-lane/HORUS_TOOLS_DISCOVERY_LIST_2026-12-17.md'

def copy(root, tmp):
    shutil.copytree(root / 'tools', tmp / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
    (tmp / 'reviews-cross-lane').mkdir(); shutil.copy(root / REC, tmp / REC)

def arm(name, root, mutate, want_rc, want_line):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); copy(root, t); mutate(t)
        p = subprocess.run([sys.executable, '-I', '-B', str(PROBE), str(t)], capture_output=True, text=True, timeout=1800)
        ok = p.returncode == want_rc and any(l.startswith(want_line) for l in p.stdout.splitlines())
        print(f'arm {name}: rc {p.returncode} (want {want_rc}), line {want_line!r}:', 'OK' if ok else 'FAIL')
        return ok

def main(root):
    root = Path(root).resolve()
    arms = [
        ('A', lambda t: None, 0, 'RESULT PASS'),
        ('B', lambda t: (t / REC).write_bytes((t / REC).read_bytes() + b'\n'), 2, 'UNVERIFIED: subject missing or not at pinned blob'),
        ('C', lambda t: (t / 'tools/continuity_recovery/test_hermuz_r31_text_guard.py').rename(t / 'tools/continuity_recovery/check_r31_text_guard.py'), 1, 'RESULT FAIL C1'),
        ('D', lambda t: shutil.rmtree(t / 'tools/attempt_recovery'), 2, 'UNVERIFIED: subject missing or not at pinned blob'),
    ]
    n = sum(arm(*a[:1], root, *a[1:]) for a in arms)
    print(f'ARMS {n} of {len(arms)}', 'PASS' if n == len(arms) else 'FAIL')
    return 0 if n == len(arms) else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
