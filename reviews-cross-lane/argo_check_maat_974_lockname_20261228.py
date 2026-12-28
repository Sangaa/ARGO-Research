"""ARGO post-hoc check of Research #974 (MAAT, card lock-name-is-not-storage-object-identity-20261216).
Usage, from tools/continuity_recovery at Research 2be4ba42 (#419): python3 -I -B <this file>
1. For MAAT's M1..M3 it names the tests that go red, so a red for the wrong reason is visible.
2. Three mutants that are not MAAT's: M6 hard links allowed, M7 outer lock on the caller's spelling,
   M8 lock taken shared instead of exclusive.
3. A fresh arm, not in the suite: while the canonical primary's lock is held, is a caller that
   comes in by another name (symlink, hard link) still kept out? WAITS = kept out, INVALID_STORE =
   refused, anything else = got in.
Frozen before the run: original: symlink WAITS, hardlink INVALID_STORE. M1, M7: symlink gets in.
M6: hardlink gets in. M7, M8 red in the suite; M6 not predicted for the suite.
4. Added after the first run, when M7 stayed green in the suite. Is M7 harmless (a doubled guard) or
   untested? The suite's own two-witness test is run again with one change: the second caller names
   the primary through a symlink. Predicted: original green, M7 red. The test count does not change.
Every mutant is an exact-text replacement that must occur once and parse; it runs on a copy."""
import ast, re, shutil, subprocess, sys, tempfile
from pathlib import Path
T = 'hermuz_r31_identity_path_guard.py'
here = Path.cwd(); src = (here / T).read_text()
LOCK = "open(primary + '.primary.lock', 'a')"
M = {
 'original': None,
 'M1_no_realpath': ("resolved = os.path.realpath(path, strict=True)", "resolved = os.path.abspath(path)"),
 'M2_lock_on_witness': (LOCK, "open(witness + '.primary.lock', 'a')"),
 'M3_no_outer_flock': ("fcntl.flock(lock, fcntl.LOCK_EX)", "pass"),
 'M6_hardlink_allowed': (" or info.st_nlink != 1", ""),
 'M7_lock_on_given_name': (LOCK, "open(str(p) + '.primary.lock', 'a')"),
 'M8_shared_lock': ("fcntl.LOCK_EX", "fcntl.LOCK_SH"),
}
ARM = r'''
import sys, os, fcntl, tempfile, subprocess
from pathlib import Path
sys.path.insert(0, os.getcwd())
from hermuz_r31_identity import setup
d = Path(tempfile.mkdtemp())
def go(kind):
    b = d / kind; b.mkdir(); p, w = b / 'p', b / 'w'; setup(str(p), str(w)); q = b / 'other-name'
    q.symlink_to(p) if kind == 'symlink' else os.link(p, q)
    code = "import sys,os; sys.path.insert(0,os.getcwd()); import hermuz_r31_identity_path_guard as m; print(m.request(%r,%r,'r','x'))" % (str(q), str(w))
    with open(str(p.resolve()) + '.primary.lock', 'a') as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        try: r = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, timeout=3)
        except subprocess.TimeoutExpired: return 'WAITS'
        return r.stdout.strip() or 'CRASH ' + r.stderr.strip()[-80:]
print('symlink=%s hardlink=%s' % (go('symlink'), go('hardlink')))
'''
TEST = 'test_hermuz_r31_identity_path_guard.py'
A = '''        def worker(w):
            barrier.wait(timeout=5)
            return m.request(self.p, w, 'same', 'payload')
'''
B = '''        other = self.root / 'other-name'; other.symlink_to(self.p)
        def worker(w):
            barrier.wait(timeout=5)
            return m.request(other if w == self.w2 else self.p, w, 'same', 'payload')
'''
tsrc = (here / TEST).read_text(); assert tsrc.count(A) == 1; tnew = tsrc.replace(A, B); ast.parse(tnew)
def suite(w):
    r = subprocess.run([sys.executable, '-B', TEST], cwd=w, capture_output=True, text=True)
    return r.returncode, re.findall(r'^Ran (\d+)', r.stderr, re.M), sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+)', r.stderr, re.M)))
for k, m in M.items():
    with tempfile.TemporaryDirectory() as t:
        w = Path(t) / 'cr'; shutil.copytree(here, w); s = src
        if m:
            assert src.count(m[0]) == 1, k
            s = src.replace(*m); assert s != src; ast.parse(s)
        (w / T).write_text(s)
        rc, ran, red = suite(w)
        a = subprocess.run([sys.executable, '-B', '-c', ARM], cwd=w, capture_output=True, text=True)
        (w / TEST).write_text(tnew); rc2, ran2, red2 = suite(w)
        print('%-22s suite rc=%d ran=%s red=%s | arm %s | changed test rc=%d ran=%s red=%s' % (
            k, rc, ran, red, a.stdout.strip() or a.stderr[-200:], rc2, ran2, red2))
