#!/usr/bin/env python3
"""The mutation harness behind the self-test table in
CLAUDE_CORRECTION_PATROL_RATE_DENOMINATOR_2026-12-21.md section 4.

Committed after Codex P1 on #788 (review comment 5005196059), reproduced before
it was accepted: the six-mutant table was published as MEASURED while only the
unmutated self-test and the live census were committed beside it. `AGENTS.md`
section 3 D requires the actual command, stdout, source SHA, environment and
date alongside a measured claim, and HERMUZ's own five-mutant harness does not
stand in for this one -- its replacement strings no longer match the refactored
scans, and it has no M6 or M7. So this file is the command and
`..._selftest_mutations_20261221.log` is its stdout.

Each mutant weakens ONE guard of the subject's self-test and asks whether the
self-test notices. The discipline, every rule from a measured error of this seat:

  * the mutant is written BESIDE the subject, in the subject's own directory,
    never in a temporary directory -- that error recurred on 2026-12-21;
  * the UNMUTATED baseline runs first, in the same layout, and nothing is scored
    unless it reproduces `SELFTEST=ALL_PASS`;
  * every mutation is confirmed to have changed the file text, and a pattern that
    does not occur exactly once is INERT, not a gap;
  * a condition is WEAKENED (` and False`, or a bound removed), never replaced by
    `if False:`, which would measure a broken file rather than a guard;
  * a guard is disabled in its BODY with its name kept, so the module still
    imports; a mutant that will not parse is INERT and a run that prints no
    `SELFTEST=` line counts as NOT CAUGHT, never as caught;
  * only `selftest()` is executed, never `main()`, so no arm touches the network.

    python3 -I reviews-cross-lane/claude_patrol_rate_denominator_selftest_mutations_20261221.py

Exit 0 when every mutant is caught, 1 when any survived or was inert, 2 when the
baseline did not reproduce and nothing was scored.
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE / 'claude_patrol_rate_denominator_20261221.py'
MUTANT = HERE / '_mutant_claude_patrol_rate_denominator.py'

RUNNER = '''import importlib.util, sys
spec = importlib.util.spec_from_file_location("subj", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
sys.exit(0 if m.selftest() else 1)
'''

MUTANTS = [
    ('M1 [main]      lower created_at bound, CLAUDE marker scan',
     'if in_window(c) and "TASK_ID=CLAUDE-" in c["body"]:',
     'if c["created_at"] < W1 and "TASK_ID=CLAUDE-" in c["body"]:'),
    ('M2 [main]      lower created_at bound, HERMUZ #931 scan',
     'if in_window(c)]',
     'if c["created_at"] < W1]'),
    ('M3 [gh]        refuse a comment path with no since=',
     'raise ValueError("BOUNDED_RETRIEVAL: a comment path needs since=")',
     'pass  # guard body disabled, name kept'),
    ('M4 [classify]  scheduled-round classification',
     'if SCHEDULED.search(body):',
     'if SCHEDULED.search(body) and False:'),
    ('M5 [main]      print the class, not the body',
     "{classify(c['body'])}\")",
     "{c['body'][:60]}\")"),
    ('M6 [in_window] the shared predicate itself',
     'return W0 <= c["created_at"] < W1',
     'return c["created_at"] < W1'),
    # Codex P2 on #788 (5005196051): deleting the whole marker loop left A4
    # all-true, because its non-vacuity check matched the `by_class` summary.
    ('M7 [main]      the marker record loop, deleted whole',
     '    for c in pts:\n'
     '        print(f"      {c[\'created_at\']}  id={c[\'id\']}  {classify(c[\'body\'])}")\n',
     ''),
]


def run(path, runner):
    p = subprocess.run([sys.executable, '-I', str(runner), str(path)],
                       capture_output=True, text=True, timeout=180, cwd=str(HERE))
    return p.returncode, p.stdout, p.stderr


def main():
    if not SUBJECT.exists():
        print('UNVERIFIED: the subject %s is absent, so nothing was measured.' % SUBJECT)
        return 2
    src = SUBJECT.read_text(encoding='utf-8')
    runner = HERE / '_mutation_runner.py'
    runner.write_text(RUNNER, encoding='utf-8')
    try:
        print('== ENVIRONMENT')
        print('python  ', sys.version.split()[0], sys.platform)
        print('subject ', SUBJECT.name, len(src), 'bytes')
        print('utc now ', subprocess.run(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'],
                                         capture_output=True, text=True).stdout.strip())
        print()
        print('== BASELINE: the unmutated subject, in its own directory, selftest only')
        rc, out, err = run(SUBJECT, runner)
        base_ok = 'SELFTEST=ALL_PASS' in out
        print('  ', [l.strip() for l in out.splitlines() if 'SELFTEST=' in l],
              'exit', rc)
        if not base_ok:
            print('   stderr tail:', err.strip().splitlines()[-2:])
            print()
            print('RESULT=UNVERIFIED')
            print('  the baseline did not reproduce in this layout, so no mutant '
                  'was scored. A mutant measured where the baseline is already '
                  'red measures the layout.')
            return 2
        print()
        print('== MUTANTS: one guard weakened at a time')
        caught = survived = inert = 0
        for name, old, new in MUTANTS:
            n = src.count(old)
            if n != 1:
                print('   %-56s -> INERT (the pattern occurs %d times)' % (name, n))
                inert += 1
                continue
            text = src.replace(old, new, 1)
            if text == src:
                print('   %-56s -> INERT (the file text did not change)' % name)
                inert += 1
                continue
            MUTANT.write_text(text, encoding='utf-8')
            try:
                compile(text, str(MUTANT), 'exec')
            except SyntaxError as exc:
                print('   %-56s -> INERT (the mutant will not parse: %s)'
                      % (name, exc.msg))
                inert += 1
                continue
            rc, out, err = run(MUTANT, runner)
            if 'SELFTEST=' not in out:
                print('   %-56s -> NOT CAUGHT (no SELFTEST line, exit %d: %s)'
                      % (name, rc, (err.strip().splitlines() or [''])[-1][:70]))
                survived += 1
            elif 'SELFTEST=ALL_PASS' in out:
                print('   %-56s -> SURVIVED' % name)
                survived += 1
            else:
                arms = [l.strip().split(':')[0] for l in out.splitlines()
                        if 'FAIL' in l and l.strip().startswith('A')]
                print('   %-56s -> CAUGHT by %s' % (name, arms or ['(unnamed arm)']))
                caught += 1
        print()
        print('RESULT=%s' % ('ALL_CAUGHT' if survived == 0 and inert == 0
                             else 'GAP'))
        print('  %d caught, %d not caught, %d inert, of %d'
              % (caught, survived, inert, len(MUTANTS)))
        print('SCOPE: one run per mutant, this runtime only, selftest() alone. '
              'ALL_CAUGHT means these seven weakenings were noticed -- NOT that '
              'the subject has no other unguarded behaviour, and not that a '
              'second run agrees.')
        return 0 if survived == 0 and inert == 0 else 1
    finally:
        MUTANT.unlink(missing_ok=True)
        runner.unlink(missing_ok=True)


if __name__ == '__main__':
    sys.exit(main())
