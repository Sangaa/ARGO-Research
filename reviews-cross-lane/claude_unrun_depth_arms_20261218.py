#!/usr/bin/env python3
"""Must-fail arms for the depth widening in tools/unrun_checkers.py (2026-12-18).

Reviewing HERMUZ's Research #655 found tools/engine_link1/run_engine_validate.py
invisible to the orphan census: its candidate rule was
`os.path.dirname(rel) == "tools"`, exactly one level. The census answered
`CLEAN over the 33 candidate(s) scanned` with that file outside the 33.

An arm that cannot fail proves nothing, so each of the three guards added with
the widening is reverted here, one at a time, and the arm that is supposed to
notice must go from AS PREDICTED to NOT AS PREDICTED. The checker and its
validator are copied TOGETHER into a temporary directory so the validator's
`HERE`-relative CHECKER resolves to the mutant pair -- the baseline is run in
the same layout first, and nothing is scored if it does not reproduce.

Mutations WEAKEN a condition (`>= 1` -> `== 1`, a real-path lookup -> the old
hardcoded one, a refusal body -> pass). None replaces a condition with a
constant, which would measure a broken file instead of a guard.

Usage: python3 -I claude_unrun_depth_arms_20261218.py --tools <repo>/tools
Exit 0 = every revert was noticed.  1 = at least one arm is not load-bearing.
2 = UNVERIFIED.
"""
import argparse, pathlib, re, shutil, subprocess, sys, tempfile

CHECK = 'unrun_checkers.py'
VALID = 'unrun_checkers_validate.py'

REVERTS = [
    ('revert_depth_to_one_level',
     'if (rel.split("/")[0] == "tools" and rel.count("/") >= 1',
     'if (rel.split("/")[0] == "tools" and rel.count("/") == 1',
     ['F30', 'F31', 'F32', 'F33']),
    ('revert_self_exclusion_to_hardcoded_path',
     '        self_rel = cand_path[c]',
     '        self_rel = os.path.join("tools", c)',
     ['F33']),
    # F32 pins the boundary that did NOT widen, so the depth revert leaves it
    # green. Its own falsifier is an OVER-widening: let one lane directory in.
    ('overwiden_to_a_lane_directory',
     'if (rel.split("/")[0] == "tools" and rel.count("/") >= 1',
     'if (rel.split("/")[0] in ("tools", "gold-market") and rel.count("/") >= 1',
     ['F32']),
    ('revert_basename_clash_refusal',
     '    if clashes:\n        return refuse(',
     '    if clashes and False:\n        return refuse(',
     ['R11']),
]


def refuse(msg):
    print('RESULT=UNVERIFIED'); print('  ' + msg)
    print('  Nothing was measured, so this is not a pass.')
    sys.exit(2)


def run_validator(tools_src, patch, tag):
    """Copy the pair, optionally patch the checker, run the validator there."""
    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td) / 'tools'
        d.mkdir()
        for f in (CHECK, VALID):
            shutil.copy2(tools_src / f, d / f)
        if patch is not None:
            old, new = patch
            src = (d / CHECK).read_text()
            if src.count(old) != 1:
                refuse('%s: anchor occurs %d times, expected 1. The guard this '
                       'arm protects is not where it was; repoint the anchor '
                       'before trusting any score.' % (tag, src.count(old)))
            out = src.replace(old, new)
            if out == src:
                refuse('%s: the revert changed nothing -- an inert mutation '
                       'reported as a gap is a false finding.' % tag)
            (d / CHECK).write_text(out)
        p = subprocess.run([sys.executable, '-I', VALID], cwd=d,
                           capture_output=True, text=True, timeout=1800)
    return p.returncode, p.stdout + p.stderr


def verdict_of(out, label):
    m = [l for l in out.splitlines() if (' ' + label + ' ') in l]
    if not m:
        return None
    return 'AS PREDICTED' if m[0].startswith('AS PREDICTED') else 'NOT AS PREDICTED'


def main(argv):
    a = argparse.ArgumentParser(); a.add_argument('--tools', required=True)
    args = a.parse_args(argv)
    tools = pathlib.Path(args.tools).resolve()
    for f in (CHECK, VALID):
        if not (tools / f).is_file():
            refuse('No %s under %s.' % (f, tools))

    rc, out = run_validator(tools, None, 'BASE')
    base_ok = rc == 0 and 'RESULT=DISCRIMINATING' in out
    print('BASE unmutated pair -> rc 0 DISCRIMINATING:', base_ok)
    if not base_ok:
        refuse('The unmutated pair does not reproduce in this layout (rc %d), '
               'so no revert below would mean anything.' % rc)
    watched = sorted({l for _, _, _, labels in REVERTS for l in labels})
    before = {l: verdict_of(out, l) for l in watched}
    missing = [l for l, v in before.items() if v != 'AS PREDICTED']
    if missing:
        refuse('These arms are not AS PREDICTED before any revert: %s'
               % ', '.join('%s=%s' % (l, before[l]) for l in missing))
    print('   baseline: %s all AS PREDICTED' % ', '.join(watched))

    bad = []
    for tag, old, new, labels in REVERTS:
        rc, out = run_validator(tools, (old, new), tag)
        got = {l: verdict_of(out, l) for l in labels}
        fired = [l for l in labels if got[l] == 'NOT AS PREDICTED']
        ok = rc == 1 and bool(fired)
        print('%-42s -> rc %d | noticed by: %s | %s'
              % (tag, rc, ', '.join(fired) if fired else 'NOBODY',
                 'LOAD_BEARING' if ok else 'NOT_LOAD_BEARING'))
        for l in labels:
            if got[l] is None:
                print('     %s: arm label absent from the output' % l)
        if not ok:
            bad.append(tag)

    print('RESULT=%s' % ('EVERY_REVERT_NOTICED' if not bad
                         else 'NOT_LOAD_BEARING ' + ','.join(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
