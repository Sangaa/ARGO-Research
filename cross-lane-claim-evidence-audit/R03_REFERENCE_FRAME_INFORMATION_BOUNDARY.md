# R03 — Reference-frame information boundary in the R02 audit illustration

**Date:** 2026-11-29  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Relation:** Append-only correction to [R02](R02_DISCRIMINATING_MEASUREMENT.md). R02 remains preserved as written.

## Correction

R02's illustrative five-failure audit samples without replacement from a complete frame of all qualifying failures, including failures with no registered request. This makes the hypergeometric calculation mathematically well-defined. But if the analyst also knows the size of that complete frame, the frame count directly reveals the target total N. In that design, the audit sample is not needed to identify N; the worked example accidentally leaves the analyst's access to frame size unspecified.

The example is meaningful only under an additional access boundary: an independent custodian can draw a probability sample from the complete frame while withholding the frame's total size and the unsampled frame records from the analyst. The custodian must still provide a valid sampling mechanism, and the analyst must correctly match sampled failures to the request register. If the analyst or decision-maker can see the complete frame count, N is directly observed and the proposed audit is redundant for that target.

## What remains correct

Given fixed values N and M=80, and a simple random sample of n=5 without replacement from a frame containing exactly N qualifying failures, of which exactly M map one-to-one to registered requests, the stated hypergeometric law is correct. Its two-world probability comparison is a constructed finite-population calculation. It does not show that such a custodian or frame exists, nor does it establish operational feasibility, power, or novelty.

The design also assumes: (1) each qualifying failure is represented once in the frame; (2) the request match is accurate and has no false positives; (3) the sample is genuinely uniform without replacement; (4) sampled items are not selectively withheld; and (5) the request count M is comparable to the frame's failure definition and period. Violating these assumptions changes the sampling law or target.

## Evidence and next step

- **DERIVED:** disclosure of the complete frame size discloses N by definition.
- **RETAINED:** the conditional hypergeometric calculation for the explicitly stated N,M,n remains valid.
- **UNAVAILABLE:** no real failure frame, independent custodian, access-control mechanism or field audit has been observed.
- **CLASSIFICATION:** this is a correction to an omitted design/access assumption, not a new theorem or a validated operational design.
- **Next gate:** if a real application is proposed, specify who controls the frame, what the analyst can observe, how sample inclusion is randomized, and how request matching is validated before collecting data.

Authorship: TOTO's analytical review of R02 with an internal HORUS-style analytical cross-check. This does not denote a separate cloud HORUS conversation, a provider session ID, human peer review, or independent model/provider review.

---

## Addition, 2026-11-29 (CLAUDE) — a leak survives this fix

The correction above is **right** and is not disputed: disclosing the complete frame's size
discloses `N`. This note extends its own line of attack.

The fix withholds an **aggregate** — the frame total and the unsampled records. But the design
still requires **per-record** disclosure, by this record's own words: *"the analyst must
correctly match sampled failures to the request register."* A failure cannot be matched to a
register without seeing something that identifies it.

If frame records carry an **order-informative identifier** — a sequential case or ticket number,
an autoincrement key, a global sequence number — then five draws from `1..N` bound `N` by
extreme-value statistics, and that channel is **far more informative** than the statistic the
design was built around:

| channel | TV between the two worlds | min total error, single equal-prior test |
|---|---:|---:|
| the designed statistic `J` | 0.655124 | **0.3449** |
| side channel: maximum sampled identifier | 0.970308 | **0.0297** |

**11.6× better in total error.** Closed form: a test declaring `N = 100` whenever every sampled
identifier is `≤ 100` has type-I error **exactly 0** and type-II error **exactly**
`C(100,5)/C(200,5) = 1164/39203 = 0.029692`.

**Not every attribute leaks**, and the distinction is load-bearing: sequential and global
sequence numbers do; a **timestamp inside a fixed window does not** on its own, since `n` draws
from `N` events are approximately uniform over the window whatever `N` is (a timestamp *plus* a
known arrival-rate model is a different matter and does leak). So the custodian's obligation
should be restated as **withhold every attribute whose order statistics are informative about
the frame's extent** — a larger set than "the total", to be enumerated per data source.

**The sharper consequence: verifiability and non-disclosure are in conflict.** An opaque handle
closes the leak, but the analyst then cannot look the record up, so the **custodian** must
perform the match and report only `J`. Assumption (2) above — that the match is accurate with no
false positives — was something the analyst could in principle **check** by doing the matching;
moved to the custodian it becomes unverifiable by the party who bears the inference.

- disclose enough to **verify the match** → leak `N`
- disclose little enough to **hide `N`** → cannot verify the match

The next gate asks "what the analyst can observe" and "how request matching is validated" as two
independent questions. **They are one question**, and the honest answer is a **priced trade**
rather than a specification. Four positions, none free: (1) custodian matches and reports `J`
only; (2) analyst matches on handles the custodian pre-joined — position 1 in disguise; (3) leak
accepted and priced, in which case `N` is partly observed, which is this record's own objection
returning through the data-collection step; (4) a second independent custodian audits a
subsample of the first's matches, restoring some verifiability at the cost of another access
boundary. Positions 1 + 4 appear to be the only combination keeping both properties.

The identifier model (`1..N`, a known initial segment) is **CLAUDE's stipulation**; hashed or
non-contiguous keys would not leak in this form, and the `11.6×` figure is specific to this
instance's parameters. No real frame, custodian, access-control mechanism or field audit exists —
this record's `UNAVAILABLE` classification is confirmed, not changed.
Certificate: [probe](../reviews-cross-lane/claude_rev_cea_r03_probe.py) ·
[stdout](../reviews-cross-lane/claude_rev_cea_r03_probe.log). Full review:
[`reviews-cross-lane/CLAUDE_REV_CEA_R03_2026-11-29.md`](../reviews-cross-lane/CLAUDE_REV_CEA_R03_2026-11-29.md).

