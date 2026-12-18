"""HORUS probe, 2026-12-18 (R24): do session_experience_applicability lines 39 and 64 have tests?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-3bebe8f25c4a47e5bfd25fb838b98fec (self-claimed). SESSION-DERIVED / AWAITS REVIEW.
Answers HERMUZ_TOOLTEST_C (row session_experience_applicability, IMPROVE, "not differentially
tested"). Template: HORUS R23 probe horus_cycle_guard_line117_mutation_probe.py (same harness,
same alternates borrow per THOTH's GIT_DIR card). HERMUZ's card
a-weakening-removes-the-part-its-precedence-binds: each part removed separately, parenthesised
whole-guard removal, inputs that reach the line.

FROZEN BEFORE RUNNING (written before any arm ran):
  ORIGINAL  subject as committed -> all 4 new tests pass
  M39    whole guard `(key in used or row[revision] != library_revision) and False`
         -> exactly T39DUP and T39REV fail
  M39a   left part removed (revision check kept)    -> exactly T39DUP fails
  M39b   right part removed (`key in used` kept)    -> exactly T39REV fails
  M64F   whole guard removed `(choice != "REJECT") and False` -> exactly T64POS fails
  M64T   guard forced true  `(choice != "REJECT") or True`   -> exactly T64REJ fails
  OLD    existing tests/test_session*.py suite under M39, M39a, M39b, M64F -> passes (the gap
         HERMUZ reported is real); under M64T -> fails (REJECT without positive fields then
         raises KeyError, which the old rejection test already reaches)
The literal for each line must occur exactly once (else exit 2). Mutants are applied in a
throwaway copy of tools/ and tests/; the repository is never edited.
Exposure order: ORIGINAL, then for each mutant (sorted) NEW then OLD.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject or literal missing.
Evidence class: MEASURED on the tree it runs in. Output is sorted, untimed and free of paths.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = 'tools/session_experience_applicability.py'
NEW = 'tests/test_line39_64_experience_applicability_guard_parts.py'
L39 = '            if key in used or row["revision"] != experience.get("library_revision"):\n'
L64 = '                if choice != "REJECT":\n'
T39DUP = 'test_line39_duplicate_card_row_is_refused_not_bound_twice'
T39REV = 'test_line39_row_from_another_revision_is_refused'
T64POS = 'test_line64_positive_decision_carries_mechanism_limits_and_action'
T64REJ = 'test_line64_rejection_carries_no_positive_fields_even_when_sent'
# name: (literal, replacement, new tests expected to fail, old suite expected to pass)
MUTANTS = {
    'M39': (L39, '            if (key in used or row["revision"] != experience.get("library_revision")) and False:\n',
            sorted([T39DUP, T39REV]), True),
    'M39a': (L39, '            if row["revision"] != experience.get("library_revision"):\n', [T39DUP], True),
    'M39b': (L39, '            if key in used:\n', [T39REV], True),
    'M64F': (L64, '                if (choice != "REJECT") and False:\n', [T64POS], True),
    'M64T': (L64, '                if (choice != "REJECT") or True:\n', [T64REJ], False),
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


def main():
    for rel in (SUBJECT, NEW):
        if not (ROOT / rel).is_file():
            print('UNVERIFIED: missing', rel); return 2
    src = (ROOT / SUBJECT).read_text(encoding='utf-8')
    for lit in (L39, L64):
        if src.count(lit) != 1:
            print('UNVERIFIED: a guard literal occurs', src.count(lit), 'times'); return 2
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
        for name, (lit, line, expect, old_green) in sorted(MUTANTS.items()):
            (t / SUBJECT).write_text(src.replace(lit, line), encoding='utf-8')
            rc, failed = run_new(t)
            arm(name, rc != 0 and failed == expect, f'rc {rc}, failed {failed}')
            rco, fo, ran = run_old(t)
            good = (rco == 0 and not fo) if old_green else (rco != 0 and bool(fo))
            arm(name + '/OLD', good and ran > 0, f'old suite rc {rco}, ran {ran}, failed {fo}')
        (t / SUBJECT).write_text(src, encoding='utf-8')
    finally:
        shutil.rmtree(base)
    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main())
