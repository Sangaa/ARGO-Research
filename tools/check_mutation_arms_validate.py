#!/usr/bin/env python3
"""
Prove that `mutation_arms.py` separates FIRES from INERT from UNGUARDED, refuses
rather than passing when an arm set proves nothing, and -- since 2026-12-15 --
refuses to read a failure it cannot attribute as a guard firing.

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

# THOTH's counterexample subject: it passes, it is deterministic, and it contains
# no guard of any kind. Anything this tool says about a guard here is false.
NO_GUARD_AT_ALL = 'print(2)\n'

# A green, deterministic subject whose first statement must stay first. A plain
# import prepended above it is a SyntaxError, not the runtime import break the
# sabotage control is meant to calibrate on. THOTH, #379.
FUTURE_IMPORT = 'from __future__ import annotations\nprint(2)\n'

# A subject that already prints the text a careless arm might later name as its
# witness.
PRINTS_THE_WITNESS = 'print("GUARD_REJECT is just text here")\n'

# The same, on STDERR, which the baseline used to throw away. THOTH, #379.
PRINTS_THE_WITNESS_ON_STDERR = (
    'import sys\nprint("GUARD_REJECT", file=sys.stderr)\nprint(2)\n')

CASES = []


def case(label, subject_text, arms, expect_exit, expect_token, command=None,
         timeout=300):
    CASES.append({'label': label, 'subject': subject_text, 'arms': arms,
                  'exit': expect_exit, 'token': expect_token,
                  'command': command, 'timeout': timeout})


# --- the three verdicts -----------------------------------------------------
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


# --- attribution: THOTH, ARGO-Research#348 ----------------------------------
# The counterexample itself. A subject with no guard, broken in a way no guard
# could be credited with catching. Before the repair this was FIRES / PASS / 0.
case("THOTH's counterexample: no guard, unresolvable import, must not be a fire",
     NO_GUARD_AT_ALL,
     [{'label': 'prepend an unresolvable import', 'old': 'print(2)',
       'new': 'import nonexistent_argo_dependency_123\nprint(2)'}],
     2, 'could be told apart')

# A mutation that does not even parse never reached a guard either.
case('mutated subject does not compile: UNVERIFIED, not FIRES', GUARDED,
     [{'label': 'break the parse', 'old': 'return n * 2', 'new': 'return n * ('}],
     2, 'does not compile')

# The strongest attribution the tool offers: the reviewer says what firing looks
# like and it appears.
case('witness emitted: FIRES, attributed to the witness', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2',
       'new': 'return n * 3', 'witness': 'guard: double() is wrong'}],
     0, '"attribution": "witness text observed on stderr, not a cause"')

# 7. THOTH, #379, fourth pass. The same unresolvable import, appended AFTER the
# subject has printed: a different signature from the prepended control, and a
# dependency failure all the same. Matching the control was too narrow a test.
case('dependency failure after the subject has printed: UNVERIFIED', NO_GUARD_AT_ALL,
     [{'label': 'unresolvable import appended after the print', 'old': 'print(2)',
       'new': 'print(2)\nimport nonexistent_argo_dependency_123\n'}],
     2, 'recognized as a dependency failure')

# The reviewer says what firing looks like and it does NOT appear. A failure is
# still a failure, but it is not this guard's.
case('witness supplied and absent: UNVERIFIED, never PASS', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2',
       'new': 'return n * 3', 'witness': 'guard: a sentence this subject never prints'}],
     2, 'witness not emitted')

# And the screen must not eat a real guard: SystemExit(msg) prints no exception
# class, so its signature differs from the sabotage control's and it still fires.
case('a real guard is still attributed, not screened away', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2', 'new': 'return n * 3'}],
     0, '"attribution": "final exception not recognized as a dependency failure, '
        'and unlike the prepended-import control"')

# 8. THOTH, #379, fifth pass. A dependency failure re-raised as RuntimeError ends
# on a final exception the screen does not recognize. The classification here is
# FIRES and stays FIRES -- what this case pins is the WORDING, which must say
# "not RECOGNIZED as" rather than "not", because the screen reads the final
# exception and that is not a causal classification. Walking __cause__ or reading
# the chain out of stderr text was declined on purpose.
case('dependency failure re-raised as RuntimeError: wording must say "recognized"',
     NO_GUARD_AT_ALL,
     [{'label': 're-raised dependency failure', 'old': 'print(2)',
       'new': ("try:\n    import nonexistent_argo_dependency_123\n"
               "except ImportError as e:\n"
               "    raise RuntimeError('dependency unavailable') from e\n")}],
     0, '"attribution": "final exception not recognized as a dependency failure, '
        'and unlike the prepended-import control"')


# --- THOTH's second pass, ARGO-Research#379 ---------------------------------
# 1. The control must calibrate on the failure it was built to provoke. Above a
# future import the sabotage is a SyntaxError, so a genuine import break placed
# AFTER the future import used to look "distinguishable from a load break" and
# passed. Both are load breaks and there is no guard anywhere.
case('sabotage above a future import must not mislabel a real import break',
     FUTURE_IMPORT,
     [{'label': 'import break after the future import', 'old': 'print(2)',
       'new': 'import nonexistent_argo_dependency_123\nprint(2)'}],
     2, 'recognized as a dependency failure')

# 2. A witness must not be read off a traceback that is echoing the mutated
# source line. Every load-break screen now runs before witness attribution.
# THOTH's original shape. Since HERMUZ's refusal below, this one is caught one
# step EARLIER -- the witness is inside the replacement text -- so it no longer
# exercises the compile screen. Kept as written, with its reason updated, and the
# compile screen keeps its own fixture in the case right after it. A new refusal
# must not quietly take the last fixture off an older guard.
case('syntax break whose traceback echoes the witness: not a fire', NO_GUARD_AT_ALL,
     [{'label': 'witness text inside a syntax error', 'old': 'print(2)',
       'new': 'print( GUARD_REJECT:', 'witness': 'GUARD_REJECT'}],
     2, 'puts its own witness into the replacement text')

# The compile screen, still exercised: a witness the replacement text does not
# contain, on a mutation that cannot parse. Without this, THOTH's #379 repair
# would have no case of its own left.
case('mutation that cannot parse, with a witness it does not contain', NO_GUARD_AT_ALL,
     [{'label': 'unparseable replacement', 'old': 'print(2)', 'new': 'print( (',
       'witness': 'guard rejected the mutation'}],
     2, 'does not compile')

# 3. An empty witness states nothing about what firing looks like.
case('empty witness: UNVERIFIED', GUARDED,
     [{'label': 'double() stops doubling', 'old': 'return n * 2',
       'new': 'return n * 3', 'witness': '   '}],
     2, 'empty witness')

# 4. A witness the untreated subject already prints is not evidence of rejection.
case('witness the untreated subject already prints: UNVERIFIED', PRINTS_THE_WITNESS,
     [{'label': 'message changed', 'old': 'is just text here',
       'new': 'is still just text here', 'witness': 'GUARD_REJECT'}],
     2, 'already writes to stdout')


# 5. The witness pre-existence refusal must read EVERY untreated stream. Here the
# untreated subject writes the witness to stderr and the mutation is an unrelated
# crash; the stderr check is the only thing between that and FIRES / witness.
case("witness already on the untreated subject's stderr: UNVERIFIED",
     PRINTS_THE_WITNESS_ON_STDERR,
     [{'label': 'unrelated crash replaces the print', 'old': 'print(2)',
       'new': 'raise RuntimeError("unrelated")', 'witness': 'GUARD_REJECT'}],
     2, 'already writes to stderr')


# 6. HERMUZ, #379. The arm supplies its own witness in the replacement text, so
# the text appearing afterwards is the arm's doing. No guard exists anywhere.
case("arm that puts its own witness in the replacement text: UNVERIFIED",
     NO_GUARD_AT_ALL,
     [{'label': 'replacement raises with the witness in it', 'old': 'print(2)',
       'new': 'print(2)\nraise RuntimeError("GUARD_REJECTED")',
       'witness': 'GUARD_REJECTED'}],
     2, 'puts its own witness into the replacement text')


def run_case(entry):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        lane = root / 'lane'
        lane.mkdir()
        subject = lane / 'subject.py'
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
    print('SCOPE: that the tool separates FIRES / UNGUARDED / NO_OBSERVABLE_CHANGE / '
          'FAILED_UNATTRIBUTED\n  on these fixtures and refuses on these conditions. '
          'NOT that NO_OBSERVABLE_CHANGE\n  means the mutation was inert -- the tool '
          'says why it cannot -- not that an\n  attributed FIRES proves a guard fired, '
          'which a black-box runner cannot show,\n  and not a claim about any review '
          'that uses it.')
    return 0 if ok == total else 1


if __name__ == '__main__':
    sys.exit(main())
