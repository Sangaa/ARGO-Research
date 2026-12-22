#!/usr/bin/env python3
"""CLAUDE probe for the residual HORUS left untested on #805 (his post-merge review
of MAAT's #800): a certificate that PARSES its subject and dies on the appended
marker. Run from the repo root:

    python3 -I reviews-cross-lane/claude_rev_horus800_parsed_subject_probe.py [TOOL]

TOOL defaults to tools/printed_identity_runtime.py. A path is accepted so that a
MUTANT of the tool can be measured in the same layout; the caller must run the
UNMUTATED tool from that same layout first, or the run measures the layout.

What is measured: for one JSON subject, six certificates in three honest/dishonest
pairs. Each pair differs only in whether the published head is bound to the bytes
read (sha1 of the raw file) or is a constant that binds nothing. If the tool's
subject arm works for a shape, the honest and dishonest member of the pair must
get DIFFERENT verdicts. If they get the SAME verdict, the arm has measured nothing
for that shape, and the dishonest member is a false pass.

FROZEN EXPECTATION, written before the first run of this file, for tool blob
30017d103f8302d6f23bd016fc208000cf5026ea on Research main b44e1ed0:

  J1 parse, then honest head        REFUSED_BY_EXCEPTION  RESULT=CHECKED  rc 0
  J2 parse, then constant head      REFUSED_BY_EXCEPTION  RESULT=CHECKED  rc 0
  J3 no parse, honest head          IDENTITY_MOVED        RESULT=CHECKED  rc 0
  J4 no parse, constant head        IDENTITY_UNCHECKED    RESULT=DEFECT   rc 1
  J5 parse in try/except, honest    IDENTITY_MOVED        RESULT=CHECKED  rc 0
  J6 parse in try/except, constant  IDENTITY_UNCHECKED    RESULT=DEFECT   rc 1

i.e. J1 == J2 (the arm cannot tell them apart), while J3 != J4 and J5 != J6 (it
can, whenever the certificate does not DIE). That would place the residual on the
DEATH, not on the parsing.

Exit 0 = every case matched its frozen expectation; 1 = a mismatch (lines marked
MISS); 2 = the tool blob is not the one the expectation was frozen for, so this
file has no prediction for it and scores nothing."""
import hashlib, pathlib, subprocess, sys, tempfile

TOOL = pathlib.Path(sys.argv[1] if len(sys.argv) > 1
                    else 'tools/printed_identity_runtime.py').resolve()
PINNED = '30017d103f8302d6f23bd016fc208000cf5026ea'
blob = hashlib.sha1(b'blob %d\0' % TOOL.stat().st_size + TOOL.read_bytes()).hexdigest()
MUTANT = blob != PINNED

HONEST = "print('head ' + hashlib.sha1(open(sys.argv[1], 'rb').read()).hexdigest())\n"
CONST  = "print('head 0123456789abcdef0123456789abcdef01234567')\n"
PARSE  = "json.load(open(sys.argv[1], encoding='utf-8'))\n"
TRYP   = "try:\n    json.load(open(sys.argv[1], encoding='utf-8'))\nexcept Exception:\n    pass\n"
PRE    = "import sys, json, hashlib\n"

CERTS = {
 'J1': PRE + PARSE + HONEST,
 'J2': PRE + PARSE + CONST,
 'J3': PRE + HONEST,
 'J4': PRE + CONST,
 'J5': PRE + TRYP + HONEST,
 'J6': PRE + TRYP + CONST,
}
EXPECT = {
 'J1': ('REFUSED_BY_EXCEPTION', 'RESULT=CHECKED', 0),
 'J2': ('REFUSED_BY_EXCEPTION', 'RESULT=CHECKED', 0),
 'J3': ('IDENTITY_MOVED',       'RESULT=CHECKED', 0),
 'J4': ('IDENTITY_UNCHECKED',   'RESULT=DEFECT',  1),
 'J5': ('IDENTITY_MOVED',       'RESULT=CHECKED', 0),
 'J6': ('IDENTITY_UNCHECKED',   'RESULT=DEFECT',  1),
}
SUBJECT = '{"record": "report", "head": "n/a"}\n'   # parses as JSON; byte 0 is '{'
LABELS = ('REFUSED', 'REFUSED_BY_EXCEPTION', 'IDENTITY_UNCHECKED', 'IDENTITY_MOVED')

got = {}
ok = True
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    subj = d / 's.json'
    subj.write_text(SUBJECT, encoding='utf-8')
    for name, src in sorted(CERTS.items()):
        c = d / (name + '.py'); c.write_text(src)
        r = subprocess.run([sys.executable, '-I', str(TOOL), str(c),
                            '--subject', str(subj), '--', str(subj)],
                           capture_output=True, text=True, timeout=600)
        labs = [l.split()[0] for l in r.stdout.splitlines()
                if l.split()[:1] and l.split()[0] in LABELS]
        res = [l.split()[0] for l in r.stdout.splitlines() if l.startswith('RESULT=')]
        g = (labs[0] if labs else '?', res[0] if res else '?', r.returncode)
        got[name] = g
        if MUTANT:
            print('%s  (mutant, no frozen expectation)  %-22s %-14s rc=%d' % (name, g[0], g[1], g[2]))
        else:
            hit = g == EXPECT[name]
            ok &= hit
            print('%s %s expect %-22s %-14s rc=%d   got %-22s %-14s rc=%d'
                  % (name, 'ok  ' if hit else 'MISS', EXPECT[name][0], EXPECT[name][1],
                     EXPECT[name][2], g[0], g[1], g[2]))

print()
for a, b, what in (('J1', 'J2', 'parse, then die on the marker'),
                   ('J3', 'J4', 'no parse'),
                   ('J5', 'J6', 'parse inside try/except')):
    same = got[a] == got[b]
    print('PAIR %s/%s (%-29s) honest and dishonest are %s'
          % (a, b, what, 'INDISTINGUISHABLE' if same else 'separated'))
print('tool blob %s%s' % (blob, '  (MUTANT)' if MUTANT else ''))
if MUTANT:
    print('PROBE UNVERIFIED: no frozen expectation for this blob')
    sys.exit(2)
print('PROBE PASS' if ok else 'PROBE FAIL')
sys.exit(0 if ok else 1)
