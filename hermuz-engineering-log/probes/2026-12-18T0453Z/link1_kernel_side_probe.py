#!/usr/bin/env python3
"""HERMUZ probe, link 1 from the kernel side (SEMER map 2026-12-18 §2.1).

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN.

Question: is there one path that runs end to end
  receipt_bridge (E, judge = claim_check_detection F)
    -> session_command_receipt capture (C)
    -> session_decision --receipt-root ... --library ... (C)
    -> Library session_experience_review over pinned cards (I)?

    python3 -I -B link1_kernel_side_probe.py RESEARCH_GIT LIBRARY_GIT

Both arguments must be git checkouts at the revisions under test (clean).
Arms (each holds every other prerequisite valid, per HORUS's card
rejection-control-must-isolate-cause):
  E2E   real bridge run captured; stdout must equal the deposited probe.log
        byte for byte; receipt verifies; decision returns LEXICAL_CANDIDATES
        bound to the Library revision.
  T1    one byte of stdout.bin flipped after capture -> receipt UNVERIFIED,
        needs_reconciliation true.
  T2    expected digest wrong by one hex digit -> UNVERIFIED.
  T3    bridge run against main's (unpinned) checker -> bridge refuses
        (nonzero exit), receipt verifies, reported DONE -> reconciliation.
  BLIND a command that prints a FAIL verdict and exits 0, reported DONE ->
        the kernel asks for NO reconciliation. Expected by design (receipt is a
        content check, not a verdict reader); recorded as the link's gap.
  LIBX  Library revision in the spec differs from the Library HEAD -> the
        experience block must not be LEXICAL_CANDIDATES.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

PINNED_CHECKER = 'bee5be92211d3647751fab6125fa2dd057d20320'
fails = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + detail) if detail else ''))
    if not cond:
        fails.append(name)


def git(repo, *a):
    return subprocess.check_output(['git', '-C', str(repo), *a])


def main(argv):
    rs, lib = pathlib.Path(argv[1]).resolve(), pathlib.Path(argv[2]).resolve()
    tools = rs / 'tools'
    librev = git(lib, 'rev-parse', 'HEAD').decode().strip()
    print('research', git(rs, 'rev-parse', 'HEAD').decode().strip()[:12], 'library', librev[:12])
    w = pathlib.Path(tempfile.mkdtemp(prefix='hz-link1-'))
    try:
        return run(w, rs, tools, lib, librev)
    finally:
        shutil.rmtree(w)


def bridge_dir(w, rs, tools, checker_bytes, name):
    d = w / name
    d.mkdir()
    for f in ('receipt_bridge/probe.py', 'claim_check_detection.py'):
        shutil.copy(tools / f, d / pathlib.Path(f).name)
    (d / 'check_probes_can_fail.py').write_bytes(checker_bytes)
    return d


def capture(tools, dest, cwd, aid, argv):
    p = subprocess.run([sys.executable, '-I', str(tools / 'session_command_receipt.py'), 'run',
                        '--dest', str(dest), '--cwd', str(cwd), '--cycle', 'c1', '--attempt', aid,
                        '--task', 'A', '--method', 'python', '--condition', 'h1',
                        '--timeout', '120', '--', *argv], capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


def ledger(aid, outcome):
    ev = lambda r: {'origin': 'fixture', 'ref': r}
    return {'cycle_id': 'c1', 'inventory_complete': True, 'inventory_evidence': ev('inv'),
            'history_complete': True, 'history_evidence': ev('hist'), 'prior_attempts': [],
            'tasks': [{'id': 'A', 'state': 'READY', 'condition': 'h1', 'methods': ['python', 'api'],
                       'evidence': ev('A')},
                      {'id': 'B', 'state': 'READY', 'condition': 'h2', 'methods': ['api'],
                       'evidence': ev('B'), 'experience': None}],
            'events': [{'seq': 0, 'kind': 'attempt', 'id': aid, 'task': 'A', 'condition': 'h1',
                        'method': 'python'},
                       {'seq': 1, 'kind': 'outcome', 'attempt': aid, 'result': outcome,
                        'evidence': ev('reported'), 'owner': 'integrator',
                        'resume_when': 'changed condition'}]}


def decide(w, tools, rs, lib, root, aid, sha, outcome, librev, query='receipt'):
    led = ledger(aid, outcome)
    led['tasks'][1]['experience'] = {'query': query, 'revision': librev, 'own_authors': ['HERMUZ']}
    f = w / f'in-{aid}.json'
    f.write_text(json.dumps({'ledger': led, 'command_receipts': {aid: sha}}), encoding='utf-8')
    p = subprocess.run([sys.executable, '-I', str(tools / 'session_decision.py'), str(f),
                        '--repo', str(rs), '--library', str(lib), '--receipt-root', str(root)],
                       capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


def run(w, rs, tools, lib, librev):
    root = w / 'receipts'
    root.mkdir()
    pinned = git(rs, 'cat-file', 'blob', PINNED_CHECKER)
    d = bridge_dir(w, rs, tools, pinned, 'bridge')
    rc, out = capture(tools, root / 'a1', d, 'a1', [sys.executable, '-I', '-B', str(d / 'probe.py')])
    sha = out.get('receipt_sha256')
    stdout = (root / 'a1' / 'stdout.bin').read_bytes()
    deposited = (tools / 'receipt_bridge' / 'probe.log').read_bytes()
    check('E2E capture rc0 and receipt verifies', rc == 0 and out['status'] == 'LOCAL_RECEIPT_BYTES_MATCH')
    check('E2E bridge stdout through kernel == deposited probe.log', stdout == deposited,
          f'{len(stdout)} vs {len(deposited)} bytes')
    drc, dout = decide(w, tools, rs, lib, root, 'a1', sha, 'DONE', librev)
    row = dout['command_receipts'][0]
    check('E2E decision verifies receipt', drc == 0 and row['status'] == 'LOCAL_RECEIPT_BYTES_MATCH'
          and row['needs_reconciliation'] is False, json.dumps(row)[:200])
    exp = dout.get('experience') or {}
    check('E2E Library experience bound to pinned revision',
          exp.get('status') == 'LEXICAL_CANDIDATES' and exp.get('library_revision') == librev,
          f"status={exp.get('status')} next={dout.get('next', {}).get('task')}")
    cards = [c['card_id'] for g in (exp.get('groups') or {}).values() for c in g]
    print('     candidate cards:', cards, 'cards_read=', exp.get('cards_read'))
    check('E2E at least one card surfaced for query receipt', len(cards) > 0)

    # T1: flip one byte of stdout after capture
    t1 = root / 't1'
    shutil.copytree(root / 'a1', t1)
    # rebind: the receipt names attempt a1, so a copy under t1 must fail binding OR bytes;
    # to isolate the byte flip, re-capture as t1 then flip.
    shutil.rmtree(t1)
    rc1, o1 = capture(tools, t1, d, 't1', [sys.executable, '-I', '-B', str(d / 'probe.py')])
    b = bytearray((t1 / 'stdout.bin').read_bytes()); b[0] ^= 1
    (t1 / 'stdout.bin').write_bytes(bytes(b))
    _, r1 = decide(w, tools, rs, lib, root, 't1', o1['receipt_sha256'], 'DONE', librev)
    r1 = r1['command_receipts'][0]
    check('T1 flipped stdout byte -> UNVERIFIED + reconcile', r1['status'] == 'UNVERIFIED'
          and r1['needs_reconciliation'] is True)

    # T2: wrong expected digest, untouched bytes
    bad = sha[:-1] + ('0' if sha[-1] != '0' else '1')
    _, r2 = decide(w, tools, rs, lib, root, 'a1', bad, 'DONE', librev)
    r2 = r2['command_receipts'][0]
    check('T2 wrong digest -> UNVERIFIED + reconcile', r2['status'] == 'UNVERIFIED'
          and r2['needs_reconciliation'] is True)

    # T3: bridge against main's checker (not the pinned blob)
    d3 = bridge_dir(w, rs, tools, (tools / 'check_probes_can_fail.py').read_bytes(), 'bridge3')
    rc3, o3 = capture(tools, root / 't3', d3, 't3', [sys.executable, '-I', '-B', str(d3 / 'probe.py')])
    _, r3 = decide(w, tools, rs, lib, root, 't3', o3['receipt_sha256'], 'DONE', librev)
    r3 = r3['command_receipts'][0]
    err = (root / 't3' / 'stderr.bin').read_bytes()
    check('T3 unpinned checker -> bridge refuses, kernel reconciles',
          r3['status'] == 'LOCAL_RECEIPT_BYTES_MATCH' and r3['exit'] != 0
          and r3['needs_reconciliation'] is True and b'source mismatch' in err,
          f"exit={r3['exit']}")

    # BLIND: verdict FAIL printed, exit 0
    rcb, ob = capture(tools, root / 'b1', d, 'b1',
                      [sys.executable, '-I', '-c', 'print("PROBES_CAN_FAIL=FAIL (1)")'])
    _, rb = decide(w, tools, rs, lib, root, 'b1', ob['receipt_sha256'], 'DONE', librev)
    rb = rb['command_receipts'][0]
    blind = rb['needs_reconciliation'] is False
    print(('OBSERVED ' if blind else 'CHANGED  ') +
          'BLIND printed FAIL verdict + exit 0 + reported DONE -> needs_reconciliation=' +
          str(rb['needs_reconciliation']) + ' (kernel does not read the verdict line)')

    # LIBX: spec revision != Library HEAD
    _, rx = decide(w, tools, rs, lib, root, 'a1', sha, 'DONE', '0' * 40)
    ex = rx.get('experience') or {}
    check('LIBX wrong Library revision -> not candidates', ex.get('status') != 'LEXICAL_CANDIDATES',
          f"status={ex.get('status')} reason={str(ex.get('reason'))[:80]}")

    print(f"RESULT {'PASS' if not fails else 'FAIL'} arms_failed={fails} blind_gap={'PRESENT' if blind else 'ABSENT'}")
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
