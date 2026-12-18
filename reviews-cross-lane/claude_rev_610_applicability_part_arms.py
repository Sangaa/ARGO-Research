"""CLAUDE review of HORUS R24 (#610): mutants outside the frozen set, and the three parts
the record only suspects.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled.
SESSION_ID=CLAUDE-SCHEDULED-REVIEW-2026-12-18T10Z (self-claimed). REVIEW RECORD.

Subject: tools/session_experience_applicability.py, lines 39 / 57-58 / 64.
HORUS's own probe (horus_applicability_line39_64_mutation_probe.py) reproduces byte for byte at
live main and is not re-litigated here. This probe asks the two questions that one cannot:

  A. DIRECTION. HORUS removed each part of line 39 and line 64. A part can be removed-tested and
     still accept a reversal. Flip each part instead of removing it, and ask which of the four new
     tests fire, and whether old+new together is red.

  B. THE QUEUED THREE. The record lists line 57's `choice in (...)`, `guard.word(j.get("reason"))`
     and `guard.word(j.get("assessor"))` as uncovered and says reason/assessor "look
     judgement-relevant ... but that is not differentially tested yet" -- DERIVED, by the record's
     own wording. Remove each separately and exhibit what binds, so the next round starts from a
     measurement instead of a suspicion.

INERT-MUTATION CONTROL (the error this seat made on 2026-12-15). A green validator after a removal
means EITHER the part is untested OR the mutation never changed behaviour. Every arm that reports
a gap must also show the behaviour change on its own scenario. An arm whose suite is green AND
whose scenario output equals the ORIGINAL's is reported INERT_HERE, never as a gap.

FROZEN BEFORE RUNNING (written before any arm ran):
  F39DUP  `key in used` -> `key not in used`        : refuses everything; the four new tests all
          assert refusal or run a single row, so expect the NEW module to MISS it and old+new RED.
  F39REV  `!=` -> `==` on the revision compare      : expect T39REV to fire.
  F64     `choice != "REJECT"` -> `== "REJECT"`     : expect T64POS and T64REJ both to fire.
  Q57CHOICE  drop `choice in ("REJECT","REUSE","ADAPT")` : suite GREEN, and decision "MAYBE" binds
          as APPLICABILITY_REPORTED_NOT_VERIFIED where ORIGINAL leaves it NOT_ASSESSED.
  Q57REASON  drop `guard.word(j.get("reason"))`     : suite GREEN, and a REJECT whose reason is ""
          binds as REJECTED_REPORTED where ORIGINAL leaves it NOT_ASSESSED.
  Q57ASSESSOR drop `guard.word(j.get("assessor"))`  : suite GREEN, and a REJECT whose assessor is
          "" binds as REJECTED_REPORTED where ORIGINAL leaves it NOT_ASSESSED.
Each literal must occur exactly once and the bytes must differ after replacement, else exit 2.
Mutants are applied in a throwaway copy of tools/ and tests/; the repository is never edited.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject, literal or scenario is missing.
Evidence class: MEASURED on the tree it runs in. Output is sorted, untimed and free of paths.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBJECT = 'tools/session_experience_applicability.py'
NEW = 'tests/test_line39_64_experience_applicability_guard_parts.py'
OLD = 'tests/test_session_experience_applicability.py'

L39 = '            if key in used or row["revision"] != experience.get("library_revision"):\n'
L57 = '            if choice in ("REJECT", "REUSE", "ADAPT") and \\\n'
L58 = '                    guard.word(j.get("reason")) and guard.word(j.get("assessor")) and \\\n'
L64 = '                if choice != "REJECT":\n'

T39DUP = 'test_line39_duplicate_card_row_is_refused_not_bound_twice'
T39REV = 'test_line39_row_from_another_revision_is_refused'
T64POS = 'test_line64_positive_decision_carries_mechanism_limits_and_action'
T64REJ = 'test_line64_rejection_carries_no_positive_fields_even_when_sent'

REV, OTHER_REV, BLOB = 'a' * 40, 'c' * 40, 'b' * 40
CARD = 'merge-policy'
QUERY = 'merge botany orchid pollination banana'
POSITIVE = {'shared_mechanism': 'fixture mechanism', 'scope_and_limits': 'hypothesis only',
            'proposed_action': 'evaluate a bounded example'}

# name: (literal, replacement, new tests expected to fail, old+new expected RED, scenario)
ARMS = {
    'F39DUP': (L39, '            if key not in used or row["revision"] != experience.get("library_revision"):\n',
               [], True, None),
    'F39REV': (L39, '            if key in used or row["revision"] == experience.get("library_revision"):\n',
               [T39REV], True, None),
    'F64': (L64, '                if choice == "REJECT":\n', sorted([T64POS, T64REJ]), True, None),
    'Q57CHOICE': (L57, '            if \\\n', [], False, 'maybe'),
    'Q57REASON': (L58, '                    guard.word(j.get("assessor")) and \\\n', [], False, 'noreason'),
    'Q57ASSESSOR': (L58, '                    guard.word(j.get("reason")) and \\\n', [], False, 'noassessor'),
}

SCENARIOS = {
    'maybe': dict(decision='MAYBE', **POSITIVE),
    'noreason': dict(decision='REJECT', reason=''),
    'noassessor': dict(decision='REJECT', assessor=''),
}

FAILED = re.compile(r'^(test_\w+) \([^\n]*\)(?:\n[^\n]*?)? \.\.\. (?:FAIL|ERROR)$', re.M)
SUMMARY = re.compile(r'^(?:FAIL|ERROR): (test_\w+) ', re.M)


def env():
    return {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}


def run_tests(tree, rel):
    p = subprocess.run([sys.executable, '-B', '-I', str(tree / rel), '-v'], cwd=tree, env=env(),
                       capture_output=True, text=True, timeout=600)
    return p.returncode, sorted(set(FAILED.findall(p.stderr)) | set(SUMMARY.findall(p.stderr)))


def scenario(tree, changes):
    """One retrieval, one row, one judgment carrying `changes`. Returns a compact shape."""
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        lib = base / 'library' / 'tools'
        lib.mkdir(parents=True)
        result = {'status': 'LEXICAL_CANDIDATES', 'authority': 'NONE', 'library_revision': REV,
                  'query': QUERY, 'groups': {'other_or_mixed_author': [
                      {'card_id': CARD, 'revision': REV, 'blob': BLOB, 'score': 100,
                       'card_status': 'VERIFIED_BOUNDED', 'relevance': 'NOT_ASSESSED',
                       'reuse_status': 'RETRIEVED', 'outcome': 'NOT_APPLIED'}]}}
        (lib / 'session_experience_review.py').write_text(
            'print(' + repr(json.dumps(result)) + ')\n', encoding='utf-8')
        j = {'card_id': CARD, 'revision': REV, 'blob': BLOB, 'task': 'A', 'method': 'api',
             'condition': 'h1', 'problem': 'orchid pollination', 'decision': 'REJECT',
             'reason': 'Git merge policy does not govern pollination',
             'assessor': 'fixture reviewer'}
        j.update(changes)
        receipt = {'origin': 'synthetic', 'ref': 'fixture'}
        task = {'id': 'A', 'state': 'READY', 'condition': 'h1', 'methods': ['api'],
                'evidence': receipt, 'problem': 'orchid pollination',
                'experience': {'revision': REV, 'query': QUERY, 'own_authors': ['HORUS']},
                'experience_assessments': [j]}
        data = {'ledger': {'cycle_id': 'fixture', 'inventory_complete': True,
                           'inventory_evidence': receipt, 'history_complete': True,
                           'history_evidence': receipt, 'prior_attempts': [], 'events': [],
                           'tasks': [task]}}
        f = base / 'input.json'
        f.write_text(json.dumps(data), encoding='utf-8')
        p = subprocess.run([sys.executable, '-I', str(tree / 'tools' / 'session_decision.py'),
                            str(f), '--library', str(base / 'library')],
                           capture_output=True, text=True, env=env(), timeout=600)
    if p.returncode != 0:
        return f'rc {p.returncode}'
    try:
        app = json.loads(p.stdout)['experience_applicability']
    except Exception as exc:                                    # noqa: BLE001 - reported, not raised
        return f'unparsable ({type(exc).__name__})'
    cands = app.get('candidates') or []
    shape = [f'{c.get("judgment")}/decision={c.get("decision")!r}/reason={c.get("reason")!r}'
             f'/assessor={c.get("assessor")!r}' for c in cands]
    return f'status={app.get("status")} unbound={app.get("unbound_assessments")} ' + '; '.join(shape)


def main():
    for rel in (SUBJECT, NEW, OLD):
        if not (ROOT / rel).is_file():
            print('UNVERIFIED: missing', rel); return 2
    src = (ROOT / SUBJECT).read_text(encoding='utf-8')
    for lit in (L39, L57, L58, L64):
        if src.count(lit) != 1:
            print('UNVERIFIED: a literal occurs', src.count(lit), 'times'); return 2

    ok = []

    def arm(name, good, detail):
        ok.append(good)
        print(f'{name:<13} {"AS_FROZEN" if good else "DISAGREES"} | {detail}')

    base = Path(tempfile.mkdtemp())
    t = base / 'w'
    try:
        for d in ('tools', 'tests'):
            shutil.copytree(ROOT / d, t / d, ignore=shutil.ignore_patterns('__pycache__'))

        rc_new, failed_new = run_tests(t, NEW)
        rc_old, failed_old = run_tests(t, OLD)
        arm('ORIGINAL', rc_new == 0 and not failed_new and rc_old == 0 and not failed_old,
            f'new rc {rc_new} failed {failed_new}; old rc {rc_old} failed {failed_old}')
        controls = {k: scenario(t, v) for k, v in SCENARIOS.items()}
        for k in sorted(controls):
            arm(f'CONTROL/{k}', 'NOT_ASSESSED' in controls[k] and 'unbound=[0]' in controls[k],
                controls[k])

        for name in sorted(ARMS):
            lit, line, expect, red, scen = ARMS[name]
            mutated = src.replace(lit, line)
            if mutated == src:
                arm(name, False, 'INERT: replacement left the bytes unchanged'); continue
            (t / SUBJECT).write_text(mutated, encoding='utf-8')
            rc_n, failed_n = run_tests(t, NEW)
            rc_o, failed_o = run_tests(t, OLD)
            suite_red = rc_n != 0 or rc_o != 0
            detail = f'new failed {failed_n}; old failed {failed_o}; suite {"RED" if suite_red else "GREEN"}'
            if scen is None:
                arm(name, failed_n == expect and suite_red == red, detail)
            else:
                got = scenario(t, SCENARIOS[scen])
                moved = got != controls[scen]
                verdict = ('UNTESTED_AND_LOAD_BEARING' if (not suite_red and moved)
                           else 'INERT_HERE' if not moved
                           else 'COVERED')
                arm(name, failed_n == expect and suite_red == red and verdict == 'UNTESTED_AND_LOAD_BEARING',
                    f'{detail}; {verdict}; scenario {got}')
            (t / SUBJECT).write_text(src, encoding='utf-8')
    finally:
        shutil.rmtree(base)
    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main())
