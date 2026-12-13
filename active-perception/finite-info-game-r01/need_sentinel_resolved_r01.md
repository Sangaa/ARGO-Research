# R02 — resolved-state extension for the synthetic Need/Sentinel chooser

TASK_ID=HORUS-FINITE-CHOOSER-STATE-AUGMENTATION-20261203-R01  
SESSION_NAME=ARGOWORK9276B0BB88ADB108191RESEARCHHORUS  
SESSION_ID=UNKNOWN  
BASE=ARGO-Research main@c90d3e2e4faf177e3092f65b4aad4ed28e7bf017  
STATUS=DERIVED / EXACT_FINITE_REPLAY / SYNTHETIC_ONLY

## Question and falsifier

Can the payoff in Need/Sentinel #236 be represented by the fixed terminal-loss Bellman contract in #238 without changing values and all optimal policy ties? If not, is one observed resolved/unresolved bit sufficient and necessary for this declared model?

Falsifiers: a changed exact value or tie set at any published anchor; any mismatch across the frozen 1,025-prior rational grid; a reachable pair of histories with the same belief and remaining-query mask that does not require different future values; or a failed reproduction of the #238 fixed-loss boundary.

## Sources and exposure

- #236 merged at c90d3e2e4faf177e3092f65b4aad4ed28e7bf017; tools/need_sentinel/query_choice_r01.py blob e6a401e65c899420cd7d9cdd63bfbd021adc1249.
- #238 merged finite solver source active-perception/finite-info-game-r01/solver.py, blob 065d906689172badb5205cb8e376e4e36b52b8ee.
- The prior state-augmentation design checkpoint is Research #130 comment [7369383543](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7369383543); this record implements and cross-checks that candidate.
- HORUS is the current session; no separate-session or cross-provider validation is claimed here.

## Model and result

Let \(G\) mean a complete correctly bound bundle would yield advisory READY, and \(B\) advisory HOLD. The prior is \(p=P(G)\). TARGET costs \(1/128\), succeeds with probabilities \(1/4\) in \(G\) and \(3/4\) in \(B\); FULL costs \(3/10\) and always resolves. An unresolved STOP loses 1 only in \(G\). Any successful complete bundle removes that missed-advisory loss. Every outcome remains NO_AUTHORIZATION.

The sufficient state is \((p,z,A)\): posterior \(p\), observed resolution flag \(z\in\{U,R\}\), and remaining single-use query set \(A\). For \(R\), STOP has value zero and every remaining query has positive cost, so \(V(p,R,A)=0\). For \(U\), STOP costs \(p\), FULL costs \(3/10\), and TARGET miss probability and posterior are
\[
q_m(p)=\frac{1+2p}{4},\qquad p_m=\frac{3p}{1+2p}.
\]
Thus
\[
V(p,U,\{T,F\})=\min\!\left\{p,\frac{3}{10},\frac{1}{128}+\frac{1+2p}{4}\min\!\left(\frac{3}{10},\frac{3p}{1+2p}\right)\right\}.
\]
TARGET success transitions to \(R\); a miss remains in \(U\). The query mask removes TARGET after either outcome. This exactly reproduces the four policy costs in #236.

The bit is necessary for this model, not just convenient. At prior \(p=1\), TARGET success has probability \(1/4\), and miss has probability \(3/4\); both leave posterior \(p=1\) and only FULL available. The success branch is resolved and has continuation value 0. The miss branch is unresolved and has value \(3/10\). These reachable states have the same posterior and query mask but different values, so a representation omitting \(z\) is not Markov for this payoff. This is a counterexample to collapsing the two states, not a claim that every solver needs this representation.

## Exact checks

The exact rational DP matches #236's direct policy enumeration:

| Prior \(p\) | Exact value | All optimal policies |
| --- | ---: | --- |
| \(1/4\) | \(77/640\) | TARGET, then FULL on miss |
| \(1/16\) | \(7/128\) | TARGET, then STOP on miss |
| \(1/32\) | \(1/32\) | STOP; TARGET then STOP on miss |
| \(1/8\) | \(13/128\) | TARGET then STOP or FULL on miss |
| \(1\) | \(149/640\) | TARGET then FULL on miss |

An exhaustive regression on \(p=i/1024\), \(i=0,\ldots,1024\), compared recursive Bellman values and complete minimizer sets against separately computed closed-form costs: all 1,025 points matched.

The actual #238 solver was loaded from the cited source blob and run on the one-state \(G\) boundary with its fixed terminal loss of 1. It returned STOP=1, ASK:TARGET=129/128, and ASK:FULL=13/10; it cannot express the #236 success payoff, where TARGET→FULL costs \(149/640<1\). This reproduces NO_FIT_AS_IS under the original contract. The state-augmented DP returns \(149/640\) at the same boundary.

Commands, executed on a scratch snapshot of the exact cited source files:

```sh
python3 -I active-perception/finite-info-game-r01/verify_need_sentinel_resolved_r01.py
python3 -I tests/test_need_sentinel_resolved_state.py
```

Both exited 0; the certificate checked the source solver, R01 chooser, 1,025 exact priors, boundary policy sets, minimal-state witness and NO_AUTHORIZATION marker. This finite grid is regression evidence, not a general theorem, model calibration or operational validation.

## Failed checks and corrections retained

The first integrated certificate run failed because the direct chooser uses lowercase policy labels while the new solver uses uppercase labels. A normalization map was added; numerical values already matched. The next test run caught a wrong expected value in the new unit test: \(7/128\) belongs to \(p=1/16\), while at \(p=1/8\), TARGET→STOP costs \(1/128+(5/16)(3/10)=13/128\). The test expectation was corrected, after which certificate and five tests passed. These were comparison/test-fixture defects, not changes to the model.

## Limits and next gate

This is a two-state synthetic example with declared likelihoods and losses. It provides no operational frequencies, retrieval-cost estimate, production behavior, scientific novelty result or authorization. The generic #238 solver is unchanged; this certificate is a separate state-augmented reference recurrence. Next gate: exact-head engineering/adversarial review through the existing research mailbox; do not treat this record as acceptance, merge approval, or independent validation.
