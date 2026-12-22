"""Codex P1 on Research #824, reproduced before it is accepted.

Claim: with the validator run `-X pycache_prefix=/`, the mirrored cache directory
resolves to the SOURCE directory itself, and the glob `<stem>.*` then deletes
`subject.py`.

Expectation frozen before the first run: after the tool has run, subject.py does
NOT exist, and the tool answers UNVERIFIED (exit 2) because the baseline could
not import it.
"""
import pathlib, subprocess, sys, tempfile
SUB = 'def ok(a, b):\n    return a > 0 and b > 0\n'
VAL = '''import sys, os
D = %r
sys.path.insert(0, D)
from subject import ok
print('OK')
sys.exit(0)
'''
tool = sys.argv[1]
with tempfile.TemporaryDirectory() as t:
    d = pathlib.Path(t)
    (d / 'subject.py').write_text(SUB)
    (d / 'validate.py').write_text(VAL % str(d))
    cmd = [sys.executable, '-I', tool, str(d / 'subject.py'), '--validator',
           sys.executable, '-I', '-X', 'pycache_prefix=/', str(d / 'validate.py')]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    print('exit %d' % p.returncode)
    print('subject.py still exists: %s' % (d / 'subject.py').exists())
    print('validate.py still exists: %s' % (d / 'validate.py').exists())
    for l in p.stdout.splitlines():
        if l.startswith('RESULT=') or 'already failing' in l:
            print(l[:160])
