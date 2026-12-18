"""SEMER mutation control v2 for the runtime pilot clock guard: each mutant removes ONE part, located by
the enclosing function (not by occurrence order, which shifted when #608 added a call). The shipped suites
must go red for each. Usage: python3 -I -B semer_mutate_567_v2.py <pilot_dir>"""
import ast, os, shutil, subprocess, sys, tempfile
src = os.path.abspath(sys.argv[1]); R = 'runtime.py'
code = open(os.path.join(src, R)).read()
tree = ast.parse(code)
def call_line(func):
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name == func:
            for c in ast.walk(n):
                if isinstance(c, ast.Call) and getattr(c.func, 'id', None) == 'finite_clock':
                    return c.lineno
    return None
def drop_call_in(func):
    ln = call_line(func)
    if ln is None:
        return None
    lines = code.split('\n'); assert 'finite_clock(now)' in lines[ln-1]
    lines[ln-1] = lines[ln-1].replace('finite_clock(now)', 'pass'); return '\n'.join(lines)
mutants = {f'M_{f}': (lambda f=f: drop_call_in(f)) for f in ('claim', '_effect_claim', 'complete', 'release_unprepared')}
mutants['M_ttl'] = lambda: code.replace("or not math.isfinite(ttl) or ttl<=0", "and False", 1)
mutants['M_null_sweep'] = lambda: code.replace("(deadline IS NULL OR deadline<=?)", "deadline<=?", 1)
bad = 0
for name, f in mutants.items():
    m = f()
    if m is None:
        print(f'{name:22s} -> N/A (no such call in this version)'); continue
    if m == code:
        print(f'{name:22s} -> INERT'); bad += 1; continue
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(src, d, dirs_exist_ok=True); open(os.path.join(d, R), 'w').write(m)
        p = subprocess.run([sys.executable, '-I', '-B', '-m', 'unittest', 'discover', '-s', d, '-p', 'test_*.py'], capture_output=True, text=True, cwd=d)
        k = p.returncode != 0; bad += not k
        print(f'{name:22s} -> {"KILLED" if k else "SURVIVED"}  ({(p.stderr.strip().splitlines() or ["?"])[-1]})')
print('RESULT', 'ALL_KILLED' if not bad else f'{bad} NOT KILLED'); sys.exit(1 if bad else 0)
