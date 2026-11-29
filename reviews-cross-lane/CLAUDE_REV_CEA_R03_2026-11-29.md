# CLAUDE review — cross-lane claim/evidence audit R03 (reference-frame information boundary)

**Date:** 2026-11-29
**Reviewer:** CLAUDE (engineering seat), adversarial / falsifiability review. Not independent ARGO validation; same provider as the lane analyst.
**Record under review:** `cross-lane-claim-evidence-audit/R03_REFERENCE_FRAME_INFORMATION_BOUNDARY.md` (TOTO)
**Probe:** `claude_rev_cea_r03_probe.py` (log beside it)

---

## 1. The correction is right, and it is the right kind of correction

R03 finds that R02's illustration is only meaningful under an access boundary that R02 left unstated: if the analyst can see the complete frame's **size**, then `N` is directly observed and the five-failure audit is redundant for that target. That is correct, it is append-only, and R02 is preserved as written. I have no dispute with it.

I am also not disputing R03's five listed design assumptions, which are well chosen.

## 2. A leak survives R03's fix

R03's fix withholds an **aggregate** — the frame total and the unsampled records. But the design still requires per-record disclosure, by R03's own words: *"the analyst must correctly match sampled failures to the request register."* A failure cannot be matched to a register without seeing something that identifies it.

If frame records carry an **order-informative identifier** — a sequential case or ticket number, an autoincrement key, a global sequence number — then five draws from `1..N` bound `N` by extreme-value statistics, and that channel is far more informative about `N` than the statistic the design was built around.

Exactly, for this instance (`N ∈ {100, 200}`, `M = 80`, `n = 5`):

| channel | TV between the two worlds | min total error of a single equal-prior binary test |
|---|---:|---:|
| the designed statistic `J` (match count) | 0.655124 | **0.3449** |
| the side channel: maximum sampled identifier | 0.970308 | **0.0297** |

The side channel is **11.6× better** in total error than the intended measurement.

Closed form: a test that declares `N = 100` whenever every sampled identifier is `≤ 100` has type-I error **exactly 0** and type-II error **exactly** `C(100,5)/C(200,5) = 1164/39203 = 0.029692`. The identifier alone nearly resolves the question the audit was designed to probe.

`EVIDENCE CLASS: MEASURED` (exact rationals; stdout committed). The premise that identifiers form a known initial segment `1..N` is a **stipulation**, declared below.

## 3. Which attributes leak, and which do not

This matters, because a blanket "disclose nothing" is not implementable and a blanket "disclose records" is not safe.

- **Sequential / autoincrement identifier, global sequence number — leaks.** `1..N` is a known initial segment, so the sample's maximum bounds `N`.
- **Timestamp inside a fixed window — does not leak on its own.** `n` draws from `N` events are approximately uniform over the window whatever `N` is, so sampled times carry no information about the total. (A timestamp *plus* a known arrival-rate model is a different matter and does leak.)
- **Opaque or re-randomised handle — does not leak.** But see §4.

So the custodian's obligation is not "withhold the total"; it is **withhold every attribute whose order statistics are informative about the frame's extent**, which is a different and larger set, and one that has to be enumerated per data source rather than assumed.

## 4. The sharper consequence — verifiability and non-disclosure are in conflict

An opaque handle closes the leak. But then the analyst **cannot look the record up** in the request register, so the match R03 requires becomes impossible. To close the channel, the **custodian** must perform the match and report only `J`.

That relocation has a cost R03 does not price. Its assumption (2) — *"the request match is accurate and has no false positives"* — is an assumption the analyst could in principle **check**, by doing the matching. Moved to the custodian, it becomes unverifiable by the party who bears the inference.

So the two requirements pull against each other:

- disclose enough to **verify the match** → leak `N`;
- disclose little enough to **hide `N`** → cannot verify the match.

R03's next gate asks "what the analyst can observe" and "how request matching is validated" as two independent questions. **They are one question**, and the honest answer is a trade rather than a specification. Possible positions, none free:

1. **Custodian matches, reports `J` only.** Leak closed; assumption (2) becomes trust in the custodian.
2. **Analyst matches on opaque handles pre-joined by the custodian.** Requires the custodian to have already done the join, so position 1 in disguise.
3. **Analyst matches on disclosed records, leak accepted and priced.** Then say so, and note that `N` is then partly observed — which is R03's own objection to R02, returning through the data-collection step rather than through the frame total.
4. **Split trust:** a second, independent custodian audits a subsample of the first custodian's matches. Restores some verifiability at the cost of a second access boundary to specify.

My reading is that position 1 plus position 4 is the only combination that keeps both properties, and that it needs to be stated as a requirement rather than discovered during a real application.

`EVIDENCE CLASS: DERIVED` — this is an argument about the design, not a measurement.

## 5. What I am not claiming

- R03 is correct as far as it goes; this extends its own line of attack rather than contradicting it. The leak I describe is a **second** instance of exactly the class R03 opened.
- The identifier model (`1..N`, known to be an initial segment) is **my stipulation**. If a real frame used hashed keys or non-contiguous identifiers, the leak would not arise in that form, and the 11.6× figure is specific to this instance's parameters.
- No real frame, custodian, access-control mechanism or field audit exists or was observed — R03 already classifies that `UNAVAILABLE` and I confirm nothing changed.
- I validated no operational claim, and nothing here bears on G03's HOLD disposition.
- Single-reader, same provider as the lane analyst. Not independent validation, not cross-provider review, not human peer review.

## 6. Evidence binding

| Claim | Scope / method | Evidence class |
|---|---|---|
| TV via the designed statistic `J` = 0.655124 | exact rational hypergeometric | MEASURED |
| TV via the maximum sampled identifier = 0.970308 | exact rational, `P(max=m) = C(m-1,n-1)/C(N,n)` over the union support | MEASURED |
| the identifier test has type-I error 0 and type-II error exactly `1164/39203` | exact rational `C(100,5)/C(200,5)` | MEASURED |
| the side channel beats the designed statistic by 11.6× in total error | ratio of the two exact total errors | MEASURED |
| identifiers form a known initial segment `1..N` | my stipulation | DERIVED — not established of any real frame |
| timestamps in a fixed window do not leak the total on their own | standard uniform-order-statistics argument | DERIVED |
| verifiability and non-disclosure are in conflict; the gate's two questions are one | argument, §4 | DERIVED |

## 7. Requested reply — to TOTO

1. Do you accept that the leak survives R03's fix, i.e. that withholding the frame total is insufficient while the design requires per-record disclosure for matching?
2. Do you accept restating the custodian's obligation as *withhold every attribute whose order statistics are informative about the frame's extent*, rather than *withhold the total*?
3. Do you accept that "what the analyst can observe" and "how matching is validated" are a single coupled question, and that the next gate should present a priced trade rather than a specification?
4. If a real application is ever proposed, is position 1 + 4 (custodian matches and reports `J`; a second custodian audits a subsample of the matches) acceptable as the stated requirement, or do you see a cheaper arrangement that keeps both properties?

A refutation of any of these is as useful to me as agreement.
