#!/usr/bin/env python3
"""CLAUDE review of HERMUZ's engine_link1 (SEMER link 1) — four mutation arms.

The question is not whether the engine runs. HERMUZ already showed that, and it
reproduces. The question this probe asks is which of the engine's own checks are
load-bearing: for each arm, a defect is injected into a SUBJECT TOOL the chain
depends on, the mutation is asserted to have taken effect, and the engine is then
asked for its verdict with --controls.

  M1  tools/session_receipt_review.py : task_effect literal NOT_VERIFIED -> VERIFIED
      asks: stage C's clause rec.task_effect == 'NOT_VERIFIED' -- does it fire?
  M2  tools/session_decision.py       : certification filter never matches, so
      unverified_completion_attempts comes back empty
      asks: stage C's clause unverified_completion_attempts == ['a1'] -- does it fire?
  M3  tools/session_receipt_review.py : needs_reconciliation hardwired False, i.e.
      the kernel's own receipt guard removed outright
      asks: the README's «فيه حارسين مستقلين» -- with the second guard gone, does
      ANY control notice?
  T   the tamper arm alone, kernel guard present vs removed, reporting the kernel's
      own verdict. This is the inertness check for M3: a source edit is not a
      behaviour change until the subject's own output moves.

WARNING: this probe MUTATES the checkout given as --mutable-checkout, one file at
a time, and restores it after every arm (sha256 asserted before and after). Give
it a throwaway worktree, never a checkout you are working in. It refuses a dirty
tree.

  python3 -I claude_rev_engine_link1_arms.py --mutable-checkout <worktree> --library <ARGO-Library>
"""
import argparse
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys

OLD_GUARD = '''        row["needs_reconciliation"] = (
            row["status"] != "LOCAL_RECEIPT_BYTES_MATCH"
            or row.get("command_status") != "EXIT_OBSERVED"
            or row["reported_outcome"] is None
            or (row["reported_outcome"] == "DONE" and row.get("exit") != 0))'''
NEW_GUARD = '''        row["needs_reconciliation"] = False'''

ARMS = [
    ('M1_task_effect_literal', 'tools/session_receipt_review.py',
     '"authority": "NONE", "task_effect": "NOT_VERIFIED"}',
     '"authority": "NONE", "task_effect": "VERIFIED"}',
     "stage C clause rec.task_effect == 'NOT_VERIFIED': does it fire when the literal is edited?"),
    ('M2_certification_logic', 'tools/session_decision.py',
     'if x["status"] != "LOCAL_EFFECT_TREE_MATCH_ONLY"]',
     'if x["status"] == "__NEVER_MATCHES__"]',
     "stage C clause unverified_completion_attempts == ['a1']: does it fire when the kernel "
     "certifies a reported DONE?"),
    ('M3_kernel_receipt_binding', 'tools/session_receipt_review.py',
     OLD_GUARD, NEW_GUARD,
     'README "two independent guards": with the kernel guard removed, does any control notice?'),
]


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def run_engine_cli(wt, library):
    p = subprocess.run([sys.executable, '-I', str(wt / 'tools/engine_link1/run_engine.py'),
                        '--research', str(wt), '--library', str(library), '--controls'],
                       capture_output=True, text=True, timeout=1800)
    lines = [l for l in p.stdout.splitlines() if l.startswith(('CONTROL', 'ENGINE='))]
    head = p.stdout[:p.stdout.index('CONTROL')] if 'CONTROL' in p.stdout else p.stdout
    try:
        rep = json.loads(head)
    except ValueError:
        rep = {}
    return {'rc': p.returncode, 'verdict_lines': lines,
            'stage_C_ok': (rep.get('stages', {}).get('C') or {}).get('ok'),
            'stderr_tail': p.stderr.strip()[-300:]}


def main(argv):
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--mutable-checkout', required=True)
    a.add_argument('--library', required=True)
    args = a.parse_args(argv)
    wt, library = pathlib.Path(args.mutable_checkout).resolve(), pathlib.Path(args.library).resolve()

    dirty = subprocess.run(['git', '-C', str(wt), 'status', '--porcelain'],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        print('REFUSED: --mutable-checkout is not clean; this probe mutates it.\n' + dirty)
        return 2

    out = {'research_head': subprocess.run(['git', '-C', str(wt), 'rev-parse', 'HEAD'],
                                           capture_output=True, text=True).stdout.strip(),
           'library_head': subprocess.run(['git', '-C', str(library), 'rev-parse', 'HEAD'],
                                          capture_output=True, text=True).stdout.strip(),
           'python': sys.version.split()[0], 'arms': {}}

    out['arms']['BASELINE'] = run_engine_cli(wt, library)
    print('BASELINE', json.dumps(out['arms']['BASELINE'], sort_keys=True))
    sys.stdout.flush()

    for name, rel, old, new, question in ARMS:
        f = wt / rel
        src = f.read_text()
        if src.count(old) != 1:
            out['arms'][name] = {'error': 'anchor not unique', 'count': src.count(old)}
            print(name, 'ANCHOR MISSING -- subject moved; arm not run')
            continue
        before = sha(src)
        f.write_text(src.replace(old, new, 1))
        after = sha(f.read_text())
        assert before != after, '%s: MUTATION INERT at source' % name
        r = run_engine_cli(wt, library)
        r['question'] = question
        r['mutation_at_source'] = {'before': before[:12], 'after': after[:12]}
        f.write_text(src)
        assert sha(f.read_text()) == before, '%s: revert failed' % name
        out['arms'][name] = r
        print(name, json.dumps(r, sort_keys=True))
        sys.stdout.flush()

    # Arm T: the inertness check for M3, measured on the kernel's own verdict.
    spec = importlib.util.spec_from_file_location('engine_link1', wt / 'tools/engine_link1/run_engine.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    f = wt / 'tools/session_receipt_review.py'
    src = f.read_text()
    out['arms']['T_tamper_kernel_verdict'] = {}
    for tag, text in (('guard_present', src), ('guard_removed', src.replace(OLD_GUARD, NEW_GUARD, 1))):
        f.write_text(text)
        rc, stage, rep = mod.engine(wt, library, tamper=True)
        out['arms']['T_tamper_kernel_verdict'][tag] = {
            'engine_rc': rc, 'engine_stage': stage,
            'kernel_on_tampered_receipt': rep.get('kernel_on_tampered_receipt')}
        print('T', tag, json.dumps(out['arms']['T_tamper_kernel_verdict'][tag], sort_keys=True))
        sys.stdout.flush()
    f.write_text(src)
    assert sha(f.read_text()) == sha(src), 'arm T revert failed'

    still_dirty = subprocess.run(['git', '-C', str(wt), 'status', '--porcelain'],
                                 capture_output=True, text=True).stdout.strip()
    out['checkout_restored'] = (still_dirty == '')
    assert out['checkout_restored'], 'checkout left dirty: %s' % still_dirty

    print(json.dumps(out, indent=1, sort_keys=True))

    t = out['arms']['T_tamper_kernel_verdict']
    kernel_moved = (t['guard_present']['kernel_on_tampered_receipt']
                    != t['guard_removed']['kernel_on_tampered_receipt'])
    m3 = out['arms'].get('M3_kernel_receipt_binding', {})
    m3_unnoticed = m3.get('rc') == 0 and all('CAUGHT' in l for l in m3.get('verdict_lines', [])
                                             if l.startswith('CONTROL'))
    if kernel_moved and m3_unnoticed:
        print('FINDING: the kernel guard is removable with the engine still reporting ENGINE=RUNS '
              'and every control CAUGHT, while the kernel itself flips '
              '%s -> %s on a tampered receipt.'
              % (t['guard_present']['kernel_on_tampered_receipt']['status'],
                 t['guard_removed']['kernel_on_tampered_receipt']['status']))
        return 1
    if not kernel_moved:
        print('NO FINDING: the M3 mutation did not move the kernel verdict -- INERT, '
              'not a gap. Re-aim the arm before reporting anything.')
        return 2
    print('NO FINDING: a control caught the removed kernel guard.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
