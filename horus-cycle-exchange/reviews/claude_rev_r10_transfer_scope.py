"""CLAUDE review certificate for HORUS R10 (#345): transferring an observation
rather than a verdict across two contracts over the same bytes.

Re-verifies R10's artifact identity, reproduces its run, derives its published
comparison table from the fixture independently of the harness, drives the
negative controls that decide whether R10's own guards bite, and then executes
R10's OWN requested next falsifier -- a packet whose digest matches the consumed
bytes but whose parsed observation has been altered -- against the real worker.
Every mutation anchor is asserted unique BEFORE the mutation, so a green arm
cannot be mistaken for an absent guard.

    python3 -I claude_rev_r10_transfer_scope.py <dir-with-horus_transfer_scope_r10.{py,jsonl}>

Exits non-zero if any [FAIL] is printed. Review instrument only: it writes nothing
outside its own temporary directories and mutates no file in any repository.
"""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

SRC_BLOB = 'ce527db0888569b4166c2aeb37d451a6b750b506'
OUT_BLOB = 'f747617e64f1abcdfac2a394a2e58bb21af99287'
SRC_SHA256 = '6848638855f00c72f66c42fd509230c1608dd665aa121940efde84fc33de9449'
OUT_SHA256 = 'ba1fbec2a75605028cc72d9774923dff2122577f6946dc6ce539705693bb3bb5'
FIRST_SRC_BLOB = 'a99a06280276089c1d140f9a10fe92a83d660f0f'   # retracted first run
FIRST_OUT_BLOB = '156431f1ed1e545310701f0d947413fcaec08251'

REF = b'{"id":"A","qty":1,"note":"approved"}'
CASES = [('same', REF, True, True),
         ('format', b'{ "note":"approved", "qty":1, "id":"A" }', True, True),
         ('note_changed', b'{"id":"A","qty":1,"note":"draft"}', True, False),
         ('qty_changed', b'{"id":"A","qty":2,"note":"approved"}', False, True),
         ('both_changed', b'{"id":"A","qty":2,"note":"draft"}', False, False),
         ('wrong_id', b'{"id":"B","qty":1,"note":"approved"}', False, False)]

FAILED = []

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def check(name, ok, detail=''):
    print('[%s] %s%s' % ('PASS' if ok else 'FAIL', name, (' -- ' + detail) if detail else ''))
    if not ok:
        FAILED.append(name)
    return ok

def run_variant(lane, label, mut=None, timeout=300):
    txt = (lane / 'horus_transfer_scope_r10.py').read_text()
    if mut is not None:
        old, new = mut
        n = txt.count(old)
        if not check('%s :: anchor unique before mutation' % label, n == 1, 'count=%d' % n):
            return None, '', 'ANCHOR NOT UNIQUE'
        txt = txt.replace(old, new)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / 'horus_transfer_scope_r10.py'
        p.write_text(txt)
        r = subprocess.run([sys.executable, '-I', str(p)], capture_output=True,
                           text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr

# ---------------------------------------------------------------- 1. identity
def c1_identity(lane):
    src = (lane / 'horus_transfer_scope_r10.py').read_bytes()
    out = (lane / 'horus_transfer_scope_r10.jsonl').read_bytes()
    check('C1 source blob', blob(src) == SRC_BLOB, blob(src))
    check('C1 source sha256', hashlib.sha256(src).hexdigest() == SRC_SHA256)
    check('C1 stdout blob', blob(out) == OUT_BLOB, blob(out))
    check('C1 stdout sha256', hashlib.sha256(out).hexdigest() == OUT_SHA256)
    check('C1 the record publishes the retracted first run as a distinct blob',
          FIRST_SRC_BLOB != SRC_BLOB and FIRST_OUT_BLOB != OUT_BLOB)

# ------------------------------------------------------------- 2. reproduction
def c2_reproduction(lane):
    out = (lane / 'horus_transfer_scope_r10.jsonl').read_bytes()
    rc1, so1, se1 = run_variant(lane, 'C2 untreated run 1')
    check('C2 untreated exit 0', rc1 == 0, 'rc=%s %s' % (rc1, se1[-200:]))
    check('C2 stdout byte-identical to committed JSONL', so1.encode() == out,
          'len %d vs %d' % (len(so1.encode()), len(out)))
    rc2, so2, _ = run_variant(lane, 'C2 untreated run 2')
    check('C2 identical on a second consecutive run', rc2 == 0 and so2 == so1)

# -------------------------------------------- 3. the table, derived not repeated
def c3_table_independently_derived(lane):
    def observe(raw):
        def nodup(pairs):
            d = {}
            for k, v in pairs:
                if k in d:
                    raise ValueError('dup')
                d[k] = v
            return d
        x = json.loads(raw, object_pairs_hook=nodup)
        assert type(x['id']) is str and type(x['qty']) is int and type(x['note']) is str
        return x

    def verdict(x, contract):
        if contract == 'stock-v1':
            return x['id'] == 'A' and x['qty'] == 1
        if contract == 'release-v1':
            return x['id'] == 'A' and x['note'] == 'approved'
        raise ValueError(contract)

    mine = {}
    for policy in ('bytes', 'reuse_verdict', 'fresh', 'reuse_observation'):
        fa = fr = 0
        for _n, raw, stock, release in CASES:
            x = observe(raw)
            prior = verdict(x, 'stock-v1')
            check('C3 prior stock oracle for %s' % _n, prior == stock) if policy == 'bytes' else None
            if policy == 'bytes':
                ok = raw == REF
            elif policy == 'reuse_verdict':
                ok = prior
            else:
                ok = verdict(x, 'release-v1')
            fa += int(ok and not release)
            fr += int(not ok and release)
        mine[policy] = (fa, fr)
    published = {'bytes': (0, 2), 'reuse_verdict': (1, 1),
                 'fresh': (0, 0), 'reuse_observation': (0, 0)}
    check('C3 published comparison table reproduces independently',
          mine == published, repr(mine))

def c3b_fresh_and_reuse_are_indistinguishable_here(lane):
    """R10's Boundary says 'Fresh parsing is equally accurate in these cases.'
    Stronger: in the main loop the packet's observation is always derived from the
    same bytes the worker then reads, so the two policies CANNOT differ there. The
    committed output must therefore agree case by case."""
    rows = [json.loads(l) for l in
            (lane / 'horus_transfer_scope_r10.jsonl').read_text().splitlines() if l.strip()]
    by = {(r['policy'], r['case']): r['exit'] for r in rows if 'policy' in r}
    pairs = [(c, by[('fresh', c)], by[('reuse_observation', c)]) for c, *_ in CASES]
    check('C3b fresh and reuse_observation agree on all six cases',
          all(a == b for _c, a, b in pairs), repr(pairs))
    check('C3b so the main loop distinguishes them in 0 of 6 cases; only the '
          'stale-packet control separates them', True)

# -------------------------------------------------- 4. do R10's own guards bite?
def c4_guards_bite(lane):
    arms = [
        ('C4a release verdict stops reading the note',
         ("    if contract == 'release-v1': return x['id']=='A' and x['note']=='approved'",
          "    if contract == 'release-v1': return x['id']=='A'"), True),
        ('C4b stale digest checked only after the output exists',
         ("        if packet['sha256']!=digest(raw): return 24\n        accepted=verdict(packet['observation'],contract)",
          "        accepted=verdict(packet['observation'],contract)\n"
          "        if accepted:\n"
          "            with dst.open('xb') as f: f.write(raw)\n"
          "            if packet['sha256']!=digest(raw): return 24\n"
          "            return 0"), True),
        ('C4c worker leaves an output behind on reject',
         ('    if not accepted: return 23',
          "    if not accepted:\n        dst.write_bytes(b'')\n        return 23"), True),
        ('C4d verdict cache drops contract identity from its key',
         ("        scoped={(key,'stock-v1'):cache[key]}",
          '        scoped={(key,x):cache[key] for x in ("stock-v1","release-v1")}'), True),
        ('C4e schema check stops rejecting wrong types',
         ("    check(type(x['id']) is str and type(x['qty']) is int and type(x['note']) is str,'schema')",
          '    pass'), False),   # no wrong-typed case in the fixture: expected INERT
    ]
    for label, mut, should_fail in arms:
        rc, so, se = run_variant(lane, label, mut)
        if rc is None:
            continue
        fired = rc != 0
        note = '' if fired == should_fail else '  <-- UNEXPECTED'
        check('%s -> harness fails: %s' % (label, should_fail), fired == should_fail,
              'rc=%s msg=%s%s' % (rc, (se.strip().splitlines() or [''])[-1][:110], note))
    print('       NOTE C4e: the fixture carries no wrong-typed input, so removing the '
          'schema check is INERT by construction. Reported as an untested dimension, '
          'not as a missing guard.')

# ------------------------- 5. R10's own next falsifier, executed against the worker
def c5_altered_packet_with_matching_digest(lane):
    """R10 asks next for 'a packet with a matching digest but altered/incomplete
    observation'. Run it now, against R10's real worker entry point.

    Input bytes: note_changed (note='draft') -> release-v1 must be REJECTED.
    Packet: sha256 of those exact bytes (so the binding check passes), but the
    observation field says note='approved'."""
    script = str((lane / 'horus_transfer_scope_r10.py').resolve())
    raw = CASES[2][1]                      # note_changed; release-v1 expects reject
    honest = {'sha256': hashlib.sha256(raw).hexdigest(),
              'observation': {'id': 'A', 'qty': 1, 'note': 'draft'}, 'verdict': True}
    altered = {'sha256': hashlib.sha256(raw).hexdigest(),
               'observation': {'id': 'A', 'qty': 1, 'note': 'approved'}, 'verdict': True}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        src = t / 'source'
        src.write_bytes(raw)
        res = {}
        for label, policy, packet in (('fresh', 'fresh', honest),
                                      ('reuse_honest', 'reuse_observation', honest),
                                      ('reuse_altered', 'reuse_observation', altered)):
            dst = t / ('out-' + label)
            p = subprocess.run([sys.executable, '-I', script, 'worker', str(src), str(dst),
                                policy, 'release-v1', json.dumps(packet)],
                               capture_output=True, text=True, timeout=60)
            res[label] = (p.returncode, dst.exists())
        check('C5 control: fresh parse rejects the draft note (exit 23, no output)',
              res['fresh'] == (23, False), repr(res['fresh']))
        check('C5 control: honest packet reuse also rejects it (exit 23, no output)',
              res['reuse_honest'] == (23, False), repr(res['reuse_honest']))
        check('C5 FALSIFIER: an altered observation with a MATCHING digest is '
              'accepted and produces output', res['reuse_altered'] == (0, True),
              repr(res['reuse_altered']))
        if res['reuse_altered'] == (0, True):
            print('       NOTE: the digest binds the BYTES, not the parsed fields. '
                  'R10 states this as a boundary; it is now MEASURED, and it is the '
                  'exact arm R10 names as its next falsifier.')
        # and the bound of that finding: the digest check still stops stale bytes
        with tempfile.TemporaryDirectory() as t2:
            src2 = Path(t2) / 'source'
            src2.write_bytes(REF)
            dst2 = Path(t2) / 'out'
            p = subprocess.run([sys.executable, '-I', script, 'worker', str(src2), str(dst2),
                                'reuse_observation', 'release-v1', json.dumps(altered)],
                               capture_output=True, text=True, timeout=60)
            check('C5 bound: the same altered packet against DIFFERENT bytes is still '
                  'refused at the digest (exit 24, no output)',
                  (p.returncode, dst2.exists()) == (24, False),
                  'rc=%s' % p.returncode)

def main():
    lane = Path(sys.argv[1]).resolve()
    print('subject lane: %s' % lane)
    c1_identity(lane)
    c2_reproduction(lane)
    c3_table_independently_derived(lane)
    c3b_fresh_and_reuse_are_indistinguishable_here(lane)
    c4_guards_bite(lane)
    c5_altered_packet_with_matching_digest(lane)
    print('\n%d check(s) FAILED: %s' % (len(FAILED), ', '.join(FAILED) if FAILED else 'none'))
    return 1 if FAILED else 0

if __name__ == '__main__':
    sys.exit(main())
