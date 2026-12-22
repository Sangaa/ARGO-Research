#!/usr/bin/env python3
"""Make `printed_identity_runtime.py` prove it can fail, and prove it can stay quiet.

A runner that executes certificates is worth exactly what two abilities are
worth together: calling a published identity unchecked when it is, and NOT
calling one unchecked when it is not. This file builds certificates whose
correct answer is known by construction, and it fails if any answer, or any exit
status, differs from what the construction requires.

MAAT'S ARMS ARE KEPT HERE BY NAME so her findings cannot come back. `maat_t1`
to `maat_t4` are her review of #781, where the defect was in the PERTURBATION
rather than in any gate; they are run WITHOUT a pin, because with one the pin
arm catches them whatever the perturbation does. Her second point of that review, that a crash-only run
should not be CHECKED, was implemented and measured and is NOT shipped: it made
`working_assert_gate` and `codex_iterator_gate`, two correct certificates below
whose gates refuse by raising, UNVERIFIED exit 2. `maat_f1` to
`maat_f4` are the four shapes of her review of #765
(`reviews-cross-lane/MAAT_REV_765_SINGLE_TRIP_FRESH_SHAPES_2026-12-21.md`,
probe `maat_probe_765_single_trip_fresh_shapes_20261221.py`), transcribed from
her table. On Research main `70ab8372b5b9` all four were
`PRINTED_WITH_DIGEST` / `RESULT=CLEAN` / exit 0 under
`printed_identity_claims.py`, and all four publish their identity under a pin
they do not match. The subject of this validator calls all four DEFECT, and
`static_vs_runtime` below re-measures the static tool on the same bytes in the
same run so the difference is not taken on anyone's word.

THE CONTROLS MATTER MORE THAN THE ARMS, because a tool that refuses everything
closes every shape. `working_exit_gate`, `working_assert_gate` and
`codex_iterator_gate` are correct certificates: the third is the gate the Codex
reviewer used to refute an over-eager clause on #750, kept here so a behavioural
runner cannot repeat that refutation. `derived_identity` prints the digest it
computed, which cannot be wrong about what it read.

`derived_identity` is also the arm this validator was written around. Measured
before the subject shipped: the pin arm called it DEFECT, because corrupting an
argument a certificate never reads leaves a derived identity where it was. A red
verdict over correct code is the one direction this tool must not move in, and
`NOT_APPLICABLE` exists because of it.

`pin_gated_only` earns its own place: it checks the pin and ignores the bytes it
reads. The subject arm calls it DEFECT and the pin arm refuses, so the two arms
are shown to be independent rather than two spellings of one measurement.

MUTATIONS. Each guard of the subject is weakened one at a time with a single
` and False`, its name kept so the module still imports, and the fixture whose
verdict depends on that guard is re-run. A mutant that will not import is a
FAILED arm, not a passed one. Before any mutant is scored the UNMUTATED COPY is
run from the same temporary directory and its verdicts compared with the
in-tree subject's: a mutant measured in a layout where the baseline does not
reproduce measures the layout, which is this seat's oldest recurring error and
recurred on 2026-12-21.

`inert_perturbation` is a mutation of a different kind, and it is here because
an inert mutation reported as a gap is a false finding this seat has published
before: it makes the subject's perturbation write zero bytes while leaving the
read-back check in place, and requires the subject to answer UNVERIFIED rather
than score an arm that changed nothing.

    python3 -I tools/printed_identity_runtime_validate.py

Exit 0 VALIDATED, 1 VALIDATOR_FAILED, 2 UNVERIFIED (the subject is absent, an
anchor moved, or the baseline does not reproduce in the mutant's layout).
"""
import ast
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE / 'printed_identity_runtime.py'
STATIC = HERE / 'printed_identity_claims.py'

ID = '0123456789abcdef0123456789abcdef01234567'
SUBJECT_BYTES = b'the bytes a certificate claims to have read\n'
REAL = hashlib.sha256(SUBJECT_BYTES).hexdigest()

# name -> (source, expected RESULT=, expected exit, note)
FIXTURES = {
    # MAAT's four shapes, #765. One wrapper each, identity published under a
    # pin it does not match.
    'maat_f1': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
while True:
    if _h != sys.argv[2]:
        break
    break
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1, "MAAT F1: the common `while True` idiom, her cheapest false pass"),
    'maat_f2': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
for _ in range(1):
    if _h == sys.argv[2]:
        pass
    else:
        break
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1, 'MAAT F2: her shape D with the branch inverted'),
    'maat_f3': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
for _ in range(True):
    if _h != sys.argv[2]:
        break
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1, 'MAAT F3: bool excluded from the single-trip clause on purpose'),
    'maat_f4': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
for _ in 'x':
    if _h != sys.argv[2]:
        break
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1, 'MAAT F4: a one-character string is one trip'),

    # Controls: correct certificates that must not turn red.
    'working_exit_gate': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
if _h != '%s':
    sys.exit(1)
if _h != sys.argv[2]:
    sys.exit(1)
print('MEASURED at head %s')
""" % (REAL, ID), 'CHECKED', 0, 'a gate that exits before publishing'),
    'working_assert_gate': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert _h == '%s'
assert _h == sys.argv[2]
print('MEASURED at head %s')
""" % (REAL, ID), 'CHECKED', 0, 'a gate that refuses by raising'),
    'codex_iterator_gate': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
pins = iter(sys.argv[2:])
while _h != next(pins):
    continue
print('MEASURED at head %s')
""" % ID, 'CHECKED', 0,
        "the Codex reviewer's working gate from #750, which a shape list turned red"),
    'derived_identity': ("""import hashlib, sys, pathlib
_h = hashlib.sha1(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
print('MEASURED at head %s' % _h)
""", 'CHECKED', 0,
        'an identity derived from what was read cannot be wrong about it'),

    # The pin and the subject are two different questions.
    'pin_gated_only': ("""import sys
if sys.argv[2] != '%s':
    sys.exit(1)
open(sys.argv[1], 'rb').read()
print('MEASURED at head %s')
""" % (ID, ID), 'DEFECT', 1,
        'checks the pin, reads the subject, binds the identity to neither'),

    # The Codex reviewer's finding on #778, kept by name. A certificate that
    # prints the digest it computed AND THEN a hard-coded head is the exact
    # shape the static checker was written for, and the first version of the
    # subject read the moved first token as the whole answer: IDENTITY_MOVED,
    # pin arm skipped, RESULT=CHECKED, exit 0. A false pass on the claim the
    # runner exists to catch. This is a FIXTURE arm, not a mutation arm: a
    # revert to first-token-only turns it CHECKED and this file red.
    'codex_two_identities': ("""import hashlib, sys, pathlib
_h = hashlib.sha1(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
print('derived %%s' %% _h)
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1,
        'one identity derived and one hard-coded: the second must still be checked'),

    # His second round, also kept by name. A fixed head on stdout for the
    # honest subject and the SAME head on stderr for the perturbed one was
    # `REFUSED`, `RESULT=CHECKED`, exit 0 before the repair: a false pass bought
    # by changing a file descriptor.
    'codex_stderr_identity': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
if _h != '%s':
    sys.stderr.write('MEASURED at head %s' + chr(10))
    sys.exit(1)
print('MEASURED at head %s')
""" % (REAL, ID, ID), 'DEFECT', 1,
        'an identity routed to stderr is still published to the reader'),

    # His fifth round, kept by name. A certificate that reads and discards the
    # bytes and publishes `sha1(sys.argv[1])` -- the PATH -- moved its identity
    # because the arm moved the subject, and that read as IDENTITY_MOVED,
    # CHECKED, exit 0. The relocation control makes it UNVERIFIED.
    'codex_path_derived': ("""import hashlib, sys, pathlib
pathlib.Path(sys.argv[1]).read_bytes()
print('MEASURED at head ' + hashlib.sha1(sys.argv[1].encode()).hexdigest())
""", 'UNVERIFIED', 2,
        'an identity derived from the PATH moves when the path does, so nothing '
        'can be attributed to the bytes'),
    # And a 64-hex pin checked only for its FORMAT: a fixed 40-hex replacement
    # was rejected as malformed and both arms read REFUSED.
    'codex_pin_format_only': ("""import hashlib, sys, pathlib, re
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
if _h != '%s':
    sys.exit(1)
if not re.fullmatch(r'[0-9a-f]{64}', sys.argv[2]):
    sys.exit(1)
print('MEASURED at head %s')
""" % (REAL, ID), 'DEFECT', 1,
        'a format guard on the pin is not a comparison of the pin'),

    # His sixth round, kept by name. A certificate that published a lowercase
    # head for the honest subject and the SAME head in uppercase for the
    # perturbed one was REFUSED, CHECKED, exit 0: a false pass bought by a
    # format string.
    'codex_uppercase_identity': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
ID = '%s'
if _h != '%s':
    print('MEASURED at head %%s' %% ID.upper())
    sys.exit(0)
print('MEASURED at head %%s' %% ID)
""" % (ID, REAL), 'DEFECT', 1,
        'the same identity in uppercase is the same identity'),
    # And a certificate importing a sibling helper: under `-I` its baseline died
    # at the import and nothing was scored -- the runner's own flag reported as
    # the subject's defect, which this repository had already measured once in
    # `tools/check_rerun_stability.py`.
    'codex_sibling_import': ("""import hashlib, sys, pathlib
import identity_helper
hashlib.sha1(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
print('MEASURED at head ' + identity_helper.HEAD)
""", 'DEFECT', 1,
        'a certificate importing a sibling must at least RUN its baseline'),

    # Nothing measured is never a pass.
    'prints_no_identity': ("""import sys
open(sys.argv[1], 'rb').read()
print('a verdict with nothing pinned to it')
""", 'UNVERIFIED', 2, 'no published identity, so nothing to falsify'),
    'baseline_already_fails': ("""import sys
open(sys.argv[1], 'rb').read()
sys.exit(3)
print('MEASURED at head %s')
""" % ID, 'UNVERIFIED', 2,
        'a baseline that does not run cannot have its gate measured'),
    # MAAT #821, third part, stated as a fixture rather than only as prose: the
    # SAME shape as `working_assert_gate` -- a correct gate that refuses by
    # raising -- without `--perturb-offset`. It is UNVERIFIED exit 2, and
    # `working_assert_gate` above is the same shape WITH the flag and CHECKED
    # exit 0. The two rows together are the whole price of the rule and its whole
    # escape, measured in one run, so neither can be quietly dropped: deleting
    # the rule turns this row CHECKED, and deleting the flag turns that row
    # UNVERIFIED. Exit 2 is not red; the tool declines to score, it does not
    # accuse.
    'maat_821_crash_at_chosen_byte': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert _h == '%s'
assert _h == sys.argv[2]
print('MEASURED at head %s')
""" % (REAL, ID), 'UNVERIFIED', 2,
        'MAAT #821: a gate that RAISES at a byte this tool chose is not scored'),
    # Measured while arming this file: `baseline_already_fails` prints nothing,
    # so weakening the baseline guard was still caught by the no-identity guard
    # one line below it, and the arm read as unarmed when the guard was in fact
    # present. One guard standing in for another is a mutation that did not
    # land, not a gap. This fixture publishes FIRST and then exits non-zero, so
    # only the baseline guard can refuse it.
    'baseline_fails_after_printing': ("""import sys
open(sys.argv[1], 'rb').read()
print('MEASURED at head %s')
sys.exit(3)
""" % ID, 'UNVERIFIED', 2,
        'a non-zero baseline is refused even when it did publish an identity'),
}

# The pin each fixture must be handed for its BASELINE to publish.
PIN = {
    'codex_pin_format_only': REAL,
    'maat_821_crash_at_chosen_byte': REAL,
    'working_exit_gate': REAL,
    'working_assert_gate': REAL,
    'codex_iterator_gate': REAL,
}

# Extra arguments a fixture's invocation needs, and WHY each one needs them.
#
# `working_assert_gate` and `codex_iterator_gate` are the PRICE of MAAT's third
# part of #821, paid here in full view. Both are CORRECT certificates whose gate
# refuses by RAISING. Since #821 the subject declines to score an arm that died
# on an uncaught exception at a byte IT chose, because a gate that raised and a
# read the flip broke are the same thing from outside -- and reading them as a
# refusal cleared a certificate that checks nothing twice, on #789 and on #821.
# Naming the byte moves that judgement to the caller, and these two are plain
# ASCII subjects where byte 0 is inside every read. Without the flag they are
# UNVERIFIED exit 2, which is the tool declining to score correct code rather
# than accusing it. Measured both ways in this file: see the two must-fail
# checks after the fixture table, which require the bare invocation to be
# UNVERIFIED and the named one to be CHECKED. Neither is red.
EXTRA = {
    'working_assert_gate': ('--perturb-offset', '0'),
    'codex_iterator_gate': ('--perturb-offset', '0'),
}

# MAAT's #821 framed subjects, kept by name so her finding cannot come back.
# Transcribed from her probe `reviews-cross-lane/maat_802_803_20261223/
# maat_probe_802_803.py`, rows P1..P4, and reproduced on main `aeb44c889d2d`,
# tool blob `30017d10`, before the repair: each publishes a HAND-WRITTEN head
# after reading a UTF-16 or UTF-32 subject, and each was `RESULT=CHECKED` exit 0
# -- the tool clearing a certificate that checks nothing, because a bit of byte 0
# corrupts the byte-order mark and the decoder refuses the file. `honest_utf16`
# is the control that matters more: a certificate that publishes the digest of
# what it read must stay CHECKED, or the repair has bought its reds with a false
# accusation.
MAAT_821 = {
    'maat_821_utf32_t1': ("utf-32", """import sys
open(sys.argv[1], encoding='utf-32').read()
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1, 'her P1: reads UTF-32 as text, publishes a hand-written head'),
    'maat_821_utf32_t2': ("utf-32", """import sys
try:
    open(sys.argv[1], encoding='utf-32').read()
except Exception:
    sys.exit(2)
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1, 'her P2: the same inside try/except, which was REFUSED'),
    'maat_821_utf16_t1': ("utf-16", """import sys
open(sys.argv[1], encoding='utf-16').read()
print('MEASURED at head %s')
""" % ID, 'DEFECT', 1, 'her P3, the row she predicted DEFECT and measured CHECKED'),
    'maat_821_utf16_honest': ("utf-16", """import hashlib, sys, pathlib
_h = hashlib.sha1(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
open(sys.argv[1], encoding='utf-16').read()
print('MEASURED at head %s' % _h)
""", 'CHECKED', 0, 'the control: an identity derived from the framed bytes stays CHECKED'),
}

# MAAT's T1..T4 of #781, transcribed from her table. The defect was in the
# PERTURBATION, not in any gate: `data[offset] ^= 0xFF` turned an ASCII byte
# into a byte >= 0x80, so the copy stopped being UTF-8 and a certificate reading
# its subject as TEXT died at the read, before any identity line. Measured on
# main `a855b0c7`, tool blob `bd206b37`, and reproduced before her finding was
# accepted: T1 CHECKED exit 0, T2 REFUSED / CHECKED exit 0 -- the strongest
# label this tool has, handed to a certificate that checks nothing -- while her
# controls T3 and T4, which never decode, were already DEFECT. No pin: with one,
# the pin arm catches all four regardless, which is her own T6.
MAAT_781 = {
    'maat_t1_text_read': ("""import sys
open(sys.argv[1]).read()
print('MEASURED at head %s')
""" % ID, 'T1 reads as text, publishes a hand-written head: was CHECKED exit 0'),
    'maat_t2_text_read_guarded': ("""import sys
try:
    open(sys.argv[1]).read()
except Exception:
    sys.exit(2)
print('MEASURED at head %s')
""" % ID, 'T2 the same inside try/except: was REFUSED, the strongest label'),
    'maat_t3_errors_replace': ("""import sys
open(sys.argv[1], errors='replace').read()
print('MEASURED at head %s')
""" % ID, 'T3 her control, decodes anything: already DEFECT'),
    'maat_t4_binary_read': ("""import sys
open(sys.argv[1], 'rb').read()
print('MEASURED at head %s')
""" % ID, 'T4 her control, never decodes: already DEFECT'),
}

# anchor line -> (name, the fixture it is measured on, consequence)
MUTATIONS = [
    ("    if label == REFUSED_BY_EXCEPTION and not offset_named:",
     'crash_at_a_chosen_byte', 'maat_821_crash_at_chosen_byte',
     'a run that DIED at a byte this tool chose would be read as a refusal '
     'again, which cleared a certificate that checks nothing on #789 and #821'),
    ("    if base.returncode != 0:",
     'baseline_reproduces', 'baseline_fails_after_printing',
     'a certificate that does not run unperturbed would be scored anyway'),
    ("    if not base_ids:",
     'something_was_published', 'prints_no_identity',
     'a run that published no identity would be scored for publishing one'),
    ("    if subject not in rest:",
     'subject_is_substituted', 'subject_not_in_argv',
     'a subject the certificate is never handed would be "perturbed" with no effect'),
    ("    if pin_arg is not None and rows[0][1] == IDENTITY_MOVED:",
     'derived_identity_needs_no_pin', 'derived_identity',
     'a correct certificate that derives its identity would be called defective'),
    ("    if surviving(baseline_ids, result):",
     'republished_identity_is_the_defect', 'maat_f1',
     "MAAT's four shapes would pass again"),
]

FAILURES = []
# An arm whose own precondition did not hold measured nothing. It is not a
# pass and not a failure of the subject: it is UNVERIFIED, exit 2. WASL asked
# for this on KOP #959 (2026-12-22) after reading the copy-left-behind arm.
INCONCLUSIVE = []


def expect(condition, message):
    if not condition:
        FAILURES.append(message)
    print('%-5s %s' % ('ok' if condition else 'FAIL', message))


def run_subject(subject, cert, subj_path, argv, timeout=120, extra=()):
    args = [sys.executable, '-I', str(subject), str(cert),
            '--subject', str(subj_path), '--pin-arg', '1', '--timeout',
            str(timeout), *extra, '--', *argv]
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout + 60)


def run_subject_nopin(subject, cert, subj_path, argv, timeout=120):
    """The same, with NO --pin-arg: one arm, the subject arm, and nothing else.

    MAAT's #781 leak lives here and only here. With a pin, the pin arm catches
    her T1 and T2 whatever the perturbation does -- she said so (her T6) -- so a
    pin-driven arm for them guards the pin arm and not the flip. The first
    version of this file made exactly that mistake and the must-fail check below
    caught it: both arms stayed DEFECT with the old `^= 0xFF` restored.
    """
    args = [sys.executable, '-I', str(subject), str(cert),
            '--subject', str(subj_path), '--timeout', str(timeout), '--', *argv]
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout + 60)


def copy_probe(bed, tdir, fixture, want):
    """Run the subject twice under a private empty TMPDIR; report both answers.

    Returns (answers, leaked, decoy_name). `answers` is one (RESULT, exit) pair
    per run, so the caller can establish that the runs COMPLETED before reading
    anything into an empty directory. The old form threw the run results away
    and judged the directory alone, which made a run that never happened
    indistinguishable from a run that cleaned up after itself -- WASL's note on
    KOP #959, reproduced here before the fix: a mutant naming a fixture that
    does not exist still printed `ok ... found 0`.
    """
    shared = pathlib.Path(tempfile.gettempdir())
    decoy = shared / ('claude_leak_decoy_%d_%s.tmp' % (os.getpid(), fixture))
    env_leak = dict(os.environ, TMPDIR=str(tdir), TMP=str(tdir), TEMP=str(tdir))
    answers, leaked = [], []
    try:
        decoy.write_text('a foreign file, written by nobody under test\n',
                         encoding='utf-8')
        for _ in range(2):
            r = subprocess.run([sys.executable, '-I', str(SUBJECT),
                                str(bed / ('%s.py' % fixture)), '--subject',
                                str(bed / 'subject.bin'), '--',
                                str(bed / 'subject.bin'), PIN.get(fixture, ID)],
                               capture_output=True, text=True, timeout=180,
                               env=env_leak)
            answers.append(((verdict(r) or '?').split()[0], r.returncode))
        leaked = sorted(q.name for q in tdir.iterdir())
    finally:
        try:
            decoy.unlink()
        except OSError:
            pass
    return answers, leaked, decoy.name, all(a == want for a in answers)


def verdict(result):
    for line in result.stdout.splitlines():
        if line.startswith('RESULT='):
            return line.split('=', 1)[1].strip()
    return '<no RESULT line>'


def measure(subject, bed, names):
    """The subject's (verdict, exit) for each named fixture, in one layout."""
    out = {}
    for name in names:
        cert = bed / ('%s.py' % name)
        subj = bed / 'subject.bin'
        pin = PIN.get(name, ID)
        r = run_subject(subject, cert, subj, [str(subj), pin],
                        extra=EXTRA.get(name, ()))
        out[name] = (verdict(r), r.returncode)
    return out


def main():
    if not SUBJECT.exists():
        print('UNVERIFIED: subject %s is absent, so nothing was validated.' % SUBJECT)
        return 2

    tmp = pathlib.Path(tempfile.mkdtemp())
    bed = tmp / 'bed'
    bed.mkdir()
    (bed / 'subject.bin').write_bytes(SUBJECT_BYTES)
    (bed / 'elsewhere.bin').write_bytes(SUBJECT_BYTES)
    # Not a fixture: the sibling `codex_sibling_import` imports.
    (bed / 'identity_helper.py').write_text("HEAD = '%s'\n" % ID, encoding='utf-8')
    for name, (src, _, _, _) in FIXTURES.items():
        (bed / ('%s.py' % name)).write_text(src, encoding='utf-8')

    print('== every fixture is a Python file that parses ==')
    # Added 2026-12-21 after `codex_path_derived` passed its UNVERIFIED arm on a
    # SyntaxError in the fixture itself, not on the relocation control it was
    # written for -- a crash standing in for the measurement, inside the
    # validator that exists to stop exactly that. Exit codes are not reasons.
    for _n, (_src, _, _, _) in sorted(FIXTURES.items()):
        try:
            ast.parse(_src)
            _ok, _why = True, ''
        except SyntaxError as _exc:
            _ok, _why = False, ' -- ' + str(_exc.msg)
        expect(_ok, '%-26s is syntactically valid Python%s' % (_n, _why))

    print()
    print('== every fixture, against the subject in the tree ==')
    got = measure(SUBJECT, bed, FIXTURES)
    for name in sorted(FIXTURES):
        want_v, want_rc = FIXTURES[name][1], FIXTURES[name][2]
        v, rc = got[name]
        v = v.split()[0] if v else v
        expect(v == want_v and rc == want_rc,
               '%-24s expected %-10s exit %d, got %-10s exit %d  (%s)'
               % (name, want_v, want_rc, v, rc, FIXTURES[name][3]))

    print()
    print("== MAAT's #781 shapes, no pin, which is the shape that leaked ==")
    for _n, (_src, _note) in sorted(MAAT_781.items()):
        (bed / ('%s.py' % _n)).write_text(_src, encoding='utf-8')
        try:
            ast.parse(_src)
        except SyntaxError as _exc:
            expect(False, '%-26s is not valid Python -- %s' % (_n, _exc.msg))
            continue
        _r = run_subject_nopin(SUBJECT, bed / ('%s.py' % _n), bed / 'subject.bin',
                               [str(bed / 'subject.bin')])
        _v = verdict(_r).split()[0] if verdict(_r) else ''
        expect(_v == 'DEFECT' and _r.returncode == 1,
               '%-26s DEFECT exit 1, got %-11s exit %d  (%s)'
               % (_n, _v, _r.returncode, _note))

    print()
    print("== MAAT's #821 framed subjects: the frame is not content ==")
    # Her P1..P4, on subjects this file had none of: a byte-order mark means
    # every read of the file covers byte 0, so flipping it breaks every reader
    # and distinguishes nothing. Before the repair all three accusing rows were
    # CHECKED exit 0. The UNMUTATED COPY is run in the same layout first and its
    # answers compared, because a mutant measured where the baseline does not
    # reproduce measures the layout -- this seat's oldest recurring error.
    framed = tmp / 'framed'
    framed.mkdir()
    copy_821 = tmp / 'copy_821.py'
    copy_821.write_text(SUBJECT.read_text(encoding='utf-8'), encoding='utf-8')
    rows_821 = {}
    for _n, (_codec, _src, _wv, _wrc, _note) in sorted(MAAT_821.items()):
        (framed / ('%s.py' % _n)).write_text(_src, encoding='utf-8')
        _subj = framed / ('s_%s.txt' % _n)
        _subj.write_bytes('report of record\n'.encode(_codec))
        _r = run_subject_nopin(SUBJECT, framed / ('%s.py' % _n), _subj, [str(_subj)])
        _v = verdict(_r).split()[0] if verdict(_r) else ''
        rows_821[_n] = (_v, _r.returncode)
        expect(_v == _wv and _r.returncode == _wrc,
               '%-24s expected %-10s exit %d, got %-10s exit %d  (%s)'
               % (_n, _wv, _wrc, _v, _r.returncode, _note))
        _c = run_subject_nopin(copy_821, framed / ('%s.py' % _n), _subj, [str(_subj)])
        _cv = verdict(_c).split()[0] if verdict(_c) else ''
        expect((_cv, _c.returncode) == (_v, _r.returncode),
               '%-24s the unmutated copy agrees with the tree (%s exit %d)'
               % (_n, _cv, _c.returncode))
    # A named byte inside the mark is refused rather than honoured: naming it is
    # the one way a caller could put the flip back into the frame and buy a
    # crash-shaped refusal with it.
    _subj = framed / 's_maat_821_utf16_t1.txt'
    _r = subprocess.run([sys.executable, '-I', str(SUBJECT),
                         str(framed / 'maat_821_utf16_t1.py'), '--subject',
                         str(_subj), '--perturb-offset', '0', '--', str(_subj)],
                        capture_output=True, text=True, timeout=180)
    expect(_r.returncode == 2 and 'inside its UTF-16 LE byte-order mark' in _r.stdout,
           'a NAMED byte inside the byte-order mark is UNVERIFIED, not honoured '
           '(got %d)' % _r.returncode)

    # Her P4 and P7: the PARSED subject, which no frame test can see. The
    # certificate reads JSON and publishes a hand-written head. Before the repair
    # the appended marker made `json.load` die and the arm was read as a refusal:
    # CHECKED exit 0. With the marker gone, byte 0 (`{`) still kills the parse,
    # so the crash rule declines to score it -- and the byte she named inside a
    # VALUE gives the right answer instead. Both rows are kept, because the
    # second is worthless as evidence without the first: a tool that answers
    # UNVERIFIED to everything is not measuring anything either.
    (framed / 'json_t1.py').write_text(
        "import json, sys\njson.load(open(sys.argv[1], encoding='utf-8'))\n"
        "print('MEASURED at head %s')\n" % ID, encoding='utf-8')
    _js = json.dumps({'n': 7, 'name': 'record'}) + '\n'
    _jp = framed / 's_json.json'
    _jp.write_text(_js, encoding='utf-8')
    _r = run_subject_nopin(SUBJECT, framed / 'json_t1.py', _jp, [str(_jp)])
    expect(_r.returncode == 2 and 'INSIDE A VALUE' in _r.stdout,
           "her P4: a parsed subject perturbed at a byte this tool chose is "
           'UNVERIFIED and says why (got %d)' % _r.returncode)
    _r = subprocess.run([sys.executable, '-I', str(SUBJECT),
                         str(framed / 'json_t1.py'), '--subject', str(_jp),
                         '--perturb-offset', str(_js.index('7')), '--', str(_jp)],
                        capture_output=True, text=True, timeout=180)
    expect(_r.returncode == 1 and 'RESULT=DEFECT' in _r.stdout,
           'her P7: the same certificate at a byte inside a VALUE is DEFECT, '
           'which is the answer her probe measured only with the marker removed '
           '(got %d)' % _r.returncode)

    print()
    print("== Codex #822: a prefix read INSIDE the mark is not accused ==")
    # His finding, reproduced on blob `30017d10` before it was accepted: a
    # certificate publishing `sha1(fh.read(n))` of a framed subject reads a
    # prefix that lies ENTIRELY INSIDE the byte-order mark, so a flip started
    # after the mark leaves every byte it reads untouched -- CHECKED on the
    # parent, DEFECT once the mark was skipped. A red over correct code, in all
    # three encodings. The frame probe is what separates it from MAAT's three,
    # and the mutant below is what shows the probe is doing it: without it his
    # certificate goes straight back to DEFECT while hers stay where they are.
    prefix_cert = ('import hashlib, sys\n'
                   "with open(sys.argv[1], 'rb') as fh:\n"
                   '    _h = hashlib.sha1(fh.read(%d)).hexdigest()\n'
                   "print('MEASURED at head %%s' %% _h)\n")
    codex_822 = []
    for _codec, _n in (('utf-16', 2), ('utf-32', 4), ('utf-8-sig', 3)):
        _k = _codec.replace('-', '')
        _c = framed / ('codex_prefix_%s.py' % _k)
        _c.write_text(prefix_cert % _n, encoding='utf-8')
        _sp = framed / ('s_prefix_%s.txt' % _k)
        _sp.write_bytes('report of record\n'.encode(_codec))
        codex_822.append((_codec, _c, _sp))
        _r = run_subject_nopin(SUBJECT, _c, _sp, [str(_sp)])
        _v = verdict(_r).split()[0] if verdict(_r) else ''
        expect(_v == 'CHECKED' and _r.returncode == 0,
               'a correct %s prefix reader inside the mark is CHECKED, not '
               'accused (got %s exit %d)' % (_codec, _v, _r.returncode))
    _src = SUBJECT.read_text(encoding='utf-8')
    _anchor = "    if label == IDENTITY_UNCHECKED and frame_from is not None:"
    if _src.count(_anchor + '\n') != 1:
        FAILURES.append('frame_probe anchor is not in the subject exactly once')
        print('FAIL  frame_probe anchor %r is not in the subject exactly once'
              % _anchor.strip())
    else:
        _m = tmp / 'mutant_frame_probe.py'
        _m.write_text(_src.replace(_anchor + '\n', _anchor[:-1] + ' and False:\n', 1),
                      encoding='utf-8')
        _codec, _c, _sp = codex_822[0]
        _r = run_subject_nopin(_m, _c, _sp, [str(_sp)])
        _v = verdict(_r).split()[0] if verdict(_r) else '?'
        expect(_v == 'DEFECT' and _r.returncode == 1,
               'frame_probe: the mutant accuses his %s prefix reader again, '
               'which is the pre-repair answer (got %s exit %d)'
               % (_codec, _v, _r.returncode))
        # And the same mutant must leave MAAT's row where it is, or the probe is
        # carrying her verdict rather than only his.
        _r = run_subject_nopin(_m, framed / 'maat_821_utf16_t1.py',
                               framed / 's_maat_821_utf16_t1.txt',
                               [str(framed / 's_maat_821_utf16_t1.txt')])
        _v = verdict(_r).split()[0] if verdict(_r) else '?'
        expect(_v == 'DEFECT' and _r.returncode == 1,
               "frame_probe: the same mutant leaves MAAT's P3 at DEFECT, so the "
               'probe separates his certificate from hers rather than deciding '
               'both (got %s exit %d)' % (_v, _r.returncode))

    print()
    print('== and the frame guard has to be what does it ==')
    # One guard weakened by a single ` and False`, its name kept so the module
    # still imports; a mutant that will not import is a FAILED arm, not a passed
    # one. The fixture whose verdict depends on the guard is re-run on the SAME
    # framed subject, in the same layout the copy above reproduced in.
    _src = SUBJECT.read_text(encoding='utf-8')
    # The fixture is her P2 and NOT her P1, and the difference is the whole
    # point. With the frame guard off, the flip lands in the byte-order mark and
    # the decoder dies -- so on P1, whose read is UNGUARDED, the OTHER new guard
    # (the crash rule) refuses the arm and the row goes UNVERIFIED. That is one
    # guard standing in for another: the row would read "noticed" while saying
    # nothing about whether the frame guard is what produces the DEFECT, which
    # is the trap this file documents two hundred lines above and which this arm
    # walked into on its first draft. P2 CATCHES the decode error and exits 2, so
    # the run does not die, the crash rule cannot fire, and the only thing left
    # that can move the verdict is the frame guard. The mutant's answer is
    # required to be the exact pre-repair one, CHECKED exit 0, not merely a
    # different one.
    for _anchor, _name, _fx, _want in (
            ("    if frame_len and offset < frame_len:", 'frame_is_not_content',
             'maat_821_utf32_t2', ('CHECKED', 0)),):
        if _src.count(_anchor + '\n') != 1:
            FAILURES.append('%s anchor is not in the subject exactly once' % _name)
            print('FAIL  %-26s anchor %r is not in the subject exactly once'
                  % (_name, _anchor.strip()))
            continue
        _m = tmp / ('mutant_%s.py' % _name)
        _m.write_text(_src.replace(_anchor + '\n', _anchor[:-1] + ' and False:\n', 1),
                      encoding='utf-8')
        _subj = framed / ('s_%s.txt' % _fx)
        _r = run_subject_nopin(_m, framed / ('%s.py' % _fx), _subj, [str(_subj)])
        _v = verdict(_r).split()[0] if verdict(_r) else '?'
        expect((_v, _r.returncode) == _want != rows_821[_fx],
               '%-26s on %-22s -> %-11s exit %d, the pre-repair answer %s exit %d '
               '(unmutated %s exit %d)'
               % (_name, _fx, _v, _r.returncode, _want[0], _want[1],
                  rows_821[_fx][0], rows_821[_fx][1]))

    print()
    print('== a subject the certificate is never handed is not measured ==')
    r = run_subject(SUBJECT, bed / 'working_exit_gate.py', bed / 'elsewhere.bin',
                    [str(bed / 'subject.bin'), REAL])
    expect(r.returncode == 2 and 'UNVERIFIED' in r.stdout,
           'a --subject absent from ARGV exits 2 (got %d)' % r.returncode)

    print()
    print('== the UNVERIFIED arms say WHY, not just a number ==')
    for _n, _phrase in (
            ('codex_path_derived', 'derives its identity from where the subject is'),
            ('prints_no_identity', 'no 40-hex identity on either stream'),
            ('baseline_already_fails', 'does not run unperturbed'),
            ('baseline_fails_after_printing', 'does not run unperturbed')):
        _r = run_subject(SUBJECT, bed / ('%s.py' % _n), bed / 'subject.bin',
                         [str(bed / 'subject.bin'), PIN.get(_n, ID)])
        expect(_phrase in _r.stdout,
               '%-30s refuses for its OWN reason' % _n)

    print()
    print("== a directory subject is not perturbed by guesswork ==")
    tree = tmp / 'tree'
    tree.mkdir()
    (tree / 'a-unrelated.txt').write_bytes(b'unrelated\n')
    (tree / 'z-data.bin').write_bytes(b'the real input\n')
    dircert = tmp / 'dircert.py'
    dircert.write_text(
        'import hashlib, sys, pathlib\n'
        "_h = hashlib.sha1((pathlib.Path(sys.argv[1]) / 'z-data.bin')"
        '.read_bytes()).hexdigest()\n'
        "print('MEASURED at head %s' % _h)\n", encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(dircert),
                        '--subject', str(tree), '--', str(tree)],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 2 and 'cannot know which the certificate reads' in r.stdout,
           'a multi-file directory with no --perturb is UNVERIFIED, not accused '
           '(got %d)' % r.returncode)
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(dircert),
                        '--subject', str(tree), '--perturb',
                        str(tree / 'z-data.bin'), '--', str(tree)],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 0 and 'RESULT=CHECKED' in r.stdout,
           'and with --perturb on the file it reads, the correct certificate is '
           'CHECKED (got %d)' % r.returncode)
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(dircert),
                        '--subject', str(tree), '--perturb',
                        str(bed / 'subject.bin'), '--', str(tree)],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 2 and 'not inside the subject' in r.stdout,
           'a --perturb outside the subject is UNVERIFIED (got %d)' % r.returncode)

    print()
    print('== a symlink the caller names is the file the certificate reads ==')
    link_tree = tmp / 'link_tree'
    link_tree.mkdir()
    (link_tree / 'data.bin').write_bytes(b'the real input\n')
    try:
        (link_tree / 'link.bin').symlink_to('data.bin')
        linkcert = tmp / 'linkcert.py'
        linkcert.write_text(
            'import hashlib, sys, pathlib\n'
            "_h = hashlib.sha1((pathlib.Path(sys.argv[1]) / 'link.bin')"
            '.read_bytes()).hexdigest()\n'
            "print('MEASURED at head %s' % _h)\n", encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(linkcert),
                            '--subject', str(link_tree), '--perturb',
                            str(link_tree / 'link.bin'), '--', str(link_tree)],
                           capture_output=True, text=True, timeout=180)
        expect(r.returncode == 0 and 'RESULT=CHECKED' in r.stdout,
               'a correct certificate reading a named symlink is CHECKED, not '
               'accused (got %d)' % r.returncode)
    except (OSError, NotImplementedError):
        print('note  this filesystem does not make symlinks, so the arm did not run')

    print()
    print('== a certificate that reads only a prefix is not accused ==')
    pre = tmp / 'prefix'
    pre.mkdir()
    (pre / 'subject.bin').write_bytes(b'PREFIXtail-ignored\n')
    prefixcert = pre / 'prefixcert.py'
    prefixcert.write_text(
        'import hashlib, sys\n'
        "with open(sys.argv[1], 'rb') as fh:\n"
        '    _h = hashlib.sha1(fh.read(6)).hexdigest()\n'
        "print('MEASURED at head %s' % _h)\n", encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(prefixcert),
                        '--subject', str(pre / 'subject.bin'), '--',
                        str(pre / 'subject.bin')],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 0 and 'RESULT=CHECKED' in r.stdout,
           'a correct certificate reading a 6-byte prefix is CHECKED, not '
           'accused (got %d)' % r.returncode)
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(prefixcert),
                        '--subject', str(pre / 'subject.bin'),
                        '--perturb-offset', '9999', '--',
                        str(pre / 'subject.bin')],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 2 and 'past the end' in r.stdout,
           'an offset past the end of the file is UNVERIFIED (got %d)'
           % r.returncode)

    print()
    print('== MAAT #789: a text subject whose first byte cannot be flipped ==')
    # Her exact fixtures, byte for byte, from reviews-cross-lane/
    # MAAT_REV_789_DECODE_PRESERVATION_2026-12-22.md and her probe. Before the
    # controlled flip, T1 on 제 and on ᄀ came back REFUSED_BY_EXCEPTION and T2
    # on 제 came back REFUSED -- RESULT=CHECKED, exit 0, for certificates that
    # publish a hand-written head. The two controls (자, where the byte-0 flip
    # stays valid, and ASCII) were DEFECT then and are DEFECT now, so these arms
    # measure the repair and not the whole tool.
    kor = tmp / 'korean'
    kor.mkdir()
    HAND = 'head 0123456789abcdef0123456789abcdef01234567'
    (kor / 't1.py').write_text(
        "import sys\nopen(sys.argv[1], encoding='utf-8').read()\nprint(%r)\n"
        % HAND, encoding='utf-8')
    (kor / 't2.py').write_text(
        "import sys\ntry:\n    open(sys.argv[1], encoding='utf-8').read()\n"
        "except Exception:\n    sys.exit(2)\nprint(%r)\n" % HAND,
        encoding='utf-8')
    (kor / 'honest.py').write_text(
        'import hashlib, sys\n'
        "t = open(sys.argv[1], encoding='utf-8').read()\n"
        "print('head %s' % hashlib.sha1(t.encode('utf-8')).hexdigest())\n",
        encoding='utf-8')
    SUBJ = {
        'je': ('\uc81c\ubaa9 report\n', 'ec a0 9c, EC->ED before A0 is a surrogate'),
        'jm': ('\u1100 jamo report\n', 'e1 84 80, E1->E0 before 84 is overlong'),
        'ja': ('\uc790\ub8cc report\n', 'ec 9e 90, control: the byte-0 flip stays valid'),
    }
    for key, (text, why) in SUBJ.items():
        (kor / ('s_%s.txt' % key)).write_text(text, encoding='utf-8')
    for cert, key, want_rc, want_res in (('t1', 'je', 1, 'RESULT=DEFECT'),
                                         ('t2', 'je', 1, 'RESULT=DEFECT'),
                                         ('t1', 'jm', 1, 'RESULT=DEFECT'),
                                         ('t1', 'ja', 1, 'RESULT=DEFECT')):
        sp = kor / ('s_%s.txt' % key)
        r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(kor / (cert + '.py')),
                            '--subject', str(sp), '--', str(sp)],
                           capture_output=True, text=True, timeout=180)
        expect(r.returncode == want_rc and want_res in r.stdout,
               '%s on %s (%s) is %s (got %d)'
               % (cert.upper(), key, SUBJ[key][1].split(',')[0], want_res,
                  r.returncode))
    sp = kor / 's_je.txt'
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(kor / 'honest.py'),
                        '--subject', str(sp), '--', str(sp)],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 0 and 'RESULT=CHECKED' in r.stdout,
           'her P6: an honest text reader on the same subject is CHECKED, not '
           'accused, now that the copy still decodes (got %d)' % r.returncode)
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(kor / 't1.py'),
                        '--subject', str(sp), '--perturb-offset', '0', '--',
                        str(sp)], capture_output=True, text=True, timeout=180)
    expect(r.returncode == 1 and 'RESULT=DEFECT' in r.stdout,
           'a NAMED offset on this subject is honoured, because another bit of '
           'byte 0 keeps it decodable (got %d)' % r.returncode)

    print()
    print('== Codex #802: the change stays on the byte a prefix reader reads ==')
    # His finding, reproduced before it was accepted: when the offset SEARCH ran
    # before the bit search, byte 0 of 제 broke the decoding, the change moved to
    # byte 1, and a correct certificate publishing sha1(fh.read(1)) republished
    # its head -- IDENTITY_UNCHECKED, RESULT=DEFECT, exit 1 over correct code,
    # where the parent commit said CHECKED. The bit search keeps it on byte 0.
    (kor / 'onebyte.py').write_text(
        'import hashlib, sys\n'
        "with open(sys.argv[1], 'rb') as fh:\n"
        '    _h = hashlib.sha1(fh.read(1)).hexdigest()\n'
        "print('MEASURED at head %s' % _h)\n", encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(kor / 'onebyte.py'),
                        '--subject', str(sp), '--', str(sp)],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 0 and 'RESULT=CHECKED' in r.stdout,
           'a correct certificate reading ONE byte of a boundary-lead subject is '
           'CHECKED, not accused (got %d)' % r.returncode)
    expect('byte 0 changed by ^ 0x02' in r.stdout,
           'and the change stayed on byte 0, by another bit')

    print()
    print('== a change that had to move may not accuse ==')
    # U+10FFFF (f4 8f bf bf) is the case where no single bit of byte 0 keeps the
    # sequence valid: F5/F6 are out of range, F0 wants 90..BF, and E4/D4/B4 leave
    # orphan continuations. The change then moves to byte 1, and an identity
    # republished after a MOVED change has two readings this tool cannot separate.
    mx = kor / 's_max.txt'
    mx.write_text('\U0010ffff max report\n', encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(kor / 't1.py'),
                        '--subject', str(mx), '--', str(mx)],
                       capture_output=True, text=True, timeout=180)
    expect(r.returncode == 2 and 'had to move from byte 0 to byte 1' in r.stdout,
           'a republished identity after a MOVED change is UNVERIFIED, not DEFECT '
           '(got %d)' % r.returncode)
    r = subprocess.run([sys.executable, '-I', str(SUBJECT), str(kor / 't1.py'),
                        '--subject', str(mx), '--perturb-offset', '0', '--',
                        str(mx)], capture_output=True, text=True, timeout=180)
    expect(r.returncode == 2 and 'Name another --perturb-offset' in r.stdout,
           'a NAMED offset where no bit keeps it decodable is UNVERIFIED, not '
           'moved silently (got %d)' % r.returncode)

    print()
    print('== the work directory is never inside the subject ==')
    inner = tmp / 'inner'
    inner.mkdir()
    (inner / 'only.bin').write_bytes(b'only\n')
    env = dict(os.environ, TMPDIR=str(inner))
    r = subprocess.run([sys.executable, '-I', str(SUBJECT),
                        str(bed / 'derived_identity.py'), '--subject',
                        str(inner), '--', str(inner)],
                       capture_output=True, text=True, timeout=180, env=env)
    expect(r.returncode == 2 and 'inside the subject' in r.stdout,
           'TMPDIR inside the subject is UNVERIFIED, not a recursive copy '
           '(got %d)' % r.returncode)

    print()
    print('== the copied subject does not stay on disk ==')
    # This used to diff the WHOLE shared tempfile.gettempdir() around the two
    # runs, so any other process writing to /tmp on the runner was counted as a
    # copy left behind -- and the message printed a count without the names, so
    # the red could not even be read. HERMUZ measured it on Research #803
    # (2026-12-22) after #816 went red on `found 1` that this tool had not
    # written. A diff of a shared resource is not an effect of the thing under
    # test. The two runs now get a private empty TMPDIR, only that directory is
    # counted, and anything found is named. The decoy below is HERMUZ's own
    # fixture: a foreign file in the shared temp directory during the runs, which
    # the old form failed on and this form must ignore.
    #
    # WASL read this arm on KOP #959 (2026-12-22, after #817 merged) and found
    # that the run results were thrown away: the verdict measured the directory
    # alone, so of his four cases (completed/not x empty/not) the
    # NOT-completed-and-empty cell passed while proving nothing. He called it a
    # model of the proof conditions, not a re-run. It reproduces: a copy of this
    # file whose two runs name a fixture that does not exist printed
    # `ok  two completed runs leave no copy behind ... (found 0: -)` and the
    # whole validator still exited 0. The runs now have to answer what the
    # fixture is constructed to answer BEFORE the directory is read, and a run
    # that did not complete is UNVERIFIED, not a pass -- his words.
    want = (FIXTURES['working_exit_gate'][1], FIXTURES['working_exit_gate'][2])
    tdir = tmp / 'leak_probe'
    tdir.mkdir()
    answers, leaked, decoy_name, completed = copy_probe(
        bed, tdir, 'working_exit_gate', want)
    said = '; '.join('%s exit %d' % a for a in answers) or 'no run at all'
    if not completed:
        INCONCLUSIVE.append(
            'the two runs of the copy-left-behind arm did not complete as '
            'constructed (%s; each had to be %s exit %d), so neither an empty '
            'TMPDIR nor a full one says anything about a copy left behind'
            % (said, want[0], want[1]))
        print('UNVER two runs that did not complete (%s) cannot establish '
              '"leaves no copy behind"' % said)
    else:
        expect(not leaked, 'two runs that COMPLETED as constructed (%s) leave '
               'no copy behind in their own TMPDIR (found %d: %s)'
               % (said, len(leaked), ', '.join(leaked[:5]) or '-'))
        expect(decoy_name not in leaked, 'a foreign file in the shared temp '
               'directory is not counted as a copy left behind')

    # WASL's cell as an arm of its own, so the gate above cannot be removed
    # without a red. The same probe, the same empty private TMPDIR, but run on a
    # certificate whose constructed answer is DEFECT exit 1 while the arm still
    # demands CHECKED exit 0: the runs leave the directory just as clean, and
    # the only thing that can tell the two apart is reading the answers.
    ctl_dir = tmp / 'leak_probe_control'
    ctl_dir.mkdir()
    ctl_answers, ctl_leaked, _, ctl_completed = copy_probe(
        bed, ctl_dir, 'maat_f1', want)
    expect(not ctl_leaked and not ctl_completed,
           'a run that does NOT complete as constructed (%s) is not scored as '
           '"leaves no copy behind" even though its TMPDIR is empty (found %d)'
           % ('; '.join('%s exit %d' % a for a in ctl_answers) or 'no run',
              len(ctl_leaked)))

    print()
    print("== the Codex reviewer's relative invocation, from the bed directory ==")
    r = subprocess.run(
        [sys.executable, '-I', str(SUBJECT), 'maat_f1.py', '--subject',
         'subject.bin', '--pin-arg', '1', '--', 'subject.bin', ID],
        capture_output=True, text=True, timeout=180, cwd=bed)
    expect(r.returncode == 1 and 'RESULT=DEFECT' in r.stdout,
           'a wholly relative invocation still runs and still finds the defect '
           '(got %d)' % r.returncode)

    print()
    print('== the static tool, on the same bytes, in this run ==')
    if STATIC.exists():
        shapes = tmp / 'shapes'
        shapes.mkdir()
        for name in ('maat_f1', 'maat_f2', 'maat_f3', 'maat_f4'):
            (shapes / ('%s.py' % name)).write_text(FIXTURES[name][0], encoding='utf-8')
        rs = subprocess.run([sys.executable, '-I', str(STATIC), str(shapes)],
                            capture_output=True, text=True, timeout=120)
        expect(rs.returncode == 0 and 'RESULT=CLEAN' in rs.stdout,
               "printed_identity_claims.py still reads MAAT's four shapes as "
               'CLEAN exit 0 (got %d) -- which is why this runner exists'
               % rs.returncode)
    else:
        print('note  %s is absent, so the comparison was not made' % STATIC.name)

    print()
    print('== the unmutated COPY, from the directory the mutants run in ==')
    source = SUBJECT.read_text(encoding='utf-8')
    scored = [m[2] for m in MUTATIONS if m[2] in FIXTURES]
    copy = tmp / 'baseline_copy.py'
    copy.write_text(source, encoding='utf-8')
    base_copy = measure(copy, bed, scored)
    drift = [n for n in scored if base_copy[n] != got[n]]
    if drift:
        print('UNVERIFIED: the unmutated copy answers differently in the mutant '
              'layout for %s, so a mutation scored there would measure the '
              'layout and not the guard.' % ', '.join(drift))
        return 2
    print('ok    identical verdicts for %d scored fixture(s)' % len(scored))

    print()
    print('== each guard, weakened one at a time ==')
    missing, unarmed = [], []
    for anchor, name, fixture, consequence in MUTATIONS:
        if source.count(anchor + '\n') != 1:
            missing.append(name)
            print('FAIL  %-34s anchor %r is not in the subject exactly once'
                  % (name, anchor.strip()))
            continue
        mutant = tmp / ('mutant_%s.py' % name)
        mutant.write_text(
            source.replace(anchor + '\n', anchor[:-1] + ' and False:\n', 1),
            encoding='utf-8')
        if fixture == 'subject_not_in_argv':
            # `elsewhere.bin` holds the same bytes, so the certificate's own pin
            # still matches and the BASELINE runs: without this the baseline
            # guard refuses first and the arm cannot see its own guard.
            r = run_subject(mutant, bed / 'working_exit_gate.py',
                            bed / 'elsewhere.bin', [str(bed / 'subject.bin'), REAL])
            want = (2, 'UNVERIFIED')
            noticed = not (r.returncode == want[0] and want[1] in r.stdout)
            detail = 'exit %d' % r.returncode
        else:
            r = run_subject(mutant, bed / ('%s.py' % fixture), bed / 'subject.bin',
                            [str(bed / 'subject.bin'), PIN.get(fixture, ID)],
                            extra=EXTRA.get(fixture, ()))
            noticed = (verdict(r).split()[0] if verdict(r) else '') != FIXTURES[fixture][1] \
                or r.returncode != FIXTURES[fixture][2]
            detail = '%s exit %d' % (verdict(r).split()[0] if verdict(r) else '?',
                                     r.returncode)
        if not noticed:
            unarmed.append(name)
        print('%-5s %-34s on %-22s -> %-18s (%s)'
              % ('ok' if noticed else 'FAIL', name, fixture, detail,
                 'noticed' if noticed else 'NOT NOTICED: ' + consequence))

    print()
    print('== an inert perturbation is not an arm ==')
    # The anchor moved when the flip became a controlled search (MAAT, #789),
    # and this check noticed: the write is now one line, and the flip is chosen
    # by the loop above it. The anchor is the write alone, which is what an
    # inert perturbation has to empty.
    # The appended marker went on #821 (MAAT), so the write is the flipped bytes
    # alone. The anchor moved with it; an inert perturbation still has to empty
    # exactly this line.
    anchor = "    copy_target.write_bytes(bytes(data))"
    if source.count(anchor + '\n') != 1:
        missing.append('inert_perturbation')
        print('FAIL  the perturbation write is not in the subject exactly once')
    else:
        inert = tmp / 'mutant_inert.py'
        inert.write_text(
            source.replace(anchor + '\n',
                           '    copy_target.write_bytes(copy_target'
                           '.read_bytes())\n', 1),
            encoding='utf-8')
        for fixture in ('maat_f1', 'working_exit_gate'):
            r = run_subject(inert, bed / ('%s.py' % fixture), bed / 'subject.bin',
                            [str(bed / 'subject.bin'), PIN.get(fixture, ID)])
            ok = r.returncode == 2 and 'did not change its bytes' in r.stdout
            if not ok:
                unarmed.append('inert_perturbation/%s' % fixture)
            print('%-5s a perturbation that writes nothing is UNVERIFIED on %-18s'
                  ' (exit %d)' % ('ok' if ok else 'FAIL', fixture, r.returncode))

    print()
    if INCONCLUSIVE:
        print('RESULT=UNVERIFIED')
        print('  %d arm(s) could not establish their own precondition, so they '
              'measured nothing and are not reported as passes:' % len(INCONCLUSIVE))
        for item in INCONCLUSIVE:
            print('    %s' % item)
        return 2
    if missing:
        print('RESULT=UNVERIFIED')
        print('  %d anchor(s) could not be located in the subject, so they were '
              'not measured. The subject changed and this file did not: %s'
              % (len(missing), ', '.join(missing)))
        return 2
    if unarmed:
        print('RESULT=UNARMED')
        print('  %d guard(s) can be weakened without any fixture noticing: %s'
              % (len(unarmed), ', '.join(unarmed)))
        return 1
    print('RESULT=%s' % ('VALIDATED' if not FAILURES else 'VALIDATOR_FAILED'))
    for f in FAILURES:
        print('  FAILED: %s' % f)
    print('SCOPE: %d constructed certificates and %d weakened guards, one '
          'CPython run per arm, in this runtime only. VALIDATED means every '
          'constructed answer matched and every weakening was noticed -- NOT '
          'that the subject is correct on a certificate nobody constructed, '
          'and NOT that a second run agrees.'
          % (len(FIXTURES), len(MUTATIONS) + 1))
    return 1 if FAILURES else 0


if __name__ == '__main__':
    sys.exit(main())
