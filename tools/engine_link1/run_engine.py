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
# Frozen BEFORE any run, independent of what the probe prints (Codex review of
# #568, P2-1): the complete-scenario fixtures receipt_bridge/probe.py declares,
# keyed exactly as the probe keys them, with the verdict each must produce.
FROZEN = {'["pass","same.py"]': 'PASS', '["fail","same.py"]': 'FAIL',
          '["unverified","same.py"]': 'UNVERIFIED'}
QUERY = 'receipt verdict judge identity'
# MAAT on Research #907 (8097940135, P1): provenance compared against the live QUERY, so a layer that wrote
# its words into QUERY itself (module level, before engine()) was still reported DESIGNER_FIXED. Compare
# against this copy, frozen when the module loads, instead.
_DESIGNED_QUERY = QUERY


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
    # The plan comes from FROZEN, never from the rows: a missing or extra
    # observation must fail the plan, not redefine it.
    plan = Plan(tuple(Requirement(json.loads(k)[0], 1, 0) for k in sorted(FROZEN)),
                tuple(Case(json.loads(k)[0], k, True) for k in sorted(FROZEN)))
    result = plan.evaluate([(r['key'], r['observed'] == FROZEN.get(r['key'], object())
                             and r['expected'] == FROZEN.get(r['key'])) for r in rows])
    return {'status': result.status, 'observations': len(rows), 'frozen': len(FROZEN),
            'missing': sum(x.missing for x in result.regions), 'unexpected': len(result.unexpected),
            'fn': sum(x.fn for x in result.regions), 'stdout_sha256': want}


def stage_cd_decision(research, library, d, cycle, condition, receipt_sha, lib_rev, other_first=False):
    ev = lambda ref: {'origin': 'engine_link1', 'ref': ref}
    # Stage C control (ARGO on #664, 7843423389): a second READY task listed before T2.
    # The kernel then names T0 as next with exit 0 and the receipt still matching, so
    # the only stage-C condition that can stop it is next.task == 'T2'.
    other = ([{'id': 'T0', 'state': 'READY', 'condition': condition, 'methods': ['python'],
               'evidence': ev('unplanned other task')}] if other_first else [])
    ledger = {'cycle_id': cycle, 'inventory_complete': True, 'inventory_evidence': ev('inventory'),
              'history_complete': True, 'history_evidence': ev('history'), 'prior_attempts': [],
              'tasks': [
                  {'id': 'T1', 'state': 'READY', 'condition': condition, 'methods': ['python'],
                   'evidence': ev('receipt_bridge replay')}] + other + [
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


def query_provenance(decision_input, exp):
    """DESIGNER_FIXED only when the ledger sent exactly the designed query and the Library, if it answered,
    echoed that same query.

    The designed query is _DESIGNED_QUERY, frozen at load, not the live QUERY (MAAT, #907 P1).
    A Library that did not answer at all (no candidates, no 'query') leaves the source to the ledger, so the
    'nonexistent Library revision' control still fails stage D as BROKEN, not UNVERIFIED. A Library that DID
    answer (LEXICAL_CANDIDATES or any card rows) but did not echo the query cannot show which words it
    answered, so the source is UNKNOWN (WASL, KOP #959 8098194814, P2)."""
    try:
        tasks = json.loads(pathlib.Path(decision_input).read_text())['ledger']['tasks']
        sent = [t['experience']['query'] for t in tasks if isinstance(t.get('experience'), dict)]
    except (OSError, ValueError, KeyError, TypeError):
        return 'UNKNOWN'
    if not isinstance(exp, dict):
        return 'UNKNOWN'
    groups = exp.get('groups') or {}
    did_answer = (exp.get('status') == 'LEXICAL_CANDIDATES' or not isinstance(groups, dict)
                  or any(rows for rows in groups.values()))
    if 'query' in exp:
        answered = exp['query']
    else:
        answered = None if did_answer else _DESIGNED_QUERY
    return 'DESIGNER_FIXED' if sent == [_DESIGNED_QUERY] and answered == _DESIGNED_QUERY else 'UNKNOWN'


def engine(research, library, tamper=False, lib_rev=None, flip=False, drop_row=False, break_probe=False,
           other_first=False):
    report = {'stages': {}}
    cycle = 'engine-link1'
    condition = sh('git', '-C', str(research), 'rev-parse', 'HEAD').stdout.strip()
    lib_rev = lib_rev or sh('git', '-C', str(library), 'rev-parse', 'HEAD').stdout.strip()
    report.update(research_head=condition, library_revision=lib_rev, python=sys.version.split()[0])
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        try:
            st = stage_probe(research, d)
            if break_probe:
                # Stage A control (CLAUDE #586 "Stage A has no control"): the
                # receipted command itself fails, so A must stop with exit != 0.
                (st / 'probe.py').write_text('raise SystemExit(7)\n')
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
            report['kernel_on_tampered_receipt'] = {'exit': krc, 'status': kout.get('status'),
                'receipt_status': krec.get('status'), 'needs_reconciliation': krec.get('needs_reconciliation')}
            # Codex review of #568, P2-2: the second guard is asserted, not just printed.
            report['kernel_refused'] = (krc != 0 and kout.get('status') == 'RECONCILE_COMMAND_RECEIPTS'
                                        and krec.get('status') == 'UNVERIFIED'
                                        and krec.get('needs_reconciliation') is True)
        if flip or drop_row:
            raw = (dest / 'stdout.bin').read_bytes()
            if flip:
                fake = raw.replace(b'"observed": "UNVERIFIED"', b'"observed": "PASS"', 1)
            else:
                # Codex's reproduction: drop the complete-scenario 'unverified' row.
                keep = [l for l in raw.split(b'\n') if not (b'"scenario": "complete"' in l
                        and b'unverified' in l and l.startswith(b'{"expected"'))]
                fake = b'\n'.join(keep)
            assert fake != raw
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
        rc, out = stage_cd_decision(research, library, d, cycle, condition, a['receipt_sha256'], lib_rev,
                                    other_first=other_first)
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
        # HORUS on Research #130 (8089998381): query_source was a literal beside the query, so it would
        # keep saying DESIGNER_FIXED after a layer started writing the query. Derive it from the query the
        # ledger actually sent and the query the Library actually answered; anything else is UNKNOWN,
        # and an unknown source makes stage D UNVERIFIED instead of a pass.
        query_source = query_provenance(d / 'decision-input.json', exp)
        report['stages']['D'] = {'ok': exp.get('status') == 'LEXICAL_CANDIDATES' and bool(cards)
                                 and exp.get('library_revision') == lib_rev and query_source == 'DESIGNER_FIXED',
                                 'status': exp.get('status'), 'reason': exp.get('reason'),
                                 'cards': cards, 'applicability': (out.get('experience_applicability') or {}).get('status'),
                                 # Owner lessons 2026-12-26 (KOP #959 8085455850 / 8085752959): stage D proves the
                                 # retrieval layer answers a query, not that the query is the one a seat would write
                                 # or that any card fits. Say so in the report instead of letting ENGINE=RUNS imply it.
                                 # relevance stays a constant on purpose: no stage of this path judges fit.
                                 'query': exp.get('query'), 'query_source': query_source,
                                 'relevance': 'NOT_JUDGED'}
        if not report['stages']['D']['ok']:
            return (2 if query_source == 'UNKNOWN' else 1), 'D', report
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
                                     ('one flipped observation', {'flip': True}, 'B'),
                                     ('one observation missing', {'drop_row': True}, 'B'),
                                     ('receipted command fails', {'break_probe': True}, 'A'),
                                     ('decision names another task', {'other_first': True}, 'C')]:
            crc, cstage, crep = engine(research, library, **kw)
            caught = crc == 1 and cstage == want_stage
            if 'tamper' in kw:
                caught = caught and crep.get('kernel_refused') is True
            order = 'ABCD'
            if caught:
                label = 'CAUGHT'
            elif crc == 2:
                # HORUS on Research #130 (8097074687): on a shallow clone stage A cannot run, and every
                # control read NOT CAUGHT as if it had fired and missed. A control that never ran says so.
                label = 'NOT RUN (engine UNVERIFIED at %s)' % cstage
            elif crc == 1 and cstage and order.index(cstage) < order.index(want_stage):
                # CLAUDE #586 IMPROVE: a serial chain that stops before the target
                # is not a control that failed to fire; say which one it is.
                label = 'STOPPED EARLIER at %s (target %s not reached)' % (cstage, want_stage)
            else:
                label = 'NOT CAUGHT'
            print('CONTROL %-30s -> rc %d stage %s %s' % (name, crc, cstage, label))
            if not caught:
                bad.append(name)
        if bad and rc == 0:
            rc, verdict = 1, 'ENGINE=RUNS but controls not discriminating: %s' % ', '.join(bad)
    print(verdict)
    if rc == 2 and stage == 'A' and sh('git', '-C', str(research), 'rev-parse',
                                       '--is-shallow-repository').stdout.strip() == 'true':
        print('HINT: the Research checkout is shallow; the pinned checker needs full history '
              '(git -C %s fetch --unshallow origin), then rerun.' % research)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
