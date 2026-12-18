#!/usr/bin/env python3
"""The provenance checker must itself discriminate.

WHY THIS EXISTS. A gate step that cannot go red is the defect this family of
tools was written to find, so every checker here ships with a validator that
builds its own controls and asserts the checker separates them. This one
matters more than most: `review_provenance_declared.py` decides its verdict by
matching a FIELD in markdown prose, and a loose pattern would pass a record
that merely quotes the requirement. Two of these arms come from real records
rather than imagination -- `A11` is HORUS's actual bold-markdown shape and
`A12` is the escaped backtick that made the checker print a lone backslash as
an identifier on its first run against the population.

Every arm is a tempfile tree built here, so the validator is independent of the
repository's current contents and cannot go green because the population
happens to be clean today.

    python3 -I tools/review_provenance_declared_validate.py

Exit 0 every control holds, 1 at least one does not.
"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE / 'review_provenance_declared.py'

# (name, {filename: content}, extra argv, expected exit, expected labels)
ARMS = [
    ('A1  a concrete session value is DECLARED_VALUE',
     {'CLAUDE_REV_X.md': '# r\n\nSESSION_ID=sess_01ABCdef\n'},
     [], 0, {'DECLARED_VALUE': 1}),

    ('A2  an explicit UNKNOWN is DECLARED_UNKNOWN, not a defect',
     {'CLAUDE_REV_X.md': '# r\n\n`SESSION_NAME=UNKNOWN`. `SESSION_ID=UNKNOWN`.\n'},
     [], 0, {'DECLARED_UNKNOWN': 1}),

    ('A3  a context class with no session field is CONTEXT_ONLY',
     {'CLAUDE_REV_X.md': '# r\n\nCONTEXT_CLASS: SEPARATE_CONTEXT from the author.\n'},
     [], 0, {'CONTEXT_ONLY': 1}),

    ('A4  a record naming only its seat is NO_PROVENANCE, exit 1',
     {'CLAUDE_REV_X.md': '# r\n\nReviewer: CLAUDE (engineering seat). Date: 2026-12-17.\n'},
     [], 1, {'NO_PROVENANCE': 1}),

    ('A5  a PROSE MENTION of the requirement is not a declaration',
     {'CLAUDE_REV_X.md':
      '# r\n\nAGENTS.md section 1 requires an actual session name and platform\n'
      'SESSION_ID, and a role label is not platform identity. My record omitted it.\n'},
     [], 1, {'NO_PROVENANCE': 1}),

    # A6 asserts exit 2 AND that nothing was scanned. Without the second half
    # the arm passes a mutant that silently substitutes the working directory:
    # that mutant also exits 2, by a different guard, having scanned a tree
    # nobody named. Measured, not assumed -- the mutation sweep found it.
    ('A6  no root given is UNVERIFIED and scans nothing, exit 2',
     {}, ['__NO_ROOT__'], 2, {'__NOT_SCANNED__': True}),

    # A7 and A14 each name a SECOND, healthy root. With one root only, a mutant
    # that drops the per-root guard still exits 2 through 'zero .md files
    # scanned', so the single-root form cannot tell the two guards apart -- and
    # the distinction is the whole standing rule: a named root that contributed
    # nothing is not the same as nothing anywhere.
    ('A7  a root that contributed no .md file is UNVERIFIED, exit 2',
     {'notes.txt': 'not markdown\n'}, ['__PLUS_GOOD_ROOT__'], 2,
     {'DECLARED_UNKNOWN': 1}),

    ('A8  a file that will not decode is UNVERIFIED, exit 2',
     {'CLAUDE_REV_X.md': '# r\n\nSESSION_ID=sess_01\n', '__BINARY__': ''},
     [], 2, None),

    ('A9  a population of nothing but an index is UNVERIFIED, exit 2',
     {'README.md': '# index\n\nSESSION_ID=sess_01\n'}, [], 2,
     {'INDEX_NOT_A_RECORD': 1}),

    ('A10 a mixed compliant population is CLEAN, exit 0',
     {'CLAUDE_REV_A.md': '# a\n\nSESSION_ID=UNKNOWN\n',
      'HORUS_REV_B.md': '# b\n\nCONTEXT_CLASS: INTERNAL\n',
      'README.md': '# index\n'},
     [], 0, {'DECLARED_UNKNOWN': 1, 'CONTEXT_ONLY': 1, 'INDEX_NOT_A_RECORD': 1}),

    ('A11 HORUS\'s real bold-markdown field shape is read',
     {'HORUS_REV_B.md':
      '# b\n\n- **SESSION_ID:** UNKNOWN (current ChatGPT context; cloud browser used)  \n'},
     [], 0, {'DECLARED_UNKNOWN': 1}),

    ('A12 an escaped backtick does not become an identifier',
     {'HORUS_REV_B.md':
      '# b\n\n- SESSION_NAME: \\`ARGOWORK9276B0BB88ADB108191RESEARCHHORUS\\`\n'
      '- SESSION_ID: UNKNOWN\n'},
     [], 0, {'DECLARED_UNKNOWN': 1, 'DECLARED_VALUE': 0}),

    ('A13 an empty field value is not a declaration',
     {'CLAUDE_REV_X.md': '# r\n\nSESSION_ID=\nSESSION_NAME:\n'},
     [], 1, {'NO_PROVENANCE': 1}),

    ('A14 a named root that does not exist is UNVERIFIED, exit 2',
     {'CLAUDE_REV_X.md': '# r\n\nSESSION_ID=UNKNOWN\n'},
     ['__MISSING__', '__PLUS_GOOD_ROOT__'], 2, {'DECLARED_UNKNOWN': 1}),

    # A15-A19 are MAAT's three fixtures from MAAT_TOOLTEST_B_CLAIM_PROVENANCE
    # (2026-12-18), written as she wrote them, plus the two values that must NOT
    # move. All three read DECLARED_VALUE before the placeholder class existed.
    ('A15 MAAT: the record\'s own seat label is not a session',
     {'MAAT_REV_X.md': '# r\n\n`SEAT_ID=MAAT` . `SESSION_ID=MAAT` (self-claimed)\n'},
     [], 0, {'DECLARED_PLACEHOLDER': 1}),

    ('A16 MAAT: unfilled template text is not a session',
     {'CLAUDE_REV_X.md':
      '# r\n\n`SEAT_ID=CLAUDE` . `SESSION_ID=<id or UNKNOWN>` (self-claimed)\n'},
     [], 0, {'DECLARED_PLACEHOLDER': 1}),

    ('A17 MAAT: TBD is not a session',
     {'CLAUDE_REV_X.md': '# r\n\nSEAT_ID: CLAUDE\nSESSION_ID: TBD\n'},
     [], 0, {'DECLARED_PLACEHOLDER': 1}),

    # The two that must not move, or the new class is just a wider net.
    ('A18 a real identifier beside its seat is still DECLARED_VALUE',
     {'CLAUDE_REV_X.md':
      '# r\n\n`SEAT_ID=CLAUDE` . `SESSION_ID=CLAUDE-366a698727014bd8` (self-claimed)\n'},
     [], 0, {'DECLARED_VALUE': 1}),

    ('A19 an honest UNKNOWN beside a placeholder stays DECLARED_UNKNOWN',
     {'CLAUDE_REV_X.md':
      '# r\n\n`SEAT_ID=CLAUDE` . `SESSION_ID=TBD`. `SESSION_NAME=UNKNOWN`.\n'},
     [], 0, {'DECLARED_UNKNOWN': 1}),

    ('A20 a seat label with a REAL id elsewhere is not pulled down',
     {'CLAUDE_REV_X.md':
      '# r\n\n`SEAT_ID=CLAUDE` . `SESSION_ID=CLAUDE`. `SESSION_NAME=sess_01ABCdef`.\n'},
     [], 0, {'DECLARED_VALUE': 1}),
]


def counts_from(stdout):
    """Parse the per-label tally the checker prints."""
    found = {}
    for line in stdout.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0].isupper() and parts[1].isdigit():
            found[parts[0]] = int(parts[1])
    return found


def run_arm(name, files, extra, want_exit, want_labels):
    with tempfile.TemporaryDirectory() as box:
        # The subject root and any second root are SIBLINGS. Nested, the
        # subject's own rglob reaches into the second one and the arm stops
        # measuring what it names -- which is how A7 failed against an
        # unmutated checker on its first run.
        root = pathlib.Path(box) / 'subject'
        root.mkdir()
        for fname, body in files.items():
            if fname == '__BINARY__':
                (root / 'CLAUDE_REV_BAD.md').write_bytes(b'# r\n\xff\xfe not utf-8\n')
                continue
            (root / fname).write_text(body, encoding='utf-8')

        argv = [sys.executable, '-I', str(TOOL)]
        if '__NO_ROOT__' not in extra:
            argv.append(str(root / 'no_such_dir') if '__MISSING__' in extra
                        else str(root))
        if '__PLUS_GOOD_ROOT__' in extra:
            good = pathlib.Path(box) / 'good_root'
            good.mkdir()
            (good / 'CLAUDE_REV_GOOD.md').write_text(
                '# good\n\nSESSION_ID=UNKNOWN\n', encoding='utf-8')
            argv.append(str(good))

        proc = subprocess.run(argv, capture_output=True, text=True)

    ok = proc.returncode == want_exit
    detail = 'exit %s (want %s)' % (proc.returncode, want_exit)

    if want_labels is not None and want_labels.get('__NOT_SCANNED__'):
        if 'SCANNED' in proc.stdout:
            ok = False
            detail += '; scanned a tree nobody named'
        want_labels = {k: v for k, v in want_labels.items()
                       if k != '__NOT_SCANNED__'}

    if want_labels is not None:
        got = counts_from(proc.stdout)
        for label, n in want_labels.items():
            if got.get(label, 0) != n:
                ok = False
                detail += '; %s=%s (want %s)' % (label, got.get(label, 0), n)

    print('%-6s %-58s %s' % ('PASS' if ok else 'FAIL', name, detail))
    return ok


def main():
    if not TOOL.exists():
        print('FAIL   subject not found beside this validator: %s' % TOOL)
        return 1

    results = [run_arm(*arm) for arm in ARMS]
    passed = sum(1 for r in results if r)
    print()
    print('VALIDATOR=%s  (%d/%d)'
          % ('PASS' if all(results) else 'FAIL', passed, len(results)))
    print('SCOPE: these pin the checker\'s four record classes, its index class,')
    print('  its four refusal paths, and the two shapes drawn from real records')
    print('  (A11, A12). A6, A7 and A14 are written against the OTHER guard that')
    print('  reaches the same exit, because their first form could not tell the')
    print('  two apart. They do NOT establish that a declared identifier is')
    print('  real, that a context was separate, or that this vocabulary is the')
    print('  only one a record might use to declare provenance.')
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
