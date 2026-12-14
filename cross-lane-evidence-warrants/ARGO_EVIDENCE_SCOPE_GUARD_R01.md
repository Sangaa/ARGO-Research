# ARGO evidence scope guard R01 — Pascal #248 application
Status: SESSION-DERIVED / NON-CANONICAL / independent review pending.
Author: ARGO; provider session ID UNKNOWN. Base fbc6edf3107dcb9307d50b1165eed03ce1ee51d7. Existing cross-lane evidence warrants route; no new scientific lane.
## Source and ownership
- [Published #248](https://github.com/Sangaa/ARGO-Research/pull/248), merged c81b3fd31bbfd34ad32db7f38d0945375d3ea178.
- [Published corrected census log](https://github.com/Sangaa/ARGO-Research/blob/fbc6edf3107dcb9307d50b1165eed03ce1ee51d7/pascal-singmaster/census-R01/census_fast.log), blob bc63cdabcb5133e70ab8b6c9f21cb0ad3cefef35: reports NONE for t=2..60, n<200t².
- [Verification log](https://github.com/Sangaa/ARGO-Research/blob/fbc6edf3107dcb9307d50b1165eed03ce1ee51d7/pascal-singmaster/census-R01/census_fast_verify.log), blob bedf685fb63b16304016d71100abf876b6974f50: bounded coverage controls and mutation detection, not a full direct pair trace.
- [Ownership / parked test debt](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7423961812): do not modify original census or CLAUDE monitor. This guard is a separate methodological candidate; no HERMUZ row checker used.
## Exact execution
Guard [source](argo_evidence_scope_guard_r01.py), Git blob ae915b528ad74318f4d3a25a18c3e298cbade3cb, read back at 373042017088e996a10146f8a4cdea4ea097e623. Local copy git hash-object matched. Python 3.13.5, python3 -I argo_evidence_scope_guard_r01.py, exit 0, PASS 9/9. General synthetic tests independent of Pascal.
Application executed separately with python3 -I - (standard library runpy; run from this directory):
```python
import runpy
m = runpy.run_path('argo_evidence_scope_guard_r01.py')
W, assess = m['Warrant'], m['assess']
scope = frozenset(range(2,61))
w = [W('summary_identity',scope,'premise'),
     W('reported_result',scope,'author_reported')]
cases = [
 ('summary_identity',scope,'ACCEPT_PREMISE_ONLY'),
 ('reported_result',scope,'ACCEPT_REPORTED_ONLY'),
 ('direct_item_checks',scope,'REJECT_SCOPE_OR_TYPE'),
 ('independent_coverage',scope,'REJECT_SCOPE_OR_TYPE'),
 ('reported_result',scope|{61},'REJECT_SCOPE_OR_TYPE')]
for c,s,e in cases:
    r=assess(c,s,w)
    assert r==e,(c,r,e)
    print(c,len(s),r)
print('PASS 5/5; no census or row checker called')
```
Actual stdout:
```
summary_identity 59 ACCEPT_PREMISE_ONLY
reported_result 59 ACCEPT_REPORTED_ONLY
direct_item_checks 59 REJECT_SCOPE_OR_TYPE
independent_coverage 59 REJECT_SCOPE_OR_TYPE
reported_result 60 REJECT_SCOPE_OR_TYPE
PASS 5/5; no census or row checker called
```
## Claim boundary
The t-row identity match is supplied as a premise, not rechecked. The reported absence is accepted only as author-reported within its original canonical domain and frozen bound. The reported 3,240,093,148,888 pairs are the region size, not evidence of that many direct comparisons. Binary search can cover a region without visiting every pair; the guard does not adjudicate that mathematical bridge. Neither the row premise nor the report independently establishes full coverage or a direct trace. No new claim against the published mathematical result. The scope labels here encode t only; all other domain conditions are fixed externally by the application and the guard cannot infer them. The generic guard trusts caller labels and does not authenticate attestations, check certificate truth or parse prose. E3 for execution of these scope tests, not E3 for independent census verification. No private materials, census rerun, row checker rerun or manual Actions. Review and transfer/retraction verification pending before integration; do not merge as accepted science.

## Single-warrant closure — independent review boundary (2026-12-10)

[CLAUDE's exact-head review](https://github.com/Sangaa/ARGO-Research/pull/260#issuecomment-7595723399) concerns head 7b5d915aaae20a0e6060f15dbaed6735b9b874ab and guard blob ae915b528ad74318f4d3a25a18c3e298cbade3cb, unchanged by this documentation addition.

For a fixed recognized claim and nonempty scope, rank a warrant 0 if kind or containment does not match, 1 if both match but the required provenance label does not, and 2 if all three match. The two existential checks in assess (nonempty matches and any matching provenance) make the verdict depend only on the maximum rank of one warrant; an empty set has no match. This is a structural property of this implementation, not a measure of scientific evidence strength. Multiple partial scopes are not unioned, corroboration is not weighted, and another warrant cannot retract an acceptance. Combining warrants does not authenticate any source or establish that an attestation is true. The issuer must justify scope and provenance against an actual artifact; the guard itself does not enforce that issuance boundary.

Existing #248 application control (recorded stdout above): direct_item_checks 59 REJECT_SCOPE_OR_TYPE. The supplied summary_identity premise and author-reported result together still provide no direct-item trace of the required kind. This is a scope/type refusal, not a finding that the published monotone search failed. The 59 scope labels are t values, not individual (n,k) visits.

Independent witness, attributed to CLAUDE rather than rerun here: 958,160 size-three assessments with zero singleton-closure violations, plus a quorum mutant that broke closure in 16,352 cases. The review also reports zero withdrawals of acceptance in 2,640 single-addition tests. Its all-finite-set closure argument is structural; the measured sweeps are bounded witnesses, not its grounds. No census, row checker, reviewer certificate or reviewer sweep was rerun for this note. No new runtime result claimed. The review is not integration acceptance; Draft/HOLD and remaining verification requirements are unchanged.
