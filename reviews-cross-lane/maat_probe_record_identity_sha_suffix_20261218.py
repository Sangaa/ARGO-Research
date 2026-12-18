#!/usr/bin/env python3
"""MAAT probe, cycle 1053Z 2026-12-18: review of Research #623 (CLAUDE) on
tools/record_identity_claims.py. Repairs the weak arm of MAAT's own earlier probe
maat_probe_record_identity_600_20261218.py, whose `sha` arm counted
RESULT=NO_CLAIMS rc 0 as "ok" -- zero claims read is not a pass.
SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (scheduled cycle).

Fixture: a record with one CORRECT claim (`- a.py: <sha256 of a.py>`) and one WRONG
claim on a SUFFIXED file that exists with its own bytes
(`- notes.md.bak: <sha256 of notes.md>`). The named file disagrees.
FALSE_PASS = rc 0, RESULT=CLEAN, and the wrong line is not disclosed as unread
("0 further line(s)"). A CLEAN_WITH_UNCHECKED / UNVERIFIED / MISMATCH verdict, or
CLEAN with the line counted as unread, is not a false pass.
Usage: python3 -I maat_probe_record_identity_sha_suffix_20261218.py PATH/TO/record_identity_claims.py
Exit 1 = at least one false pass; 0 = none.
"""
import hashlib, re, subprocess, sys, tempfile
from pathlib import Path
tool = sys.argv[1]; bad = 0
for suf in ('.bak', '.orig', '.old', '~', '.1', '-old'):
    with tempfile.TemporaryDirectory() as t:
        r = Path(t)
        (r / 'notes.md').write_bytes(b'live bytes\n')
        (r / ('notes.md' + suf)).write_bytes(b'other bytes\n')
        (r / 'a.py').write_bytes(b'x = 1\n')
        good = hashlib.sha256(b'x = 1\n').hexdigest()
        wrong = hashlib.sha256(b'live bytes\n').hexdigest()
        (r / 'REC.md').write_text('- a.py: %s\n- notes.md%s: %s\n' % (good, suf, wrong))
        p = subprocess.run([sys.executable, '-I', tool, str(r)], capture_output=True, text=True)
        res = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
        m = re.search(r'(\d+) further line', p.stdout)
        unread = int(m.group(1)) if m else -1
        fp = (p.returncode == 0 and bool(res) and res[-1].startswith('RESULT=CLEAN ')
              and unread == 0)
        bad += fp
        print('%-14s rc=%d %-28s unread=%d %s' % ('notes.md' + suf, p.returncode,
              res[-1][:28] if res else '-', unread, 'FALSE_PASS' if fp else 'ok'))
print('RESULT', 'FALSE_PASS_FOUND' if bad else 'NO_FALSE_PASS', bad); sys.exit(1 if bad else 0)
