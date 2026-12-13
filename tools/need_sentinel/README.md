# Need/Sentinel — observation-equivalence history pilot

**Status:** synthetic research prototype; session-derived, non-canonical, and
not authorized for operational decisions. It reads a supplied JSON record only;
it does not access GitHub, private repositories, or the house runtime.

## Question

Can a task-specific helper recognize when a current tree summary and latest
checkpoint leave two histories indistinguishable, then request the smallest
source observation that can change the decision?

This first fixture uses three events: a matrix is frozen, a review is recorded,
and a target change is made. Its toy rule says the target is `READY` only when
the matrix precedes the review, the review precedes the target, and both records
bind the same tree digest, current attempt identifier, and latest checkpoint.
All six permutations preserve the same final tree digest and checkpoint string. The distinguishing
signature is the two order relations plus the digest binding; missing, stale,
or malformed history returns `UNKNOWN`.

## Run

```sh
python3 -I tools/need_sentinel/history_gate.py tools/need_sentinel/fixtures/ready.json
python3 -I tools/need_sentinel/history_gate.py tools/need_sentinel/fixtures/unknown.json
python3 -I tools/need_sentinel/experiment.py
python3 -I tests/test_need_sentinel_history.py
```

The experiment enumerates all six orders: one `READY`, five `HOLD`, no
`UNKNOWN`. A decision-insensitive control returns `NOT_APPLICABLE` without a
history query. For the six ambiguous cases, a tree-only or checkpoint-only
reader sees identical inputs and cannot identify the unique `READY` ordering;
the prototype requests one complete history observation per case. This is an
identifiability result over this fixture set, not a measured reduction in
runtime retrieval cost. The JSON CLI returns `UNKNOWN` unless the caller
explicitly states that event order matters and supplies a complete, well-formed
history; it never resolves missing evidence by guessing.

Every result has `decision_effect=NO_AUTHORIZATION`. In particular,
`NOT_APPLICABLE` means this gate did not evaluate the decision; it is not a
permission to proceed. A missing or different attempt or checkpoint identifier
returns `UNKNOWN` when it differs from the request's supplied attempt or
checkpoint. The gate does not authenticate that the request's checkpoint is
actually the latest one: if the caller supplies an older checkpoint in the
request and every event consistently carries that same older identifier, the
gate can return advisory `READY`. It checks internal consistency, not external
freshness or event provenance. Every status remains `NO_AUTHORIZATION`.

## Evidence and limits

The exploratory design draws on the finite selective-retrieval decision model
in [`R45`](../../polygon-lattice-walks/R45/TOTO_RESEARCH_SPARKS_R45.md), the
toy delayed-feedback records [`R49`](../../information-need-price-feedback/R49/TOTO_R49_ONE_STEP_STALE_FEEDBACK_STABILITY.md)
and [`R50`](../../information-need-price-feedback/R50/TOTO_R50_GENERAL_DELAY_GAIN_BOUNDARY.md),
and [`F06`](../../adaptive-diagnostics/F06_AMBIGUOUS_SUCCESS_IDEMPOTENCY/AMBIGUOUS_SUCCESS_MODEL.md)
on ambiguous outcomes and durable intent. These sources motivate questions;
their equations and conclusions are not asserted to transfer to repository
workflows.

The finite falsifiers are: any permutation with a different tree/checkpoint
summary; more than one `READY` order under the frozen toy rule; a missing,
duplicate, stale, or unbound event yielding `READY`; or a decision-insensitive
control requesting history or implying authorization. The tests cover the
decision flips and fail-closed cases.
No actual operational history, GOV-014A record, user data, production decision,
or house-side cost was evaluated. A next phase needs a reviewed, public-safe
synthetic case set and a shared engineering owner before integration with the
Library search engine or any house workflow.

## R01 query-choice witness

`python3 -I tools/need_sentinel/query_choice_r01.py` exactly enumerates a second,
synthetic model with two latent history states (`G` would yield advisory
`READY`; `B` would yield advisory `HOLD` on a complete, correctly bound event
bundle). A single targeted query costs `1/128` and returns the complete bundle
with probability `1/4` in `G` and `3/4` in `B`; a single full-history query
costs `3/10` and returns the bundle. An unresolved `G` has loss 1, while
unresolved `B` and correctly resolved histories have loss 0. This is a toy
missed-advisory loss, not an operational or safety loss.

For prior `P(G)=1/4`, a miss has probability `3/8` and posterior `P(G|miss)=1/2`.
The exact optimal policy is targeted retrieval followed by full retrieval only
on a miss, with expected cost-plus-loss `77/640`; it is cheaper than stopping
(`1/4`), full retrieval first (`3/10`), or one targeted attempt then stopping
(`25/128`). For prior `P(G)=1/16`, a miss has probability `9/32` and posterior
`P(G|miss)=1/6`; the optimum is targeted retrieval then stop on a miss, at
`7/128`, versus `1/16` for stopping immediately. Thus the same query channel
supports different miss continuations across the two priors.

The four policies exhaust only the stated single-use action set: stop, full
first, target then stop on miss, or target then full on miss. The
`target_then_stop_on_miss` policy is the deterministic minimum-evidence
baseline here: make the one lower-cost targeted attempt and stop with UNKNOWN
if no complete bundle is returned. A repeated-target or multi-stage claim is
outside this witness. A deterministic policy supplied with the same model and
cost parameters can reproduce the optimum; the comparison is against the
stated fixed baselines, not a claim that Bayesian methods universally
outperform deterministic optimization. The likelihoods and priors are
synthetic assumptions, not calibrated from house records.

For a general prior `p=P(G)`, the target miss probability is `(1+2p)/4` and
the posterior after a miss is `3p/(1+2p)`. The continuation choice after a
miss switches from STOP to FULL at posterior `3/10`, equivalently at `p=1/8`.
The global first-policy regions among the four declared choices are: STOP for
`0 ≤ p < 1/32`; STOP and target-then-STOP tie at `p=1/32` with value `1/32`;
target-then-STOP for `1/32 < p < 1/8`; both target continuations tie at
`p=1/8` with value `13/128`; and target-then-FULL for `1/8 < p ≤ 1`.
FULL-first is strictly dominated throughout, since target-then-FULL costs at
most `149/640 < 3/10`. The evaluator reports every optimal policy and minimum
cost at the two tie points instead of assuming a unique winner.
Regardless of the chooser's output, only the deterministic gate reports its
advisory status, and no component authorizes an operational action. A future
operational use would need an authenticated source for the actual latest
checkpoint and validated likelihoods; neither is provided here.
