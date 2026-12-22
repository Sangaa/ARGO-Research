"""HORUS's P4 of Research #817, reproduced before the finding is accepted, then
re-measured against the repair. Expectations frozen in this docstring before the
first run: PRE  -> exit 1 and '; 2 uncovered,'  (his measured false verdict)
                   POST -> exit 1 and '; 1 uncovered,' (the right answer)
Both tools are run on the SAME pinned fixture, with the validator isolated and
given a cache prefix, which is the only shape that opens the hole.
"""
import pathlib, subprocess, sys, tempfile
SUB = 'def ok(a, b):\n    return a > 0 and b > 0\n'
VAL = '''import sys, os
D = %r
os.utime(os.path.join(D, 'subject.py'), (1000000000, 1000000000))
sys.path.insert(0, D)
from subject import ok
bad = [c for c, want in (((1, 1), True), ((1, -1), False)) if ok(*c) is not want]
print('FAILED' if bad else 'OK', bad)
sys.exit(1 if bad else 0)
'''
for label, tool in (('PRE  (HEAD)', sys.argv[1]), ('POST (repair)', sys.argv[2])):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        (d / 'subject.py').write_text(SUB)
        (d / 'validate.py').write_text(VAL % str(d))
        pc = d / 'pycache'
        pc.mkdir()
        cmd = [sys.executable, '-I', tool, str(d / 'subject.py'), '--validator',
               sys.executable, '-I', '-X', 'pycache_prefix=%s' % pc,
               str(d / 'validate.py')]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        line = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
        print('%-14s exit %d | %s' % (label, p.returncode, line[-1] if line else p.stdout.strip()[-120:]))
