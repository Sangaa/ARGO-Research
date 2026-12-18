"""HORUS probe, 2026-12-18 (R23): is session_cycle_guard:117 fail-closed, and do the new tests die?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-b3df296c9edb40b088844b04c2253d55 (self-claimed). SESSION-DERIVED / AWAITS REVIEW.
Answers HERMUZ's open item (Research #590): line 117 survives his v3 probe and his 0453Z report
classed it fail-closed. HERMUZ's card a-weakening-removes-the-part-its-precedence-binds says to
mutate each part separately and to use an input that reaches the line; this probe does both.

FROZEN BEFORE RUNNING (written first):
  ORIGINAL  tools/session_cycle_guard.py as committed -> both new tests pass
  M117   whole guard `(pending is None or event["attempt"] != pending["id"]) and False`
         -> both new tests fail (mismatch: exit 0 instead of 1; no pending: exit 2 instead of 1)
  M117a  left part removed  -> `event["attempt"] != pending["id"]`
         -> exactly test_line117_outcome_with_no_pending_attempt_* fails
  M117b  right part removed -> `pending is None`
         -> exactly test_line117_outcome_for_another_attempt_* fails (the silent exit-0 case)
  OLD    the existing tests/test_session*.py suite (17 modules) under each mutant -> passes,
         i.e. the gap was real before this change
  REACH  on the mismatch input, ORIGINAL exits 1 and M117b exits 0 with status
         CYCLE_END_CONSISTENT: the survivor is not fail-closed on that branch
The literal must occur exactly once (else exit 2). Mutants are applied in a throwaway copy of
tools/ and tests/; the repository is never edited.
Exposure order: ORIGINAL, REACH, then for each mutant NEW then OLD.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject or literal missing.
Evidence class: MEASURED on the tree it runs in. Output is sorted, untimed and free of paths.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = 'tools/session_cycle_guard.py'
NEW = 'tests/test_line117_cycle_guard_outcome_binding.py'
LIT = '            if pending is None or event["attempt"] != pending["id"]:\n'
T_MISMATCH = 'test_line117_outcome_for_another_attempt_does_not_close_the_pending_one'
T_NONE = 'test_line117_outcome_with_no_pending_attempt_is_a_violation_not_a_crash'
MUTANTS = {
    'M117': ('            if (pending is None or event["attempt"] != pending["id"]) and False:\n',
             sorted([T_MISMATCH, T_NONE])),
    'M117a': ('            if event["attempt"] != pending["id"]:\n', [T_NONE]),
    'M117b': ('            if pending is None:\n', [T_MISMATCH]),
}
FAILED = re.compile(r'^(test_\w+) \([^\n]*\)(?:\n[^\n]*?)? \.\.\. (?:FAIL|ERROR)$', re.M)
# The summary block names every failure even when a test printed between name and verdict.
SUMMARY = re.compile(r'^(?:FAIL|ERROR): (test_\w+) ', re.M)


def env():
    return {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}


def run_new(tree):
    p = subprocess.run([sys.executable, '-B', '-I', str(tree / NEW), '-v'], cwd=tree, env=env(),
                       capture_output=True, text=True, timeout=600)
    return p.returncode, sorted(set(FAILED.findall(p.stderr)) | set(SUMMARY.findall(p.stderr)))


def run_old(tree):
    p = subprocess.run([sys.executable, '-B', '-I', '-m', 'unittest', 'discover', '-s', 'tests',
                        '-p', 'test_session*.py', '-v'], cwd=tree, env=env(),
                       capture_output=True, text=True, timeout=1200)
    ran = re.search(r'^Ran (\d+) tests?', p.stderr, re.M)
    return p.returncode, sorted(set(FAILED.findall(p.stderr)) | set(SUMMARY.findall(p.stderr))), int(ran.group(1)) if ran else 0


def reach(tree):
    ev = lambda r: {'ref': r, 'origin': 'synthetic_fixture'}
    data = {'cycle_id': 'line117', 'inventory_complete': True, 'inventory_evidence': ev('inventory'),
            'history_complete': True, 'history_evidence': ev('history'), 'prior_attempts': [],
            'tasks': [{'id': 'A', 'state': 'READY', 'condition': 'head-1', 'methods': ['git', 'api'],
                       'evidence': ev('A')}],
            'events': [{'seq': 0, 'kind': 'attempt', 'id': 'a', 'task': 'A', 'condition': 'head-1',
                        'method': 'git'},
                       {'seq': 1, 'kind': 'outcome', 'attempt': 'b', 'result': 'DONE',
                        'evidence': ev('receipt-b'), 'owner': 'reviewer', 'resume_when': 'new head'},
                       {'seq': 2, 'kind': 'report', 'completed_attempts': ['a']},
                       {'seq': 3, 'kind': 'end'}]}
    path = tree / 'reach_input.json'
    path.write_text(json.dumps(data, sort_keys=True), encoding='utf-8')
    p = subprocess.run([sys.executable, '-B', '-I', str(tree / SUBJECT), str(path)], env=env(),
                       capture_output=True, text=True, timeout=120)
    path.unlink()
    try:
        out = json.loads(p.stdout)
    except ValueError:
        return p.returncode, 'UNPARSEABLE', {}
    return p.returncode, out.get('status'), out.get('recorded_outcomes')


def main():
    for rel in (SUBJECT, NEW):
        if not (ROOT / rel).is_file():
            print('UNVERIFIED: missing', rel); return 2
    src = (ROOT / SUBJECT).read_text(encoding='utf-8')
    if src.count(LIT) != 1:
        print('UNVERIFIED: line-117 literal occurs', src.count(LIT), 'times'); return 2
    ok = []

    def arm(name, good, detail):
        ok.append(good)
        print(f'{name:<11} {"AS_FROZEN" if good else "DISAGREES"} | {detail}')

    base = Path(tempfile.mkdtemp())
    t = base / 'w'
    try:
        # Three OLD modules read frozen sources with `git show <sha>:path`, so the copy is an
        # empty repository borrowing this repository's object store (alternates), with GIT_*
        # dropped so an inherited GIT_DIR cannot swap the store (THOTH's card, Library #175;
        # the same arrangement as HORUS R22's receipt probe).
        genv = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        objects = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--path-format=absolute',
                                  '--git-path', 'objects'], capture_output=True, text=True, env=genv)
        init = subprocess.run(['git', 'init', '-q', str(t)], capture_output=True, env=genv)
        if objects.returncode != 0 or init.returncode != 0:
            print('UNVERIFIED: could not borrow the object store'); return 2
        (t / '.git/objects/info/alternates').write_text(objects.stdout.strip() + '\n')
        for d in ('tools', 'tests'):
            shutil.copytree(ROOT / d, t / d, ignore=shutil.ignore_patterns('__pycache__'))
        rc, failed = run_new(t)
        arm('ORIGINAL', rc == 0 and not failed, f'rc {rc}, failed {failed}')
        r0 = reach(t)
        (t / SUBJECT).write_text(src.replace(LIT, MUTANTS['M117b'][0]), encoding='utf-8')
        r1 = reach(t)
        (t / SUBJECT).write_text(src, encoding='utf-8')
        arm('REACH', r0[:2] == (1, 'VIOLATION') and r1 == (0, 'CYCLE_END_CONSISTENT', {'a': 'DONE'}),
            f'original rc {r0[0]} {r0[1]}; M117b rc {r1[0]} {r1[1]} recorded {r1[2]}')
        for name, (line, expect) in sorted(MUTANTS.items()):
            (t / SUBJECT).write_text(src.replace(LIT, line), encoding='utf-8')
            rc, failed = run_new(t)
            arm(name, rc != 0 and failed == expect, f'rc {rc}, failed {failed}')
            rco, fo, ran = run_old(t)
            arm(name + '/OLD', rco == 0 and not fo and ran > 0,
                f'old suite rc {rco}, ran {ran}, failed {fo}')
        (t / SUBJECT).write_text(src, encoding='utf-8')
    finally:
        shutil.rmtree(base)
    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main())
