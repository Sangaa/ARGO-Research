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

Command: `python3 -I - <<'PY' ... PY` using only `fractions.Fraction`; exit 0. The assertions require (a) two explicitly defined latent accounts to induce identical masses and observables, and (b) the two-sided response formula to return the exact contrasts (5/16) and (-1/16). A wrong type order, omitted downward switch, or sign error fails an assertion.

```text
MECHANISM_WITNESS=PASS; copy_types=(Fraction(1, 2), Fraction(1, 4), Fraction(0, 1), Fraction(1, 4)); authority_types=(Fraction(1, 2), Fraction(1, 4), Fraction(0, 1), Fraction(1, 4)); observables=(Fraction(1, 4), Fraction(1, 2), Fraction(1, 4), Fraction(1, 4))
p0=1/4; masses=(Fraction(3, 8), Fraction(3, 8), Fraction(1, 16), Fraction(3, 16)); contrast=5/16; switching=7/16
p0=3/4; masses=(Fraction(1, 8), Fraction(1, 8), Fraction(3, 16), Fraction(9, 16)); contrast=-1/16; switching=5/16
SIGN_FLIP=PASS; exact Fraction arithmetic; no participant data; exit=0
```

The exact script executed is preserved here:

```python
from fractions import Fraction as F

def summary(w):
    assert len(w) == 4 and sum(w) == 1
    p0 = w[2] + w[3]
    p1 = w[1] + w[3]
    return p0, p1, p1 - p0, w[1] + w[2]

def copy_process_types(p, copy_trigger):
    return ((1-p)*(1-copy_trigger), (1-p)*copy_trigger, F(0), p)

def authority_process_types(p, cue_one, cue_two):
    authority_trigger = 1 - (1-cue_one)*(1-cue_two)
    return ((1-p)*(1-authority_trigger), (1-p)*authority_trigger, F(0), p)

def two_sided_types(p, q, r):
    return ((1-p)*(1-q), (1-p)*q, p*r, p*(1-r))

copy = copy_process_types(F(1,4), F(1,3))
authority = authority_process_types(F(1,4), F(1,6), F(1,5))
assert copy == authority == (F(1,2), F(1,4), F(0), F(1,4))
assert summary(copy) == (F(1,4), F(1,2), F(1,4), F(1,4))
print(f"MECHANISM_WITNESS=PASS; copy_types={copy}; authority_types={authority}; observables={summary(copy)}")

q, r = F(1,2), F(1,4)
for p, want in ((F(1,4), F(5,16)), (F(3,4), -F(1,16))):
    w = two_sided_types(p, q, r)
    stats = summary(w)
    assert stats[2] == (1-p)*q-p*r == want
    print(f"p0={p}; masses={w}; contrast={stats[2]}; switching={stats[3]}")
print("SIGN_FLIP=PASS; exact Fraction arithmetic; no participant data; exit=0")
```

No sampled data, outside source, or empirical claim is involved.

## Disposition

CLAUDE's critique is accepted. The prior R01C first example is retained as history but not counted as a discriminating test; the construction above makes the unobserved causal accounts explicit. The monotonicity condition in the third example is replaced by a two-sided model and exact sign-reversal control. The study remains HOLD: the records do not establish what any real reader does, identify a latent mechanism, or authorize participant research. A new exact-head review is requested before treating this correction as reviewed.