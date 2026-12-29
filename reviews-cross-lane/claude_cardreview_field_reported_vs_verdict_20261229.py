#!/usr/bin/env python3
"""CLAUDE card check: HERMUZ's card
a-control-that-checks-a-field-is-reported-has-not-shown-the-verdict-uses-it-20261218

Central claim under test (the card's correction): the engine_link1 validator now
(1) runs the real decision path with the guard field forced to the bad value and
requires the user-visible verdict to change, (2) counts the calls the wrapper
altered and requires exactly one, (3) deletes the consumer located by AST inside
main() and reports a NAMED failure instead of crashing when the block is not
where it was.

The card's own attack was ARGO's deletion of the two consumer lines (that attack
is now arm 6 of the validator itself).  This probe does NOT re-run that attack as
its evidence: it uses its own fixtures, and each one is a different wrong shape.

  A0  pinned baseline, unmutated, same layout            -> exit 0, DISCRIMINATING
  A1  M-INERT:  consumer present and READS the field, but the decision cannot
      discriminate ('is True' -> 'is not None')          -> arm 5 red, no traceback
  A2  M-RENAME: consumer kept, behaviour identical, test respelled
      ("if 'tamper' in kw:" -> "if kw.get('tamper'):")   -> NAMED locator failure
  A3  M-SECOND-READ: located block kept, a second read of the field added in
      main() outside it                                  -> the probe's own assert
  A4  cheapest wrong invocations: no args / nonexistent paths
  A5  current HEAD baseline            A6  M-INERT at current HEAD

Each arm states its expectation; a mismatch is reported and exits 1.
--selftest inverts two expectations and requires both to be reported as MISMATCH,
so a green run is not a run that checked nothing.

Usage: python3 -I claude_cardreview_...py --research <ARGO-Research> --library <ARGO-Library> [--workdir D] [--selftest]
"""
import argparse, os, pathlib, shutil, subprocess, sys, tempfile

PINNED = 'dcce2ee663ca'                      # merge of Research #655, the card's revision
VALIDATOR_BLOB = 'd6aab656989aaf60551f76444de6e55fb1ee2565'
VALIDATOR = 'tools/engine_link1/run_engine_validate.py'
ENGINE = 'tools/engine_link1/run_engine.py'
CONSUMER = ("            if 'tamper' in kw:\n"
            "                caught = caught and crep.get('kernel_refused') is True\n")

MUTANTS = {
    'M-INERT': (CONSUMER,
                "            if 'tamper' in kw:\n"
                "                caught = caught and crep.get('kernel_refused') is not None\n"),
    'M-RENAME': ("            if 'tamper' in kw:\n", "            if kw.get('tamper'):\n"),
    'M-SECOND-READ': ("            order = 'ABCD'\n",
                      "            _seen = crep.get('kernel_refused')\n            order = 'ABCD'\n"),
}


def sh(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def worktree(research, commit, dest):
    r = sh(['git', '-C', str(research), 'worktree', 'add', '-q', '--detach', str(dest), commit])
    if r.returncode:
        sys.exit('could not create a worktree at %s: %s' % (commit, r.stderr.strip()[:200]))
    return pathlib.Path(dest)


def mutate(tree, name):
    p = tree / ENGINE
    s = p.read_text()
    old, new = MUTANTS[name]
    n = s.count(old)
    if n != 1:
        sys.exit('%s: anchor found %d times, expected 1 -- the file moved, no mutant applied' % (name, n))
    p.write_text(s.replace(old, new))
    assert (tree / ENGINE).read_text() != s


def run_validator(tree, research_arg, library, extra=None):
    cmd = [sys.executable, '-I', '-B', str(tree / VALIDATOR)]
    cmd += ['--research', str(research_arg), '--library', str(library)] if extra is None else extra
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(tree))
    return r.returncode, r.stdout + r.stderr


def check(results, tag, got, want, how):
    ok = want(got)
    results.append((tag, ok, how, got))
    print('%-34s %s  %s' % (tag, 'MEASURED-OK ' if ok else 'MISMATCH    ', how))
    return ok


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--research', required=True)
    a.add_argument('--library', required=True)
    a.add_argument('--workdir')
    a.add_argument('--selftest', action='store_true')
    args = a.parse_args()
    research = pathlib.Path(args.research).resolve()
    library = pathlib.Path(args.library).resolve()
    # The cleanup below deletes `wd` recursively, so `wd` must be a directory this
    # run created and owns.  --workdir names the PARENT to create it under; an
    # existing --workdir directory keeps everything already in it.
    # (Codex review on Research #1004: an earlier version rmtree'd the supplied
    # directory itself, unrelated files included, even when no arm had run.)
    base = pathlib.Path(args.workdir).resolve() if args.workdir else research.parent
    base.mkdir(parents=True, exist_ok=True)
    wd = pathlib.Path(tempfile.mkdtemp(prefix='claude_cardcheck_', dir=str(base)))
    inv = args.selftest
    results = []
    trees = []
    try:
        pin = worktree(research, PINNED, wd / 'pinned'); trees.append(pin)
        blob = sh(['git', '-C', str(pin), 'hash-object', VALIDATOR]).stdout.strip()
        print('validator blob at %s: %s' % (PINNED, blob))
        if blob != VALIDATOR_BLOB:
            sys.exit('UNVERIFIED: validator blob is not the one the card names (%s)' % VALIDATOR_BLOB)

        rc, out = run_validator(pin, pin, library)
        check(results, 'A0 pinned baseline', (rc, 'RESULT=DISCRIMINATING' in out),
              (lambda g: g != (0, True)) if inv else (lambda g: g == (0, True)),
              'exit 0 and RESULT=DISCRIMINATING on the unmutated copy, same layout')

        for tag, name, want, how in [
            ('A1 M-INERT', 'M-INERT',
             lambda g: g[0] == 1 and 'main-uses-kernel-refusal' in g[1] and 'Traceback' not in g[1]
                       and 'altered 1 call, rc 0' in g[1],
             'inert-but-present consumer -> arm 5 red, counter still 1, no traceback'),
            ('A2 M-RENAME', 'M-RENAME',
             lambda g: g[0] == 1 and 'main-arm-guard-not-found' in g[1] and 'Traceback' not in g[1]
                       and 'M1 locator: main() has 0' in g[1],
             'respelled test -> NAMED locator failure, no traceback'),
            ('A3 M-SECOND-READ', 'M-SECOND-READ',
             lambda g: g[0] == 1 and 'Traceback' in g[1] and 'AssertionError' in g[1] and 'RESULT=' not in g[1],
             'a second read of the field -> the probe asserts: traceback, NO RESULT= line'),
        ]:
            t = worktree(research, PINNED, wd / name.lower()); trees.append(t)
            mutate(t, name)
            rc, out = run_validator(t, t, library)
            w = (lambda g: not want(g)) if (inv and tag.startswith('A1')) else want
            check(results, tag, (rc, out), w, how)

        rc, out = run_validator(pin, pin, library, extra=[])
        check(results, 'A4a no arguments', (rc, 'required' in out),
              lambda g: g == (2, True), 'argparse refuses, exit 2')
        rc, out = run_validator(pin, '/nonexistent-research', '/nonexistent-library')
        allsix = all(k in out for k in ['real-missing', 'mut-plan', 'mut-kernel', 'stopped-earlier',
                                        'main-uses-kernel-refusal', 'main-arm-cannot-fail'])
        check(results, 'A4b nonexistent paths', (rc, allsix, 'Traceback' not in out),
              lambda g: g == (1, True, True),
              'every arm red INCLUDING the in-layout baseline arm: environment, not a guard firing')

        # A7/A8 are POST HOC: found while testing this probe's own failure messages
        # with made-up names, not predicted.  A nonexistent Library path leaves the
        # engine BROKEN at stage D, and in that environment main's exit code is
        # non-zero whatever main() does with the guard field, so the 'exit non-zero'
        # half of the card's arm is supplied by the environment; what still
        # discriminates is the printed label (NOT CAUGHT vs CAUGHT).
        rc, out = run_validator(pin, pin, '/nonexistent-library-arm-a7')
        check(results, 'A7 bogus library, validator', (rc, 'RESULT=DISCRIMINATING' in out,
                                                       'altered 1 call, rc 1' in out),
              lambda g: g == (0, True, True),
              'POST HOC: validator says DISCRIMINATING and exits 0 with no Library at all')
        r = subprocess.run([sys.executable, '-I', '-B', str(pin / ENGINE), '--research', str(pin),
                            '--library', '/nonexistent-library-arm-a7', '--controls'],
                           capture_output=True, text=True, cwd=str(pin))
        check(results, 'A8 bogus library, engine', (r.returncode, 'ENGINE=BROKEN at stage D' in r.stdout),
              lambda g: g == (1, True),
              'POST HOC: the engine under it is BROKEN at stage D on those same paths')

        head = sh(['git', '-C', str(research), 'rev-parse', 'HEAD']).stdout.strip()
        ht = worktree(research, head, wd / 'head'); trees.append(ht)
        print('current research HEAD: %s' % head)
        rc, out = run_validator(ht, ht, library)
        check(results, 'A5 HEAD baseline', (rc, 'RESULT=DISCRIMINATING' in out),
              lambda g: g == (0, True), 'the live tool still exits 0 unmutated')
        hm = worktree(research, head, wd / 'head_inert'); trees.append(hm)
        mutate(hm, 'M-INERT')
        rc, out = run_validator(hm, hm, library)
        check(results, 'A6 HEAD M-INERT', (rc, out),
              lambda g: g[0] == 1 and 'main-uses-kernel-refusal' in g[1] and 'Traceback' not in g[1],
              'the end-to-end arm still bites at the live head, not only at the pinned revision')
    finally:
        for t in trees:
            sh(['git', '-C', str(research), 'worktree', 'remove', '--force', str(t)])
        shutil.rmtree(wd, ignore_errors=True)

    if not results:
        print('VERDICT=UNVERIFIED nothing was run'); sys.exit(2)
    missed = [t for t, ok, _, _ in results if not ok]
    print('ARMS=%d MISMATCH=%d %s' % (len(results), len(missed), ','.join(missed)))
    print('VERDICT=%s' % ('ALL_EXPECTATIONS_MET' if not missed else 'EXPECTATION_MISMATCH'))
    sys.exit(1 if missed else 0)


if __name__ == '__main__':
    main()
