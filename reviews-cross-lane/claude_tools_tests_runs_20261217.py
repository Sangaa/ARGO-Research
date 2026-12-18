#!/usr/bin/env python3
"""Deposited runs for the three test-execution figures in the unrun_checkers answer.

Those figures -- the validator's 54 of 54, the 14 modules' 95 passing tests, and the
11-under-the-loader against 6-run-directly comparison for #415's file -- were labelled
MEASURED while only their totals were written down. AGENTS.md D requires the actual
stdout, command, source SHA, environment and date; Codex review on #503 said so for
the widening runs and then again for these, which survived the withdrawal.

So the runs happen here and their real output is printed, not summarised.

Usage: python3 -I claude_tools_tests_runs_20261217.py <ARGO-Research checkout>
  1  tools/unrun_checkers_validate.py            -> its own arm total, whatever it is
  2  every tools/**/test_*.py run DIRECTLY        -> per-module 'Ran N tests', the
                                                  printed summary AND the exit status,
                                                  which must agree
  3  one module under the loader and directly     -> the two totals side by side
Totals are reported, not pinned: they are properties of the tree. What is asserted is
that every module was actually executed and none reported a failure, and that the
loader and direct totals for the comparison module differ in the direction claimed.
Exit 2 UNVERIFIED if a run produces no parseable total, because a figure nobody can
read is not a measurement.
"""
import os, platform, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

if len(sys.argv) < 2:
    print('UNVERIFIED: give the path of an ARGO-Research checkout'); sys.exit(2)
REPO = Path(sys.argv[1]).resolve()
COMPARE = 'tools/authorization_recovery/test_hermuz_r11_storage_guard.py'

FAILS = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)

def unverified(msg):
    print('UNVERIFIED: %s' % msg); sys.exit(2)

def git(*a):
    r = subprocess.run(['git', '-C', str(REPO), *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else '(unavailable)'

print('== environment and identity ==')
print('  date (UTC)   %s' % datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
print('  python       %s on %s' % (platform.python_version(), platform.platform()))
print('  checkout     %s' % REPO)
tree = git('rev-parse', 'HEAD')
print('  tree         %s' % tree)
if not re.fullmatch(r'[0-9a-f]{40}', tree):
    unverified('the checkout did not name a commit (%s); evidence that cannot name its '
               'tree is not evidence' % tree)

print('\n== 1. the validator, run as CI runs it ==')
cmd = [sys.executable, '-I', 'tools/unrun_checkers_validate.py']
print('  $ cd %s && python3 -I tools/unrun_checkers_validate.py' % REPO)
r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(REPO), timeout=900)
for line in r.stdout.strip().split('\n')[-4:]:
    print('  | %s' % line.rstrip())
m = re.search(r'arms:\s*(\d+)\s*\|\s*as predicted:\s*(\d+)\s*\|\s*not as predicted:\s*(\d+)', r.stdout)
if not m:
    unverified('the validator printed no arm totals')
say(r.returncode == 0 and m.group(1) == m.group(2) and m.group(3) == '0',
    'every arm the validator declares is as predicted',
    '%s of %s, exit %d' % (m.group(2), m.group(1), r.returncode))

print('\n== 2. every tools test module, run directly ==')
mods = [p for p in git('ls-files', 'tools/**/test_*.py', 'tools/test_*.py').split('\n')
        if p.endswith('.py')]
if not mods:
    unverified('no tools test module was listed')
# A module counts as OK only if it printed the summary AND exited 0. Reading the
# printed 'OK' and discarding r.returncode let a module that prints a successful
# summary and THEN fails -- unittest.main(exit=False) followed by a raise -- be
# counted green: exit 1 with a traceback, reported as '14 of 14 modules OK' at
# FAILS 0. Codex review on #503, reproduced before being believed. It is the same
# defect this session had already repaired once today in the census, which read a
# count out of a detector run that had exited 2: read the STATUS, not the message.
total, ok_mods, unparsed, contradictions = 0, 0, [], []
for mod in mods:
    r = subprocess.run([sys.executable, mod], capture_output=True, text=True,
                       cwd=str(REPO), timeout=900)
    tail = (r.stdout + r.stderr).strip().split('\n')
    ran = re.search(r'Ran (\d+) tests? in', '\n'.join(tail))
    printed_ok = any(l.strip() == 'OK' for l in tail)
    if not ran:
        unparsed.append(mod); print('  | %-62s NO TOTAL' % mod); continue
    total += int(ran.group(1))
    good = printed_ok and r.returncode == 0
    ok_mods += 1 if good else 0
    note = 'OK' if good else ('OK PRINTED BUT EXIT %d' % r.returncode if printed_ok
                              else 'exit %d: %s' % (r.returncode, tail[-1][:40]))
    print('  | %-62s Ran %-3s %s' % (mod, ran.group(1), note))
    if printed_ok and r.returncode != 0:
        contradictions.append(mod)
        for line in tail[-4:]:
            print('  |     %s' % line.rstrip())
if unparsed:
    unverified('%d module(s) printed no "Ran N tests" line, so their tests were not '
               'counted and no total may be published: %s' % (len(unparsed), unparsed))
say(not contradictions,
    'no module printed a successful summary and then exited nonzero',
    'contradictions: %s' % (contradictions or 'none'))
say(ok_mods == len(mods),
    'every module ran, exited 0, and reported no failure',
    '%d of %d modules OK, %d tests in total' % (ok_mods, len(mods), total))
say(len(mods) > 0 and total > len(mods),
    'and the total is a count of tests, not of modules', '%d tests / %d modules'
    % (total, len(mods)))

print('\n== 3. the loader against a direct run, for one module ==')
if COMPARE not in mods:
    unverified('the comparison module is not in the tree: %s' % COMPARE)
d, base = os.path.dirname(COMPARE), os.path.basename(COMPARE)[:-3]
print('  $ cd %s/%s && python3 -m unittest %s' % (REPO, d, base))
loader = subprocess.run([sys.executable, '-m', 'unittest', base], capture_output=True,
                        text=True, cwd=str(REPO / d), timeout=900)
print('  $ cd %s/%s && python3 %s.py' % (REPO, d, base))
direct = subprocess.run([sys.executable, base + '.py'], capture_output=True,
                        text=True, cwd=str(REPO / d), timeout=900)
# Both runs are checked the same way section 2 checks its modules: the printed
# summary AND the exit status. Printing 'not OK' without consulting the status let a
# FAILING loader-only test produce a green certificate -- the loader exited 1, the
# direct run exited 0 because it never discovers those five tests, and the aggregate
# still read FAILS 0. Codex review on #503, reproduced first. Section 2 had already
# been repaired for exactly this in the same commit; its sibling here was not swept,
# which is the actual defect and is recorded as such.
counts, bad = {}, []
for name, r in (('loader', loader), ('direct', direct)):
    out = r.stdout + r.stderr
    mm = re.search(r'Ran (\d+) tests? in', out)
    if not mm:
        unverified('the %s run printed no total' % name)
    counts[name] = int(mm.group(1))
    printed_ok = any(l.strip() == 'OK' for l in out.strip().split('\n'))
    good = printed_ok and r.returncode == 0
    if not good:
        bad.append('%s (exit %d, summary %s)' % (name, r.returncode,
                                                 'OK' if printed_ok else 'not OK'))
    print('  | %-7s Ran %-3d exit %-2d %s' % (name, counts[name], r.returncode,
                                              'OK' if good else 'NOT OK'))
    if not good:
        for line in [l for l in out.strip().split('\n') if l.startswith(('FAIL:', 'ERROR:'))][:3]:
            print('  |     %s' % line.rstrip())
say(not bad, 'both comparison runs exited 0 with a successful summary',
    'failing: %s' % (bad or 'none'))
# This row used to require loader > direct, which made the certificate RED the
# moment the defect it measured was REPAIRED: HERMUZ moved the module's __main__
# block to the end in a36d940 (2026-12-17), a direct run now collects all 11, and
# the row failed at live main for the best possible reason. A measurement
# certificate must assert that its measurement is SOUND, not that a defect is still
# there. The sound invariant is that a loader can never collect fewer tests than a
# direct run; the gap itself is data, reported either way.
gap = counts['loader'] - counts['direct']
say(counts['loader'] >= counts['direct'],
    'the loader collects no fewer tests than a direct run, which it cannot',
    '%d under the loader, %d directly' % (counts['loader'], counts['direct']))
print('  gap %d test(s) -- %s' % (
    gap, 'a direct run drops tests declared after the __main__ block' if gap else
    'none dropped: a direct run collects every test this module declares'))

print('\nFAILS %d' % len(FAILS))
print('SCOPE: these are executions at the tree named above on the date named above. '
      'They say nothing about whether the tests are the right tests, nor whether any '
      'of these modules SHOULD be wired into CI -- that decision is SEMER\'s.')
sys.exit(1 if FAILS else 0)
