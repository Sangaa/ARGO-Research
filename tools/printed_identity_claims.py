#!/usr/bin/env python3
"""A printed identity is a claim. A claim the run never checked is decorative.

WHY THIS EXISTS. Several review certificates in this repository end by printing
a sentence of the form

    MEASURED at #419 head 02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a, by ...

while resolving the subject they measured from a path handed to them in argv.
Nothing in the run ties the tree it was given to the identifier it prints. So
the sentence is produced identically whatever tree arrives, and a reader who
replays the certificate against a moved subject is told, in the certificate's
own output, that the verdict belongs to a revision that did not produce it.

Measured on 2026-12-16, not argued: `claude_rev_419_store_identity_20261216.py`
run against #419's head subtree and against the same subtree with one
behaviour-neutral comment appended produced BYTE-IDENTICAL output, the printed
head line included; and run against a subtree with one refusal condition
removed it printed `RESULT=DEFECT` under that same head line. A defect was
attributed to a head that did not contain it.

This is the `unfailable_assertions.py` family applied to provenance rather than
to logic: an assertion about WHICH artifact was read, with no path by which it
can be wrong.

WHAT IT CHECKS, and the honest shape of each answer:

  * `printed_ids`   - 40-hex tokens reachable inside a `print(...)` call, found
                      through the AST, so a literal inside an f-string, a
                      concatenation or a `%`/`.format` template is caught too.
                      A token in a docstring or a comment is NOT a printed one.
  * `documented_ids`- 40-hex tokens anywhere else in the source.
  * `digest_present`- whether the file computes a content digest at all
                      (`hashlib`, `sha1`/`sha256`/`blake2`, or a subprocess
                      string naming `git hash-object` / `cat-file` /
                      `rev-parse`).
  * `reads_subject` - whether the file resolves anything outside itself at all:
                      `open`, `read_text`/`read_bytes`, `subprocess`, `runpy`,
                      `import_module`, `sys.path.insert`, `os.walk`, `glob`.

THE AXIS THIS TOOL DID NOT HAVE ON ITS FIRST RUN, and why it matters. Without
`reads_subject` the first version of this file reported nine defects over this
repository and six of them were not defects. Five are self-contained R19 probes
in the polygon-lattice-walks lane and one a frozen pascal-singmaster review:
each imports `fractions`/`math` and nothing else, reads no file, and prints the
blob it was DERIVED from. A printed identity in a run that read nothing cannot
be wrong about what the run read, because the run read nothing -- that is
provenance, reported here as `PRINTED_PROVENANCE_ONLY`, and it is not this
defect. The DEFECT class needs all three: an identity published, no digest
computed, and a subject resolved from outside the file whose content decides
the verdict.

`digest_present` is a PROXY and is reported as one. It establishes that the
file computes some digest; it does NOT establish that the digest is compared
against the printed identifier, or that the comparison gates the verdict. A
file it marks `*_WITH_DIGEST` still needs a human to read the binding. The
class this tool reports as a DEFECT is the other one: a printed identifier in a
file that computes no digest at all, where no such binding can exist.

THE STANDING RULE IT OBEYS. A verdict needs something to have been read.
Nothing scanned, a named root that contributed no file, or a file that will not
parse is `UNVERIFIED` with exit 2 -- never a pass. A clean population cannot be
claimed over a population that was not fully read.

    python3 -I tools/printed_identity_claims.py <path> [<path> ...]

Exit 0 clean, 1 at least one PRINTED_UNCHECKED, 2 UNVERIFIED.
"""
import ast
import os
import pathlib
import re
import sys

HEX40 = re.compile(r'(?<![0-9a-fA-F])[0-9a-f]{40}(?![0-9a-fA-F])')

DIGEST_TOKENS = ('hashlib', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512',
                 'blake2b', 'blake2s', 'md5', 'hash-object', 'hash_object',
                 'cat-file', 'rev-parse')

SUBJECT_TOKENS = ('open(', 'read_text', 'read_bytes', 'subprocess', 'runpy',
                  'import_module', '__import__', 'sys.path.insert', 'os.walk',
                  'rglob', 'iterdir', 'glob(', 'listdir')

PRINTED_UNCHECKED = 'PRINTED_UNCHECKED'
PRINTED_PROVENANCE_ONLY = 'PRINTED_PROVENANCE_ONLY'
PRINTED_WITH_DIGEST = 'PRINTED_WITH_DIGEST'
DOCUMENTED_UNCHECKED = 'DOCUMENTED_UNCHECKED'
DOCUMENTED_WITH_DIGEST = 'DOCUMENTED_WITH_DIGEST'
NO_ID = 'NO_ID'


def _string_constants(node):
    """Every str literal in this subtree, f-string and nested call included."""
    out = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            out.append(sub.value)
    return out


def _is_print(call):
    f = call.func
    if isinstance(f, ast.Name) and f.id == 'print':
        return True
    # `sys.stdout.write(...)` reaches the same reader.
    if isinstance(f, ast.Attribute) and f.attr == 'write':
        return True
    return False


def classify(source):
    """Return (printed_ids, documented_ids, digest_present) for one source."""
    tree = ast.parse(source)
    printed = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _is_print(node):
            for s in _string_constants(node):
                printed.update(HEX40.findall(s))
    all_ids = set(HEX40.findall(source))
    documented = all_ids - printed
    low = source.lower()
    digest = any(tok in low for tok in DIGEST_TOKENS)
    reads = any(tok in source for tok in SUBJECT_TOKENS)
    return sorted(printed), sorted(documented), digest, reads


def label(printed, documented, digest, reads):
    if printed:
        if digest:
            return PRINTED_WITH_DIGEST
        return PRINTED_UNCHECKED if reads else PRINTED_PROVENANCE_ONLY
    if documented:
        return DOCUMENTED_WITH_DIGEST if digest else DOCUMENTED_UNCHECKED
    return NO_ID


def collect(roots):
    """Resolve roots to .py files. Returns (files, unverified_reasons)."""
    files, bad = [], []
    for root in roots:
        p = pathlib.Path(root)
        if not p.exists():
            bad.append('named root does not exist: %s' % root)
            continue
        if p.is_file():
            if p.suffix == '.py':
                files.append(p)
            else:
                bad.append('named root is not a .py file: %s' % root)
            continue
        found = sorted(q for q in p.rglob('*.py'))
        if not found:
            bad.append('named root contributed no .py file: %s' % root)
        files.extend(found)
    # A path named twice must not be counted twice.
    seen, uniq = set(), []
    for f in files:
        r = os.path.realpath(f)
        if r not in seen:
            seen.add(r)
            uniq.append(f)
    return uniq, bad


def main(argv):
    roots = argv[1:]
    if not roots:
        print('UNVERIFIED: no root given, so nothing was read.')
        print('usage: printed_identity_claims.py <path> [<path> ...]')
        return 2

    files, unverified = collect(roots)
    rows, unparsed = [], []
    for f in files:
        try:
            src = f.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError) as exc:
            unparsed.append('%s: unreadable (%s)' % (f, exc.__class__.__name__))
            continue
        try:
            printed, documented, digest, reads = classify(src)
        except SyntaxError as exc:
            unparsed.append('%s: will not parse (line %s)' % (f, exc.lineno))
            continue
        rows.append((f, label(printed, documented, digest, reads),
                     printed, documented, digest))

    if not files:
        unverified.append('zero .py files scanned')

    for f, lab, printed, documented, digest in sorted(rows, key=lambda r: str(r[0])):
        extra = ''
        if printed:
            extra = ' printed=%s' % ','.join(i[:12] for i in printed)
        elif documented:
            extra = ' documented=%s' % ','.join(i[:12] for i in documented[:4])
        print('%-24s %s%s' % (lab, f, extra))

    counts = {}
    for _, lab, _, _, _ in rows:
        counts[lab] = counts.get(lab, 0) + 1
    print()
    print('SCANNED %d file(s) over %d root(s)' % (len(rows), len(roots)))
    for lab in (PRINTED_UNCHECKED, PRINTED_PROVENANCE_ONLY, PRINTED_WITH_DIGEST,
                DOCUMENTED_UNCHECKED, DOCUMENTED_WITH_DIGEST, NO_ID):
        print('  %-24s %d' % (lab, counts.get(lab, 0)))

    if unverified or unparsed:
        print()
        print('RESULT=UNVERIFIED')
        for reason in unverified + unparsed:
            print('  %s' % reason)
        print('A population that was not fully read cannot be reported clean,')
        print('and a file that will not parse hides whatever it printed.')
        return 2

    bad = counts.get(PRINTED_UNCHECKED, 0)
    print()
    print('RESULT=%s' % ('DEFECT' if bad else 'CLEAN'))
    if bad:
        print('  %d file(s) print a 40-hex identity, resolve a subject from' % bad)
        print('  outside themselves, and compute no digest of it, so the identity')
        print('  they publish has no path by which it can be wrong.')
    print('PROXY: PRINTED_WITH_DIGEST means a digest is computed somewhere in')
    print('  the file. It is NOT a claim that the digest is compared against the')
    print('  printed identifier, nor that the comparison gates the verdict.')
    print('PROXY: PRINTED_PROVENANCE_ONLY means no subject-resolving token was')
    print('  found, so the printed identity describes where the file came from')
    print('  rather than what the run read. Read the file before trusting that.')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
