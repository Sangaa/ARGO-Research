#!/usr/bin/env python3
"""Make `rebuild_pinned_package.py --self-test` prove that it can fail.

WHY THIS FILE EXISTS, and why it is not a copy of that self-test. The subject
already carries eight arms behind `--self-test`, and `.github/workflows/tests.yml`
runs them on every push. They are good arms -- one of them exists because the
Codex reviewer on #692 found a pin name `zipfile.writestr` truncates at a NUL,
which the tool's author had called unreachable. What they cannot do is the one
thing an external file can: an arm that lives inside the subject is edited by
the same change that edits the guard it watches, so a weakened guard and a
weakened arm land together and the suite still prints `SELF_TEST=PASS`. The
census in `tools/unrun_checkers.py` says the same thing from the other side --
it does not count a tool whose arms hide behind its own flag, and the workflow
records that gap in a comment rather than closing it.

So this file does not re-assert the subject's verdicts. It breaks the subject,
one guard at a time, and requires the subject's own suite to NOTICE. A guard
whose removal the suite does not notice is an unarmed guard, whatever the suite
prints when nothing is wrong.

HOW A MUTATION IS MADE, and the rule it obeys. Each weakening appends ` and
False` to one condition, so the statement still parses, the indentation is
untouched, and only that guard's truth changes. Replacing a condition with
`if False:` or cutting the block would measure a broken file instead of a
guard -- an error this house has made and recorded. The unmutated baseline is
run first in the same layout, and nothing is scored unless it reproduces.

    python3 -I tools/rebuild_pinned_package_validate.py

Exit 0 every guard is armed, 1 at least one is not, 2 UNVERIFIED -- the subject
is absent, or its baseline did not reproduce, so nothing was measured. Silence
about an unread subject is not a pass.
"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE / 'rebuild_pinned_package.py'

# (name, the exact line to weaken, what the suite stops being able to tell)
MUTATIONS = [
    ('the harness-could-not-be-read gate',
     '    if error:',
     'a harness that is missing, unparsable or declares no PINS would pass'),
    ('the pin-absent-from-the-repository gate',
     '        if err:',
     'a pin no object in the repository resolves would pass'),
    ('the zip-members-match-the-pins gate',
     '        if written != sorted(members):',
     'a zip whose members are not the pins asked for would pass'),
    ('the written-bytes-hash-back gate',
     '            if got != pin:',
     'bytes that do not hash to the pin they were written for would pass'),
]


def run(path, cwd=None):
    return subprocess.run([sys.executable, '-I', str(path), '--self-test'],
                          capture_output=True, text=True, timeout=600, cwd=cwd)


def main():
    if not SUBJECT.exists():
        print('UNVERIFIED: subject %s is absent, so nothing was validated.' % SUBJECT)
        return 2

    source = SUBJECT.read_text(encoding='utf-8')

    print('== baseline: the unmutated suite in this layout ==')
    base = run(SUBJECT)
    if base.returncode != 0 or 'SELF_TEST=PASS' not in base.stdout:
        print('UNVERIFIED: the subject\'s own suite does not pass unmutated '
              '(exit %d). A red here is not a guard being noticed, so no '
              'mutation is scored.' % base.returncode)
        print(base.stdout[-2000:])
        return 2
    print('ok    SELF_TEST=PASS, exit 0 -- mutations are measured against this')

    missing_anchor, unarmed = [], []
    tmp = pathlib.Path(tempfile.mkdtemp())

    print()
    print('== each guard, weakened one at a time ==')
    for name, line, consequence in MUTATIONS:
        if source.count(line + '\n') != 1:
            missing_anchor.append(name)
            print('FAIL  %-44s anchor %r is not in the subject exactly once'
                  % (name, line.strip()))
            continue
        mutant = tmp / ('mutant_%d.py' % len(list(tmp.iterdir())))
        mutant.write_text(
            source.replace(line + '\n', line[:-1] + ' and False:\n', 1),
            encoding='utf-8')
        r = run(mutant)
        noticed = r.returncode != 0 and 'SELF_TEST=PASS' not in r.stdout
        if not noticed:
            unarmed.append(name)
        print('%-5s %-44s weakened -> suite exit %d (%s)'
              % ('ok' if noticed else 'FAIL', name, r.returncode,
                 'noticed' if noticed else 'NOT NOTICED: ' + consequence))

    print()
    if missing_anchor:
        print('UNVERIFIED: %d guard(s) could not be located in the subject, so '
              'they were not measured. The subject changed and this file did '
              'not: %s' % (len(missing_anchor), ', '.join(missing_anchor)))
        return 2
    if unarmed:
        print('RESULT=UNARMED: %d of %d guard(s) can be removed without the '
              "subject's own suite failing: %s"
              % (len(unarmed), len(MUTATIONS), ', '.join(unarmed)))
        return 1
    print('RESULT=ARMED over the %d guard(s) scanned.' % len(MUTATIONS))
    print('SCOPE: four conditions in `build`, each weakened with a single '
          '` and False`, one CPython run per mutant. ARMED means the suite '
          'noticed each removal -- NOT that the guard is correct, NOT that the '
          'suite covers guards outside this list, and NOT that the tool '
          'rebuilds any real package correctly.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
