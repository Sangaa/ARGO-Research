#!/usr/bin/env python3
"""What #425 looks like with and without the provenance rule.

Two of the four findings measured against #425 on 2026-12-16 were:

  * the runtime writes an observation ABOUT ITSELF carrying authoritative=True
    and an invented evidence_id, when nothing was observed by anyone;
  * the record distinguishes that weaker proof type from a real adapter's
    finding, and then drives exactly the same transition from both -- the
    distinction is recorded and decides nothing.

Neither needs a new subsystem. Both disappear if the record carries WHO
OBSERVED it and the decision reads the class rather than the record's own words.
This file is that retrofit, side by side with what the runtime does now, so the
author of #425 can see the difference and disagree with something concrete.

It depends only on tools/self_observation.py -- no change to #425 is needed to
run it, and running it changes nothing.

    python3 -I tools/self_observation_demo_425.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import self_observation as S  # noqa: E402

# The record as #425 writes it today, copied from a run of its own runtime at
# head b905cdaa4ce2de328d2169be573dfd46da8714ed.
AS_IS = {'effect_id': 'eff-1', 'request_sha256': 'deadbeef',
         'outcome': 'NOT_APPLIED_FINAL',
         'proof_type': 'PERSISTED_PRE_DISPATCH_MARKER',
         'evidence_id': 'runtime-pre-dispatch:pay',
         'authoritative': True}

# A real adapter's finding, which the runtime also accepts today.
ADAPTER = {'effect_id': 'eff-1', 'request_sha256': 'deadbeef',
           'outcome': 'NOT_APPLIED_FINAL',
           'proof_type': 'FINAL_NON_ACCEPTANCE',
           'evidence_id': 'bank-ref-99',
           'authoritative': True}

# What the runtime does with each, today: both return the task to READY, which
# is what lets a retry happen.
TODAY = {'PERSISTED_PRE_DISPATCH_MARKER': 'READY',
         'FINAL_NON_ACCEPTANCE': 'READY'}

# The retrofit: the same two records, each naming who observed it. The runtime
# names itself for the one it writes about itself -- honestly, which is the
# whole point. Nothing else changes.
RETRO_SELF = dict(AS_IS, observed_by='runtime')
RETRO_ADAPTER = dict(ADAPTER, observed_by='payments-adapter')

# And the decision now reads the class. Returning a task to READY is a retry of
# a real-world effect, so it needs an outside finding; a self-report may be
# recorded and must stop for a person.
MAY_RETRY = {S.MEASURED}


def decide(row, asserted_by):
    verdict = S.audit(row, asserted_by)
    rec = S.classify(row.get('outcome'), asserted_by,
                     row.get('observed_by'), S.MEASURED, row.get('evidence_id'))
    ok, why = S.permit(rec, MAY_RETRY)
    return ('READY' if ok else 'RECONCILE (held for a person)'), verdict, why


def main() -> int:
    print('TODAY, in #425 at b905cdaa')
    print('  %-34s -> task %s' % (AS_IS['proof_type'], TODAY[AS_IS['proof_type']]))
    print('  %-34s -> task %s' % (ADAPTER['proof_type'], TODAY[ADAPTER['proof_type']]))
    same_today = TODAY[AS_IS['proof_type']] == TODAY[ADAPTER['proof_type']]
    print('  the two reach the SAME state: %s' % same_today)
    print('  so the recorded distinction changes nothing a reader can act on.')

    print('\nWITH THE PROVENANCE RULE, the same two records')
    states = []
    for label, row in (('the runtime about itself', RETRO_SELF),
                       ('a real adapter', RETRO_ADAPTER)):
        state, verdict, why = decide(row, 'runtime')
        states.append(state)
        print('  %-24s supported=%-14s authoritative-claim=%s'
              % (label, verdict['supported'], verdict['claims_authoritative']))
        print('      -> task %s' % state)
        print('      %s' % why)
    print('  the two reach DIFFERENT states: %s' % (states[0] != states[1]))

    print('\nWHAT CHANGES IN #425')
    print('  1. the record names who observed it. For the one the runtime')
    print('     writes about itself, that is the runtime -- said plainly')
    print('     instead of stamped authoritative.')
    print('  2. the transition back to READY asks the CLASS, not the record.')
    print('     A self-report can be written down and still not authorise a')
    print('     retry of something that touches the world.')
    print('  The duplicate-effect path measured as finding 1 then needs the')
    print('  protocol violation AND a person overriding a held task, instead')
    print('  of happening by itself.')

    ok = same_today and states[0] != states[1]
    print('\nDEMO=%s' % ('SHOWS_THE_DIFFERENCE' if ok else 'INCONCLUSIVE'))
    print('SCOPE. This runs the provenance rule on records copied from #425; it')
    print('  does NOT run #425 and does not patch it. The TODAY rows are what a')
    print('  measured run of its runtime produced, recorded here rather than')
    print('  re-derived. It fixes findings 2 and 3 by construction. Finding 1 --')
    print('  that the runtime cannot enforce the dispatch protocol it assumes --')
    print('  is a design decision and is NOT solved here; this only removes the')
    print('  automatic retry that turns it into a duplicate effect unobserved.')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
