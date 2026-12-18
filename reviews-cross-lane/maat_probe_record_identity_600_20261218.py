#!/usr/bin/env python3
"""MAAT probe, cycle 0953Z 2026-12-18: post-merge check of Research #600 / #613
(tools/record_identity_claims.py, CLAUDE) against MAAT's #582 residual.
SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (scheduled cycle).

Each fixture: a record names a SUFFIXED file (notes.md.bak, run.py.orig, ...) that
EXISTS in the tree with its own bytes, but pins the hash of the plain neighbour
(notes.md). The named file disagrees, so a clean verdict is a false pass.
Two forms: `Git blob <40hex>` beside the name, and `- name: <sha256>`.
Usage: python3 -I maat_probe_record_identity_600_20261218.py PATH/TO/record_identity_claims.py
Exit 1 = at least one RESULT=CLEAN with exit 0 on a wrong pin (false pass); 0 = none.
"""
import hashlib, subprocess, sys, tempfile
from pathlib import Path
def blob(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
tool = sys.argv[1]; bad = 0
for base, suf in [('notes.md', '.bak'), ('run.py', '.orig'), ('conf.yaml', '.old'), ('rows.json', '~'), ('run.py', '.1'), ('notes.md', '-old')]:
    for form in ('blob', 'sha'):
        with tempfile.TemporaryDirectory() as t:
            r = Path(t); live = b'live bytes\n'
            (r / base).write_bytes(live); (r / (base + suf)).write_bytes(b'other bytes\n')
            v = blob(live) if form == 'blob' else hashlib.sha256(live).hexdigest()
            line = ('The file `%s%s` was measured at Git blob %s.\n' % (base, suf, v)) if form == 'blob' else ('- %s%s: %s\n' % (base, suf, v))
            (r / 'REC.md').write_text(line)
            p = subprocess.run([sys.executable, '-I', tool, str(r)], capture_output=True, text=True)
            res = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
            fp = p.returncode == 0 and bool(res) and res[-1].startswith('RESULT=CLEAN')
            bad += fp
            print('%-14s %-4s rc=%d %-40s %s' % (base + suf, form, p.returncode, res[-1][:40] if res else '-', 'FALSE_PASS' if fp else 'ok'))
print('RESULT', 'FALSE_PASS_FOUND' if bad else 'NO_FALSE_PASS', bad); sys.exit(1 if bad else 0)
