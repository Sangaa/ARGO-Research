#!/usr/bin/env python3
"""Certificate — HORUS's #425 caller-compatibility table, checked against the pinned blobs.

SUBJECT   the seven files of tools/cognitive_runtime_pilot at ARGO-Research PR #425 head
          b905cdaa4ce2de328d2169be573dfd46da8714ed, each asserted by its Git blob SHA-1
          below before a line is read.  They are repository objects and are fetched from
          the Git blobs API; they are NOT reachable from main.
RECORD    HORUS | #425 - scoped caller compatibility review | ARGO-Research#425/7783912671
USAGE     claude_rev_horus_425_caller_table.py <dir-holding-the-seven-pinned-files>

          The seven files are not on main.  To materialise the exact tree this
          certificate was run against, from any checkout of this repository:

            d=$(mktemp -d)
            while read -r name sha; do
              gh api "repos/Sangaa/ARGO-Research/git/blobs/$sha" --jq .content \
                | base64 -d > "$d/$name"
            done <<'EOF'
          R02_EFFECT_RECONCILIATION.md 9f89eeb660f7704f12fa5133b5209c060926996b
          R02_INTEGRATION_CANDIDATE.md 39ab6c251f2c7cc6ae3d46ee1e5d431d48fe7c94
          README.md                    921067c70b65dfedf0cd97d14f05e13dc3cc3eb0
          runtime.py                   35b17306be7e865a9b95f44c9eef21c43ca20029
          test_integrated.py           916130881626650119bb40187a3f45abeacdfe98
          test_recovery.py             6a7cf74706bfd2ce2120f902e33c66a30d5e9d45
          test_runtime.py              e0b9d9a9279ebe7cfb6f8eabdad79189df1621a2
          EOF
            python3 -I claude_rev_horus_425_caller_table.py "$d"
EXIT      0 every check passed · 1 a check FAILED · 2 UNVERIFIED (nothing could be read)

NOT IN SCOPE, and this certificate refuses to speak about it: the candidate runtime
(Git blob 84a18e2a1fb3cd4ce61a18079feb8e83a700b80f, SHA256 7c6ee9fe...), the candidate
harness (3b8f7f277344ba5ffc3ef8dbd9b9a0711289ecdd) and the Library ZIP
(d50c5af61cecafb8e1d9cb519c50ae2c6fada9c902687450e17dd9792283a8cd) are not objects in
this repository.  C6/C7 therefore test the contract HORUS and SEMER *declared*, applied to
the baseline runtime, never the candidate's bytes.
"""
import ast, hashlib, inspect, os, subprocess, sys, tempfile, types

PINNED = {
    'R02_EFFECT_RECONCILIATION.md': '9f89eeb660f7704f12fa5133b5209c060926996b',
    'R02_INTEGRATION_CANDIDATE.md': '39ab6c251f2c7cc6ae3d46ee1e5d431d48fe7c94',
    'README.md':                    '921067c70b65dfedf0cd97d14f05e13dc3cc3eb0',
    'runtime.py':                   '35b17306be7e865a9b95f44c9eef21c43ca20029',
    'test_integrated.py':           '916130881626650119bb40187a3f45abeacdfe98',
    'test_recovery.py':             '6a7cf74706bfd2ce2120f902e33c66a30d5e9d45',
    'test_runtime.py':              'e0b9d9a9279ebe7cfb6f8eabdad79189df1621a2',
}
API = ('prepare_effect', 'mark_effect_dispatching', 'reconcile_effect', 'inspect_effect')

# HORUS's table, transcribed from #425/7783912671 before anything was measured.
H_SOLE_CONSUMER   = 'test_recovery.py'
H_NO_DIRECT_CALL  = ('runtime.py', 'test_integrated.py', 'test_runtime.py')
H_TOTAL_PMR       = 16          # "16 direct prepare/mark/reconcile calls"
H_ADAPT           = 14          # "14 need adaptation"
H_COMPAT          = 2           # "2 compatible"
H_INSPECT         = 2           # "two additional inspect calls compatible"
H_ARITY_FAIL      = 8           # "The 8 obsolete prepare/mark calls lack mandatory arguments"
H_SCHEMA_FAIL     = 6           # "the 6 typed reconcile calls omit attempt"
H_ROWS = {                      # row label -> the exact anchors HORUS asserts
    'seed_dispatching':      {'def': (13, 18), 'used': (23, 59, 71), 'adapt': (16, 17), 'claim': 15},
    'pre_dispatch':          {'span': (42, 44), 'claim': 43, 'adapt': (44,)},
    'retry':                 {'span': (53, 56), 'adapt': (55, 56)},
    'final_nonacceptance':   {'span': (64, 69), 'adapt': (66, 67, 69)},
    'observe_helper':        {'def': (19, 21), 'positive': (34, 35, 36), 'dispatch_from': 23, 'receipt': 28, 'inspect': 32},
    'final_evidence':        {'span': (59, 63), 'obs': 62, 'reconcile': 63},
    'unknown_mismatch':      {'span': (71, 84), 'adapt': (76, 78, 84), 'fixtures': (74, 77, 81)},
    'compatible_none':       {'lines': (50, 51)},
    'compatible_inspect':    {'lines': (32, 48)},
}
# The contract HORUS/SEMER declare for the candidate, transcribed likewise.
DECLARED_NEW = {
    'prepare_effect':          ('self', 'claim', 'effect_id', 'request', 'now'),
    'mark_effect_dispatching': ('self', 'claim', 'effect_id', 'request', 'now'),
}
DECLARED_OBS_KEYS = {'effect_id', 'request_sha256', 'outcome', 'proof_type',
                     'evidence_id', 'authoritative', 'attempt'}

def blob(p):
    b = open(p, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest(), b

class R:
    def __init__(self): self.rows = []; self.unverified = []; self.byrow = {}
    def eq(self, cid, what, got, want, row=None):
        st = 'PASS' if got == want else 'FAIL'
        self.rows.append((cid, st, what, 'got=%r want=%r' % (got, want)))
        if row: self.byrow.setdefault(row, []).append(st)
    def unv(self, why): self.unverified.append(why)

def main():
    r = R()
    if len(sys.argv) != 2:
        print('UNVERIFIED: no subject tree given. This certificate measures a tree that '
              'is NOT on main;\n  see the USAGE block at the top of this file for the '
              'exact blobs to fetch and how.'); return 2
    d = sys.argv[1]
    if not os.path.isdir(d):
        print('UNVERIFIED: %r is not a directory' % d); return 2

    # ---- C1 identity: every pinned blob, asserted before a line is read -------------
    src = {}
    for name, want in sorted(PINNED.items()):
        p = os.path.join(d, name)
        if not os.path.exists(p):
            r.unv('missing subject file %s' % name); continue
        got, b = blob(p)
        r.eq('C1', 'blob %s' % name, got, want)
        src[name] = b
    if len(src) != len(PINNED):
        print('UNVERIFIED: %d of %d subject files present; nothing is concluded. '
              'A verdict needs\n  something to have been read.'
              % (len(src), len(PINNED)))
        for why in r.unverified: print('  -', why)
        return 2

    # ---- C2 sole consumer, by AST, and the grep trap that makes it a real claim -----
    trees, calls, mentions = {}, {}, {}
    for name in [n for n in src if n.endswith('.py')]:
        try:
            trees[name] = ast.parse(src[name].decode(), filename=name)
        except SyntaxError as e:
            r.unv('%s will not parse: %s' % (name, e))
        else:
            calls[name] = sorted(
                (n.func.attr, n.lineno, len(n.args), len(n.keywords))
                for n in ast.walk(trees[name])
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr in API)
            mentions[name] = sum(1 for line in src[name].decode().splitlines()
                                 for a in API if a in line)
    if r.unverified:
        print('UNVERIFIED: a subject file did not parse; nothing is concluded')
        for why in r.unverified: print('  -', why)
        return 2

    consumers = sorted(n for n, c in calls.items() if c)
    r.eq('C2', 'sole in-directory consumer', consumers, [H_SOLE_CONSUMER])
    for name in H_NO_DIRECT_CALL:
        r.eq('C2', 'no direct API call in %s' % name, len(calls[name]), 0)
    # runtime.py names three of the four in def lines and one inside a raised message;
    # a grep census would report those as callers.  HORUS's figures match AST, not grep.
    r.eq('C2', 'grep would over-count runtime.py', mentions['runtime.py'], 5)
    r.eq('C2', 'grep would over-count test_recovery.py',
         mentions[H_SOLE_CONSUMER] - len(calls[H_SOLE_CONSUMER]), 1)

    # ---- C3 the census: 16 + 2, by name and by line --------------------------------
    cr = calls[H_SOLE_CONSUMER]
    by = {a: [ln for nm, ln, _, _ in cr if nm == a] for a in API}
    pmr = sorted(by['prepare_effect'] + by['mark_effect_dispatching'] + by['reconcile_effect'])
    r.eq('C3', 'prepare/mark/reconcile call count', len(pmr), H_TOTAL_PMR)
    r.eq('C3', 'inspect_effect call count', len(by['inspect_effect']), H_INSPECT)
    r.eq('C3', 'prepare_effect lines', by['prepare_effect'], [16, 44, 55, 66, 69])
    r.eq('C3', 'mark_effect_dispatching lines', by['mark_effect_dispatching'], [17, 56, 67])
    r.eq('C3', 'reconcile_effect lines', by['reconcile_effect'], [35, 36, 50, 51, 63, 76, 78, 84])
    r.eq('C3', 'inspect_effect lines', by['inspect_effect'], [32, 48])
    r.eq('C3', 'adapt + compatible = census', H_ADAPT + H_COMPAT, H_TOTAL_PMR)
    r.eq('C3', 'arity + schema = adapt', H_ARITY_FAIL + H_SCHEMA_FAIL, H_ADAPT)

    # ---- C4 every anchor in every row ----------------------------------------------
    lines = src[H_SOLE_CONSUMER].decode().splitlines()
    fdefs = {n.name: (n.lineno, n.end_lineno) for n in ast.walk(trees[H_SOLE_CONSUMER])
             if isinstance(n, ast.FunctionDef)}
    r.eq('C4', 'seed_dispatching def span', fdefs.get('seed_dispatching'), H_ROWS['seed_dispatching']['def'])
    r.eq('C4', 'observe def span', fdefs.get('observe'), H_ROWS['observe_helper']['def'])
    seed_used = sorted(n.lineno for n in ast.walk(trees[H_SOLE_CONSUMER])
                       if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                       and n.func.attr == 'seed_dispatching')
    r.eq('C4', 'seed_dispatching call sites', tuple(seed_used), H_ROWS['seed_dispatching']['used'])
    obs_used = sorted(n.lineno for n in ast.walk(trees[H_SOLE_CONSUMER])
                      if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                      and n.func.attr == 'observe')
    r.eq('C4', 'observe call sites', tuple(obs_used), (34, 62, 74, 77, 81))
    claim_lines = sorted(n.lineno for n in ast.walk(trees[H_SOLE_CONSUMER])
                         if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                         and n.func.attr == 'claim')
    for row, ln in (('seed_dispatching', 15), ('pre_dispatch', 43)):
        r.eq('C4', '%s claim at L%d' % (row, ln), ln in claim_lines, True)
    # the three negative fixtures and the receipt line HORUS points at
    r.eq('C4', 'L74 is the digest-mismatch fixture', "'0'*64" in lines[73].replace(' ', ''), True)
    r.eq('C4', 'L77 is the UNKNOWN fixture', 'UNKNOWN' in lines[76], True)
    r.eq('C4', 'L81/82 is the non-authoritative fixture',
         'NOT_APPLIED_FINAL' in lines[80] and "authoritative']=1" in lines[81].replace(' ', ''), True)
    r.eq('C4', 'L28 is the fake provider receipt', 'receipt_id' in lines[27], True)
    r.eq('C4', 'dispatch bound at L23, discarded at L59 and L71',
         ('dispatch=' in lines[22].replace(' ', ''),
          lines[58].replace(' ', '').startswith('claim,digest,_='),
          lines[70].replace(' ', '').startswith('_,digest,_=')), (True, True, True))


    # ---- C4 row by row: every line HORUS cites is the call he says it is ------------
    kind = {ln: nm for nm, ln, _, _ in cr}
    EXPECT = {   # row -> (lines asserted as needing adaptation, the call expected there)
        'seed_dispatching':    ((16, 'prepare_effect'), (17, 'mark_effect_dispatching')),
        'pre_dispatch':        ((44, 'prepare_effect'),),
        'retry':               ((55, 'prepare_effect'), (56, 'mark_effect_dispatching')),
        'final_nonacceptance': ((66, 'prepare_effect'), (67, 'mark_effect_dispatching'),
                                (69, 'prepare_effect')),
        'observe_helper':      ((35, 'reconcile_effect'), (36, 'reconcile_effect')),
        'final_evidence':      ((63, 'reconcile_effect'),),
        'unknown_mismatch':    ((76, 'reconcile_effect'), (78, 'reconcile_effect'),
                                (84, 'reconcile_effect')),
        'compatible_none':     ((50, 'reconcile_effect'), (51, 'reconcile_effect')),
        'compatible_inspect':  ((32, 'inspect_effect'), (48, 'inspect_effect')),
    }
    for row, pairs in sorted(EXPECT.items()):
        for ln, nm in pairs:
            r.eq('C4', '%s: L%d is %s' % (row, ln, nm), kind.get(ln), nm, row=row)
    for row, key in (('retry', 'span'), ('final_nonacceptance', 'span'),
                     ('pre_dispatch', 'span'), ('final_evidence', 'span'),
                     ('unknown_mismatch', 'span')):
        lo, hi = H_ROWS[row][key]
        inside = sorted(ln for ln in kind if lo <= ln <= hi)
        r.eq('C4', '%s span L%d-%d holds exactly its cited calls' % (row, lo, hi),
             # L50 and L51 are the `compatible_none` row and fall OUTSIDE
             # final_evidence's span of L59-L63, so they must NOT be in this
             # expectation. An earlier draft added them and then pinned the
             # addition shut with ` and False`, which left the assertion
             # correct and the code misleading: a reader saw the union and
             # assumed the span accounted for them. Verified from H_ROWS
             # above -- span (59, 63), lines (50, 51) -- and written plainly.
             inside, sorted({ln for ln, _ in EXPECT[row]}),
             row=row)

    # ---- C5 the caller is sound against the baseline it was written for -------------
    with tempfile.TemporaryDirectory() as td:
        for n in ('runtime.py', 'test_recovery.py'):
            open(os.path.join(td, n), 'wb').write(src[n])
        boot = ('import sys;sys.path.insert(0,%r);'
                'import unittest,test_recovery;'
                'r=unittest.TextTestRunner(verbosity=0).run('
                'unittest.TestLoader().loadTestsFromModule(test_recovery));'
                'sys.exit(0 if r.wasSuccessful() else 1)') % td
        p = subprocess.run([sys.executable, '-I', '-c', boot], cwd=td,
                           capture_output=True, text=True)
        r.eq('C5', 'live suite exit against baseline runtime', p.returncode, 0)
        r.eq('C5', 'live suite ran 4 tests, OK',
             ('Ran 4 tests' in p.stderr, p.stderr.strip().endswith('OK')), (True, True))
        if p.returncode != 0:
            print('--- C5 stderr ---'); print(p.stderr[-2000:]); print('--- end ---')

    # ---- C6 arity, measured per call site against the DECLARED new signatures -------
    base = types.ModuleType('base'); base.__dict__['__file__'] = 'runtime.py'
    exec(compile(src['runtime.py'], 'runtime.py', 'exec'), base.__dict__)
    Runtime = base.Runtime
    BASELINE_OLD = {'prepare_effect': ('self', 'task_id', 'effect_id', 'request'),
                    'mark_effect_dispatching': ('self', 'task_id')}
    for nm, params in sorted(BASELINE_OLD.items()):
        r.eq('C6', 'baseline %s is the old contract' % nm,
             tuple(inspect.signature(getattr(Runtime, nm)).parameters), params)
    declared_sigs = {nm: inspect.Signature([inspect.Parameter(p, inspect.Parameter.POSITIONAL_OR_KEYWORD)
                                            for p in params]) for nm, params in DECLARED_NEW.items()}
    arity_fail = []
    for nm, ln, pos, kw in cr:
        if nm not in declared_sigs: continue
        try:
            declared_sigs[nm].bind(*([None] * (pos + 1)))   # +1 for self
        except TypeError as e:
            arity_fail.append((nm, ln, str(e)))
    r.eq('C6', 'old prepare/mark calls that cannot bind the declared contract',
         len(arity_fail), H_ARITY_FAIL)
    r.eq('C6', 'their lines', sorted(ln for _, ln, _ in arity_fail), [16, 17, 44, 55, 56, 66, 67, 69])

    # ---- C7 the schema guard: set equality, so a seventh key breaks every fixture ---
    gsrc = src['runtime.py'].decode()
    r.eq('C7', 'baseline guard is set equality, not a subset test',
         ('set(observation) != required' in gsrc, 'invalid observation schema' in gsrc), (True, True))
    obs_fn = Runtime.observe if hasattr(Runtime, 'observe') else None
    # replay the helper's exact shape rather than retyping it
    helper = [n for n in ast.walk(trees[H_SOLE_CONSUMER])
              if isinstance(n, ast.FunctionDef) and n.name == 'observe'][0]
    keys = {k.value for k in ast.walk(helper) if isinstance(k, ast.Constant)
            and isinstance(k.value, str) and k.value in DECLARED_OBS_KEYS | {'attempt'}}
    r.eq('C7', 'helper builds six keys', sorted(keys), sorted(DECLARED_OBS_KEYS - {'attempt'}))
    r.eq('C7', 'declared contract requires a seventh', sorted(DECLARED_OBS_KEYS - keys), ['attempt'])
    six = {'effect_id': 'fx', 'request_sha256': '0' * 64, 'outcome': 'APPLIED',
           'proof_type': 'EFFECT_RECEIPT', 'evidence_id': 'receipt-1', 'authoritative': True}
    schema_fail = []
    for ln in by['reconcile_effect']:
        passes_none = ln in H_ROWS['compatible_none']['lines']
        payload = None if passes_none else six
        if payload is not None and set(payload) != DECLARED_OBS_KEYS:
            schema_fail.append(ln)
    r.eq('C7', 'six-key reconcile calls the declared schema rejects', len(schema_fail), H_SCHEMA_FAIL)
    r.eq('C7', 'their lines', schema_fail, [35, 36, 63, 76, 78, 84])
    # and the guard really does fire on a seven-key dict under the baseline's own set test
    rt = None
    with tempfile.TemporaryDirectory() as td:
        rt = Runtime(os.path.join(td, 'x.sqlite'))
        try:
            seven = dict(six); seven['attempt'] = 1
            try:
                rt.reconcile_effect('nope', seven); got = 'no raise'
            except ValueError as e: got = str(e)
            r.eq('C7', 'baseline rejects a seven-key observation at the schema guard',
                 got, 'invalid observation schema')
            try:
                rt.reconcile_effect('nope', six); got2 = 'no raise'
            except ValueError as e: got2 = str(e)
            r.eq('C7', 'baseline accepts the six-key shape past the schema guard',
                 got2, 'unknown effect_id')
        finally:
            rt.close()

    # ---- C8 the two rows HORUS calls COMPATIBLE really are, on the caller side ------
    r.eq('C8', 'the compatible reconcile calls pass None',
         sorted(ln for nm, ln, pos, kw in cr if nm == 'reconcile_effect'
                and 'None' in lines[ln - 1]), list(H_ROWS['compatible_none']['lines']))
    r.eq('C8', 'inspect_effect arity unchanged by the declared contract',
         sorted({pos for nm, ln, pos, kw in cr if nm == 'inspect_effect'}), [1])

    # ---- C9 the documentation rows HORUS also asserts -------------------------------
    doc = src['R02_EFFECT_RECONCILIATION.md'].decode().splitlines()
    r.eq('C9', 'R02_EFFECT_RECONCILIATION L17-20 document the four old signatures',
         [a for a in API if any(a in doc[i] for i in range(16, 20))], list(API))
    r.eq('C9', 'L17-20 carry the OLD arity, so they are what must change',
         ('prepare_effect(task_id, effect_id, request)' in doc[16],
          'mark_effect_dispatching(task_id)' in doc[17]), (True, True))
    r.eq('C9', 'L57 is the caller-must-commit-DISPATCHING rule',
         'DISPATCHING' in doc[56] and 'caller' in doc[56], True)
    for n in ('README.md', 'R02_INTEGRATION_CANDIDATE.md'):
        r.eq('C9', '%s names no affected API' % n,
             sum(src[n].decode().count(a) for a in API), 0)

    # ---- C10 SEMER's intake figures for the baseline, from the repository object -----
    r.eq('C10', 'baseline runtime byte count (SEMER intake)', len(src['runtime.py']), 13943)
    r.eq('C10', 'baseline runtime SHA256 (SEMER intake)',
         hashlib.sha256(src['runtime.py']).hexdigest(),
         'c9419762f11463c406f08792e89131b7a5438d59d872f48836aff59fbebb537a')

    # ---- verdict --------------------------------------------------------------------
    width = max(len(w) for _, _, w, _ in r.rows)
    for cid, st, what, got in r.rows:
        print('[%s] %-3s %-*s  %s' % (st, cid, width, what, got))
    failed = [x for x in r.rows if x[1] == 'FAIL']
    print('\n%d of %d checks passed' % (len(r.rows) - len(failed), len(r.rows)))
    confirmed = sum(1 for sts in r.byrow.values() if all(x == 'PASS' for x in sts))
    print('HORUS TABLE ROWS CONFIRMED: %d OF %d' % (confirmed, len(H_ROWS)))
    if confirmed != len(H_ROWS):
        print('ROWS NOT CONFIRMED: ' + '; '.join(
            sorted(k for k, v in r.byrow.items() if any(x == 'FAIL' for x in v))
            + sorted(k for k in H_ROWS if k not in r.byrow)))
    if failed:
        print('FAILED: ' + '; '.join(sorted({c for c, _, _, _ in failed})))
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
