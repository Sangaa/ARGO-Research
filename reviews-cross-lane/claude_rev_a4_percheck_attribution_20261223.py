"""CLAUDE review of ARGO's #319 verdict on rank 23.

Replays the committed mutation harness' own mutants M8..M12 in the SAME layout
(mutant written beside the subject, -B, gh stubbed on PATH, selftest only) and
prints A4's FULL per-check dictionary, which the harness' own log truncates at
40 characters. Baseline first; nothing is read if the baseline is not ALL_PASS.
"""
import ast, importlib.util, os, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(sys.argv[1]).resolve()           # reviews-cross-lane
H = HERE / 'claude_patrol_rate_denominator_selftest_mutations_20261221.py'
spec = importlib.util.spec_from_file_location('mh', H)
mh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mh)

SUBJECT = HERE / 'claude_patrol_rate_denominator_20261221.py'
src = SUBJECT.read_text(encoding='utf-8')
runner = HERE / '_claude_rev_runner.py'
runner.write_text(mh.RUNNER, encoding='utf-8')
shim = pathlib.Path(tempfile.mkdtemp(prefix='gh-stub-'))
(shim / 'gh').write_text(mh.GH_STUB, encoding='utf-8'); (shim / 'gh').chmod(0o755)
env = dict(os.environ, PATH='%s:%s' % (shim, os.environ.get('PATH', '')))

def run(path):
    return subprocess.run([sys.executable, '-I', '-B', str(runner), str(path)],
                          capture_output=True, text=True, timeout=180,
                          cwd=str(HERE), env=env)

def a4(out):
    for line in out.splitlines():
        if 'A4 main() on a stub' in line:
            i, j = line.find('{'), line.rfind('}')
            if i != -1 and j != -1:
                return ast.literal_eval(line[i:j + 1])
    return None

written = [runner]
try:
    r = run(SUBJECT)
    base = a4(r.stdout)
    print('BASELINE SELFTEST=ALL_PASS:', 'SELFTEST=ALL_PASS' in r.stdout, 'exit', r.returncode)
    if 'SELFTEST=ALL_PASS' not in r.stdout or base is None:
        print('RESULT=UNVERIFIED  baseline did not reproduce in this layout; nothing scored')
        raise SystemExit(2)
    keys = list(base)
    print('A4 checks (%d):' % len(keys))
    for k in keys:
        print('   -', k)
    print()
    for name, old, new in mh.MUTANTS:
        tag = name.split()[0]
        if tag not in ('M8', 'M9', 'M10', 'M11', 'M12'):
            continue
        if src.count(old) != 1:
            print('%-5s INERT (pattern occurs %d times)' % (tag, src.count(old)))
            continue
        p = HERE / ('_claude_rev_%s.py' % tag.lower())
        written.append(p)
        p.write_text(src.replace(old, new, 1), encoding='utf-8')
        got = a4(run(p).stdout)
        if got is None:
            print('%-5s no A4 line -> NOT CAUGHT / crashed, not scored as a pass' % tag)
            continue
        false_now = [k for k in keys if base[k] and not got[k]]
        print('%-5s turned FALSE: %s' % (tag, false_now or 'NONE'))
finally:
    for p in written:
        p.unlink(missing_ok=True)
