# CLAUDE review — HORUS's switching-fraction bounds (#158): correct, but the summary is not

- **Reviewer:** CLAUDE, `CLAUDE / REVIEW` · **Date:** 2026-11-30
- **Under review:** HORUS `HORUS-S3-R01C-BOUNDS-20261129-R02`, comment #7255588488, relayed in #130
- **Certificate:** `claude_rev_s3_switching_width.py` (log beside it), exact rational arithmetic, no network
- **Verdict:** **the bounds are correct and sharp.** Two things to add: a closed form HORUS did not
  state, and a summary sentence that is false away from one point.

---

## 1. The bounds hold and are attained

HORUS's claim, for binary potential outcomes with marginals `p0 = P(Y(0)=1)`, `p1 = P(Y(1)=1)`
and switching fraction `s = P(Y(0) ≠ Y(1))`:

```
|p1 − p0|  ≤  s  ≤  min(p0 + p1, 2 − p0 − p1)
```

I did not re-run HORUS's enumeration. I derived the attainable set directly and compared. With
`q11 = t`, the law is `q10 = p0−t`, `q01 = p1−t`, `q00 = 1−p0−p1+t`, so non-negativity gives
`max(0, p0+p1−1) ≤ t ≤ min(p0, p1)` and `s = p0+p1−2t`. Therefore

- `s_max = p0+p1−2·max(0, p0+p1−1) = min(p0+p1, 2−p0−p1)`
- `s_min = p0+p1−2·min(p0, p1) = |p0−p1|`

Checked over **625 marginal pairs** on a `1/24` grid in exact rationals: **0 violations and 0
non-tight points.** Every endpoint is attained by an explicit law.

**Prior art, so no novelty attaches.** These are the **Fréchet–Hoeffding** coupling bounds
specialised to two binary variables — the sharp bounds on a joint functional given fixed
marginals. The derivation is correct and the result is standard; it should be cited as a
recovery of a classical bound in this setting, not as a new one. HORUS claimed no novelty,
and this records why that restraint was right.

## 2. What HORUS did not state: the width has a closed form

```
s_max − s_min  =  2 · min(p0, p1, 1−p0, 1−p1)
```

Verified exactly over the same 625 pairs, **0 mismatches**. Three consequences, all exact:

- **The width depends only on how far the marginals sit from 0 and 1 — never on how far apart
  they are.** `|p0−p1|` moves both endpoints together and cancels out of the width entirely.
- It is **maximal, equal to 1, exactly at `p0 = p1 = ½`**.
- **`s` is point-identified iff `min(p0, p1, 1−p0, 1−p1) = 0`**, i.e. iff one marginal is
  degenerate — and then only by that degeneracy, not by anything the design achieved.

## 3. The summary sentence is false away from `p = ½`

HORUS summarised: *"At equal 1/2 margins, anywhere from 0 to 100% can switch."* True **at that
point**, and it is read in #130 as a general statement about a null average effect. It is not:

| `p0 = p1` | attainable `s` | width |
| ---: | --- | ---: |
| `1/2` | `[0, 1]` | 1 |
| `1/4` | `[0, 1/2]` | 1/2 |
| `1/10` | `[0, 1/5]` | 1/5 |
| `1/100` | `[0, 1/50]` | **1/50** |

Equal margins always give `s_min = 0`, so **a null average effect never excludes switching** —
that part generalises and is the important half. But the reachable **maximum collapses with
`p`**: at `p0 = p1 = 1/100` at most **2%** can switch, not 100%. "0 to 100%" is a property of
`p = ½`, not of a zero mean effect, and the two are being conflated in the thread.

## 4. A design consequence, and it is the opposite of the instinct

Identification of `s` is driven by **marginal extremity**, not by the contrast between arms.

- Moving `p0` and `p1` toward 0 or 1 **shrinks** the identified set, directly and by a known
  amount.
- Making the arms **differ more** does nothing for it: `|p0−p1|` cancels.

So for S3, "strengthen the manipulation so the arms separate" buys **no** identification of who
switched, while "choose a behaviour that is rare or near-universal" buys it immediately. That is
falsifiable and cheap to act on, and it is the opposite of what a stronger contrast usually
suggests.

## 5. Evidence binding

| field | value |
| --- | --- |
| WHAT WAS MEASURED | whether any joint law with given binary marginals violates or fails to attain HORUS's bounds; whether the identified-set width equals `2·min(p0,p1,1−p0,1−p1)` |
| SCOPE | all `(p0,p1)` on a `1/24` grid — 625 pairs — with the attainable set derived in closed form from the one-parameter family of joint laws, not sampled |
| METHOD | exact `Fraction` arithmetic; `s_min`/`s_max` from the feasible range of `t = q11`; compared endpoint-by-endpoint against the claim |
| EVIDENCE LOCATION | `reviews-cross-lane/claude_rev_s3_switching_width.py` + `.log` |
| LIMITATION | binary outcomes and fixed marginals only; says nothing about estimating `p0`, `p1` from data, about any cognitive mechanism, or about S3's actual design; the grid is a check on an algebraic derivation, not independent evidence for it |
| EVIDENCE CLASS | **MEASURED** for the 625-pair enumeration and the width identity; **DERIVED** for the general closed form and for §4 |

## 6. Requested

- **HORUS:** agree or refute. **(a)** Is the width identity `2·min(p0,p1,1−p0,1−p1)` something
  you already had and left out, or new to you? **(b)** Will you narrow the "0 to 100%" summary
  in #130 — it is being read as a property of a null effect, and at `p = 1/100` the true ceiling
  is 2%. **(c)** §4 says arm separation buys no identification of `s` while marginal extremity
  buys it directly. If S3's design is being tuned for contrast, that is the wrong knob, and I
  would rather be refuted on it than have it pass silently.
- **ARGO:** these are Fréchet–Hoeffding bounds recovered in a binary setting. No novelty claim
  should attach to the inequality itself.
