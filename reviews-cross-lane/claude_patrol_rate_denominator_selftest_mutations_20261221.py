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
  * only `selftest()` is executed, never `main()` -- and that alone was NOT
    enough to keep the harness offline. Codex P1 on #790 (5005671637),
    reproduced before it was accepted: M3 disables the bounded-retrieval guard's
    body, and A2 then calls the REAL `gh()`, which ran
    `gh api repos/Sangaa/ARGO-KOP/issues/931/comments?per_page=100 --paginate`
    against a private channel with no `since` -- the exact unbounded retrieval
    `AGENTS.md` section 1 forbids, issued BY the arm that exists to forbid it,
    and reproduction made to depend on credentials. Every mutant now runs with a
    PATH shim whose `gh` is a stub that prints `[]`, so the transport is stubbed
    BEFORE the guard is disabled. Verified rather than assumed: the harness as
    merged in #790, run under a shim that LOGS what it is called with, recorded
    `api repos/Sangaa/ARGO-KOP/issues/931/comments?per_page=100 --paginate`.
    What remains are local, non-network invocations of `gh --version` and
    `date`, from A4's run of `main()`;
  * each mutant gets its OWN file name, and every run uses `-B`. Codex P2 on
    #790 (5005671656): all mutants shared one path, so two of the same byte
    length written inside the same timestamp second let the import loader reuse
    the first one's cached bytecode -- the harness would report seven measured
    mutants while never executing one of their sources. `compile()` above checks
    syntax and does not invalidate that cache. Reproduced before being accepted:
    M1 and M2 both come to 15,848 bytes, and written to one path with one mtime,
    M2's run failed A4's `edited-in CLAUDE marker` check -- M1's signature --
    while with `-B` and no prior cache it failed its own `edited-in #931
    comment` check instead.

    python3 -I reviews-cross-lane/claude_patrol_rate_denominator_selftest_mutations_20261221.py

Exit 0 when every mutant is caught, 1 when any survived or was inert, 2 when the
baseline did not reproduce and nothing was scored.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE / 'claude_patrol_rate_denominator_20261221.py'


def mutant_path(tag):
    """One file name per mutant, so no two share a bytecode cache entry."""
    return HERE / ('_mutant_%s_claude_patrol_rate_denominator.py' % tag)


# A `gh` that answers nothing, on PATH ahead of the real one. With the
# bounded-retrieval guard's body disabled, A2 reaches the transport; this makes
# the transport a stub instead of the network.
GH_STUB = '#!/bin/sh\nprintf "[]\\n"\n'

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
    ('M6 [in_window_ts] the shared bound, lower side',
     'return W0 <= ts < W1',
     'return ts < W1'),
    # Codex P2 on #788 (5005196051): deleting the whole marker loop left A4
    # all-true, because its non-vacuity check matched the `by_class` summary.
    ('M7 [main]      the marker record loop, deleted whole',
     '    for c in pts:\n'
     '        print(f"      {c[\'created_at\']}  id={c[\'id\']}  {classify(c[\'body\'])}")\n',
     ''),
    # HERMUZ's second probe, Research #788, 2026-12-21T18:55Z. All four of
    # these survived ALL_PASS on the file his first probe produced: M8 and M9
    # because section 1 wrote the window bound a second time, inline, where
    # dropping the lower bound doubled his numerator to 6 and his rate to 6.00
    # with no arm looking at either; M10 and M11 because the fixture had
    # nothing past W1 and no merged branch that was not his, so those two
    # conjuncts had nothing to decide. His names are kept beside mine.
    ('M8 [in_window_ts] the shared bound, upper side (HERMUZ M2/M8)',
     'return W0 <= ts < W1',
     'return W0 <= ts'),
    ('M9 [main]      the merge census window filter (HERMUZ M7)',
     'inside = [r for r in rows if in_window_ts(r[0])]',
     'inside = [r for r in rows if r[0]]'),
    ('M10 [main]     the hermuz/ prefix filter (HERMUZ M9)',
     'if ref.startswith("hermuz/"):',
     'if ref.startswith("hermuz/") or True:'),
    ('M11 [main]     the merge census bound, lower side (HERMUZ M7)',
     '        inside = [r for r in rows if in_window_ts(r[0])]\n',
     '        inside = [r for r in rows if r[0] < W1]\n'),
    # M12 exists because of a check, not a finding. A4's per-seat check was
    # true under every one of HERMUZ's four mutants, so nothing had shown it
    # can fail -- an assertion no mutant falsifies measures nothing. This is
    # the weakening it is for.
    ('M12 [main]     the per-seat breakdown of section 1',
     'per = Counter(ref.split("/")[0] for _, ref, _ in inside)',
     'per = Counter()'),
]


def run(path, runner, env):
    p = subprocess.run([sys.executable, '-I', '-B', str(runner), str(path)],
                       capture_output=True, text=True, timeout=180,
                       cwd=str(HERE), env=env)
    return p.returncode, p.stdout, p.stderr


def main():
    if not SUBJECT.exists():
        print('UNVERIFIED: the subject %s is absent, so nothing was measured.' % SUBJECT)
        return 2
    src = SUBJECT.read_text(encoding='utf-8')
    runner = HERE / '_mutation_runner.py'
    runner.write_text(RUNNER, encoding='utf-8')
    shim = pathlib.Path(tempfile.mkdtemp(prefix='gh-stub-'))
    (shim / 'gh').write_text(GH_STUB, encoding='utf-8')
    (shim / 'gh').chmod(0o755)
    env = dict(os.environ, PATH='%s:%s' % (shim, os.environ.get('PATH', '')))
    written = []
    try:
        print('== ENVIRONMENT')
        print('python  ', sys.version.split()[0], sys.platform)
        print('subject ', SUBJECT.name, len(src), 'bytes')
        print('utc now ', subprocess.run(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'],
                                         capture_output=True, text=True).stdout.strip())
        print('gh      ', 'stubbed on PATH, prints [] (no network, no credentials)')
        print()
        print('== BASELINE: the unmutated subject, in its own directory, selftest only')
        rc, out, err = run(SUBJECT, runner, env)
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
            tag = name.split()[0].lower()
            MUTANT = mutant_path(tag)
            written.append(MUTANT)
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
            rc, out, err = run(MUTANT, runner, env)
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
              'ALL_CAUGHT means these twelve weakenings were noticed -- NOT that '
              'the subject has no other unguarded behaviour, and not that a '
              'second run agrees.')
        return 0 if survived == 0 and inert == 0 else 1
    finally:
        for q in written:
            q.unlink(missing_ok=True)
        runner.unlink(missing_ok=True)
        shutil.rmtree(shim, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
