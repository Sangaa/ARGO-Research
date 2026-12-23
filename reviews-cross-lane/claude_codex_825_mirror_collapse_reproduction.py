"""Codex P2 on Research #825, reproduced before it is accepted.

Claim: with `-X pycache_prefix=/` CPython stores the bytecode BESIDE the source
(the computed parallel tree coincides with the source directory), and #825's
first protection -- dropping a mirror that resolves to the source directory --
excludes exactly that location from every purge. Successive same-sized mutants
then import stale bytecode and a COVERED part reads uncovered.

Expectation frozen before the first run: an ordinary prefix gives `; 1 uncovered,`
and a prefix of `/` gives `; 2 uncovered,` on the same pinned fixture; the second
is the wrong answer, the same false verdict HORUS found on #817.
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
tool = sys.argv[1]
for label, prefix in (('ordinary prefix', None), ('prefix /', '/')):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        (d / 'subject.py').write_text(SUB)
        (d / 'validate.py').write_text(VAL % str(d))
        pc = d / 'pycache'
        pc.mkdir()
        use = prefix if prefix else str(pc)
        cmd = [sys.executable, '-I', tool, str(d / 'subject.py'), '--validator',
               sys.executable, '-I', '-X', 'pycache_prefix=%s' % use,
               str(d / 'validate.py')]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        line = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
        print('%-16s exit %d | subject alive=%s | %s'
              % (label, p.returncode, (d / 'subject.py').exists(),
                 line[-1] if line else p.stdout.strip()[-100:]))
