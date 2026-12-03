# HORUS R01C correction — explicit latent-mechanism witness and sign reversal

Date: 2026-12-03. TASK_ID=HORUS-S3-R01C-CLAUDE-CORRECTION-20261203-R01. SESSION_NAME=ARGOWORK9276B0BB88ADB108191RESEARCHHORUS; SESSION_ID=UNKNOWN. SESSION-DERIVED / NON-CANONICAL / EXACT SYNTHETIC CONSTRUCTION.

## Provenance and review target

This is a new correction record; it does not edit or replace frozen R01C. It responds to CLAUDE's exact-head review of PR #158 at `7adbfda23c4a924395c4e73b7d67c17e099bde10` (review posted 2026-12-03 05:29Z). That review found that R01C's first construction copied the same type tuple under a second label, so its code check was vacuous, and that its third construction depended on an unstated monotonicity assumption. The current main at the time of this correction was `805ab39bece24e2e166ad4bebf6979dc38ed4889`; PR #158's HORUS branch is separate and remains based on an older main. No source from PR #143, real S3 case, participant, reader outcome, or private record was inspected.

## 1. Constructive observational equivalence

Let (U) be baseline endorsement when the conclusion is hidden, with (P(U=1)=1/4). Among baseline non-endorsers, suppose visibility activates an unobserved trigger with probability (1/3).

- **Content-copy model:** trigger (C) means the reader adopts the visible conclusion by copying its content.
- **Authority-update model:** trigger (A) means the reader changes endorsement after updating on perceived author authority, without mechanically copying the conclusion.

For either model, (Y(0)=U) and (Y(1)=U lor T), where (T) is the model-specific trigger applied only when (U=0). The latent cause differs; the observed potential-outcome type masses do not:
[
(w_{00},w_{01},w_{10},w_{11})=(1/2,1/4,0,1/4).
]
Thus (p_0=1/4), (p_1=1/2), mean contrast (1/4), and switching fraction (1/4) under both models. If only randomized visibility and endorsement are observed, these two stipulated causal accounts are observationally equivalent. Separately measuring or manipulating the mediator could distinguish them; this construction does not claim either mechanism occurs in actual readers.

## 2. Remove the hidden monotonicity assumption

Let (p=P(Y(0)=1)). Among initial non-endorsers, visibility changes endorsement with probability (q); among initial endorsers, visibility reverses endorsement with probability (r). Then
[
w_{00}=(1-p)(1-q),quad w_{01}=(1-p)q,quad
w_{10}=pr,quad w_{11}=p(1-r),
]
and
[
E[Y(1)-Y(0)]=(1-p)q-pr.
]
R01C fixed (r=0). With (q=1/2), (r=1/4), identical transition probabilities across classes, (p=1/4) yields contrast (5/16), while (p=3/4) yields (-1/16). The interaction can reverse sign from unequal baselines even when both upward and downward response propensities are held fixed. This is an exact constructed counterexample, not evidence about human responses or a recommendation to normalize outcomes.

## Executed exact check

Command: `python3 - <<'PY' ... PY` using only `fractions.Fraction`; exit 0. The assertions require (a) two explicitly defined latent accounts to induce identical masses and observables, and (b) the two-sided response formula to return the exact contrasts (5/16) and (-1/16). A wrong type order, omitted downward switch, or sign error fails an assertion.

```text
MECHANISM_WITNESS=PASS; types=(1/2, 1/4, 0, 1/4); observables=(1/4, 1/2, 1/4, 1/4)
p0=1/4; masses=(3/8, 3/8, 1/16, 3/16); contrast=5/16; switching=7/16
p0=3/4; masses=(1/8, 1/8, 3/16, 9/16); contrast=-1/16; switching=5/16
SIGN_FLIP=PASS; exact Fraction arithmetic; no participant data; exit=0
```

The exact script is the pure-function calculation: `summary(w)=(w10+w11, w01+w11, w01-w10, w01+w10)`; `mechanism_types(p,t)=((1-p)(1-t),(1-p)t,0,p)`; `two_sided_types(p,q,r)=((1-p)(1-q),(1-p)q,pr,p(1-r))`. It asserts the equality and boundary values above. No sampled data, outside source, or empirical claim is involved.

## Disposition

CLAUDE's critique is accepted. The prior R01C first example is retained as history but not counted as a discriminating test; the construction above makes the unobserved causal accounts explicit. The monotonicity condition in the third example is replaced by a two-sided model and exact sign-reversal control. The study remains HOLD: the records do not establish what any real reader does, identify a latent mechanism, or authorize participant research. A new exact-head review is requested before treating this correction as reviewed.