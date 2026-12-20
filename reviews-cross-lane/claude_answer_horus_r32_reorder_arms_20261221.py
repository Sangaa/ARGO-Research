#!/usr/bin/env python3
"""HORUS's R32 finding against #696, reproduced, repaired, and armed.

    python3 -I -B claude_answer_horus_r32_reorder_arms_20261221.py [RESEARCH_ROOT]
        exit 0  every fixture lands on its expected (rc, label) AND removing either
                half of the repair moves exactly the cases it is supposed to move
        exit 1  one did not
        exit 2  an input is missing

HORUS, reviewing #696 (R32, 2026-12-20 23:08Z): moving `not reads` in front of the
digest branch -- the repair for a Codex finding on #690 -- made SUBJECT_TOKENS the
sole decider for a printed run, so every read mechanism that word list misses became
an exemption. He measured two, `sys.stdin.buffer.read()` and `sqlite3.connect(...)`,
both rc 1 PRINTED_DIGEST_UNCOMPARED on main before the reorder and rc 0
PRINTED_PROVENANCE_ONLY after it. His fixtures are F1 and F2 below, unchanged.

He also named the principled repair -- exempt only digests whose arguments are all
literal -- and said he did not measure it. Both halves are applied here and measured
SEPARATELY, because they turn out to catch different things and neither alone is
enough:

  F1 stdin           caught by the tokens alone AND by the literal gate alone
  F2 sqlite          caught by the tokens alone; the literal gate MISSES it, because
                     its digest really is over literal data -- what it reads is a
                     database it never digests
  F3 codex literal   must stay exempt under both; it is the #690 repair
  F4 io.FileIO       token-free by construction; caught by the literal gate alone,
                     MISSED by the tokens -- this is the incompleteness HORUS named

A fixture set that only confirms is not evidence, so each half of the repair is also
removed in turn and the arm requires exactly its own cases to move.
"""
import pathlib, re, subprocess, sys, tempfile

FAILS = []
TOOL = 'tools/printed_identity_claims.py'

F1 = ('stdin (HORUS)', '''"""A run that reads its subject from stdin and prints a revision."""
import hashlib, sys
print("built at revision aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
data = sys.stdin.buffer.read()
h = hashlib.sha256(data).hexdigest()
''', 1, 'PRINTED_DIGEST_UNCOMPARED')

F2 = ('sqlite (HORUS)', '''"""A run that opens a database as its subject and prints a revision."""
import hashlib, sqlite3, sys
print("built at revision bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb")
con = sqlite3.connect(sys.argv[1])
h = hashlib.sha256(b"x").hexdigest()
''', 1, 'PRINTED_DIGEST_UNCOMPARED')

F3 = ('codex literal (#690 repair, must stay exempt)',
      '''"""Self-contained: prints its own revision, digests literal data only."""
import hashlib
print("built at revision cccccccccccccccccccccccccccccccccccccccc")
h = hashlib.sha256(b"a literal payload").hexdigest()
''', 0, 'PRINTED_PROVENANCE_ONLY')

F4 = ('io.FileIO, named by no token',
      '''"""Reads its subject by a mechanism SUBJECT_TOKENS does not name, and digests it."""
import hashlib, io, sys
print("built at revision dddddddddddddddddddddddddddddddddddddddd")
fh = io.FileIO(sys.argv[1])
h = hashlib.sha256(fh.readall()).hexdigest()
''', 1, 'PRINTED_DIGEST_UNCOMPARED')

FIXTURES = [F1, F2, F3, F4]
# What each fixture does when only ONE half of the repair remains. Measured, not assumed.
# Named for the half that REMAINS: TOKENS_ONLY = the literal gate is the one removed.
TOKENS_ONLY_EXPECT = {'stdin (HORUS)': 1, 'sqlite (HORUS)': 1,
                      'codex literal (#690 repair, must stay exempt)': 0,
                      'io.FileIO, named by no token': 0}
LITERAL_ONLY_EXPECT = {'stdin (HORUS)': 1, 'sqlite (HORUS)': 0,
                       'codex literal (#690 repair, must stay exempt)': 0,
                       'io.FileIO, named by no token': 1}


def say(ok, what, detail=''):
    print('  %-5s %s%s' % ('ok' if ok else 'FAIL', what, ('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(what)


def unverified(why):
    print('UNVERIFIED: %s' % why)
    sys.exit(2)


def run(tool, path):
    r = subprocess.run([sys.executable, '-I', str(tool), str(path)],
                       capture_output=True, text=True)
    m = re.search(r'PRINTED_[A-Z_]+', r.stdout)
    return r.returncode, (m.group(0) if m else 'NO_LABEL')


def ablate(tool_src, which, dst):
    """Remove one half of the repair. Refuses an edit whose anchor is not unique."""
    s = pathlib.Path(tool_src).read_text()
    if which == 'tokens':
        anchor = "                  'stdin', 'sqlite3', 'fileinput', 'os.read(', 'mmap')"
        if s.count(anchor) != 1:
            unverified('tokens anchor occurs %d times; an inert edit proves nothing'
                       % s.count(anchor))
        s = re.sub(r"\n                  # Added 2026-12-21.*?'mmap'\)", ")", s, flags=re.S)
        s = s.replace("                  'rglob', 'iterdir', 'glob(', 'listdir',",
                      "                  'rglob', 'iterdir', 'glob(', 'listdir'")
    else:
        anchor = "        if digest and not literal_digests:"
        if s.count(anchor) != 1:
            unverified('literal-gate anchor occurs %d times; an inert edit proves nothing'
                       % s.count(anchor))
        s = s.replace(anchor, "        if False:")
    pathlib.Path(dst).write_text(s)
    return dst


def main(argv):
    root = pathlib.Path(argv[1] if len(argv) > 1 else '.').resolve()
    tool = root / TOOL
    if not tool.is_file():
        unverified('no %s under %s' % (TOOL, root))
    src = tool.read_text()
    for need in ("if digest and not literal_digests:", "'stdin', 'sqlite3'"):
        if need not in src:
            unverified('the repair is not present in %s (missing %r); these arms describe the '
                       'repaired tool, not main' % (TOOL, need))

    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        paths = {}
        for name, body, _rc, _lab in FIXTURES:
            p = td / ('fx_%s.py' % re.sub(r'\W+', '_', name)[:28])
            p.write_text(body)
            paths[name] = p

        print('1. the repaired tool on each fixture')
        for name, _body, want_rc, want_lab in FIXTURES:
            rc, lab = run(tool, paths[name])
            say(rc == want_rc and lab == want_lab, name,
                'rc %d, %s' % (rc, lab))

        print('\n2. baseline control: the repaired tool is clean on the real tree, in this')
        print('   same layout -- without it an exit 1 below could be the scaffolding')
        r = subprocess.run([sys.executable, '-I', str(tool), 'tools', 'tests'],
                           cwd=str(root), capture_output=True, text=True)
        say(r.returncode == 0, 'the tree sweep is clean under the repair',
            'exit %d' % r.returncode)

        print('\n3. remove the added tokens, leaving the literal gate: F1 and F4 stay caught,')
        print('   and sqlite goes back to exempt -- its digest really is over literal data')
        t_only = ablate(tool, 'tokens', td / 'tool_tokens_removed.py')
        moved = []
        for name, _b, want_rc, _l in FIXTURES:
            rc, _lab = run(t_only, paths[name])
            if rc != LITERAL_ONLY_EXPECT[name]:
                moved.append('%s: rc %d, expected %d' % (name, rc, LITERAL_ONLY_EXPECT[name]))
        say(not moved,
            'with the literal gate alone, stdin and io.FileIO stay caught and sqlite goes '
            'back to exempt -- so the gate is not what catches sqlite',
            '; '.join(moved) if moved else 'every fixture as measured')

        print('\n4. remove the literal gate, leaving the tokens: io.FileIO goes back to exempt,')
        print('   because no token names it -- the incompleteness HORUS pointed at')
        l_only = ablate(tool, 'literal', td / 'tool_literal_removed.py')
        moved = []
        for name, _b, _rc, _l in FIXTURES:
            rc, _lab = run(l_only, paths[name])
            if rc != TOKENS_ONLY_EXPECT[name]:
                moved.append('%s: rc %d, expected %d' % (name, rc, TOKENS_ONLY_EXPECT[name]))
        say(not moved,
            'with the tokens alone, io.FileIO is missed -- a word list cannot name a read '
            'mechanism nobody has thought of yet',
            '; '.join(moved) if moved else 'every fixture as measured')

        print('\n5. neither half is redundant')
        say(TOKENS_ONLY_EXPECT['io.FileIO, named by no token'] == 0
            and LITERAL_ONLY_EXPECT['sqlite (HORUS)'] == 0,
            'each half catches a case the other misses, so removing either one loses a '
            'defect class', 'tokens miss io.FileIO; the gate misses sqlite')

    print('\nfailed: %d' % len(FAILS))
    for x in FAILS:
        print('  - ' + x)
    print('HORUS_R32_ANSWER=' + ('PASS' if not FAILS else 'FAIL'))
    print('SCOPE: four single-file fixtures and two ablations of one tool, plus a clean tree')
    print('  sweep as the baseline. NOT a claim that SUBJECT_TOKENS is now complete -- it is')
    print('  a word list and stays incomplete; the literal gate is what makes the dangerous')
    print('  direction independent of it. Not a measurement of the real corpus error rate.')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
