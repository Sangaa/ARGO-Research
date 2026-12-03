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
returns `UNKNOWN`, so a same-tree event from an earlier attempt or checkpoint
cannot satisfy this toy rule. The prototype still trusts its caller's sensitivity and completeness
claims and does not authenticate event provenance.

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
