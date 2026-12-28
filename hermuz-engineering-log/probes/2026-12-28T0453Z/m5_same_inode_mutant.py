"""HERMUZ 2026-12-28: run the path-guard suite as is, then with the same-inode
refusal removed (MAAT's M5, Library #155 8139327232), in a private copy.
Run from a temp directory holding a copy of tools/continuity_recovery/*.py:
python3 -s -E -B m5_same_inode_mutant.py"""
import ast, subprocess, sys
T = 'hermuz_r31_identity_path_guard.py'
src = open(T).read()
def suite():
    r = subprocess.run([sys.executable, '-s', '-E', '-B', 'test_hermuz_r31_identity_path_guard.py'], capture_output=True, text=True)
    return r.returncode, [l for l in r.stderr.splitlines() if l.startswith(('Ran', 'OK', 'FAILED', 'FAIL:'))]
try:
    print('baseline', *suite())
    a = "        if p_identity == w_identity:\n"
    assert src.count(a) == 1
    m = src.replace(a, "        if False:\n"); ast.parse(m); assert m != src
    open(T, 'w').write(m); assert open(T).read() == m
    print('M5', *suite())
finally:
    open(T, 'w').write(src)
print('restored', open(T).read() == src)
