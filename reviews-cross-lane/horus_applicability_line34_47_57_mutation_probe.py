"""HORUS probe, 2026-12-18 (R25): do session_experience_applicability lines 34, 47, 57 have tests?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-78d8fd5f57d04c58b27a26b40e5bb706 (self-claimed). SESSION-DERIVED / AWAITS REVIEW.
Continues R24 (#610), which queued the seven parts CLAUDE's guard_part_arms still listed as
UNCOVERED in this file. Template: HORUS R24 probe horus_applicability_line39_64_mutation_probe.py
(same harness, same alternates borrow per THOTH's GIT_DIR card). HERMUZ's card
a-weakening-removes-the-part-its-precedence-binds: each part removed separately, parenthesised
whole-guard removal, inputs that reach the line.

FROZEN BEFORE RUNNING (written before any arm ran):
  ORIGINAL  subject as committed -> all 7 new tests pass
  M34    whole guard `(not isinstance(row, dict) or not all(...)) and False`
         -> exactly T34OBJ and T34EMPTY fail
  M34a   `not isinstance(row, dict)` removed -> exactly T34OBJ fails (by a crash: str has no .get)
  M34b   `not all(word(...))` removed        -> exactly T34EMPTY fails (by a wrong verdict)
  M47a   `isinstance(j, dict)` removed        -> exactly T47OBJ fails (by a crash)
  M47b   `guard.word(task.get("problem"))` removed -> exactly T47PROB fails (wrong verdict)
  M57    whole guard `(...) and False`        -> exactly T47OBJ fails (the only test in this
         module that needs a judgment to bind); line 57 has no test of its own for the whole guard
  M57a   `choice in (...)` removed            -> exactly T57DEC fails
  M57b   `guard.word(reason)` removed         -> exactly T57REASON fails
  M57c   `guard.word(assessor)` removed       -> exactly T57ASSESSOR fails
  OLD    existing tests/test_session*.py suite (101 tests) -> passes under every mutant except
         M57, where it fails (test_explicit_rejection_nonblocking needs a REJECT to bind)
Each literal must occur exactly once (else exit 2). Mutants are applied in a throwaway copy of
tools/ and tests/; the repository is never edited.
Exposure order: ORIGINAL, then for each mutant (sorted) NEW then OLD.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject or literal missing.
Evidence class: MEASURED on the tree it runs in. Output is sorted, untimed and free of paths.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = 'tools/session_experience_applicability.py'
NEW = 'tests/test_line34_47_57_experience_applicability_guard_parts.py'
L34 = 'if not isinstance(row, dict) or not all(guard.word(row.get(k)) for k in\n                                                   ("card_id", "revision", "blob")):\n'
L47A = 'if isinstance(j, dict)\n                   and all('
L47B = '                   and guard.word(task.get("problem"))\n'
L57 = 'if choice in ("REJECT", "REUSE", "ADAPT") and \\\n                    guard.word(j.get("reason")) and guard.word(j.get("assessor")) and \\\n                    (choice == "REJECT" or all(guard.word(j.get(k)) for k in\n                     ("shared_mechanism", "scope_and_limits", "proposed_action"))):\n'
P = 'test_line'
T34OBJ = P + '34_non_object_row_is_refused_cleanly'
T34EMPTY = P + '34_row_with_empty_card_id_is_refused'
T47OBJ = P + '47_non_object_judgment_is_unbound_not_fatal'
T47PROB = P + '47_empty_task_problem_binds_no_judgment'
T57DEC = P + '57_unknown_decision_is_not_reported'
T57REASON = P + '57_rejection_with_empty_reason_is_not_reported'
T57ASSESSOR = P + '57_rejection_with_empty_assessor_is_not_reported'
# name: (literal, replacement, new tests expected to fail, old suite expected to pass)
MUTANTS = {
    'M34': (L34, L34.replace('if not isinstance', 'if (not isinstance').replace('"blob")):', '"blob"))) and False:'),
            sorted([T34OBJ, T34EMPTY]), True),
    'M34a': (L34, L34.replace('not isinstance(row, dict) or ', ''), [T34OBJ], True),
    'M34b': (L34, 'if not isinstance(row, dict):\n', [T34EMPTY], True),
    'M47a': (L47A, 'if True\n                   and all(', [T47OBJ], True),
    'M47b': (L47B, '', [T47PROB], True),
    'M57': (L57, L57.replace('if choice in', 'if (choice in').replace('"proposed_action"))):', '"proposed_action")))) and False:'),
            [T47OBJ], False),
    'M57a': (L57, L57.replace('choice in ("REJECT", "REUSE", "ADAPT") and \\\n                    ', ''), [T57DEC], True),
    'M57b': (L57, L57.replace('guard.word(j.get("reason")) and ', ''), [T57REASON], True),
    'M57c': (L57, L57.replace('guard.word(j.get("assessor")) and ', ''), [T57ASSESSOR], True),
}
LITERALS = (L34, L47A, L47B, L57)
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
    for lit in LITERALS:
        if src.count(lit) != 1:
            print('UNVERIFIED: a guard literal occurs', src.count(lit), 'times'); return 2
    for name, (lit, line, _, _) in sorted(MUTANTS.items()):
        mutated = src.replace(lit, line)
        try:
            compile(mutated, name, 'exec')
        except SyntaxError as e:
            print('UNVERIFIED: mutant', name, 'does not compile:', e.msg); return 2
        if mutated == src:  # an inert mutation would read as a surviving guard
            print('UNVERIFIED: mutant', name, 'changes nothing'); return 2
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
