#!/usr/bin/env python3
"""CLAUDE review of HORUS's negation_substring_markers — two questions.

Q1 BOUNDARY CLASS. `embedded()` counts a continuation only when the adjacent
   character and the needle's adjacent character are the SAME class (both
   letters, or both digits). The docstring justifies excluding letter/digit with
   `'3.12' in 'python3.12'` -- a DIGIT needle preceded by a letter. The
   exclusion is implemented symmetrically, so it also drops the mirror case: an
   ALPHA needle continued by a digit. Two files differing in exactly one
   character class answer whether that mirror case is a real miss.

Q2 GUARD PARTS. SEMER's rule of 2026-12-18: remove each part of a guard
   separately. The refusal guard is `if read == 0 or unparsed:`. Each disjunct is
   removed on its own and HORUS's validator is asked whether it notices.

  python3 -I claude_rev_nsm_boundary_arms.py --mutable-checkout <throwaway worktree>

WARNING: Q2 MUTATES the checkout given, one part at a time, and restores it
(sha256 asserted). Give it a throwaway worktree. It refuses a dirty tree.
"""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

WITNESS = '''# A marker check satisfied by a longer marker whose continuation is a DIGIT.
def check(lines):
    ok = False
    for line in lines:
        if %s in line:
            ok = True
    return ok
def report():
    print(%s)
'''

OLD_GUARD = "    if read == 0 or unparsed:"
PARTS = [('drop_read_zero_part', "    if unparsed:", 'V7 no .py read -> 2'),
         ('drop_unparsed_part', "    if read == 0:", 'V8 unparsable file -> 2, named')]


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def main(argv):
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--mutable-checkout', required=True)
    args = a.parse_args(argv)
    wt = pathlib.Path(args.mutable_checkout).resolve()
    tool, val = wt / 'tools/negation_substring_markers.py', wt / 'tools/negation_substring_markers_validate.py'

    dirty = subprocess.run(['git', '-C', str(wt), 'status', '--porcelain'],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        print('REFUSED: --mutable-checkout is not clean; Q2 mutates it.\n' + dirty)
        return 2

    out = {'head': subprocess.run(['git', '-C', str(wt), 'rev-parse', 'HEAD'],
                                  capture_output=True, text=True).stdout.strip(),
           'python': sys.version.split()[0], 'q1': {}, 'q2': {}}

    # Q1: the witness and its control differ in one character class and nothing else.
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        cases = [('alpha_then_digit', "'STEP'", "'STEP2 skipped'"),
                 ('alpha_then_alpha_CONTROL', "'BOUNDED'", "'UNBOUNDED skipped'"),
                 ('digit_then_digit_CONTROL', "'LEFTOVER 1'", "'LEFTOVER 12 skipped'")]
        for name, needle, longer in cases:
            f = d / ('%s.py' % name)
            f.write_text(WITNESS % (needle, longer))
            p = subprocess.run([sys.executable, '-I', str(tool), str(f)],
                               capture_output=True, text=True, timeout=300)
            # The substring check the tool exists to police really is satisfied:
            really = eval(needle) in eval(longer)
            out['q1'][name] = {'rc': p.returncode, 'pairs': p.stdout.count('PAIR '),
                               'python_substring_true': really,
                               'result': next((l for l in p.stdout.splitlines()
                                               if l.startswith('RESULT=')), None)}
            print('Q1 %-26s rc=%d pairs=%d python_says_match=%s'
                  % (name, p.returncode, p.stdout.count('PAIR '), really))
            sys.stdout.flush()

    # Q2: each part of the refusal guard, removed on its own.
    src = tool.read_text()
    if src.count(OLD_GUARD) != 1:
        out['q2'] = {'error': 'guard anchor not unique', 'count': src.count(OLD_GUARD)}
        print('Q2 ANCHOR MISSING -- subject moved; arms not run')
    else:
        def run_validator():
            p = subprocess.run([sys.executable, '-I', str(val)], capture_output=True,
                               text=True, cwd=str(wt), timeout=900)
            summary = next((l for l in p.stdout.splitlines() if l.startswith('ARMS')), None)
            failed = [l.split('  ')[0].strip() for l in p.stdout.splitlines()
                      if 'NOT AS PREDICTED' in l]
            return p.returncode, summary, failed

        out['q2']['BASELINE'] = dict(zip(('rc', 'summary', 'failed_arms'), run_validator()))
        print('Q2 BASELINE', json.dumps(out['q2']['BASELINE'], sort_keys=True))
        sys.stdout.flush()
        for name, new, expect in PARTS:
            before = sha(src)
            tool.write_text(src.replace(OLD_GUARD, new, 1))
            assert sha(tool.read_text()) != before, '%s: mutation inert at source' % name
            rc, summary, failed = run_validator()
            tool.write_text(src)
            assert sha(tool.read_text()) == before, '%s: revert failed' % name
            out['q2'][name] = {'rc': rc, 'summary': summary, 'failed_arms': failed,
                               'arm_expected_to_notice': expect,
                               'noticed': rc != 0 and any(expect.split()[0] == f.split()[0] for f in failed)}
            print('Q2 %-22s validator rc=%d %s failed=%s' % (name, rc, summary, failed))
            sys.stdout.flush()

    still = subprocess.run(['git', '-C', str(wt), 'status', '--porcelain'],
                           capture_output=True, text=True).stdout.strip()
    out['checkout_restored'] = (still == '')
    assert out['checkout_restored'], 'checkout left dirty: %s' % still

    print(json.dumps(out, indent=1, sort_keys=True))

    q1 = out['q1']
    miss = (q1['alpha_then_digit']['rc'] == 0 and q1['alpha_then_digit']['python_substring_true']
            and q1['alpha_then_alpha_CONTROL']['rc'] == 1)
    if miss:
        print('FINDING Q1: an alpha needle continued by a digit is not flagged, while the '
              'substring test it polices is satisfied. Its letter-letter control IS flagged, '
              'so the miss is the character class and nothing else.')
    else:
        print('NO FINDING Q1.')
    if out['q2'] and 'error' not in out['q2'] and all(
            v.get('noticed') for k, v in out['q2'].items() if k != 'BASELINE'):
        print('Q2: every part of the refusal guard is independently covered by the validator.')
    return 1 if miss else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
