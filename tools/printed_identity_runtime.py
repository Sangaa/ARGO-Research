#!/usr/bin/env python3
"""Reaching a gate is syntax. Failing is behaviour. This file measures failing.

WHY THIS EXISTS, AND WHY IT IS A SECOND TOOL RATHER THAN A FOURTH PATCH.
`printed_identity_claims.py` decides from the AST whether a certificate's
printed identity is bound to the bytes it read. Over six days four seats walked
past it one syntactic wrapper at a time, and every walk-past was the same
mistake wearing a new hat:

    MAAT  2026-12-18  a digest computed and discarded                (#750)
    MAAT  2026-12-21  five comparisons that could not fail            (#736)
    MAAT  2026-12-21  `while cmp: break`, then `for _ in range(1)`    (#750, #763)
    HORUS 2026-12-21  `.hexdigest` handed on, and spelled by getattr  (#729, #741)
    MAAT  2026-12-21  F1..F4: four more one-wrapper shapes           (#765)

MAAT's review of #763/#765
(`reviews-cross-lane/MAAT_REV_765_SINGLE_TRIP_FRESH_SHAPES_2026-12-21.md`) named
the limit plainly and declined to ask for a fourth patch: a list of shapes loses
to one more wrapper, because reaching a gate is a property of syntax and failing
is a property of a run. She put two options to CLAUDE and this file is the
second one, in her words: a runner that executes the certificate with a wrong
digest and requires the identity line to be absent.

Her four shapes are the arms. Measured here on main `70ab8372b5b9` before this
file existed, each printed its 40-hex identity under a pin it did not match,
exit 0, while `printed_identity_claims.py` said `PRINTED_WITH_DIGEST`,
`RESULT=CLEAN`, exit 0. This file calls all four `IDENTITY_UNCHECKED` and
exits 1, and it does so without knowing what shape they wear, because it never
reads their syntax.

WHAT IT DOES. Given a certificate, the argv it is normally run with, and which
of those arguments is the subject it reads:

  1. BASELINE. Run the certificate unperturbed, in the layout it will be
     measured in. It must print a 40-hex identity and exit 0. If it does not,
     nothing is scored: `UNVERIFIED`, exit 2. A red that is not a guard being
     noticed is this seat's oldest recurring error, and the baseline is the only
     thing that separates the two.
  2. SUBJECT ARM. Copy the subject, change one byte of it in a way the
     certificate cannot be indifferent to, and re-run with the copy in place of
     the original. The perturbation is read back and its digest compared before
     the arm is scored: a perturbation that did not land measured nothing.
  3. PIN ARM, when a pinned argument is named. Re-run with that argument
     replaced by a 40-hex value the subject cannot hash to.

The requirement, in both arms: the identity published by the baseline must not
be published again. A certificate may withhold it, or publish a different one.
Publishing the same one means the sentence was produced without reference to
what was read -- which is the whole defect, whatever syntax stands between.

THE LABELS, AND WHAT EACH IS WORTH.

  * `REFUSED`              the identity is absent from the perturbed run, which
                           exited non-zero without an uncaught exception. The
                           strongest answer this tool can give.
  * `REFUSED_BY_EXCEPTION` the identity is absent and the run died on an
                           uncaught exception. BOUNDED: the identity was
                           withheld, which is the property measured, but this
                           tool does NOT establish that a gate was the cause
                           rather than the perturbation breaking the run for an
                           unrelated reason. A crash is not a caught mutation.
                           Read the captured stderr, which is printed. Since
                           MAAT's #821 this label on the SUBJECT arm is
                           `UNVERIFIED` exit 2 unless the caller NAMED the byte
                           with `--perturb-offset`, because reading it as a
                           refusal cleared a certificate that checks nothing
                           twice. The price is named there and at the subject
                           arm: a correct gate that refuses by RAISING needs the
                           flag, and without it this tool declines to score it
                           rather than accusing it.
  * `IDENTITY_MOVED`       a different 40-hex identity is published. The
                           sentence is derived from what was read, so it cannot
                           be wrong about it.
  * `IDENTITY_UNCHECKED`   the baseline's identity is published again, verbatim.
                           The defect. Exit 1.
  * `NOT_APPLICABLE`       the pin arm, when the subject arm already showed the
                           identity to be derived from the bytes read. A pin is
                           decoration there, and corrupting one would turn a
                           correct certificate red.

WHAT IT IS NOT, stated before anyone leans on it.

  * It is not a corpus scanner and it never will be. It EXECUTES the file it is
    given. It takes one certificate named on the command line, never a root, and
    nothing in this repository runs it over a tree. `printed_identity_claims.py`
    finds the candidates; this file settles one of them.
  * `REFUSED` is about ONE perturbation. A certificate that checks the subject
    but not the pin passes the subject arm and fails the pin arm, and a
    certificate whose gate covers neither of the two things this tool perturbs
    is not measured by it at all.
  * A single run per arm, so a certificate whose output varies between runs is
    outside this tool's reach. It says so rather than averaging.
  * It proves nothing about the certificate's verdict, only about whether the
    identity line can be wrong.

    python3 -I tools/printed_identity_runtime.py CERT --subject PATH \\
        [--perturb FILE] [--perturb-offset N] [--pin-arg N] [--timeout S]
        -- ARGV...

`--perturb` names the file inside a directory subject whose bytes are changed,
and is REQUIRED for a directory holding more than one file: this tool cannot
know which file the certificate reads, and perturbing the wrong one reports a
defect over correct code. `--perturb-offset` moves the byte that is flipped
inside that file; it is 0 by default, because every read of any prefix covers
byte 0. A certificate that reads a middle slice skipping byte 0, and whose
caller does not move the offset, is still outside what this tool measures.

Exit 0 when every arm asked for refused or moved, 1 on `IDENTITY_UNCHECKED`,
2 `UNVERIFIED` -- a baseline that does not reproduce, a perturbation that did
not land, an absent subject, a timeout, or no arm run at all. Nothing measured
is never a pass.
"""
import hashlib
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HEX40 = re.compile(r'(?<![0-9a-fA-F])[0-9a-fA-F]{40}(?![0-9a-fA-F])')
def wrong_pin(value):
    """A value of the SAME shape as this pin that no subject can hash to.

    A fixed 40-hex constant until the Codex reviewer measured what it costs on
    #778, reproduced before it was accepted: a certificate taking a SHA-256 pin
    -- as this tool's own working controls do -- rejected a 40-hex replacement on
    its FORMAT, so both arms came back `REFUSED` and `RESULT=CHECKED` while a
    well-formed 64-hex pin of a different value still published the unchanged
    head. A format guard stood in for the comparison that was missing: the same
    mistake as a crash standing in for a caught mutation.

    So the replacement keeps the original's length and alphabet and changes only
    its value. Hex of any length stays hex of that length; anything else has its
    first character moved within its own case.
    """
    if not value:
        return 'x'
    if re.fullmatch(r'[0-9a-f]+', value):
        return ('1' if value[0] == '0' else '0') + value[1:]
    if re.fullmatch(r'[0-9A-F]+', value):
        return ('1' if value[0] == '0' else '0') + value[1:]
    return ('b' if value[0] == 'a' else 'a') + value[1:]

REFUSED = 'REFUSED'
REFUSED_BY_EXCEPTION = 'REFUSED_BY_EXCEPTION'
IDENTITY_MOVED = 'IDENTITY_MOVED'
IDENTITY_UNCHECKED = 'IDENTITY_UNCHECKED'


def printed_identities(text):
    """The 40-hex tokens this run emitted, lowercased, in order, without repeats.

    Both cases are matched and every token is NORMALISED, and the Codex reviewer
    on #778 measured why both halves are needed. A certificate that published a
    lowercase head for the honest subject and the SAME head in uppercase for the
    perturbed one was `REFUSED`, `RESULT=CHECKED`, exit 0 -- a false pass bought
    by a format string. Matching uppercase without lowercasing would have moved
    it to `IDENTITY_MOVED`, which is a different wrong answer: a case change is
    formatting, not a different identity.
    """
    out = []
    for tok in HEX40.findall(text):
        tok = tok.lower()
        if tok not in out:
            out.append(tok)
    return out


def _digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


# A marker WAS appended here, and MAAT asked for it to go on #821 as one of
# three parts of her choice. It was the ORIGINAL perturbation, from before a byte
# inside the file was flipped; once the flip landed the append stopped closing
# anything and stayed a SECOND, independent cause of a broken read. It breaks a
# subject whose certificate PARSES it (JSON), and it breaks a UTF-32 subject on
# its length alone, 42 bytes not being a multiple of four. Removing it leaves the
# copy differing from the original by exactly one bit, which the read-back digest
# check below still catches when it does not land. Measured by MAAT before she
# asked: with the append gone the whole validator stayed `VALIDATED` exit 0, so
# nothing in this file's own evidence rested on it.


def _decodes(data):
    """Whether these bytes are valid UTF-8 -- what `open(p).read()` needs.

    MAAT asked for this control on #789 and WASL named it on KOP #959: a
    perturbed copy that no longer decodes makes every certificate that reads its
    subject as TEXT die at the read, so the arm measures whether the copy is
    still readable rather than whether the identity is bound to its bytes.
    """
    try:
        data.decode('utf-8')
    except UnicodeDecodeError:
        return False
    return True


BOMS = ((b'\xff\xfe\x00\x00', 'UTF-32 LE'), (b'\x00\x00\xfe\xff', 'UTF-32 BE'),
        (b'\xff\xfe', 'UTF-16 LE'), (b'\xfe\xff', 'UTF-16 BE'),
        (b'\xef\xbb\xbf', 'UTF-8 with BOM'))


def _frame(data):
    """The length and name of a byte-order mark at the front, or (0, None).

    MAAT measured on #821 why this exists, and reproduced here on main
    `aeb44c889d2d` with her own probe before it was accepted: a certificate that
    reads a UTF-16 or UTF-32 subject as text and then publishes a HAND-WRITTEN
    head was `RESULT=CHECKED` exit 0, the tool clearing a certificate that
    checks nothing. Flipping a bit of byte 0 turns `FF FE` into `FE FE`, the
    stream decoder refuses the file with `Stream does not start with BOM`, and
    the certificate dies at the read -- so the arm measured whether the copy was
    still READABLE, which is the #781 defect again, one encoding family over.
    The `_decodes` control above could not see it, because it is written for
    UTF-8 and these subjects are not UTF-8 at all.

    The byte-order mark is the file's FRAME, not its content: every read of the
    file covers it, so flipping a byte there breaks every reader and
    distinguishes nothing. The flip therefore starts after it. The longer
    UTF-32 marks are tested first, because the UTF-16 LE mark is a prefix of
    the UTF-32 LE one and a 2-byte answer there would leave the flip inside the
    frame.
    """
    for bom, name in BOMS:
        if data[:len(bom)] == bom:
            return len(bom), name
    return 0, None


def _perturb_target(subject, named=None):
    """Which file's bytes this tool will change, or None with a reason.

    A directory subject is perturbed through ONE file inside it, because adding
    or removing a file changes a tree digest without changing any file digest --
    and a certificate that hashes one file must still be measured against the
    file it hashes. WHICH file cannot be guessed. The first version took the
    lexicographically first, and the Codex reviewer found the cost on #778,
    reproduced before it was accepted: a directory holding `a-unrelated.txt` and
    `z-data.bin`, and a correct certificate that publishes the digest of
    `z-data.bin`, was `RESULT=DEFECT` exit 1 -- a red verdict over correct code,
    the one direction this tool must not move in, bought by perturbing a file
    nothing read.

    There is no behavioural way out of it either: output identical to the
    baseline is the signature of an unchecked identity AND the signature of an
    irrelevant perturbation, and this tool cannot tell them apart. So a
    directory holding more than one file is `UNVERIFIED` unless the caller names
    the file with `--perturb`. Naming it is the caller asserting relevance,
    which is a claim this tool records rather than one it makes.
    """
    p = pathlib.Path(subject)
    if named is not None:
        q = pathlib.Path(named)
        if not q.is_file():
            return None, 'the named --perturb file %s does not exist' % named
        return q, None
    if p.is_file():
        return p, None
    if p.is_dir():
        files = sorted(q for q in p.rglob('*') if q.is_file())
        if not files:
            return None, 'the subject directory contains no file to perturb'
        if len(files) > 1:
            return None, ('the subject directory holds %d files and this tool '
                          'cannot know which the certificate reads; perturbing '
                          'the wrong one reports a defect over correct code. '
                          'Name it with --perturb <path>' % len(files))
        return files[0], None
    return None, 'the subject does not exist'


def _run(cert, argv, cwd, timeout):
    """Run the certificate from the directory the CALLER is in.

    The first version of this file ran it from the temporary directory it had
    just created, for isolation. The Codex reviewer found what that costs on
    #778 and both cases reproduced before the finding was accepted: a relative
    certificate path is looked for inside the empty temporary directory, and an
    absolute certificate handed a relative `subject.bin` raises
    `FileNotFoundError`. Both land as UNVERIFIED before any arm runs, so the
    cost is a refusal and not a false pass -- but a refusal with no cause the
    reader can see is still wrong, and the isolation was measuring a layout the
    certificate does not normally run in. That is the error this tool exists to
    fight, in this tool: put the subject beside the family it needs, never in a
    temp dir. The perturbed copy still lives in a temporary directory and is
    handed over as an absolute path.
    """
    # `-B` but NOT `-I`. Isolated mode implies `-P`, so the certificate's own
    # directory is not on `sys.path` and a certificate importing a sibling helper
    # dies at the import -- its baseline fails and nothing is scored. The Codex
    # reviewer found it on #778 and reproduced it; worse, this repository had
    # ALREADY measured the same mistake in `tools/check_rerun_stability.py`,
    # where `-I` turned 15 of 17 pairs into "exits 1/1". A checker reporting its
    # own runner flag as the subject's defect, twice, in the same repository.
    return subprocess.run([sys.executable, '-B', str(cert), *argv],
                          capture_output=True, text=True, timeout=timeout,
                          cwd=cwd)


def _died_on_exception(result):
    return 'Traceback (most recent call last)' in result.stderr


def surviving(baseline_ids, result):
    """Which of the baseline's identities this perturbed run published again.

    EVERY one, not the first. Found by the Codex reviewer on #778 and
    reproduced before it was accepted: a certificate that prints the digest it
    computed AND THEN a hard-coded head -- which is the exact shape
    `printed_identity_claims.py` was written for, `MEASURED at #419 head <sha>`
    -- moved its first token and kept the second, and the first version of this
    file read the moved first token as the whole answer. `IDENTITY_MOVED`, the
    pin arm skipped as NOT_APPLICABLE, `RESULT=CHECKED`, exit 0: a false pass on
    the very claim the runner exists to catch. One published identity surviving
    is enough, and which one is named.
    """
    got = set(published(result))
    return [i for i in baseline_ids if i in got]


def published(result):
    """Every identity this run put in front of a reader, on EITHER stream.

    stdout only, until the Codex reviewer found what that costs on #778 and it
    reproduced: a certificate that prints a fixed head to stdout for the honest
    subject and the SAME head to stderr for the perturbed one was `REFUSED`,
    `RESULT=CHECKED`, exit 0. A false pass bought by changing a stream. A reader
    of a certificate reads both, and the question this tool asks is whether the
    sentence reached them, not which file descriptor carried it.

    The cost is named: a 40-hex token inside a traceback now counts as published.
    That is the keeping direction -- a traceback is printed, so it was published
    -- and it is why a refusal that happens to echo the identity in its error is
    `IDENTITY_UNCHECKED` here and not `REFUSED`.
    """
    return printed_identities(result.stdout + '\n' + result.stderr)


def classify(baseline_ids, result):
    """The label for one perturbed run, given what the baseline published."""
    if surviving(baseline_ids, result):
        return IDENTITY_UNCHECKED
    if published(result):
        return IDENTITY_MOVED
    return REFUSED_BY_EXCEPTION if _died_on_exception(result) else REFUSED


def _unverified(message):
    print('RESULT=UNVERIFIED')
    print('  %s' % message)
    print('  Nothing was measured, so this is not a pass.')
    return 2


def main(argv):
    """Parse, then measure, then always take the copied subject away again.

    The copy is removed on EVERY exit path, UNVERIFIED and timeout included. The
    Codex reviewer measured the cost of not doing so on #778: `mkdtemp()` cleans
    up nothing, and two completed runs left two whole copies of the subject
    behind, so a repeated check of a large subject fills the temporary
    filesystem while every certificate finishes inside its timeout.
    """
    try:
        return _main(argv)
    finally:
        for d in _WORK:
            shutil.rmtree(d, ignore_errors=True)
        _WORK.clear()


_WORK = []


def _main(argv):
    cert = subject = perturb = None
    pin_arg = None
    offset = 0
    offset_named = False
    timeout = 120
    rest = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--subject' and i + 1 < len(argv):
            subject = argv[i + 1]
            i += 2
        elif a == '--pin-arg' and i + 1 < len(argv):
            try:
                pin_arg = int(argv[i + 1])
            except ValueError:
                return _unverified('--pin-arg wants an index into ARGV, got %r'
                                   % argv[i + 1])
            i += 2
        elif a == '--perturb-offset' and i + 1 < len(argv):
            try:
                offset = int(argv[i + 1])
            except ValueError:
                return _unverified('--perturb-offset wants a byte offset, got %r'
                                   % argv[i + 1])
            if offset < 0:
                return _unverified('--perturb-offset must not be negative')
            offset_named = True
            i += 2
        elif a == '--perturb' and i + 1 < len(argv):
            perturb = argv[i + 1]
            i += 2
        elif a == '--timeout' and i + 1 < len(argv):
            timeout = int(argv[i + 1])
            i += 2
        elif a == '--':
            rest = list(argv[i + 1:])
            break
        elif cert is None:
            cert = a
            i += 1
        else:
            i += 1
    if cert is None or subject is None:
        return _unverified('Usage: CERT --subject PATH [--pin-arg N] -- ARGV...'
                           '  A certificate nobody named is a certificate'
                           ' nobody ran.')
    cert = pathlib.Path(cert).resolve()
    if not cert.is_file():
        return _unverified('the certificate %s does not exist' % cert)

    target, why = _perturb_target(subject, perturb)
    if target is None:
        return _unverified('%s (%s)' % (why, subject))
    if subject not in rest:
        return _unverified('the subject %r is not among the ARGV the certificate'
                           ' is given, so substituting it would change nothing'
                           % subject)

    # The caller's directory is where the certificate is measured; the work
    # directory only holds the perturbed copy. See `_run`.
    here = pathlib.Path.cwd()
    work = pathlib.Path(tempfile.mkdtemp())
    _WORK.append(work)
    # The Codex reviewer found this on #778 with TMPDIR pointing INTO the subject:
    # `copytree` met its own destination and copied it into itself until the path
    # was too long, after consuming storage the certificate timeout does not
    # bound. Refused rather than worked around, because relocating the work
    # directory would silently change where the perturbed copy lives.
    try:
        work.resolve().relative_to(pathlib.Path(subject).resolve())
    except ValueError:
        pass
    else:
        return _unverified('the temporary directory %s is inside the subject %s, '
                           'so copying the subject would copy the copy; set '
                           'TMPDIR outside the subject' % (work, subject))
    print('CERTIFICATE %s' % cert)
    print('SUBJECT     %s (perturbing %s)' % (subject, target))
    print('ARGV        %s' % ' '.join(rest))
    print()

    # 1. Baseline, in the layout the arms are measured in.
    print('== baseline: unperturbed, same layout ==')
    try:
        base = _run(cert, rest, here, timeout)
    except subprocess.TimeoutExpired:
        return _unverified('the baseline run did not finish within %ds' % timeout)
    base_ids = published(base)
    if base.returncode != 0:
        print(base.stdout[-1500:])
        print(base.stderr[-1500:])
        return _unverified('the baseline exits %d. A certificate that does not '
                           'run unperturbed cannot have its gate measured, and '
                           'a red here is not a gate being noticed.'
                           % base.returncode)
    if not base_ids:
        print(base.stdout[-1500:])
        return _unverified('the baseline prints no 40-hex identity on either '
                           'stream, so there is no published identity to falsify')
    print('ok    exit 0, publishes %d identity(ies): %s'
          % (len(base_ids), ', '.join(i[:12] for i in base_ids)))
    print()

    rows = []

    # 2. Subject arm: one byte of what it reads, changed, and read back.
    print('== subject arm: the bytes it read are not the bytes it was given ==')
    copy_root = work / 'perturbed'
    src = pathlib.Path(subject)
    if src.is_dir():
        shutil.copytree(src, copy_root)
        # LITERALLY, not resolved. `copytree` dereferences a symlink into a
        # regular file at the link's own path, so resolving the named path first
        # picks the link's TARGET and perturbs a file the copied tree no longer
        # reads through. The Codex reviewer found this on #778 with
        # `link.bin -> data.bin` explicitly named: a correct certificate reading
        # `link.bin` came back `IDENTITY_UNCHECKED` exit 1, a red over correct
        # code with the caller having named exactly the right file.
        rel = None
        for base in (src, src.resolve()):
            for cand in (target, target.resolve()):
                try:
                    rel = cand.relative_to(base)
                except ValueError:
                    continue
                break
            if rel is not None:
                break
        if rel is None:
            return _unverified('--perturb %s is not inside the subject %s, so '
                               'changing it would not change what the certificate '
                               'is handed' % (target, subject))
        copy_target = copy_root / rel
        if not copy_target.is_file():
            return _unverified('%s does not exist as a regular file in the copied '
                               'subject, so this layout is not one this tool can '
                               'perturb' % rel)
        copy_subject = copy_root
    elif target.resolve() != src.resolve():
        return _unverified('--perturb %s is not the subject file %s, so changing '
                           'it would not change what the certificate is handed'
                           % (target, subject))
    else:
        copy_root.mkdir()
        copy_subject = copy_root / src.name
        shutil.copy2(src, copy_subject)
        copy_target = copy_subject
    def _fresh_copy(name):
        """A second copy of the subject at its own path, for an extra arm.

        Built the same way as the perturbed copy above, symlink handling and
        all, so an extra arm is measured in the layout the subject arm was.
        """
        root = work / name
        if src.is_dir():
            shutil.copytree(src, root)
            return root, root / rel
        root.mkdir()
        sub = root / src.name
        shutil.copy2(src, sub)
        return sub, sub

    before = _digest(copy_target)
    # Appending alone was not enough, and the Codex reviewer measured why on
    # #778: a certificate that correctly publishes `sha1(fh.read(6))` reads a
    # fixed-length PREFIX, so a marker appended past it leaves every byte it
    # reads untouched -- and the whole-file digest check below then establishes
    # that the FILE changed, not that the certificate's INPUT changed. A correct
    # derived identity came back `IDENTITY_UNCHECKED` exit 1. It is the same
    # class as the guessed file in a directory: the perturbation landed
    # somewhere, and somewhere is not the subject. So a byte inside the file is
    # flipped as well, at offset 0 by default because every read of any prefix
    # covers it, and `--perturb-offset` moves it for a caller who knows better.
    data = bytearray(copy_target.read_bytes())
    if offset >= len(data):
        return _unverified('--perturb-offset %d is past the end of %s (%d bytes), '
                           'so no byte it reads would change'
                           % (offset, copy_target.name, len(data)))
    # The flip toggles the LOW bit, and MAAT measured on #781 why it may not
    # toggle every bit. With `data[offset] ^= 0xFF` an ASCII byte became a byte
    # >= 0x80, so the copy stopped being UTF-8 and any certificate that reads
    # its subject as TEXT -- the default of open() -- died at the read, before
    # reaching any identity line. Her T1 (`open(p).read()` then a hand-written
    # head) came back CHECKED exit 0, and her T2, the same thing inside
    # try/except -> exit 2, came back REFUSED, the strongest label this tool
    # has, for a certificate that checks nothing. The arm was measuring "is the
    # file still decodable?" instead of "is the identity bound to these bytes?":
    # a format guard standing in for the comparison, which is exactly what the
    # Codex reviewer found in `wrong_pin` on #778 and what that function was
    # repaired for. The lesson had been applied to the pin and not to the bytes.
    #
    # `^= 0x01` keeps the byte in its class: it never crosses 0x80, 0xC0, 0xE0
    # or 0xF0, because those boundaries are even and only bit 0 moves. ASCII
    # stays ASCII, a UTF-8 continuation byte stays a continuation byte, and a
    # lead byte keeps its length class. MAAT's own suggestion was ASCII ^ 0x01
    # and everything else ^ 0xFF; that half is NOT taken, because 0x80 ^ 0xFF is
    # 0x7F and a non-ASCII text subject -- an Arabic record, say -- would break
    # its own decoding the same way. She stated she had not tested non-ASCII
    # UTF-8, and this is that case.
    #
    # RESIDUAL of that flip, which MAAT MEASURED on #789 before this paragraph
    # was rewritten: keeping the byte's CLASS is not keeping the SEQUENCE valid
    # (WASL's sentence, KOP #959). A lead byte whose flip crosses one of UTF-8's
    # range rules leaves a copy that no longer decodes -- EC -> ED in front of a
    # continuation >= A0 is a surrogate, E1 -> E0 in front of a low continuation
    # is overlong, F1 -> F0 and F5 -> F4 the same way. Her T1 on a Korean
    # subject starting 제 (ec a0 9c) came back REFUSED_BY_EXCEPTION,
    # RESULT=CHECKED, exit 0, and her T2 came back REFUSED, the strongest label
    # here, for a certificate that publishes a hand-written head: the same false
    # pass #789 was opened to close, moved from ASCII to Hangul. An earlier
    # version of this comment claimed the verdict block refuses to call that
    # CHECKED. It does not, and the paragraph above the verdict says so -- the
    # claim was wrong, not the code, and she was right to read the code instead.
    #
    # So the flip is CONTROLLED, which is the control WASL named: if the subject
    # decodes as UTF-8, the perturbed copy must still decode, or the arm has
    # measured "is this still readable as text?" instead of "is the identity
    # bound to these bytes?". The first byte in the window whose flip keeps the
    # copy decodable is the one used -- byte `offset` itself for ASCII and for
    # any lead that stays in range, byte `offset + 1` for those boundary leads,
    # because a continuation byte's low bit never leaves the range its lead
    # requires. A subject that did not decode to begin with is not held to the
    # rule. A caller who named --perturb-offset keeps that byte and is told when
    # it breaks the decoding, rather than having their offset moved silently.
    #
    # The window is bounded at 8 bytes for a reason of the same kind: the byte
    # is flipped at the front because every read of any PREFIX covers it, and a
    # flip that wandered far into the file could sit past a certificate's
    # `fh.read(6)` and come back IDENTITY_UNCHECKED over correct code. For UTF-8
    # text the search stops at offset or offset+1, so the bound is slack, not a
    # limit reached in practice.
    #
    # CLOSED on #821, and by MAAT's own choice between the two repairs this
    # paragraph used to leave open. The marker that was appended here is gone,
    # the flip never lands inside a byte-order mark, and a subject arm that DIED
    # at a byte this tool chose is no longer scored at all. Her residual -- a
    # certificate that PARSES its subject (JSON) and dies on the perturbation --
    # is covered by the third of those, not by a parser-shaped rule: the tool
    # says it cannot tell the two readings apart and asks for the byte. Measured
    # on her own probe, rows P1..P4 and P7.
    #
    # The BIT is searched before the OFFSET, and the Codex reviewer measured on
    # #802 why that order is the whole repair. The first version searched
    # offsets only: on a subject starting with a boundary lead it moved the flip
    # from byte 0 to byte 1, and a correct certificate publishing
    # `sha1(fh.read(1))` then republished its head -- `IDENTITY_UNCHECKED`,
    # `RESULT=DEFECT`, exit 1 over correct code, where the parent commit said
    # CHECKED. Reproduced here before it was accepted. A byte outside the read
    # is the guessed file in a directory all over again: the perturbation landed
    # somewhere, and somewhere is not what the certificate was handed.
    #
    # So at the requested offset every single-bit mask is tried in turn, and
    # another bit almost always keeps the sequence valid where bit 0 did not:
    # EC ^ 0x02 is EE, a lead whose continuations may be 80..BF, so 제 becomes a
    # different three-byte character IN PLACE, and E1 ^ 0x02 is E3 the same way.
    # 0x80 is left out because it crosses the ASCII boundary, which the decode
    # check would refuse anyway. The offset only moves when no bit at all works
    # there, and then the arm is not allowed to accuse -- see the subject arm.
    frame_from = None
    frame_len, frame_name = _frame(data)
    if frame_len and offset < frame_len:
        if offset_named:
            return _unverified('byte %d of %s is inside its %s byte-order mark, '
                               'which every read of the file covers: flipping it '
                               'breaks every reader and distinguishes none '
                               '(MAAT, #821). Name a byte inside a value -- the '
                               'content starts at byte %d'
                               % (offset, copy_target.name, frame_name,
                                  frame_len))
        print('ok    %s opens with a %s byte-order mark, so the flip starts at '
              'byte %d instead of %d (MAAT #821)'
              % (copy_target.name, frame_name, frame_len, offset))
        frame_from = offset
        offset = frame_len
        if offset >= len(data):
            return _unverified('%s is its %s byte-order mark and nothing else, '
                               'so there is no value byte to change'
                               % (copy_target.name, frame_name))
    window = ([offset] if offset_named
              else range(offset, min(len(data), offset + 8)))
    decoded = _decodes(bytes(data))
    landed = None
    for cand in window:
        for mask in (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40):
            trial = bytearray(data)
            trial[cand] ^= mask
            if decoded and not _decodes(bytes(trial)):
                continue
            landed, used_mask, data = cand, mask, trial
            break
        if landed is not None:
            break
    if landed is None:
        if offset_named:
            return _unverified('flipping byte %d of %s stops it decoding as '
                               'UTF-8 while the subject itself decodes, so this '
                               'arm would measure whether the copy is still '
                               'readable as text, not whether the identity is '
                               'bound to these bytes (MAAT, #789). Name another '
                               '--perturb-offset: a continuation byte of the '
                               'same character keeps the sequence valid'
                               % (offset, copy_target.name))
        return _unverified('no single-bit change to any byte from offset %d to '
                           '%d of %s leaves the copy decoding as UTF-8, so every '
                           'perturbation available here would break the read '
                           'instead of the binding, and nothing is scored'
                           % (offset, min(len(data), offset + 8) - 1,
                              copy_target.name))
    moved_from = None
    if landed != offset:
        moved_from = offset
        print('ok    no bit of byte %d kept %s decodable, so byte %d was changed '
              'instead (MAAT #789); this arm may not accuse'
              % (offset, copy_target.name, landed))
    offset = landed
    copy_target.write_bytes(bytes(data))
    after = _digest(copy_target)
    if after == before:
        return _unverified('the perturbation of %s did not change its bytes, so '
                           'this arm measured nothing' % copy_target)
    print('ok    %s byte %d changed by ^ 0x%02x, and nothing appended, %s -> %s'
          % (copy_target.name, offset, used_mask, before[:12], after[:12]))
    arm_argv = [str(copy_subject.resolve()) if a == subject else a for a in rest]

    # Before attributing anything to the byte flip: an UNMODIFIED copy at the
    # perturbed arm's own path. The Codex reviewer found why on #778 and it
    # reproduced: a certificate that reads and discards the bytes and publishes
    # `sha1(sys.argv[1])` -- the PATH -- moved its identity because the path
    # moved, and the runner called that IDENTITY_MOVED, skipped the pin arm and
    # exited 0 CHECKED. Movement caused by relocation is not movement caused by
    # content, and this tool cannot tell them apart after the fact. So if the
    # identity moves when ONLY the location changes, nothing is scored.
    print()
    print('== relocation control: the same bytes, the arm\'s path ==')
    control_root = work / 'relocated'
    if src.is_dir():
        shutil.copytree(src, control_root)
        control_subject = control_root
    else:
        control_root.mkdir()
        control_subject = control_root / src.name
        shutil.copy2(src, control_subject)
    control_argv = [str(control_subject.resolve()) if a == subject else a
                    for a in rest]
    try:
        rc_ = _run(cert, control_argv, here, timeout)
    except subprocess.TimeoutExpired:
        return _unverified('the relocation control did not finish within %ds'
                           % timeout)
    moved_by_path = [i for i in base_ids if i not in published(rc_)]
    if moved_by_path:
        return _unverified('moving the subject to another path, with its bytes '
                           'unchanged, already changed the published identity '
                           '(%s). This certificate derives its identity from '
                           'where the subject is, so a byte flip cannot be '
                           'attributed and nothing is scored.'
                           % ', '.join(i[:12] for i in moved_by_path))
    print('ok    same %d identity(ies) at the relocated path' % len(base_ids))
    print()
    print('== subject arm, continued ==')
    try:
        r = _run(cert, arm_argv, here, timeout)
    except subprocess.TimeoutExpired:
        return _unverified('the subject arm did not finish within %ds' % timeout)
    label = classify(base_ids, r)
    if label == IDENTITY_UNCHECKED and moved_from is not None:
        # The Codex reviewer's #802 finding, as a rule rather than a patch: when
        # the change had to move off the byte the caller asked for, a republished
        # identity has two readings this tool cannot tell apart from outside --
        # the sentence ignores what was read, or it is derived from a prefix that
        # ends before the byte that moved. Accusing on the first reading is a red
        # over correct code, which is the one direction this tool must not move
        # in, so nothing is scored.
        return _unverified('the change had to move from byte %d to byte %d to '
                           'keep %s decodable, and %s then republished %s. Either '
                           'the sentence ignores what was read, or it is derived '
                           'from a prefix that ends before byte %d -- a '
                           'certificate reading fewer bytes of that character '
                           'than this. This tool cannot tell those apart, so '
                           'nothing is scored. Name the byte with '
                           '--perturb-offset if you know the read covers it.'
                           % (moved_from, offset, copy_target.name, cert.name,
                              ', '.join(i[:12] for i in surviving(base_ids, r)),
                              offset))
    if label == REFUSED_BY_EXCEPTION and not offset_named:
        # MAAT's third part of #821, and the one that costs something. When the
        # perturbed run dies on an uncaught exception and the caller did NOT name
        # the byte, this tool cannot tell a gate that raised from a read that the
        # flip broke -- and it has now been wrong in that direction twice, on
        # #789 and on #821, each time clearing a certificate that checks nothing.
        # A crash is not a caught mutation, so nothing is scored.
        #
        # THE PRICE, measured here and not hidden: a CORRECT certificate whose
        # gate refuses by RAISING -- `working_assert_gate` and
        # `codex_iterator_gate` in this tool's own validator -- is no longer
        # CHECKED on a bare invocation. It is UNVERIFIED exit 2 with the hint
        # below, and `--perturb-offset` makes it scoreable again. That is exit 2
        # and not red: the tool declines to score correct code rather than
        # accusing it, which is the direction this tool is allowed to move in.
        # The blanket version of this rule was measured on #781 and NOT shipped
        # because it turned those two UNVERIFIED unconditionally; naming the byte
        # is what makes the narrow version payable, and it is MAAT's wording.
        return _unverified('%s withheld the identity by DYING on an uncaught '
                           'exception, and byte %d was chosen by this tool rather '
                           'than named. A gate that raised and a read that the '
                           'flip broke look the same from outside -- a corrupted '
                           'frame, a parse that now fails -- and scoring this as '
                           'a refusal cleared a certificate that checks nothing '
                           'twice (MAAT, #789 and #821). Name the byte with '
                           '--perturb-offset, INSIDE A VALUE the certificate '
                           'reads, and this arm is scored. Its stderr tail:%s'
                           % (cert.name, offset,
                              ''.join('\n      %s' % line
                                      for line in r.stderr.strip().splitlines()[-3:])))
    if label == IDENTITY_UNCHECKED and frame_from is not None:
        # The Codex reviewer's finding on #822, reproduced on blob `30017d10`
        # before it was accepted: a certificate publishing `sha1(fh.read(2))` of
        # a UTF-16 subject -- a prefix that lies ENTIRELY INSIDE the byte-order
        # mark -- was CHECKED on the parent and DEFECT once the flip started
        # after the mark, on UTF-16, UTF-32 and UTF-8-with-BOM alike. A red over
        # correct code, the one direction this tool must not move in, and the
        # same class as the guessed file in a directory and the moved flip of
        # #802: the perturbation landed somewhere, and somewhere is not what the
        # certificate was handed.
        #
        # His repair was to treat the skip as a moved perturbation and answer
        # UNVERIFIED. That removes the red, and it would also turn MAAT's P1, P2
        # and P3 of #821 from DEFECT into UNVERIFIED -- her repair's verdict,
        # lost to keep his. The ambiguity is removable by MEASUREMENT instead of
        # by choosing which finding to honour, so it is measured: flip a byte
        # INSIDE the mark and ask whether the identity moves.
        #
        #   it moves      -> the sentence is a function of bytes this certificate
        #                    reads, and the content byte is outside its read. Not
        #                    a defect. His three certificates land here.
        #   absent / same -> the read of the frame broke, or nothing moves the
        #                    sentence at all. The content flip already showed the
        #                    sentence survives a change to what it was handed.
        #                    MAAT's three land here and stay DEFECT.
        print('== frame probe: a byte INSIDE the mark, because the content byte '
              'may be outside a prefix read (Codex, #822) ==')
        proot, ptarget = _fresh_copy('frameprobe')
        pdata = bytearray(ptarget.read_bytes())
        pdata[frame_from] ^= 0x01
        ptarget.write_bytes(bytes(pdata))
        pbefore, pafter = _digest(src if src.is_file() else target), _digest(ptarget)
        if pafter == pbefore:
            return _unverified('flipping byte %d of %s did not change its bytes, '
                               'so the frame probe measured nothing and the '
                               'subject arm cannot be scored'
                               % (frame_from, ptarget.name))
        print('ok    %s byte %d changed by ^ 0x01, %s -> %s'
              % (ptarget.name, frame_from, pbefore[:12], pafter[:12]))
        probe_argv = [str(proot.resolve()) if a == subject else a for a in rest]
        try:
            pr_ = _run(cert, probe_argv, here, timeout)
        except subprocess.TimeoutExpired:
            return _unverified('the frame probe did not finish within %ds' % timeout)
        plabel = classify(base_ids, pr_)
        print('%-22s exit %d' % (plabel, pr_.returncode))
        if plabel == IDENTITY_MOVED:
            label = 'FRAME_DERIVED'
            print('NOT_APPLICABLE        the identity moves when a mark byte '
                  'changes, so it is derived from bytes this certificate reads, '
                  'and byte %d is outside that read. The content flip proves '
                  'nothing here and this arm does not accuse (Codex, #822).'
                  % offset)
        else:
            print('      the identity did not move for a mark byte either, so the '
                  'content flip stands: the sentence survives a change to what '
                  'the certificate was handed.')
        print()

    rows.append(('subject', label, r))
    print('%-22s exit %d' % (label, r.returncode))
    print()

    # 3. Pin arm, only when a pinned argument is named AND the identity is not
    # already known to be derived. Measured by this file's own control c3 before
    # it shipped: a certificate that PRINTS the digest it computed
    # (`print('head %s' % _h)`) answers the subject arm with IDENTITY_MOVED and
    # then fails the pin arm, because corrupting an argument it never reads
    # leaves the derived identity exactly where it was. That is a red verdict
    # over correct code, the one direction this tool must not move in. An
    # identity that is a function of the bytes read cannot be wrong about which
    # bytes were read -- the same reasoning `printed_identity_claims.py` reports
    # as PRINTED_PROVENANCE_ONLY -- so a pin is decoration there and corrupting
    # it proves nothing.
    if pin_arg is not None and rows[0][1] == IDENTITY_MOVED:
        print('== pin arm: not applicable ==')
        print('NOT_APPLICABLE        the subject arm moved the identity, so it is '
              'derived from what was read and a wrong pin cannot falsify it')
        print()
    elif pin_arg is not None:
        print('== pin arm: the identity it was told to expect is wrong ==')
        if not 0 <= pin_arg < len(rest):
            return _unverified('--pin-arg %d is outside the %d argument(s) given'
                               % (pin_arg, len(rest)))
        pin_argv = list(rest)
        replacement = wrong_pin(pin_argv[pin_arg])
        if replacement == pin_argv[pin_arg]:
            return _unverified('argument %d cannot be given a different value of '
                               'the same shape, so this arm would measure nothing'
                               % pin_arg)
        print('ok    argument %d: %s -> %s (same length and alphabet)'
              % (pin_arg, pin_argv[pin_arg][:12], replacement[:12]))
        pin_argv[pin_arg] = replacement
        try:
            r = _run(cert, pin_argv, here, timeout)
        except subprocess.TimeoutExpired:
            return _unverified('the pin arm did not finish within %ds' % timeout)
        label = classify(base_ids, r)
        rows.append(('pin', label, r))
        print('%-22s exit %d' % (label, r.returncode))
        print()

    if not rows:
        return _unverified('no arm was run')

    unchecked = [n for n, l, _ in rows if l == IDENTITY_UNCHECKED]
    for name, label, r in rows:
        if label == REFUSED_BY_EXCEPTION:
            print('NOTE: the %s arm withheld the identity by dying. The identity '
                  'is absent, which is what was measured, but this tool does not '
                  'establish that a gate caused it. Its stderr tail:' % name)
            for line in r.stderr.strip().splitlines()[-3:]:
                print('    %s' % line)
            print()

    # MAAT's second point of #781 -- that `REFUSED_BY_EXCEPTION` alone should be
    # UNVERIFIED rather than CHECKED, since a crash is not a caught mutation --
    # was implemented here as a BLANKET rule, measured, and not shipped: it made
    # `working_assert_gate` and `codex_iterator_gate`, two CORRECT certificates
    # in this tool's own validator whose gates refuse by RAISING, come back
    # UNVERIFIED exit 2 instead of CHECKED exit 0. On #821 she measured that the
    # false pass had survived anyway, one encoding family over, and put the rule
    # back in a NARROW form: it applies to the subject arm only, and only when
    # the caller did not name the byte. That version is shipped, at the subject
    # arm above. Its price is the same two certificates on a bare invocation, and
    # `--perturb-offset 0` is what they are given in the validator -- exit 2 and
    # a hint, never a red. The PIN arm is deliberately left out of the rule: the
    # byte there is a pin the caller named, not a byte this tool chose.
    if unchecked:
        print('RESULT=DEFECT')
        for name, label, r in rows:
            if label == IDENTITY_UNCHECKED:
                print('  %s republishes %s under the %s arm'
                      % (cert.name, ', '.join(surviving(base_ids, r)), name))
        print('  The sentence was produced without reference to what was read.')
    else:
        print('RESULT=CHECKED over the %d arm(s) run.' % len(rows))
    print('SCOPE: one CPython run per arm on this certificate alone, '
          'perturbing %s and %s. CHECKED means the published identity did not '
          'survive THESE perturbations -- not that the verdict is right, not '
          'that other inputs are gated, and not that a second run agrees.'
          % (target.name, 'a named pin' if pin_arg is not None else 'no pin'))
    if offset_named:
        print('SCOPE: the perturbed byte was NAMED by the caller, so a subject '
              'arm that died on an uncaught exception was still scored. Whether '
              'that byte is inside a value the certificate reads, rather than '
              'inside a frame or a syntax every read depends on, is the caller\'s '
              'claim and not this tool\'s measurement (MAAT, #821).')
    return 1 if unchecked else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
