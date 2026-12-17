#!/usr/bin/env python3
"""
Control arms for tools/stream_tail_verdict.py.

A gate step that cannot fail is the defect this repository writes validators to
find, so this file does two things. First it runs nine arms, each a fresh
one-file git repository with one shape in it, and requires an exit code AND a
named line. Then it MUTATES the subject -- collapsing the distinction between a
tail that decides and a tail that only describes -- and requires the arms that
rest on that distinction to go RED. If they stay green, the arms are decoration
and this file says so and exits 1.

Two of the nine arms are false-positive controls bought from the repository
itself: N3 (`lines[-1]` where `lines` is a literal list -- a word is not a call)
and N4 (the `or`-as-fallback-in-a-message shape at
gold-market/reviews/claude_rev_gold_r02_guard_coverage_20261216_validate.py:117,
which the first revision of the subject reported as a decider).

    python3 -I tools/stream_tail_verdict_validate.py <repo root>

Exit 0 every arm as predicted and the mutation discriminates. 1 otherwise, named.
2 no subject, or no git (no verdict).
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUBJECT = HERE / 'stream_tail_verdict.py'

DECIDE = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = [l for l in p.stderr.splitlines() if l.strip()]
status = lines[-1].strip() if lines else '(none)'
if status != 'OK':
    raise SystemExit(1)
"""
REPORT = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
lines = p.stderr.splitlines()
print('tail was %s' % (lines[-1] if lines else '(none)'))
"""
LITERAL = REPORT + """
fixed = ['a', 'b', 'c']
if fixed[-1] != 'c':
    raise SystemExit(2)
"""
FALLBACK = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
v = None
ok = p.returncode == 0
print('rc=%d %s' % (p.returncode, v or p.stdout.strip().splitlines()[-1] if p.stdout.strip() else None), ok)
"""
ESCAPE = """import subprocess
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = [l for l in r.stderr.splitlines() if l.strip()]
    return r.returncode, (lines[-1] if lines else '(none)')
"""
VIA_LOCAL = """import subprocess
r = subprocess.run(['true'], capture_output=True, text=True)
err = (r.stderr or '').strip()
if err.split('\\n')[-1] == 'boom':
    raise SystemExit(3)
"""
NO_TAIL = """import subprocess
p = subprocess.run(['true'], capture_output=True, text=True)
print(p.stdout)
"""
BROKEN = "def f(:\n    pass\n"


def repo(files):
    t = Path(tempfile.mkdtemp()) / 'r'
    t.mkdir(parents=True)
    for name, text in files.items():
        (t / name).write_text(text)
    for cmd in (['git', 'init', '-q'], ['git', 'add', '-A']):
        if subprocess.run(cmd, cwd=t, capture_output=True).returncode != 0:
            shutil.rmtree(t.parent, ignore_errors=True)
            return None
    return t


def run(subject, root):
    p = subprocess.run([sys.executable, '-I', '-B', str(subject)] + ([str(root)] if root else []),
                       capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout


ARMS = [
    ('N1 a tail compared in an if test', {'a.py': DECIDE}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    ('N2 a tail only printed', {'a.py': REPORT}, 0, 'RESULT=NONE_DECIDE'),
    ('N3 a literal list subscripted alongside a real report '
     '(a word is not a call)', {'a.py': LITERAL}, 0,
     'population: 1 site(s) in 1 tracked .py file(s); 0 decide, 0 leave the frame undecided, 1 report'),
    ('N4 or-as-fallback inside a message '
     '(the site the first revision invented)', {'a.py': FALLBACK}, 0, 'RESULT=NONE_DECIDE'),
    ('N5 a tail returned to the caller', {'a.py': ESCAPE}, 1, 'UNDECIDED, LEAVES FRAME a.py:5'),
    ('N6 a stream bound to a local first, then compared', {'a.py': VIA_LOCAL}, 1,
     'DECIDES ON STREAM TAIL  a.py:4'),
    ('N7 no tail anywhere (empty population is not a clean one)', {'a.py': NO_TAIL}, 2,
     'UNVERIFIED: no stream-tail site found'),
    ('N8 a file that will not parse is not dropped', {'a.py': DECIDE, 'b.py': BROKEN}, 2,
     'UNVERIFIED: b.py will not parse'),
]
# Arms whose verdict rests on the decide/describe distinction: the mutation must break these.
REST_ON_DISTINCTION = ('N2', 'N4')


def main(root):
    if not SUBJECT.is_file():
        print('UNVERIFIED: subject missing:', SUBJECT)
        return 2
    if shutil.which('git') is None:
        print('UNVERIFIED: no git, so no fixture repository can be built')
        return 2

    bad = []
    for name, files, want, needle in ARMS:
        t = repo(files)
        if t is None:
            print('UNVERIFIED: git init/add failed while building', name.split()[0])
            return 2
        rc, out = run(SUBJECT, t)
        shutil.rmtree(t.parent, ignore_errors=True)
        ok = rc == want and needle in out
        print('ARM %s: rc %d expected %d, %r %s -> %s'
              % (name, rc, want, needle, 'found' if needle in out else 'MISSING',
                 'PASS' if ok else 'FAIL'))
        if not ok:
            bad.append(name.split()[0])

    # N9: no root at all must refuse, not scan the cwd.
    rc, out = run(SUBJECT, None)
    ok = rc == 2 and 'UNVERIFIED: no root given' in out
    print('ARM N9 no root given: rc %d expected 2 -> %s' % (rc, 'PASS' if ok else 'FAIL'))
    if not ok:
        bad.append('N9')

    # ---- the must-fail half: collapse the distinction, require the arms to go red ----
    mutant = Path(tempfile.mkdtemp()) / 'stream_tail_verdict.py'
    text = SUBJECT.read_text()
    anchor = """        for line in sorted(set(s.tails)):
            if line in s.deciding:"""
    if text.count(anchor) != 1:
        print('UNVERIFIED: cannot locate the classification site to mutate')
        return 2
    mutant.write_text(text.replace(anchor, """        for line in sorted(set(s.tails)):
            if True:"""))
    still_green = []
    for name, files, want, needle in ARMS:
        if name.split()[0] not in REST_ON_DISTINCTION:
            continue
        t = repo(files)
        if t is None:
            print('UNVERIFIED: git init/add failed while building the mutation of', name.split()[0])
            return 2
        rc, out = run(mutant, t)
        shutil.rmtree(t.parent, ignore_errors=True)
        held = rc == want and needle in out
        print('MUTATION every tail decides -> ARM %s: rc %d (wanted %d), %s'
              % (name.split()[0], rc, want, 'STILL GREEN' if held else 'red, as it must be'))
        if held:
            still_green.append(name.split()[0])
    shutil.rmtree(mutant.parent, ignore_errors=True)
    if still_green:
        print('ARMS FAIL: the mutation left', ' '.join(still_green),
              'green, so those arms do not test the distinction they claim to')
        bad.extend(still_green)

    print('ARMS', 'PASS' if not bad else 'FAIL ' + ' '.join(sorted(set(bad))),
          '(%d of %d)' % (len(ARMS) + 1 - len(set(bad)), len(ARMS) + 1))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
