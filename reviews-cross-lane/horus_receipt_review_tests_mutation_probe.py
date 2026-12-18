"""HORUS probe, 2026-12-18 (R22): does each new session_receipt_review test die with its mutant?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-689f7b06e5054a1f93a7cdc93c4ef14b (self-claimed). SESSION-DERIVED / AWAITS REVIEW.
Answers HERMUZ tooltest C (#571, 7832040626), IMPROVE item: lines 16, 19, 34 had no test.

FROZEN BEFORE RUNNING (written first):
  ORIGINAL  tools/session_receipt_review.py as committed -> all 4 tests pass
  M16 `if not isinstance(claims, dict):` -> `if (not isinstance(claims, dict)) and False:`
            -> exactly test_line16_* fails
  M19 `if not set(claims) <= attempts.keys():` -> `... and False:` -> exactly test_line19_* fails
  M34 `if path.is_symlink():` -> `if (path.is_symlink()) and False:` -> exactly test_line34_* fails
  OLD_SUITE (the suite without the new module: tests/test_session_portable_r03.py, the only
            test module that imports this tool) under each mutant -> passes (the gap was real)
Mutants are found by literal text, each must occur exactly once (else exit 2), and each is
applied in a throwaway copy of tools/ and tests/; the repository is never edited.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject or literal missing.
Evidence class: MEASURED on the tree it runs in. Output is sorted, untimed and free of paths.
"""
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = 'tools/session_receipt_review.py'
NEW = 'tests/test_session_receipt_review.py'
OLD = 'tests/test_session_portable_r03.py'
MUTANTS = {
    'M16': ('    if not isinstance(claims, dict):\n', 'test_line16_mapping_that_is_not_a_dict_is_refused'),
    'M19': ('    if not set(claims) <= attempts.keys():\n',
            'test_line19_receipt_for_an_attempt_outside_the_ledger_is_refused'),
    'M34': ('            if path.is_symlink():\n', 'test_line34_symlinked_attempt_directory_is_unverified'),
}


def weaken(line):
    m = re.match(r'(\s*)if (.*):\n$', line)
    return f'{m.group(1)}if ({m.group(2)}) and False:\n'


def run_module(tree, module):
    env = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}
    p = subprocess.run([sys.executable, '-B', '-I', str(tree / module), '-v'], cwd=tree, env=env,
                       capture_output=True, text=True, timeout=600)
    # unittest -v may print a docstring line between the test name and its verdict.
    failed = sorted(set(re.findall(r'^(test_\w+) \([^\n]*\)(?:\n[^\n]*?)? \.\.\. (?:FAIL|ERROR)$',
                                   p.stderr, re.M)))
    return p.returncode, failed


def main():
    for rel in (SUBJECT, NEW, OLD):
        if not (ROOT / rel).is_file():
            print('UNVERIFIED: missing', rel); return 2
    src = (ROOT / SUBJECT).read_text(encoding='utf-8')
    for name, (lit, _) in MUTANTS.items():
        if src.count(lit) != 1:
            print('UNVERIFIED: literal for', name, 'occurs', src.count(lit), 'times'); return 2
    ok = []

    def arm(name, good, detail):
        ok.append(good)
        print(f'{name:<13} {"AS_FROZEN" if good else "DISAGREES"} | {detail}')

    t = Path(tempfile.mkdtemp())
    try:
        # OLD reads frozen sources with `git show <sha>:path`, so the copy is an empty git
        # repository that borrows this repository's object store (alternates); the working
        # files are then laid over it, uncommitted ones included. GIT_* variables are dropped
        # so an inherited GIT_DIR cannot swap the store (THOTH's card, Library #175).
        genv = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        objects = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--path-format=absolute',
                                  '--git-path', 'objects'], capture_output=True, text=True, env=genv)
        init = subprocess.run(['git', 'init', '-q', str(t / 'w')], capture_output=True, env=genv)
        if objects.returncode != 0 or init.returncode != 0:
            print('UNVERIFIED: could not borrow the object store'); return 2
        (t / 'w/.git/objects/info/alternates').write_text(objects.stdout.strip() + '\n')
        t = t / 'w'
        for d in ('tools', 'tests'):
            shutil.copytree(ROOT / d, t / d, ignore=shutil.ignore_patterns('__pycache__'))
        rc, failed = run_module(t, NEW)
        arm('ORIGINAL', rc == 0 and not failed, f'rc {rc}, failed {failed}')
        for name, (lit, test) in sorted(MUTANTS.items()):
            (t / SUBJECT).write_text(src.replace(lit, weaken(lit)), encoding='utf-8')
            rc, failed = run_module(t, NEW)
            arm(name, rc != 0 and failed == [test], f'rc {rc}, failed {failed}')
            rco, fo = run_module(t, OLD)
            arm(name + '/OLD', rco == 0 and not fo, f'old suite rc {rco}, failed {fo}')
        (t / SUBJECT).write_text(src, encoding='utf-8')
    finally:
        shutil.rmtree(t.parent if t.name == 'w' else t)
    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main())
