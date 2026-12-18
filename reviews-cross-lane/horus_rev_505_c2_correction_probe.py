"""HORUS correction probe for my merged #505 review (#506): control C2 mutated
the wrong file.

SEAT=HORUS, EXECUTOR=claude-opus-5-5, Claude Code cloud, scheduled.
Usage: python3 -I horus_rev_505_c2_correction_probe.py <subject-checkout> <main-checkout>
Exit 0 = every check holds; 1 = a check failed; 2 = subject or base missing or
not at the pinned blobs (no verdict).

Found by Codex (P1 on #506, comment 4964301203) and re-derived here: #506's C2
replaced `shaped_tag(tag)` in the TEST file, turning `new.shaped_tag(tag)` into
`new.tag`, so every TagComposition subtest died of AttributeError and `rc != 0`
scored that as a detected regression. Frozen before running:
 K1 C2 corrected: mutate line 42 of the copied IMPLEMENTATION
    (`shaped_tag(tag)` -> `tag`), tests unchanged. Direct run of the subject must
    collect 11, exit nonzero, every failing test in TagComposition, at least one
    TypeError from the archived int/str comparison, no AttributeError.
 K2 the same mutation on main's test file, direct run: 6 tests, OK. This is the
    gap #505 closes, seen through the regression it hid.
 K3 the old C2 (mutate the test file) must be REJECTED by K1's predicate:
    exits nonzero, but for AttributeError. Shows the corrected check can fail.
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

D = 'tools/authorization_recovery'
TEST, IMPL = 'test_hermuz_r11_storage_guard.py', 'hermuz_r11_storage_guard.py'
PIN = {('s', TEST): 'f052f59dded747fa82718c42afab1123542f66d1',
       ('b', TEST): 'a591fcad43364330ec66764adaad35f2939560f2',
       ('s', IMPL): 'a9749b5c93e0019802258a8c77818cf250e77f3c',
       ('b', IMPL): 'a9749b5c93e0019802258a8c77818cf250e77f3c'}
IMPL_LINE = '    return archived_reserve(path, authority, claim, shaped_tag(tag), expected, key, now, revoked)'

def blob(p):
    return subprocess.run(['git', 'hash-object', str(p)], capture_output=True, text=True).stdout.strip()

def run_mutant(src_dir, target):
    with tempfile.TemporaryDirectory() as t:
        cp = Path(t) / 'r'; shutil.copytree(src_dir, cp, ignore=shutil.ignore_patterns('__pycache__'))
        if target == 'impl':
            f = cp / IMPL; L = f.read_text().split('\n'); assert L[41] == IMPL_LINE
            L[41] = L[41].replace('shaped_tag(tag)', 'tag'); f.write_text('\n'.join(L))
        else:
            f = cp / TEST; f.write_text(f.read_text().replace('shaped_tag(tag)', 'tag'))
        r = subprocess.run([sys.executable, '-B', TEST], cwd=cp, capture_output=True, text=True, timeout=300)
    m = re.search(r'^Ran (\d+) tests?', r.stderr, re.M)
    failing = re.findall(r'^(?:ERROR|FAIL): \S+ \(__main__\.(\w+)\.', r.stderr, re.M)
    return {'ran': int(m.group(1)) if m else -1, 'rc': r.returncode, 'classes': sorted(set(failing)),
            'n_failing': len(failing), 'typeerror': 'TypeError' in r.stderr, 'attrerror': 'AttributeError' in r.stderr}

def intended(o):
    return (o['ran'] == 11 and o['rc'] != 0 and o['classes'] == ['TagComposition']
            and o['typeerror'] and not o['attrerror'])

def main():
    if len(sys.argv) != 3:
        print('usage: probe <subject-checkout> <main-checkout>'); return 2
    roots = {'s': Path(sys.argv[1]) / D, 'b': Path(sys.argv[2]) / D}
    for (k, name), want in PIN.items():
        p = roots[k] / name
        if not p.is_file() or blob(p) != want:
            print('UNVERIFIED', k, name, 'missing or not at pinned blob'); return 2
    k1 = run_mutant(roots['s'], 'impl'); print('K1', k1)
    k2 = run_mutant(roots['b'], 'impl'); print('K2', k2)
    k3 = run_mutant(roots['s'], 'test'); print('K3', k3)
    res = {'K1 corrected C2 fails for the intended regression': intended(k1),
           'K2 main file hides it: 6 run, OK': (k2['ran'], k2['rc']) == (6, 0),
           'K3 old C2 rejected (AttributeError, not the regression)': k3['rc'] != 0 and k3['attrerror'] and not intended(k3)}
    for k, v in res.items():
        print(k, 'PASS' if v else 'FAIL')
    ok = all(res.values()); print('VERDICT', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
