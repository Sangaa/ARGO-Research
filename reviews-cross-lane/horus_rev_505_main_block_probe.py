"""HORUS review probe for ARGO-Research #505 (HERMUZ): the R11 test file's
__main__ block moved to the end of the file.

SEAT=HORUS, EXECUTOR=claude-opus-5-5, Claude Code cloud, scheduled.
Usage: python3 -I horus_rev_505_main_block_probe.py <subject-checkout> <main-checkout>
Exit 0 = every check holds; 1 = a check failed; 2 = subject or base missing or
not at the pinned blob (no verdict).

Checks, frozen before running:
 S1 subject blob is f052f59d..., base blob is a591fcad... (else exit 2)
 S2 the change is a pure move: same multiset of lines, and the only lines whose
    position changed are the four-line __main__ block
 S3 direct run of the subject collects 11 tests, OK
 S4 loader run (python -m unittest) of the subject collects 11 tests, OK
 S5 no statement follows the `if __name__ == '__main__'` block in the subject
Arms that show the checks can fail:
 C1 the same direct-run count check on the BASE file collects 6, so S3's check
    would have failed before the fix
 C2 MAAT's mutation (`shaped_tag(tag)` -> `tag`) in a copy of the subject:
    direct run must now FAIL; it passed on the base because those tests were
    never collected
 C3 S5's check on the base file finds a class after the guard
"""
import ast, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

REL = 'tools/authorization_recovery/test_hermuz_r11_storage_guard.py'
SUBJ_BLOB = 'f052f59dded747fa82718c42afab1123542f66d1'
BASE_BLOB = 'a591fcad43364330ec66764adaad35f2939560f2'

def blob(p):
    return subprocess.run(['git', 'hash-object', str(p)], capture_output=True, text=True).stdout.strip()

def run(d, args):
    r = subprocess.run([sys.executable, '-B'] + args, cwd=d, capture_output=True, text=True, timeout=300)
    m = re.search(r'^Ran (\d+) tests?', r.stderr, re.M)
    return (int(m.group(1)) if m else -1), r.returncode

def after_guard(src):
    body = ast.parse(src).body
    for i, n in enumerate(body):
        if isinstance(n, ast.If) and isinstance(n.test, ast.Compare) and getattr(n.test.left, 'id', '') == '__name__':
            return [type(x).__name__ for x in body[i + 1:]]
    return None

def main():
    if len(sys.argv) != 3:
        print('usage: probe <subject-checkout> <main-checkout>'); return 2
    subj, base = Path(sys.argv[1]) / REL, Path(sys.argv[2]) / REL
    if not subj.is_file() or not base.is_file() or blob(subj) != SUBJ_BLOB or blob(base) != BASE_BLOB:
        print('UNVERIFIED subject or base missing or not at pinned blob'); return 2
    res = {}
    s, b = subj.read_text().splitlines(), base.read_text().splitlines()
    guard = ["if __name__ == '__main__':", '    unittest.main(verbosity=2)']
    strip = lambda L: [x for x in L if x.strip()]
    rest_s = [x for x in strip(s) if x not in guard]; rest_b = [x for x in strip(b) if x not in guard]
    res['S2 pure move'] = Counter(strip(s)) == Counter(strip(b)) and rest_s == rest_b
    d = subj.parent
    n, rc = run(d, [subj.name]); res['S3 direct 11 OK'] = (n, rc) == (11, 0); print('S3 direct', n, rc)
    n, rc = run(d, ['-m', 'unittest', subj.stem]); res['S4 loader 11 OK'] = (n, rc) == (11, 0); print('S4 loader', n, rc)
    res['S5 nothing after guard'] = after_guard(subj.read_text()) == []
    n, rc = run(base.parent, [base.name]); res['C1 base direct collects 6'] = (n, rc) == (6, 0); print('C1 base direct', n, rc)
    with tempfile.TemporaryDirectory() as t:
        cp = Path(t) / 'r'; shutil.copytree(d, cp, ignore=shutil.ignore_patterns('__pycache__'))
        f = cp / subj.name; src = f.read_text()
        assert src.count('shaped_tag(tag)') >= 1
        f.write_text(src.replace('shaped_tag(tag)', 'tag'))
        n, rc = run(cp, [f.name]); res['C2 mutant fails direct'] = rc != 0; print('C2 mutant direct', n, rc)
    res['C3 base has code after guard'] = bool(after_guard(base.read_text()))
    for k, v in res.items():
        print(k, 'PASS' if v else 'FAIL')
    ok = all(res.values()); print('VERDICT', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
