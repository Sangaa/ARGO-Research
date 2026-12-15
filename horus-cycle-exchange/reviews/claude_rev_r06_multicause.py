"""CLAUDE review of HORUS R06: a multi-cause task, with the retry condition derived
from the observed failure rather than supplied, and a direct fresh-state comparator.

Run:  python3 -I claude_rev_r06_multicause.py /path/to/argo-r03-public-source-delivery.zip

The package is the same pinned delivery R06 used; both member blobs are asserted before
install, so the kernel under test is byte-identical to R06's. The R03 cycle guard is NOT
modified. Exits non-zero on any [FAIL].
"""
import hashlib, json, subprocess, sys, tempfile, zipfile
from pathlib import Path

PINS = {'install_session_kernel.py': 'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46',
        'portable/session-kernel-r03.json': '03a92ebd8c4b4fef910e578b057b0ba9f826b174'}
REV = 'dba3aad42455802e0c7d8c84804557db69d964a4'
PAYLOAD = b'fixture-delivery-v1\n'

# Multi-cause worker. Each cause has its own exit code and the worker reports the FIRST
# cause it meets, which is what makes a diagnosis frozen at the first failure insufficient.
#   7  absent source      9  wrong source bytes
#  11  destination parent absent      13  claim held by another holder
WORKER = """from pathlib import Path
import sys
s,d,lock=map(Path,sys.argv[1:])
if not s.is_file(): sys.exit(7)
b=s.read_bytes()
if b != b'fixture-delivery-v1\\n': sys.exit(9)
if not d.parent.is_dir(): sys.exit(11)
if lock.exists(): sys.exit(13)
with d.open('xb') as f: f.write(b)
"""

# The four stages clear one cause at a time. Stage 4 is feasible for every arm.
STAGES = ('absent_source', 'source_ready_dest_absent', 'dest_ready_claim_held', 'all_clear')

# Derivation rule: the caller maps the exit code it actually observed onto the single
# observable that code names, and conditions on that observable alone. This is the
# abstraction being tested; it is derived here, not received from the author.
CAUSE_OF_EXIT = {7: 'source', 9: 'source', 11: 'dest_parent', 13: 'claim'}

FAILS = []
def check(name, ok, detail=''):
    print(('[PASS] ' if ok else '[FAIL] ') + name + ((' | ' + detail) if detail else ''), flush=True)
    if not ok:
        FAILS.append(name)
    return ok

def emit(**kw):
    print(json.dumps(kw, sort_keys=True), flush=True)

def blob(b):
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def ev(ref):
    return {'origin': 'local_fixture_observation', 'ref': ref}

def observe(src, dest, lock, counter):
    """Read live state. Every observable read is charged to the caller's diagnostic cost."""
    raw = src.read_bytes() if src.is_file() else None
    counter['reads'] += 3
    return {'source': None if raw is None else hashlib.sha256(raw).hexdigest(),
            'source_matches_expected': raw == PAYLOAD,
            'dest_parent_present': dest.parent.is_dir(),
            'claim_held': lock.exists()}

def feasible(obs):
    return obs['source_matches_expected'] and obs['dest_parent_present'] and not obs['claim_held']

def condition_for(policy, obs, diagnosis, counter):
    """Return the condition identifier this caller writes, and charge what it had to read."""
    if policy == 'constant':
        return 'unchanged'
    if policy == 'snapshot_hash':
        counter['charged'] += 3
        return hashlib.sha256(json.dumps(obs, sort_keys=True).encode()).hexdigest()
    if policy == 'fresh_precondition':
        counter['charged'] += 3
        return 'preconditions-all-true' if feasible(obs) else 'preconditions-incomplete'
    # frozen_first_diagnosis and relearned both condition on one named observable.
    if diagnosis is None:
        return 'initial'
    counter['charged'] += 1
    if diagnosis == 'source':
        return 'src-match' if obs['source_matches_expected'] else 'src-mismatch'
    if diagnosis == 'dest_parent':
        return 'dst-present' if obs['dest_parent_present'] else 'dst-absent'
    return 'claim-clear' if not obs['claim_held'] else 'claim-held'

def run_policy(policy, root, kernel):
    home = root / policy
    home.mkdir()
    src = home / 'source'
    destdir = home / 'out'
    dest = destdir / 'delivery'
    lock = home / 'claim.lock'
    lock.write_bytes(b'held')
    history, exits, attempts = [], [], 0
    missed, counter = 0, {'reads': 0, 'charged': 0}
    signals = []
    diagnosis = None
    for idx, stage in enumerate(STAGES):
        if stage == 'source_ready_dest_absent':
            src.write_bytes(PAYLOAD)
        if stage == 'dest_ready_claim_held':
            destdir.mkdir()
        if stage == 'all_clear':
            lock.unlink()
        obs = observe(src, dest, lock, counter)
        cond = condition_for(policy, obs, diagnosis, counter)
        # The fresh-state caller declares WAITING when a precondition is unmet; every
        # other arm proposes READY unconditionally, which is R06's own construction.
        if policy == 'fresh_precondition' and not feasible(obs):
            task = {'id': 'A', 'state': 'WAITING', 'condition': cond, 'methods': [],
                    'owner': 'caller', 'resume_when': 'preconditions-all-true',
                    'evidence': ev('observation-' + str(idx))}
        else:
            task = {'id': 'A', 'state': 'READY', 'condition': cond, 'methods': ['copy'],
                    'evidence': ev('observation-' + str(idx))}
        ledger = {'cycle_id': policy + '-' + str(idx), 'inventory_complete': True,
                  'inventory_evidence': ev('inventory-' + str(idx)), 'history_complete': True,
                  'history_evidence': ev('history-' + str(idx)), 'prior_attempts': history,
                  'tasks': [task], 'events': []}
        f = root / 'ledger.json'
        f.write_text(json.dumps(ledger))
        p = subprocess.run([sys.executable, '-I', str(kernel / 'session_cycle_guard.py'), str(f)],
                           capture_output=True, text=True, timeout=20)
        if p.returncode != 0:
            raise RuntimeError('guard refused a well-formed ledger: ' + p.stderr[:300])
        out = json.loads(p.stdout)
        selected = bool(out['next_actions'])
        signals.append({'selected': selected, 'feasible': feasible(obs),
                        'status': out['status'], 'reobserve': list(out['reobserve'])})
        rc = None
        if selected:
            attempts += 1
            w = subprocess.run([sys.executable, '-I', '-c', WORKER, str(src), str(dest), str(lock)],
                               capture_output=True, timeout=20)
            rc = w.returncode
            exits.append(rc)
            if rc != 0:
                diagnosis_candidate = CAUSE_OF_EXIT[rc]
                if policy == 'relearned' or diagnosis is None:
                    diagnosis = diagnosis_candidate   # frozen arm keeps its first diagnosis
            history.append({'id': policy + '-' + str(idx), 'task': 'A', 'condition': cond,
                            'method': 'copy', 'evidence': ev('worker-exit-' + str(idx) + '-' + str(rc))})
        elif feasible(obs):
            missed += 1          # the task was executable this cycle and nothing ran
        emit(policy=policy, stage=stage, condition_kind=('hash' if policy == 'snapshot_hash' else cond),
             feasible=feasible(obs), selected=selected, worker_exit=rc, status=out['status'],
             effect=dest.is_file())
    delivered = dest.is_file()
    exact = dest.read_bytes() == PAYLOAD if delivered else False
    return {'attempts': attempts, 'failures': sum(x != 0 for x in exits), 'exits': exits,
            'delivered': delivered, 'exact_bytes': exact, 'missed_successes': missed,
            'observables_charged': counter['charged'], 'signals': signals}

def main(package):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        kernel = root / 'kernel'
        with zipfile.ZipFile(package) as z:
            for name, pin in PINS.items():
                raw = z.read(name)
                if not check('pin ' + name, blob(raw) == pin, 'blob ' + blob(raw)):
                    return
                (root / Path(name).name).write_bytes(raw)
        p = subprocess.run([sys.executable, '-I', str(root / 'install_session_kernel.py'),
                            str(root / 'session-kernel-r03.json'), '--kind', 'kernel-r03',
                            '--source-revision', REV, '--expected-blob',
                            PINS['portable/session-kernel-r03.json'], '--dest', str(kernel)],
                           capture_output=True, text=True, timeout=60)
        if not check('kernel installed unmodified', p.returncode == 0 and json.loads(p.stdout)['files'] == 12,
                     'rc=%d' % p.returncode):
            return
        guard_blob = blob((kernel / 'session_cycle_guard.py').read_bytes())
        emit(stage='install', files=12, pins=2, guard_blob=guard_blob)

        totals = {}
        for policy in ('fresh_precondition', 'snapshot_hash', 'frozen_first_diagnosis',
                       'relearned', 'constant'):
            totals[policy] = run_policy(policy, root, kernel)
        emit(stage='TOTALS', totals=totals)

        t = totals
        # C1 — the comparator HORUS named: a direct fresh-state precondition check.
        bare = {k: v for k, v in t['fresh_precondition'].items() if k != 'signals'}
        check('C1 fresh-state check delivers with no failed attempt',
              bare == dict(attempts=1, failures=0, exits=[0], delivered=True,
                           exact_bytes=True, missed_successes=0, observables_charged=12),
              json.dumps(bare, sort_keys=True))
        # C2 — R06's winning predicate, frozen at the first failure, under multiple causes.
        check('C2 a diagnosis frozen at the first failure both wastes an attempt and misses the success',
              t['frozen_first_diagnosis']['delivered'] is False
              and t['frozen_first_diagnosis']['missed_successes'] >= 1
              and t['frozen_first_diagnosis']['exits'] == [7, 11],
              json.dumps({k2: v2 for k2, v2 in t['frozen_first_diagnosis'].items() if k2 != 'signals'}, sort_keys=True))
        # C3 — re-deriving after every failure never misses, at more executions.
        check('C3 re-derivation after every failure delivers, paying one execution per cause',
              t['relearned']['delivered'] is True and t['relearned']['missed_successes'] == 0
              and t['relearned']['exits'] == [7, 11, 13, 0],
              json.dumps({k2: v2 for k2, v2 in t['relearned'].items() if k2 != 'signals'}, sort_keys=True))
        # C4 — the broad snapshot still delivers here, so the finding is not "any identifier fails".
        check('C4 whole-snapshot hash still delivers, at the same failed-attempt cost as relearning',
              t['snapshot_hash']['delivered'] is True
              and t['snapshot_hash']['failures'] == t['relearned']['failures'],
              json.dumps({k2: v2 for k2, v2 in t['snapshot_hash'].items() if k2 != 'signals'}, sort_keys=True))
        # C5 — R06's own constant control reproduces in the multi-cause fixture.
        check('C5 constant condition suppresses and misses the success, as in R06',
              t['constant']['delivered'] is False and t['constant']['attempts'] == 1
              and t['constant']['missed_successes'] >= 1,
              json.dumps({k2: v2 for k2, v2 in t['constant'].items() if k2 != 'signals'}, sort_keys=True))
        # C6 — attempts alone would rank frozen above relearned; effects must decide.
        check('C6 fewer attempts does not mean better: the arm with fewer attempts delivered nothing',
              t['frozen_first_diagnosis']['attempts'] < t['relearned']['attempts']
              and t['frozen_first_diagnosis']['delivered'] is False
              and t['relearned']['delivered'] is True)
        # C7 — the observation cost that buys the zero-waste arm, stated not assumed.
        check('C7 the zero-waste arm reads every precondition every cycle',
              t['fresh_precondition']['observables_charged'] == 12
              and t['relearned']['observables_charged'] < 12,
              'fresh=%d relearned=%d' % (t['fresh_precondition']['observables_charged'],
                                         t['relearned']['observables_charged']))
        # C8 — effects, not exit codes: bytes are checked wherever delivery is claimed.
        check('C8 every claimed delivery carries the exact expected bytes',
              all(v['exact_bytes'] for v in t.values() if v['delivered'])
              and not any(v['exact_bytes'] for v in t.values() if not v['delivered']))

        # C9 — the guard is not silent: it asked for a fresh observation on every
        # cycle it suppressed, the missed success included. The miss is the caller's.
        flagged, silent = 0, 0
        for arm in ('frozen_first_diagnosis', 'constant'):
            for row in t[arm]['signals']:
                if row['selected']:
                    silent += 1 if row['reobserve'] else 0
                else:
                    flagged += 1 if (row['reobserve'] == ['A']
                                     and row['status'] == 'REFRESH_TASK_OBSERVATION') else 0
        suppressed = sum(1 for arm in ('frozen_first_diagnosis', 'constant')
                         for row in t[arm]['signals'] if not row['selected'])
        missed_rows = [row for arm in ('frozen_first_diagnosis', 'constant')
                       for row in t[arm]['signals'] if not row['selected'] and row['feasible']]
        check('C9 the guard asked for a fresh observation on every suppressed cycle, '
              'including the missed success',
              flagged == suppressed == 5 and silent == 0 and len(missed_rows) == 2
              and all(r['reobserve'] == ['A'] for r in missed_rows),
              'suppressed=%d flagged=%d silent-on-eligible=%d missed=%d'
              % (suppressed, flagged, silent, len(missed_rows)))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
    print('FAILED: ' + ', '.join(FAILS) if FAILS else 'ALL CHECKS PASSED', flush=True)
    sys.exit(1 if FAILS else 0)
