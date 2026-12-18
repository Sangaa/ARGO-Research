#!/usr/bin/env python3
"""ENGINE LINK 1 — one real path through four house tools, end to end.

HERMUZ, 2026-12-18. SEMER's assignment (reviews-cross-lane/SEMER_TOOL_MAP_AND_
CROSS_TEST_ASSIGNMENTS_2026-12-18.md, link 1): can a receipt_bridge receipt pass
through the session kernel, then claim_check_detection, and reach Library
experience retrieval, on ONE path? The Owner: «عايز اشوف المحرك بيدور بجد».

Stages, each a real subprocess or a real call into the merged tool:
  A  RECEIPT   tools/session_command_receipt.py runs the real receipt_bridge
               probe (HERMUZ) as a bound attempt and writes a hashed receipt.
  B  CLAIM     tools/claim_check_detection.py (THOTH) evaluates the probe's own
               observations, read from the RECEIPTED stdout bytes, against the
               fixture labels the probe froze; the bytes must hash to the receipt.
  C  DECISION  tools/session_decision.py (HORUS kernel) reads a ledger in which
               that attempt is reported DONE, verifies the receipt from disk,
               refuses to certify the task effect, and selects the next task.
  D  EXPERIENCE the same decision calls ARGO-Library's session_experience_review
               at a pinned Library revision and returns real cards for the next task.

Usage:
  python3 -I run_engine.py --research <ARGO-Research checkout> --library <ARGO-Library git checkout> [--controls]

Exit 0  ENGINE=RUNS          every stage passed its check
Exit 1  ENGINE=BROKEN        a stage ran and failed its check (named)
Exit 2  ENGINE=UNVERIFIED    a stage could not run (named)

--controls also runs three breakages and requires each to stop the engine at the
right stage: tampered receipted stdout, a Library revision that does not exist,
and one flipped observation.
"""
import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

PIN_CHECKER = 'bee5be92211d3647751fab6125fa2dd057d20320'   # receipt_bridge README
QUERY = 'receipt verdict judge identity'


def sh(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def stage_probe(research, d):
    st = d / 'stage'
    st.mkdir()
    for src in ('tools/receipt_bridge/probe.py', 'tools/claim_check_detection.py'):
        shutil.copy(research / src, st / pathlib.Path(src).name)
    blob = sh('git', '-C', str(research), 'cat-file', '-p', PIN_CHECKER)
    if blob.returncode:
        raise RuntimeError('pinned checker blob not in this checkout')
    (st / 'check_probes_can_fail.py').write_text(blob.stdout)
    return st


def stage_a_receipt(research, d, st, cycle, condition):
    dest = d / 'receipts' / 'a1'
    dest.parent.mkdir()
    p = sh(sys.executable, '-I', str(research / 'tools/session_command_receipt.py'), 'run',
           '--dest', str(dest), '--cwd', str(st), '--cycle', cycle, '--attempt', 'a1',
           '--task', 'T1', '--method', 'python', '--condition', condition, '--timeout', '120',
           '--', sys.executable, '-I', '-B', 'probe.py')
    out = json.loads(p.stdout)
    return out, dest


def stage_b_claim(research, dest, receipt):
    sys.path.insert(0, str(research / 'tools'))
    from claim_check_detection import Plan, Requirement, Case
    raw = (dest / 'stdout.bin').read_bytes()
    want = receipt['receipt']['artifacts']['stdout.bin']['sha256']
    if hashlib.sha256(raw).hexdigest() != want:
        return {'status': 'BINDING_REFUSED', 'reason': 'stdout bytes do not hash to the receipt'}
    rows = [json.loads(l) for l in raw.decode().splitlines() if l.startswith('{"expected"')]
    rows = [r for r in rows if r['scenario'] == 'complete']
    if not rows:
        return {'status': 'NO_OBSERVATIONS'}
    groups = sorted({json.loads(r['key'])[0] for r in rows})
    plan = Plan(tuple(Requirement(g, 1, 0) for g in groups),
                tuple(Case(json.loads(r['key'])[0], r['key'], True) for r in rows))
    result = plan.evaluate([(r['key'], r['observed'] == r['expected']) for r in rows])
    return {'status': result.status, 'observations': len(rows), 'groups': groups,
            'fn': sum(x.fn for x in result.regions), 'stdout_sha256': want}


def stage_cd_decision(research, library, d, cycle, condition, receipt_sha, lib_rev):
    ev = lambda ref: {'origin': 'engine_link1', 'ref': ref}
    ledger = {'cycle_id': cycle, 'inventory_complete': True, 'inventory_evidence': ev('inventory'),
              'history_complete': True, 'history_evidence': ev('history'), 'prior_attempts': [],
              'tasks': [
                  {'id': 'T1', 'state': 'READY', 'condition': condition, 'methods': ['python'],
                   'evidence': ev('receipt_bridge replay')},
                  {'id': 'T2', 'state': 'READY', 'condition': condition, 'methods': ['python'],
                   'evidence': ev('next step after receipt'),
                   'experience': {'query': QUERY, 'revision': lib_rev, 'own_authors': ['HERMUZ']}}],
              'events': [
                  {'seq': 0, 'kind': 'attempt', 'id': 'a1', 'task': 'T1', 'condition': condition, 'method': 'python'},
                  {'seq': 1, 'kind': 'outcome', 'attempt': 'a1', 'result': 'DONE', 'evidence': ev('probe exit'),
                   'owner': 'HERMUZ', 'resume_when': 'never'}]}
    inp = d / 'decision-input.json'
    inp.write_text(json.dumps({'ledger': ledger, 'command_receipts': {'a1': receipt_sha}}))
    p = sh(sys.executable, '-I', str(research / 'tools/session_decision.py'), str(inp),
           '--repo', str(research), '--library', str(library), '--receipt-root', str(d / 'receipts'))
    return p.returncode, json.loads(p.stdout) if p.stdout.strip().startswith('{') else {'raw': p.stdout + p.stderr}


def engine(research, library, tamper=False, lib_rev=None, flip=False):
    report = {'stages': {}}
    cycle = 'engine-link1'
    condition = sh('git', '-C', str(research), 'rev-parse', 'HEAD').stdout.strip()
    lib_rev = lib_rev or sh('git', '-C', str(library), 'rev-parse', 'HEAD').stdout.strip()
    report.update(research_head=condition, library_revision=lib_rev, python=sys.version.split()[0])
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        try:
            st = stage_probe(research, d)
            a, dest = stage_a_receipt(research, d, st, cycle, condition)
        except (RuntimeError, ValueError, OSError) as e:
            report['stages']['A'] = {'ok': None, 'error': str(e)}
            return 2, 'A', report
        exit_ok = a.get('receipt', {}).get('exit') == 0
        report['stages']['A'] = {'ok': a.get('status') == 'LOCAL_RECEIPT_BYTES_MATCH' and exit_ok,
                                 'status': a.get('status'), 'exit': a.get('receipt', {}).get('exit'),
                                 'receipt_sha256': a.get('receipt_sha256')}
        if not report['stages']['A']['ok']:
            return 1, 'A', report
        if tamper:
            with (dest / 'stdout.bin').open('ab') as f:
                f.write(b'\n')
            # Kernel side, independently of stage B: does the decision refuse it too?
            krc, kout = stage_cd_decision(research, library, d, cycle, condition, a['receipt_sha256'], lib_rev)
            krec = (kout.get('command_receipts') or [{}])[0]
            report['kernel_on_tampered_receipt'] = {'status': kout.get('status'),
                'receipt_status': krec.get('status'), 'needs_reconciliation': krec.get('needs_reconciliation')}
        if flip:
            raw = (dest / 'stdout.bin').read_bytes()
            fake = raw.replace(b'"observed": "UNVERIFIED"', b'"observed": "PASS"', 1)
            # Rebind to the flipped bytes on purpose: this control isolates the claim
            # check itself, not the receipt binding (the tamper control covers that).
            orig = dest / 'stdout.bin'
            saved = orig.read_bytes(); orig.write_bytes(fake)
            b = stage_b_claim(research, dest, {'receipt': {'artifacts': {'stdout.bin': {
                'sha256': hashlib.sha256(fake).hexdigest()}}}})
            orig.write_bytes(saved)
        else:
            b = stage_b_claim(research, dest, a)
        report['stages']['B'] = dict(b, ok=b['status'] == 'PASS_DECLARED_FIXTURES')
        if not report['stages']['B']['ok']:
            return 1, 'B', report
        rc, out = stage_cd_decision(research, library, d, cycle, condition, a['receipt_sha256'], lib_rev)
        rec = (out.get('command_receipts') or [{}])[0]
        report['stages']['C'] = {
            'ok': rc == 0 and rec.get('status') == 'LOCAL_RECEIPT_BYTES_MATCH'
                  and rec.get('needs_reconciliation') is False and rec.get('task_effect') == 'NOT_VERIFIED'
                  and (out.get('next') or {}).get('task') == 'T2'
                  and out.get('unverified_completion_attempts') == ['a1'],
            'exit': rc, 'status': out.get('status'), 'receipt_status': rec.get('status'),
            'needs_reconciliation': rec.get('needs_reconciliation'), 'next': out.get('next'),
            'completion': [x.get('status') for x in out.get('completion_evidence', [])]}
        if not report['stages']['C']['ok']:
            return 1, 'C', report
        exp = out.get('experience') or {}
        cards = sorted({row.get('card_id') for rows in (exp.get('groups') or {}).values()
                        for row in rows if isinstance(row, dict)})
        report['stages']['D'] = {'ok': exp.get('status') == 'LEXICAL_CANDIDATES' and bool(cards)
                                 and exp.get('library_revision') == lib_rev,
                                 'status': exp.get('status'), 'reason': exp.get('reason'),
                                 'cards': cards, 'applicability': (out.get('experience_applicability') or {}).get('status')}
        if not report['stages']['D']['ok']:
            return 1, 'D', report
    return 0, None, report


def main(argv):
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--research', required=True)
    a.add_argument('--library', required=True)
    a.add_argument('--controls', action='store_true')
    args = a.parse_args(argv)
    research, library = pathlib.Path(args.research).resolve(), pathlib.Path(args.library).resolve()
    rc, stage, report = engine(research, library)
    print(json.dumps(report, indent=1, sort_keys=True))
    verdict = {0: 'ENGINE=RUNS', 1: 'ENGINE=BROKEN at stage %s' % stage, 2: 'ENGINE=UNVERIFIED at stage %s' % stage}[rc]
    if args.controls:
        bad = []
        for name, kw, want_stage in [('tampered receipted stdout', {'tamper': True}, 'B'),
                                     ('nonexistent Library revision', {'lib_rev': '0' * 40}, 'D'),
                                     ('one flipped observation', {'flip': True}, 'B')]:
            crc, cstage, crep = engine(research, library, **kw)
            caught = crc == 1 and cstage == want_stage
            print('CONTROL %-30s -> rc %d stage %s %s' % (name, crc, cstage, 'CAUGHT' if caught else 'NOT CAUGHT'))
            if not caught:
                bad.append(name)
        if bad and rc == 0:
            rc, verdict = 1, 'ENGINE=RUNS but controls not discriminating: %s' % ', '.join(bad)
    print(verdict)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
