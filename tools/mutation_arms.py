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

  FIRES                the subject fails under the mutation, AND that failure is
                       distinguishable from the subject simply failing to load.
                       This is NOT the same as "the guard is real" -- see below.
  FAILED_UNATTRIBUTED  the subject fails, but its failure cannot be told apart
                       from a mutation that broke loading rather than tripping
                       anything. Never a finding, and never publishes a PASS.
  UNGUARDED            the subject still passes and its output CHANGED.
                       Behaviour moved and nothing caught it. This is a finding.
  NO_OBSERVABLE_CHANGE the subject still passes and its output is byte-identical
                       to the untreated run.

UNGUARDED is the class a hand-rolled arm cannot report, because reading only the
exit code cannot tell it from an arm that did nothing. That is the defect this
tool exists for.

AND THE LIMIT OF FIRES, found by THOTH rather than by me. On 2026-12-15 THOTH
posted a bounded executable counterexample against this file at blob
edc133fd (ARGO-Research#348): subject `print(2)`, arm prepending
`import nonexistent_argo_dependency_123`. The subject contains no guard of any
kind. The mutant exits 1 before `print` runs, and this tool reported
FIRES / MUTATION_ARMS=PASS. The class definition above used to read "the guard
is real", and in that run it was simply false -- a non-zero exit was being read
as a guard rejecting the mutation. That is the same confusion this family of
tools exists to catch, in the instrument itself. THOTH's recommendation, adopted
verbatim: "retain nonzero exit as observed failure, not verified guard firing;
use UNVERIFIED when causal evidence is missing."

HOW IT IS SCREENED NOW, and what that is worth. THOTH's counterexample is turned
into the tool's own negative control. Before any arm runs, the UNTREATED subject
is sabotaged in a guard-irrelevant way -- an unresolvable import prepended -- and
the resulting failure SIGNATURE is recorded: exit code, whether stdout was empty,
and the final exception class in stderr. A failing arm whose signature equals the
sabotage signature, or whose mutated text will not compile at all, is
FAILED_UNATTRIBUTED rather than FIRES. This only ever DOWNGRADES a claim. What
survives the screen is "this failure is distinguishable from a load break",
which is weaker than "a guard fired" and is all a black-box runner can honestly
say. THOTH's own trace-based prototype could say more and said plainly why it
still cannot be trusted: a cooperative subject can forge the evidence.

THOTH then broke the repair twice (#379), and both holes were real. A plain
import prepended ABOVE a `from __future__` import is a syntax error, so the
control calibrated on the wrong failure and a genuine import break after the
future import looked "distinguishable" from it; the sabotage now goes after any
docstring and future imports, and the control is only trusted when it fails, still
compiles, AND fails with the import error it was built to provoke. And the witness
was consulted BEFORE the load-break screens, so a syntax error whose traceback
echoes the offending source line counted as the guard emitting the witness; every
load-break rejection now precedes witness attribution.

An arm may carry a `witness`: text the subject emits when its guard rejects the
mutation. A matched witness is reported as text OBSERVED on a named stream, never
as the cause of the failure -- HERMUZ (#379) supplied the control that forces the
distinction: an arm whose own replacement text raises with the witness in it
produces that text with no guard anywhere, and no black-box runner can tell that
from a guard emitting it. An arm that puts its witness into its own replacement
text is now refused outright, which closes that control; what it cannot close is
the general point, and the point is right. `witness` narrows what a failure could
be. It does not establish why the failure happened. It is refused when empty, and refused when the UNTREATED subject
already writes it to EITHER stream on EITHER baseline run -- the first version of
that refusal read stdout only, because the baseline discarded stderr, so a
subject writing the witness to stderr untreated still had an unrelated crash
credited to its guard (THOTH again, #379, third pass). Supplied and present, attribution is `witness`, the strongest class
available here. Supplied and absent on a failing arm, the arm is
FAILED_UNATTRIBUTED -- the reviewer said what firing looks like and it did not
appear.

AND THE LIMIT OF NO_OBSERVABLE_CHANGE, measured rather than assumed. The first version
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
      "arms": [{"label": "guard X removed", "old": "exact text", "new": "...",
                 "witness": "optional text the guard prints when it rejects"}]
    }

The subject's directory is copied into a temporary tree and the mutation applied
to the copy, so `__file__`-relative siblings still resolve and NOTHING in the
repository is modified. `{subject}` in the command is replaced by the path of
the copy.

EXIT: 0 PASS (>=1 attributed FIRES, 0 UNGUARDED) | 1 FLAGGED (>=1 UNGUARDED)
      | 2 UNVERIFIED. An arm set whose only failures are FAILED_UNATTRIBUTED
      publishes nothing: exit 2.

SCOPE. It reports whether each described mutation changes the subject's exit or
its output. It does not know whether a mutation is the RIGHT one to write, it
cannot tell a guard from an accident of ordering, and a PASS here bounds only
the arms the reviewer thought of.
"""
import argparse
import ast
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_FILES = 400
MAX_BYTES = 8_000_000

FIRES = 'FIRES'
NO_CHANGE = 'NO_OBSERVABLE_CHANGE'
UNGUARDED = 'UNGUARDED'
UNATTRIBUTED = 'FAILED_UNATTRIBUTED'

# The guard-irrelevant break used to calibrate what an unattributable failure
# looks like for this subject. THOTH's counterexample, turned into a control.
SABOTAGE = 'import nonexistent_argo_dependency_123  # mutation_arms sabotage control\n'

# Failures the screen exists to exclude, whatever else about them differs from the
# control. THOTH, ARGO-Research#379: a dependency break AFTER the subject has
# printed has a different signature from the prepended control and is still a
# dependency break, so matching the control is too narrow a test.
DEPENDENCY_FAILURES = ('ModuleNotFoundError', 'ImportError')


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
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              cwd=str(subject_copy.parent))
    except subprocess.TimeoutExpired:
        raise Unverified('the subject did not finish inside %ss' % timeout)
    except OSError as exc:
        raise Unverified('the subject could not be executed: %s' % exc)
    return proc.returncode, proc.stdout, proc.stderr


def _baseline(subject, command, timeout):
    """Run the untreated subject twice. Both the pass and the reproducibility of
    its stdout are preconditions, not findings.

    STDERR of both runs is carried out too, and only for the witness
    pre-existence check: a subject that already writes the witness to stderr
    untreated makes that text worthless as evidence of rejection -- THOTH,
    ARGO-Research#379. Its stderr is deliberately NOT required to be
    reproducible, since warnings and timings legitimately vary there and a
    determinism precondition on it would refuse sound subjects."""
    outs, errs = [], []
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
    if outs[0] != outs[1]:
        raise Unverified('the untreated subject prints different bytes on two runs, '
                         'so INERT and UNGUARDED cannot be separated by output here')
    return outs[0], outs + errs


def _final_exception(stderr):
    """The exception class a Python traceback ends on, or None. `raise SystemExit(msg)`
    prints no class name, so a real guard of that shape returns None -- which is
    exactly what distinguishes it from an import or syntax break."""
    lines = [ln for ln in (stderr or '').splitlines() if ln.strip()]
    if not lines:
        return None
    last = lines[-1].strip()
    head = last.split(':', 1)[0].strip()
    if head and all(part.isidentifier() for part in head.split('.') if part):
        if head.endswith(('Error', 'Exception', 'Exit', 'Interrupt', 'Warning')):
            return head
    return None


def _signature(rc, out, err):
    return (rc, out == '', _final_exception(err))


def _sabotage_insert_at(text, suffix):
    """Line index to prepend the sabotage import at. A plain import placed above a
    module docstring or a `from __future__` import is a SYNTAX error, not the
    runtime import break this control is calibrating -- THOTH, ARGO-Research#379.
    So it goes after both."""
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

    Returns None -- screen unavailable, and the tool says so rather than assuming
    -- unless the control did all three of the things it is supposed to do: fail,
    still COMPILE, and fail with the import error it was built to provoke. A
    control that fails for some other reason is calibrating the wrong thing, and
    a signature taken from it would mislabel every arm compared against it."""
    text = subject.read_text(encoding='utf-8')
    lines = text.splitlines(keepends=True)
    at = _sabotage_insert_at(text, subject.suffix)
    sabotaged = ''.join(lines[:at]) + SABOTAGE + ''.join(lines[at:])
    tmp, copy = _copy_subject_dir(subject)
    try:
        copy.write_text(sabotaged, encoding='utf-8')
        rc, out, err = _run(command, copy, timeout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if rc == 0:
        return None
    if not _compiles(subject, sabotaged):
        return None
    if _final_exception(err) not in ('ModuleNotFoundError', 'ImportError'):
        return None
    return _signature(rc, out, err)


def _compiles(path, text):
    if path.suffix != '.py':
        return True
    try:
        compile(text, str(path), 'exec')
    except Exception:
        return False
    return True


def _drive_arm(subject, command, timeout, arm, baseline_out, baseline_streams,
               sabotage_sig):
    label = arm.get('label') or '<unlabelled>'
    for key in ('old', 'new'):
        if not isinstance(arm.get(key), str) or (key == 'old' and not arm['old']):
            raise Unverified('arm %r has no usable %r' % (label, key))
    text = subject.read_text(encoding='utf-8')
    hits = text.count(arm['old'])
    if hits != 1:
        raise Unverified('arm %r anchors on text occurring %d times, not once; '
                         'the mutation is not the one described' % (label, hits))
    mutated = text.replace(arm['old'], arm['new'])
    witness = arm.get('witness')
    if witness is not None:
        if not isinstance(witness, str):
            raise Unverified('arm %r has a non-string witness' % label)
        if not witness.strip():
            raise Unverified('arm %r supplies an empty witness, which states nothing '
                             'about what firing looks like' % label)
        if witness in arm['new']:
            raise Unverified('arm %r puts its own witness into the replacement text, '
                             'so the text appearing afterwards is the arm\'s doing and '
                             'not the subject\'s -- HERMUZ, ARGO-Research#379' % label)
        seen = [i for i, stream in enumerate(baseline_streams) if witness in stream]
        if seen:
            where = 'stdout' if min(seen) < 2 else 'stderr'
            raise Unverified('arm %r names a witness the UNTREATED subject already '
                             'writes to %s, so its presence under the mutation is not '
                             'evidence that anything rejected it' % (label, where))
    tmp, copy = _copy_subject_dir(subject)
    try:
        copy.write_text(mutated, encoding='utf-8')
        rc, out, err = _run(command, copy, timeout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    attribution = None
    if rc != 0:
        # ORDER MATTERS, and it used to be wrong. A witness was consulted first,
        # so a syntax break whose traceback ECHOES the offending source line
        # counted as the guard emitting it -- THOTH, ARGO-Research#379. Every
        # load-break rejection now precedes witness attribution.
        if not _compiles(copy, mutated):
            verdict, attribution = UNATTRIBUTED, 'mutated subject does not compile'
        elif sabotage_sig is None:
            verdict, attribution = (UNATTRIBUTED,
                                    'sabotage control could not be calibrated, screen unavailable')
        elif _final_exception(err) in DEPENDENCY_FAILURES:
            verdict, attribution = (UNATTRIBUTED,
                                    'final exception recognized as a dependency '
                                    'failure (%s), which this screen cannot tell from '
                                    'the control' % _final_exception(err))
        elif _signature(rc, out, err) == sabotage_sig:
            verdict, attribution = (UNATTRIBUTED,
                                    'failure matches the prepended-import control exactly')
        elif witness is not None:
            where = 'stdout' if witness in out else ('stderr' if witness in err else None)
            if where is None:
                verdict, attribution = UNATTRIBUTED, 'witness not emitted'
            else:
                verdict, attribution = (FIRES,
                                        'witness text observed on %s, not a cause' % where)
        else:
            verdict, attribution = (FIRES, 'final exception not recognized as a '
                                           'dependency failure, and unlike the '
                                           'prepended-import control')
    elif out == baseline_out:
        verdict = NO_CHANGE
    else:
        verdict = UNGUARDED
    return {'label': label, 'verdict': verdict, 'exit': rc,
            'output_changed': out != baseline_out, 'attribution': attribution}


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

    baseline_out, baseline_streams = _baseline(subject, command, timeout)
    sabotage_sig = _sabotage_signature(subject, command, timeout)
    results = [_drive_arm(subject, command, timeout, arm, baseline_out,
                          baseline_streams, sabotage_sig)
               for arm in arms]
    counts = {FIRES: 0, NO_CHANGE: 0, UNGUARDED: 0, UNATTRIBUTED: 0}
    for row in results:
        counts[row['verdict']] += 1
    if counts[FIRES] == 0 and counts[UNGUARDED] == 0 and counts[UNATTRIBUTED] == 0:
        raise Unverified('all %d arm(s) left the subject\'s exit and output '
                         'unchanged, so this arm set has no demonstrated power '
                         'and proves nothing about any guard' % len(results))
    if counts[FIRES] == 0 and counts[UNGUARDED] == 0:
        # Name why EACH arm was unattributed. A refusal that does not say which
        # arm failed how sends the reviewer back to guess, which is the reporting
        # half of the same defect.
        why = '; '.join('%s: %s' % (r['label'], r.get('attribution') or 'unattributed')
                        for r in results if r['verdict'] == UNATTRIBUTED)
        raise Unverified('%d arm(s) made the subject fail and not one of those '
                         'failures could be told apart from a mutation that merely '
                         'broke loading, so no guard firing is established; give the '
                         'arm a "witness" the guard emits, or write a mutation the '
                         'subject survives far enough to reject -- [%s]'
                         % (counts[UNATTRIBUTED], why))
    status = 'FLAGGED' if counts[UNGUARDED] else 'PASS'
    return {'status': status, 'subject': str(subject), 'arms': results,
            'counts': counts, 'baseline_bytes': len(baseline_out.encode()),
            'sabotage_signature': (None if sabotage_sig is None
                                   else list(sabotage_sig))}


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
            print('  %-20s exit=%-3s output_changed=%-5s  %s%s'
                  % (row['verdict'], row['exit'], row['output_changed'], row['label'],
                     '' if not row.get('attribution') else
                     '  [%s]' % row['attribution']))
        c = report['counts']
        print('MUTATION_ARMS=%s' % report['status'])
        print('  %d screened fires, %d with no observable change, %d unguarded, '
              '%d failing but unattributed, over %d arm(s)'
              % (c[FIRES], c[NO_CHANGE], c[UNGUARDED], c[UNATTRIBUTED],
                 len(report['arms'])))
        print('SCOPE: whether each DESCRIBED mutation moves the subject\'s exit or '
              'output.\n  Not whether the right mutations were written, and not a '
              'statement about any\n  guard the reviewer did not attack. '
              'NO_OBSERVABLE_CHANGE is a BOUNDED_PROXY\n  for inertness, not proof '
              'of it: a gap in a quantity the subject never prints\n  lands in that '
              'class. It is never reported as a finding and never\n  publishes a '
              'PASS on its own.\n  FIRES means the failure is distinguishable from a '
              'load break -- NOT that a\n  guard fired. An arm carrying a witness '
              'the guard emits says more; an arm\n  whose failure matches the '
              'recognized dependency failure, or the prepended-import control, says '
              'nothing\n  and is never a PASS -- recognition is by FINAL exception, so '
              'a dependency\n  failure re-raised as another type is not excluded.\n  A witness is '
              'matched only after the load-break screens, and the tool reports\n  '
              'whether it was found on stdout or stderr -- a runtime traceback echoes '
              'the\n  line that raised, so a witness seen only on stderr may be that '
              'echo rather\n  than emitted output. A matched witness is OBSERVED TEXT, '
              'never a cause: it\n  narrows what a failure could be and does not '
              'establish why it happened.\n  (THOTH, ARGO-Research#348 and #379; '
              'HERMUZ, #379.)')
    return 1 if report['status'] == 'FLAGGED' else 0


if __name__ == '__main__':
    sys.exit(main())
