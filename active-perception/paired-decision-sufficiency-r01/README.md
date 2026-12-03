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

More generally, let `Γ(m)` be all joint tables compatible with the observed margins `m`, and let `Opt(γ)` be the minimizing actions for a declared loss at table `γ`. There is a single action that is optimal under every compatible table exactly when `intersection_{γ in Γ(m)} Opt(γ)` is nonempty. If it is empty, margins cannot select an oracle-optimal action for every compatible pairing. The accompanying `selector.py` implements this finite check for caller-supplied exact loss functions. A minimax or regret-tolerant decision may still be possible without IDs; claiming an expected value of retrieving IDs also requires a model for the distribution of pairings and retrieval cost.

## Minimal witness

Take four shared task IDs, with two successes under each method. Three joint tables are compatible with those same margins:

| Neither succeeds | A-only success | B-only success | Both succeed | Net B−A |
|---:|---:|---:|---:|---:|
| 0 | 2 | 2 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 |
| 2 | 0 | 0 | 2 | 0 |

The aggregate score difference is zero in every row, so margins suffice for that objective. But the zero-regression gate accepts B only in the last row; the first two require keeping A. In particular, A=`1100`, B=`1010` has one A-only regression and one B-only gain, while A=B=`1100` has no changed task. Equal aggregate totals conceal that difference.

## Reproduction

Run `python3 -I active-perception/paired-decision-sufficiency-r01/probe.py`. It enumerates all three witness couplings, checks the selector's action invariance, and checks the sharp A-only bounds and table enumeration against every possible binary margin pair for `1 <= N <= 12` (818 margin triples). The recorded run used Python 3.12.16 and exited 0; full stdout is in `probe.log`. SHA-256: selector `086b179d830d3e41fa1c03b82ec00abfe1da9addf45725c899fc42df7abfc500`; probe `210211e6f8dd38f7d8aa5942c1ff64b61cf65816279931af9331172ce0f2e836`; log `b74ad3dc0974980d147e4b65b2faea08bda98e97d71048c95c41ecd73391de78`. The enumeration is an exact finite check of the stated formulas, not empirical evidence.

## Limits and next use

The result assumes equal denominators and that both margins refer to the same labelled population; matching population labels are caller assertions, not proof of cohort identity. It is binary and finite, with no sampling uncertainty, missing IDs, or causal interpretation. Loss functions must be supplied by the caller and return exact integer or rational values; the selector does not establish that a loss is appropriate. The zero-regression decision is a declared synthetic policy, not an operational recommendation. This is a research prototype under the lane, not integrated into the repository's general tools.

Next useful extension: model retrieval cost and a declared distribution or robust criterion over compatible tables. Do not infer expected value of information without an explicit coupling distribution.
