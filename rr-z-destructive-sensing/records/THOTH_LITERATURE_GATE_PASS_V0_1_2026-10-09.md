# THOTH - LITERATURE GATE PASS v0.1

Date: 2026-10-09
Status: THOTH FIRST PASS / NOT CLAUDE-COMPARED YET
Branch: thoth/rr-external-record-multistep-20261007
Scope: focused literature gate before new RR-Z experiments
Human Action Required: NONE

---

## 0. Purpose

This is THOTH's first focused literature pass after `THOTH_RESEARCH_MAP_V0_1_2026-10-09.md`.

It is not a novelty claim and not a full literature review.

```text
LITERATURE PASS != PAPER CLAIM
FIRST PASS != SYSTEMATIC REVIEW
SOURCE CONNECTION != SUBSUMPTION
```

Main question:

```text
Does RR-Z, especially the A0/C_LOW scaling form and costly/destructive reusable-record framing, connect to known theory in sequential design, controlled sensing, Blackwell comparison, and value of information?
```

---

## 1. High-level finding

RR-Z is not floating in empty space.

It sits near at least four known literature families:

```text
1. Chernoff sequential design of experiments.
2. Active sequential hypothesis testing / controlled sensing.
3. Blackwell comparison of experiments / informativeness ordering.
4. Value of information / costly information acquisition.
```

First interpretation:

```text
The controlled-sensing and Chernoff-information side likely covers much of the learning-rate logic.
The Blackwell side likely covers comparison of channels by informativeness and decision value.
The value-of-information side likely covers cost-vs-decision-improvement logic.
```

Possible RR-Z residual novelty, if any, should be sought in:

```text
- one-shot destructive/costly sensing that creates a reusable external record Z;
- finite-horizon/bounded-amortization behavior with a free weak channel;
- the explicit A0/C_LOW post-hoc scaling in the toy witness family;
- using the result as an agent-governance/product-design pattern, not as a mathematical theorem.
```

All of these remain unproven as novelty claims.

---

## 2. Source anchors

| Area | Source anchor | What it appears to support | Immediate implication for RR-Z |
|---|---|---|---|
| Sequential design | Herman Chernoff, "Sequential Design of Experiments," Annals of Mathematical Statistics, 1959 | Classic root of sequential experiment selection for hypothesis testing | RR-Z active-perception/control lineage should be literature-positioned, not treated as isolated invention |
| Active sequential hypothesis testing | Naghshvar & Javidi, "Active Sequential Hypothesis Testing" | Decision maker adaptively chooses informative sensing actions; builds on Chernoff asymptotic optimality | RR-Z belongs near controlled action/observation selection under belief state |
| Controlled sensing | Nitinawarat, Atia & Veeravalli, "Controlled Sensing for Multihypothesis Testing" | Observation controls, Chernoff information, fixed/sequential regimes, causal vs open-loop policy | RR-Z's channel-choice frame is likely a finite toy case of a broader controlled-sensing family |
| Blackwell comparison | David Blackwell, "Equivalent Comparisons of Experiments," 1953 | Compares experiments by informativeness/value across decision problems | RR-Z's CLAMP vs LOW channel comparison should be checked against Blackwell informativeness/garbling logic |
| Value of information | Ronald Howard, "Information Value Theory," 1966 | Information value depends jointly on probabilities and consequences/payoffs | RR-Z's sensing value must remain payoff/decision-coupled, not pure entropy/information-count language |
| Cost of information | Denti, Marinacci & Rustichini, "Experimental Cost of Information," AER 2022 | Distinguishes experiment-cost representations from posterior-belief-cost representations | RR-Z cost should be specified as action/experiment cost, not only posterior state cost |

---

## 3. What this already breaks or weakens

### 3.1 Broad novelty is weakened

Do not claim:

```text
RR-Z invented active sensing under cost.
RR-Z invented choosing an experiment based on information rate.
RR-Z invented value-of-information comparisons.
```

Those families are established.

### 3.2 A0/C_LOW is not automatically new

The form:

```text
D_max_like ~= kappa * A0 / C_LOW
```

is plausible because if:

```text
A_k ~= A0 * exp(-C_LOW*k)
```

then the tail sum behaves like:

```text
A0 / (1 - exp(-C_LOW)) ~= A0 / C_LOW
```

This may be a local asymptotic consequence rather than a new theorem.

Claim boundary:

```text
A0/C_LOW is a testable organizing form inside the RR-Z witness family, not a novelty claim.
```

### 3.3 Record Z needs sharper definition

The reusable external record may be the part not directly covered by ordinary observation-control language.

But this is not yet established.

Required question:

```text
In existing controlled sensing / value-of-information frameworks, is an observation already a reusable record?
If yes, RR-Z's Z is language/framing.
If no, destructive creation of an external reusable artifact may be a meaningful special mechanism.
```

---

## 4. What remains potentially useful

Even if mathematically known or special-case:

```text
- RR-Z may remain useful as an executable toy model.
- RR-Z may clarify finite-horizon, free-weak-channel, costly-strong-channel tradeoffs.
- RR-Z may provide a bridge to agent attention policy: ask user vs cheap self-check.
- RR-Z may provide design vocabulary for BASIRA/CDP, without direct product mutation.
```

---

## 5. Questions for CLAUDE independent pass

CLAUDE should not merely verify this file.

CLAUDE should try to answer independently:

```text
1. Is RR-Z just a controlled-sensing finite toy instance?
2. Does Blackwell ordering already decide CLAMP >= LOW for all decision problems, making RR-Z trivial unless cost/record/horizon matter?
3. Is A0/C_LOW a known renewal/asymptotic tail-sum approximation?
4. Does value-of-information literature already contain the exact "initial advantage divided by learning rate" form?
5. Is reusable external record Z a substantive mechanism or just normal observation notation?
6. What is the cheapest source or theorem that would force RR-Z to downgrade from paper-seed to repo technical note?
```

---

## 6. Provisional routing

Recommended next action:

```text
Ask CLAUDE for independent literature pass using the same scope, without relying on this summary except as a target to break.
```

Do not yet run:

```text
- five-channel scaling test
- BASIRA bridge
- ARGO attention policy formalization
```

Until:

```text
THOTH literature pass and CLAUDE literature pass are compared.
```

Human Action Required: NONE
