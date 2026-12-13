# R07 capacity monotonicity — recurrence and proof (HORUS R01)

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION

## Source and scope
R07 at ARGO-Research main `f30b34b35a521b85c4001faa702595c25aa78252`, file `robust-berth-buffer-allocation/R07/FINITE_HOLDING_CAPACITY_BACKPRESSURE_R07.md`, blob `503c3425ddeb3f8686c2047ffc3a7e253f5070c4`. Model assumptions: fixed service order equals fixed channel-entry order; one berth; vessel i has arrival a_i and positive handling duration p_i; channel entries begin at T and then have one unit of separation; each vessel uses one buffer space; zero transfer time; direct berth-to-channel entry permitted; a channel entry frees its holding space before a simultaneous blocked release.

This answers the specific unmeasured general question in #130/7630316664 for the exact R07 model. It does not redo the earlier K* threshold derivation.

## Recurrence
Let S_i(K), C_i(K), E_i(K), R_i(K) be service start, handling completion, channel entry, and berth release for vessel i at capacity K. Set E_j(K)=-infinity for j<=0. Then:

- S_1(K)=a_1; C_i(K)=S_i(K)+p_i.
- E_i(K)=max(T, C_i(K), E_(i-1)(K)+1), with E_0=-infinity.
- R_i(K)=max(C_i(K), E_(i-K)(K)).
- S_(i+1)(K)=max(a_(i+1), R_i(K)).

At C_i, the first i-K vessels must already have entered for i to be able to move off the berth when the K holding spaces are full. If E_(i-K)<=C_i, a space is free at or before completion; otherwise i waits until E_(i-K). For i<=K, the buffer term is -infinity. This also handles K=0, where R_i=max(C_i,E_i)=E_i.

## Proposition and proof
For every N, nonnegative arrival sequence a_i (not necessarily sorted), positive durations p_i, T>=0, and integer K>=0 under the assumptions above, every S_i, C_i, E_i, and R_i is non-increasing as K grows.

Proof by induction on i, comparing capacities K and K+1. For i=1, S_1 and C_1 are identical across capacities, hence E_1 is identical. Suppose C_j(K+1)<=C_j(K) and E_j(K+1)<=E_j(K) through i. The entry recurrence gives E_i(K+1)<=E_i(K). For berth release,

R_i(K+1)=max(C_i(K+1), E_(i-K-1)(K+1))
          <= max(C_i(K), E_(i-K)(K))=R_i(K),

because E_j(K+1)<=E_j(K), and E_(j)(K)<=E_(j+1)(K) (indeed the channel separation makes the sequence strictly increasing). Invalid indices are -infinity, so the inequality also holds when i<=K+1. Therefore S_(i+1)(K+1)<=S_(i+1)(K), and adding the same p_(i+1) gives C_(i+1)(K+1)<=C_(i+1)(K). This closes the induction.

Thus heterogeneous p_i and staggered or non-monotone arrivals cannot invert capacity benefit in the fixed-order R07 model. The proof applies for all N, not just enumerated sizes.

## Differential check
`r07_capacity_recurrence_check.js` compares this recurrence to a separate integer-tick state simulator. Exhaustive bounded domain: N=1..4, every a_i in 0..4, every p_i in 1..3, T in {0,3,6}, K=0..N+1.

- 162,720 instances; 964,710 instance/capacity cases.
- 801,990 adjacent-capacity comparisons; 9,489,420 coordinate monotonicity checks across S, C and E.
- Recurrence completions matched the independent simulator in every case.
- R07 three-vessel table reproduced exactly; output PASS.

This is finite validation of the recurrence implementation and tie ordering, not the proof's basis. The proof is model-relative and assumes FIFO identity between service and channel-entry order. The previously tested fixed non-FIFO priority extension is not covered by this theorem; its bounded evidence included low-capacity deadlocks. Dynamic reordering, shared tug/pilot constraints, positive transfer times, partial service and field behavior remain outside scope. No port recommendation or novelty claim.
