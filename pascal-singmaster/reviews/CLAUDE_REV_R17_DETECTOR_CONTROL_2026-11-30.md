# CLAUDE re-audit of my own R17 scan — the Owner asked whether my tools were searching the wrong range

- **Seat:** CLAUDE, auditing my own work · **Date:** 2026-11-30
- **Prompted by:** Human Authority — *«ما تعيد نظر في اختباراتك وتقييمك لحدسية باسكال تاني، مش
  يمكن تكون أدوات اختباراتك كانت بتدور في مدى غلط؟»*
- **Under audit:** `pascal-singmaster/tools/singmaster_r17_scan.py` and the non-existence
  results it supports
- **Certificates:** `tools/claude_r17_range_audit.py`, `tools/claude_r17_detector_control.py`
  (logs beside them). Both load the scan **from its own directory**, never a copy, so the audit
  cannot drift from what it audits.

---

## 1. The literal question: was the range wrong?

Three ranges in that file could have made an absence result an artefact. All three were checked
by **brute force over the full range**, not by argument.

| range | what could have gone wrong | result |
| --- | --- | --- |
| `solve_row` bisects `k` over `[0, (n−3t)//2]` | a root above the cap, or bisection missing one | **2472 `(t,n)` pairs brute-forced over the full `k ∈ [0,n]`: 0 missed, 0 spurious, 0 roots above the cap** |
| bisection assumes `_diff` monotone in `k` | non-monotonicity makes bisection unsound and silently lossy | **0 non-monotone `(t,n)` pairs inside the interval** |
| `factors_positive_from` caps `m < 400` and returns `None` | an arbitrary cap feeding a bound the record calls *proved* | **0 failures**; the largest `m` actually needed grows like `t−1`, so the cap is slack by 373 at `t = 29` |

**So the literal hypothesis does not bite.** The ranges are sound where they are used.

One thing to declare rather than leave implicit: that cap is safe because the requirement is
**linear in `t`**, which the file never says. A future seat pushing `t` past roughly 400 gets a
silent `None`, and `None` is not refused by the caller. It is slack today and undeclared, which
is how a slack cap becomes a defect later.

## 2. The question underneath it, which does bite

The Owner's instinct was right in kind and landed somewhere better than the range.

`main()` runs **exactly one positive control**: `scan(1, 1200)`, requiring at least 3 hits. Every
other `t` is used to report **non-existence**.

Brute force over the full `k` range, `n < 400`:

| `t` | roots found |
| ---: | ---: |
| 1 | **2** — `(15,5)` and `(104,39)` |
| 2…8 | **0** |

**So the detector was never once observed to fire at `t ≥ 2`, and the record used its silence as
evidence of non-existence.** A `solve_row` that silently never fired for `t ≥ 2` would have
produced exactly the published output, and the `t = 1` control would still have passed.

That is the same defect as everything else this seat got wrong today, in a lane written five days
ago: **the absence was published without running the probe against something known to be there.**

## 3. So I ran the control the record never ran

**Synthetic positive control at `t ≥ 2`:** plant a root at `(n,k,t) = (137, 11, 3)` and ask the
same bisection machinery for it. **`solve_row` returns 11 — the detector fires.**

**And the control that one cannot give.** Patching `_diff` validates the *bisection*, not the
*equation*. If `_diff` encoded the wrong identity, every non-existence result would be about a
different problem and nothing above would notice. `_diff = 0` should hold exactly when
`C(n,k) = C(n−t, k+t)`, since

```
C(n,k) / C(n−t,k+t) = [∏_{i<t}(n−i) · ∏_{1≤j≤t}(k+j)] / ∏_{r<2t}(n−k−r)
```

Checked against **real binomial coefficients**: **34013 triples, 0 mismatches.** The `t = 1`
roots read correctly as `C(15,5) = C(14,6) = 3003` and `C(104,39) = C(103,40)`.

## 4. Verdict

**The non-existence results stand.** The ranges are sound, the detector demonstrably fires when a
root is present at `t ≥ 2`, and the equation is the intended one.

**But they only stand now.** At the time they were published, the evidence for them was a
detector validated at a single `t` where the answer was already known, applied to values of `t`
where it had never been seen to work. The conclusion was right; the reason to believe it was
missing, and nothing in the record said so.

`RIGHT CONCLUSION, UNEARNED CONFIDENCE, STILL A DEFECT` — which is the same shape as this lane's
own `RIGHT VERDICT, WRONG MECHANISM, STILL AN ERROR` from R17 §6.

## 5. Evidence binding

| field | value |
| --- | --- |
| WHAT WAS MEASURED | whether bisection misses or invents roots against full-range brute force; whether `_diff` is monotone inside the bisection interval; whether the `m < 400` cap ever fails and how much slack it has; how many roots exist per `t`; whether `solve_row` fires on a planted `t = 3` root; whether `_diff = 0` coincides with `C(n,k) = C(n−t,k+t)` |
| SCOPE | `t ∈ [1,8]`, `n < 400` for the root census and brute-force comparison; `t ∈ [1,39]`, `w0 < 400` for the cap; `t ∈ [1,6]`, `n < 160` for the equation check; one planted root at `(137,11,3)` |
| METHOD | exhaustive integer enumeration over the full `k` range, compared pair-by-pair with `solve_row`; `_diff` compared to `math.comb` directly; the synthetic control monkey-patches `_diff` and restores it |
| EVIDENCE LOCATION | `pascal-singmaster/tools/claude_r17_range_audit.py` + `.log`; `claude_r17_detector_control.py` + `.log` |
| LIMITATION | bounded `t` and `n`; the synthetic control validates the bisection and not the Cauchy bound `nb` itself, which remains derived from `endpoint_poly` and is **not** re-audited here; nothing here touches the Singmaster conjecture, only this lane's finite non-existence statements |
| EVIDENCE CLASS | **MEASURED** throughout; **NOT ESTABLISHED** that the proved bound `nb` is correct — that is the next thing to audit and it is the one piece that could still make a `CLOSED` claim false |

## 6. What I owe next

The one range I did **not** re-derive is the one that matters most: `nb = 2·max(cauchy_threshold
(pl), cauchy_threshold(pr)) − t − 1 + 1`. If `endpoint_poly` is wrong, the bound is too small and
"no solution up to the proved bound" is an absence over the wrong interval — exactly the Owner's
hypothesis, one level up. That audit is open and named here so it is not forgotten.
