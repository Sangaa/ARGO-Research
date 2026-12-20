#!/usr/bin/env python3
"""Independence is a tested property, not a name.

WHERE THIS CAME FROM. `tools/self_observation.py` was merged on 2026-12-16 with
one rule: a component watching itself is not a witness. The external reviewer
was asked a single question -- where does that rule UNDER-state evidence badly
enough to be harmful, or let someone fake independence? He answered with eight
attacks. Three were run against the tool the same hour. The measured result:

  * "it treats self-evidence as worthless" -- REFUTED against the code. A
    self-report is kept, classified SELF_REPORTED, and `permit` already lets a
    caller act on it where that is enough. But the SENTENCE used to describe
    the rule said none of that, and he was judging the sentence. The sentence
    was wrong even though the code was not, which is the whole reason to ask
    someone who cannot read the code.
  * "a monitor independent in name only" -- CONFIRMED. `classify` compares
    strings, so renaming the observer to "Independent Monitor" bought MEASURED.
    The limit was declared in the scope note; declaring a hole is not closing
    one, least of all in a tool that exists to stop that substitution.
  * "two reporters, one source of truth" -- CONFIRMED. An auditor reading the
    subject's own record scored MEASURED. The tool was blind to it.

His sharper principle: evidence is worth what it proves and how it was
produced, not who signed it; and independence is not assumed, it is tested.
True, and not mechanisable as written -- "tested" has to say how. That is this
module's contribution and the division of labour that made the exchange worth
its cost: he sharpened the principle from outside, this makes it executable.

THE MODEL. Independence is not a boolean. It is answered on five dimensions,
each of which he named:

    data          does the observer get its evidence from a separate source,
                  or from the subject's own record?
    execution     can it still run when the subject has failed?
    authority     can the subject change the observer?
    control       are both under the same modification authority?
    verification  does it CHECK the result, or RELAY the claim?

An unanswered dimension is not a pass. Unknown lowers, exactly like a missing
observer, so the error runs one way and can only under-state.

AND THE SECOND HALF, which he put better than the original rule did: accepting
evidence, trusting it, and letting it decide are three different things. The
class a record earns is fixed; what it may DO depends on what is at stake. The
same self-report that raises an alarm must not authorise an irreversible act.

    python3 -I tools/independence.py        # self-check
"""
import pathlib
import sys

# `python3 -I` drops the script's own directory from sys.path, and this family
# is always run with -I. Add it explicitly rather than depending on the caller's
# working directory.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from self_observation import (BOUNDED_PROXY, DERIVED, MEASURED, ORDER,
                              ProvenanceError, SELF_REPORTED, UNAVAILABLE,
                              classify)

DIMENSIONS = ('data', 'execution', 'authority', 'control', 'verification')

# Risk tiers, and the weakest class that may DECIDE at each. Low-risk work must
# not stall for want of an outside witness -- that was his point 7, and turning
# "cannot prove healthy" into "proved unhealthy" is a logic error, not caution.
RISK = {'LOW': SELF_REPORTED, 'MEDIUM': BOUNDED_PROXY, 'CRITICAL': MEASURED}


def independence(observer, subject, **dims):
    """Score the observer's independence FROM the subject on five dimensions.

    Each dimension takes True (independent), False (not), or None/absent
    (unknown). Returns the dimensions as answered, the ones left unknown, and
    the strongest evidence class this independence can carry.
    """
    unknown = [d for d in DIMENSIONS if dims.get(d) is None]
    bad = set(dims) - set(DIMENSIONS)
    if bad:
        raise ProvenanceError('unknown dimension(s): %s' % ', '.join(sorted(bad)))

    # Case-insensitive since 2026-12-21. MAAT found the same defect in
    # `self_observation.classify` on 2026-12-18 (Research #561, family-B tool
    # test) and it was repaired there; this sibling kept the case-sensitive
    # test, so `independence('Maat', 'MAAT', <all five True>)` returned
    # ceiling=MEASURED, "independent on all five dimensions" -- a seat scored as
    # fully independent of itself. Measured on main 67d62bfb4e2a, 2026-12-21.
    # `weigh()` was not returning a wrong class, because `classify()` in front
    # of it caps the record at SELF_REPORTED; the wrong value was in `ceiling`
    # and in every direct call to `independence()`. Half a fix is the shape this
    # house keeps finding, so the two tests now agree by construction.
    same_name = (isinstance(observer, str) and isinstance(subject, str)
                 and observer.strip().casefold() == subject.strip().casefold())
    if same_name:
        ceiling, why = SELF_REPORTED, 'the observer and the subject are the same component'
    elif dims.get('verification') is False:
        # He called this one the decisive test: a reporter that relays the
        # subject's claim adds a second report, not a second source. If the
        # subject is wrong, the relay is wrong with it.
        ceiling, why = SELF_REPORTED, 'the observer relays the claim instead of checking the result'
    elif dims.get('data') is False:
        ceiling, why = SELF_REPORTED, 'the observer reads the subject\'s own record, so there is one source'
    elif dims.get('control') is False or dims.get('authority') is False:
        # Shared control means a single fault, or a single operator, can move
        # both. Weakened, not dismissed.
        ceiling, why = BOUNDED_PROXY, 'the subject can change the observer, or both answer to one authority'
    elif unknown:
        ceiling, why = (BOUNDED_PROXY,
                        'independence is unproven on: %s' % ', '.join(unknown))
    elif dims.get('execution') is False:
        ceiling, why = (DERIVED,
                        'the observer cannot run when the subject has failed, '
                        'so it is silent exactly when it is needed')
    else:
        ceiling, why = MEASURED, 'independent on all five dimensions'

    return {'observer': observer, 'subject': subject,
            'answered': {d: dims.get(d) for d in DIMENSIONS},
            'unknown': unknown, 'ceiling': ceiling, 'why': why}


def weigh(claim, subject, observer=None, evidence_id=None, declared=MEASURED,
          **dims):
    """Classify a record and then cap it by the observer's tested independence."""
    base = classify(claim, subject, observer, declared, evidence_id)
    if observer is None:
        return dict(base, ceiling=UNAVAILABLE, independence=None)
    ind = independence(observer, subject, **dims)
    final = min((base['evidence_class'], ind['ceiling']), key=ORDER.index)
    why = base['why'] if final == base['evidence_class'] else (
        '%s, and capped at %s: %s' % (base['why'], final, ind['why']))
    return dict(base, evidence_class=final, authoritative=final == MEASURED,
                ceiling=ind['ceiling'], independence=ind, why=why)


def may_decide(record, risk):
    """May this record DECIDE an action at this risk tier?

    Separating acceptance from decision is his correction, and it is the part
    that keeps the rule from becoming paralysis: the same record that is enough
    to raise an alarm is not enough to authorise something irreversible.
    """
    if risk not in RISK:
        raise ProvenanceError('unknown risk tier %r; expected one of %s'
                              % (risk, ', '.join(RISK)))
    cls = record.get('evidence_class')
    if cls not in ORDER:
        raise ProvenanceError('record has no evidence class')
    need = RISK[risk]
    ok = ORDER.index(cls) >= ORDER.index(need)
    return ok, ('%s is enough to decide a %s-risk action' % (cls, risk) if ok
                else '%s is below %s, which a %s-risk action needs; record it, '
                     'raise it, and hold the decision' % (cls, need, risk))


def unproven_is_not_failed(record, risk):
    """What to do when nothing could be verified: UNKNOWN, never FAILED.

    His seventh attack, and the one that would have done the most damage:
    being unable to prove a thing is healthy is not proof that it is broken.
    Returns the state to hold, not a verdict about the subject.
    """
    ok, why = may_decide(record, risk)
    if ok:
        return 'DECIDED', why
    if record.get('evidence_class') == UNAVAILABLE:
        return 'UNKNOWN', 'nothing was observed; this says nothing about the subject. ' + why
    return 'HELD', why


def _self_check() -> int:
    bad = []

    def check(label, got, want):
        ok = got == want
        print('  %s %-58s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append('%s: got %r wanted %r' % (label, got, want))

    full = dict(data=True, execution=True, authority=True, control=True,
                verification=True)

    print("the external reviewer's eight attacks, each run")

    # 1 self-report of a real internal event: kept, limited, not worthless
    r = weigh('page corruption', 'postgres', 'postgres', 'checksum-77', **full)
    check('1 self-report is kept as limited evidence', r['evidence_class'], SELF_REPORTED)
    check('1 ... and may still raise a low-risk alarm', may_decide(r, 'LOW')[0], True)
    check('1 ... and may not decide a critical action', may_decide(r, 'CRITICAL')[0], False)

    # 2 fake monitor: a different NAME must buy nothing
    fake = weigh('all good', 'service', 'Independent Monitor', 'ref-1',
                 data=False, execution=True, authority=True, control=True,
                 verification=True)
    check('2 a monitor independent in name only', fake['evidence_class'], SELF_REPORTED)

    # 3 shared source: two reports, one truth
    relay = weigh('tx ok', 'ledger', 'auditor', 'ledger-row-9', data=True,
                  execution=True, authority=True, control=True, verification=False)
    check('3 a reporter that relays instead of checking', relay['evidence_class'],
          SELF_REPORTED)

    # 4 the monitor is down while the subject runs: UNKNOWN, never FAILED
    nothing = weigh('healthy', 'service', None, None)
    check('4 no observer at all', nothing['evidence_class'], UNAVAILABLE)
    check('4 ... is UNKNOWN, not FAILED',
          unproven_is_not_failed(nothing, 'CRITICAL')[0], 'UNKNOWN')

    # 5 a monitor announcing failure gets no free pass either
    weak_fail = weigh('subject failed', 'service', 'watcher', None, data=True,
                      execution=True, authority=True, control=True, verification=True)
    check('5 a failure claim with no evidence named', weak_fail['evidence_class'],
          BOUNDED_PROXY)
    check('5 ... cannot decide a critical action', may_decide(weak_fail, 'CRITICAL')[0],
          False)

    # 6 circular validation: each vouches for the other, neither checks
    circ = weigh('A is fine', 'A', 'B', 'As-own-log', data=False, execution=True,
                 authority=True, control=True, verification=False)
    check('6 circular validation earns no independence', circ['evidence_class'],
          SELF_REPORTED)

    # 7 shared credentials / one modification authority: weakened, not dismissed
    shared = weigh('ok', 'service', 'monitor', 'ref-2', data=True, execution=True,
                   authority=False, control=False, verification=True)
    check('7 shared control lowers trust without dismissing it',
          shared['evidence_class'], BOUNDED_PROXY)
    check('7 ... still enough for a medium-risk action',
          may_decide(shared, 'MEDIUM')[0], True)

    # 8 a real danger reported with no witness is not ignored for its source
    danger = weigh('thermal limit exceeded', 'cpu', 'cpu', 'mca-bank-3', **full)
    check('8 a self-reported danger still raises', may_decide(danger, 'LOW')[0], True)
    check('8 ... and is not silently dropped',
          unproven_is_not_failed(danger, 'CRITICAL')[0], 'HELD')

    print('\nthe dimensions themselves')
    good = weigh('ok', 'service', 'auditor', 'ref-3', **full)
    check('independent on all five', good['evidence_class'], MEASURED)
    check('one dimension left unknown is not a pass',
          weigh('ok', 'service', 'auditor', 'ref-3', data=True, execution=True,
                authority=True, control=True)['evidence_class'], BOUNDED_PROXY)
    check('an observer that dies with the subject',
          weigh('ok', 'service', 'auditor', 'ref-3', data=True, execution=False,
                authority=True, control=True, verification=True)['evidence_class'],
          DERIVED)
    try:
        independence('a', 'b', nonsense=True)
        check('an unknown dimension is refused', 'accepted', 'refused')
    except ProvenanceError:
        check('an unknown dimension is refused', 'refused', 'refused')
    try:
        may_decide(good, 'WHATEVER')
        check('an unknown risk tier is refused', 'accepted', 'refused')
    except ProvenanceError:
        check('an unknown risk tier is refused', 'refused', 'refused')

    print('\nSELF_CHECK=%s' % ('PASS' if not bad else 'FAIL'))
    print('SCOPE. It still takes the ANSWERS it is given about each dimension;')
    print('  it cannot go and verify that a claimed separate data source really')
    print('  is one. What changed is that independence must now be answered')
    print('  dimension by dimension instead of asserted by naming an observer,')
    print('  and an unanswered dimension lowers rather than passes. Every error')
    print('  still runs one way: it can under-state evidence, never over-state.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(_self_check())
