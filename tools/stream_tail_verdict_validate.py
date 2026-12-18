#!/usr/bin/env python3
"""
Control arms for tools/stream_tail_verdict.py.

A gate step that cannot fail is the defect this repository writes validators to
find, so this file does two things. First it runs forty-four arms,
each a fresh one-file git repository with one shape in it, and requires an exit code
AND a named line. Then it MUTATES the subject twenty-seven times, removing one
guarantee each time, and requires the arms resting on that guarantee to go RED. If they stay
green, those arms are decoration, and this file says so and exits 1.

Arm N33 is a regression pin with no discriminating mutation; the comment beside the
mutation list says why, because an arm whose backing cannot be demonstrated should be
labelled, not implied.

Two arms are false-positive controls bought from the repository itself: N3
(`lines[-1]` where `lines` is a literal list -- a word is not a call) and N4 (the
`or`-as-fallback-in-a-message shape at
gold-market/reviews/claude_rev_gold_r02_guard_coverage_20261216_validate.py:117,
which the first revision of the subject reported as a decider).

N10-N18 are four rounds of findings an automated reviewer raised on #525, each
round on the head that fixed the one before; N19 and N20 are the same class as N18,
found here while closing it instead of waiting for a fifth round -- and N21 and N22
are two REGRESSIONS that closing introduced, reported in a fifth round: writing a
name was counted as reading it, and an augmented assignment dropped the target's own
provenance. Round four closed one class and opened two holes, which is the honest
record of it. Every one was reproduced before it was
believed. Five of the eight were a CLEAN verdict printed over a tail that really did
decide; two were a decision invented out of nothing -- from two functions reusing
the name `status`, and from a name rebound to a constant; and N16 contradicted a
guarantee this tool PRINTS, that a tail handed to a caller is never counted clean,
which is worse than an unstated gap.

    python3 -I tools/stream_tail_verdict_validate.py <repo root>

Exit 0 every arm as predicted and both mutations discriminate. 1 otherwise, named.
2 no subject, or no git (no verdict).
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUBJECT = HERE / 'stream_tail_verdict.py'

DECIDE = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = [l for l in p.stderr.splitlines() if l.strip()]
status = lines[-1].strip() if lines else '(none)'
if status != 'OK':
    raise SystemExit(1)
"""
REPORT = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
print('tail was %s' % (lines[-1] if lines else '(none)'))
"""
LITERAL = REPORT + """
fixed = ['a', 'b', 'c']
if fixed[-1] != 'c':
    raise SystemExit(2)
"""
FALLBACK = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
v = None
ok = p.returncode == 0
print('rc=%d %s' % (p.returncode, v or p.stdout.strip().splitlines()[-1] if p.stdout.strip() else None), ok)
"""
ESCAPE = """import subprocess
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = [l for l in r.stderr.splitlines() if l.strip()]
    return r.returncode, (lines[-1] if lines else '(none)')
"""
VIA_LOCAL = """import subprocess
r = subprocess.run(['true'], capture_output=True, text=True)
err = (r.stderr or '').strip()
if err.split('\\n')[-1] == 'boom':
    raise SystemExit(3)
"""
NO_TAIL = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
print(p.stdout)
"""
MULTILINE = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = (
    lines[-1].strip() if lines else '(none)')
if status != 'OK':
    raise SystemExit(1)
"""
# b() READS the name without rebinding it: with the rebinding fix in place, a fixture
# that reassigns `status` is guarded twice over and stops isolating scope at all.
SCOPES = """import subprocess
def a():
    p = subprocess.run(['true'], capture_output=True, text=True)
    lines = p.stderr.splitlines()
    status = lines[-1]
    print(status)

def b():
    if status != 'OK':
        raise SystemExit(1)
"""
ANNOTATED = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines: list = p.stderr.splitlines()
if lines[-1] != 'OK':
    raise SystemExit(1)
"""
REBOUND = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)
status = 'OK'
if status != 'OK':
    raise SystemExit(1)
"""
TWO_TAILS = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
q = subprocess.run(['true'], capture_output=True, text=True)
a = p.stderr.splitlines()
b = q.stdout.splitlines()
if (a[-1]
        == b[-1]):
    raise SystemExit(1)
"""
ALIASED = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
verdict = status
if verdict != 'OK':
    raise SystemExit(1)
"""
YIELDED = """import subprocess
def statuses(p):
    lines = p.stderr.splitlines()
    yield lines[-1]

p = subprocess.run(['true'], capture_output=True, text=True)
if next(statuses(p)) != 'OK':
    raise SystemExit(1)
"""
SELF_REBOUND = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
lines = lines[-1]
if lines != 'OK':
    raise SystemExit(1)
"""
WALRUS = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
print(status := lines[-1])
if status != 'OK':
    raise SystemExit(1)
"""
LOOP_SHADOW = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)
for status in ['OK', 'no']:
    if status != 'OK':
        raise SystemExit(1)
"""
PARAM_SHADOW = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)

def check(status):
    if status != 'OK':
        raise SystemExit(1)
"""
WALRUS_IN_TEST = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)
if (status := 'OK') != 'OK':
    raise SystemExit(1)
"""
AUGMENTED = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
status += '!'
if status != 'OK':
    raise SystemExit(1)
"""
COMP_SCOPE = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print([status for status in ['OK']])
if status != 'OK':
    raise SystemExit(1)
"""
LOOP_LEAKS = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)
for status in ['OK']:
    pass
if status != 'OK':
    raise SystemExit(1)
"""
COMP_OVER_TRACKED = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
print(lines[-1])
nonempty = [line for line in lines if line.strip()]
if nonempty[-1] != 'OK':
    raise SystemExit(1)
"""
COMP_WALRUS = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = ''
print([status := lines[-1] for _ in [0]])
if status != 'OK':
    raise SystemExit(1)
"""
SUBSCRIPT_TARGET = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
cache = {}
for cache[status] in ['x']:
    pass
if status != 'OK':
    raise SystemExit(1)
"""
CLASS_SCOPE = """import subprocess
status = 'OK'
p = subprocess.run(['true'], capture_output=True, text=True)

class C:
    lines = p.stderr.splitlines()
    status = lines[-1]
    print(status)

    def check(self):
        if status != 'OK':
            raise SystemExit(1)
"""
CLOSURE = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)

def outer():
    lines = p.stderr.splitlines()
    status = lines[-1]
    print(status)

    def inner():
        if status != 'OK':
            raise SystemExit(1)
    inner()
"""
# The constant-output comprehension plus an independent real site, so the arm tests the
# CLASSIFICATION rather than the empty-population refusal.
COMP_CONST_OUT = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
fixed = ['OK' for line in p.stderr.splitlines()]
if fixed[-1] != 'OK':
    raise SystemExit(1)
q = subprocess.run(['true'], capture_output=True, text=True)
other = q.stdout.splitlines()
print(other[-1] if other else '')
"""
COMP_REAL_OUT = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = [line.strip() for line in p.stderr.splitlines()]
if lines[-1] != 'OK':
    raise SystemExit(1)
"""
SIBLING_METHODS = """import subprocess
status = 'OK'
p = subprocess.run(['true'], capture_output=True, text=True)

class C:
    def f(self):
        lines = p.stderr.splitlines()
        status = lines[-1]
        print(status)

    def g(self):
        if status != 'OK':
            raise SystemExit(1)
"""
METHOD_PARAM = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]

class C:
    def f(self, status):
        print(status)

if status != 'OK':
    raise SystemExit(1)
"""
# A write-only tail plus one real reporting site, so the arm tests the population
# rather than the empty-population refusal.
WRITE_ONLY = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
lines[-1] = 'OK'
q = subprocess.run(['true'], capture_output=True, text=True)
other = q.stdout.splitlines()
print(other[-1] if other else '')
"""
LAMBDA_BODY = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
f = lambda: lines[-1]
if f:
    raise SystemExit(1)
"""
DEF_REBINDS = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)

def status():
    return 'OK'

if status != 'OK':
    raise SystemExit(1)
"""
COMP_IN_TEST = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)
if [status for status in ['OK']]:
    pass
"""
DEFAULT_EXPR = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)

def f(status=(status != 'OK')):
    pass
"""
POSTPONED_ANN = """from __future__ import annotations
import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
print(status)

def f(x: status != 'OK'):
    pass
"""
NESTED_CLASS = """import subprocess
status = 'OK'
p = subprocess.run(['true'], capture_output=True, text=True)

class Outer:
    lines = p.stderr.splitlines()
    status = lines[-1]
    print(status)

    class Inner:
        if status != 'OK':
            raise SystemExit(1)
"""
GENEXP_TEST = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
if (lines[-1] for _ in []):
    pass
"""
COMP_BESIDE_READ = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
status = lines[-1]
if status and [status for status in ['OK']]:
    pass
"""
LAMBDA_RETURNS = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
read_status = lambda: p.stderr.splitlines()[-1]
if read_status() != 'OK':
    raise SystemExit(1)
"""
GENEXP_RESULT = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
values = (lines[-1] for _ in [0])
if next(values) != 'OK':
    raise SystemExit(1)
"""
BROKEN = "def f(:\n    pass\n"

# N45-N48, HERMUZ on #525. The first two pin a guarantee this tool PRINTS and that
# nothing tested: deleting visit_Assert and visit_While left the whole validator
# green. Note the fixture shape -- the test must be the TAIL ITSELF, not a comparison
# on it. With `assert lines[-1] == 'OK'` the deletion is INERT, because visit_Compare
# marks the comparison whatever statement encloses it; measured before these arms were
# written, and the reason a comparison-form arm would have pinned nothing. The last
# two close a real false clean: a unittest assert method and a `match` subject both
# filed as "reports a stream tail", RESULT=NONE_DECIDE, exit 0, over code that plainly
# decides.
ASSERT_TRUTHY = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
assert lines[-1]
"""
WHILE_TRUTHY = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
while lines[-1]:
    break
"""
UNITTEST_ASSERT = """import subprocess, unittest
p = subprocess.run(['true'], capture_output=True, text=True)
class T(unittest.TestCase):
    def test(self):
        self.assertEqual(p.stderr.splitlines()[-1], 'OK')
"""
MATCH_SUBJECT = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
status = p.stderr.splitlines()[-1]
match status:
    case 'OK':
        print('pass')
"""

# N49-N56, HERMUZ's round two on #525 (7826360553). N49-N51 are the three he asked
# for: the previous suite pinned ONE assert name with positional arguments only, so
# narrowing the marking to `assertEqual`, or dropping the keyword values, left the
# whole validator at 48/48 while changing what the tool says about real code. N51
# pins the bare-name branch that round added. N52-N56 pin the capture-clearing: the
# tool PRINTS that an unmodelled store is cleared "never an invented decision", and a
# match capture was storing without clearing. Each capture FORM gets its own arm
# because each is a separate branch of `_captured`, and N56 is separate again because
# clearing before the GUARD is a different guarantee from clearing before the body.
ASSERT_SECOND_NAME = """import subprocess, unittest
p = subprocess.run(['true'], capture_output=True, text=True)
class T(unittest.TestCase):
    def test(self):
        self.assertIn('OK', p.stderr.splitlines()[-1])
"""
ASSERT_KEYWORD = """import subprocess, unittest
p = subprocess.run(['true'], capture_output=True, text=True)
class T(unittest.TestCase):
    def test(self):
        self.assertEqual(first=p.stderr.splitlines()[-1], second='OK')
"""
ASSERT_BARE_NAME = """import subprocess
from nose.tools import assert_equal
p = subprocess.run(['true'], capture_output=True, text=True)
assert_equal(p.stderr.splitlines()[-1], 'OK')
"""
_CAP_HEAD = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
status = p.stderr.splitlines()[-1]
print(status)
"""
# The first version of this fixture ended `case status: print('matched')`, with no
# decision on the captured name at all. It PASSED, and stayed green under the mutation
# that removes the clearing entirely -- because with nothing deciding on `status`, a
# stale binding has nothing to invent. The validator's must-fail half reported it as
# decoration, which is what it is for. The body now decides on the captured name, so
# the arm fails when the clear is gone.
MATCH_CAPTURE = _CAP_HEAD + """match 'OK':
    case status:
        if status != 'OK':
            raise SystemExit(1)
"""
MATCH_AS_CAPTURE = _CAP_HEAD + """match 'OK':
    case str() as status:
        if status != 'OK':
            raise SystemExit(1)
"""
MATCH_STAR_CAPTURE = _CAP_HEAD + """match ['OK']:
    case [*status]:
        if status != 'OK':
            raise SystemExit(1)
"""
MATCH_REST_CAPTURE = _CAP_HEAD + """match {'k': 1}:
    case {**status}:
        if status != 'OK':
            raise SystemExit(1)
"""
MATCH_GUARD_CAPTURE = _CAP_HEAD + """match 'OK':
    case status if status != 'OK':
        raise SystemExit(1)
"""

COLLAPSED_LINE = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
q = subprocess.run(['true'], capture_output=True, text=True)
a = p.stderr.splitlines()
b = q.stdout.splitlines()
if a[-1] == b[-1]:
    raise SystemExit(1)
"""

ARMS = [    ('N1 a tail compared in an if test', {'a.py': DECIDE}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    ('N2 a tail only printed', {'a.py': REPORT}, 0, 'RESULT=NONE_DECIDE'),
    ('N3 a literal list subscripted alongside a real report (a word is not a call)',
     {'a.py': LITERAL}, 0,
     'population: 1 site(s) in 1 tracked .py file(s); 0 decide, 0 leave the frame undecided, 1 report'),
    ('N4 or-as-fallback inside a message (the site the first revision invented)',
     {'a.py': FALLBACK}, 0, 'RESULT=NONE_DECIDE'),
    ('N5 a tail returned to the caller', {'a.py': ESCAPE}, 1, 'UNDECIDED, LEAVES FRAME a.py:5'),
    ('N6 a stream bound to a local first, then compared', {'a.py': VIA_LOCAL}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    ('N7 no tail anywhere (empty population is not a clean one)', {'a.py': NO_TAIL}, 2,
     'UNVERIFIED: no stream-tail site found'),
    ('N8 a file that will not parse is not dropped', {'a.py': DECIDE, 'b.py': BROKEN}, 2,
     'UNVERIFIED: b.py will not parse'),
    ('N10 a tail assigned across two lines still decides', {'a.py': MULTILINE}, 1,
     'DECIDES ON STREAM TAIL  a.py:5'),
    ('N11 two functions reusing one local name do not share provenance',
     {'a.py': SCOPES}, 0, 'RESULT=NONE_DECIDE'),
    ('N12 an annotated binding is still a binding', {'a.py': ANNOTATED}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    # N13-N15: a second round from the same reviewer, on the head that fixed N10-N12.
    # Again two clean verdicts over real deciders and one invented decision.
    ('N13 rebinding a name drops what it used to carry', {'a.py': REBOUND}, 0,
     'RESULT=NONE_DECIDE'),
    ('N14 both operands of a multi-line comparison decide', {'a.py': TWO_TAILS}, 1,
     'population: 2 site(s) in 1 tracked .py file(s); 2 decide, 0 leave the frame undecided, 0 report'),
    ('N15 a tail copied to another local still decides', {'a.py': ALIASED}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    # N16-N17: a third round. N16 contradicted a guarantee this tool PRINTS, which is
    # worse than an unstated gap.
    ('N16 a yielded tail leaves the frame, like a returned one', {'a.py': YIELDED}, 1,
     'UNDECIDED, LEAVES FRAME a.py:4'),
    ('N17 an assignment whose source is the target it replaces keeps its site',
     {'a.py': SELF_REBOUND}, 1, 'DECIDES ON STREAM TAIL  a.py:4'),
    # N18 is the fourth round's finding; N19 and N20 are the same class, found here
    # while closing it rather than waiting for a fifth round. Both INVENTED a decision.
    ('N18 a walrus binds like an assignment', {'a.py': WALRUS}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    ('N19 a loop target shadowing a tracked name clears it', {'a.py': LOOP_SHADOW}, 0,
     'RESULT=NONE_DECIDE'),
    ('N20 a parameter shadowing a tracked outer name clears it', {'a.py': PARAM_SHADOW}, 0,
     'RESULT=NONE_DECIDE'),
    # N21 and N22 are regressions the fourth round's own fixes introduced, reported in
    # a fifth round. Writing a name is not reading it; an augmented assignment reads
    # both sides. Round four closed one class and opened these two.
    ('N21 a name written by a walrus in a test is not read there',
     {'a.py': WALRUS_IN_TEST}, 0, 'RESULT=NONE_DECIDE'),
    ('N22 an augmented assignment keeps the target provenance as well as the RHS',
     {'a.py': AUGMENTED}, 1, 'DECIDES ON STREAM TAIL  a.py:4'),
    # N23/N24 are a pair, and the pair is the point: Python scopes a comprehension
    # target and does NOT scope a `for` target, so the same-looking fixture must come
    # out differently. N23 was a regression from the clearing rule; N24 pins the
    # contrast so a fix for one cannot quietly break the other.
    ('N23 a comprehension target does not erase the enclosing binding',
     {'a.py': COMP_SCOPE}, 1, 'DECIDES ON STREAM TAIL  a.py:4'),
    ('N24 a for target does leak, so it still clears', {'a.py': LOOP_LEAKS}, 0,
     'RESULT=NONE_DECIDE'),
    # N25-N27, a seventh round. N25 is an asymmetry that was there from the start:
    # inlining the split was recognised, extracting it to a local was not. N26 and N27
    # are regressions from the clearing rule and from its own round-six repair.
    ('N25 a comprehension over an already tracked line list keeps provenance',
     {'a.py': COMP_OVER_TRACKED}, 1, 'DECIDES ON STREAM TAIL  a.py:6'),
    ('N26 a walrus inside a comprehension binds in the enclosing scope',
     {'a.py': COMP_WALRUS}, 1, 'DECIDES ON STREAM TAIL  a.py:5'),
    ('N27 a subscript target writes nothing the clearing rule should touch',
     {'a.py': SUBSCRIPT_TARGET}, 1, 'DECIDES ON STREAM TAIL  a.py:4'),
    # N28/N29 are the second deliberate pair: a METHOD does not resolve a bare name
    # through its class namespace, while a nested function DOES close over its
    # enclosing function. Same-looking fixtures, opposite verdicts.
    ('N28 a method does not inherit the class body bindings', {'a.py': CLASS_SCOPE}, 0,
     'RESULT=NONE_DECIDE'),
    ('N29 a nested function does inherit the enclosing function', {'a.py': CLOSURE}, 1,
     'DECIDES ON STREAM TAIL  a.py:6'),
    # N30/N31, the third deliberate pair: iterating a stream is not enough, the output
    # has to come from the iteration. A list of constants is not a list of stream lines.
    ('N30 a comprehension with a constant output is not stream lines',
     {'a.py': COMP_CONST_OUT}, 0,
     'population: 1 site(s) in 1 tracked .py file(s); 0 decide, 0 leave the frame undecided, 1 report'),
    ('N31 a comprehension whose output uses the target still is', {'a.py': COMP_REAL_OUT}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    # N32/N33: the class-entry snapshot must be COPIED into each method, or one
    # method's locals corrupt what its siblings and the class itself restore from.
    # Both directions, because aliasing breaks both ways.
    ('N32 one method local does not reach a sibling method', {'a.py': SIBLING_METHODS}, 0,
     'RESULT=NONE_DECIDE'),
    ('N33 a method parameter does not erase an enclosing tail', {'a.py': METHOD_PARAM}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    # N34-N36: a write is not a read; a lambda body runs in its own frame, later or
    # never; a `def` binds a function object over the name it reuses.
    ('N34 a write-only tail subscript is not a read', {'a.py': WRITE_ONLY}, 0,
     'population: 1 site(s) in 1 tracked .py file(s); 0 decide, 0 leave the frame undecided, 1 report'),
    # N35's claim is unchanged -- `if f:` is not a decision about the tail -- but its
    # true outcome got STRONGER once a lambda body counted as handing the tail to a
    # caller (N43): the site is now UNDECIDED rather than merely reporting. Expectation
    # updated for that reason, not to make the arm pass.
    ('N35 a lambda body is not evaluated where it is written', {'a.py': LAMBDA_BODY}, 1,
     'UNDECIDED, LEAVES FRAME a.py:4'),
    ('N36 a def rebinds the name it reuses', {'a.py': DEF_REBINDS}, 0, 'RESULT=NONE_DECIDE'),
    # N37/N38, both about WHERE a name resolves: a comprehension's own target is not
    # the enclosing name of the same spelling, and a default expression is evaluated
    # where the def is written, not inside it.
    ('N37 a comprehension-local read is not a read of the enclosing name',
     {'a.py': COMP_IN_TEST}, 0, 'RESULT=NONE_DECIDE'),
    ('N38 a default expression decides in the enclosing frame', {'a.py': DEFAULT_EXPR}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    # N39-N43. Three of these were answered by NARROWING the analysis rather than
    # extending it: an annotation is never read for a decision, a deferred body is not
    # entered, and an ambiguous scope yields no decision rather than a guessed one.
    ('N39 an annotation is not a decision (PEP 563 never evaluates it)',
     {'a.py': POSTPONED_ANN}, 0, 'RESULT=NONE_DECIDE'),
    ('N40 a nested class does not see the outer class body', {'a.py': NESTED_CLASS}, 0,
     'RESULT=NONE_DECIDE'),
    # N41's claim is unchanged -- the body is deferred, so it is not a decision of the
    # enclosing frame -- but once a generator's element counted as handed to its
    # consumer (N44), the site became UNDECIDED rather than merely reporting. Updated
    # for that reason, as N35 was for the lambda.
    ('N41 a generator body is deferred and may never read the tail',
     {'a.py': GENEXP_TEST}, 1, 'UNDECIDED, LEAVES FRAME a.py:4'),
    # N42 is the contrast half of N37 and has NO discriminating mutation of its own:
    # blocking a comprehension's name across a whole expression cannot be expressed as
    # a one-line removal here. Labelled rather than implied, like N33.
    ('N42 a read beside a comprehension is still a read of the enclosing name',
     {'a.py': COMP_BESIDE_READ}, 1, 'DECIDES ON STREAM TAIL  a.py:4'),
    ('N43 a lambda body is its return, so the tail leaves the frame',
     {'a.py': LAMBDA_RETURNS}, 1, 'UNDECIDED, LEAVES FRAME a.py:3'),
    ('N44 a generator element is what it yields, so the tail leaves the frame',
     {'a.py': GENEXP_RESULT}, 1, 'UNDECIDED, LEAVES FRAME a.py:4'),
    ('N45 a bare assert ON THE TAIL decides (not a comparison inside one)',
     {'a.py': ASSERT_TRUTHY}, 1, 'DECIDES ON STREAM TAIL  a.py:4'),
    ('N46 a while test on the tail itself decides', {'a.py': WHILE_TRUTHY}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    ('N47 a unittest assert method is a decision, not a report',
     {'a.py': UNITTEST_ASSERT}, 1, 'DECIDES ON STREAM TAIL  a.py:5'),
    ('N48 a match subject is the test', {'a.py': MATCH_SUBJECT}, 1,
     'DECIDES ON STREAM TAIL  a.py:3'),
    ('N49 a SECOND assert name decides, so the rule is the prefix not one name',
     {'a.py': ASSERT_SECOND_NAME}, 1, 'DECIDES ON STREAM TAIL  a.py:5'),
    ('N50 a tail passed as a KEYWORD value decides',
     {'a.py': ASSERT_KEYWORD}, 1, 'DECIDES ON STREAM TAIL  a.py:5'),
    ('N51 a bare-name assert function decides, receiver or not',
     {'a.py': ASSERT_BARE_NAME}, 1, 'DECIDES ON STREAM TAIL  a.py:4'),
    ('N52 a bare capture pattern clears the name, so nothing is invented',
     {'a.py': MATCH_CAPTURE}, 0, 'reports a stream tail   a.py:3'),
    ('N53 an as-capture clears the name', {'a.py': MATCH_AS_CAPTURE}, 0,
     'reports a stream tail   a.py:3'),
    ('N54 a star capture clears the name', {'a.py': MATCH_STAR_CAPTURE}, 0,
     'reports a stream tail   a.py:3'),
    ('N55 a mapping rest capture clears the name', {'a.py': MATCH_REST_CAPTURE}, 0,
     'reports a stream tail   a.py:3'),
    ('N56 the clear happens before the GUARD, not only before the body',
     {'a.py': MATCH_GUARD_CAPTURE}, 0, 'reports a stream tail   a.py:3'),
    # N57: the line-vs-(line, column) reconciliation the SCOPE text prints. Until this
    # round that sentence was a LITERAL reading "measured on this tree, 11 distinct
    # (line, column) sites and 0 lines carrying more than one, so the count here is
    # exact" -- measured once, on an 11-site tree, then printed over every tree. HORUS
    # read it on a 13-site tree (#549); this seat read it on 14. Here two tail reads sit
    # on ONE line, so the LINE-keyed population genuinely under-counts, and the run must
    # say so rather than repeat the word "exact".
    ('N57 two tail reads on one line are reported as a collapse, not as an exact count',
     {'a.py': COLLAPSED_LINE}, 1,
     'they DISAGREE, so the count above is a FLOOR and not exact on this tree. '
     'Lines carrying more than one read: a.py:6 carries 2.'),
    # N58 is the same arm's other half: on a tree where nothing collapses, the sentence
    # must report the MEASURED agreement, with the figure the run produced -- not 11.
    ('N58 a tree with no collapse reports its own measured figures',
     {'a.py': TWO_TAILS}, 1,
     'MEASURED on the tree just scanned, not asserted: 2 distinct (line, column) '
     'site(s) over 2 distinct line(s), 0 lines carrying more than one')
]

# Each mutation names the arms whose verdict rests on the guarantee it removes. An arm
# that survives the removal of what it claims to test is decoration.
MUTATIONS = [
    # N45-N48, one mutation per visitor, so each new arm pins its own guarantee and
    # no arm stands in for another. Each neutralises only the marking line and leaves
    # generic_visit in place, so children are still walked and the mutation is about
    # the DECISION and nothing else.
    ('an assert test is not read',
     '    def visit_Assert(self, node):\n        self._mark(node.test)\n',
     '    def visit_Assert(self, node):\n        pass\n',
     ('N45',)),
    ('a while test is not read',
     '    def visit_While(self, node):\n        self._mark(node.test)\n',
     '    def visit_While(self, node):\n        pass\n',
     ('N46',)),
    # Retargeted this round: repair 1 replaced the `isinstance(..., ast.Attribute)`
    # line this anchored on, and the validator REFUSED (exit 2, 'cannot locate the
    # site to mutate') rather than counting N47 as passing. That refusal is the
    # behaviour arm N8's class exists for, and it is why the anchor is retargeted
    # here instead of the arm being quietly re-explained.
    ('an assert-named call decides nothing',
     "        if name is not None and name.startswith('assert'):\n",
     '        if False:\n',
     ('N47', 'N49', 'N50', 'N51')),
    ('a match subject is not a test',
     '        self._mark(node.subject)\n        self.visit(node.subject)\n',
     '        pass\n',
     ('N48',)),
    # N49-N51: the three narrowings that the suite could not see before this round.
    ('only assertEqual decides, not every assert name',
     "        if name is not None and name.startswith('assert'):",
     "        if name == 'assertEqual':",
     ('N49',)),
    ('a keyword value is not an argument',
     '            for a in list(node.args) + [k.value for k in node.keywords]:',
     '            for a in list(node.args):',
     ('N50',)),
    ('a bare name is not a callable this pass reads',
     '                else node.func.id if isinstance(node.func, ast.Name) else None)',
     '                else None)',
     ('N51',)),
    # N52-N56: the capture-clearing, removed whole and then one form at a time.
    ('a match capture is not a store',
     '            self._clear(self._captured(case.pattern))\n',
     '            pass\n',
     ('N52', 'N53', 'N54', 'N55', 'N56')),
    ('an as/bare capture stores nothing',
     '            if isinstance(p, (ast.MatchAs, ast.MatchStar)) and p.name:',
     '            if isinstance(p, ast.MatchStar) and p.name:',
     ('N52', 'N53', 'N56')),
    ('a star capture stores nothing',
     '            if isinstance(p, (ast.MatchAs, ast.MatchStar)) and p.name:\n',
     '            if isinstance(p, ast.MatchAs) and p.name:\n',
     ('N54',)),
    ('a mapping rest stores nothing',
     '            elif isinstance(p, ast.MatchMapping) and p.rest:',
     '            elif False:',
     ('N55',)),
    ('the guard is walked before the capture is cleared',
     '            self._clear(self._captured(case.pattern))\n'
     '            if case.guard is not None:\n'
     '                self.visit(case.guard)\n',
     '            if case.guard is not None:\n'
     '                self.visit(case.guard)\n'
     '            self._clear(self._captured(case.pattern))\n',
     ('N56',)),
    ('every tail decides',
     '        for line in sorted(s.tails):\n            if line in s.deciding:',
     '        for line in sorted(s.tails):\n            if True:',
     ('N2', 'N4')),
    ('bindings leak across frames',
     '        text, line, tail = saved\n'
     '        self.text_names = dict(text)\n',
     '        text, line, tail = saved\n'
     '        return None\n'
     '        self.text_names = dict(text)\n',
     # N20 is NOT listed here: a parameter shadowing an outer name is guarded by
     # clearing the parameter, not by restoring the frame, and listing it here made
     # this run go red until the mapping was corrected. Each arm belongs under the
     # guarantee it actually rests on.
     ('N11',)),
    ('a comprehension-local read resolves to the enclosing name',
     '            inner = blocked | local\n',
     '            inner = blocked\n',
     ('N37',)),
    ('defaults are read inside the function scope',
     '        for d in list(a.defaults) + [k for k in a.kw_defaults if k is not None]:\n'
     '            self.visit(d)\n',
     '        for d in []:\n'
     '            self.visit(d)\n',
     ('N38',)),
    ('a generator element is not yielded',
     '        if isinstance(node, ast.GeneratorExp):\n',
     '        if False:\n',
     ('N44',)),
    ('a lambda body is not a return',
     '        if isinstance(node, ast.Lambda):\n',
     '        if False:\n',
     ('N43',)),
    ('a write counts as a read',
     '            if not isinstance(sub.ctx, ast.Load):\n'
     '                continue\n',
     '            if False:\n'
     '                continue\n',
     ('N34',)),
    ('an expression walk enters a deferred body',
     '            if isinstance(cur, (ast.Lambda, ast.GeneratorExp)):\n'
     '                continue\n',
     '            if False:\n'
     '                continue\n',
     ('N41',)),
    ('a def leaves the name it reuses bound to the old tail',
     "        self._clear([getattr(node, 'name', None)] if getattr(node, 'name', None) else [])\n",
     '        pass\n',
     ('N36',)),
    # N33 is NOT listed here any more: once the class-entry snapshot became a saved
    # COPY in its own right, a method parameter could no longer reach it through
    # _restore, so this mutation left N33 green and the run said so. It is guarded by
    # the snapshot instead, and the mutation below removes that guarantee.
    ('a restore installs the saved dictionaries themselves, not copies',
     '        self.tail_names = {k: set(v) for k, v in tail.items()}\n',
     '        self.tail_names = tail\n',
     ('N32',)),
    # N33 has NO discriminating mutation, and that is recorded rather than dressed up.
    # It was discriminated when the class-entry snapshot was the same object a method
    # later restored from; once that snapshot became an independent copy, a method
    # parameter can no longer reach the enclosing state by any single-line removal
    # tried here -- the guarantee became structural. Both candidate mutations left it
    # green and the run said so. It stays as a regression pin, honestly unbacked.
    ('rebinding keeps the old provenance',
     '        for n in names:\n'
     '            self.text_names.pop(n, None)\n'
     '            self.line_names.pop(n, None)\n'
     '            self.tail_names.pop(n, None)\n',
     '        pass\n',
     ('N13',)),
    # This anchor is deliberately the whole classifying tail of _tail_lines. An earlier
    # version anchored on `return out` plus the next `def`, and when a new helper was
    # added that happened to end the same way, the anchor silently RE-TARGETED onto it:
    # the mutation still applied, to the wrong function, and was inert. Nothing caught
    # that except arm N14 staying green. An anchor that moves is reported; an anchor
    # that re-aims is not, so it must be specific enough that it cannot.
    # Retargeted this round, for the second time, and for the same reason as N47: the
    # (line, column) audit added two lines inside _tail_lines, so the old anchor -- which
    # quoted the whole tail of the function -- stopped matching and the validator
    # REFUSED with exit 2 rather than scoring N14 as passing. The anchor is now the
    # single `return` line it was always about, which no longer carries anything that a
    # change to the audit can move.
    ('only the first tail in an expression counts',
     '        return out\n\n    def _carried(self',
     '        return set(sorted(out)[:1])\n\n    def _carried(self',
     ('N14',)),
    ('an alias carries nothing',
     '        sites = self._tail_lines(src) | self._carried(src)\n',
     '        sites = self._tail_lines(src)\n',
     ('N15',)),
    ('a yielded tail does not escape',
     '        if node.value is not None:\n'
     '            self.escaping |= self._tail_lines(node.value) | self._carried(node.value)\n'
     '        self.generic_visit(node)\n\n    visit_YieldFrom = visit_Yield',
     '        self.generic_visit(node)\n\n    visit_YieldFrom = visit_Yield',
     ('N16',)),
    ('a comprehension output is not checked',
     '            comp = over_stream and from_iteration\n',
     '            comp = over_stream\n',
     ('N30',)),
    # The anchor includes the line AFTER the restore, because the method path and the
    # nested-class path now share the restore itself and the anchor must not re-aim.
    ('a method inherits its class body bindings',
     '        if self._class_entry and self._class_entry[-1] is not None:\n'
     '            self._restore(self._class_entry[-1])\n'
     '        self._class_entry.append(None)\n',
     '        if False:\n'
     '            self._restore(self._class_entry[-1])\n'
     '        self._class_entry.append(None)\n',
     ('N28',)),
    # Pointed at the RESTORE, not at the append: the append only decides what frames
    # nested inside the inner class restore to, and mutating it left N40 green, which
    # the run reported. The restore is the guarantee N40 actually rests on.
    ('a nested class inherits the outer class body bindings',
     '        if self._class_entry and self._class_entry[-1] is not None:\n'
     '            self._restore(self._class_entry[-1])\n'
     '        self._class_entry.append(self._save())\n',
     '        if False:\n'
     '            self._restore(self._class_entry[-1])\n'
     '        self._class_entry.append(self._save())\n',
     ('N40',)),
    ('a comprehension over a tracked line list loses it',
     '            over_stream = any(is_stream_split(g.iter, tn)\n'
     '                              or (isinstance(g.iter, ast.Name) and g.iter.id in self.line_names)\n'
     '                              for g in src.generators)\n',
     '            over_stream = any(is_stream_split(g.iter, tn) for g in src.generators)\n',
     ('N25',)),
    ('a comprehension discards an enclosing walrus binding',
     '        self._restore(saved)\n'
     '        for n, (txt, ln, tl) in kept.items():\n',
     '        self._restore(saved)\n'
     '        for n, (txt, ln, tl) in []:\n',
     ('N26',)),
    ('a target receiver counts as stored',
     '        return [n.id for n in ast.walk(node)\n'
     '                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]\n',
     '        return [n.id for n in ast.walk(node) if isinstance(n, ast.Name)]\n',
     ('N27',)),
    # Re-saving AFTER the clear makes the restore put the cleared state back, which is
    # exactly "the clear is permanent" without breaking the file.
    ('a comprehension target clears for good',
     '        saved = self._save()\n'
     '        for g in node.generators:\n'
     '            self._clear(self._stored(g.target))\n',
     '        saved = self._save()\n'
     '        for g in node.generators:\n'
     '            self._clear(self._stored(g.target))\n'
     '        saved = self._save()\n',
     ('N23',)),
    ('a written name counts as a read',
     "        if (isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Store)\n"
     "                and node.id in self.tail_names and node.id not in blocked):\n",
     "        if (isinstance(node, ast.Name)\n"
     "                and node.id in self.tail_names and node.id not in blocked):\n",
     ('N21',)),
    ('an augmented assignment drops the target provenance',
     '        if held and isinstance(node.target, ast.Name):\n'
     '            self.tail_names.setdefault(node.target.id, set())\n'
     '            self.tail_names[node.target.id] |= held\n',
     '        del held\n',
     ('N22',)),
    ('a walrus binds nothing',
     '    def visit_NamedExpr(self, node):\n'
     '        # `print(status := lines[-1])` binds exactly as an assignment does (N18).\n'
     '        self.visit(node.value)\n'
     '        self._bind([node.target], node.value)\n',
     '    def visit_NamedExpr(self, node):\n'
     '        self.generic_visit(node)\n',
     ('N18',)),
    ('an unmodelled store leaves the old binding in place',
     '    def _clear(self, names):\n'
     '        for n in names:\n'
     '            self.text_names.pop(n, None)\n'
     '            self.line_names.pop(n, None)\n'
     '            self.tail_names.pop(n, None)\n',
     '    def _clear(self, names):\n'
     '        return names and None\n',
     ('N19', 'N20')),
    ('the binding is replaced before its own right-hand side is read',
     '    def visit_Assign(self, node):\n'
     '        self.visit(node.value)\n'
     '        self._bind(node.targets, node.value)\n',
     '    def visit_Assign(self, node):\n'
     '        self._bind(node.targets, node.value)\n'
     '        self.visit(node.value)\n',
     ('N17',)),
    # The must-fail half of N57/N58: if the reconciliation stops looking at what it
    # measured and always prints the EXACT branch, N57 has to go red. Without this,
    # N57 would pass on a tool that had simply gone back to asserting.
    ('the collapse reconciliation always claims exactness',
     '    if pairs == total and not collapsed:\n',
     '    if True:\n',
     ('N57',)),
    # And if the audit never records a second column, the collapse cannot be seen at
    # all: N57 goes red while N58, which has nothing to collapse, stays green.
    ('the (line, column) audit records only the line',
     '                self.tail_sites.add((sub.lineno, sub.col_offset))\n'
     '            elif isinstance(base, ast.Name) and base.id in self.line_names:\n'
     '                out.add(sub.lineno)\n'
     '                self.tail_sites.add((sub.lineno, sub.col_offset))\n',
     '                self.tail_sites.add((sub.lineno, 0))\n'
     '            elif isinstance(base, ast.Name) and base.id in self.line_names:\n'
     '                out.add(sub.lineno)\n'
     '                self.tail_sites.add((sub.lineno, 0))\n',
     ('N57',))
]


def repo(files):
    t = Path(tempfile.mkdtemp()) / 'r'
    t.mkdir(parents=True)
    for name, text in files.items():
        (t / name).write_text(text)
    for cmd in (['git', 'init', '-q'], ['git', 'add', '-A']):
        if subprocess.run(cmd, cwd=t, capture_output=True).returncode != 0:
            shutil.rmtree(t.parent, ignore_errors=True)
            return None
    return t


def run(subject, root):
    p = subprocess.run([sys.executable, '-I', '-B', str(subject)] + ([str(root)] if root else []),
                       capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout


def main(root):
    if not SUBJECT.is_file():
        print('UNVERIFIED: subject missing:', SUBJECT)
        return 2
    if shutil.which('git') is None:
        print('UNVERIFIED: no git, so no fixture repository can be built')
        return 2

    bad = []
    for name, files, want, needle in ARMS:
        t = repo(files)
        if t is None:
            print('UNVERIFIED: git init/add failed while building', name.split()[0])
            return 2
        rc, out = run(SUBJECT, t)
        shutil.rmtree(t.parent, ignore_errors=True)
        ok = rc == want and needle in out
        print('ARM %s: rc %d expected %d, %r %s -> %s'
              % (name, rc, want, needle, 'found' if needle in out else 'MISSING',
                 'PASS' if ok else 'FAIL'))
        if not ok:
            bad.append(name.split()[0])

    # N9: no root at all must refuse, not scan the cwd.
    rc, out = run(SUBJECT, None)
    ok = rc == 2 and 'UNVERIFIED: no root given' in out
    print('ARM N9 no root given: rc %d expected 2 -> %s' % (rc, 'PASS' if ok else 'FAIL'))
    if not ok:
        bad.append('N9')

    # ---- the must-fail half: remove one guarantee at a time ----
    text = SUBJECT.read_text()
    for label, anchor, replacement, rest_on in MUTATIONS:
        if text.count(anchor) != 1:
            print('UNVERIFIED: cannot locate the site to mutate for:', label)
            return 2
        mutant = Path(tempfile.mkdtemp()) / 'stream_tail_verdict.py'
        mutant.write_text(text.replace(anchor, replacement))
        still_green = []
        for name, files, want, needle in ARMS:
            if name.split()[0] not in rest_on:
                continue
            t = repo(files)
            if t is None:
                print('UNVERIFIED: git init/add failed while mutating for', name.split()[0])
                return 2
            rc, out = run(mutant, t)
            shutil.rmtree(t.parent, ignore_errors=True)
            held = rc == want and needle in out
            print('MUTATION %s -> ARM %s: rc %d (wanted %d), %s'
                  % (label, name.split()[0], rc, want,
                     'STILL GREEN' if held else 'red, as it must be'))
            if held:
                still_green.append(name.split()[0])
        shutil.rmtree(mutant.parent, ignore_errors=True)
        if still_green:
            print('ARMS FAIL: mutation %r left' % label, ' '.join(still_green),
                  'green, so those arms do not test what they claim to')
            bad.extend(still_green)

    n = len(ARMS) + 1
    print('ARMS', 'PASS' if not bad else 'FAIL ' + ' '.join(sorted(set(bad))),
          '(%d of %d)' % (n - len(set(bad)), n))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
