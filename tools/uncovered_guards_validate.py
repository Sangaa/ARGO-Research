#!/usr/bin/env python3
"""Prove `uncovered_guards.py` still discriminates, on pairs built here.

Nothing in this repository is read as a subject. Each case writes a throwaway
tool and a throwaway validator with a known coverage shape, so a result means
exactly one thing.

    python3 -I tools/uncovered_guards_validate.py
"""
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import time

TOOL = pathlib.Path(__file__).resolve().parent / 'uncovered_guards.py'

# A tool with two guards. `big` is read by the fixture validator; `defensive`
# is not, so weakening it must change nothing the validator sees.
SUBJECT = '''"""A fixture tool with one covered guard and one uncovered guard."""
import sys


def judge(n):
    if n > 100:
        return 'BIG'
    if n < 0:
        return 'NEGATIVE'
    return 'ORDINARY'


def main(argv):
    print(judge(int(argv[1])))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
'''

# Exercises only the BIG branch, so `n < 0` is never reached.
#
# It imports by MODULE NAME with the directory on sys.path, not by file
# location. That is the shape the real validators use, and it is the shape that
# consults Python's bytecode cache -- which is how the same guard came back
# COVERED alone and UNCOVERED as the eleventh probe of twelve, before the cache
# clear and `-B` were added. A fixture that imports by file location cannot
# exhibit that, so it cannot cover the guards that fix it.
VALIDATOR_PARTIAL = '''import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import subject as m

bad = []
if m.judge(500) != 'BIG':
    bad.append('big')
if m.judge(7) != 'ORDINARY':
    bad.append('ordinary')
print('bad=%s' % bad)
raise SystemExit(1 if bad else 0)
'''

# Exercises both branches.
VALIDATOR_FULL = VALIDATOR_PARTIAL.replace(
    "if m.judge(7) != 'ORDINARY':\n    bad.append('ordinary')",
    "if m.judge(7) != 'ORDINARY':\n    bad.append('ordinary')\n"
    "if m.judge(-3) != 'NEGATIVE':\n    bad.append('negative')")

# A validator that is red before anything is mutated: coverage cannot be
# measured against it, and saying so is the only honest answer.
VALIDATOR_RED = VALIDATOR_PARTIAL.replace("bad = []", "bad = ['already broken']")

# A tool whose guards are inside its own self-check. Those are skipped, so a
# run over this pair must probe NOTHING and must not read as clean.
SUBJECT_SELFCHECK = '''"""A fixture whose only guards live in its self-check."""
import sys


def _self_check():
    bad = []
    got = 1 + 1
    if got != 2:
        bad.append('arithmetic')
    print('bad=%s' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(_self_check())
'''


# A subject whose candidate guards all come back NOT_TESTABLE, which is NOT the
# same shape as a subject with no candidates at all. The SUBJECT_SELFCHECK arm
# has ZERO candidates, so it reaches `really_probed == 0` through `tested == 0`
# and never exercises the NOT_TESTABLE accounting at all. HERMUZ showed the gap
# with a one-guard mutant that kept this validator at 18/18 while the tool read
# `NONE`, exit 0, over two guards it had refused (#501/7817255843). This subject
# imports a sibling by bare module name, which resolves when the file is run as
# a script and not when it is imported by location -- so every mutation is
# refused at the import check, and the run must say so rather than pass.
SUBJECT_SIBLING_IMPORT = '''"""A fixture whose every candidate guard is refused before the validator."""
import helper
import sys


def judge(n):
    if n < 0:
        return 'neg'
    if n > helper.LIMIT:
        return 'big'
    return 'ok'


if __name__ == '__main__':
    print(judge(int(sys.argv[1])))
'''

VALIDATOR_SIBLING_IMPORT = '''import pathlib
import subprocess
import sys

t = str(pathlib.Path(__file__).with_name('subject.py'))


def run(n):
    r = subprocess.run([sys.executable, '-B', t, str(n)],
                       capture_output=True, text=True)
    return r.stdout.strip()


bad = [k for k, want in ((-1, 'neg'), (101, 'big'), (5, 'ok')) if run(k) != want]
print('bad=%s' % bad)
raise SystemExit(1 if bad else 0)
'''


def build_over_bound(d, n_reached=12):
    """A subject with n_reached+1 guards whose UNREACHED one has the LOWEST line.

    The bound takes the highest line numbers first, so the guard at line 3 is
    the one no run reaches. Its removal is invisible to the fixture validator --
    which is exactly the shape that must not read as a clean NONE.
    """
    body = ['import sys', 'def judge(n):', "    if n == -999:",
            "        return 'never'"]
    for k in range(n_reached):
        body += ['    if n == %d:' % k, "        return 'v%d'" % k]
    body += ["    return 'other'", "if __name__ == '__main__':",
             '    print(judge(int(sys.argv[1])))']
    (d / 'subject.py').write_text('\n'.join(body) + '\n', encoding='utf-8')
    (d / 'subject_validate.py').write_text(
        'import pathlib\n'
        'import subprocess\n'
        'import sys\n'
        "t = str(pathlib.Path(__file__).with_name('subject.py'))\n"
        'def run(n):\n'
        "    return subprocess.run([sys.executable, '-B', t, str(n)],\n"
        '                          capture_output=True,\n'
        '                          text=True).stdout.strip()\n'
        'raise SystemExit(0 if (all(run(k) == chr(118) + str(k)\n'
        '                          for k in range(%d))\n'
        "                       and run(50) == 'other') else 1)\n" % n_reached,
        encoding='utf-8')
    return d


# ---------------------------------------------------------------------------
# Deterministic fault injection into the restore write.
#
# HERMUZ's review of #521 (7823900727) found that ONE catchable signal can land
# inside a restore and leave the tracked subject ZERO BYTES, with every arm
# above green. They also refuted this pair's own docstring claim that such a
# window could not be pinned here: it can, by injection, and this is it.
#
# The real `pathlib.Path.write_text` runs. Only `Path.open` is wrapped, so the
# real `io.open(mode='w')` performs the real O_TRUNC and the signal is
# delivered immediately before the first real write on the real handle. The
# subject's size is reported AT THAT MOMENT: 0 proves the truncate happened, so
# an injection that silently stopped reaching the gap cannot be read as a pass.
#
# Three points, because the repair needs three different things to be true:
#   mid     - between the truncate and the write      (was EMPTY)
#   pre     - before the restore write is entered     (was ALTERED: weakened)
#   premask - inside pthread_sigmask, before it blocks (was ALTERED: weakened,
#             and this is the one a mask ALONE cannot reach -- it needs the
#             pending registry and the handler flush)
# ---------------------------------------------------------------------------
INJECTION_PROBE = r'''
import importlib.util, os, pathlib, signal, sys, tempfile
tool, variant, signame, where = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
# Which MUTATION write to shoot at, for where == 'post': 1 = _usable's,
# 2 = probe_tool's. Each has its own `finally`, and each `finally` flips only
# its own cell, so one arm per site or a one-site mutant goes unseen.
NTH = int(sys.argv[5]) if len(sys.argv) > 5 else 1
# A point name may carry the suffix `_noreg`, which neutralises the pending
# registry at the instant of the shot so that only the mask can save the
# subject. That is the counterfactual an earlier round of this pair never ran:
# it removed the MASK and kept the registry, found the subject intact, and
# concluded no interleaving existed in which the mask alone saves it. HERMUZ
# ran the opposite one (#521/7827015558) and found two.
POINT = where.split('_')[0]
NOREG = where.endswith('_noreg')
mut_writes = []
SIG = getattr(signal, signame)
spec = importlib.util.spec_from_file_location('ug_under_test', tool)
ug = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ug)
work = pathlib.Path(tempfile.mkdtemp(prefix='ug-inject-'))
SUBJ = "def f(x):\n    if x < 0:\n        raise ValueError('neg')\n    return x\n"
subj = work / 'subject.py'
subj.write_text(SUBJ, encoding='utf-8')
(work / 'subject_validate.py').write_text(
    "import sys; sys.path.insert(0, %r)\nimport subject\nassert subject.f(1) == 1\n"
    % str(work), encoding='utf-8')
fired, size_at = [], []
def shoot(path):
    if NOREG:
        ug._PENDING.clear()   # the flush will find nothing; only the mask is left
    fired.append(1)
    size_at.append(os.path.getsize(path))
    os.kill(os.getpid(), 0 if variant == 'control' else SIG)
real_open, real_wt = pathlib.Path.open, pathlib.Path.write_text
class _Handle:
    def __init__(self, fh, path): self._fh, self._path = fh, path
    def write(self, data):
        if POINT == 'mid' and data == SUBJ and not fired:
            shoot(self._path)
        if data != SUBJ:
            # A MUTATION write. Let the real write RETURN first: the text is
            # then in this handle's buffer and nothing is on disk, which is the
            # gap `post` exists to sit in. size_at_inject must read 0.
            n = self._fh.write(data)
            mut_writes.append(1)
            if POINT == 'post' and len(mut_writes) == NTH and not fired:
                shoot(self._path)
            return n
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
    if POINT == 'pre' and data == SUBJ and self.name.startswith('subject.py') and not fired:
        shoot(self)
    return real_wt(self, data, *a, **k)
if POINT == 'premask':
    _real_mask = signal.pthread_sigmask
    def _mask_inject(how, mask=None):
        if how == signal.SIG_BLOCK and not fired:
            shoot(subj)
        return _real_mask(how, mask) if mask is not None else _real_mask(how)
    ug.signal.pthread_sigmask = _mask_inject
pathlib.Path.open = patched_open
pathlib.Path.write_text = patched_wt
ug.install_interrupt_restore()
exit_info = 'returned'
try:
    ug.probe_tool(subj, work / 'subject_validate.py', max_guards=1)
except SystemExit as e:
    exit_info = 'SystemExit(%s)' % e.code
finally:
    pathlib.Path.open, pathlib.Path.write_text = real_open, real_wt
    signal.signal(SIG, signal.SIG_DFL)
now = subj.read_bytes()
state = 'INTACT' if now == SUBJ.encode() else ('EMPTY' if not now else 'ALTERED(%d)' % len(now))
print('injected=%d size_at_inject=%s exit=%s subject=%s'
      % (len(fired), size_at[0] if size_at else 'n/a', exit_info, state))
'''

def build(subject_text, validator_text, stem='subject'):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / (stem + '.py')).write_text(subject_text, encoding='utf-8')
    (d / (stem + '_validate.py')).write_text(validator_text, encoding='utf-8')
    return d


def run(*args):
    r = subprocess.run([sys.executable, '-I', str(TOOL), *[str(a) for a in args]],
                       capture_output=True, text=True, timeout=1800)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    bad, ran = [], []

    def check(label, got, want):
        ok = got == want
        ran.append(label)
        print('  %s %-56s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append('%s: got %r wanted %r' % (label, got, want))

    print('a pair with one covered guard and one uncovered')
    d = build(SUBJECT, VALIDATOR_PARTIAL)
    rc, out = run(d / 'subject.py')
    check('exit', rc, 1)
    check('  says FOUND', 'UNCOVERED_GUARDS=FOUND' in out, True)
    check('  names the unreached guard', 'n < 0' in out, True)
    check('  does NOT name the reached one as uncovered',
          'UNCOVERED line' in out and out.count('UNCOVERED line') == 1, True)
    shutil.rmtree(d, ignore_errors=True)

    print('\na pair whose validator reaches both guards')
    d = build(SUBJECT, VALIDATOR_FULL)
    rc, out = run(d / 'subject.py')
    check('exit', rc, 0)
    check('  says NONE', 'UNCOVERED_GUARDS=NONE' in out, True)
    shutil.rmtree(d, ignore_errors=True)

    # The property the whole design rests on. A validator that was already red
    # makes every mutation look covered, which would report perfect coverage
    # over a broken fixture -- the exact shape this tool exists to find.
    print('\na validator that is red BEFORE any mutation')
    d = build(SUBJECT, VALIDATOR_RED)
    rc, out = run(d / 'subject.py')
    check('exit', rc, 2)
    check('  says UNVERIFIED rather than NONE', 'UNVERIFIED' in out, True)
    check('  and never claims coverage', 'UNCOVERED_GUARDS=NONE' not in out, True)
    shutil.rmtree(d, ignore_errors=True)

    print('\na tool whose only guards are in its own self-check')
    d = build(SUBJECT_SELFCHECK, VALIDATOR_FULL.replace(
        "if m.judge(500) != 'BIG':\n    bad.append('big')", "pass").replace(
        "if m.judge(7) != 'ORDINARY':\n    bad.append('ordinary')", "").replace(
        "if m.judge(-3) != 'NEGATIVE':\n    bad.append('negative')", ""))
    rc, out = run(d / 'subject.py')
    check('nothing probed -> exit 2, not 0', rc, 2)
    check('  says NOTHING WAS PROBED', 'NOTHING WAS PROBED' in out, True)
    check('  and does not say NONE', 'UNCOVERED_GUARDS=NONE' not in out, True)
    shutil.rmtree(d, ignore_errors=True)

    print('\nwhat it must refuse rather than guess')
    rc, out = run()
    check('no argument', rc, 2)
    check('  UNVERIFIED', 'UNVERIFIED' in out, True)
    d = pathlib.Path(tempfile.mkdtemp())
    (d / 'lonely.py').write_text('x = 1\n', encoding='utf-8')
    rc, out = run(d / 'lonely.py')
    check('a tool with no validator beside it', rc, 2)
    rc, out = run(d / 'nope.py')
    check('a path that does not exist', rc, 2)
    rc, out = run(d)
    check('a directory holding no pair', rc, 2)
    shutil.rmtree(d, ignore_errors=True)

    # Order independence. The defect that held this tool back for an afternoon
    # was bytecode caching: the same guard read COVERED alone and UNCOVERED as
    # the eleventh of twelve probes. A measurement whose answer depends on what
    # was measured before it is not a measurement.
    print('\nthe same answer alone and inside a sweep')
    d = build(SUBJECT, VALIDATOR_PARTIAL)
    rc_alone, out_alone = run(d / 'subject.py')
    rc_sweep, out_sweep = run(d)
    check('exit codes agree', rc_alone == rc_sweep, True)
    check('  and both name the same guard',
          ('n < 0' in out_alone) == ('n < 0' in out_sweep), True)
    shutil.rmtree(d, ignore_errors=True)

    # ---- added after HERMUZ's review of #501, one arm per finding ----

    # F1. A bound left in place is not a clean run. Before this arm, a pair with
    # 13 guards whose ONE unreached guard was genuinely uncovered reported
    # `NONE`, exit 0, and printed the bound as a note underneath it. The note is
    # not what a caller acts on.
    print('\na pair with a guard the bound never reaches')
    d = build_over_bound(pathlib.Path(tempfile.mkdtemp()))
    rc, out = run(d / 'subject.py')
    check('bound left in place -> exit 2, not 0', rc, 2)
    check('  says PARTIAL', 'UNCOVERED_GUARDS=PARTIAL' in out, True)
    check('  and never says NONE', 'UNCOVERED_GUARDS=NONE' not in out, True)
    check('  and says what was never probed', 'NEVER PROBED' in out, True)
    # The same pair with the bound lifted is a real answer, and it finds the
    # guard. Without this half, PARTIAL could be hard-coded and still pass.
    rc, out = run('--max-guards=13', d / 'subject.py')
    check('bound lifted -> the unreached guard is FOUND', rc, 1)
    check('  names it', 'n == -999' in out, True)
    shutil.rmtree(d, ignore_errors=True)

    # F2. Candidates that all come back NOT_TESTABLE is a different shape from
    # no candidates at all, and only the second was pinned. A one-line mutant of
    # the NOT_TESTABLE accounting kept every other arm green.
    print('\na pair whose every candidate guard is refused before the validator')
    d = build(SUBJECT_SIBLING_IMPORT, VALIDATOR_SIBLING_IMPORT)
    (d / 'helper.py').write_text('LIMIT = 100\n', encoding='utf-8')
    rc, out = run(d / 'subject.py')
    check('every candidate refused -> exit 2, not 0', rc, 2)
    check('  says UNVERIFIED', 'UNCOVERED_GUARDS=UNVERIFIED' in out, True)
    check('  says NOTHING WAS PROBED', 'NOTHING WAS PROBED' in out, True)
    check('  and does not say NONE', 'UNCOVERED_GUARDS=NONE' not in out, True)
    check('  and counts the refusals rather than hiding them',
          'not testable' in out and '0 not testable' not in out, True)
    shutil.rmtree(d, ignore_errors=True)

    # F4. The subject is a TRACKED file. A termination signal that skips every
    # `finally` leaves it weakened on disk, and the next run in that tree reads
    # the weakened file as the original. Measured on a fixture by HERMUZ and on
    # tools/independence.py by CLAUDE, 3 of 3 -- then once unplanned, when a
    # harness timeout killed a sweep and left tools/parallel_surface.py mutated.
    print('\nthe subject survives a termination signal mid-sweep')
    d = build_over_bound(pathlib.Path(tempfile.mkdtemp()))
    subject = d / 'subject.py'
    before = subject.read_bytes()
    left_mutated = 0
    for _ in range(3):
        subject.write_bytes(before)
        proc = subprocess.Popen([sys.executable, '-I', str(TOOL), str(subject)],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        time.sleep(0.8)
        if proc.poll() is None:
            proc.send_signal(signal.SIGTERM)
        try:
            proc.wait(timeout=60)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=60)
        if subject.read_bytes() != before:
            left_mutated += 1
    check('SIGTERM leaves the subject byte-identical (3 runs)', left_mutated, 0)
    subject.write_bytes(before)
    shutil.rmtree(d, ignore_errors=True)

    # N1/N2 (HERMUZ, #521/7819085980). The arm above sends ONE signal. Two
    # findings sat underneath it, both reproduced at f57b162b before the repair:
    #   N1  a SECOND signal arriving while the first unwinds can land inside the
    #       restore's truncate-then-write and leave the TRACKED subject ZERO
    #       BYTES -- 4 of 80 runs for HERMUZ, 1 of 40 for CLAUDE.
    #   N2  SIGINT and SIGHUP were pinned by NOTHING: narrowing the handler
    #       tuple to ('SIGTERM',) left every arm here green while the narrowed
    #       tool went on to leave the subject weakened on SIGHUP, 6 of 6.
    # The end-to-end race is probabilistic and a dozen runs would not catch a
    # 1-in-40 defect, so the load-bearing arm is the deterministic property the
    # repair installs: after the first signal, every signal this tool catches
    # must be SIG_IGN, so no later one can interrupt the restore. That single
    # assertion pins N1 (the deafening happens) and N2 (which signals are in the
    # tuple at all) at once -- drop either and this arm goes red.
    print('\nthe restore cannot be interrupted by a second signal')
    probe = ('import signal, sys, importlib.util\n'
             "spec = importlib.util.spec_from_file_location('t', %r)\n"
             'm = importlib.util.module_from_spec(spec)\n'
             'spec.loader.exec_module(m)\n'
             'm.install_interrupt_restore()\n'
             'h = signal.getsignal(signal.SIGTERM)\n'
             "assert callable(h), 'no handler installed at all'\n"
             'try:\n'
             '    h(signal.SIGTERM, None)\n'
             'except SystemExit:\n'
             '    pass\n'
             "print(' '.join('%%s=%%s' %% (n, signal.getsignal(getattr(signal, n)) is signal.SIG_IGN)\n"
             "                for n in ('SIGTERM', 'SIGINT', 'SIGHUP')))\n") % str(TOOL)
    r = subprocess.run([sys.executable, '-I', '-B', '-c', probe],
                       capture_output=True, text=True, timeout=120)
    out_sig = r.stdout.strip()
    check('the probe ran', r.returncode, 0)
    check('SIGTERM is deafened once the first signal unwinds',
          'SIGTERM=True' in out_sig, True)
    check('  and SIGINT too', 'SIGINT=True' in out_sig, True)
    check('  and SIGHUP too -- this is what pins the handler tuple',
          'SIGHUP=True' in out_sig, True)

    # The three injection points. Each asserts that the injection actually
    # fired and what the subject's size was when it did, so an injection that
    # stopped reaching its gap cannot be read as a clean result -- a verdict
    # needs something to have been read.
    print('\none signal inside the restore leaves the tracked subject intact')
    inj = pathlib.Path(tempfile.mkdtemp()) / 'inject.py'
    inj.parent.mkdir(parents=True, exist_ok=True)
    inj.write_text(INJECTION_PROBE, encoding='utf-8')

    def shoot(variant, signame, where, nth=1):
        r = subprocess.run([sys.executable, '-I', '-B', str(inj), str(TOOL),
                            variant, signame, where, str(nth)],
                           capture_output=True, text=True, timeout=300)
        return r.returncode, (r.stdout + r.stderr).strip()

    rc, out = shoot('control', 'SIGTERM', 'mid')
    check('control: signal 0 in the gap, nothing is harmed',
          'subject=INTACT' in out and 'injected=1' in out, True)
    check('  and the truncate really happened (size 0 at the injection)',
          'size_at_inject=0' in out, True)

    for signame in ('SIGTERM', 'SIGINT', 'SIGHUP'):
        rc, out = shoot('head', signame, 'mid')
        check('%s between truncate and write -> not zero-byte' % signame,
              'subject=INTACT' in out and 'injected=1' in out, True)
    for signame in ('SIGTERM', 'SIGINT', 'SIGHUP'):
        rc, out = shoot('head', signame, 'pre')
        check('%s before the restore write -> not left weakened' % signame,
              'subject=INTACT' in out and 'injected=1' in out, True)
    for signame in ('SIGTERM', 'SIGINT', 'SIGHUP'):
        rc, out = shoot('head', signame, 'premask')
        check('%s before the mask goes up -> the flush still restores' % signame,
              'subject=INTACT' in out and 'injected=1' in out, True)

    # Arms `maskonly` -- HERMUZ on #521 (7827015558), who refuted this pair's
    # own sentence that no such arm could exist. The three `mid`/`pre` arms
    # above cannot pin the mask, because at those points the mask and the
    # registry are REDUNDANT: either one alone keeps the subject intact, so no
    # single-site mutation shows a difference. An earlier round concluded from
    # that "no interleaving was found in which the mask alone saves the
    # subject" -- but it had only run the mutation that removes the MASK. The
    # missing counterfactual removes the REGISTRY and keeps the mask, and there
    # the mask alone does save it. These arms run it without any hook in the
    # tool: the injection empties `_PENDING` at the instant of the shot, so the
    # handler's flush finds nothing. Delete the mask and all six go red --
    # `mid` EMPTY, `pre` ALTERED -- with every cell still `injected=1`.
    for point, consequence in (('mid_noreg', 'zero-byte'),
                               ('pre_noreg', 'left weakened')):
        for signame in ('SIGTERM', 'SIGINT', 'SIGHUP'):
            rc, out = shoot('head', signame, point)
            check('%s at %s with the registry emptied -> the MASK alone saves it'
                  % (signame, point.split('_')[0]),
                  'subject=INTACT' in out and 'injected=1' in out, True)

    # Arm `post` -- HERMUZ on #521 (7825120409). The three arms above shoot at
    # the RESTORE write. This one shoots after a MUTATION write has returned,
    # while its text is still buffered: the handler restores through a new
    # handle and raises, the old handle then closes and flushes the mutation
    # over the restored original, and only the unconditional second write in
    # the `finally` repairs it. One arm per write site, because each `finally`
    # flips its own cell -- a mutant that makes only one of them conditional on
    # _PENDING leaves only that site red, and a single arm would miss the other.
    for site, nth in (("_usable's", 1), ("probe_tool's", 2)):
        for signame in ('SIGTERM', 'SIGINT', 'SIGHUP'):
            rc, out = shoot('head', signame, 'post', nth)
            check('%s after %s mutation write -> the 2nd restore repairs it'
                  % (signame, site),
                  'subject=INTACT' in out and 'injected=1' in out, True)
        rc, out = shoot('head', 'SIGTERM', 'post', nth)
        check('  and %s mutation was still unflushed at the injection' % site,
              'size_at_inject=0' in out, True)
    shutil.rmtree(inj.parent, ignore_errors=True)

    # The end-to-end consequence, kept as SUPPORTING evidence and deliberately
    # not as the discriminator: at this rate it is a floor, not a population.
    print('\n  (supporting, not load-bearing) two signals, second mid-unwind')
    d = build_over_bound(pathlib.Path(tempfile.mkdtemp()))
    subject = d / 'subject.py'
    before = subject.read_bytes()
    emptied = 0
    for i in range(6):
        subject.write_bytes(before)
        proc = subprocess.Popen([sys.executable, '-I', str(TOOL), str(subject)],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        time.sleep(0.8)
        if proc.poll() is None:
            proc.send_signal(signal.SIGTERM)
        time.sleep(0.001 * (i % 5))
        if proc.poll() is None:
            proc.send_signal(signal.SIGTERM)
        try:
            proc.wait(timeout=60)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=60)
        if len(subject.read_bytes()) == 0:
            emptied += 1
    check('  the subject is never left zero-byte (6 runs)', emptied, 0)
    subject.write_bytes(before)
    shutil.rmtree(d, ignore_errors=True)

    # Counted, not remembered. This said `total = 18` over 19 actual checks
    # until 2026-12-17: with one arm failing it would have printed 17/18 while
    # 18 arms passed. A validator that miscounts its own arms is this pair's own
    # defect class, and the repair is to stop writing the number down.
    total = len(ran)
    print('\ndiscriminating: %s  (%d/%d)' % (not bad, total - len(bad), total))
    print('COVERED SINCE 2026-12-18, where this block used to disclaim them:')
    print('  the signal mask inside _restore, and the membership of _CATCHABLE.')
    print('  This block said no arm measured either, which followed from running')
    print('  only the mutation that removes the MASK -- and at mid and pre the')
    print('  mask and the registry are redundant, so that mutation shows nothing')
    print('  there. HERMUZ (7827015558) ran the counterfactual that removes the')
    print('  REGISTRY instead. The six maskonly arms above now run it with no')
    print('  hook in the tool: mask deleted 52/61, _CATCHABLE narrowed to')
    print('  (SIGTERM,) 57/61 with exactly the SIGINT and SIGHUP cells red.')
    print('  the bytecode clear, the -B on the validator run, and the import')
    print('  check survive removal with every arm above still green. They are')
    print('  the repair for an order-dependence that cost an afternoon -- the')
    print('  same guard read COVERED alone and UNCOVERED as the eleventh probe')
    print('  of twelve. These fixtures are too small to build that state: a toy')
    print('  tool has three guards, not twelve, and each run is a fresh process.')
    print('  The only pair that exhibits it is tools/independence.py in this')
    print('  repository, which this validator deliberately does not read as a')
    print('  subject. So this tool reports of itself what it reports of others.')
    print('SCOPE: that the tool tells a reached guard from an unreached one on')
    print('  these fixtures, refuses an already-red validator and an empty')
    print('  probe set rather than calling either clean, and answers the same')
    print('  alone as in a sweep. NOT that an UNCOVERED guard is a defect --')
    print('  a guard can be defence in depth, which the tool says itself.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
