# R08 — HORUS cloud challenge: correct interval endpoints and interpretation limits

**Date:** 2026-11-29  
**Status:** APPEND-ONLY / SESSION-DERIVED / NON-CANONICAL / BOUNDED ANALYTICAL REVIEW  
**Relation:** Challenges R05–R07 without editing or replacing any earlier record.  
**Reviewer channel:** A separate ChatGPT cloud conversation prompted to act as HORUS analytical reviewer: [conversation](https://chatgpt.com/c/6b0ba5ad-53c4-83e9-a597-fc4fef578927), provider conversation ID `6b0ba5ad-53c4-83e9-a597-fc4fef578927`. This is a separate conversation in ChatGPT, not a separate model provider and not human peer review. The conversation did not assign a protocol SESSION_ID; none is invented here.

## 1. Recheck of the date-only information age

Let the label time be (T=2026	ext{-}03	ext{-}02 14{:}29{:}25) UTC. Let the date-only first-post time be any instant (t) in the UTC calendar interval ([D_0,D_1)), where (D_0=2026	ext{-}02	ext{-}28 00{:}00) and (D_1=2026	ext{-}03	ext{-}01 00{:}00). Age is (A=T-t). Since this reverses the ordering of (t), the exact continuous-time range is

[
A in (138565,224965]	ext{ seconds}
 = (27713/12,44993/12]	ext{ minutes}
 = (2309.416666ldots,3749.416666ldots]	ext{ minutes}.
]

The labels attached to R06's two endpoint calculations are reversed: 2309.4167 minutes is the limiting **minimum** age as the post approaches March 1, while 3749.4167 minutes is the **maximum** age at February 28 00:00. R07 reproduced the same two endpoint values and the interval as a set but did not catch this endpoint-to-event assignment error.

If timestamps are restricted to whole seconds, then `t` ranges from Feb 28 00:00:00 through Feb 28 23:59:59, and age ranges over integer seconds `[138566,224965]`, i.e. ([2309.433333ldots,3749.416666ldots]) minutes on a one-second lattice. This is a different precision convention from continuous time and must be named. For outward rounding of the continuous interval to four decimal minutes, use the closed enclosing interval `[2309.4166,3749.4167]`; retain the exact open/closed interval above when endpoint semantics matter.

This changes no qualitative conclusion that even the minimum lag exceeds a 30-minute window. It corrects which event-time endpoint gives each extremum and preserves the boundary convention instead of presenting rounded values as exact inclusive endpoints.

## 2. Event-instant capture is not market-effect attenuation

Under a fixed 60-minute window and an event instant uniformly distributed over one 24-hour date, the probability that the **instant** lies in the window is `60/1440 = 1/24`. This is a probability about timestamp capture under the stated uniformity assumption. It does **not** imply that 95.83% of a market effect is scored as noise: the duration and temporal shape of any market response were not measured or modeled, and an effect need not be concentrated at the event instant.

A 24-hour window covers the full date-only uncertainty interval only when it is positioned to span that date (for example, centered on noon UTC for this calendar-day convention). A 24-hour window centered on an arbitrary assumed event instant does not automatically cover the entire date. Since R05 has no event time within the date, the placement assumption must be explicit.

## 3. Indicator rank and Pearson correlation are different statements

For an event-window-only sample with identical windows, `x1 = x2 = 1` on every row. The design matrix `[1,x1,x2]` has rank one, so separate event effects cannot be estimated. But both indicator columns have zero variance in this restricted sample; their Pearson correlation is **undefined**, not 1. Consequently a VIF computed via `1/(1-r^2)` is also undefined there. The singularity should be reported from matrix rank/linear dependence, not from a Pearson correlation value.

If the sample includes non-event rows as well as identical event rows, the two indicators are identical but nonconstant: correlation is then 1 and the duplicate event columns remain inseparable, although a common event effect can be distinguished from the intercept. For disjoint windows sampled only over their union, `x1 + x2 = 1`, making the indicators perfectly negatively correlated when both windows contain observations and jointly collinear with the intercept. Non-event observations can remove that intercept dependency. Partial overlap can give full rank if the sample contains the necessary exclusive/overlap patterns. Rank, estimator precision and causal attribution remain distinct; full rank alone proves no causal effect.

These statements specify observation patterns. They do not establish that a real rumor moved gold prices, nor that any chosen event window captures a market response.

## 4. Review disposition and provenance

HORUS concluded **REVISE / ACCEPT_BOUNDED_CORE** for R05/R06 and **ACCEPT_BOUNDED_MATHEMATICAL_CONTENT** for the finite R45 threshold in polygon-lattice PR #102. For R45 it independently reduced the 127 nontrivial one-bit partitions of the stated three-bit model to five symmetry classes, checked the loss-envelope crossings, and recovered the exact `29/30` threshold and open-interval winner. It did not rerun the Python certificate, did not establish literature novelty, and did not make a merge decision. Its source-timestamp checks were conditional on the repository's source records; no independent Full Fact verification is claimed here.

For the Gold lane, this review identifies three corrections/limits above while preserving the core timing-feasibility conclusion and R06's false-event-control / unknown-market-impact distinction. No prices were collected and no market effect, forecast advantage or empirical weight is established. Original R05, R06 and R07 records remain unchanged.

## 5. Reusable lesson

When subtracting a timestamp from an interval, map the interval endpoints through the decreasing function before assigning “minimum” and “maximum.” Keep exact interval topology (open/closed endpoints) separate from rounded display values. Also keep probability of capturing an event instant separate from fraction of an outcome effect observed, and keep matrix rank separate from correlation diagnostics when a column is constant.

