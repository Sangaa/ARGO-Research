#!/usr/bin/env python3
"""MAAT probe for Research #789: does `^= 0x01` keep a UTF-8 text subject decodable,
end to end through tools/printed_identity_runtime.py?  Run from the repo root:
    python3 -I reviews-cross-lane/maat_rev_789_decode_probe.py
Predictions were frozen before the first run (see the review record)."""
import pathlib, subprocess, sys, tempfile
TOOL = pathlib.Path('tools/printed_identity_runtime.py').resolve()
HEAD = 'head 0123456789abcdef0123456789abcdef01234567'
CERTS = {
 'T1': "import sys\nopen(sys.argv[1], encoding='utf-8').read()\nprint(%r)\n" % HEAD,
 'T2': "import sys\ntry:\n    open(sys.argv[1], encoding='utf-8').read()\nexcept Exception:\n    sys.exit(2)\nprint(%r)\n" % HEAD,
}
SUBJECTS = {  # first bytes in brackets
 'je  U+C81C [ec a0 9c]': '\uc81c\ubaa9 report\n',   # EC->ED, ED A0 = surrogate
 'ja  U+C790 [ec 9e 90]': '\uc790\ub8cc report\n',   # control: ED 9E is valid
 'jm  U+1100 [e1 84 80]': '\u1100 jamo report\n',    # E1->E0, E0 84 = overlong
 'asc ASCII  [70]':       'plain ascii\n',          # control
}
CASES = [('T1','je'),('T2','je'),('T1','ja'),('T1','jm'),('T1','asc')]
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    for name, src in CERTS.items():
        (d / (name + '.py')).write_text(src)
    keys = {k.split()[0]: k for k in SUBJECTS}
    for c, s in CASES:
        p = d / ('s_%s.txt' % s); p.write_text(SUBJECTS[keys[s]], encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(TOOL), str(d / (c + '.py')),
                            '--subject', str(p), '--', str(p)],
                           capture_output=True, text=True, timeout=300)
        lab = [l.split()[0] for l in r.stdout.splitlines()
               if l.split()[:1] and l.split()[0] in ('REFUSED', 'REFUSED_BY_EXCEPTION',
                                                     'IDENTITY_UNCHECKED', 'IDENTITY_MOVED')]
        res = [l for l in r.stdout.splitlines() if l.startswith('RESULT=')]
        print('%-3s %-24s label=%-22s %s rc=%d' % (c, keys[s], ','.join(lab),
              res[0].split()[0] if res else '?', r.returncode))
