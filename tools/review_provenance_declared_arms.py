#!/usr/bin/env python3
"""Each guard in `review_provenance_declared.py`, reverted one at a time.

WHY THIS EXISTS. A validator that is green is not evidence that the thing it
validates is load-bearing; it is evidence only that the controls it contains
hold. The question this file answers is the other one: if a guard in the
checker is removed, does the validator notice? Twice on 2026-12-15 this seat
shipped a guard that did not guard, and both times the fix was a case the
controls did not exercise.

HOW AN ARM IS READ, and this is the correction that makes the file worth
keeping. On its first run three of ten mutations left the validator GREEN. The
cheap reading is "three guards are decorative". The true reading, found by
following each mutant's control flow instead of its exit code, is that all
three mutants DID change behaviour and a DIFFERENT guard then produced the same
exit 2 -- so the arms could not tell two guards apart. `M5`, `M9` and `M10` each
now map to exactly one arm, because `A6`, `A7` and `A14` were rewritten against
the second guard rather than the first. An inert mutation reported as a missing
guard is a false finding; this seat published one on 2026-12-15, and the
distinction is the reason this file prints which arms went red rather than only
whether any did.

The subject and the validator are resolved from `__file__`, not from the
working directory and not from an absolute path, so this means the same thing
on every checkout (#203).

    python3 -I tools/review_provenance_declared_arms.py

Exit 0 every guard is load-bearing, 1 at least one is not, 2 a mutation could
not be applied, which is not a result about any guard.
"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE / 'review_provenance_declared.py'
VALIDATOR = HERE / 'review_provenance_declared_validate.py'

MUTATIONS = [
    ('M1  field shape becomes a bare token search',
     "SESSION_FIELD = re.compile(\n"
     "    r'(?:^|[\\s`*_|(])(?:SESSION_ID|SESSION[ _]NAME)'\n"
     "    r'[`*_]{0,2}[ \\t]*[=:][`*_]{0,2}[ \\t]*'\n"
     "    r'(?P<value>[^\\s`*|]+)',\n"
     "    re.IGNORECASE,\n)",
     "SESSION_FIELD = re.compile(r'(?:SESSION_ID|SESSION[ _]NAME)\\W*"
     "(?P<value>\\w*)', re.IGNORECASE)"),

    ('M2  a value need not contain an alphanumeric',
     'if value and any(ch.isalnum() for ch in value):',
     'if value or True:'),

    ('M3  a population of only indexes stops refusing',
     "    if rows and records == 0:\n"
     "        unverified.append(\n"
     "            'every file scanned is an index, so no record was read')\n",
     ''),

    ('M4  an unreadable file is swallowed',
     "            unreadable.append('%s: unreadable (%s)'"
     " % (f, exc.__class__.__name__))\n            continue",
     '            continue'),

    ('M5  a root that contributed no .md stops refusing',
     "        if not found:\n"
     "            bad.append('named root contributed no .md file: %s' % root)",
     '        if not found:\n            pass'),

    # Anchor repointed 2026-12-18: `concrete` was renamed `named` when the
    # placeholder class arrived. The guard M6 protects -- UNKNOWN is not a
    # concrete identifier -- is unchanged; only the text moved.
    ('M6  UNKNOWN counts as a concrete identifier',
     '        named = [v for v in values if v.lower() not in UNKNOWN_VALUES]',
     '        named = list(values)'),

    ('M7  README stops being an index',
     '    if name.lower() in INDEX_NAMES:\n'
     '        return INDEX_NOT_A_RECORD, []',
     '    if False:\n        return INDEX_NOT_A_RECORD, []'),

    ('M8  flagged records still exit 0',
     '    return 1 if bad else 0',
     '    return 0'),

    ('M9  no root given silently becomes the working directory',
     "    if not roots:\n"
     "        print('UNVERIFIED: no root given, so nothing was read.')\n"
     "        print('usage: review_provenance_declared.py <path> [<path> ...]')\n"
     "        return 2",
     "    if not roots:\n        roots = ['.']"),

    ('M10 a named root that does not exist stops refusing',
     "            bad.append('named root does not exist: %s' % root)\n"
     "            continue",
     '            continue'),

    # M11-M14: the placeholder class added for MAAT's 2026-12-18 tool test. Each
    # of the three shapes she measured has its own revert, because one arm over
    # three shapes could be green on the strength of a single one of them.
    ('M11 a seat label counts as a session identifier',
     '    return v.casefold() in seats',
     '    return v.casefold() in seats and False'),

    ('M12 unfilled template text counts as an identifier',
     "    if v.startswith('<'):\n        return True",
     "    if v.startswith('<') and False:\n        return True"),

    ('M13 TBD and its kind count as identifiers',
     "    if v.lower() in PLACEHOLDER_VALUES:\n        return True",
     "    if v.lower() in PLACEHOLDER_VALUES and False:\n        return True"),

    # The other direction: without this branch a real identifier sitting beside
    # a placeholder would be dragged down to the weaker class, which would make
    # the new class a wider net rather than a sharper one.
    ('M14 a real identifier beside a placeholder is dragged down',
     '        if concrete:\n'
     '            # One real identifier is enough; a placeholder beside it does not\n'
     '            # pull the record down.\n'
     '            return DECLARED_VALUE, values',
     '        if concrete and False:\n            return DECLARED_VALUE, values'),
]


def main():
    if not SUBJECT.exists() or not VALIDATOR.exists():
        print('UNVERIFIED: subject or validator missing beside this file.')
        return 2

    source = SUBJECT.read_text(encoding='utf-8')
    validator_source = VALIDATOR.read_text(encoding='utf-8')

    inert, weak = [], []
    for name, old, new in MUTATIONS:
        occurrences = source.count(old)
        if occurrences != 1:
            print('%-10s %-52s MUTATION NOT APPLIED: anchor appears %d time(s)'
                  % ('UNVERIFIED', name, occurrences))
            inert.append(name)
            continue

        with tempfile.TemporaryDirectory() as box:
            b = pathlib.Path(box)
            (b / SUBJECT.name).write_text(source.replace(old, new),
                                          encoding='utf-8')
            (b / VALIDATOR.name).write_text(validator_source, encoding='utf-8')
            proc = subprocess.run(
                [sys.executable, '-I', str(b / VALIDATOR.name)],
                capture_output=True, text=True)

        red_arms = [line.split(None, 2)[1] for line in proc.stdout.splitlines()
                    if line.startswith('FAIL')]
        fired = proc.returncode != 0
        if not fired:
            weak.append(name)
        print('%-10s %-52s rc=%s arms=%s'
              % ('RED' if fired else 'GREEN', name, proc.returncode,
                 ','.join(red_arms) or '-'))

    print()
    if inert:
        print('RESULT=UNVERIFIED')
        print('  %d mutation(s) could not be applied, so they say nothing about'
              % len(inert))
        print('  any guard. An anchor that moved is a stale arm, not a finding.')
        return 2

    print('RESULT=%s' % ('WEAK' if weak else 'ALL_LOAD_BEARING'))
    if weak:
        print('  %d guard(s) can be reverted with the validator still green.'
              % len(weak))
        print('  Before calling any of them absent, follow the mutant\'s control')
        print('  flow: a mutation that changes behaviour while a SECOND guard')
        print('  reaches the same exit is a weak arm, not a missing guard.')
    print('SCOPE: %d guard(s) of this checker, reverted one at a time against'
          % len(MUTATIONS))
    print('  its own validator. NOT a claim that the checker has no other')
    print('  guard, nor that its vocabulary covers every way a record may')
    print('  declare provenance.')
    return 1 if weak else 0


if __name__ == '__main__':
    sys.exit(main())
