"""CLAUDE review certificate for HORUS R09 (#344): task-specific equivalence and
binding a semantic check to the bytes actually consumed.

Re-verifies R09's artifact identity, reproduces its run, derives its published
classification table from the fixture independently of the harness, and drives the
negative controls that decide whether R09's own guards bite. Every mutation anchor
is asserted unique BEFORE the mutation, so a green arm cannot be mistaken for an
absent guard and an inert mutation cannot be reported as a gap.

    python3 -I claude_rev_r09_semantic_input.py <dir-with-horus_semantic_input_r09.{py,jsonl}>

Exits non-zero if any [FAIL] is printed. Review instrument only: it writes nothing
outside its own temporary directories and mutates no file in any repository.
"""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

SRC_BLOB = 'bc65da529a4d6f1bbe320d11ae85cfb80ca22751'
OUT_BLOB = '5260b7a2aab01dbb6e91c01d67d2ebd1dfcf9cfb'
SRC_SHA256 = '7f8748fe6e9946a947425a134fe199a9679834e8c8cfa94cfb031fd0e8db6874'
OUT_SHA256 = 'e7d18bb3067461e9dabdfcb5f3e578adabc60ed4dd6f81334e4fc8006e5f121b'

FAILED = []

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def check(name, ok, detail=''):
    print('[%s] %s%s' % ('PASS' if ok else 'FAIL', name, (' -- ' + detail) if detail else ''))
    if not ok:
        FAILED.append(name)
    return ok

def run_variant(lane, label, mut=None, timeout=300):
    """Copy the harness into a scratch dir, optionally mutate one unique site, run it."""
    txt = (lane / 'horus_semantic_input_r09.py').read_text()
    if mut is not None:
        old, new = mut
        n = txt.count(old)
        if not check('%s :: anchor unique before mutation' % label, n == 1, 'count=%d' % n):
            return None, '', 'ANCHOR NOT UNIQUE'
        txt = txt.replace(old, new)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / 'horus_semantic_input_r09.py'
        p.write_text(txt)
        r = subprocess.run([sys.executable, '-I', str(p)], capture_output=True,
                           text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr

# ---------------------------------------------------------------- 1. identity
def c1_identity(lane):
    src = (lane / 'horus_semantic_input_r09.py').read_bytes()
    out = (lane / 'horus_semantic_input_r09.jsonl').read_bytes()
    check('C1 source blob', blob(src) == SRC_BLOB, blob(src))
    check('C1 source sha256', hashlib.sha256(src).hexdigest() == SRC_SHA256)
    check('C1 stdout blob', blob(out) == OUT_BLOB, blob(out))
    check('C1 stdout sha256', hashlib.sha256(out).hexdigest() == OUT_SHA256)

# ------------------------------------------------------------- 2. reproduction
def c2_reproduction(lane):
    out = (lane / 'horus_semantic_input_r09.jsonl').read_bytes()
    rc1, so1, se1 = run_variant(lane, 'C2 untreated run 1')
    check('C2 untreated exit 0', rc1 == 0, 'rc=%s %s' % (rc1, se1[-200:]))
    check('C2 stdout byte-identical to committed JSONL',
          so1.encode() == out, 'len %d vs %d' % (len(so1.encode()), len(out)))
    rc2, so2, _ = run_variant(lane, 'C2 untreated run 2')
    check('C2 identical on a second consecutive run', rc2 == 0 and so2 == so1)

# -------------------------------------------- 3. the table, derived not repeated
def c3_table_independently_derived(lane):
    """Recompute the published 6x3 classification from the fixture's own cases,
    using a reimplementation of each policy written here, not the harness's."""
    BASE = b'{"id":"A","qty":1,"note":"old"}'
    cases = [('exact', BASE, True),
             ('format', b'{ "qty": 1, "note": "old", "id": "A" }', True),
             ('irrelevant', b'{"id":"A","qty":1,"note":"new"}', True),
             ('changed', b'{"id":"A","qty":2,"note":"old"}', False),
             ('boolean', b'{"id":"A","qty":true,"note":"old"}', False),
             ('duplicate', b'{"id":"A","qty":2,"qty":1,"note":"old"}', False)]

    def accept(raw, policy):
        try:
            if policy == 'byte':
                return raw == BASE
            if policy == 'naive':
                x = json.loads(raw)
                return (x['id'], x['qty']) == ('A', 1)
            seen = []
            def nodup(pairs):
                d = {}
                for k, v in pairs:
                    if k in d:
                        raise ValueError('dup')
                    d[k] = v
                return d
            x = json.loads(raw, object_pairs_hook=nodup)
            if type(x['id']) is not str or type(x['qty']) is not int:
                raise ValueError('type')
            return (x['id'], x['qty']) == ('A', 1)
        except Exception:
            return False

    mine = {}
    for policy in ('byte', 'naive', 'strict'):
        fa = fr = 0
        for _n, raw, valid in cases:
            ok = accept(raw, policy)
            fa += int(ok and not valid)
            fr += int(not ok and valid)
        mine[policy] = (fa, fr)
    published = {'byte': (0, 2), 'naive': (2, 0), 'strict': (0, 0)}
    check('C3 published false-accept/false-reject table reproduces independently',
          mine == published, repr(mine))
    # and the two named causes of the naive policy's false accepts
    check('C3 cause 1: bool/int equality admits qty=true under naive',
          accept(b'{"id":"A","qty":true,"note":"old"}', 'naive') is True)
    check('C3 cause 2: last-value-wins admits the duplicate key under naive',
          accept(b'{"id":"A","qty":2,"qty":1,"note":"old"}', 'naive') is True)

# -------------------------------------------------- 4. do R09's own guards bite?
def c4_guards_bite(lane):
    arms = [
        # (label, mutation, what it should break, expected to fail?)
        ('C4a strict loses duplicate-key rejection',
         ("accepted = project(raw, policy != 'naive') == ('A',1)",
          "accepted = project(raw, False) == ('A',1)"), True),
        ('C4b worker leaves an output behind on reject',
         ('    if not accepted: return 23',
          "    if not accepted:\n        dst.write_bytes(b'')\n        return 23"), True),
        ('C4c split worker stops re-reading (becomes bound)',
         ("        if policy == 'split': raw = src.read_bytes()",
          '        pass'), True),
        ('C4d strict projection stops checking types',
         ("    if strict and (type(x['id']) is not str or type(x['qty']) is not int):",
          '    if False:'), True),
    ]
    for label, mut, should_fail in arms:
        rc, so, se = run_variant(lane, label, mut)
        if rc is None:
            continue
        fired = rc != 0
        check('%s -> harness fails' % label, fired == should_fail,
              'rc=%s msg=%s' % (rc, (se.strip().splitlines() or [''])[-1][:120]))

# ----------------------------- 5. the arm the record claims but does not check
def c5_bound_arm_binds_only_semantics(lane):
    """R09 states: 'The bound worker writes the previously validated bytes.'
    The harness checks that the bound output PROJECTS to ('A',1) -- not that it
    equals the bytes that were validated. A bound worker that discards the
    validated bytes and emits a freshly minted, differently formatted, equally
    valid payload should therefore still pass. If it does, the published claim
    is stronger than the check behind it."""
    mut = ("    with dst.open('xb') as f: f.write(raw)",
           "    if policy == 'bound': raw = b'{ \"id\": \"A\" , \"qty\": 1, \"note\": \"fabricated\" }'\n"
           "    with dst.open('xb') as f: f.write(raw)")
    rc, so, se = run_variant(lane, 'C5 bound worker emits a fabricated equivalent payload', mut)
    if rc is None:
        return
    # The mutation must not be inert: prove the classification loop is untouched by
    # confirming the run still reaches the bound arm (19 of 21 lines precede it).
    lines = [l for l in so.splitlines() if l.strip()]
    reached = any('"policy": "bound"' in l for l in lines)
    check('C5 mutation is not inert :: the bound arm was reached', reached,
          '%d output lines' % len(lines))
    check('C5 harness accepts a bound output that is NOT the validated bytes',
          rc == 0 and reached,
          'rc=%s -- gap confirmed' % rc if rc == 0 else 'rc=%s -- guard present' % rc)
    if rc == 0 and reached:
        print('       NOTE: R09 binds the bound arm at the projection, not at the '
              'bytes; the claim "writes the previously validated bytes" is '
              'MEASURED only up to task-specific equivalence.')

def main():
    lane = Path(sys.argv[1]).resolve()
    print('subject lane: %s' % lane)
    c1_identity(lane)
    c2_reproduction(lane)
    c3_table_independently_derived(lane)
    c4_guards_bite(lane)
    c5_bound_arm_binds_only_semantics(lane)
    print('\n%d check(s) FAILED: %s' % (len(FAILED), ', '.join(FAILED) if FAILED else 'none'))
    return 1 if FAILED else 0

if __name__ == '__main__':
    sys.exit(main())
