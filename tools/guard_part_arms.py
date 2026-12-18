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

REFUSAL IS NOT A PASS. These all give RESULT=UNVERIFIED, exit 2, and never PASS:
no subject, subject does not parse, no boolean guard found, the subject's git
checkout is dirty, the validator is ALREADY FAILING before any mutation (a
validator that is red at baseline cannot answer anything), or a mutation that does
not change the file's bytes. A verdict needs something to have been read, and a
guard-coverage verdict needs a validator that was green to begin with.

MUTATES THE SUBJECT. The subject file is rewritten once per part and restored from
the original bytes after each arm, with sha256 asserted both ways. Point it at a
throwaway worktree, never at a checkout you are working in. It refuses a dirty
tree for exactly that reason.

Usage:
  python3 -I tools/guard_part_arms.py SUBJECT --validator CMD [ARG ...]
  python3 -I tools/guard_part_arms.py tools/x.py --validator python3 -I tools/x_validate.py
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


def without(src, node, drop):
    """src with operand `drop` removed from BoolOp `node`, the rest kept."""
    keep = [v for v in node.values if v is not drop]
    op = ' and ' if isinstance(node.op, ast.And) else ' or '
    seg = op.join(ast.get_source_segment(src, v) or '' for v in keep)
    if not all(ast.get_source_segment(src, v) for v in keep):
        return None
    whole = ast.get_source_segment(src, node)
    if whole is None or src.count(whole) != 1:
        return None
    if len(keep) == 1:
        seg = ast.get_source_segment(src, keep[0])
    return src.replace(whole, seg, 1)


def main(argv):
    a = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('subject', nargs='?')
    a.add_argument('--validator', nargs=argparse.REMAINDER, default=[])
    a.add_argument('--cwd', default=None)
    a.add_argument('--timeout', type=int, default=900)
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
    if not found:
        return unverified('No `and`/`or` guard in %s; PASS over zero parts is not a verdict.'
                          % subject)

    def purge_bytecode():
        """Two mutants of one guard are often the SAME LENGTH -- `if a > 0:` and
        `if b > 0:` -- and are written in the same mtime second, so CPython's
        (mtime, size) check finds a cached .pyc valid and the validator imports
        the PREVIOUS mutant. HERMUZ hit this on 2026-12-18 in tooltest C and
        corrected it by clearing caches per mutant. Here the cost of not clearing
        is worse than a wrong survivor set: a stale import makes a COVERED part
        look uncovered, which is a false finding against a correct author."""
        cache = subject.resolve().parent / '__pycache__'
        if cache.is_dir():
            for f in cache.glob(subject.stem + '.*'):
                try:
                    f.unlink()
                except OSError:
                    pass

    def validate():
        purge_bytecode()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        p = subprocess.run(args.validator, capture_output=True, text=True,
                           cwd=args.cwd, timeout=args.timeout, env=env)
        return p.returncode, (p.stdout + p.stderr).strip()[-400:]

    base_rc, base_tail = validate()
    if base_rc != 0:
        return unverified('Validator is already failing at baseline (exit %d); it cannot tell '
                          'you which part it covers.\n  %s' % (base_rc, base_tail.splitlines()[-1:]))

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
    print('RESULT=%s over %d part(s) of %d guard(s); %d uncovered, %d skipped.'
          % ('UNCOVERED_PARTS' if uncovered else 'EVERY_PART_COVERED',
             arms, len(found), len(uncovered), len(skipped)))
    print('SCOPE: coverage of a guard\'s parts BY THIS VALIDATOR, measured by removing each '
          'operand on its own. Green after a removal means the validator does not test that '
          'part, not that the part is unnecessary.')
    return 1 if uncovered else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
