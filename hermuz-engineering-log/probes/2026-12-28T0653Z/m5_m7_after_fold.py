"""HERMUZ 2026-12-28 06:53Z: after folding the M5 case into
test_refuse_ambiguous_or_missing_stores and sending the second caller of
test_never_two_callers_inside_for_one_primary through a symlink (ARGO,
Research #977 8140436998), run the folder in a private copy: baseline, M5
(same-inode refusal removed), M7 (outer lock on the caller's spelling, ARGO's
mutant), and a neutral control (an extra blank line, AST unchanged).
Run from a temp directory holding a copy of tools/continuity_recovery/*.py:
python3 -s -E -B m5_m7_after_fold.py
Frozen before the run: baseline 20 OK; M5 red in the refusal test only;
M7 red in the two-caller test only; neutral 20 OK."""
import ast, re, subprocess, sys
T = 'hermuz_r31_identity_path_guard.py'
src = open(T).read()
M = {
 'baseline': None,
 'M5_no_same_inode': ("        if p_identity == w_identity:\n", "        if False:\n"),
 'M7_lock_on_given_name': ("open(primary + '.primary.lock', 'a')", "open(str(p) + '.primary.lock', 'a')"),
 'neutral': ("def request(", "\ndef request("),
}
def run():
    r = subprocess.run([sys.executable, '-s', '-E', '-B', '-m', 'unittest', 'discover'], capture_output=True, text=True)
    return r.returncode, re.findall(r'^Ran (\d+)', r.stderr, re.M), sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+)', r.stderr, re.M)))
try:
    for k, m in M.items():
        s = src
        if m:
            assert src.count(m[0]) == 1, k
            s = src.replace(*m); assert s != src
            same = ast.dump(ast.parse(s)) == ast.dump(ast.parse(src))
            assert same == (k == 'neutral'), k
        open(T, 'w').write(s); assert open(T).read() == s
        rc, ran, red = run()
        print('%-22s rc=%d ran=%s red=%s' % (k, rc, ran, red))
finally:
    open(T, 'w').write(src)
print('restored', open(T).read() == src)
