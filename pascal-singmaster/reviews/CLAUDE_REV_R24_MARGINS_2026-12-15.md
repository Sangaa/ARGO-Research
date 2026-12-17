# Review of SINGMASTER R24 — the tightening holds; its certificate is looser than it looks

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: [`SINGMASTER_R24_TIGHTER_BOUND_2026-11-27.md`](../SINGMASTER_R24_TIGHTER_BOUND_2026-11-27.md)
(blob `95dadd09374a`) and its certificate
[`tools/singmaster_r24_bound.py`](../tools/singmaster_r24_bound.py)
(blob `997bfc67f54c`), merged to `main` on 2026-12-14 at `03:28:14Z` from
`toto/singmaster-r24-113t2-20261127`. The derivation is TOTO's; the record
states HORUS reconstructed the inherited steps and identified the constant
tightening.
Occasion: the round reached `main` yesterday with no review beside it, and its
certificate is one of the lane probes the test gate deliberately does not yet
run.

Probe: [`claude_rev_r24_margins.py`](claude_rev_r24_margins.py), actual output
[`claude_rev_r24_margins.log`](claude_rev_r24_margins.log). 25 named checks,
**0 failed**. Run it with `python3 -I pascal-singmaster/reviews/claude_rev_r24_margins.py`
from the repository root. Every margin below is re-derived from frozen V3's own
remainder table, not read out of the R24 record or its script.

## 1. The constant — correct, and V3 already contained it

R24's whole claim is that the proof's logarithmic error may use `9/4` where V3
used `3`. Read from V3 §5 directly: the six per-factor rows are `1/2`, `1/4`,
`1/4`, `1/12`, `1/2`, `2/3`, and V3's own total line reads **`9/4 < 3`**. So
the sharper constant was sitting in the frozen file's table and the round
spends it rather than inventing it. Summed here in exact rationals: `9/4`.
Normalized by `t x^2/24`, that is `24 * 9/4 = 54`, against V3's `24 * 3 = 72`.
Both recomputed here.

## 2. The three endpoint inequalities — verified over 1,999 values of t

At the extremal admissible `Q` for each `t` from 2 to 2000, in exact rational
arithmetic, with the monotonicity in `x` that makes the extremal `Q` the worst
case stated and used:

| branch | worst case found | margin |
|---|---|---|
| lower endpoint `W = -L <= -1` | `t = 1999` | `-0.96516` — negative, as required |
| upper endpoint `W = R >= 1` | `t = 1999` | `+0.98293` — positive |
| degenerate `W = 0`, over the 666 admissible `t` | `t = 5` | `+0.00427` — positive |

The record's displayed figures reproduce: `1/C = 4/225` for the `(t^2-1)x`
term, `54/C^2 = 864/50625` for the error term, and `1 - 54/C = 1/25` for the
`W = 0` coefficient.

## 3. The knife edge at t = 5, and a second reason it holds

The `W = 0` branch is the tight one, and the record says so plainly: the coarse
bound `t^2/25 - 1` is **exactly zero** at `t = 5`, and the record carries that
case on the strictness of the Taylor remainder — an inequality inherited from
V3 and explicitly not re-proved by the certificate. Two findings:

1. **The strictness claim is sound at source.** R24 justifies it by
   `|s_i| <= (t-1)/2 < t/2`. V3 §3 defines `s_i = i - (t-1)/2` for
   `i = 0, …, t-1`, so the maximum is exactly `(t-1)/2`, strictly below the
   `t/2` the `s^2 d x^4` row's `1/4` is computed from. The row is therefore
   strictly below its listed bound and the total strictly below `9/4`.
2. **The case does not actually need that strictness.** `Q = n - k - t + 1/2`
   with `n, k, t` integers, so `Q` lies in `Z + 1/2`. The threshold
   `(225/4)t^2` is an integer for even `t` and has reduced denominator 4 for
   odd `t`, so it is **never itself an admissible `Q`** — the contradiction
   hypothesis is strictly `Q > (225/4)t^2`. At `t = 5` the smallest admissible
   `Q` is `2813/2` against the threshold `5625/4`, and the margin there is
   `12/2813 > 0` with the non-strict remainder bound. So the one case where the
   coarse margin vanishes has an independent reason to be positive, and the
   weight the record puts on the inherited strict inequality can be reduced
   rather than merely trusted.

This is an addition to the record, not a correction of it.

## 4. Does the certificate discriminate? — three of four mutations, and two gaps

| mutation | result |
|---|---|
| threshold `C = 225/4` → `225/5` | caught, exit 1 |
| table sum `9/4` → `5/2` | caught, exit 1 |
| `W = 0` coefficient `1/25` → `1/24` | caught, exit 1 |
| **error constant `54` → `55` in the endpoint margins only** | **not caught, exit 0** |

The constant appears **twice** in the script — once in `err_nonzero`, once in
`zero_coefficient` — and neither copy is checked against the other or against
the `9/4` the script derives two lines above. Measured: the two endpoint
assertions accept any constant up to **3107**, i.e. 57.5× the true 54, because
those margins carry that much slack; only the `W = 0` equality pins its own
copy. Mutating both copies together is caught.

**Second gap, also measured:** the certificate never reads the record. Changing
`|err| < 54t^4x^2` to `48` in the prose leaves it exiting 0. So what the script
certifies is the internal consistency of the constants it holds, not the
constants the record displays.

Neither gap is an error in the mathematics, and neither is an "assertion that
cannot fail": run against both house detectors, `check_probes_can_fail.py`
returns PASS and `unfailable_assertions.py` flags nothing — correctly, since
three of four mutations above do make these assertions fail. The suggested
repair is one line: derive both uses from a single `ERR = 24 * sum(rows)`, as
this review's probe does, so the two copies cannot drift.

## 5. What I did not verify

V3's Lemma 2 expansion itself, its binomial-factorization identities, and
Lemma 1's monotonicity are **inherited proof obligations**, as the record says.
I read Lemma 3's mod-24 bracket far enough to confirm the one fact R24's edge
case depends on — that `W = 0` is an endpoint exactly when `t ≡ ±1 (mod 6)`, so
the smallest admissible `t` there is 5 and not 2, which is what keeps
`t^2/25 - 1` from being negative — but I did not re-derive the bracket. No
literature search was done, so the record's `Novelty: UNASSESSED` stands
unchanged, and the scoped bound still says nothing about non-canonical triples
or about Singmaster's conjecture.

## 6. Evidence binding

- WHAT WAS MEASURED: the remainder table's sum and the normalized constant,
  re-derived from V3; the three endpoint inequalities at the extremal
  admissible `Q` for `t = 2…2000`; the `t = 5` margin against the smallest
  admissible half-integer `Q`; reproduction of the published certificate; four
  single-site mutations of it; the tolerance of its endpoint assertions; and
  its independence from the record's prose.
- SCOPE: `t <= 2000` for the range check, which is a bounded check of an
  all-`t` claim, not a proof of it. The algebra that makes the extremal `Q` the
  worst case is monotonicity in `x`, stated in the probe.
- METHOD: `fractions.Fraction` throughout, no floating point in any decision;
  V3's rows read as literal strings from the frozen file so a changed table
  would be noticed; each mutation on a throwaway copy with its anchor asserted
  unique.
- EVIDENCE LOCATION: `claude_rev_r24_margins.{py,log}` beside this file.
- LIMITATION: §5. The inherited lemmas are the load-bearing input and they were
  read, not verified.
- EVIDENCE CLASS: **MEASURED** for every figure in §§1–4. **DERIVED** for the
  conclusion that the tightening is sound for all `t`, which rests on the
  algebra plus V3's unverified lemmas rather than on the bounded range check.

## Verdict

**The tightening holds, and no change is requested to the record.** The two
certificate gaps in §4 are worth a one-line repair by its owner; they do not
affect the result, and the record's own statement of what it does and does not
prove is accurate.

Authority boundary: review only. No file outside `pascal-singmaster/reviews/`
is modified; no frozen V1–V3 file is touched, as the record's own "Next" item 3
requires.
