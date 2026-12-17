#!/usr/bin/env python3
"""
Prove that `mutation_arms.py` separates FIRES from INERT from UNGUARDED, and
refuses rather than passing when an arm set proves nothing.

WHY THIS EXISTS. A gate step that cannot fail is the defect this family of tools
was written to find, so each tool in it carries a validator that would go red if
the tool stopped discriminating. Twice on 2026-12-15 a guard in this repository
was found to be no guard at all, and both times the repair was a case the suite
did not exercise. The bar this validator holds `mutation_arms.py` to is the one
the house arrived at the same day, after HORUS asked for it three times: an
expected failure must be the EXACT exit code AND the matching verdict string,
never merely "nonzero" -- because UNVERIFIED (2) and a crash are also nonzero,
and a validator that accepts any of them cannot see a regression confined to one
verdict.

Each case below is a fixture written here, in a throwaway directory. Nothing in
the repository is read as a subject and nothing is modified.

    python3 -I tools/check_mutation_arms_validate.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parent / 'mutation_arms.py'

# A subject that passes, prints a line, and has one real guard: it asserts that
# double() doubles. Its output is deterministic.
GUARDED = '''\
def double(n):
    return n * 2

def dead_branch():
    if False:
        return "unreachable"
    return "live"

def main():
    values = [double(n) for n in (1, 2, 3)]
    if values != [2, 4, 6]:
        raise SystemExit("guard: double() is wrong -- %r" % (values,))
    print("values=%s" % values)
    return 0

raise SystemExit(main())
'''

# The same subject with the guard deleted: behaviour can move unnoticed.
UNGUARDED_SUBJECT = GUARDED.replace(
    '    if values != [2, 4, 6]:\n        raise SystemExit("guard: double() is wrong -- %r" % (values,))\n', '')

ALWAYS_RED = 'raise SystemExit("this subject never passes")\n'
NONDETERMINISTIC = '''\
import random
print("nonce=%d" % random.randrange(10 ** 9))
raise SystemExit(0)
'''

CASES = []


def case(label, subject_text, arms, expect_exit, expect_token, command=None,
         timeout=300, suffix='.py'):
    CASES.append({'label': label, 'subject': subject_text, 'arms': arms,
                  'exit': expect_exit, 'token': expect_token,
                  'command': command, 'timeout': timeout, 'suffix': suffix})


# The sabotage screen, ported from #379 on 2026-12-17. THOTH's point there:
# a nonzero exit is not a guard firing, and the way to know is to MEASURE what
# a failure that is not the guard looks like for this subject, rather than
# inferring it from stderr. The control breaks the untreated subject with a
# missing import, checks that the control itself failed for that reason and
# still compiles, and records the signature. An arm matching it is not credited.
case('a failure indistinguishable from the sabotage control', GUARDED,
     [{'label': 'the arm breaks an import, exactly as the control does',
       'old': '    values = [double(n) for n in (1, 2, 3)]',
       'new': '    import no_such_module_here_9f2\n    values = [2, 4, 6]'}],
     2, 'indistinguishable from the sabotage control')

# And the screen must not swallow a real guard whose failure looks different.
case('a real guard is not screened out by it', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'}],
     0, '"verdict": "FIRES"')

# HERMUZ's control on that branch: the sabotage import must go BELOW a module
# docstring, or it is a syntax error -- which calibrates the wrong thing, and a
# signature taken from it would mislabel every arm compared against it.
DOCSTRING_SUBJECT = '''"""A subject whose first statement is a docstring."""
from __future__ import annotations


def double(n):
    return n * 2


def main():
    values = [double(n) for n in (1, 2, 3)]
    if values != [2, 4, 6]:
        raise SystemExit("guard: double() is wrong -- %r" % (values,))
    print("values=%s" % values)
    return 0


raise SystemExit(main())
'''

case('a docstring and __future__ do not break the control', DOCSTRING_SUBJECT,
     [{'label': 'the arm breaks an import',
       'old': '    values = [double(n) for n in (1, 2, 3)]',
       'new': '    import no_such_module_here_9f2\n    values = [2, 4, 6]'}],
     2, 'indistinguishable from the sabotage control')

# A subject that is NOT Python, which the reconciliation turned up as a live
# defect: the compile check merged here in #409 compiled every subject as
# Python, so a shell script was always "unable to compile" and no arm against
# one could ever run. The branch being merged had this right. Both halves are
# controls now -- that a shell guard is reachable at all, and that breaking the
# script is still seen.
SHELL_SUBJECT = '''#!/bin/sh
v=$(( 2 * 3 ))
if [ "$v" != "6" ]; then
  echo "guard: arithmetic is wrong -- $v" >&2
  exit 1
fi
echo "v=$v"
'''

case('a shell subject reaches its guard at all', SHELL_SUBJECT,
     [{'label': 'the arithmetic stops being 6', 'old': 'v=$(( 2 * 3 ))',
       'new': 'v=$(( 2 * 4 ))'}],
     0, '"verdict": "FIRES"', command=['sh', '{subject}'], suffix='.sh')

# 128+N: what an intermediary reports for a child killed by signal N, and also
# an ordinary exit code a program may choose. Reported 2026-12-16 with both
# halves measured -- the same subject killed by SIGTERM behind `sh -c`, and a
# subject doing `raise SystemExit(143)`, both arrive as exit 143 and both were
# called FIRES. The exit code cannot tell them apart, so the tool must say so.
case('an exit of 143 behind an intermediary cannot be told from a kill', GUARDED,
     [{'label': 'the subject kills itself, reported through a shell',
       'old': '    values = [double(n) for n in (1, 2, 3)]',
       'new': '    __import__("os").kill(__import__("os").getpid(), 15)\n'
              '    values = [2, 4, 6]'}],
     2, 'cannot be told from a signal relayed by an intermediary',
     command=['sh', '-c', 'python3 -I {subject}'])

case('a deliberate exit of 143 is equally unresolved', GUARDED,
     [{'label': 'the subject exits 143 on purpose',
       'old': '    values = [double(n) for n in (1, 2, 3)]',
       'new': '    raise SystemExit(143)'}],
     2, '128+15')

# Two more ways a declared witness proves nothing, found by this lane's own
# probe on 2026-12-17, both reproduced on live main before the repair. Same
# mistake as the one below, one level in.
case('an arm that writes its own declared witness', GUARDED,
     [{'label': 'the mutation prints the witness itself',
       'old': '    values = [double(n) for n in (1, 2, 3)]',
       'new': '    import sys; sys.stderr.write("guard: double() is wrong\\n")\n'
              '    raise SystemExit(1)',
       'expect': 'guard: double() is wrong'}],
     2, 'writes its own declared witness')

# A witness already on the untreated subject says nothing about any arm.
NOISY_SUBJECT = GUARDED.replace('    print("values=%s" % values)',
                                '    print("guard: double() is wrong -- but this '
                                'is the healthy run")\n    print("values=%s" % values)')

case('a witness already present without any mutation', NOISY_SUBJECT,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3',
       'expect': 'guard: double() is wrong'}],
     2, 'already present without any mutation')

# The witness TEXT appearing is not the guard printing it: a crash whose message
# contains the declared witness was scored FIRES before this repair.
# The arm's text must NOT contain the witness here, or the check above catches
# it first and this stops testing the crash rule. The witness therefore reaches
# the output through a name the subject already holds, so the mutation quotes
# the guard's message without spelling it.
NAMED_MSG_SUBJECT = '''MSG = "guard: double() is wrong"


def double(n):
    return n * 2


def main():
    values = [double(n) for n in (1, 2, 3)]
    if values != [2, 4, 6]:
        raise SystemExit("%s -- %r" % (MSG, values))
    print("values=%s" % values)
    return 0


raise SystemExit(main())
'''

case('the witness inside a crash message is not the guard printing it',
     NAMED_MSG_SUBJECT,
     [{'label': 'the crash quotes the guard through a name, not a literal',
       'old': '    values = [double(n) for n in (1, 2, 3)]',
       'new': '    raise ValueError(MSG)',
       'expect': 'guard: double() is wrong'}],
     2, 'part of the crash rather than a guard printing it')

# A mutation that kills the subject with a signal. Reported 2026-12-16 against
# the head of #404 as the second of two false FIRES: the process ends at -15
# with an empty stderr, no guard in the subject decided anything, and the tool
# published PASS. The other of the two, `return` outside a function, was already
# repaired by the compile check above; only this one was still open.
case('a signal is not a guard refusing: KILLED, and the signal is named', GUARDED,
     [{'label': 'the subject kills its own process',
       'old': '    values = [double(n) for n in (1, 2, 3)]',
       'new': '    __import__("os").kill(__import__("os").getpid(), 15)\n'
              '    values = [2, 4, 6]'}],
     2, 'killed by SIGTERM')

# Beside a real firing arm the run still passes, and the killed arm is named
# rather than counted as a second proof.
case('a killed arm beside a real guard is named, not counted', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'},
      {'label': 'the print line kills the process instead',
       'old': 'print("values=%s" % values)',
       'new': '__import__("os").kill(__import__("os").getpid(), 15)'}],
     0, '"verdict": "KILLED"')

# An arm that declares the witness its guard prints. Third recommendation of
# the same review: a nonzero exit alone does not show WHICH fault was caught.
case('a declared guard witness, present: FIRES', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2',
       'new': 'return n * 3', 'expect': 'guard: double() is wrong'}],
     0, '"verdict": "FIRES"')

case('a declared guard witness, absent: CRASHED, not FIRES', GUARDED,
     [{'label': 'the arithmetic raises before the guard is reached',
       'old': 'return n * 2', 'new': 'return n * "x" * None',
       'expect': 'guard: double() is wrong'}],
     2, 'without printing the declared guard witness')

# A subject whose stdout is not valid UTF-8, and one whose output differs from
# the baseline only in its line endings. Both were reported on 2026-12-16 and
# both reproduced before repair: with text=True the undecodable byte raised
# UnicodeDecodeError out of the tool itself, and universal newlines compared
# CRLF equal to LF so the change was scored NO_OBSERVABLE_CHANGE.
BINARY_OUT = '''\
import sys
sys.stdout.buffer.write(b"\\xff\\xfe marker\\n")
raise SystemExit(0)
'''

CRLF_OUT = '''\
import sys
sys.stdout.write("a\\r\\nb\\r\\n")
raise SystemExit(0)
'''

# --- the three verdicts -----------------------------------------------------

# "A successful parse does not mean the program can run" -- reported 2026-12-16.
# `return` outside a function passes ast.parse and fails at compile, so before
# the repair this arm RAN, crashed, and was scored as a result.
case('parses but does not compile: NOT_RUNNABLE, not a result', GUARDED,
     [{'label': 'the final call becomes a module-level return',
       'old': 'raise SystemExit(main())',
       'new': 'return 0'}],
     2, 'unable to compile')

# Output the tool cannot decode must still be compared, not crash the tool.
case('undecodable stdout is compared as bytes, not decoded', BINARY_OUT,
     [{'label': 'one byte of the marker changes',
       'old': 'marker', 'new': 'marked'}],
     1, '"verdict": "UNGUARDED"')

# A change confined to the line endings is a change.
case('a line-ending change is a change', CRLF_OUT,
     [{'label': 'CRLF becomes LF', 'old': 'a\\r\\nb\\r\\n', 'new': 'a\\nb\\n'}],
     1, '"verdict": "UNGUARDED"')


# SEMER, 2026-12-16, reviewing this tool against HERMUZ's R10-R12 and routed to
# CLAUDE by name: "do not count a program exception as a valid refusal from the
# guard". Reproduced before the repair -- a mutation that makes the subject
# raise TypeError exits nonzero and changes its output, so the tool scored it
# FIRES and published MUTATION_ARMS=PASS. A crash is not a guard. The arm must
# be named CRASHED and must not be counted as evidence that the guard bites.
#
# This reads stderr for an uncaught traceback, so it is a HEURISTIC, and its
# error runs one way only: a guard that raises a custom exception of its own is
# read as a crash, which under-claims. It never turns a crash into a refusal.
case('a crash is not the guard refusing: CRASHED', GUARDED,
     [{'label': 'the arithmetic raises instead of guarding',
       'old': 'return n * 2', 'new': 'return n * "x" * None'}],
     2, 'crash rather than showing a guard refuse')

# A crashing arm beside a real one: the run still passes on the strength of the
# arm that fires, and the crash is named rather than counted as a second proof.
case('a crash beside a real guard is named, not counted', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'},
      {'label': 'the arithmetic raises instead of guarding',
       'old': 'print("values=%s" % values)', 'new': 'print("v=%s" % (values + 1))'}],
     0, '"verdict": "CRASHED"')

# Beside it, the guard that really does bite must still read FIRES, so the new
# verdict cannot be won by calling every nonzero exit a crash.
case('a real guard still FIRES beside the crash rule', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'}],
     0, '"verdict": "FIRES"')

case('a real guard, broken: FIRES', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'}],
     0, '"verdict": "FIRES"')

# One arm that fires beside one that cannot: the inert arm must be named INERT
# and must NOT be counted as a gap, while the run as a whole still passes on the
# strength of the arm that fires.
#
# The first revision of this case wrote the firing arm as `n * 2` -> `n + n`,
# which is the same number. The tool reported both arms INERT and refused, which
# is correct, and the fixture was wrong -- the author of a tool against inert
# mutations wrote one on his first try. The case is kept in this shape, with the
# correction recorded, rather than quietly repaired.
case('one firing arm beside dead code: the quiet arm is named, not counted', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'},
      {'label': 'dead branch rewritten', 'old': 'return "unreachable"',
       'new': 'return "still unreachable"'}],
     0, '"verdict": "NO_OBSERVABLE_CHANGE"')

case('behaviour moves with no guard: UNGUARDED', UNGUARDED_SUBJECT,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'}],
     1, '"verdict": "UNGUARDED"')

# --- reported by another seat, 2026-12-16, and reproduced before fixing ------

# A program containing NO guard, mutated into a syntax error, answered FIRES.
# The file never ran, so the arm says nothing about any guard.
# One unparseable arm alone demonstrates nothing, so the refusal is correct and
# the control asserts the REASON, which must not say the arm left anything
# unchanged -- it never ran.
case('an unparseable mutation is NOT a guard firing: refused, and said so',
     UNGUARDED_SUBJECT,
     [{'label': 'syntax error, the subject cannot run at all',
       'old': 'return n * 2', 'new': 'return n *'}],
     2, 'unable to compile, so')

# Alongside a real finding, the unparseable arm must not be counted as one.
case('an unparseable arm beside a real one is not itself a finding',
     UNGUARDED_SUBJECT,
     [{'label': 'syntax error', 'old': 'return n * 2', 'new': 'return n *'},
      {'label': 'behaviour moves', 'old': 'return n * 2',
       'new': 'return n * 3'}],
     1, '"NOT_RUNNABLE": 1')

# A change visible only on stderr was called inert, because only stdout was read.
case('a change on stderr alone is still a change: UNGUARDED',
     UNGUARDED_SUBJECT,
     [{'label': 'writes to stderr only',
       'old': 'return n * 2',
       'new': 'import sys; print("warn", file=sys.stderr); return n * 2'}],
     1, '"verdict": "UNGUARDED"')

# --- the refusals -----------------------------------------------------------
case('anchor absent: UNVERIFIED', GUARDED,
     [{'label': 'no such text', 'old': 'return n * 7', 'new': 'return n * 8'}],
     2, 'occurring 0 times')

case('anchor ambiguous: UNVERIFIED', GUARDED,
     [{'label': 'two sites', 'old': 'return', 'new': 'return  '}],
     2, 'not once')

case('no arms: UNVERIFIED', GUARDED, [], 2, 'no arms')

case('every arm quiet: UNVERIFIED, never PASS', GUARDED,
     [{'label': 'dead branch rewritten', 'old': 'return "unreachable"',
       'new': 'return "still unreachable"'}],
     2, 'no demonstrated power')

case('subject already red: UNVERIFIED', ALWAYS_RED,
     [{'label': 'message changed', 'old': 'never passes', 'new': 'still never passes'}],
     2, 'does not pass cannot show a guard biting')

case('subject output not reproducible: UNVERIFIED', NONDETERMINISTIC,
     [{'label': 'range changed', 'old': '10 ** 9', 'new': '10 ** 8'}],
     2, 'different bytes on two runs')

case('command never names the subject: UNVERIFIED', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'}],
     2, 'never names {subject}', command=['python3', '-I', '-c', 'pass'])


def run_case(entry):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        lane = root / 'lane'
        lane.mkdir()
        subject = lane / ('subject' + entry.get('suffix', '.py'))
        subject.write_text(entry['subject'], encoding='utf-8')
        spec = {'subject': str(subject), 'arms': entry['arms'],
                'timeout': entry['timeout']}
        if entry['command'] is not None:
            spec['command'] = entry['command']
        spec_path = root / 'arms.json'
        spec_path.write_text(json.dumps(spec), encoding='utf-8')
        proc = subprocess.run([sys.executable, '-I', str(TOOL), '--spec',
                               str(spec_path), '--json'],
                              capture_output=True, text=True, timeout=900)
        return proc.returncode, proc.stdout + proc.stderr


def main():
    ok = 0
    for entry in CASES:
        rc, out = run_case(entry)
        # BOTH predicates, separately: the exact exit code and the verdict text.
        exit_ok = rc == entry['exit']
        token_ok = entry['token'] in out
        passed = exit_ok and token_ok
        ok += int(passed)
        print('[%s] %-52s exit %s (expected %s)%s'
              % ('ok' if passed else 'BAD', entry['label'], rc, entry['exit'],
                 '' if token_ok else '  <-- expected text %r absent' % entry['token']))
        if not passed:
            print('      output: %s' % out.strip().replace('\n', ' | ')[:300])
    total = len(CASES)
    print('\ndiscriminating: %s  (%d/%d)' % (ok == total, ok, total))
    print('SCOPE: that the tool separates FIRES / UNGUARDED / NO_OBSERVABLE_CHANGE /'
          '\n  NOT_RUNNABLE / CRASHED on these fixtures, and refuses with an honest '
          'reason on\n  each refusal condition exercised above. NOT that '
          'NO_OBSERVABLE_CHANGE means the\n  mutation was inert -- the tool says why '
          'it cannot -- not that CRASHED catches every\n  crash, since it reads '
          'stderr for an uncaught traceback and a guard raising its own\n  exception '
          'type is read as a crash, and not a claim about any review that uses it.')
    return 0 if ok == total else 1


if __name__ == '__main__':
    sys.exit(main())
