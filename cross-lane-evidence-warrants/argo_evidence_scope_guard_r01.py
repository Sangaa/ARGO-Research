#!/usr/bin/env python3
"""Public-only, synthetic claim/warrant scope guard. Not a certificate verifier.
Application: ARGO-Research #248, at main fbc6edf3107dcb9307d50b1165eed03ce1ee51d7.
Row-summary identity is a premise, not independently checked here.
Published census_fast.log blob bc63cdabcb5133e70ab8b6c9f21cb0ad3cefef35;
census_fast_verify.log blob bedf685fb63b16304016d71100abf876b6974f50.
No census, row-checker import, private source, network, or dependencies.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Warrant:
    kind: str
    scope: frozenset
    provenance: str

REQUIRED = {'summary_identity': 'summary_identity',
            'reported_result': 'reported_result',
            'direct_item_checks': 'direct_item_trace',
            'independent_coverage': 'coverage_attestation'}

def assess(claim, scope, warrants):
    if claim not in REQUIRED or not scope:
        return 'UNKNOWN'
    matches = [w for w in warrants if w.kind == REQUIRED[claim] and scope <= w.scope]
    if not matches:
        return 'REJECT_SCOPE_OR_TYPE'
    if claim in ('direct_item_checks', 'independent_coverage'):
        return ('ACCEPT_ATTESTATION_ONLY' if any(w.provenance == 'independently_verified' for w in matches)
                else 'REJECT_UNVERIFIED')
    if claim == 'reported_result':
        return 'ACCEPT_REPORTED_ONLY' if any(w.provenance == 'author_reported' for w in matches) else 'UNKNOWN'
    return 'ACCEPT_PREMISE_ONLY' if any(w.provenance == 'premise' for w in matches) else 'UNKNOWN'

def selftest():
    # General fixtures: arbitrary groups, not Pascal rows or item enumeration.
    a, b, c = frozenset({'A'}), frozenset({'A','B'}), frozenset({'A','B','C'})
    summary = Warrant('summary_identity', b, 'premise')
    report = Warrant('reported_result', b, 'author_reported')
    trace = Warrant('direct_item_trace', b, 'author_reported')
    verified = Warrant('coverage_attestation', b, 'independently_verified')
    cases = [
        ('summary_identity', b, [summary], 'ACCEPT_PREMISE_ONLY'),
        ('reported_result', a, [report], 'ACCEPT_REPORTED_ONLY'),
        ('direct_item_checks', b, [summary, report], 'REJECT_SCOPE_OR_TYPE'),
        ('independent_coverage', b, [summary, report], 'REJECT_SCOPE_OR_TYPE'),
        ('reported_result', c, [report], 'REJECT_SCOPE_OR_TYPE'),
        ('direct_item_checks', b, [trace], 'REJECT_UNVERIFIED'),
        ('independent_coverage', b, [verified], 'ACCEPT_ATTESTATION_ONLY'),
        ('independent_coverage', c, [verified], 'REJECT_SCOPE_OR_TYPE'),
        ('summary_identity', frozenset(), [summary], 'UNKNOWN'),
    ]
    for claim, scope, evidence, expected in cases:
        actual = assess(claim, scope, evidence)
        if actual != expected:
            raise AssertionError((claim, actual, expected))
        print(claim, actual)
    print(f'PASS {len(cases)}/{len(cases)}; census calls=0; row-checker calls=0')

if __name__ == '__main__':
    selftest()
