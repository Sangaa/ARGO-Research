#!/usr/bin/env python3
"""Can record_identity_claims.py be wrong in the direction that matters?

A checker that calls a stale pin a match is worse than no checker, so every arm
here is built so the tool MUST reach a particular verdict, and the arm fails if
it reaches any other -- including the harmless-looking ones.

  W1  no argument                      -> exit 2, UNVERIFIED
  W2  a root holding no .md            -> exit 2, and it says which root
  W3  a record whose sha256 is TRUE    -> exit 0, MATCH 1
  W4  the same record, one hex digit
      changed                          -> exit 1, MISMATCH 1
      W3 and W4 are the discrimination pair: a tool that passes W3 and not W4
      is not reading the file, it is reading the sentence.
  W5  a record whose ONLY claim names a
      file not in the tree             -> exit 2, UNVERIFIED
      An absent subject must not be reported as agreement, and a verdict over
      nothing that could be checked is not a pass. The first version of this
      file printed CLEAN here; W5 is why it does not.
  W8  one checkable claim and one not  -> exit 0, CLEAN_WITH_UNCHECKED
  W9  records declaring no identity    -> exit 0, NO_CLAIMS, not CLEAN
  W10 a stale pin whose old bytes
      survive elsewhere in the tree    -> never agreement
      This is the arm that justifies comparing against the NAMED path before
      falling back to a content lookup. Reverse the order and W10 goes green
      while a stale pin is called a match, which is the only direction of
      error that matters here.
  W13 the printed tree identity        -> identical on a re-run
  W14 the same, from an absolute root  -> identical, so a reader can recompute it
  W15 one file added to the tree       -> identity changes
      W13-W15 are why a stored log can be replayed at all: print a constant, or
      print an argument, and W15 goes green while the log claims a tree it
      never read.
  W20 AT_COMMIT                        -> a loose ref, a packed ref, and
                                          ABSENT when there is no .git, which
                                          is the half that matters: a guessed
                                          commit is worse than none
  W18 a subject resolved from OUTSIDE
      the roots, then changed           -> identity changes with the verdict
  W19 --exclude on a hidden path
      (`.run.log`)                      -> excluded as written, round-trips
  W16 the run's own output stored in
      the tree, with --exclude         -> identity unchanged; and WITHOUT the
                                          exclusion it must differ, or the
                                          exclusion is doing nothing
  W17 two roots sharing a relative
      path, contents swapped           -> identity changes with the verdict
      W16 and W17 are both from the Codex review of #479, both reproduced at
      `1dcf4747` before they were fixed, and both are cases where the digest
      agreed while the tree or the verdict did not.
  W11 a claim about a `.log` subject   -> findable, never a mismatch
      From a real defect in this tool: the content index was built from a
      list of eight suffixes, `.log` not among them, and a record naming its
      own stdout blob correctly was reported as disagreeing with the script
      beside it.
  W6  a TRUE blob claim with no path
      on the line                      -> MATCH_BY_CONTENT 1
  W7  the same blob, one digit changed -> UNRESOLVED 1, MATCH_BY_CONTENT 0
      The content lookup must not fall back to "near enough".

    python3 -I record_identity_claims_validate.py
"""
import hashlib
import re, os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / 'record_identity_claims.py'
BODY = b"print('subject')\n"
SHA = hashlib.sha256(BODY).hexdigest()
BLOB = hashlib.sha1(b'blob %d\0' % len(BODY) + BODY).hexdigest()
BODY_BLOB = BLOB
ROWS = b'{"row": 1}\n'
ROWS_BLOB = hashlib.sha1(b'blob %d\0' % len(ROWS) + ROWS).hexdigest()


def tree(record_text, with_subject=True):
    d = Path(tempfile.mkdtemp()) / 'tree'
    d.mkdir(parents=True)
    if with_subject:
        (d / 'subject.py').write_bytes(BODY)
    (d / 'RECORD.md').write_text(record_text, encoding='utf-8')
    return d


def run(args):
    p = subprocess.run([sys.executable, '-I', str(TOOL)] + [str(a) for a in args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def further(out):
    """The silence counter's own number, or None when the run never printed it."""
    m = re.search(r'^\s*(\d+) further line\(s\)', out, re.M)
    return int(m.group(1)) if m else None


def count(out, label):
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] == label:
            return int(parts[1])
    return None


def main():
    arms = []

    rc, out = run([])
    arms.append(('W1 no argument', rc == 2 and 'UNVERIFIED' in out, rc, out[-60:].strip()))

    empty = Path(tempfile.mkdtemp()) / 'empty'
    empty.mkdir(parents=True)
    rc, out = run([empty])
    arms.append(('W2 root with no .md', rc == 2 and 'contributed no .md file' in out, rc, 'names the root'))

    t = tree('subject.py: %s\n' % SHA)
    rc, out = run([t])
    arms.append(('W3 true sha256 claim', rc == 0 and count(out, 'MATCH') == 1, rc,
                 'MATCH=%s' % count(out, 'MATCH')))

    bad = SHA[:-1] + ('0' if SHA[-1] != '0' else '1')
    t = tree('subject.py: %s\n' % bad)
    rc, out = run([t])
    arms.append(('W4 one hex digit changed', rc == 1 and count(out, 'MISMATCH') == 1, rc,
                 'MISMATCH=%s' % count(out, 'MISMATCH')))

    t = tree('absent_file.py: %s\n' % SHA, with_subject=False)
    rc, out = run([t])
    arms.append(('W5 only claim is unresolvable',
                 rc == 2 and 'RESULT=UNVERIFIED' in out and count(out, 'MISMATCH') == 0,
                 rc, 'UNRESOLVED=%s MISMATCH=%s' % (count(out, 'UNRESOLVED'), count(out, 'MISMATCH'))))

    import hashlib as _h
    other = _h.sha256(b'bytes no file in this tree holds\n').hexdigest()
    d = tree('subject.py: %s\nabsent_file.py: %s\n' % (SHA, other))
    rc, out = run([d])
    arms.append(('W8 one checkable, one not', rc == 0 and 'CLEAN_WITH_UNCHECKED' in out, rc,
                 'MATCH=%s UNRESOLVED=%s' % (count(out, 'MATCH'), count(out, 'UNRESOLVED'))))

    d = tree('no identity is declared here at all\n')
    rc, out = run([d])
    arms.append(('W9 records declaring no identity', rc == 0 and 'RESULT=NO_CLAIMS' in out, rc,
                 'no claim is not a pass'))

    t = tree('Measured against Git blob %s for the increment.\n' % BLOB)
    rc, out = run([t])
    arms.append(('W6 true blob, no path on the line', count(out, 'MATCH_BY_CONTENT') == 1, rc,
                 'MATCH_BY_CONTENT=%s' % count(out, 'MATCH_BY_CONTENT')))

    badblob = BLOB[:-1] + ('0' if BLOB[-1] != '0' else '1')
    t = tree('Measured against Git blob %s for the increment.\n' % badblob)
    rc, out = run([t])
    arms.append(('W7 blob one digit off',
                 count(out, 'MATCH_BY_CONTENT') == 0 and count(out, 'UNRESOLVED') == 1, rc,
                 'MATCH_BY_CONTENT=%s UNRESOLVED=%s'
                 % (count(out, 'MATCH_BY_CONTENT'), count(out, 'UNRESOLVED'))))

    # W10 -- the arm that justifies comparing against the NAMED path first. A
    # stale pin whose old bytes survive elsewhere in the tree must not be
    # reported as agreement.
    d = Path(tempfile.mkdtemp()) / 'tree'
    d.mkdir(parents=True)
    (d / 'subject.py').write_bytes(b"print('moved on')\n")
    (d / 'archive_copy.py').write_bytes(BODY)
    (d / 'RECORD.md').write_text('subject.py: %s\n' % SHA, encoding='utf-8')
    rc, out = run([d])
    arms.append(('W10 stale pin, old bytes survive elsewhere',
                 rc == 1 and count(out, 'MATCH') == 0 and count(out, 'MATCH_BY_CONTENT') == 0
                 and count(out, 'MISATTRIBUTED_OR_STALE') == 1,
                 rc, 'MATCH=%s MATCH_BY_CONTENT=%s MISATTRIBUTED_OR_STALE=%s'
                 % (count(out, 'MATCH'), count(out, 'MATCH_BY_CONTENT'),
                    count(out, 'MISATTRIBUTED_OR_STALE'))))

    # W11 -- the content index must cover every file, not a suffix list. A record
    # naming its own stdout blob is correct, and an index blind to `.log` reports
    # it as a mismatch against the script beside it.
    d = Path(tempfile.mkdtemp()) / 'tree'
    d.mkdir(parents=True)
    (d / 'probe.py').write_bytes(b"print('p')\n")
    (d / 'probe.log').write_bytes(BODY)
    (d / 'RECORD.md').write_text(
        'Ran `probe.py`; stdout Git blob `%s` matches the committed log.\n' % BLOB,
        encoding='utf-8')
    rc, out = run([d])
    arms.append(('W11 identity of a .log subject is findable',
                 count(out, 'MISMATCH') == 0 and
                 (count(out, 'MATCH_BY_CONTENT') == 1 or count(out, 'MISATTRIBUTED_OR_STALE') == 1),
                 rc, 'MISMATCH=%s MATCH_BY_CONTENT=%s MISATTRIBUTED_OR_STALE=%s'
                 % (count(out, 'MISMATCH'), count(out, 'MATCH_BY_CONTENT'),
                    count(out, 'MISATTRIBUTED_OR_STALE'))))

    # W12. The whole reason this tool exists is that it reads Markdown where
    # the other gates read only .py. Nothing above would notice if it stopped:
    # found by mutation-testing this validator on 2026-12-17 -- forcing the
    # suffix test to reject every file left it fully green, because every arm
    # checks WHICH verdict a claim got and none checks that a claim was SEEN at
    # all. A tool that reads nothing reports nothing, and reporting nothing
    # looks exactly like reporting no problem.
    # The subject must be named by the name the record uses, or the claim is
    # UNRESOLVED and this arm would pass on the wrong reason -- which is what a
    # looser first version of it did, counting the word "claim" anywhere in the
    # output, including in the tool's own scope note.
    d = tree('subject.py: `%s`\n' % ('0' * 64), with_subject=True)
    rc, out = run([d])
    arms.append(('W12 a claim in a .md is read at all, not silently skipped',
                 count(out, 'MISMATCH') == 1 and rc == 1, rc,
                 'MISMATCH=%s (exactly 1 expected): a tool that reads nothing '
                 'reports nothing, and that looks like finding nothing wrong'
                 % count(out, 'MISMATCH')))

    # W13-W15 -- the printed tree identity must be derived from what was read.
    # A log that states a population without the tree it came from is the defect
    # this tool exists to find, and the first version of this tool printed its
    # counts with no identity in them at all.
    def digest(out):
        for line in out.splitlines():
            if line.startswith('TREE_SHA256 '):
                return line.split()[1]
        return None

    base = Path(tempfile.mkdtemp()) / 'tree'
    base.mkdir(parents=True)
    (base / 'subject.py').write_bytes(BODY)
    (base / 'RECORD.md').write_text('subject.py: %s\n' % SHA, encoding='utf-8')
    rc, out_a = run([base])
    d_a = digest(out_a)
    rc, out_b = run([base])
    arms.append(('W13 identity is stable across runs', d_a is not None and d_a == digest(out_b),
                 rc, (d_a or 'ABSENT')[:16]))

    # W14 originally re-ran the SAME root through `base.resolve()`. `base` comes
    # from `tempfile.mkdtemp()` and is already absolute, so `resolve()` returned
    # an identical path and the arm repeated W13: with the identity switched to
    # absolute paths it still passed. Found in review of #479 and verified here.
    # The control has to be a genuinely different checkout location.
    elsewhere = Path(tempfile.mkdtemp()) / 'a' / 'different' / 'place'
    elsewhere.parent.mkdir(parents=True)
    shutil.copytree(base, elsewhere)
    rc, out_c = run([elsewhere])
    arms.append(('W14 identity does not depend on where the tree lives',
                 d_a is not None and d_a == digest(out_c), rc,
                 'same digest from a different parent directory'))

    (base / 'unrelated.txt').write_bytes(b'one more file the run reads\n')
    rc, out_d = run([base])
    arms.append(('W15 identity moves when the tree moves', digest(out_d) not in (None, d_a),
                 rc, 'was %s now %s' % ((d_a or '?')[:8], (digest(out_d) or 'ABSENT')[:8])))

    # W16 -- the published identity must survive storing this run's own output
    # inside the tree it scans. Found by Codex review of #479 and reproduced
    # before it was fixed: at commit 1dcf4747 the committed log stated
    # ca71829d... and replaying that exact checkout stated 64a16c45...
    base = Path(tempfile.mkdtemp()) / 'tree'
    base.mkdir(parents=True)
    (base / 'subject.py').write_bytes(BODY)
    (base / 'RECORD.md').write_text('subject.py: %s\n' % SHA, encoding='utf-8')
    (base / 'run.log').write_bytes(b'')
    rc, out = run(['--exclude', 'run.log', base])
    first = digest(out)
    (base / 'run.log').write_text(out, encoding='utf-8')
    rc, out2 = run(['--exclude', 'run.log', base])
    without = digest(run([base])[1])
    (base / 'run.log').write_text(out2, encoding='utf-8')
    rc, out3 = run(['--exclude', 'run.log', base])
    arms.append(('W16 identity survives storing the run output',
                 first is not None and first == digest(out2) == digest(out3)
                 and without != first,
                 rc, 'excluded=%s twice-stored=%s; unexcluded differs=%s'
                 % ((first or '?')[:8], (digest(out3) or '?')[:8], without != first)))

    # W17 -- two roots holding the same relative path must not collapse. Also
    # from the #479 review: without the argument ordinal, swapping the two
    # subjects left the digest unchanged while the verdict moved CLEAN ->
    # NEEDS_READING.
    two = Path(tempfile.mkdtemp())
    (two / 'a').mkdir(); (two / 'b').mkdir()
    (two / 'a' / 'subject.py').write_bytes(BODY)
    (two / 'b' / 'subject.py').write_bytes(b"print('other')\n")
    (two / 'a' / 'RECORD.md').write_text('subject.py: %s\n' % SHA, encoding='utf-8')
    rc, out_before = run([two / 'a', two / 'b'])
    (two / 'a' / 'subject.py').write_bytes(b"print('other')\n")
    (two / 'b' / 'subject.py').write_bytes(BODY)
    rc, out_after = run([two / 'a', two / 'b'])
    moved = 'RESULT=CLEAN' in out_before and 'NEEDS_READING' in out_after
    arms.append(('W17 two roots, same relative path, contents swapped',
                 moved and digest(out_before) != digest(out_after), rc,
                 'verdict moved=%s digest moved=%s'
                 % (moved, digest(out_before) != digest(out_after))))

    # W18 -- a subject the verdict read from OUTSIDE the roots is an input to
    # the counts and must be inside the identity. Found in review of #479:
    # changing such a subject flipped CLEAN to MISMATCH with the digest
    # byte-identical.
    out_root = Path(tempfile.mkdtemp())
    (out_root / 'records').mkdir()
    (out_root / 'subject.py').write_bytes(BODY)
    (out_root / 'records' / 'RECORD.md').write_text('../subject.py: %s\n' % SHA,
                                                    encoding='utf-8')
    rc, before = run([out_root / 'records'])
    (out_root / 'subject.py').write_bytes(b"print('changed outside the root')\n")
    rc, after = run([out_root / 'records'])
    arms.append(('W18 a subject outside the roots is in the identity',
                 'RESULT=CLEAN' in before and 'MISMATCH' in after
                 and digest(before) not in (None,) and digest(before) != digest(after),
                 rc, 'verdict moved=%s digest moved=%s'
                 % ('RESULT=CLEAN' in before and 'MISMATCH' in after,
                    digest(before) != digest(after))))

    # W19 -- the exclusion must take the path as written. `lstrip('./')` strips
    # any leading '.' or '/', so `--exclude .run.log` excluded `run.log`, left
    # the real output file in the digest and printed the wrong exclusion. Found
    # in review of #482.
    hid = Path(tempfile.mkdtemp()) / 'tree'
    hid.mkdir(parents=True)
    (hid / 'subject.py').write_bytes(BODY)
    (hid / 'RECORD.md').write_text('subject.py: %s\n' % SHA, encoding='utf-8')
    (hid / '.run.log').write_bytes(b'')
    rc, h1 = run(['--exclude', '.run.log', hid])
    (hid / '.run.log').write_text(h1, encoding='utf-8')
    rc, h2 = run(['--exclude', '.run.log', hid])
    arms.append(('W19 a hidden output path is excluded as written',
                 digest(h1) is not None and digest(h1) == digest(h2)
                 and 'excluding .run.log' in h2,
                 rc, 'round-trips=%s names it correctly=%s'
                 % (digest(h1) == digest(h2), 'excluding .run.log' in h2)))

    # W20 -- the commit the sweep was taken at, read from the tree, never
    # invented. Built by hand rather than with `git init` so the arm tests the
    # parser and needs no git on the machine. Three ways it must behave: a loose
    # ref, a packed ref, and no .git at all -- where the line must be ABSENT, not
    # guessed.
    sha = 'a' * 39 + 'b'
    packed_sha = 'c' * 39 + 'd'

    def git_tree(mode):
        g = Path(tempfile.mkdtemp()) / 'tree'
        (g / '.git' / 'refs' / 'heads').mkdir(parents=True)
        (g / 'subject.py').write_bytes(BODY)
        (g / 'RECORD.md').write_text('subject.py: %s\n' % SHA, encoding='utf-8')
        (g / '.git' / 'HEAD').write_text('ref: refs/heads/main\n', encoding='utf-8')
        if mode == 'loose':
            (g / '.git' / 'refs' / 'heads' / 'main').write_text(sha + '\n', encoding='utf-8')
        elif mode == 'packed':
            (g / '.git' / 'packed-refs').write_text(
                '# pack-refs with: peeled fully-peeled sorted \n%s refs/heads/main\n'
                % packed_sha, encoding='utf-8')
        return g

    def at_commit(out):
        for line in out.splitlines():
            if line.startswith('AT_COMMIT '):
                return line.split()[1]
        return None

    loose = at_commit(run([git_tree('loose')])[1])
    packed = at_commit(run([git_tree('packed')])[1])
    plain = Path(tempfile.mkdtemp()) / 'tree'
    plain.mkdir(parents=True)
    (plain / 'subject.py').write_bytes(BODY)
    (plain / 'RECORD.md').write_text('subject.py: %s\n' % SHA, encoding='utf-8')
    none_at = at_commit(run([plain])[1])
    arms.append(('W20 the commit is read from .git, or absent',
                 loose == sha and packed == packed_sha and none_at is None, 0,
                 'loose=%s packed=%s without-git=%s'
                 % (loose == sha, packed == packed_sha, none_at is None)))

    # W21 -- MAAT found NEAR truncating `.jsonl` to `.json` (Research #561 tool
    # test, routed to this seat). Measured here, the truncation is not about
    # json/jsonl ordering: NEAR had no right-hand boundary, so `.mdx` became
    # `.md`, `.pyc` became `.py` and `.shell` became `.sh` as well. Reordering
    # the alternation longest-first would have repaired one of the four.
    # The arm is built on the consequence measured rather than the one predicted.
    # With a decoy `.json` of different bytes beside the real `.jsonl` subject,
    # the truncated name resolves to the decoy, the bytes are then found at the
    # .jsonl file, and the tool prints MISATTRIBUTED_OR_STALE: it accuses the
    # record of naming the wrong path, when the record named the right one and
    # the tool shortened it. Unrepaired this arm reports
    # MISATTRIBUTED_OR_STALE=1 MATCH=0; it must report MATCH=1 and no row of the
    # accusing class.
    t = tree('The rows blob `%s` for data/rows.jsonl is pinned here.\n' % ROWS_BLOB,
             with_subject=False)
    (t / 'data').mkdir()
    (t / 'data' / 'rows.jsonl').write_bytes(ROWS)
    (t / 'data' / 'rows.json').write_bytes(b'{"decoy": true}\n')
    rc, out = run([t])
    arms.append(('W21 a .jsonl pin is not read as its .json neighbour',
                 count(out, 'MATCH') == 1 and count(out, 'MISATTRIBUTED_OR_STALE') == 0, rc,
                 'MATCH=%s MISATTRIBUTED_OR_STALE=%s'
                 % (count(out, 'MATCH'), count(out, 'MISATTRIBUTED_OR_STALE'))))

    # W22 -- MAAT's review of #582 (Research #582, 2026-12-18). W21's boundary
    # refused a following word character only, so `notes.md.bak` pinned at the blob
    # of the `notes.md` beside it still resolved to that neighbour and printed
    # MATCH with exit 0: a CLEAN verdict naming a file the record did not pin,
    # which is the false-clean direction. Unrepaired this arm reports MATCH=1;
    # repaired, no path is certified and the claim falls to MATCH_BY_CONTENT.
    t = tree('Measured against notes.md.bak at Git blob `%s`.\n' % BODY_BLOB,
             with_subject=False)
    (t / 'notes.md').write_bytes(BODY)
    (t / 'notes.md.bak').write_bytes(b'a different backup\n')
    rc, out = run([t])
    arms.append(('W22 a .bak neighbour is not certified as the named .md',
                 count(out, 'MATCH') == 0 and count(out, 'MATCH_BY_CONTENT') == 1, rc,
                 'MATCH=%s MATCH_BY_CONTENT=%s'
                 % (count(out, 'MATCH'), count(out, 'MATCH_BY_CONTENT'))))

    # W23-W28 -- MAAT's R2 record-forms test (2026-12-18). A wrong pin written
    # in any shape but `path: <sha256>` was read by nothing: five decorated
    # shapes all returned NO_CLAIMS exit 0, and a tree holding a correct
    # ordinary pin beside a wrong decorated one returned CLEAN. Each shape here
    # carries the SAME wrong value, so an arm that stops firing means the shape
    # went unread again.
    WRONG = '0' * 64
    for tag, line in (
            ('W23 a path in backticks', 'Pinned: `a.py`: %s\n'),
            ('W24 a path in bold', 'Pinned: **a.py**: %s\n'),
            ('W25 a local Markdown link', 'Pinned: [a.py](a.py): %s\n'),
            ('W26 a link, then the words SHA-256',
             'The exact source is [a.py](a.py), SHA-256 `%s`.\n'),
            ('W27 a table row', '| a.py | %s |\n')):
        t = tree(line % WRONG, with_subject=False)
        (t / 'a.py').write_bytes(b'print(1)\n')
        rc, out = run([t])
        arms.append((tag + ' is read', count(out, 'MISMATCH') == 1 and rc == 1, rc,
                     'MISMATCH=%s' % count(out, 'MISMATCH')))

    # W28 -- the mixed tree MAAT measured as CLEAN: a correct ordinary pin
    # beside a wrong decorated one. The wrong one must not be hidden by the
    # right one.
    import hashlib as _h
    good = b'print(2)\n'
    t = tree('- b.py: %s\n- `a.py`: %s\n'
             % (_h.sha256(good).hexdigest(), WRONG), with_subject=False)
    (t / 'a.py').write_bytes(b'print(1)\n')
    (t / 'b.py').write_bytes(good)
    rc, out = run([t])
    arms.append(('W28 a wrong decorated pin beside a right plain one',
                 count(out, 'MISMATCH') == 1 and count(out, 'MATCH') == 1 and rc == 1,
                 rc, 'MISMATCH=%s MATCH=%s'
                 % (count(out, 'MISMATCH'), count(out, 'MATCH'))))

    # W29-W30 -- the two FALSE POSITIVES the paired form produced on its first
    # version, both measured on live main and both fixed by requiring that
    # nothing but a separator stand between the name and the value. A line that
    # MENTIONS a name and a value is not a line that PAIRS them.
    t = tree('Checked by [the harness](h.py). Original ZIP SHA256 %s.\n' % WRONG,
             with_subject=False)
    (t / 'h.py').write_bytes(b'print(1)\n')
    rc, out = run([t])
    arms.append(('W29 a hash of a DIFFERENT artifact is not the named file\'s',
                 count(out, 'MISMATCH') == 0, rc,
                 'MISMATCH=%s (must be 0)' % count(out, 'MISMATCH')))

    t = tree('Run `p.py --mutate` and the output is kept in `m.log` '
             '(SHA-256 `%s`).\n' % WRONG, with_subject=False)
    (t / 'p.py').write_bytes(b'print(1)\n')
    rc, out = run([t])
    arms.append(('W30 a value belonging to a file of an unread extension',
                 count(out, 'MISMATCH') == 0
                 and count(out, 'MISATTRIBUTED_OR_STALE') == 0, rc,
                 'MISMATCH=%s MISATTRIBUTED=%s (both must be 0)'
                 % (count(out, 'MISMATCH'), count(out, 'MISATTRIBUTED_OR_STALE'))))

    # W31 -- a pin at a named commit is a claim about another tree, not this
    # one. MAAT flagged ARGO's /blob/ form as belonging in ELSEWHERE.
    t = tree('- [a.py at abc](https://github.com/x/y/blob/abc/a.py): %s\n' % WRONG,
             with_subject=False)
    (t / 'a.py').write_bytes(b'print(1)\n')
    rc, out = run([t])
    arms.append(('W31 a /blob/ pin at a commit is ELSEWHERE, not MISMATCH',
                 count(out, 'ELSEWHERE') == 1 and count(out, 'MISMATCH') == 0, rc,
                 'ELSEWHERE=%s MISMATCH=%s'
                 % (count(out, 'ELSEWHERE'), count(out, 'MISMATCH'))))

    # W32-W35 -- MAAT's probe of 2026-12-18 (maat_probe_record_identity_600_20261218.py),
    # her item 1a, routed to CLAUDE as this tool's author. Six records naming a SUFFIXED
    # file while pinning the PLAIN neighbour's blob printed RESULT=CLEAN at exit 0. The
    # 31 arms above all stayed green through both the defect and its repair, which is the
    # reason these four exist: a repair whose validator cannot go red when it is reverted
    # is not guarded, and this file's whole purpose is to be able to go red.
    #
    # Each of the four fires on exactly one half of the repair. Reverting
    # `checked = tally['MATCH']` to `+ tally['MATCH_BY_CONTENT']` turns W32, W33 and W35
    # red; restoring `~` to the name class turns W33 red on its own. W34 is the
    # over-correction control: a record that pins the file it actually names must still
    # come out CLEAN, so the repair cannot be "call everything unchecked".
    t = tree('The file `subject.py.bak` was measured at Git blob %s.\n' % BLOB)
    (t / 'subject.py.bak').write_bytes(b'different bytes\n')
    rc, out = run([t])
    arms.append(('W32 a .bak name pinning the plain neighbour is NOT clean',
                 count(out, 'MATCH') == 0 and 'RESULT=UNVERIFIED' in out, rc,
                 'MATCH=%s (must be 0), exit must be 2' % count(out, 'MATCH')))

    t = tree('The file `subject.py~` was measured at Git blob %s.\n' % BLOB)
    (t / 'subject.py~').write_bytes(b'different bytes\n')
    rc, out = run([t])
    arms.append(('W33 a ~ backup name needs no separator and is NOT clean',
                 count(out, 'MATCH') == 0 and 'RESULT=UNVERIFIED' in out, rc,
                 'MATCH=%s (must be 0), exit must be 2' % count(out, 'MATCH')))

    t = tree('The file `subject.py` was measured at Git blob %s.\n' % BLOB)
    rc, out = run([t])
    arms.append(('W34 a record that pins the file it names is still CLEAN',
                 count(out, 'MATCH') == 1 and 'RESULT=CLEAN' in out and rc == 0, rc,
                 'MATCH=%s (must be 1), exit must be 0' % count(out, 'MATCH')))

    t = tree('The file `subject.py` was measured at Git blob %s.\n'
             'The file `subject.py.bak` was measured at Git blob %s.\n' % (BLOB, BLOB))
    (t / 'subject.py.bak').write_bytes(b'different bytes\n')
    rc, out = run([t])
    arms.append(('W35 one certified path beside one uncertified is CLEAN_WITH_UNCHECKED',
                 count(out, 'MATCH') == 1 and count(out, 'MATCH_BY_CONTENT') == 1
                 and 'RESULT=CLEAN_WITH_UNCHECKED' in out, rc,
                 'MATCH=%s MATCH_BY_CONTENT=%s (must be 1 and 1)'
                 % (count(out, 'MATCH'), count(out, 'MATCH_BY_CONTENT'))))

    # W36-W37 -- the regression MAAT found in #623, which was this seat's own PR.
    # unread_hex_lines gated on NEAR, so closing the `~` attachment hole also removed
    # `notes.md~: <sha256>` from the SILENCE count: pre-#623 printed "1 further line",
    # #623 printed "0". Visible-but-unread became invisible, which is the quiet
    # direction. Measured across three blobs: 1 -> 0 -> 1. The counter now runs off
    # MENTION, which keeps the extension and drops the attachment boundary.
    #
    # Both arms need a second, VALID claim in the record: with only the wrong one the
    # run exits at NO_CLAIMS before the counter is ever printed, which is how the
    # first attempt at this arm measured nothing and looked like agreement.
    other = BODY + b'x'
    for suffix, code in (('~', 'W36'), ('.bak', 'W37')):
        t = tree('- subject.py: %s\n- subject.py%s: %s\n'
                 % (hashlib.sha256(BODY).hexdigest(), suffix,
                    hashlib.sha256(BODY).hexdigest()))
        (t / ('subject.py' + suffix)).write_bytes(other)
        rc, out = run([t])
        arms.append(('%s a %s name with an unread value is still COUNTED as silence'
                     % (code, suffix),
                     count(out, 'MATCH') == 1 and further(out) == 1, rc,
                     'MATCH=%s further=%s (must be 1 and 1, not 0)'
                     % (count(out, 'MATCH'), further(out))))

    # W38-W40 -- HORUS's review of #632 (HORUS_REV_632_SILENCE_REACH_2026-12-18.md).
    # Three ways a wrong claim passed without being seen, all present before #632:
    # G1 uppercase hex beside a name was neither read nor counted; G2 a name on one
    # line with its hex on the next was invisible to the one-line counter; G3 a record
    # whose ONLY claim is unread exits at NO_CLAIMS, a branch that printed no count at
    # all. Reproduced here before the repair: G1 and G2 gave CLEAN with silence 0 when
    # a good claim sat beside them, and G3 gave NO_CLAIMS with no count printed.
    wrong_u = hashlib.sha256(BODY + b'wrong').hexdigest().upper()
    t = tree('- subject.py: %s\n- `other.py: %s`\n'
             % (hashlib.sha256(BODY).hexdigest(), wrong_u))
    (t / 'other.py').write_bytes(BODY + b'different')
    rc, out = run([t])
    arms.append(('W38 an UPPERCASE hex beside a name is READ, not passed over',
                 rc == 1 and 'RESULT=MISMATCH' in out, rc,
                 'must be MISMATCH rc1, was %s' % (out.split('RESULT=')[-1][:9].strip()
                                                   if 'RESULT=' in out else '?')))

    # W41 -- W38's fixture reads through the SHA256 form (`name: hex`), so it binds
    # the widening of THAT class, not HEX64's. The revert check caught that: with
    # HEX64 put back to lowercase, W38 stayed green. This arm uses the PAIRED form
    # instead, where the value reaches the tool only through HEX64.
    t = tree('- subject.py: %s\n- `other.py` | %s\n'
             % (hashlib.sha256(BODY).hexdigest(),
                hashlib.sha256(BODY + b'wrong').hexdigest().upper()))
    (t / 'other.py').write_bytes(BODY + b'different')
    rc, out = run([t])
    arms.append(('W41 an UPPERCASE hex reached through the paired form is READ too',
                 rc == 1 and 'RESULT=MISMATCH' in out, rc,
                 'must be MISMATCH rc1, was %s'
                 % (out.split('RESULT=')[-1][:9].strip() if 'RESULT=' in out else '?')))

    # W42 -- BLOB's class was widened too. Unlike the sha256 form, nothing else
    # reads a 40-hex value, so this half has an effect of its own and needs an
    # arm of its own. (The sha256 class was put back to lowercase: the paired
    # form already read that line through HEX64, so widening it changed nothing
    # observable and no arm could bind it.)
    t = tree('- subject.py: %s\n- other.py blob %s\n'
             % (hashlib.sha256(BODY).hexdigest(),
                hashlib.sha1(b'blob 4\x00zzzz').hexdigest().upper()))
    (t / 'other.py').write_bytes(BODY + b'different')
    rc, out = run([t])
    arms.append(('W42 an UPPERCASE git blob value is READ too',
                 rc == 1 and 'RESULT=MISMATCH' in out, rc,
                 'must be MISMATCH rc1, was %s'
                 % (out.split('RESULT=')[-1][:9].strip() if 'RESULT=' in out else '?')))

    t = tree('- subject.py: %s\n\nThe file other.py carries\n%s\nas its sha256.\n'
             % (hashlib.sha256(BODY).hexdigest(),
                hashlib.sha256(BODY + b'wrong').hexdigest()))
    rc, out = run([t])
    arms.append(('W39 a name on one line and its hex on the next is COUNTED as silence',
                 further(out) == 1, rc,
                 'further=%s (must be 1, not 0)' % further(out)))

    t = tree('subject.py~: %s\n' % hashlib.sha256(BODY).hexdigest(),
             with_subject=True)
    (t / 'subject.py~').write_bytes(BODY + b'x')
    rc, out = run([t])
    arms.append(('W40 NO_CLAIMS still prints how wide the silence is',
                 'RESULT=NO_CLAIMS' in out and further(out) == 1, rc,
                 'NO_CLAIMS=%s further=%s (must print the count, not nothing)'
                 % ('RESULT=NO_CLAIMS' in out, further(out))))

    # W43-W44 -- the other half of G1, which main READS but does not COMPARE.
    #
    # #649 widened the patterns so an uppercase pin is READ, and wrote the matching
    # normalisation into `_claims_in_unused`, a second copy of claims_in that nothing called
    # and that is now deleted for exactly that reason. On the live path a
    # record pinning the RIGHT hash in uppercase was therefore read and then charged with
    # disagreeing -- MISMATCH rc 1 on a correct record. Both forms were affected.
    #
    # It went unseen because EVERY arm aimed at G1 asks only whether the value is READ:
    # HORUS's own measurement, #649's W38, and #653's W41 and W42 ("is READ too", twice).
    # Three sessions in a row, and a wrong pin cannot tell the two steps apart, because
    # reading-without-normalising and reading-and-normalising agree on it. These two arms
    # are W38 with the bytes made RIGHT and nothing else changed, which is the only shape
    # that separates reading a claim from comparing it.
    t = tree('- subject.py: %s\n' % hashlib.sha256(BODY).hexdigest().upper())
    rc, out = run([t])
    arms.append(('W43 a CORRECT uppercase sha256 pin is a MATCH, not a false MISMATCH',
                 count(out, 'MATCH') == 1 and count(out, 'MISMATCH') == 0 and rc == 0, rc,
                 'MATCH=%s MISMATCH=%s (must be 1 and 0)'
                 % (count(out, 'MATCH'), count(out, 'MISMATCH'))))

    t = tree('The file `subject.py` was measured at Git blob %s.\n' % BLOB.upper())
    rc, out = run([t])
    arms.append(('W44 a CORRECT uppercase blob pin is a MATCH, not a false MISMATCH',
                 count(out, 'MATCH') == 1 and count(out, 'MISMATCH') == 0 and rc == 0, rc,
                 'MATCH=%s MISMATCH=%s (must be 1 and 0)'
                 % (count(out, 'MATCH'), count(out, 'MISMATCH'))))

    # W45-W46 -- SHA256's own case class, which only a TWO-NAME line can test.
    #
    # Found by MAAT reviewing #653, whose point 3 removed the widening on the measurement
    # that it "has no visible effect". That measurement was taken on a one-name line, and
    # on such a line the paired form reads the value through HEX64, which has always
    # accepted uppercase -- so SHA256's class never decided the outcome and the widening
    # really did look inert. The paired form is refused once a line carries two names and
    # two values, and SHA256 is then the ONLY form that reads the line. Measured on main
    # 2dd7d7b with this seat's own fixtures, reproducing MAAT's:
    #
    #   `- a.py: <WRONG>, b.py: <RIGHT>` lowercase -> MISMATCH rc 1
    #   the same line in UPPERCASE               -> NO_CLAIMS rc 0, 1 line counted silent
    #   one name, one value, wrong, uppercase    -> MISMATCH rc 1   (why W38 was blind)
    #   two names, BOTH pins right, uppercase    -> NO_CLAIMS, not MATCH 2
    #
    # Both arms use two names for that reason; a one-name fixture cannot fire here. W46 is
    # the right-pin half, kept because W43/W44 taught this file that a wrong pin cannot
    # separate reading a claim from comparing it -- reading-without-normalising and
    # reading-and-normalising agree on wrong bytes.
    other = BODY + b'different'
    other_sha = hashlib.sha256(other).hexdigest()
    wrong = 'deadbeef' + SHA[8:]

    t = tree('- subject.py: %s, other.py: %s\n' % (wrong.upper(), other_sha.upper()))
    (t / 'other.py').write_bytes(other)
    rc, out = run([t])
    arms.append(('W45 a WRONG uppercase pin on a two-name line is caught, not silent',
                 count(out, 'MISMATCH') == 1 and rc == 1, rc,
                 'MATCH=%s MISMATCH=%s further=%s (must be 1, 1 and None)'
                 % (count(out, 'MATCH'), count(out, 'MISMATCH'), further(out))))

    t = tree('- subject.py: %s, other.py: %s\n' % (SHA.upper(), other_sha.upper()))
    (t / 'other.py').write_bytes(other)
    rc, out = run([t])
    arms.append(('W46 two CORRECT uppercase pins on one line are MATCH 2, not NO_CLAIMS',
                 count(out, 'MATCH') == 2 and count(out, 'MISMATCH') == 0 and rc == 0, rc,
                 'MATCH=%s MISMATCH=%s (must be 2 and 0)'
                 % (count(out, 'MATCH'), count(out, 'MISMATCH'))))

    width = max(len(a[0]) for a in arms)
    inert = 0
    for name, ok, rc, detail in arms:
        if not ok:
            inert += 1
        print('[%s] %-*s exit=%s  %s' % ('ok  ' if ok else 'FAIL', width, name, rc, detail))
    print()
    print('ARMS %d  FIRED %d  INERT %d' % (len(arms), len(arms) - inert, inert))
    if inert:
        print('RESULT=NOT_LOAD_BEARING -- the checker is not evidence until every arm fires.')
        return 1
    print('RESULT=DISCRIMINATING on all %d arms.' % len(arms))
    return 0


if __name__ == '__main__':
    sys.exit(main())
