#!/usr/bin/env python3
"""An identity a prose record declares is a claim. Check it against the tree.

WHY THIS EXISTS, measured rather than argued. `tools/printed_identity_claims.py`
asks whether a SCRIPT prints an identifier it never checked. It resolves its
roots with `p.suffix == '.py'`, so it reads no Markdown at all -- and Markdown is
where this house actually deposits identity claims: a round record names the blob
it was measured against, a README names the SHA-256 of the file beside it, a
review names the head it read.

On 2026-12-17 `tools/cognitive_runtime_pilot/README.md` arrived on `main` in the
#425 merge declaring

    Exact local SHA256:
    - runtime.py: 8fb9e9d2...
    - test_runtime.py: 207479a1...

while `sha256sum` of the two files committed beside it in the same merge gives
`7c6ee9fe...` and `3f636217...`. Both declared values are true of the FIRST
revision of each file and were never updated across five later commits. The three
gates this repository runs -- unfailable assertions, probes-can-fail, printed
identity claims -- are all clean on that directory, correctly: none of them reads
a `.md`.

WHAT IT DOES. For each Markdown record, find declarations of the form

    <path-ish token> : <64 hex>        a SHA-256 of file contents
    ... Git blob <40 hex> ...          a Git blob name (sha1 of "blob <n>\\0"+bytes)

resolve the named file against the record's own directory and the tree root, and
compare. MATCH, MISMATCH, or UNRESOLVED when the named file is not in the tree.
A claim naming a path this tree holds is compared against that path. Only a claim
no path can be attached to falls back to a content lookup -- MATCH_BY_CONTENT when
the value hashes some file in the tree -- because the other order would call a
stale pin agreement whenever its old bytes survive somewhere else in the tree.
Two further verdicts exist so the tool does not manufacture defects out of its own
parsing: ELSEWHERE, when the line points at another repository or a `/blob/` URL,
and AMBIGUOUS_LINE, when one line carries several identities and one path, so no
value can be attached to it. Both are reported and neither is a mismatch.

WHAT IT IS NOT, and this is the load-bearing limit. Whether a mismatch is a stale
pin or an identity the record deliberately RETAINS as historical -- "the previous
record is retained as historical evidence" is a real sentence in a real record
here -- is semantic, and a parser cannot decide it. So MISMATCH over-states the
live-defect population and is a list to read, never a verdict. The opposite
error, calling a stale pin a match, is the one that would matter, and that is
what the controls pin. It also cannot see a claim written in a form it does not
match, so a CLEAN result bounds the two forms above and nothing else.

    python3 -I record_identity_claims.py <root> [<root> ...]

Every run prints `TREE_SHA256`, a digest over the argument ordinal, relative path
and Git blob of every file it read, so a stored log says which tree produced its
counts and a reader can recompute it. It is derived from the bytes read, not
printed from an argument, and it does not depend on where the tree was checked
out. `--exclude <relpath>` drops a path from that identity -- and from that
identity ONLY, never from the content index -- which is what makes the digest
survive storing this run's own output inside the tree it scans. The exclusions
are printed on the same line, so the command behind a stored digest is readable
from the digest itself.

A stored sweep log is a DATED SNAPSHOT of a tree that keeps moving: replay it at
a later `main` and the digest differs, which is the digest working rather than
failing. `AT_COMMIT` names the commit to check out in order to reproduce it, read
from `.git` and reported as read, never as verified.

Exit 0 clean, 1 if any MISMATCH, 2 if nothing was read -- a verdict over no input
is UNVERIFIED, not PASS.
"""
import hashlib, re, sys
from pathlib import Path

# One extension list, longest alternative first, and a right-hand boundary. Until
# 2026-12-18 both patterns ended at the extension, so `data/rows.jsonl` was read as
# `data/rows.json`, `notes.mdx` as `notes.md`, `run.pyc` as `run.py` and
# `script.shell` as `script.sh` (MAAT, Research #561 tool test, routed to CLAUDE;
# measured in this tree). In NEAR that name is then attached to a blob claim, and a
# true pin on a `.jsonl` file whose directory also holds a `.json` file is printed
# as MISATTRIBUTED_OR_STALE -- the tool's own truncation, charged to the record.
# CORRECTION, 2026-12-18, MAAT's review of #582: the first repair refused a following
# word character only, and the sentence here called a trailing `.` or `-` "a limit, not
# an oversight" without saying what the limit DID. Measured on her fixtures at main
# `1718379c` and again at `bab54618`: a record reading "notes.md.bak at Git blob X",
# where X is the blob of the `notes.md` beside it and the .bak file holds different
# bytes, gave MATCH, exit 0, RESULT=CLEAN -- a clean verdict naming a file the record
# did not pin, which is the false-clean direction and the worse one. Same for
# `rows.json-old`. The boundary now also refuses `.` or `-` followed by a word
# character, so such a name yields no attachment and the claim falls to
# MATCH_BY_CONTENT: the bytes are somewhere in the tree, and no path is certified.
# Whether it should instead be MISMATCH is MAAT's item 1a, still open and not decided
# here. A trailing `.` at the end of a sentence, as in "see rows.json.", is still read,
# and `mod.py.md` is still read whole. An extension outside the list is not matched at
# all, as before.
# 2026-12-18, second half of MAAT's probe: the boundary above refused `.bak` and
# `-old` but not `~`, which is not in the name class at all, so `rows.json~` was
# read as `rows.json`, attached to the plain neighbour, certified against its blob
# and printed CLEAN -- the same false-certification class #600 closed for `.bak`,
# surviving in the one suffix form that needs no separator. `~` now ends the name
# the same way a word character does. This bounds the backup-suffix forms named
# here (`.bak .orig .old .1 -old ~`) and nothing else; an editor form this list
# does not carry is still read whole.
EXT_ANY = r'(?:jsonl|json|yaml|yml|py|md|txt|sh)'
EXT = EXT_ANY + r'(?![A-Za-z0-9_~]|[.\-][A-Za-z0-9_~])'
# The case class is [0-9a-fA-F], not [0-9a-f], and the difference is load-bearing on
# exactly one line shape. #653 removed the widening on the measurement that it "has no
# visible effect", and that measurement used a fixture with ONE name and ONE value --
# where the paired form below reads the value through HEX64, which has always accepted
# uppercase, so SHA256's own class never decided anything. The paired form is refused
# when a line carries TWO names and TWO values, and SHA256 is then the only form that
# reads such a line at all. So on `- a.py: <SHA>, b.py: <SHA>` in uppercase, main read
# NOTHING: NO_CLAIMS rc 0 with a wrong pin on the line, and NO_CLAIMS instead of MATCH 2
# with both pins right. Found by MAAT reviewing #653; her diagnosis of why the existing
# arm could not see it is reproduced in W45/W46, which use two names for that reason.
#
# Widening is safe here only because the live path lowercases every value as it leaves
# claims_on_line (#654). Before that it would have turned a correct uppercase pin into a
# false MISMATCH, which is what #649 did by writing the normalisation into the dead copy.
SHA256 = re.compile(r'([A-Za-z0-9_./\-]+\.' + EXT + r')'
                    r'\s*[:=]\s*`?([0-9a-fA-F]{64})`?')
BLOB = re.compile(r'(?:[Gg]it )?blob\s+`?([0-9a-fA-F]{40})`?')
NEAR = re.compile(r'([A-Za-z0-9_./\-]+\.' + EXT + r')')

# MENTION asks a DIFFERENT question from the three patterns above, and 2026-12-18
# proved it the hard way. They ask "which file does this value certify?", so they
# carry EXT's boundary, which refuses a suffixed name precisely so it cannot be
# attached to the plain neighbour beside it. The silence counter asks only "does
# this line mention a file at all and carry a 64-hex word that no form here read?"
# -- and it attaches nothing, so the boundary does not belong to it.
#
# REGRESSION, found by MAAT reviewing #623 and charged to that PR, which is this
# seat's own: because unread_hex_lines gated on NEAR, closing the `~` hole also took
# `notes.md~: <sha256>` OUT of the silence count. The wrong claim went from "1
# further line" -- visible, uncounted but named -- to "0", which is the quiet
# direction and the worse one. A repair that hides what it does not fix is not a
# repair. A name MENTIONED is not a name CERTIFIED, so this keeps the extension and
# drops the lookahead, and a suffixed name carrying an unread value is counted again.
MENTION = re.compile(r'[A-Za-z0-9_./\-]+\.' + EXT_ANY + r'[A-Za-z0-9_.~\-]*')


def sha256_of(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def blob_of(p):
    data = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def resolve(name, record, roots):
    """The record's own directory first, then each root, then by basename.

    A name that is itself an external reference is NOT resolved locally. After
    Markdown links began reducing to their target, `[a.py at abc](https://
    github.com/.../blob/abc/a.py)` yields the URL as the name, and the basename
    fallback below would find the local `a.py` and compare a pin about commit
    `abc` against the working tree -- reporting MISMATCH for a historical pin
    that is correct about the commit it names. MAAT flagged that form as
    belonging in ELSEWHERE (R2 record forms, 2026-12-18) and she is right: a
    pin at a named commit is a claim about another tree.
    """
    if ELSEWHERE.search(name):
        return None
    cands = [record.parent / name] + [r / name for r in roots]
    for c in cands:
        if c.is_file():
            return c
    base = Path(name).name
    for r in roots:
        hits = [q for q in r.rglob(base) if q.is_file()]
        if len(hits) == 1:
            return hits[0]
    return None


ELSEWHERE = re.compile(r'github\.com|ARGO-Library|ARGO-KOP|ARGO-Ziryab|/blob/')

# MAAT measured, 2026-12-18 (R2 record forms), that a wrong pin written in any
# shape but `path: <sha256>` was read by nothing: a path in backticks, a path
# in bold, a local Markdown link, a link followed by "SHA-256 <hex>", and a
# table row all returned NO_CLAIMS rc=0, and a tree holding a correct ordinary
# pin beside a wrong decorated one returned CLEAN. The limit was declared --
# the CLEAN line said "over the two declaration forms" -- but it was far wider
# than it read.
#
# Two changes close it. First, Markdown decoration is removed before matching,
# so the path in `- **a.py**: <hex>` is the same token as in `- a.py: <hex>`.
# A link becomes its TARGET, not its text, so ARGO's `/blob/` form resolves to
# a URL and is classified ELSEWHERE -- which is what it should have been all
# along -- rather than silently dropped.
LINK = re.compile(r'\[([^\]]*)\]\(([^)\s]+)[^)]*\)')


def undecorate(line):
    """A line with Markdown emphasis removed and links reduced to their target.

    Only decoration is removed. Nothing is added, no token is split or joined,
    and the result is used for MATCHING ONLY -- every row still reports the
    line as the author wrote it, because a reader has to find it in the file.
    """
    out = LINK.sub(lambda m: m.group(2), line)
    # Backticks and `**` only. The first version also stripped `_`, `__` and a
    # single `*`, which are Markdown emphasis in prose and are ALSO inside most
    # identifiers in this repository: it turned record_identity_claims.py into
    # recordidentityclaims.py, and the repository tally moved from MATCH 62 to
    # MATCH 8 because the names stopped resolving. Caught by reading that
    # number rather than by a failing test. MAAT's list was backticks, `**` and
    # links; the rest was mine and was wrong.
    for mark in ('**', '`'):
        out = out.replace(mark, '')
    return out


# Second, a form for a line that pairs ONE name with ONE value and nothing
# else, whatever sits between them -- `|`, a comma, the words "SHA-256". The
# unambiguity requirement is the same one BLOB already carries, and for the
# same reason: a line naming two values and one file must not have a value
# attached to it by guesswork. A line that pairs them is read; a line that
# merely mentions both is not.
# 2026-12-18, HORUS's review of #632: these character classes were lowercase
# only, so `a.py: <UPPERCASE HEX>` was neither read nor counted as silence --
# the tool said CLEAN over a claim it could not see. The classes now take
# either case and every value is lowered once, at the end of claims_on_line,
# so each comparison downstream still works on one form.
HEX64 = re.compile(r'\b([0-9a-fA-F]{64})\b')

# Only these may stand between a name and the value claimed for it: separators,
# and at most one word announcing a digest. Anything else is prose.
BETWEEN = re.compile(r'^[\s:=|,.()\[\]<>\-\u2013\u2014]*'
                     r'(?:(?:sha-?256|sha|hash|digest|checksum)'
                     r'[\s:=|,.()\[\]\-]*)?$', re.I)


def _paired(bare, name, value):
    """True when the value sits beside the name, in either order."""
    for first, second in ((name, value), (value, name)):
        i = bare.find(first)
        if i < 0:
            continue
        j = bare.find(second, i + len(first))
        if j < 0:
            continue
        if BETWEEN.match(bare[i + len(first):j]):
            return True
    return False


# A line that is nothing but a 64-hex word, decoration aside. HORUS's G2
# (review of #632): when the file name sits on the line ABOVE, no form here
# reads the pair and the one-line counter could not see it either, so the
# record printed a silence of 0 over a claim nobody read. Counted as silence
# only -- never turned into a claim or a verdict -- because the conservative
# direction for a counter named "how wide is the silence" is to over-state it.
ONLY_HEX = re.compile(r'^[\s`*_>|:\-]*([0-9a-fA-F]{64})[\s`*_.,;|)\]]*$')


def unread_hex_lines(record):
    """Lines carrying a path token and a 64-hex word that no form here reads.

    Reported on every run, CLEAN included, because "no claim found" and "no
    claim read" are different sentences and the first one used to be printed
    for both. Since HORUS's G2 this also counts a hex-only line whose file
    name sits on the line above; that pair is still not READ, only counted.
    """
    text = record.read_text(encoding='utf-8', errors='replace')
    n = 0
    prev = ''
    for line in text.splitlines():
        if HEX64.search(line) and MENTION.search(line):
            if not claims_on_line(line):
                n += 1
        elif (ONLY_HEX.match(line) and MENTION.search(prev)
                and not HEX64.search(prev)):
            n += 1
        if line.strip():
            prev = line
    return n


def claims_on_line(line):
    """Every claim this line declares, in the order the forms are tried."""
    bare = undecorate(line)
    far = bool(ELSEWHERE.search(line) or ELSEWHERE.search(bare))
    out = []
    seen = set()
    for name, value in SHA256.findall(bare):
        out.append(('sha256', name, value, line.strip(), 1, far))
        seen.add((name, value))
    blobs = BLOB.findall(bare)
    names = NEAR.findall(bare)
    hexes = HEX64.findall(bare)
    on_line = len(blobs) + len(SHA256.findall(bare)) + len(hexes)
    for value in blobs:
        # One name is attached to a blob only when the line is unambiguous:
        # one blob and one path. A line naming two blobs and one file -- real
        # and common in this repository, e.g. "the installer blob X and the
        # capsule blob Y" -- would otherwise manufacture a mismatch for
        # whichever blob is not that file's. The first version of this tool
        # did exactly that and reported 46 mismatches repository-wide, most
        # of them its own artifact. Caught by reading the rows.
        attach = names[0] if (on_line == 1 and len(set(names)) == 1) else None
        out.append(('blob', attach, value, line.strip(), on_line, far))
    # The paired form. MAAT's wording was "one name and one value on the line
    # AND NOTHING ELSE", and the first version here implemented only the first
    # half -- one name, one value, co-present -- which married a name to a
    # value that was never its own. Two false positives, both measured:
    #
    #   "...[the executed harness](horus_interruption_r01.py). Original ZIP
    #    SHA256 4d547fc0..."        -- the hex is the ZIP's, not the harness's
    #   "...probe.py --mutate-... Output is preserved in `mutation.log`
    #    (SHA-256 1b25f94b...)"     -- the hex is mutation.log's, and `.log`
    #                                  is not in EXT, so only one name was seen
    #
    # So a pair is read only when NOTHING BUT A SEPARATOR stands between the
    # name and the value: whitespace, punctuation, a table pipe, and at most a
    # word that announces a digest. Prose between them means the line mentions
    # both rather than pairing them, and a mention is not a declaration.
    if len(set(names)) == 1 and len(set(hexes)) == 1 and not blobs:
        pair = (names[0], hexes[0])
        if pair not in seen and _paired(bare, pair[0], pair[1]):
            out.append(('sha256', pair[0], pair[1], line.strip(), 1, far))
    # Every value leaves lowercased, because the two things it is about to be compared
    # against are lowercase: `got`, a hexdigest from hashlib, and the content indexes,
    # keyed by hexdigest. #649 widened the three patterns to [0-9a-fA-F] so an uppercase
    # pin is READ -- HORUS's G1 -- and wrote this very normalisation, but put it in
    # `_claims_in_unused`, which nothing calls. The live path is claims_in ->
    # claims_on_line, so on main a record pinning the RIGHT hash in uppercase was read
    # and then charged with disagreeing: MISMATCH rc 1 on a correct record, the
    # false-alarm direction. Measured, right pin and wrong pin side by side.
    #
    # Nothing caught it because every arm aimed at G1 -- HORUS's own, and #649's W38 --
    # used an uppercase hash of WRONG bytes, where reading-without-normalising and
    # reading-and-normalising agree. Reading a claim and comparing it are two steps, and
    # a fixture that is wrong in both cannot tell them apart. W42 below is the right-pin
    # arm that can.
    return [(kind, name, value.lower(), ln, n, far)
            for kind, name, value, ln, n, far in out]


def claims_in(record, roots):
    text = record.read_text(encoding='utf-8', errors='replace')
    out = []
    for line in text.splitlines():
        out.extend(claims_on_line(line))
    return out


# REMOVED 2026-12-18: `_claims_in_unused`, a second copy of claims_in that nothing called.
# It is named here rather than simply deleted because it did real damage. #649 repaired
# HORUS's G1 by widening the patterns AND adding `value.lower()` -- to this copy, not to the
# live claims_on_line -- so a record pinning the RIGHT hash in uppercase was read and then
# reported as MISMATCH, exit 1, on a correct record. The repair looked present in the file
# and was absent from the run. #654 put the line on the live path; this removes the copy that
# invited the mistake, so nobody repairs the dead one again. MAAT asked for it in her #654
# review; verified unreferenced across the repository before removal, and the sweep over this
# tree is byte-identical without it.


def head_commit(root):
    """The checkout's HEAD, read from the tree itself, or None.

    Read from `.git` rather than taken as an argument, and reported as READ,
    not as verified: nothing here proves the working tree is clean at that
    commit. It exists so a stored sweep log names the tree to check out --
    without it, a reader who replays a committed log at a later `main` sees a
    different digest and cannot tell which commit produced the stored one.
    Measured 2026-12-17: at `15cce511` the log committed by #482 stated
    0cd3de6d over 1811 files while a replay at main gave e2af0d30 over 1831,
    because twenty files arrived in the merges that followed.
    """
    git = root / '.git'
    try:
        if git.is_file():
            git = root / git.read_text(encoding='utf-8').split('gitdir:', 1)[1].strip()
        head = (git / 'HEAD').read_text(encoding='utf-8').strip()
        if not head.startswith('ref:'):
            return head if len(head) == 40 else None
        ref = head.split(':', 1)[1].strip()
        loose = git / ref
        if loose.is_file():
            return loose.read_text(encoding='utf-8').strip()
        packed = git / 'packed-refs'
        if packed.is_file():
            for line in packed.read_text(encoding='utf-8').splitlines():
                parts = line.split()
                if len(parts) == 2 and parts[1] == ref:
                    return parts[0]
    except (OSError, IndexError, UnicodeDecodeError):
        return None
    return None


def main(argv):
    # --exclude <relative path>, repeatable. For the one case that makes the
    # published identity irreproducible: this run's own stdout saved inside the
    # tree it scans. The digest would then cover the PREVIOUS contents of that
    # file, so storing the output invalidates the identity the output states --
    # measured, not argued: at commit 1dcf4747 the committed log says
    # ca71829d... and replaying that exact checkout says 64a16c45...
    excluded, rest = set(), []
    i = 0
    while i < len(argv):
        if argv[i] == '--exclude':
            if i + 1 >= len(argv):
                print('usage: --exclude needs a path relative to a root')
                print('RESULT=UNVERIFIED -- malformed arguments.')
                return 2
            # Only a literal './' prefix. `lstrip('./')` strips ANY leading
            # '.' or '/', so `--exclude .run.log` excluded `run.log` instead,
            # left the output file inside the digest and printed the wrong
            # exclusion -- which silently voided the reproducibility guarantee
            # for any hidden output path. Found in review of #482.
            raw = argv[i + 1].replace('\\', '/')
            while raw.startswith('./'):
                raw = raw[2:]
            excluded.add(raw)
            i += 2
            continue
        rest.append(argv[i])
        i += 1
    argv = rest
    if not argv:
        print('usage: record_identity_claims.py [--exclude <relpath>] <root> [<root> ...]')
        print('RESULT=UNVERIFIED -- no root given.')
        return 2
    roots, unverified, records = [], [], []
    for a in argv:
        p = Path(a)
        if not p.exists():
            unverified.append('named root does not exist: %s' % a)
            continue
        if p.is_file():
            if p.suffix == '.md':
                roots.append(p.parent)
                records.append(p)
            else:
                unverified.append('named root is not a .md file: %s' % a)
            continue
        roots.append(p)
        found = sorted(p.rglob('*.md'))
        if not found:
            unverified.append('named root contributed no .md file: %s' % a)
        records.extend(found)

    records = sorted(set(records))
    if not records:
        for u in unverified:
            print('UNVERIFIED  %s' % u)
        print('\nSCANNED 0 record(s)')
        print('RESULT=UNVERIFIED -- nothing was read, so nothing is certified.')
        return 2

    # A blob name is content-addressed, so a claim that names no path can still
    # be checked: look for the content in the tree. Built because the first run
    # of this tool reported two UNRESOLVED rows whose blobs were both correct,
    # and a checker that cannot say "correct" is not a reviewer.
    # Every regular file, not a suffix list. The first version indexed eight
    # suffixes and left out `.log`, so a record naming its own stdout blob --
    # correctly -- was reported as a mismatch against the script beside it. An
    # index that cannot see the file is indistinguishable from a file that
    # disagrees, and the tool said the wrong one of the two.
    index, sha_index, identity = {}, {}, []
    for ordinal, r in enumerate(roots):
        for q in r.rglob('*'):
            if q.is_file() and '.git' not in q.parts:
                b = blob_of(q)
                index.setdefault(b, []).append(q)
                sha_index.setdefault(sha256_of(q), []).append(q)
                rel = q.relative_to(r).as_posix()
                if rel in excluded:
                    # Excluded from the IDENTITY only. The file stays in the
                    # content index, so a claim whose bytes live in it is still
                    # found -- the exclusion must not quietly narrow what the
                    # run can check.
                    continue
                # The argument ordinal travels with the path. Without it, two
                # roots holding the same relative path collapse into one entry
                # after sorting, and swapping their contents leaves the digest
                # unchanged while the verdict changes from CLEAN to
                # NEEDS_READING -- reproduced before this line was written.
                identity.append('%d %s %s' % (ordinal, rel, b))
    under_a_root = set()
    for r in roots:
        for q in r.rglob('*'):
            if q.is_file():
                under_a_root.add(q.resolve())

    def note_input(target, rec, name):
        """A subject the verdict read that the tree walk never saw.

        `resolve()` accepts a path outside the roots -- `../subject.py` from a
        record in a scanned subdirectory -- and the verdict reads its bytes. The
        identity covered only files under the roots, so changing such a subject
        flipped CLEAN to MISMATCH with the digest byte-identical: an actual input
        to the counts, absent from the identity that is supposed to bind them.
        Reproduced before this was written; found in review of #479.

        Keyed by the record and the name as the record writes it, so the entry is
        the same from any checkout.
        """
        if target.resolve() in under_a_root:
            return
        for i, r in enumerate(roots):
            try:
                rel_rec = rec.relative_to(r).as_posix()
            except ValueError:
                continue
            identity.append('external %d %s %s %s' % (i, rel_rec, name, blob_of(target)))
            return
        identity.append('external ? %s %s' % (name, blob_of(target)))

    tally = {'MATCH': 0, 'MATCH_BY_CONTENT': 0, 'MISMATCH': 0, 'UNRESOLVED': 0,
             'ELSEWHERE': 0, 'AMBIGUOUS_LINE': 0, 'MISATTRIBUTED_OR_STALE': 0}
    rows = []
    for rec in records:
        for kind, name, value, line, n_on_line, elsewhere in claims_in(rec, roots):
            # A claim that names a path this tree holds is compared against THAT
            # path. Looking the value up by content first would be the dangerous
            # direction: a stale pin whose old bytes survive elsewhere in the
            # tree would be called agreement. Content is the FALLBACK, for a
            # claim no path can be attached to.
            hits0 = index.get(value, []) if kind == 'blob' else sha_index.get(value, [])
            target = resolve(name, rec, roots) if name else None
            if target is not None:
                note_input(target, rec, name)
                got = sha256_of(target) if kind == 'sha256' else blob_of(target)
                if got == value:
                    tally['MATCH'] += 1
                    rows.append(('MATCH', rec, name, kind, value, line, got))
                elif hits0:
                    # The named path disagrees, but the claimed bytes ARE in this
                    # tree under another path. Two readings stay open and a parser
                    # cannot choose: the line attached the wrong filename to the
                    # identity, or the pin is stale and its old bytes survive
                    # elsewhere. Reported as its own class, never as agreement.
                    tally['MISATTRIBUTED_OR_STALE'] += 1
                    rows.append(('MISATTRIBUTED_OR_STALE', rec, '%s (bytes found at %s)'
                                 % (name, hits0[0]), kind, value, line, got))
                else:
                    tally['MISMATCH'] += 1
                    rows.append(('MISMATCH', rec, name, kind, value, line, got))
                continue
            hits = index.get(value, []) if kind == 'blob' else sha_index.get(value, [])
            if len(hits) >= 1:
                tally['MATCH_BY_CONTENT'] += 1
                rows.append(('MATCH_BY_CONTENT', rec, str(hits[0]), kind, value, line, value))
                continue
            if elsewhere:
                # The line points at another repository or a /blob/ URL, so this
                # tree is not the tree the claim is about.
                tally['ELSEWHERE'] += 1
                rows.append(('ELSEWHERE', rec, name or '(not named)', kind, value, line))
                continue
            if name is None:
                tally['AMBIGUOUS_LINE' if n_on_line > 1 else 'UNRESOLVED'] += 1
                rows.append(('AMBIGUOUS_LINE' if n_on_line > 1 else 'UNRESOLVED', rec,
                             '(%d identities on one line)' % n_on_line if n_on_line > 1
                             else '(no path named on the line)', kind, value, line))
                continue
            tally['UNRESOLVED'] += 1
            rows.append(('UNRESOLVED', rec, name, kind, value, line))

    for r in rows:
        if r[0] == 'MATCH':
            continue
        if r[0] in ('MATCH_BY_CONTENT', 'ELSEWHERE', 'AMBIGUOUS_LINE'):
            continue
        if r[0] == 'MISATTRIBUTED_OR_STALE':
            print('[MISATTRIBUTED_OR_STALE] %s' % r[1])
            print('        claims %s %s for %s' % (r[3], r[4][:16] + '...', r[2]))
            print('        line   %s' % r[5][:120])
            continue
        print('[%s] %s' % (r[0], r[1]))
        print('        claims %s %s for %s' % (r[3], r[4][:16] + '...', r[2]))
        if r[0] == 'MISMATCH':
            print('        tree   %s %s' % (r[3], r[6][:16] + '...'))
        print('        line   %s' % r[5][:120])

    # Finalized only here, after the claims loop, because a subject the verdict
    # read from outside the roots is an input to these counts and the tree walk
    # above cannot see it.
    tree_digest = hashlib.sha256('\n'.join(sorted(set(identity))).encode()).hexdigest()
    tree_files = len(set(identity))

    print()
    print('SCANNED %d record(s) over %d root(s)' % (len(records), len(roots)))
    for r in roots:
        at = head_commit(r)
        if at:
            print('AT_COMMIT %s  read from %s/.git, not verified against the digest'
                  % (at, r.name or str(r)))
            break
    print('TREE_SHA256 %s  over %d file(s) actually read%s'
          % (tree_digest, tree_files,
             ', excluding ' + ' '.join(sorted(excluded)) if excluded else ''))
    for k in ('MATCH', 'MATCH_BY_CONTENT', 'MISMATCH', 'MISATTRIBUTED_OR_STALE',
              'UNRESOLVED', 'ELSEWHERE', 'AMBIGUOUS_LINE'):
        print('  %-11s %d' % (k, tally[k]))
    for u in unverified:
        print('  UNVERIFIED  %s' % u)
    # 2026-12-18, MAAT's item 1a, routed to CLAUDE as this tool's author and
    # measured by her probe maat_probe_record_identity_600_20261218.py: six records
    # naming a SUFFIXED file (`notes.md.bak`) while pinning the plain neighbour's
    # blob printed RESULT=CLEAN at exit 0. #600 stopped the worse half of that -- the
    # name is no longer attached, so the tool no longer certifies a path the record
    # did not pin -- but the claim then fell to MATCH_BY_CONTENT and MATCH_BY_CONTENT
    # counted as `checked`, so the run still ended CLEAN.
    #
    # A content hit certifies NO path. It says the claimed bytes are somewhere in
    # this tree, not that the file the record named holds them -- which is the one
    # thing the claim asserted. Counting it as checked contradicts this file's own
    # standing rule, written at the top and enforced in the `checked == 0` branch
    # below: a verdict over nothing that was read is UNVERIFIED, not PASS. So only a
    # certified named path counts.
    #
    # This deliberately does NOT decide whether such a claim is a MISMATCH -- that is
    # the open half of MAAT's 1a, it is semantic, and a parser cannot settle it. It
    # moves the verdict from a pass to 'not checked', which is what the evidence
    # supports and no more.
    checked = tally['MATCH']
    claims = sum(tally.values())
    # HORUS's G3 (review of #632): this count used to live on the CLEAN branch
    # only, so a record whose ONLY claim was in an unread form printed
    # "declares no identity" with no count beside it -- which is not true of
    # that record. It is now printed on every branch that returns without a
    # mismatch, because that is where a reader can be misled by its absence.
    unread = sum(unread_hex_lines(rec) for rec in records)

    def say_silence():
        if unread:
            print('  %d further line(s) name a file and carry a 64-hex word that '
                  'no form here reads. Those are NOT counted clean: they are '
                  'unread, which is a different sentence, and this is how wide '
                  'the silence is.' % unread)
        else:
            print('  0 further line(s) name a file and carry a 64-hex word that '
                  'no form here reads.')
    if tally['MISMATCH']:
        print('\nRESULT=MISMATCH -- read every row. The named subject disagrees and the '
              'claimed bytes are nowhere in this tree. Even so, a mismatch may be an '
              'identity the record deliberately retains as historical, which is semantic '
              'and not decided here, so this count over-states live stale pins.')
        return 1
    if tally['MISATTRIBUTED_OR_STALE']:
        print('\nRESULT=NEEDS_READING -- no strong mismatch, but %d claim(s) disagree with '
              'the path named beside them while their bytes sit elsewhere in the tree.'
              % tally['MISATTRIBUTED_OR_STALE'])
        return 1
    if claims == 0:
        print('\nRESULT=NO_CLAIMS -- the records read declare no identity in either form '
              'this reads. That is a statement about the records, not a pass.')
        say_silence()
        return 0
    if checked == 0:
        # Every claim named a subject this tree does not hold. A verdict over
        # nothing that could be checked is UNVERIFIED, not CLEAN -- the rule the
        # first version of this file broke, caught by its own W5 arm.
        print('\nRESULT=UNVERIFIED -- %d claim(s) found and none could be checked: no '
              'named subject was both found in the tree given and certified against '
              'the value beside it. %d claim(s) matched bytes somewhere in the tree '
              'without certifying any path.' % (claims, tally['MATCH_BY_CONTENT']))
        say_silence()
        return 2
    if tally['UNRESOLVED'] or tally['MATCH_BY_CONTENT']:
        print('\nRESULT=CLEAN_WITH_UNCHECKED -- %d claim(s) agree with the tree, %d '
              'name a subject this tree does not hold, and %d matched bytes elsewhere '
              'in the tree without certifying the path named beside them. Those are '
              'unchecked, not clean.'
              % (checked, tally['UNRESOLVED'], tally['MATCH_BY_CONTENT']))
        say_silence()
        return 0
    # MAAT asked for this line, and she was right to: "no claim disagreed" and
    # "no claim was read" used to print the same sentence. The count below is
    # the size of the silence -- lines that name a file AND carry a 64-hex word
    # that no form here reads -- so a reader can see how much a CLEAN covers.
    print('\nRESULT=CLEAN over the declaration forms this reads '
          '(`<file>: <sha256>`, `blob <sha1>`, and a name paired with a value '
          'across Markdown decoration), and nothing else.')
    say_silence()
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('usage: record_identity_claims.py <root> [<root> ...]')
        print('RESULT=UNVERIFIED -- no root given.')
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
