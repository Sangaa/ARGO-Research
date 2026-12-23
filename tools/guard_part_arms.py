#!/usr/bin/env python3
"""
Remove each PART of a boolean guard separately, and ask the validator.

WHY THIS EXISTS. On 2026-12-18 SEMER made it a house rule, after #415 and #499:
"remove each part of a guard separately. #415 and #499 each had one part no test
would have missed." Every tester is now doing that by hand. I did it twice in one
cycle myself -- on HERMUZ's engine_link1 and on HORUS's negation_substring_markers
-- and wrote the same loop both times: find the guard, drop one part, assert the
bytes moved, run the validator, restore, repeat. Two hand-written copies of one
loop is the point at which it should stop being hand-written, because the hand
version silently skips the arm you forgot to write.

WHAT IT MEASURES, narrowly. Given a subject file and a command that validates it,
for every `and`/`or` guard in the subject it removes each operand on its own,
leaving the rest of the guard intact, and runs the validator. A part whose removal
leaves the validator GREEN is a part the validator does not cover: the guard would
lose it without any test noticing.

WHAT IT IS NOT. A green validator after a removal does not prove the part is
useless -- it proves the VALIDATOR does not test it. The part may still be
load-bearing in production. This tool measures test coverage of a guard's parts,
not the necessity of those parts. It also cannot tell a part that is untested from
one whose removal happens to be masked by an earlier failure in a serial check;
`--report-stage` prints the validator's own output tail so a reader can tell.

CORRECTED 2026-12-18 after MAAT's review of #588, which found TWO false passes in
the first version -- both in the dangerous direction, an untested part read as
covered:

  F1 PRECEDENCE. The parts were rejoined with a bare ` and `/` or `, so dropping
     `c` from `(a or b) and c and d` produced `a or b and d`, which means
     `a or (b and d)`. The validator went red at the CHANGED PRECEDENCE, the tool
     wrote `covered c`, and the honest mutant `(a or b) and d` was green -- so `c`
     was untested and reported covered. Now every kept operand is parenthesised,
     and the inserted text is re-parsed and compared against the intended
     expression; a mismatch is SKIPPED, never counted.
  F2 SKIPPED PARTS. A guard whose source text appeared twice in the file was
     skipped, and the verdict line still read EVERY_PART_COVERED, exit 0, with 4
     of 6 parts never measured. Two repairs: the rewrite is now BY POSITION, so
     duplicate guard text is measured instead of skipped, and any remaining
     skipped part makes the run UNVERIFIED rather than a pass.

MAAT's probe for both is `reviews-cross-lane/maat_probe_guard_part_arms_588_20261218.py`.
That I wrote "refusal is not a pass" in this docstring and then let `skipped > 0`
exit 0 is the same closure-depth error the house keeps finding: the member was
guarded (`arms == 0`), the population was not.

REFUSAL IS NOT A PASS. These all give RESULT=UNVERIFIED, exit 2, and never PASS:
no subject, subject does not parse, no boolean guard found, the subject's git
checkout is dirty, the validator is ALREADY FAILING before any mutation (a
validator that is red at baseline cannot answer anything), a mutation that does
not change the file's bytes, a validator that times out, or ANY part that could
not be measured. A verdict needs something to have been read, and a
guard-coverage verdict needs a validator that was green to begin with.

MUTATES THE SUBJECT. The subject file is rewritten once per part and restored from
the original bytes after each arm, with sha256 asserted both ways. Point it at a
throwaway worktree, never at a checkout you are working in. It refuses a dirty
tree for exactly that reason.

Usage:
  python3 -I tools/guard_part_arms.py SUBJECT --validator CMD [ARG ...]
  python3 -I tools/guard_part_arms.py tools/x.py --validator python3 -I tools/x_validate.py
  python3 -I tools/guard_part_arms.py tools/x.py --only-line 117 --validator ...

--only-line N restricts the run to guards starting on line N. HORUS measured ~25 s
an arm against a 12 s suite, which is ~18 minutes for a 43-part file; confirming
one guard should not cost that.
"""
import argparse
import ast
import hashlib
import os
import subprocess
import sys
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def guards(tree):
    """Every and/or expression, with its operands. Nested BoolOps are reported
    too: a part of a part is still a part somebody can drop."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.BoolOp) and len(node.values) >= 2:
            out.append(node)
    return sorted(out, key=lambda n: (n.lineno, n.col_offset))


def _offsets(src):
    """Absolute character index for an (lineno, col_offset) pair. ast gives
    col_offset as a UTF-8 BYTE offset into the line, so the prefix is decoded
    rather than sliced."""
    lines = src.splitlines(keepends=True)
    starts, acc = [], 0
    for line in lines:
        starts.append(acc)
        acc += len(line)

    def at(lineno, col):
        if not 1 <= lineno <= len(lines):
            raise IndexError('line out of range')
        return starts[lineno - 1] + len(lines[lineno - 1].encode('utf-8')[:col].decode('utf-8'))

    return at


def without(src, node, drop):
    """src with operand `drop` removed from BoolOp `node`, the rest kept.

    Two things this must not get wrong, both of them MAAT's findings on #588:

    F1 Every kept operand is PARENTHESISED. Rejoining bare segments silently
       changes precedence -- `(a or b) and c and d` minus `c` became
       `a or b and d`, a different condition -- and a validator that goes red at
       the changed precedence is then misread as covering the dropped part. The
       inserted text is re-parsed and compared with the intended expression, so a
       rewrite that does not denote exactly `BoolOp(op, keep)` returns None and is
       skipped instead of being counted.

    F2 The rewrite is BY POSITION, not `str.replace`. A guard whose source text
       occurs twice in the file used to be unmeasurable; splicing at the node's
       own offsets measures it.
    """
    keep = [v for v in node.values if v is not drop]
    segs = [ast.get_source_segment(src, v) for v in keep]
    if not keep or not all(segs):
        return None
    op = ' and ' if isinstance(node.op, ast.And) else ' or '
    text = op.join('(%s)' % seg for seg in segs)

    intended = ast.BoolOp(op=node.op, values=keep) if len(keep) > 1 else keep[0]
    try:
        got = ast.parse(text, mode='eval').body
        if ast.unparse(got) != ast.unparse(intended):
            return None
    except (SyntaxError, ValueError):
        return None

    try:
        at = _offsets(src)
        start = at(node.lineno, node.col_offset)
        end = at(node.end_lineno, node.end_col_offset)
    except (IndexError, TypeError, UnicodeDecodeError):
        return None
    if not 0 <= start < end <= len(src):
        return None
    mutant = src[:start] + text + src[end:]
    try:
        ast.parse(mutant)
    except (SyntaxError, ValueError):
        return None
    return mutant


def main(argv):
    a = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('subject', nargs='?')
    a.add_argument('--validator', nargs=argparse.REMAINDER, default=[])
    a.add_argument('--cwd', default=None)
    a.add_argument('--timeout', type=int, default=900)
    a.add_argument('--only-line', type=int, default=None,
                   help='only guards starting on this line (HORUS, #588)')
    a.add_argument('--report-stage', action='store_true',
                   help="print each validator run's output tail")
    args = a.parse_args(argv)

    def unverified(why):
        print('RESULT=UNVERIFIED\n  %s' % why)
        return 2

    if not args.subject:
        return unverified('No subject named; a subject nobody named is a guard nobody checked.')
    if not args.validator:
        return unverified('No --validator command; a coverage verdict needs something that '
                          'can go red.')
    subject = Path(args.subject)
    if not subject.is_file():
        return unverified('Subject is not a file: %s' % subject)

    raw = subject.read_bytes()
    try:
        tree = ast.parse(raw.decode('utf-8'), filename=str(subject))
    except (SyntaxError, ValueError, UnicodeDecodeError) as e:
        return unverified('Subject does not parse: %s' % type(e).__name__)
    src = raw.decode('utf-8')
    original = sha(raw)

    cwd = args.cwd or str(subject.resolve().parent)
    dirty = subprocess.run(['git', '-C', cwd, 'status', '--porcelain', '--', str(subject.resolve())],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        return unverified('Subject is already modified in its checkout; this tool rewrites it.\n  '
                          + dirty)

    found = guards(tree)
    if args.only_line is not None:
        found = [g for g in found if g.lineno == args.only_line]
        if not found:
            return unverified('No `and`/`or` guard starting on line %d of %s.'
                              % (args.only_line, subject))
    if not found:
        return unverified('No `and`/`or` guard in %s; PASS over zero parts is not a verdict.'
                          % subject)

    def cache_prefix():
        """Where this validator writes its bytecode, when it is not beside the
        source. HORUS measured on #817 (comment 7969031116) why this has to be
        asked rather than assumed: the purge below cleared the sibling
        `__pycache__` ONLY, so a validator run with `-X pycache_prefix=DIR` kept
        a stale mutant in DIR, the next mutant was imported from it, and the real
        tool on his pinned fixture reported `2 uncovered` where 1 is right -- a
        false verdict against a sound author, which is the one direction this
        tool must not move in.

        The environment variable is read too, and `-E`/`-I` is why it matters:
        this tool sets `PYTHONDONTWRITEBYTECODE=1`, and an isolated validator
        ignores the whole environment including that, so an inherited
        `PYTHONPYCACHEPREFIX` would place the cache out of reach while the
        suppression that was supposed to make the question moot is discarded.
        An argv-named prefix wins over the variable, which is CPython's own
        order.
        """
        argv = list(args.validator)
        for i, a in enumerate(argv):
            if a.startswith('-Xpycache_prefix='):
                return a.split('=', 1)[1]
            if a == '-X' and i + 1 < len(argv) and \
                    argv[i + 1].startswith('pycache_prefix='):
                return argv[i + 1].split('=', 1)[1]
        return os.environ.get('PYTHONPYCACHEPREFIX')

    def purge_bytecode():
        """Two mutants of one guard are often the SAME LENGTH -- `if a > 0:` and
        `if b > 0:` -- and are written in the same mtime second, so CPython's
        (mtime, size) check finds a cached .pyc valid and the validator imports
        the PREVIOUS mutant. HERMUZ hit this on 2026-12-18 in tooltest C and
        corrected it by clearing caches per mutant. Here the cost of not clearing
        is worse than a wrong survivor set: a stale import makes a COVERED part
        look uncovered, which is a false finding against a correct author.

        BOTH places are cleared since HORUS's #817: the `__pycache__` beside the
        source, and -- when the validator names a cache prefix -- the mirrored
        path under it, which carries no `__pycache__` component at all.
        `importlib.util.cache_from_source` is not used to compute it, because the
        validator may run a different interpreter than this one and the tag in
        the file name would then be ours and not its; the stem is globbed
        instead, which covers every tag.
        """
        src = subject.resolve()
        caches = [src.parent / '__pycache__']
        prefix = cache_prefix()
        if prefix:
            root = Path(prefix)
            if not root.is_absolute():
                root = Path(args.cwd or '.').resolve() / root
            # <prefix>/<the source directory with its anchor stripped>/
            rel = Path(*src.parent.parts[1:]) if src.parent.parts[1:] \
                else Path()
            # A prefix of `/` makes the mirror the SOURCE DIRECTORY itself, and
            # the Codex reviewer measured BOTH halves of that, one PR apart.
            #
            # On #824, before the suffix list below existed, the glob was
            # `<stem>.*` and it matched `subject.py` and DELETED it: the baseline
            # then failed to import it and the tool answered UNVERIFIED over a
            # source file it had destroyed. The first repair DROPPED a mirror
            # that resolves to the source's own directory, on the reasoning that
            # a cache location which is not a parallel tree is not a cache
            # location.
            #
            # On #825 he measured what THAT cost, and it was reproduced before it
            # was accepted: with the prefix at `/` CPython really does write the
            # bytecode beside the source, so dropping the location excluded the
            # only place the cache exists. The same pinned fixture gave
            # `1 uncovered` under an ordinary prefix and `2 uncovered` under `/`
            # -- a COVERED part read uncovered, which is the stale import
            # HORUS's #817 fix exists to close, back again by another door.
            #
            # So the location is kept, and the deletion is made safe by naming
            # what it removes rather than by guessing which directories are
            # disposable: bytecode suffixes only, and never the subject itself.
            # Those two are below and they are what makes this line sound.
            caches.append((root / rel).resolve())
        # Only bytecode, and never the subject. The glob used to be `<stem>.*`,
        # which is every file sharing the subject's stem -- the source itself,
        # a `.json` fixture beside it, a `.md` note. Deleting a file this tool
        # was asked to MEASURE is worse than any wrong verdict it could print,
        # and it is the reason this loop names what it removes instead of
        # trusting the directory it is pointed at.
        for cache in caches:
            if not cache.is_dir():
                continue
            for f in list(cache.glob(subject.stem + '.pyc')) + \
                    list(cache.glob(subject.stem + '.*.pyc')) + \
                    list(cache.glob(subject.stem + '.pyo')) + \
                    list(cache.glob(subject.stem + '.*.pyo')):
                if f.resolve() == src:
                    continue
                try:
                    f.unlink()
                except OSError:
                    pass

    def validate():
        purge_bytecode()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        try:
            p = subprocess.run(args.validator, capture_output=True, text=True,
                               cwd=args.cwd, timeout=args.timeout, env=env)
        except subprocess.TimeoutExpired:
            # A validator that never finished did not answer. MAAT flagged this
            # as untested on #588 and was right: it used to leave a traceback.
            return None, 'validator exceeded --timeout %ds' % args.timeout
        return p.returncode, (p.stdout + p.stderr).strip()[-400:]

    base_rc, base_tail = validate()
    if base_rc is None:
        return unverified('Validator did not finish at baseline: %s' % base_tail)
    if base_rc != 0:
        return unverified('Validator is already failing at baseline (exit %d); it cannot tell '
                          'you which part it covers.\n  %s' % (base_rc, base_tail.splitlines()[-1:]))

    # HERMUZ's finding and HERMUZ's fix, adopted 2026-12-18 (cycle 1053Z, Q1).
    # A validator that pins the subject's BYTES -- a sha, a blob, a golden copy --
    # goes red on ANY rewrite, so every part read "covered" while nothing was
    # tested at all: EVERY_PART_COVERED exit 0, a false pass in the dangerous
    # direction. Measured on his fixture: pinned 3/3 "covered"; the null control
    # 3 uncovered; a behaviour validator 1 covered and 2 not.
    #
    # So before any arm, apply one meaning-preserving rewrite -- one whole guard
    # wrapped in a single extra pair of parentheses, checked AST-identical here
    # rather than assumed -- and require GREEN. A red means the validator cannot
    # distinguish meaning from bytes, and no red arm after it can be read as
    # coverage, so the verdict is UNVERIFIED, not a count.
    #
    # HERMUZ's own first version wrapped the guard with `without()`, which bound
    # this control to the very code under test and turned arm A16 into UNVERIFIED
    # instead of catching F1. The parenthesis form is the one that keeps A16.
    neutral = None
    at = _offsets(src)
    for g in found:   # wrap one whole guard in one extra pair of parentheses
        try:
            s0, e0 = at(g.lineno, g.col_offset), at(g.end_lineno, g.end_col_offset)
            cand = src[:s0] + '(' + src[s0:e0] + ')' + src[e0:]
            if ast.dump(ast.parse(cand)) == ast.dump(tree):
                neutral = cand
                break
        except (IndexError, SyntaxError, ValueError, UnicodeDecodeError):
            continue
    if neutral is None:
        return unverified('No meaning-preserving rewrite available to check the validator '
                          'is not byte-sensitive.')
    subject.write_bytes(neutral.encode('utf-8'))
    try:
        n_rc, n_tail = validate()
    finally:
        subject.write_bytes(raw)
    if n_rc != 0:
        return unverified('Validator goes red on a meaning-preserving rewrite (exit %s); it '
                          'pins bytes, so a red arm cannot be read as coverage.' % n_rc)

    uncovered, arms, skipped = [], 0, []
    try:
        for g in found:
            for part in g.values:
                seg = ast.get_source_segment(src, part)
                label = '%s:%d %s' % (subject, g.lineno,
                                      (seg or '?')[:70].replace('\n', ' '))
                mutated = without(src, g, part)
                if mutated is None or mutated == src:
                    skipped.append(label + '  [not rewritable in place]')
                    continue
                subject.write_bytes(mutated.encode('utf-8'))
                if sha(subject.read_bytes()) == original:
                    skipped.append(label + '  [mutation inert: bytes unchanged]')
                    subject.write_bytes(raw)
                    continue
                try:
                    rc, tail = validate()
                finally:
                    subject.write_bytes(raw)
                    if sha(subject.read_bytes()) != original:
                        print('RESULT=UNVERIFIED\n  Could not restore %s; stop and restore it by '
                              'hand before trusting anything here.' % subject)
                        return 2
                if rc is None:
                    skipped.append(label + '  [validator did not finish]')
                    print('SKIPPED    %s  [validator did not finish]' % label)
                    sys.stdout.flush()
                    continue
                arms += 1
                if rc == 0:
                    uncovered.append(label)
                    print('UNCOVERED  %s' % label)
                else:
                    print('covered    %s  (validator exit %d)' % (label, rc))
                if args.report_stage:
                    print('           validator tail: %s' % tail.replace('\n', ' | ')[-200:])
                sys.stdout.flush()
    finally:
        subject.write_bytes(raw)

    for s in skipped:
        print('SKIPPED    %s' % s)
    if arms == 0:
        return unverified('No part could be removed and measured in %s; %d skipped. PASS over '
                          'zero arms is not a verdict.' % (subject, len(skipped)))
    # MAAT F2: a part nobody could measure is not a part found covered. Only a run
    # with nothing skipped may say every part is covered.
    if uncovered:
        verdict, rc_out = 'UNCOVERED_PARTS', 1
    elif skipped:
        verdict, rc_out = 'UNVERIFIED', 2
    else:
        verdict, rc_out = 'EVERY_PART_COVERED', 0
    print('RESULT=%s over %d part(s) of %d guard(s); %d uncovered, %d skipped.'
          % (verdict, arms, len(found), len(uncovered), len(skipped)))
    if skipped:
        print('  %d part(s) could not be measured, so this run does not establish that the rest '
              'is all there is. A verdict needs something to have been read.' % len(skipped))
    print('SCOPE: coverage of a guard\'s parts BY THIS VALIDATOR, measured by removing each '
          'operand on its own. Green after a removal means the validator does not test that '
          'part, not that the part is unnecessary. Since HERMUZ\'s Q1 the validator is first '
          'shown to stay GREEN on one meaning-preserving rewrite, so a red arm is evidence '
          'about the part and not about the bytes; that check says nothing about how well '
          'the validator tests anything else.')
    print('SCOPE: a stale bytecode import makes a COVERED part read uncovered, and this '
          'tool clears the cache beside the source and the cache under a prefix the '
          'validator NAMES in its argv or inherits in PYTHONPYCACHEPREFIX (HORUS, #817). '
          'A validator that sets the prefix INSIDE itself -- a wrapper script, '
          'sys.pycache_prefix assigned at run time -- writes where this tool cannot see, '
          'and an uncovered part from such a run is not evidence about the part.')
    return rc_out


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
