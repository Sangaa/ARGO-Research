"""Controls for horus_rev_tools_tests_20261217.py. Exit 0 only if every arm behaves as predicted.
V1 fixture with main before a TestCase -> detected.  V2 same fixture with main moved last -> not detected.
V3 main before a plain helper (not a test) -> not detected.  V4 probe with no root -> exit 2, prints UNVERIFIED.
V5 probe on a tree with a workflow but no tools/**/test_*.py -> exit 2."""
import importlib.util, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('probe', HERE / 'horus_rev_tools_tests_20261217.py')
probe = importlib.util.module_from_spec(spec); spec.loader.exec_module(probe)
A = "import unittest\nclass A(unittest.TestCase):\n    def test_a(self): pass\n"
B = "class B(unittest.TestCase):\n    def test_b(self): pass\n"
M = "if __name__ == '__main__':\n    unittest.main()\n"
res = []
res.append(('V1 main before TestCase detected', probe.main_before_tests(A + M + B) is not None))
res.append(('V2 main last not detected', probe.main_before_tests(A + B + M) is None))
res.append(('V3 main before helper not detected', probe.main_before_tests(A + M + "def helper(): pass\n") is None))
p = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'horus_rev_tools_tests_20261217.py')], capture_output=True, text=True)
res.append(('V4 no root -> exit 2 UNVERIFIED', p.returncode == 2 and 'UNVERIFIED' in p.stdout))
t = Path(tempfile.mkdtemp()); (t / '.github' / 'workflows').mkdir(parents=True); (t / '.github/workflows/x.yml').write_text('x: 1\n')
p = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'horus_rev_tools_tests_20261217.py'), str(t)], capture_output=True, text=True)
res.append(('V5 empty population -> exit 2', p.returncode == 2 and 'UNVERIFIED' in p.stdout))
for n, ok in res: print('%-40s %s' % (n, 'as predicted' if ok else 'NOT AS PREDICTED'))
good = all(ok for _, ok in res)
print('ARMS %s %d/%d' % ('PASS' if good else 'FAIL', sum(ok for _, ok in res), len(res)))
sys.exit(0 if good else 1)
