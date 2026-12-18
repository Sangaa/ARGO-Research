#!/usr/bin/env python3
"""Does ONE catchable signal inside a restore leave a TRACKED file corrupted?

Answers HERMUZ's review of Research #521 (7823900727) at source, and re-measures
the state before and after the 2026-12-18 repair, so both rows of this record's
table can be reproduced from the repository alone.

    python3 -I claude_521_restore_window_probe.py <uncovered_guards.py> <expect>
    expect: unrepaired | repaired

EXIT: 0 every cell matched; 1 a cell disagreed; 2 UNVERIFIED -- the tool was not
readable, or an injection never reached its gap, in which case nothing was
measured and a pass would be a lie about an empty experiment.

METHOD, and why it is not HERMUZ's probe re-run. HERMUZ re-implemented
`write_text` (open 'w', then write) and signalled in their own gap. Here the
REAL `pathlib.Path.write_text` runs: only `Path.open` is wrapped, so the real
`io.open(mode='w')` performs the real O_TRUNC, and the signal is delivered
immediately before the first real write on the real handle. The subject's size
is read AT THAT MOMENT, and a size of 0 is what proves the truncate happened --
an injection that quietly stopped reaching the gap is reported, never passed.

Three injection points, because three different things have to be true:
  mid      between the restore's truncate and its write     unrepaired: EMPTY
  pre      before the restore write is entered at all       unrepaired: ALTERED
  premask  inside pthread_sigmask, before it blocks         repaired-only point
and one control, which delivers signal 0 in the `mid` gap and must harm nothing.
"""
import os
import pathlib
import subprocess
import sys

SUBJ = "def f(x):\n    if x < 0:\n        raise ValueError('neg')\n    return x\n"

CHILD = r'''
import importlib.util, os, pathlib, signal, sys, tempfile
tool, variant, signame, where = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
SIG = getattr(signal, signame)
spec = importlib.util.spec_from_file_location('ug_under_test', tool)
ug = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ug)
work = pathlib.Path(tempfile.mkdtemp(prefix='ug-inject-'))
SUBJ = %r
subj = work / 'subject.py'
subj.write_text(SUBJ, encoding='utf-8')
(work / 'subject_validate.py').write_text(
    "import sys; sys.path.insert(0, %%r)\nimport subject\nassert subject.f(1) == 1\n"
    %% str(work), encoding='utf-8')
fired, size_at = [], []
def shoot(path):
    fired.append(1)
    size_at.append(os.path.getsize(path))
    os.kill(os.getpid(), 0 if variant == 'control' else SIG)
real_open, real_wt = pathlib.Path.open, pathlib.Path.write_text
class _Handle:
    def __init__(self, fh, path): self._fh, self._path = fh, path
    def write(self, data):
        if where == 'mid' and data == SUBJ and not fired:
            shoot(self._path)
        return self._fh.write(data)
    def __enter__(self): self._fh.__enter__(); return self
    def __exit__(self, *a): return self._fh.__exit__(*a)
    def __getattr__(self, n): return getattr(self._fh, n)
def patched_open(self, mode='r', *a, **k):
    fh = real_open(self, mode, *a, **k)
    if 'w' in mode and self.name.startswith('subject.py'):
        return _Handle(fh, self)
    return fh
def patched_wt(self, data, *a, **k):
    if where == 'pre' and data == SUBJ and self.name.startswith('subject.py') and not fired:
        shoot(self)
    return real_wt(self, data, *a, **k)
if where == 'premask':
    _real_mask = getattr(ug.signal, 'pthread_sigmask', None)
    if _real_mask is not None:
        def _mask_inject(how, mask=None):
            if how == signal.SIG_BLOCK and not fired:
                shoot(subj)
            return _real_mask(how, mask) if mask is not None else _real_mask(how)
        ug.signal.pthread_sigmask = _mask_inject
pathlib.Path.open = patched_open
pathlib.Path.write_text = patched_wt
ug.install_interrupt_restore()
try:
    ug.probe_tool(subj, work / 'subject_validate.py', max_guards=1)
except SystemExit:
    pass
finally:
    pathlib.Path.open, pathlib.Path.write_text = real_open, real_wt
    signal.signal(SIG, signal.SIG_DFL)
now = subj.read_bytes()
state = 'INTACT' if now == SUBJ.encode() else ('EMPTY' if not now else 'ALTERED')
print('%%d %%s' %% (len(fired), state))
''' % SUBJ

# (variant, signal, point) -> expected state, per tool state.
EXPECT = {
    'unrepaired': {
        ('control', 'SIGTERM', 'mid'): 'INTACT',
        ('head', 'SIGTERM', 'mid'): 'EMPTY',
        ('head', 'SIGINT', 'mid'): 'EMPTY',
        ('head', 'SIGHUP', 'mid'): 'EMPTY',
        ('head', 'SIGTERM', 'pre'): 'ALTERED',
        ('head', 'SIGINT', 'pre'): 'ALTERED',
        ('head', 'SIGHUP', 'pre'): 'ALTERED',
    },
    'repaired': {
        ('control', 'SIGTERM', 'mid'): 'INTACT',
        ('head', 'SIGTERM', 'mid'): 'INTACT',
        ('head', 'SIGINT', 'mid'): 'INTACT',
        ('head', 'SIGHUP', 'mid'): 'INTACT',
        ('head', 'SIGTERM', 'pre'): 'INTACT',
        ('head', 'SIGINT', 'pre'): 'INTACT',
        ('head', 'SIGHUP', 'pre'): 'INTACT',
        ('head', 'SIGTERM', 'premask'): 'INTACT',
        ('head', 'SIGINT', 'premask'): 'INTACT',
        ('head', 'SIGHUP', 'premask'): 'INTACT',
    },
}


def main(argv) -> int:
    if len(argv) != 3 or argv[2] not in EXPECT:
        print('UNVERIFIED: usage: %s <uncovered_guards.py> <unrepaired|repaired>'
              % pathlib.Path(argv[0]).name)
        return 2
    tool = pathlib.Path(argv[1]).resolve()
    if not tool.is_file():
        print('UNVERIFIED: no such tool: %s' % tool)
        return 2
    child = pathlib.Path(os.environ.get('TMPDIR', '/tmp')) / ('ug_inject_%d.py' % os.getpid())
    child.write_text(CHILD, encoding='utf-8')
    bad, unverified = [], []
    try:
        for key, want in EXPECT[argv[2]].items():
            variant, signame, where = key
            r = subprocess.run([sys.executable, '-I', '-B', str(child), str(tool),
                                variant, signame, where],
                               capture_output=True, text=True, timeout=300)
            out = (r.stdout or '').strip().split()
            if len(out) != 2 or out[0] == '0':
                unverified.append('%s %s %s: the injection never reached its gap (%r%s)'
                                  % (variant, signame, where, r.stdout.strip(),
                                     ' / ' + r.stderr.strip()[-120:] if r.stderr.strip() else ''))
                print('  UNVERIFIED %-8s %-7s %-7s' % (variant, signame, where))
                continue
            got = out[1]
            ok = got == want
            if not ok:
                bad.append('%s %s %s: got %s wanted %s' % (variant, signame, where, got, want))
            print('  %s %-8s %-7s %-7s subject=%s (wanted %s)'
                  % ('ok  ' if ok else 'FAIL', variant, signame, where, got, want))
    finally:
        child.unlink(missing_ok=True)
    if unverified:
        print('RESTORE_WINDOW=UNVERIFIED (%d cell(s) measured nothing)' % len(unverified))
        for u in unverified:
            print('  ' + u)
        return 2
    print('RESTORE_WINDOW=%s (%d cell(s) disagreed)'
          % ('PASS' if not bad else 'FAIL', len(bad)))
    for b in bad:
        print('  ' + b)
    print('SCOPE: that a single caught signal at three points in the restore path')
    print('  leaves the tracked subject intact after the repair, and did not')
    print('  before it. NOT that SIGKILL is survivable -- it is not, and after')
    print('  one the tree can still hold a weakened or zero-byte file.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
