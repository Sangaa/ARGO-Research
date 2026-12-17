"""Controls for horus_tools_discovery_list_20261217.py (HORUS, 2026-12-17).
Each arm builds a root in a temp dir and requires the probe's exit code AND the
reason line, so a crash cannot pass as a caught case.
A  real history: tools/authorization_recovery as it stood before #505
   (git 7f05f2bb^1, #415's main-before-tests) -> 1, R11 file named, direct 6 loader 11.
B  same directory as on the subject commit -> 0.
C  a module whose one test fails -> 1, that module named.
D  tools/ with no test_*.py -> 2.   E  no tools/ -> 2.
Usage: python3 -I -B <this> <repo root>. Exits 0 only if all five arms hold.
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
PROBE = HERE / 'horus_tools_discovery_list_20261217.py'

def probe(root):
    p = subprocess.run([sys.executable, '-I', '-B', str(PROBE), str(root)], capture_output=True, text=True)
    return p.returncode, p.stdout

def export(repo, rev, sub, dst):
    dst.mkdir(parents=True)
    tar = subprocess.run(['git', '-C', str(repo), 'archive', rev, sub], capture_output=True, check=True).stdout
    subprocess.run(['tar', '-x', '-C', str(dst)], input=tar, check=True)

def main(repo):
    repo = Path(repo).resolve(); ok = True
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        export(repo, '7f05f2bbbe33bce41c23625849c0a2c628007dd4^1', 'tools/authorization_recovery', t / 'A')
        export(repo, 'HEAD', 'tools/authorization_recovery', t / 'B')
        (t / 'C/tools').mkdir(parents=True)
        (t / 'C/tools/test_x.py').write_text("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertEqual(1, 2)\nif __name__ == '__main__': unittest.main()\n")
        (t / 'D/tools').mkdir(parents=True); (t / 'D/tools/x.py').write_text('')
        (t / 'E').mkdir()
        arms = [('A pre-#505 R11 file', 'A', 1, 'test_hermuz_r11_storage_guard.py direct rc 0 ran 6 | loader rc 0 ran 11 | MISMATCH'),
                ('B same directory at HEAD', 'B', 0, 'RESULT PASS'),
                ('C failing test', 'C', 1, 'RESULT FAIL tools/test_x.py tools'),
                ('D no candidates', 'D', 2, 'UNVERIFIED: no tools/**/test_*.py'),
                ('E no tools/', 'E', 2, 'UNVERIFIED: no tools/ under')]
        for name, d, want, needle in arms:
            rc, out = probe(t / d)
            good = rc == want and needle in out
            ok &= good
            print(name, 'rc', rc, 'expected', want, 'PASS' if good else 'FAIL')
    print('ARMS', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
