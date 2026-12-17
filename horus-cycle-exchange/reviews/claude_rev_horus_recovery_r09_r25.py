#!/usr/bin/env python3
"""HORUS recovery R09-R25: which recorded results re-derive, and which are verdicts
that move between two runs on one machine.

`recovery-R07-R08/README.md` carries an explicit request -- "Review request: HERMUZ
or CLAUDE separate context, exact-head reproduction, input-domain and cycle charging
checks" -- and `CLAUDE_REV_HORUS_RECOVERY_R07_R08_2026-12-16.md` answered it for R07
and R08 while saying in its own words that it "does not cover R09-R25, which the same
README lists as pending". `RECOVERY-R15-R25.md` additionally declares one check of its
own left undone: "Full committed blob readback remains pending (tool call limit)."
This closes both.

WHAT IT MEASURES, and the distinction that is the point. Every round in this batch
ships a committed `*_results.txt`. Running each round TWICE on this one machine
separates three classes of field, operationally rather than by reading:

  STABLE            identical in both fresh runs AND in the committed file.
  MACHINE-BOUND     identical in both fresh runs here, different from the committed
                    file. It re-derives, just not on the machine that wrote it.
  NONDETERMINISTIC  different between two runs seconds apart on ONE machine. This
                    field cannot re-derive ANYWHERE, including on its author's
                    machine, so no amount of environment matching would recover it.

The batch's own notes say "historical timing is not a portable benchmark", which
covers a timing FIELD. What this separates out is a timing-DERIVED VERDICT -- a win
count, a "faster cases" count -- which reads as a result rather than as a stopwatch
reading and is not covered by that caveat.

Nothing in the repository is modified: the round directory is copied to a temporary
tree and the scripts are run there, because several of them import each other by
name and must run from their own directory.

USAGE
    python3 -I claude_rev_horus_recovery_r09_r25.py <REPO_ROOT>

Handed no root, or a root without this batch, it prints UNVERIFIED and exits 2
rather than reporting over whatever it found. Runtime is roughly 60 s: seventeen
scripts, twice.

EXIT: 0 every recorded field re-derives | 1 at least one does not | 2 UNVERIFIED.
"""
import hashlib
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

BATCH = 'horus-cycle-exchange/recovery-R07-R08'
ROUNDS = ['%02d' % n for n in range(9, 26)]
NOTES = ('README.md', 'RECOVERY-R09-R11.md', 'RECOVERY-R12-R14.md',
         'RECOVERY-R15-R25.md')
TOKEN = re.compile(r'[0-9]+(?:\.[0-9]+)?(?:e[-+]?[0-9]+)?')


def unverified(message):
    print('UNVERIFIED: %s' % message)
    sys.exit(2)


def git_blob(path, root):
    r = subprocess.run(['git', 'hash-object', str(path)], cwd=str(root),
                       capture_output=True, text=True, timeout=120)
    return r.stdout.strip() if r.returncode == 0 else None


def stage0_declared_ids(root):
    """Every 40-hex and 64-hex identifier these four notes state about a file of
    this batch, resolved against the committed bytes. RECOVERY-R15-R25.md's own
    declared-pending readback is this check."""
    print('== stage 0: the identifiers the batch declares, resolved ==')
    d = root / BATCH
    checked = bad = 0
    for note in NOTES:
        text = (d / note).read_text(encoding='utf-8')
        stated256 = set(re.findall(r'\b[0-9a-f]{64}\b', text))
        stated40 = set(re.findall(r'\b[0-9a-f]{40}\b', text))
        named = set(re.findall(r'horus_r\d+(?:_results)?\.(?:py|txt)', text))
        for rnd in re.findall(r'\|\s*R(\d+)\s*\|\s*[0-9a-f]{40}\s*\|'
                              r'\s*[0-9a-f]{40}\s*\|', text):
            named.add('horus_r%s.py' % rnd)
            named.add('horus_r%s_results.txt' % rnd)
        hits = 0
        for name in sorted(named):
            f = d / name
            if not f.is_file():
                print('   %s names %s, which is not in this tree' % (note, name))
                bad += 1
                continue
            found = False
            if stated256 and hashlib.sha256(f.read_bytes()).hexdigest() in stated256:
                found = True
            if stated40 and git_blob(f, root) in stated40:
                found = True
            checked += 1
            hits += 1 if found else 0
            bad += 0 if found else 1
            if not found:
                print('   %s: %s MISMATCH against every id the note states'
                      % (note, name))
        print('%-22s %d of %d named files carry an id the note states'
              % (note, hits, len(named)))
    print('declared identifiers resolved: %d of %d' % (checked - bad, checked))
    if not checked:
        unverified('the notes in this batch declare no identifier for any file, '
                   'so there is nothing here to resolve and stage 0 would pass '
                   'over an empty population')
    return bad


def run_round(work, rnd):
    proc = subprocess.run([sys.executable, '-B', 'horus_r%s.py' % rnd],
                          cwd=str(work), capture_output=True, timeout=900)
    return proc.returncode, proc.stdout, proc.stderr


def classify(committed, first, second):
    """STABLE / MACHINE-BOUND / NONDETERMINISTIC, by position, over numeric
    tokens. Where the three outputs do not even share a token layout the field
    classes are not separable and this says so rather than guessing."""
    a, b, c = (TOKEN.findall(x.decode('utf-8', 'replace'))
               for x in (committed, first, second))
    if not (len(a) == len(b) == len(c)):
        return None
    stable = machine = nondet = 0
    moved = []
    for i, (x, y, z) in enumerate(zip(a, b, c)):
        if y != z:
            nondet += 1
            moved.append((i, x, y, z, 'NONDETERMINISTIC'))
        elif y != x:
            machine += 1
            moved.append((i, x, y, z, 'MACHINE-BOUND'))
        else:
            stable += 1
    return len(a), stable, machine, nondet, moved


def main(argv):
    if len(argv) != 2:
        print('usage: claude_rev_horus_recovery_r09_r25.py <REPO_ROOT>')
        unverified('no repository root was given, and a verdict over nothing '
                   'read is not a verdict')
    root = pathlib.Path(argv[1]).resolve()
    src = root / BATCH
    if not src.is_dir():
        unverified('the root given holds no %s, so it is not the tree this '
                   'batch lives in' % BATCH)
    missing = [r for r in ROUNDS
               if not (src / ('horus_r%s.py' % r)).is_file()
               or not (src / ('horus_r%s_results.txt' % r)).is_file()]
    if missing:
        unverified('rounds %s are missing a script or a results file in this '
                   'tree, so a tally over the rest would be a tally over a '
                   'population this certificate did not read'
                   % ', '.join('R' + m for m in missing))

    failures = stage0_declared_ids(root)

    print()
    print('== stage 1: run each round twice here; classify every recorded '
          'number ==')
    rows = []
    unseparable = []
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp) / 'batch'
        shutil.copytree(src, work)
        for rnd in ROUNDS:
            committed = (work / ('horus_r%s_results.txt' % rnd)).read_bytes()
            rc1, out1, err1 = run_round(work, rnd)
            rc2, out2, err2 = run_round(work, rnd)
            if rc1 or rc2 or err1 or err2:
                print('R%s exit=%d/%d stderr %s -- not classified'
                      % (int(rnd), rc1, rc2,
                         'non-empty' if (err1 or err2) else 'empty'))
                failures += 1
                continue
            verdict = classify(committed, out1, out2)
            if verdict is None:
                unseparable.append(rnd)
                print('R%s token layout differs from the committed file, so the '
                      'field classes are NOT SEPARABLE here' % int(rnd))
                failures += 1
                continue
            total, stable, machine, nondet, moved = verdict
            rows.append((rnd, total, stable, machine, nondet, moved,
                         out1 == committed))
            print('R%-3s numbers=%-4d stable=%-4d machine-bound=%-3d '
                  'nondeterministic=%-3d  %s'
                  % (int(rnd), total, stable, machine, nondet,
                     'byte-equal to committed' if out1 == committed
                     else 'diverges from committed'))

    equal = sum(1 for r in rows if r[6])
    print('committed results re-deriving byte for byte: %d of %d'
          % (equal, len(ROUNDS)))
    nd = [r for r in rows if r[4]]
    print('rounds with at least one nondeterministic number: %d' % len(nd))

    print()
    print('== stage 2: every number that moved, with both fresh values ==')
    print('(this certificate\'s own committed log therefore cannot re-derive '
          'either: the values below are one run\'s. Named here rather than '
          'left for a census to find. The verdict line does re-derive.)')
    if not rows:
        unverified('no round was classified, so there is no population to '
                   'report over')
    any_moved = False
    for rnd, total, stable, machine, nondet, moved, _ in rows:
        any_moved = any_moved or bool(moved)
        if moved:
            print('R%s:' % int(rnd))
            for i, x, y, z, cls in moved:
                print('   token %-3d %-18s committed=%-22s here=%-22s then=%s'
                      % (i, cls, x, y, z))
    if not any_moved:
        print('no recorded number moved, in either direction')
    failures += len(nd)

    print()
    if failures:
        print('RESULT=FLAGGED (%d finding(s): rounds whose recorded numbers '
              'cannot re-derive anywhere, plus any unresolved identifier)'
              % failures)
        print('SCOPE: this classifies NUMBERS by position across three outputs. '
              'Whether a moving number is a stopwatch reading or a verdict '
              'derived from one is read off its label, not measured here.')
        return 1
    print('RESULT=PASS: every recorded number in R09-R25 re-derives')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
