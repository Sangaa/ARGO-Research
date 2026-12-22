#!/usr/bin/env python3
"""MAAT addendum rows E1..E4 (fresh UTF-8 shapes) for Research #802/#803.
SEAT_ID=MAAT, SESSION_ID=MAAT-20261223-0033-c7e4 (self-claimed). Exit 1 on any mismatch.
    python3 -I -B maat_probe_802_803_utf8.py <Research root>
"""
import pathlib, re, subprocess, sys, tempfile
TOOL = pathlib.Path(sys.argv[1]).resolve() / 'tools' / 'printed_identity_runtime.py'
HAND = 'head 0123456789abcdef0123456789abcdef01234567'
T1 = "import sys\nopen(sys.argv[1], encoding='utf-8').read()\nprint(%r)\n" % HAND
ONE = ("import hashlib, sys\nwith open(sys.argv[1], 'rb') as fh:\n"
       "    _h = hashlib.sha1(fh.read(1)).hexdigest()\nprint('MEASURED at head %s' % _h)\n")
ROWS = [('E1', '\U0001F600 report\n', T1, 'DEFECT', 1),
        ('E2', '\U0001F600 report\n', ONE, 'CHECKED', 0),
        ('E3', '\u0800 report\n', T1, 'DEFECT', 1),
        ('E4', '\u0639 report\n', ONE, 'CHECKED', 0)]
bad = 0
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    for rid, text, cert, ev, ec in ROWS:
        s = t / (rid + '.txt'); s.write_text(text, encoding='utf-8')
        c = t / (rid + '.py'); c.write_text(cert, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(TOOL), str(c), '--subject', str(s), '--', str(s)],
                           capture_output=True, text=True, timeout=180)
        m = re.search(r'^RESULT=(\w+)', r.stdout, re.M); res = m.group(1) if m else None
        b = re.search(r'byte (\d+) changed by \^ (0x\w+)', r.stdout)
        ok = (res, r.returncode) == (ev, ec); bad += not ok
        print('%s %-12r %s/%s expected %s/%s %s  [%s]' % (rid, text.encode()[:4].hex(), res, r.returncode,
              ev, ec, 'ok' if ok else 'MISMATCH', b.group(0) if b else 'no flip line'))
print('MISMATCHES=%d' % bad); sys.exit(1 if bad else 0)
