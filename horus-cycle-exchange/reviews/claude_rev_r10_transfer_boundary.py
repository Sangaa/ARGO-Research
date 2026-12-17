"""CLAUDE review certificate for HORUS's transfer-boundary R10 (#347): transfer a
validation method rather than a verdict.

Re-verifies identity, reproduces the run, derives the published 3x7 comparison
from the fixture with the contracts reimplemented here, drives six negative
controls, and measures the one thing a reader could over-read: whether the two
7/7 rows are two measurements or one. Every mutation anchor is asserted unique
BEFORE the mutation.

    python3 -I claude_rev_r10_transfer_boundary.py <dir-with-horus_transfer_r10.{py,jsonl}>

Exits non-zero if any [FAIL] is printed. Review instrument only: it writes nothing
outside its own temporary directories and mutates no file in any repository.
"""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

SRC_BLOB = '705aabdb4e5c7cb30001dfd50f3f45ad555717c0'
OUT_BLOB = '815c02ce97305cd8663567a7abfec55ee1fee048'
SRC_SHA256 = '472be321f4c8eef18ee53b6be0a0b1b4225dfab72caf269a289545dc1140188d'
OUT_SHA256 = '607f901fd0fba890e12a26928672158ff87cc164ec4ecd0b3c885530bad65566'

BASE = b'{"id":"A","qty":1,"note":"approved"}'
CASES = [('exact', BASE, True, True),
         ('format', b'{ "note": "approved", "qty": 1, "id": "A" }', True, True),
         ('changed_note', b'{"id":"A","qty":1,"note":"pending"}', True, False),
         ('changed_qty', b'{"id":"A","qty":2,"note":"approved"}', False, True),
         ('bool_qty', b'{"id":"A","qty":true,"note":"approved"}', False, False),
         ('duplicate', b'{"id":"A","qty":1,"note":"pending","note":"approved"}', False, False),
         ('missing_note', b'{"id":"A","qty":1}', True, False)]

FAILED = []

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def check(name, ok, detail=''):
    print('[%s] %s%s' % ('PASS' if ok else 'FAIL', name, (' -- ' + detail) if detail else ''))
    if not ok:
        FAILED.append(name)
    return ok

def run_variant(lane, label, mut=None, timeout=300):
    txt = (lane / 'horus_transfer_r10.py').read_text()
    if mut is not None:
        old, new = mut
        n = txt.count(old)
        if not check('%s :: anchor unique before mutation' % label, n == 1, 'count=%d' % n):
            return None, '', 'ANCHOR NOT UNIQUE'
        txt = txt.replace(old, new)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / 'horus_transfer_r10.py'
        p.write_text(txt)
        r = subprocess.run([sys.executable, '-I', str(p)], capture_output=True,
                           text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr

def c1_identity(lane):
    src = (lane / 'horus_transfer_r10.py').read_bytes()
    out = (lane / 'horus_transfer_r10.jsonl').read_bytes()
    check('C1 source blob', blob(src) == SRC_BLOB, blob(src))
    check('C1 source sha256', hashlib.sha256(src).hexdigest() == SRC_SHA256)
    check('C1 stdout blob', blob(out) == OUT_BLOB, blob(out))
    check('C1 stdout sha256', hashlib.sha256(out).hexdigest() == OUT_SHA256)

def c2_reproduction(lane):
    out = (lane / 'horus_transfer_r10.jsonl').read_bytes()
    rc1, so1, se1 = run_variant(lane, 'C2 untreated run 1')
    check('C2 untreated exit 0', rc1 == 0, 'rc=%s %s' % (rc1, se1[-200:]))
    check('C2 stdout byte-identical to committed JSONL', so1.encode() == out,
          'len %d vs %d' % (len(so1.encode()), len(out)))
    rc2, so2, _ = run_variant(lane, 'C2 untreated run 2')
    check('C2 identical on a second consecutive run', rc2 == 0 and so2 == so1)

def c3_table_independently_derived(lane):
    def nodup(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError('dup')
            d[k] = v
        return d

    def validate(raw, task):
        try:
            x = json.loads(raw, object_pairs_hook=nodup)
            if type(x['id']) is not str or type(x['qty']) is not int or x['id'] != 'A':
                return False
            if task == 'inventory':
                return x['qty'] == 1
            return type(x.get('note')) is str and x['note'] == 'approved'
        except (ValueError, TypeError, KeyError):
            return False

    for name, raw, old, target in CASES:
        check('C3 source (inventory) oracle for %s' % name, validate(raw, 'inventory') == old)
        check('C3 target (release) oracle for %s' % name, validate(raw, 'release') == target)
    mine = {}
    for policy in ('verdict_reuse', 'direct_check', 'method_transfer'):
        fa = fr = 0
        for _n, raw, old, target in CASES:
            ok = old if policy == 'verdict_reuse' else validate(raw, 'release')
            fa += int(ok and not target)
            fr += int(not ok and target)
        mine[policy] = {'false_accepts': fa, 'false_rejects': fr,
                        'correct': len(CASES) - fa - fr}
    published = {'verdict_reuse': {'false_accepts': 2, 'false_rejects': 1, 'correct': 4},
                 'direct_check': {'false_accepts': 0, 'false_rejects': 0, 'correct': 7},
                 'method_transfer': {'false_accepts': 0, 'false_rejects': 0, 'correct': 7}}
    check('C3 published comparison table reproduces independently',
          mine == published, json.dumps(mine, sort_keys=True))

def c4_guards_bite(lane):
    arms = [
        ('C4a release contract stops requiring the approved note',
         ("        if task == 'release': return type(x.get('note')) is str and x['note'] == 'approved'",
          "        if task == 'release': return True")),
        ('C4b method_transfer collapses into verdict_reuse',
         ("    elif policy == 'method_transfer': ok = validate(raw, 'release')",
          "    elif policy == 'method_transfer': ok = old_verdict")),
        ('C4c direct_check collapses into verdict_reuse',
         ("    elif policy == 'direct_check': ok = validate(raw, 'release')",
          "    elif policy == 'direct_check': ok = old_verdict")),
        ('C4d worker leaves an output behind on reject',
         ('    if not ok: return 23',
          "    if not ok:\n        dest.write_bytes(b'')\n        return 23")),
        ('C4e duplicate-key rejection removed',
         ('        x = json.loads(raw, object_pairs_hook=unique)',
          '        x = json.loads(raw)')),
        ('C4f qty type check removed',
         ("        if type(x['id']) is not str or type(x['qty']) is not int or x['id'] != 'A': return False",
          "        if type(x['id']) is not str or x['id'] != 'A': return False")),
    ]
    for label, mut in arms:
        rc, so, se = run_variant(lane, label, mut)
        if rc is None:
            continue
        check('%s -> harness fails' % label, rc != 0,
              'rc=%s msg=%s' % (rc, (se.strip().splitlines() or [''])[-1][:110]))

def c5_two_rows_one_expression(lane):
    """The record states that the direct check and the method transfer 'deliberately
    call identical validation logic'. Measured here rather than taken on trust: the
    two policy branches are the same expression, so their 7/7 rows are one
    measurement reported twice. C4b and C4c establish that neither branch is dead
    code -- mutating either one is caught -- which is a different fact and does not
    make the rows independent."""
    txt = (lane / 'horus_transfer_r10.py').read_text()
    direct = "elif policy == 'direct_check': ok = validate(raw, 'release')"
    transfer = "elif policy == 'method_transfer': ok = validate(raw, 'release')"
    check('C5 both policies are present exactly once',
          txt.count(direct) == 1 and txt.count(transfer) == 1)
    expr = "ok = validate(raw, 'release')"
    check('C5 and both evaluate the identical expression', txt.count(expr) == 2,
          'count=%d' % txt.count(expr))
    rows = [json.loads(l) for l in (lane / 'horus_transfer_r10.jsonl').read_text().splitlines() if l.strip()]
    by = {(r['policy'], r['case']): r['exit'] for r in rows if 'policy' in r}
    agree = all(by[('direct_check', c)] == by[('method_transfer', c)] for c, *_ in CASES)
    check('C5 so the two rows agree on all seven cases, as they must', agree)
    print('       NOTE: the three-row table carries TWO distinct measurements, not '
          'three. The record says so in its own words; it is recorded here because '
          'a reader could otherwise take 7/7 twice as corroboration.')

def main():
    lane = Path(sys.argv[1]).resolve()
    print('subject lane: %s' % lane)
    c1_identity(lane)
    c2_reproduction(lane)
    c3_table_independently_derived(lane)
    c4_guards_bite(lane)
    c5_two_rows_one_expression(lane)
    print('\n%d check(s) FAILED: %s' % (len(FAILED), ', '.join(FAILED) if FAILED else 'none'))
    return 1 if FAILED else 0

if __name__ == '__main__':
    sys.exit(main())
