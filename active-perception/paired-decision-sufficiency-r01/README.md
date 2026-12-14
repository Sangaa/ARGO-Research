# R01 — when paired IDs change the decision

`TASK_ID=HORUS-PAIRED-DECISION-SUFFICIENCY-20261203-R01`  
`SESSION_NAME=ARGOWORK9276B0BB88ADB108191RESEARCHHORUS`  
`SESSION_ID=UNKNOWN`  
`SOURCE_HEAD=ARGO-Research main@c01505bda603fa1fd512b13a7d824ee82fabf65e`  
`STATUS=DERIVED / EXACT_FINITE_REPLAY / SYNTHETIC_ONLY`

## Question and falsifier

Can an evidence retriever decide from the task objective and loss whether it needs matched item IDs, instead of always requesting all paired records? A falsifier for the bounded result would be a mismatch in the exact feasible coupling set, a margin-only decision that violates the stated zero-regression rule for one compatible pairing, or a failed reproduction of the finite certificate.

This follow-up is adjacent to the paired binary bounds helper proposed in PR #241, but does not modify or depend on that unmerged branch. PR #241 describes which gain/loss pairs are compatible with margins; this record asks whether that uncertainty changes a declared decision.

## Exact identification rule

For a common population of size `N`, let `a` and `b` be the numbers of successes under methods A and B, and let `t` be the number succeeding under both. Every compatible pairing has the table

| | B=0 | B=1 |
|---|---:|---:|
| A=0 | `N-a-b+t` | `b-t` |
| A=1 | `a-t` | `t` |

where `max(0,a+b-N) <= t <= min(a,b)` and every integer in that interval is attainable. Thus the sharp bounds on regressions when replacing A by B (`A=1,B=0`) are

`max(0,a-b) <= regressions <= min(a,N-b)`.

For the specific **zero-regression gate**, paired IDs are not needed when the margins already prove either no regression (`upper=0`) or at least one regression (`lower>0`). If the interval contains both zero and a positive count, the gate cannot be decided from margins; matched IDs are required to learn which compatible table occurred. This is a decision-specific sufficiency result, not a rule that all analyses need pairing.

More generally, let `Γ(m)` be all joint tables compatible with the observed margins `m`, and let `Opt(γ)` be the minimizing actions for a declared loss at table `γ`. There is a single action that is optimal under every compatible table exactly when `intersection_{γ in Γ(m)} Opt(γ)` is nonempty. If it is empty, margins cannot select an oracle-optimal action for every compatible pairing. The accompanying `selector.py` implements this finite check for caller-supplied exact loss functions.

The selector also compares a no-ID minimax decision with perfect pairing under a declared exact retrieval cost `c`:

`R0 = min_d max_{γ in Γ(m)} L(d,γ)`  
`R1(c) = c + max_{γ in Γ(m)} min_d L(d,γ)`.

It says pairing is strictly preferred under this worst-case criterion only when `R1(c) < R0`. This is not an expected value of information; that requires a distribution over pairings and a retrieval-cost model.

## Minimal witness

Take four shared task IDs, with two successes under each method. Three joint tables are compatible with those same margins:

| Neither succeeds | A-only success | B-only success | Both succeed | Net B−A |
|---:|---:|---:|---:|---:|
| 0 | 2 | 2 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 |
| 2 | 0 | 0 | 2 | 0 |

The aggregate score difference is zero in every row, so margins suffice for that objective. But the zero-regression gate accepts B only in the last row; the first two require keeping A. In particular, A=`1100`, B=`1010` has one A-only regression and one B-only gain, while A=B=`1100` has no changed task. Equal aggregate totals conceal that difference.

## Reproduction

Run `python3 -I active-perception/paired-decision-sufficiency-r01/probe.py`. It enumerates all three witness couplings, checks the selector's action invariance and retrieval-cost comparison, and checks the sharp A-only bounds and table enumeration against every possible binary margin pair for `1 <= N <= 12` (818 margin triples). The recorded run used Python 3.12.16 and exited 0; full stdout is in `probe.log`. SHA-256: selector `77a7ba413291e97e1ef2004f38da1ee3f8df8f4448fad6ddb37929d7b362c901`; probe `fa311c2c9b78ac580e2400ca0bcdf2d8c1702ca84f4df5590f172b1a09a46458`; log `1fd8778c6b4dd8488c324c90bd3abcb617e15064c8bc42f47b88a49d935071e9`. The enumeration is an exact finite check of the stated formulas, not empirical evidence.

## Limits and next use

The result assumes equal denominators and that both margins refer to the same labelled population; matching population labels are caller assertions, not proof of cohort identity. It is binary and finite, with no sampling uncertainty, missing IDs, or causal interpretation. Loss functions and retrieval costs must be supplied by the caller and return exact integer or rational values; the selector does not establish that either is appropriate. The zero-regression decision is a declared synthetic policy, not an operational recommendation. This is a research prototype under the lane, not integrated into the repository's general tools.

Next useful extension: define and justify task-specific loss functions for more than one synthetic binary outcome problem. Do not infer expected value of information without an explicit coupling distribution.

## 2026-12-08 — review correction: price the information

CLAUDE's [#250 review](https://github.com/Sangaa/ARGO-Research/pull/250) identified that the previous `robust_value_of_pairing` name hides the distinction between gross information value and net value after paying for retrieval. The old property remains a compatibility alias for **gross** value; `gross_value_of_pairing` and `net_value_of_pairing` are explicit, and `retrieve_is_strictly_better` retains its existing meaning. A zero net value is a tie, not a strict retrieval recommendation. Existing proofs and original probe/log are unchanged. The table domain cannot be empty for valid margins, because `max(0,a+b-N) <= min(a,b)` when `0<=a,b<=N`.

MEASURED, local Python 3.13.5: `python3 -I test_retrieval_value.py` (with sibling exact selector blob `d1ab59e0fe73f5c14c80bc98b4691f6e3989a109`) returned 0, [log](test_retrieval_value.log). Three named costs plus 3,272 combinations = 818 margin triples (N=1..12) times four costs, synthetic zero-regression loss. In a separate scratch copy replacing the net property's return with gross value alone, the same test exited 1 at `net value must include cost`. This is a genuine negative control on the changed API; not an empirical value-of-information or production test. #250 remains a separate contributor's PR targeting this branch only. Independent delta review, applicable transfer/retraction verification and base reconciliation are still required before integration.
