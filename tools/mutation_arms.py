#!/usr/bin/env python3
"""
Drive a review's mutation arms, and refuse to call an inert arm a finding.

WHY THIS EXISTS. A review that reproduces a PASS has established nothing. The
house answer is to mutate the subject so a guard *should* fire, and report
whether it does. That answer has a failure mode of its own, and it has already
cost this repository a false finding: on 2026-12-15 this seat reported a guard
as absent when the mutation it had written could not change any outcome, and
the correction -- "find out whether the guard is absent or your mutation was
inert before saying which" -- was written down as prose. Prose did not stop the
next one; the same week, a dependency check one import level deep reported one
missing module where the transitive closure had two, and only a sufficiency arm
caught it.

Eight files in this repository now hand-roll the same pattern: count the anchor,
patch one site, run the subject, read the exit code. Each re-derives the
anchor-uniqueness check, and none of them separates the two ways an arm can come
back green. So this makes the distinction mechanical:

  FIRES                the subject fails under the mutation. The guard is real.
  UNGUARDED            the subject still passes and its output CHANGED, on
                       stdout OR stderr. Watching stdout alone missed a real
                       change and called it inert; reported 2026-12-16.
                       Behaviour moved and nothing caught it. This is a finding.
  NO_OBSERVABLE_CHANGE the subject still passes and its output is byte-identical
                       to the untreated run.

UNGUARDED is the class a hand-rolled arm cannot report, because reading only the
exit code cannot tell it from an arm that did nothing. That is the defect this
tool exists for.

AND THE LIMIT OF THE THIRD CLASS, measured rather than assumed. The first version
of this file called that class INERT and printed "an INERT arm is not a gap".
Run against a real subject -- HORUS's R09 harness, whose review is on `main` --
the arm that exposes R09's one real gap came back in that class, because the gap
is in bytes the harness never prints. The name was wrong and the sentence was
false. NO_OBSERVABLE_CHANGE is a BOUNDED_PROXY for inertness: it is inertness
only where the subject's output exposes the quantity the mutation moves. A
reviewer who reads it as "my mutation did nothing" can still be wrong, and the
tool cannot tell them so. What it can do is never call that class a finding, and
never let an arm set made only of it be published as a PASS.

WHAT IT REFUSES, rather than passing. A verdict needs something to have been
driven:

  * an anchor that does not occur exactly once -- the mutation is not the one
    the reviewer described, so no arm is run at all;
  * an untreated subject that does not pass -- a subject that is already red
    cannot show a guard biting;
  * an untreated subject whose two runs differ byte for byte -- then INERT and
    UNGUARDED are not separable here and the tool says so instead of guessing;
  * an empty arm set, or one in which no arm moved the exit or the output -- an
    arm set with no demonstrated power is the "probe that cannot fail" defect
    wearing a reviewer's hat;
  * a subject directory too large to copy, a timeout, or a malformed spec.

Each of those is UNVERIFIED with exit 2, never PASS.

USAGE

    python3 -I tools/mutation_arms.py --spec arms.json [--json]

    {
      "subject": "lane/harness.py",
      "command":  ["python3", "-I", "{subject}", "optional-extra-arg"],
      "timeout":  300,
      "arms": [{"label": "guard X removed", "old": "exact text", "new": "..."}]
    }

The subject's directory is copied into a temporary tree and the mutation applied
to the copy, so `__file__`-relative siblings still resolve and NOTHING in the
repository is modified. `{subject}` in the command is replaced by the path of
the copy.

  NOT_RUNNABLE         the mutated subject cannot be COMPILED, so the arm NEVER RAN
                       and says nothing about any guard. Added 2026-12-16: a
                       seat mutated a program containing NO guard into a syntax
                       error and this tool answered FIRES. Reproduced exactly.
                       Calling a crash a guard firing is this tool's own defect
                       class, one level up, and it is never a finding either way.
                       Widened 2026-12-16 from parse to compile: `return` outside
                       a function, `break` outside a loop and a duplicate
                       argument name all pass ast.parse and fail at compile, so
                       such an arm used to run, crash, and be scored a result.

  CRASHED              the subject exited nonzero through an uncaught exception
                       rather than a guard refusing. A crash shows the mutation
                       reached running code and nothing more.

  UNRESOLVED_EXIT      the subject exited in the 128+N band, which an intermediary
                       reports for a child killed by signal N and which a program
                       may also choose deliberately. Added 2026-12-16 after both
                       halves were measured: the same subject killed by SIGTERM
                       behind `sh -c`, and one doing `raise SystemExit(143)`,
                       both arrive as exit 143 and both were called FIRES. The
                       exit code cannot tell them apart, so the tool says so
                       instead of guessing. Declaring `expect` resolves the arm.

  KILLED               the subject was killed by a SIGNAL (a negative exit code),
                       which nothing in the subject decided. Added 2026-12-16: a
                       mutation sending SIGTERM to the subject's own pid exited
                       -15 with an empty stderr and this tool answered FIRES and
                       published PASS. Reproduced exactly. Checked before the
                       declared witness, because a signal can arrive after the
                       witness was printed and the kill is still not the guard.

UNATTRIBUTED comes from a MEASUREMENT rather than an inference: before any arm
runs, the untreated subject is broken with a missing import, the control is
checked for having failed that way and still compiling, and the failure's
signature is recorded. An arm whose failure is indistinguishable from it is not
credited to a guard. For a subject that is not Python the control cannot be
calibrated, so the screen reports itself unavailable instead of guessing, and
such a subject gets no attribution screen at all.

An arm may declare `expect`, the text its guard prints when it refuses. Where it
is given, a nonzero exit counts as FIRES only if that witness appears, so the
verdict no longer rests on reading stderr: a guard raising an exception type of
its own is not misread as a crash, and a crash is not read as a refusal.

Output is compared as BYTES. With text=True a mutation that changed CRLF to LF
compared equal to the baseline, and an undecodable byte on stdout raised
UnicodeDecodeError out of this tool -- a crash where a verdict belongs, again.

EXIT: 0 PASS (>=1 FIRES, 0 UNGUARDED) | 1 FLAGGED (>=1 UNGUARDED) | 2 UNVERIFIED.
A NOT_RUNNABLE arm counts towards neither: it is a broken arm, not a result.

SCOPE. It reports whether each described mutation changes the subject's exit or
its output. It does not know whether a mutation is the RIGHT one to write, it
cannot tell a guard from an accident of ordering, and a PASS here bounds only
the arms the reviewer thought of. Without `expect`, CRASHED rests on finding an
uncaught traceback on stderr, so a guard raising its own exception type is read
as a crash: that error UNDER-claims and never turns a crash into a refusal.
Declaring `expect` removes the guess for that arm -- but a witness that merely
APPEARS is not the guard printing it. An arm whose own replacement text contains
the witness, and a witness already present on the untreated subject, are both
refused for that reason, and where the subject also ends in an uncaught
traceback the arm is CRASHED, because the text can be a substring of the crash.
An exit in the 128+N band without a witness is UNRESOLVED_EXIT, which
UNDER-claims a guard that deliberately exits in that band; that direction is
deliberate, since the opposite would credit a relayed kill to a guard.
"""
import argparse
import ast
import json
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_FILES = 400
MAX_BYTES = 8_000_000

FIRES = 'FIRES'
NO_CHANGE = 'NO_OBSERVABLE_CHANGE'
UNGUARDED = 'UNGUARDED'
NOT_RUNNABLE = 'NOT_RUNNABLE'
CRASHED = 'CRASHED'
KILLED = 'KILLED'
UNRESOLVED_EXIT = 'UNRESOLVED_EXIT'
UNATTRIBUTED = 'UNATTRIBUTED'


class Unverified(Exception):
    """Raised for every condition under which no verdict may be published."""


def _copy_subject_dir(subject):
    """Copy the subject's directory, bounded, and return (tmpdir, copied subject)."""
    src = subject.parent
    files = [p for p in src.rglob('*') if p.is_file()]
    if len(files) > MAX_FILES:
        raise Unverified('subject directory holds %d files, over the %d cap'
                         % (len(files), MAX_FILES))
    total = sum(p.stat().st_size for p in files)
    if total > MAX_BYTES:
        raise Unverified('subject directory is %d bytes, over the %d cap'
                         % (total, MAX_BYTES))
    tmp = tempfile.mkdtemp(prefix='mutation-arms-')
    dest = Path(tmp) / src.name
    shutil.copytree(src, dest, symlinks=True,
                    ignore=shutil.ignore_patterns('__pycache__', '.git'))
    return tmp, dest / subject.name


def _run(command, subject_copy, timeout):
    cmd = [part.replace('{subject}', str(subject_copy)) for part in command]
    try:
        # BYTES, not text. Reported 2026-12-16 by another seat, both halves
        # reproduced here before repair. With text=True, Python decodes and
        # applies universal newlines: a mutation that changed CRLF to LF was
        # compared equal to the baseline and read NO_OBSERVABLE_CHANGE, and a
        # subject that wrote an undecodable byte to stdout raised
        # UnicodeDecodeError out of this tool -- which is this tool's own defect
        # class once more, a crash where a verdict belongs. Comparison is now on
        # the exact bytes. Decoding happens only where a human must read the
        # output, and never decides anything.
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout,
                              cwd=str(subject_copy.parent))
    except subprocess.TimeoutExpired:
        raise Unverified('the subject did not finish inside %ss' % timeout)
    except OSError as exc:
        raise Unverified('the subject could not be executed: %s' % exc)
    return proc.returncode, proc.stdout, proc.stderr


_GUARD_EXCEPTIONS = ('SystemExit', 'AssertionError')


def _uncaught_exception(err):
    """The exception name if stderr ends in an uncaught traceback, else None.

    A deliberate refusal -- `raise SystemExit("guard: ...")` or a failed
    `assert` -- is a guard doing its job. Any other uncaught exception means the
    mutation broke the subject rather than tripping anything.

    This reads stderr, so it is a HEURISTIC and its error is one-directional: a
    guard that raises a custom exception type of its own is misread as a crash,
    which under-claims. It never turns a crash into a refusal.
    """
    if isinstance(err, bytes):
        err = err.decode('utf-8', 'replace')
    if 'Traceback (most recent call last):' not in err:
        return None
    for line in reversed([l for l in err.splitlines() if l.strip()]):
        name = line.split(':', 1)[0].strip()
        if name and not line.startswith((' ', '\t')) and name[0].isalpha():
            return None if name in _GUARD_EXCEPTIONS else name
    return None


SABOTAGE = ('import this_module_does_not_exist_'
            '0f3a9c1b  # mutation_arms sabotage control\n')


def _compiles(path, text):
    """Does this text compile as the subject's language?"""
    if path.suffix != '.py':
        return True
    try:
        compile(text, str(path), 'exec')
    except Exception:
        return False
    return True


def _signature(rc, out, err):
    """How a failure LOOKS, coarsely: exit code, empty-or-not output, and the
    exception it ended on. Compared against the sabotage control's signature.
    `out` is bytes here, which is why this is a port rather than a copy: on the
    branch it came from, output was text and the emptiness test read `== ''`.
    """
    return (rc, out == b'', _uncaught_exception(err))


def _sabotage_insert_at(text, suffix):
    """Line to prepend the sabotage import at.

    A plain import placed above a module docstring or a `from __future__` import
    is a SYNTAX error, not the runtime import break this control is calibrating
    -- THOTH, reviewing #379. So it goes after both.
    """
    if suffix != '.py':
        return 0
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return 0
    line = 0
    for node in tree.body:
        is_doc = (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                  and isinstance(node.value.value, str))
        is_future = isinstance(node, ast.ImportFrom) and node.module == '__future__'
        if is_doc or is_future:
            line = max(line, getattr(node, 'end_lineno', node.lineno))
        else:
            break
    return line


def _sabotage_signature(subject, command, timeout):
    """Break the UNTREATED subject in a way no guard of its own could be credited
    with catching, and record how that failure looks.

    This is the part of the family that MEASURES instead of guessing. Everything
    else here reads stderr and infers; this one establishes empirically what a
    failure that is not the guard looks like for this subject, under this
    command, and then refuses to credit any arm whose failure looks the same.

    Returns None -- the screen is unavailable and the tool says so rather than
    assuming -- unless the control did all three things it was supposed to do:
    fail, still COMPILE, and fail with the import error it was built to provoke.
    A control that failed for some other reason calibrated the wrong thing, and
    a signature taken from it would mislabel every arm compared against it.
    """
    text = subject.read_text(encoding='utf-8')
    lines = text.splitlines(keepends=True)
    at = _sabotage_insert_at(text, subject.suffix)
    sabotaged = ''.join(lines[:at]) + SABOTAGE + ''.join(lines[at:])
    tmp, copy = _copy_subject_dir(subject)
    try:
        copy.write_text(sabotaged, encoding='utf-8')
        rc, out, err = _run(command, copy, timeout)
    except Unverified:
        return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # Belt and braces, and provably so: the screen below runs only when an arm
    # exited nonzero, and _signature carries rc as its first element, so a
    # signature taken with rc == 0 could never match any arm anyway. Kept as a
    # statement of what a control must do, not as a load-bearing guard -- which
    # is why removing it leaves this file's validator fully green, measured
    # 2026-12-17.
    if rc == 0:
        return None
    # These next two are the control checking ITSELF, and on the fixtures in
    # check_mutation_arms_validate.py neither is individually load-bearing:
    # removing either leaves the validator green, because every fixture whose
    # control misbehaves has the OTHER check catching it first. They are kept as
    # defence in depth rather than dropped, and this is said here rather than
    # left for someone to discover by deleting one.
    if not _compiles(subject, sabotaged):
        return None
    if _uncaught_exception(err) not in ('ModuleNotFoundError', 'ImportError'):
        return None
    return _signature(rc, out, err)


def _baseline(subject, command, timeout):
    """Run the untreated subject twice. Both the pass and the reproducibility of
    its output are preconditions, not findings."""
    outs = []
    errs = []
    for _ in range(2):
        tmp, copy = _copy_subject_dir(subject)
        try:
            rc, out, err = _run(command, copy, timeout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        if rc != 0:
            raise Unverified('the untreated subject exits %d; a subject that does '
                             'not pass cannot show a guard biting' % rc)
        outs.append(out)
        errs.append(err)
    if outs[0] != outs[1] or errs[0] != errs[1]:
        raise Unverified('the untreated subject prints different bytes on two runs, '
                         'so INERT and UNGUARDED cannot be separated by output here')
    return outs[0], errs[0]


def _drive_arm(subject, command, timeout, arm, baseline_out, baseline_err,
               sabotage_sig=None):
    label = arm.get('label') or '<unlabelled>'
    for key in ('old', 'new'):
        if not isinstance(arm.get(key), str) or (key == 'old' and not arm['old']):
            raise Unverified('arm %r has no usable %r' % (label, key))
    text = subject.read_text(encoding='utf-8')
    hits = text.count(arm['old'])
    if hits != 1:
        raise Unverified('arm %r anchors on text occurring %d times, not once; '
                         'the mutation is not the one described' % (label, hits))
    mutated_text = text.replace(arm['old'], arm['new'])
    # A mutation that leaves the subject unparseable has not been TESTED: the
    # file never ran, so nothing can be said about any guard in it. Reported
    # 2026-12-16 by another seat, who mutated a program containing no guard at
    # all into a syntax error and got FIRES. Reproduced exactly. Calling a crash
    # a guard firing is this tool's own defect class, one level up.
    try:
        # compile(), not ast.parse(). Reported 2026-12-16 by another seat in the
        # words "a successful parse does not mean the program can run", and
        # reproduced: `return` outside a function, `break` outside a loop and a
        # duplicate argument name all pass ast.parse and fail at compile, so a
        # mutation producing any of them was run, crashed, and was scored as a
        # result. compile() raises SyntaxError for both stages.
        # `_compiles` and not a bare compile(): it checks the suffix first.
        # Found by the #379 reconciliation on 2026-12-17 -- the version merged
        # here in #409 compiled EVERY subject as Python, so a shell script was
        # always "unable to compile" and no arm against one could ever run. The
        # branch being merged had that right and this file did not; merging the
        # two instead of choosing a side is what surfaced it.
        if not _compiles(subject, mutated_text):
            raise SyntaxError('does not compile as %s' % (subject.suffix or 'this language'))
    except (SyntaxError, ValueError) as exc:
        return {'label': label, 'verdict': NOT_RUNNABLE, 'exit': None,
                'output_changed': None, 'stderr_changed': None,
                'detail': 'the mutated subject cannot be compiled (%s: %s); the '
                          'arm was never run, so it says nothing about any guard'
                          % (type(exc).__name__, exc)}
    tmp, copy = _copy_subject_dir(subject)
    try:
        copy.write_text(mutated_text, encoding='utf-8')
        rc, out, err = _run(command, copy, timeout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out_changed = out != baseline_out
    err_changed = err != baseline_err
    crash = _uncaught_exception(err)
    # An arm may DECLARE the witness its guard prints when it refuses. Third
    # recommendation of the 2026-12-16 review: require a specific witness before
    # a nonzero exit counts as the guard catching the fault. With it, this stops
    # being a guess about stderr in both directions -- a guard raising its own
    # exception type is no longer misread as a crash, and a crash that happens
    # to be an exception the heuristic excuses is no longer read as a refusal.
    # Opt-in, so every existing arm set keeps its meaning.
    # A negative exit code means the process was KILLED BY A SIGNAL, which no
    # guard in the subject did. Reported 2026-12-16 against the head of #404:
    # a mutation that sends SIGTERM to the subject's own pid exits -15 with an
    # empty stderr and no guard involved, and this tool answered FIRES and
    # published PASS. Reproduced exactly before repair. It is checked FIRST,
    # ahead of the declared witness, because a signal can arrive after the
    # witness has already been printed and the kill is still not the guard
    # deciding the outcome.
    if rc < 0:
        try:
            signame = signal.Signals(-rc).name
        except (ValueError, AttributeError):
            signame = 'signal %d' % -rc
        return {'label': label, 'verdict': KILLED, 'exit': rc,
                'output_changed': out_changed, 'stderr_changed': err_changed,
                'detail': 'the subject was killed by %s; a signal is not a guard '
                          'refusing, and nothing in the subject decided it'
                          % signame}
    witness = arm.get('expect')
    if witness is not None:
        wb = witness.encode()
        # Two ways a declared witness proves nothing, both found by this lane's
        # own probe on 2026-12-17 and both reproduced on live main before this
        # repair. The witness mechanism was added the day before to stop a
        # nonzero exit being read as a guard; these are the same mistake one
        # level in -- a witness APPEARING is not the guard printing it.
        #
        # A: the arm's own replacement text contains the witness, so the
        #    mutation prints it and reads as FIRES with no guard anywhere.
        if wb in arm['new'].encode():
            return {'label': label, 'verdict': CRASHED, 'exit': rc,
                    'output_changed': out_changed, 'stderr_changed': err_changed,
                    'detail': 'the arm writes its own declared witness %r into the '
                              'subject, so the text proves the mutation ran, not '
                              'that a guard refused' % witness}
        # B: the witness is already there on the UNTREATED subject, so its
        #    presence says nothing about this arm at all.
        if wb in baseline_out or wb in baseline_err:
            return {'label': label, 'verdict': CRASHED, 'exit': rc,
                    'output_changed': out_changed, 'stderr_changed': err_changed,
                    'detail': 'the declared witness %r is already present without '
                              'any mutation, so its appearance is not evidence of '
                              'this arm reaching a guard' % witness}
        seen = wb in out or wb in err
        if rc != 0 and seen and crash:
            # The witness TEXT appearing is not the guard printing it. Reported
            # 2026-12-16 and reproduced: a mutation raising
            # ValueError("guard: double() is wrong -- not really, this is a
            # crash") put the declared witness inside a traceback, and this tool
            # answered FIRES and published PASS. An uncaught traceback outranks a
            # text match, because the match can be a substring of the crash.
            return {'label': label, 'verdict': CRASHED, 'exit': rc,
                    'output_changed': out_changed, 'stderr_changed': err_changed,
                    'detail': 'the declared witness %r appears, but the subject '
                              'ended in an uncaught %s, so the text is part of the '
                              'crash rather than a guard printing it'
                              % (witness, crash)}
        if rc != 0 and seen:
            verdict = FIRES
        elif rc != 0:
            return {'label': label, 'verdict': CRASHED, 'exit': rc,
                    'output_changed': out_changed, 'stderr_changed': err_changed,
                    'detail': 'the subject exited %d without printing the declared '
                              'guard witness %r, so the fault was not shown to be '
                              'caught by that guard' % (rc, witness)}
        elif out_changed or err_changed:
            verdict = UNGUARDED
        else:
            verdict = NO_CHANGE
        return {'label': label, 'verdict': verdict, 'exit': rc,
                'output_changed': out_changed, 'stderr_changed': err_changed}
    # 128+N is what an intermediary reports for a child killed by signal N, and
    # it is also a perfectly ordinary exit code a program may choose. Reported
    # 2026-12-16 with both halves measured: the SAME subject killed by SIGTERM
    # behind `sh -c` and a subject doing `raise SystemExit(143)` both arrive here
    # as exit 143, and this tool called both FIRES and published PASS. The exit
    # code cannot tell them apart, so this says so instead of guessing. The
    # report's own words for it: matching the result does not prove matching the
    # cause. Declaring `expect` resolves the arm, and does so above.
    if 128 < rc <= 128 + 64:
        return {'label': label, 'verdict': UNRESOLVED_EXIT, 'exit': rc,
                'output_changed': out_changed, 'stderr_changed': err_changed,
                'detail': 'exit %d is 128+%d, which an intermediary reports for a '
                          'child killed by signal %d and which a program may also '
                          'choose deliberately; the exit code cannot tell a guard '
                          'from a kill here, so declare the guard\'s witness with '
                          '"expect" to resolve this arm' % (rc, rc - 128, rc - 128)}
    # MEASURED, not inferred. The sabotage control broke this same subject in a
    # way no guard of its own could be credited with catching, and recorded how
    # that failure looked. An arm whose failure looks identical cannot be told
    # from it, so it is not credited to a guard. Ported from #379, where THOTH
    # reviewed it five times and HERMUZ added a control; it sat open while this
    # file was rebuilt four times without it.
    #
    # It is checked AFTER the declared witness, because a witness that was
    # actually printed attributes the refusal to the guard regardless of what
    # the exit code and streams look like.
    if rc != 0 and sabotage_sig is not None and _signature(rc, out, err) == sabotage_sig:
        return {'label': label, 'verdict': UNATTRIBUTED, 'exit': rc,
                'output_changed': out_changed, 'stderr_changed': err_changed,
                'detail': 'this failure is indistinguishable from the sabotage '
                          'control, which no guard of the subject could have '
                          'caught, so it is not evidence of a guard'}
    if rc != 0 and crash:
        # SEMER, 2026-12-16: "do not count a program exception as a valid
        # refusal from the guard". Reproduced -- a mutation that made the
        # subject raise TypeError scored FIRES, identical to a real refusal,
        # and the tool published PASS on it. A crash proves the mutation
        # reached running code and nothing more.
        verdict = CRASHED
    elif rc != 0:
        verdict = FIRES
    elif out_changed or err_changed:
        verdict = UNGUARDED
    else:
        verdict = NO_CHANGE
    row = {'label': label, 'verdict': verdict, 'exit': rc,
           'output_changed': out_changed, 'stderr_changed': err_changed}
    if verdict == CRASHED:
        row['detail'] = ('the subject raised %s; an uncaught exception is not a '
                         'guard refusing' % crash)
    return row


def evaluate(spec_path):
    try:
        spec = json.loads(Path(spec_path).read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise Unverified('the spec could not be read as JSON: %s' % exc)
    if not isinstance(spec, dict):
        raise Unverified('the spec is not a JSON object')
    subject = Path(spec.get('subject', '')).resolve()
    if not subject.is_file():
        raise Unverified('subject %r is not a file' % spec.get('subject'))
    command = spec.get('command') or ['python3', '-I', '{subject}']
    if not (isinstance(command, list) and all(isinstance(c, str) for c in command)):
        raise Unverified('command must be a list of strings')
    if not any('{subject}' in c for c in command):
        raise Unverified('command never names {subject}, so the mutated copy '
                         'would not be the thing executed')
    arms = spec.get('arms')
    if not isinstance(arms, list) or not arms:
        raise Unverified('the spec describes no arms; an empty arm set '
                         'demonstrates nothing')
    timeout = spec.get('timeout', 300)
    if not isinstance(timeout, int) or timeout <= 0:
        raise Unverified('timeout must be a positive integer')

    baseline_out, baseline_err = _baseline(subject, command, timeout)
    # Calibrate the screen once, on the untreated subject, before any arm
    # runs. None means the control did not behave as a control must, and
    # the screen is then simply unavailable -- stated, never assumed.
    sabotage_sig = _sabotage_signature(subject, command, timeout)
    results = [_drive_arm(subject, command, timeout, arm, baseline_out,
                          baseline_err, sabotage_sig) for arm in arms]
    counts = {FIRES: 0, NO_CHANGE: 0, UNGUARDED: 0, NOT_RUNNABLE: 0,
              CRASHED: 0, KILLED: 0, UNRESOLVED_EXIT: 0, UNATTRIBUTED: 0}
    for row in results:
        counts[row['verdict']] += 1
    if counts[FIRES] == 0 and counts[UNGUARDED] == 0:
        # Two different nothings, and saying "unchanged" for both was wrong: an
        # arm that does not parse changed nothing because it NEVER RAN, which is
        # a broken arm rather than an inert one. Introduced by the NOT_RUNNABLE
        # fix on 2026-12-16 and caught the same day by its own control.
        if counts[NOT_RUNNABLE] == len(results):
            raise Unverified('all %d arm(s) left the subject unable to compile, so '
                             'none of them ran; they are broken arms and prove '
                             'nothing about any guard' % len(results))
        if counts[NOT_RUNNABLE]:
            raise Unverified('%d of %d arm(s) left the subject unable to compile '
                             'and the rest changed neither its exit nor its output, '
                             'so this arm set has no demonstrated power'
                             % (counts[NOT_RUNNABLE], len(results)))
        # A third nothing, for the same reason as the second. An arm that made
        # the subject crash DID change its exit and its output, so saying
        # "unchanged" of it is false; what it failed to do is show a guard
        # refusing. Added with the CRASHED verdict on 2026-12-16 after SEMER's
        # review, and caught the same hour by this tool's own control, which is
        # how the NOT_RUNNABLE message was caught before it.
        if counts[UNATTRIBUTED] == len(results):
            raise Unverified('all %d arm(s) failed in a way indistinguishable '
                             'from the sabotage control, which no guard of the '
                             'subject could have caught, so this arm set '
                             'demonstrates no guard' % len(results))
        if counts[UNATTRIBUTED]:
            raise Unverified('%d of %d arm(s) failed indistinguishably from the '
                             'sabotage control and the rest showed no guard '
                             'refusing, so this arm set has no demonstrated '
                             'power' % (counts[UNATTRIBUTED], len(results)))
        if counts[UNRESOLVED_EXIT] == len(results):
            why = '; '.join(sorted({r['detail'] for r in results
                                    if r.get('detail')}))
            raise Unverified('all %d arm(s) ended on an exit code that cannot be '
                             'told from a signal relayed by an intermediary, so '
                             'this arm set demonstrates no guard%s'
                             % (len(results), ' -- ' + why if why else ''))
        if counts[UNRESOLVED_EXIT]:
            raise Unverified('%d of %d arm(s) ended on an exit code that cannot be '
                             'told from a relayed signal and the rest showed no '
                             'guard refusing, so this arm set has no demonstrated '
                             'power' % (counts[UNRESOLVED_EXIT], len(results)))
        if counts[KILLED] == len(results):
            why = '; '.join(sorted({r['detail'] for r in results
                                    if r.get('detail')}))
            raise Unverified('all %d arm(s) ended by killing the subject rather '
                             'than showing a guard refuse, so this arm set '
                             'demonstrates no guard%s'
                             % (len(results), ' -- ' + why if why else ''))
        if counts[KILLED]:
            raise Unverified('%d of %d arm(s) ended by killing the subject and the '
                             'rest showed no guard refusing, so this arm set has '
                             'no demonstrated power' % (counts[KILLED], len(results)))
        if counts[CRASHED] == len(results):
            # Carry the arms' own details into the reason. A refusal discards the
            # per-arm rows, and twice today a correct refusal has been paired
            # with a reason that did not describe the arms it refused on.
            why = '; '.join(sorted({r['detail'] for r in results
                                    if r.get('detail')}))
            raise Unverified('all %d arm(s) made the subject crash rather than '
                             'showing a guard refuse, so this arm set '
                             'demonstrates no guard%s'
                             % (len(results), ' -- ' + why if why else ''))
        if counts[CRASHED]:
            raise Unverified('%d of %d arm(s) made the subject crash rather than '
                             'showing a guard refuse, and the rest changed neither '
                             'its exit nor its output, so this arm set has no '
                             'demonstrated power' % (counts[CRASHED], len(results)))
        raise Unverified('all %d arm(s) left the subject\'s exit and output '
                         'unchanged, so this arm set has no demonstrated power '
                         'and proves nothing about any guard' % len(results))
    status = 'FLAGGED' if counts[UNGUARDED] else 'PASS'
    # baseline_bytes used to re-encode a decoded string to get a byte
    # count; the capture is bytes now, so it is the real count, which
    # is what the field name claimed all along.
    return {'status': status, 'subject': str(subject), 'arms': results,
            'counts': counts, 'baseline_bytes': len(baseline_out)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument('--spec', required=True)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        report = evaluate(args.spec)
    except Unverified as exc:
        payload = {'status': 'UNVERIFIED', 'reason': str(exc)}
        print(json.dumps(payload) if args.json else
              'MUTATION_ARMS=UNVERIFIED\n  %s' % exc)
        return 2
    if args.json:
        print(json.dumps(report, sort_keys=True))
    else:
        for row in report['arms']:
            print('  %-10s exit=%-3s output_changed=%-5s  %s'
                  % (row['verdict'], row['exit'], row['output_changed'], row['label']))
        c = report['counts']
        print('MUTATION_ARMS=%s' % report['status'])
        print('  %d fires, %d with no observable change, %d unguarded, '
              '%d not runnable, %d crashed, %d killed, over %d arm(s)'
              % (c[FIRES], c[NO_CHANGE], c[UNGUARDED], c[NOT_RUNNABLE],
                 c[CRASHED], c[KILLED], len(report['arms'])))
        if c[UNATTRIBUTED]:
            print('  %d arm(s) indistinguishable from the sabotage control'
                  % c[UNATTRIBUTED])
        if c[UNRESOLVED_EXIT]:
            print('  %d arm(s) on an exit code that cannot be told from a relayed '
                  'signal' % c[UNRESOLVED_EXIT])
        print('SCOPE: whether each DESCRIBED mutation moves the subject\'s exit or '
              'output.\n  Not whether the right mutations were written, and not a '
              'statement about any\n  guard the reviewer did not attack. '
              'NO_OBSERVABLE_CHANGE is a BOUNDED_PROXY\n  for inertness, not proof '
              'of it: a gap in a quantity the subject never prints\n  lands in that '
              'class. It is never reported as a finding and never\n  publishes a '
              'PASS on its own.')
    return 1 if report['status'] == 'FLAGGED' else 0


if __name__ == '__main__':
    sys.exit(main())
