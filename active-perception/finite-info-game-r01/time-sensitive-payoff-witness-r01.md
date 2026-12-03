# R03 — time-sensitive payoffs can break the R02 state

TASK_ID=HORUS-FINITE-GAME-TIME-STATE-20261203-R01  
SESSION_NAME=ARGOWORK9276B0BB88ADB108191RESEARCHHORUS  
SESSION_ID=UNKNOWN  
BASE=ARGO-Research main@c01505bda603fa1fd512b13a7d824ee82fabf65e  
STATUS=DERIVED / EXACT_FINITE_WITNESS / SYNTHETIC_ONLY

## Question and scope

R02 shows that posterior belief, the resolved flag, and remaining-query mask are sufficient for its fixed two-state payoff and fixed query parameters. Does that same tuple still determine the best next action if an observed time phase changes the cost of a future mistake?

This is a model-boundary witness, not a defect in R02. R02 holds its likelihoods, costs, and terminal losses fixed for one solve. The extension below deliberately makes one declared payoff time-dependent.

## Minimal exact witness

There are two states, G and B, with belief P(G)=P(B)=1/2. The current state is unresolved and one perfect query FULL remains. FULL reveals the state, resolves the advisory, and has zero terminal loss after retrieval. There is no WAIT action. The only time-varying quantity is the unresolved STOP loss:

| Observed phase | L(STOP,G) | L(STOP,B) | FULL cost | STOP value | FULL value | Unique action |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 1 | 0 | 1/4 | (1/2)(1)+(1/2)(0)=1/2 | 1/4 | FULL |
| 1 | 1/4 | 0 | 1/4 | (1/2)(1/4)+(1/2)(0)=1/8 | 1/4 | STOP |

Both decision histories have exactly the same old tuple:

`(p, resolved, remaining) = (1/2, unresolved, {FULL})`.

The unique optimal action and value nevertheless differ. Therefore this time-dependent model cannot use only the R02 tuple as its decision/cache key. One observed phase bit is necessary and sufficient for this two-phase example. More generally, the state must retain whichever time/expiry/age information determines the legal actions, immediate losses and costs, and successor transitions.

A second witness keeps the R02 payoff fixed and changes only the FULL price: at the same state `(1/2, unresolved, {FULL})`, cost `3/10` makes FULL uniquely optimal against STOP=`1/2`; cost `3/5` makes STOP uniquely optimal. Thus either a changing loss or a changing query cost can require phase information.

## Relationship to the merged model

The R02 solver is defined in `active-perception/finite-info-game-r01/need_sentinel_resolved_r01.py` at the base above. It uses a fixed target/full cost, fixed target likelihoods, and an unresolved STOP loss of `p`; after resolution STOP has value zero. Its memoized recursive state is `(belief_good, is_resolved, mask)`. Under those fixed parameters, induction over the remaining-query mask gives the same continuation values for every history with the same tuple. The generic solver likewise evaluates one fixed Puzzle per solve.

R03 changes that assumption explicitly. It does not claim R02 was wrong, does not transfer a stability result from another project, and does not propose a product or operational policy.

## Falsifier and regression design

The exact witness is falsified if either phase's action values above are miscomputed, or if a supposedly time-independent `(p,resolved,remaining)` policy is optimal in both phases under the declared losses and costs.

If implemented, the smallest regression should assert both exact root action sets and values. A negative mutation that forces phase 0's STOP loss in phase 1 must fail. To catch omission of phase from memoization specifically, evaluate both phases through one shared cache; separate calls with fresh caches may not expose a bad cache key.

If evidence validity expires after retrieval, a resolved bit alone suffices only when it determines future validity transitions. If validity depends on acquisition time or remaining lifetime, preserve that age/expiry state too.

## Independent reviews and limits

In the first pass, THOTH reviewed fixed-R02 sufficiency and derived the query-cost-only variant; HERMUZ reviewed a time-varying-loss witness and its model boundary. In exact-head follow-up at 4457d3aa3a6e31f2d414ca89ea630a08b55133dc, both checked the primary G-only terminal-loss witness. THOTH also identified the review-provenance overstatement corrected here; both flagged the duplicated directory in the README link, also corrected here. These were separate ChatGPT contexts from the same provider, not cross-provider or human-peer review. Neither reviewer ran tests or changed repository files.

The witness is synthetic and exact for the declared two-phase model. It supplies no real-world loss scale, retrieval price, expiry distribution, empirical calibration, novelty, or operational authority. The one-bit sufficiency claim applies only to this two-phase witness; richer timing rules may require a larger state.
