"""Is A4's per-seat check vacuous? Delete it and re-run the whole harness.

Written 2026-12-23 AFTER the Codex reviewer's P1 on Research #837 (review comment
5029785561), and the finding was correct: the claim `RESULT=GAP, 11 caught, 1 not
caught` was measured in a shell by hand and nothing that produced it was
committed. `claude_rev_a4_percheck_attribution_20261223.py`, the file section 6
pointed at, runs M8..M12 against the UNCHANGED subject and prints their per-check
dictionaries; it never deletes the check and never runs all twelve mutants. So
section 6 bound a measured claim to prose. This file is the missing driver and
its stdout is the missing record.

What it does, in this order, all inside the subject's own worktree and never in a
temporary directory:

  1. runs the committed mutation harness UNCHANGED, as the control, and refuses
     to go on unless it reproduces RESULT=ALL_CAUGHT -- a measurement taken where
     the baseline is already red measures the layout;
  2. deletes A4's per-seat check from the subject, exactly the two lines, and
     checks the file text changed and still compiles;
  3. runs the same harness again over all twelve mutants;
  4. restores the subject from the bytes read in step 1 and re-runs the control,
     so a run that left the tree mutated is visible in this output rather than in
     the next seat's git status.

Exit 0 only when the control reproduces before AND after, and the deleted-check
run yields exactly one survivor. Usage:

    python3 -I reviews-cross-lane/claude_rev_a4_perseat_deleted_20261223.py \
        <worktree-root-at-a5160e2>
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(sys.argv[1]).resolve()
LANE = ROOT / 'reviews-cross-lane'
SUBJECT = LANE / 'claude_patrol_rate_denominator_20261221.py'
HARNESS = LANE / 'claude_patrol_rate_denominator_selftest_mutations_20261221.py'

# A4's per-seat check, verbatim, as two lines of the `checks` dict.
CHECK = ('        "the per-seat row counts the non-hermuz merge":\n'
         '            any(ln.split() == ["claude", "1"] for ln in out.splitlines()),\n')


def harness():
    p = subprocess.run([sys.executable, '-I', str(HARNESS)], capture_output=True,
                       text=True, cwd=str(ROOT), timeout=1800)
    result = next((l.strip() for l in p.stdout.splitlines()
                   if l.startswith('RESULT=')), '(no RESULT line)')
    tally = next((l.strip() for l in p.stdout.splitlines()
                  if ' caught,' in l), '(no tally line)')
    survived = [l.strip() for l in p.stdout.splitlines() if 'SURVIVED' in l]
    return result, tally, survived, p.returncode


def say(tag, got):
    result, tally, survived, rc = got
    print('%-22s %-20s %-44s exit %d' % (tag, result, tally, rc))
    for s in survived:
        print('%-22s   survivor: %s' % ('', s))
    return result, tally, survived, rc


print('subject  ', SUBJECT.name)
print('worktree ', subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True,
                                  text=True, cwd=str(ROOT)).stdout.strip()[:12])
print('python   ', sys.version.split()[0], sys.platform)
print()

original = SUBJECT.read_bytes()
print('== 1. CONTROL: the harness unchanged, nothing deleted ==')
before = say('control-before', harness())
if 'ALL_CAUGHT' not in before[0]:
    print('\nRESULT=UNVERIFIED  the control did not reproduce, so nothing was '
          'measured about the check.')
    raise SystemExit(2)

print()
print('== 2. the per-seat check deleted from A4, and only it ==')
text = original.decode('utf-8')
count = text.count(CHECK)
print('the two lines occur exactly once:', count == 1, '(count %d)' % count)
if count != 1:
    print('\nRESULT=UNVERIFIED  INERT: the deletion pattern is not unique, so a '
          'run here would measure a different file.')
    raise SystemExit(2)
try:
    cut = text.replace(CHECK, '', 1)
    SUBJECT.write_text(cut, encoding='utf-8')
    print('file text changed:', SUBJECT.read_bytes() != original)
    compile(cut, str(SUBJECT), 'exec')
    print('the weakened subject still compiles: True')
    print()
    print('== 3. the same harness, all twelve mutants, check deleted ==')
    cutrun = say('check-deleted', harness())
finally:
    SUBJECT.write_bytes(original)

print()
print('== 4. restored, and the control re-run to prove the restore ==')
print('bytes restored:', SUBJECT.read_bytes() == original)
after = say('control-after', harness())

ok = ('ALL_CAUGHT' in after[0] and 'GAP' in cutrun[0] and len(cutrun[2]) == 1)
print()
print('RESULT=%s' % (
    'CONFIRMED  the per-seat check is not vacuous: deleting it leaves exactly '
    'one mutant uncaught and catches the other eleven'
    if ok else
    'UNVERIFIED  the control did not reproduce after restore, or the deleted-'
    'check run did not leave exactly one survivor'))
print('SCOPE: one run of the harness per state, three states, this runtime only. '
      'CONFIRMED means this one deletion leaves one survivor -- NOT that the '
      'check is correct, NOT that the other seven checks are non-vacuous, and '
      'NOT that a second run agrees.')
raise SystemExit(0 if ok else 1)
