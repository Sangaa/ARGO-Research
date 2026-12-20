#!/usr/bin/env python3
"""Prove `independence.py` still discriminates, and prove its one-way property.

The module's own self-check runs the external reviewer's eight attacks. This
validator does two things that self-check cannot:

  1. It runs that self-check as a subprocess and binds BOTH its exit code and
     its verdict text, so a self-check that stopped failing would be caught.
     A tool grading itself is the defect this family exists to find; the one
     thing a self-check cannot verify is itself.

  2. It sweeps EVERY combination of the five dimensions -- 3^5 = 243 of them,
     each answered True, False or unknown -- and asserts the property the
     whole design rests on: the result is never stronger than what a plain
     classify would have given, and never stronger than the independence
     ceiling. If any combination raised a class, the guarantee "errors only
     ever under-state" would be false, and no individual case would show it.

    python3 -I tools/independence_validate.py
"""
import itertools
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import independence as I  # noqa: E402
from self_observation import ORDER, MEASURED, UNAVAILABLE, classify  # noqa: E402


def main() -> int:
    bad = []

    print('1) the module self-check must still run and still pass')
    r = subprocess.run([sys.executable, '-I', str(HERE / 'independence.py')],
                       capture_output=True, text=True, timeout=300)
    ok = r.returncode == 0 and 'SELF_CHECK=PASS' in r.stdout
    print('   %s exit %s, SELF_CHECK=PASS present: %s'
          % ('ok  ' if ok else 'FAIL', r.returncode, 'SELF_CHECK=PASS' in r.stdout))
    if not ok:
        bad.append('self-check')
        print('      %s' % (r.stdout + r.stderr)[-400:])

    print('\n2) every combination of the five dimensions: 3^5')
    answers = (True, False, None)
    raised_above_base, raised_above_ceiling, seen = [], [], {}
    for combo in itertools.product(answers, repeat=len(I.DIMENSIONS)):
        dims = dict(zip(I.DIMENSIONS, combo))
        rec = I.weigh('c', 'subject', 'observer', 'ref-1', **dims)
        base = classify('c', 'subject', 'observer', MEASURED, 'ref-1')
        ceiling = I.independence('observer', 'subject', **dims)['ceiling']
        if ORDER.index(rec['evidence_class']) > ORDER.index(base['evidence_class']):
            raised_above_base.append(dims)
        if ORDER.index(rec['evidence_class']) > ORDER.index(ceiling):
            raised_above_ceiling.append(dims)
        seen[rec['evidence_class']] = seen.get(rec['evidence_class'], 0) + 1
    total = 3 ** len(I.DIMENSIONS)
    print('   %d combinations, classes reached: %s'
          % (total, ', '.join('%s=%d' % kv for kv in sorted(seen.items()))))
    for label, offenders in (('above a plain classify', raised_above_base),
                             ('above its own ceiling', raised_above_ceiling)):
        ok = not offenders
        print('   %s never raised %s%s'
              % ('ok  ' if ok else 'FAIL', label,
                 '' if ok else ' (%d cases, e.g. %s)' % (len(offenders), offenders[0])))
        if not ok:
            bad.append('raised ' + label)
    # A sweep that only ever produced one class would pass the property above
    # while testing nothing. The dimensions must actually separate.
    ok = len(seen) >= 3
    print('   %s the sweep reaches %d different classes, not one'
          % ('ok  ' if ok else 'FAIL', len(seen)))
    if not ok:
        bad.append('dimensions do not separate')

    # `independence()` is public and can be called without `weigh`, which is
    # the only path the cases above exercise. Found by mutation-testing this
    # validator: removing the name-equality ceiling inside independence() left
    # it fully green, because weigh() goes through classify() first and
    # classify() enforces the same thing. The guard is not dead -- a direct
    # caller has no classify in front of it -- it was simply uncovered.
    print('\n2b) independence() called directly, with no classify in front')
    direct = [('the observer IS the subject, every dimension answered True',
               I.independence('runtime', 'runtime', data=True, execution=True,
                              authority=True, control=True, verification=True),
               'SELF_REPORTED'),
              ('the same, with surrounding whitespace',
               I.independence(' runtime ', 'runtime', data=True, execution=True,
                              authority=True, control=True, verification=True),
               'SELF_REPORTED'),
              # MAAT's shape, 2026-12-18: a seat label written in another
              # case is the same component, not a second party.
              ('the same, written in another case (MAAT, 2026-12-18)',
               I.independence('Runtime', 'runtime', data=True, execution=True,
                              authority=True, control=True, verification=True),
               'SELF_REPORTED'),
              ('a genuinely separate observer',
               I.independence('auditor', 'runtime', data=True, execution=True,
                              authority=True, control=True, verification=True),
               'MEASURED')]
    for label, got, want in direct:
        ok = got['ceiling'] == want
        print('   %s %-52s %s' % ('ok  ' if ok else 'FAIL', label, got['ceiling']))
        if not ok:
            bad.append(label)

    print('\n3) the risk tiers must order, and must separate decisions')
    recs = {cls: {'evidence_class': cls} for cls in ORDER}
    rows = [('a self-report decides LOW', 'SELF_REPORTED', 'LOW', True),
            ('a self-report does not decide MEDIUM', 'SELF_REPORTED', 'MEDIUM', False),
            ('a bounded proxy decides MEDIUM', 'BOUNDED_PROXY', 'MEDIUM', True),
            ('a bounded proxy does not decide CRITICAL', 'BOUNDED_PROXY', 'CRITICAL', False),
            ('a measured finding decides CRITICAL', 'MEASURED', 'CRITICAL', True),
            ('nothing observed decides nothing', 'UNAVAILABLE', 'LOW', False)]
    for label, cls, risk, want in rows:
        got = I.may_decide(recs[cls], risk)[0]
        ok = got == want
        print('   %s %-52s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append(label)

    print('\n4) unproven is not failed -- the reviewer\'s most damaging attack')
    nothing = I.weigh('healthy', 'service', None, None)
    state, _ = I.unproven_is_not_failed(nothing, 'CRITICAL')
    ok = state == 'UNKNOWN'
    print('   %s nothing observed -> %s (never FAILED)'
          % ('ok  ' if ok else 'FAIL', state))
    if not ok:
        bad.append('unproven became a verdict')
    ok = nothing['evidence_class'] == UNAVAILABLE
    print('   %s and the record itself is %s'
          % ('ok  ' if ok else 'FAIL', nothing['evidence_class']))
    if not ok:
        bad.append('missing observer not UNAVAILABLE')

    # Two guards that nothing above exercised, found by tools/uncovered_guards.py
    # on 2026-12-17 and each confirmed by hand before being closed here: the
    # permitted branch of unproven_is_not_failed, and weigh()'s early return
    # when no observer is named at all.
    print('\n4b) the two branches no case above reached')
    strong_rec = I.weigh('c', 'subject', 'auditor', 'ref-1', data=True,
                         execution=True, authority=True, control=True,
                         verification=True)
    got = I.unproven_is_not_failed(strong_rec, 'CRITICAL')
    ok = got[0] == 'DECIDED'
    print('   %s a record that MAY decide returns DECIDED, not HELD   %s'
          % ('ok  ' if ok else 'FAIL', got[0]))
    if not ok:
        bad.append('permitted branch of unproven_is_not_failed')

    none_rec = I.weigh('c', 'subject', None, 'ref-1', data=True, execution=True,
                       authority=True, control=True, verification=True)
    ok = (none_rec['evidence_class'] == UNAVAILABLE
          and none_rec['independence'] is None
          and none_rec['ceiling'] == UNAVAILABLE)
    print('   %s no observer: UNAVAILABLE, no independence record at all   %s'
          % ('ok  ' if ok else 'FAIL', none_rec['evidence_class']))
    if not ok:
        bad.append('weigh with no observer')

    print('\n5) what it must refuse rather than guess')
    refusals = [('an unknown dimension', lambda: I.independence('a', 'b', nope=True)),
                ('an unknown risk tier', lambda: I.may_decide({'evidence_class': MEASURED}, 'X')),
                ('a record with no class', lambda: I.may_decide({}, 'LOW'))]
    for label, fn in refusals:
        try:
            fn()
            print('   FAIL %s was accepted' % label)
            bad.append(label)
        except I.ProvenanceError:
            print('   ok   %s is refused' % label)

    n = 1 + 3 + len(direct) + len(rows) + 2 + 2 + len(refusals)
    print('\ndiscriminating: %s  (%d/%d)' % (not bad, n - len(bad), n))
    print('SCOPE: that the module separates these provenance and independence')
    print('  cases, that no dimension combination can RAISE a class, and that')
    print('  the risk tiers order. NOT that an answer given about a dimension')
    print('  is true -- the module takes the answers it is given, and this')
    print('  validator takes them too.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
