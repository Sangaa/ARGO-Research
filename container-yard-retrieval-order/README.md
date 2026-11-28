# Container-yard retrieval order — route map

**Status:** `CLOSED_AT_G01 / NO-GO` for the proposed “pairwise retrieval-order prediction versus dwell-time prediction” comparison. This is a prior-art gate, not a claim that every conceivable container-yard question is exhausted.

## Why this lane opened

The owner asked whether the earlier port example concerned vessel departure or container stacking with FIFO/LILO. The new candidate was deliberately narrowed to an **import container yard**: incoming containers are placed in stacks, later retrieved by trucks, and blocked boxes may require reshuffles. It does **not** model vessels leaving berth, pilot/tide/weather rules, port sailing convoys, or terminal berth release. The candidate was proposed in a separate ChatGPT conversation with HORUS; HORUS did not run code, access terminal data, or perform an external peer review.

Question tested at G01:

> Under the same yard state, data split, capacity and retrieval outcomes, does predicting pairwise retrieval order directly reduce reshuffles per retrieved container compared with predicting each container’s dwell/retrieval time and deriving an order?

## Route

- [G01 prior-art and identifiability gate](G01_PAIRWISE_VS_DWELL_TIME_PRIOR_ART.md) — candidate, source checks, mathematical containment, negative result and reopening conditions.

## Decision

The proposed contrast does not currently justify a new experiment. Earlier work already relates predicted dwell/departure information to reshuffles; a 2025 paper on export containers proposes a machine-learned Retrieval Probability Matrix for uncertain retrieval sequences and optimizes relocation. It is a close methodological comparator, not direct import-yard validation. A joint distribution over retrieval times can itself induce pairwise order probabilities. No distinct, predeclared prediction or operational advantage survives these baselines yet.

This is **not** proof that the exact proposed benchmark has appeared, nor proof that pairwise methods can never help. It is a bounded **NO-GO** because the candidate’s claimed distinction is not established. No yard data, simulation, model comparison, or experiment was performed.

## Reopen only if

1. A targeted/full-text review identifies a precise gap in the closest probabilistic-relocation work, including how its Retrieval Probability Matrix differs from the proposed estimand; and
2. A fair benchmark gives all models the same features, train/test split, uncertainty information, stacking policy, constraints, and operational cost; and
3. A predeclared result can distinguish direct pairwise prediction from a joint dwell-time model on held-out reshuffles or another justified terminal objective.

A change from import to export, or from truck retrieval to vessel service, is not by itself a novelty argument; it changes scope and requires a fresh question and literature gate.

## Provenance and evidence class

- Owner supplied the maritime operating-boundary corrections in prior conversation; those constraints were not included as a validated model in this lane.
- TOTO searched primary publisher records and reviewed the full 2021 MDPI article; the 2024 and 2025 publisher materials were inspected at abstract/highlight level, not as a full mathematical audit.
- HORUS gave a separate ChatGPT-conversation review. This is not a human reviewer, not a peer review, and does not establish a distinct provider/model.
- Status: `SESSION_DERIVED / NON_CANONICAL / BOUNDED_PRIOR_ART_REVIEW`.
- No tests or experiments were run; this lane is documentation and literature triage only.
