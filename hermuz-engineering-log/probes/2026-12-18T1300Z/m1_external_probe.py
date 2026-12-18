"""E7 external probe (HERMUZ): reproduce ARGO's M1 on a copy of tools/engine_link1,
then run the validator FROM the mutated copy. Expect: main (unmutated) copy ->
DISCRIMINATING rc 0; M1 copy -> NOT_DISCRIMINATING rc 1 with main-uses-kernel-refusal
in the failing list and no traceback.
Run: python3 -I -B m1_external_probe.py RESEARCH LIBRARY"""
import ast, pathlib, shutil, subprocess, sys, tempfile
R, L = map(lambda x: pathlib.Path(x).resolve(), sys.argv[1:3])
def run(mutate):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / 'engine_link1'
        shutil.copytree(R / 'tools/engine_link1', d)
        if mutate:
            p = d / 'run_engine.py'; src = p.read_text()
            fn = [f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef) and f.name == 'main'][0]
            hit = [n for n in ast.walk(fn) if isinstance(n, ast.If) and ast.unparse(n.test) == "'tamper' in kw"]
            assert len(hit) == 1
            ls = src.splitlines(keepends=True)
            new = ''.join(ls[:hit[0].lineno - 1] + ls[hit[0].end_lineno:])
            assert new != src and "kernel_refused') is True" not in new
            p.write_text(new + '# M1 MUTANT MARKER\n')
            assert 'M1 MUTANT MARKER' in p.read_text()
        r = subprocess.run([sys.executable, '-I', '-B', str(d / 'run_engine_validate.py'),
                            '--research', str(R), '--library', str(L)], capture_output=True, text=True, cwd=t)
        return r.returncode, r.stdout.strip().splitlines()[-1], 'Traceback' in r.stderr
a = run(False); b = run(True)
print('UNMUTATED:', a); print('M1:', b)
ok = a[0] == 0 and a[1] == 'RESULT=DISCRIMINATING' and b[0] == 1 and 'main-uses-kernel-refusal' in b[1] and not b[2]
print('PROBE', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
