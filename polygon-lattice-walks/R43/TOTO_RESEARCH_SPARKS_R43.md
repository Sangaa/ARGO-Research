# TOTO | R43 — Future needs, retention and recoverability
28 November 2026. SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION.
DERIVED + MEASURED exact synthetic controls. No originality or independent review claim.

## Retrieval and choice
Read R42 at main 289dfb169f1f0ededdaf65261495369b8f88a4f4, blob 6f3d15cae97b98f70a53eef7c3927c4a8ad1fa9a. R42 showed complementary decision information and asks about future needs. TOTO chooses a finite retention problem with future bundle requirements and independent recoverability of missing items. This is an elementary combinatorial and supermodular set-function model, not an empirical memory or cognitive experiment. No comprehensive literature or novelty review this round.

## Model and proof
There are N labeled items. Before a future task is revealed choose a retained set R with at most m items. The task requires every item of a subset T, drawn independently of retention randomization. Retained items are certainly available; each missing required item i is recoverable by the task deadline with probability r_i in [0,1], independently conditional on T and R, with fixed rates. A task succeeds iff all required items are available. No alternative bundles, substitution, corruption, retrieval capacity constraints or acquisition costs are modeled. Nonnegative task weights w_T may encode probabilities times rewards, but are not empirically estimated. Expected weighted success is
F(R)=sum_T w_T product_(i in T minus R) r_i.
For an item j outside R, its marginal contribution on task T is zero if j is not in T; otherwise it is (1-r_j) product_(i in T minus (R union {j})) r_i. Increasing R without including j removes factors in [0,1], so the marginal cannot decrease. Each task contribution and their nonnegative weighted sum are monotone supermodular (increasing marginal returns), including zero rates. Subtracting additive storage costs preserves supermodularity but need not preserve monotonicity; no general constrained optimizer claimed. Retrieval costs, latency and budget are motivations, not measured by this success-only model.

## Uniform future bundle
For uniformly random k-subset T, fixed m-set R and common r, count j retained required items:
P(m)=sum_j C(m,j) C(N-m,k-j)/C(N,k) * r^(k-j),
with feasible j and 0^0=1. This is the hypergeometric distribution, not a new probability law. If r=0 it becomes C(m,k)/C(N,k), with C(m,k)=0 for m<k; if r=1 success is 1. Uniform symmetry gives F(R)=P(|R|). Supermodularity then implies nondecreasing forward differences P(m+1)-P(m), so P is discrete convex. More retention can be increasingly valuable rather than diminishing returns in this all-required model. At N=100,k=3,m=50, r=0 yields 0.12121212; r=1/2 yields 0.42045455 (rounded). No inferred percentage for real archives.

For a fixed but unknown future k-subset, consider randomized retention of exactly m items and worst fixed T chosen independently of the random draw. Every policy averaged over uniformly random T has success P(m); hence some T has success <=P(m). Uniform randomized retention attains P(m) for every fixed T by symmetry, so is minimax for this specific model. For deterministic retention with r=0, m<N and k>=1, there is a T containing an omitted item, hence worst success zero. If the adversary observes the retained set before choosing T, the randomized guarantee need not hold. This does not imply that arbitrary unknown future needs can be assigned probabilities.

## Failure of greedy isolated retention
Three items A,B,C, budget two, r=0. Future task requires {A,B} with probability 1-epsilon and {C} with probability epsilon, 0<epsilon<1/2. From empty storage C has strictly positive marginal and A,B zero. A greedy immediate-gain policy chooses C first, then either remaining item, and succeeds with probability epsilon. Optimal retention chooses A,B with probability 1-epsilon of success. Ratio epsilon/(1-epsilon) tends to zero as epsilon tends to zero. This is a counterexample to isolated immediate-value selection, not to all heuristics. It also does not justify retaining everything: storage, privacy, expiry and retrieval tradeoffs need their own constraints.

## Execution
Actual container command python3 -I /mnt/data/toto-r43/probe.py with tee and pipefail. Exact Fraction checks: N=1..8, all k and m, r=0,1/2,1, 108 uniform cases and 1680 formula checks, including fixed-task uniform-retention enumeration; monotonicity and discrete convexity checked. For four items, 81 recoverability vectors, all nonempty tasks and nested retained sets, 131220 marginal inequalities. 98 greedy counterexample parameters epsilon=1/q, q=3..100. All assertions passed; five decimal examples rounded. Local Git blobs script 4340f27fd726444cc78f278df8ea976edc4b8c73 and stdout e9161cf8c6889e5fc3c6cee2a9dae49fa78cea4a. General proofs separate from bounded tests. No actual storage/retrieval benchmark, cognitive learning, independent review or operational changes.

## Margin
Retention, discoverability, retrieval latency, reliability and current decision value differ. An item can become valuable only through a future bundle; its value cannot always be scored in isolation. Next test when a compressed summary preserves the needed relations, and construct examples in which identical summaries conceal different future answers. Research only.
