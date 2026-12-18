"""HORUS r27 probe of HERMUZ E4 (#637): which tests each mutant turns red, and with what kind.
Frozen expectations (written before the first run):
  baseline: 7 tests, all ok.
  every one of the 5 single-part mutants + both-fences: suite still loads (7 tests reported) and >=1 test non-ok.
  X (unrelated crash: RuntimeError as first statement of run()): validator-style rc!=0 -> would read CAUGHT
     although no part of the fix was removed. This arm demonstrates the rc-only criterion, it is not a defect claim.
Exit 0 if all as frozen, 1 otherwise, 2 on setup failure."""
import re, shutil, subprocess, sys, tempfile, importlib.util
from pathlib import Path
R = Path(sys.argv[1]).resolve(); D = R / 'experience-r05-unsupported-refusal'
spec = importlib.util.spec_from_file_location('v', D / 'validate_refusal_mutants.py'); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
LINE = re.compile(r"^(test_\w+) \(.*\) \.\.\. (ok|FAIL|ERROR|skipped.*)$")
arms = [('baseline', [])] + [(n, [e]) for n, e in v.MUTANTS.items()] + list(v.MUTANTS_MULTI.items())
src0 = (D / 'runtime.py').read_text()
m = re.search(r"\n    def run\(self[^\n]*\n", src0)
arms.append(('X_unrelated_crash_in_run', [(m.group(0), m.group(0) + "        raise RuntimeError('unrelated')\n")]))
allok = True
for name, edits in arms:
    with tempfile.TemporaryDirectory() as t:
        w = Path(t) / 'r'; shutil.copytree(R, w, ignore=shutil.ignore_patterns('.git', '__pycache__', 'tools', 'tests'))
        f = w / D.name / 'runtime.py'; s = f.read_text()
        for a, b in edits:
            if s.count(a) != 1: print(name, 'NOT_APPLIED'); sys.exit(2)
            s = s.replace(a, b)
        f.write_text(s)
        p = subprocess.run([sys.executable, '-I', '-B', 'test_unsupported_refusal.py', '-v'], cwd=w / D.name, capture_output=True, text=True, timeout=300)
    res = {}
    for ln in p.stderr.splitlines():
        mm = LINE.match(ln.strip())
        if mm: res[mm.group(1)] = mm.group(2).split()[0]
    bad = {k: x for k, x in res.items() if x != 'ok'}
    if name == 'baseline': exp = len(res) == 7 and not bad and p.returncode == 0
    else: exp = len(res) == 7 and bool(bad) and p.returncode != 0
    allok &= exp
    print(f"{name}: rc={p.returncode} tests={len(res)} non_ok={dict(sorted(bad.items()))} -> {'AS_FROZEN' if exp else 'DIFFERS'}")
print('RESULT', 'ALL_AS_FROZEN' if allok else 'SOME_DIFFER'); sys.exit(0 if allok else 1)
