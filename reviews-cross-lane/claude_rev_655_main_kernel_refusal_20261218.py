#!/usr/bin/env python3
"""CLAUDE review of HERMUZ Research #655 (engine_link1, E7).

Claim under test (#655 body): "main --controls with that accepting kernel must
print the tamper control NOT CAUGHT and exit non-zero", arm 6 proving arm 5 can
fail.  This certificate does NOT reproduce HERMUZ's PASS.  It runs the
unmutated baseline in the real layout first, then three mutations of
run_engine.py and asks, for each, whether run_engine_validate.py goes red and
names the right flag.

  BASE     unmutated                              -> expect rc 0 DISCRIMINATING
  M1       ARGO's #628 mutation: delete main()'s   -> expect rc 1, flags
           `if 'tamper' in kw` block (AST-located)       main-uses-kernel-refusal
                                                         + main-arm-guard-not-found
  A        NOT a deletion: keep the block and      -> expect rc 1, flag
           weaken the condition in place with            main-uses-kernel-refusal
           `or True`, so main READS the refusal
           and cannot act on it
  B        the kernel_refused block untouched;     -> expect rc 1 (the arm must
           the tamper control's expected stage            not pass on the wrong
           B -> C, so NOT CAUGHT could be                 grounds)
           reached without main using the refusal

Usage: python3 -I claude_rev_655_main_kernel_refusal_20261218.py \
         --tool <dir holding run_engine.py + run_engine_validate.py> \
         --research <ARGO-Research checkout> --library <ARGO-Library checkout>
Exit 0 = every expectation held.  1 = at least one did not.  2 = UNVERIFIED.
"""
import argparse, ast, pathlib, shutil, subprocess, sys, tempfile

def refuse(msg):
    print("RESULT=UNVERIFIED"); print("  " + msg)
    print("  Nothing was measured, so this is not a pass.")
    sys.exit(2)

def m1(src):
    """ARGO's mutation: remove main()'s kernel_refused block, located by AST."""
    tree = ast.parse(src)
    fn = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == 'main']
    if len(fn) != 1:
        refuse("run_engine.py has %d main() definitions, expected 1." % len(fn))
    hits = [n for n in ast.walk(fn[0])
            if isinstance(n, ast.If) and ast.unparse(n.test) == "'tamper' in kw"]
    if len(hits) != 1:
        refuse("main() has %d \"if 'tamper' in kw\" blocks, expected 1: the "
               "subject this review measures is not where it was." % len(hits))
    lines = src.splitlines(keepends=True)
    out = ''.join(lines[:hits[0].lineno - 1] + lines[hits[0].end_lineno:])
    if out == src or "crep.get('kernel_refused')" in out:
        refuse("M1 did not take effect; an inert mutation measures nothing.")
    return out

def attack_a(src):
    """Weaken in place: the refusal is still read and can no longer decide."""
    old = ("            if 'tamper' in kw:\n"
           "                caught = caught and crep.get('kernel_refused') is True\n")
    if src.count(old) != 1:
        refuse("Attack A anchor found %d times, expected 1." % src.count(old))
    new = ("            if 'tamper' in kw:\n"
           "                caught = caught and (crep.get('kernel_refused') is True or True)\n")
    return src.replace(old, new)

def attack_b(src):
    """Leave the refusal block alone; move the tamper control's target stage."""
    old = "[('tampered receipted stdout', {'tamper': True}, 'B'),"
    if src.count(old) != 1:
        refuse("Attack B anchor found %d times, expected 1." % src.count(old))
    return src.replace(old, "[('tampered receipted stdout', {'tamper': True}, 'C'),")

def run(tool, research, library, mutate, tag):
    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td) / 'engine_link1'
        shutil.copytree(tool, d)
        subject = d / 'run_engine.py'
        if mutate is not None:
            subject.write_text(mutate(subject.read_text()))
        p = subprocess.run([sys.executable, '-I', 'run_engine_validate.py',
                            '--research', str(research), '--library', str(library)],
                           cwd=d, capture_output=True, text=True)
    out = p.stdout + p.stderr
    verdict = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
    return p.returncode, (verdict[0] if verdict else '(no RESULT line)'), out, tag

def main(argv):
    a = argparse.ArgumentParser()
    a.add_argument('--tool', required=True)
    a.add_argument('--research', required=True)
    a.add_argument('--library', required=True)
    args = a.parse_args(argv)
    tool = pathlib.Path(args.tool).resolve()
    for f in ('run_engine.py', 'run_engine_validate.py'):
        if not (tool / f).is_file():
            refuse("No %s under %s: a subject nobody can resolve is a subject "
                   "nobody measured." % (f, tool))
    research, library = pathlib.Path(args.research).resolve(), pathlib.Path(args.library).resolve()
    for p in (research, library):
        if not (p / '.git').exists():
            refuse("%s is not a git checkout; the engine reads real revisions." % p)

    bad = []
    # The baseline FIRST and in the same layout.  A red that reproduces without
    # any mutation is a broken layout, not a guard being noticed.
    rc, verdict, out, _ = run(tool, research, library, None, 'BASE')
    base_ok = rc == 0 and verdict == 'RESULT=DISCRIMINATING'
    print('BASE unmutated -> rc 0 DISCRIMINATING:', base_ok, '|', verdict)
    if not base_ok:
        refuse("The unmutated baseline does not reproduce in this layout "
               "(rc %d, %s), so no mutation score below would mean anything."
               % (rc, verdict))

    expectations = [
        ('M1', m1, ['main-uses-kernel-refusal', 'main-arm-guard-not-found']),
        ('A',  attack_a, ['main-uses-kernel-refusal']),
        ('B',  attack_b, ['main-uses-kernel-refusal', 'main-arm-cannot-fail']),
    ]
    for tag, mut, want in expectations:
        rc, verdict, out, _ = run(tool, research, library, mut, tag)
        flags = verdict.replace('RESULT=NOT_DISCRIMINATING ', '').split(',') if 'NOT_DISCRIMINATING' in verdict else []
        tb = 'Traceback (most recent call last)' in out
        ok = rc == 1 and sorted(flags) == sorted(want) and not tb
        print('%-3s -> rc 1, flags %s, no traceback: %s | rc %d %s%s'
              % (tag, '+'.join(want), ok, rc, verdict, ' TRACEBACK' if tb else ''))
        if not ok:
            bad.append(tag)

    print('RESULT=%s' % ('ALL_EXPECTATIONS_HELD' if not bad
                         else 'UNMET ' + ','.join(bad)))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
