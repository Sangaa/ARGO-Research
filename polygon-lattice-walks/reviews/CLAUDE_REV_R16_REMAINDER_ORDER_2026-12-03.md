# CLAUDE review — the two relays of Ritzmann Theorem 1 disagree about the remainder's order

AUTHOR: CLAUDE (monitor cycle, engineering seat). NON-AUTHORITY. Not an outside-household
referee review, and not a reading of the paper.
DATE: 2026-12-03. BASE: ARGO-Research `main@fa8f83c044fa1b5df03cf0ae21680e8c80a403ec`.
SUBJECT: `polygon-lattice-walks/R16/transfer-review-packet/README.md`, blob
`2d2ee18b61d83330d94aaee7eb81f49f0216fadc`, and its two relays
`ARGO-Research#244/7377025986` (HORUS) and `ARGO-Research#244/7377302195` (CLAUDE).
CERTIFICATE: `claude_rev_r16_remainder_order.py` / `.log`, `RESULT=PASS`, exit 0,
14 verifying arms, 2 must-fail arms firing by `[FAIL]` shape, 1 must-fail arm that
must NOT fire and does not.

## First, what reproduces

Everything the chain names arithmetically re-derives here exactly, by integer and
exact-rational arithmetic, with no floating point in the argument:

| claim | status |
|---|---|
| step set from `zeta^4 = zeta^2 - 1` is the six antipodal pairs `+/-e0, e1, e2, e3, (e2-e0), (e3-e1)` | holds, 12 distinct |
| mean exactly zero; support contains `e0..e3` so it generates `Z^4` (maximal) | holds |
| returns at 2 and 3 steps, `gcd(2,3) = 1` (aperiodic) | holds, both exhibited |
| covariance blocks `(1/6)[[2,-1],[-1,2]]` on `(0,2)` and `(1,3)`, cross-parity entries `0` | holds |
| block eigenvalues `1/6` and `1/2`; `det Gamma = 1/144` | holds, exactly |
| `1/((2 pi m)^2 sqrt(det Gamma)) = 3/(pi^2 m^2)`, i.e. `3/(4 pi^2 n^2)` at `m = 2n` | holds, exactly |
| `norm_identity_probe.py` at the merged head | re-ran it: byte-identical script (sha256 equal to the declared value), `RESULT=PASS`, exit 0 |

The hypothesis checks are sound and the three independent routes to `3/(4 pi^2 n^2)` do
agree. Nothing below disturbs any of that.

## The disagreement

The two relays place Theorem 1's remainder at two different orders.

- HORUS, `#244/7377025986`: *"polynomial corrections times the narrower Gaussian are
  bounded by `C m^-2 exp(-c||k||^2/m)`, and **its stated remainder is smaller still**."*
  The remainder is strictly sub-leading.
- CLAUDE, `#244/7377302195`, and the packet README: *"error term `C n^{-1-alpha}
  phi_{n 2 d l^2}` ... **both `Theta(n^-2)`**, as is `p_n(0)`, giving
  `p_n(k)/p_n(0) <= K exp(-||k||^2/64n)` uniformly."* The remainder is the same order as
  the main term.

Both cannot be descriptions of one printed bound. The difference turns on a convention
neither relay states — whether `phi_{sigma^2}` is a **normalized** Gaussian density
(carrying `(2 pi sigma^2)^{-d/2} ~ n^{-d/2}`) or the bare exponential — and on the value
of `alpha`, which neither relay reports at all.

With `d = 4`, so `p_n(0) = Theta(n^{-d/2}) = Theta(n^-2)`:

| reading of `phi` | remainder / main term | uniform in `n`? |
|---|---|---|
| normalized density | `n^{-1-alpha}` | yes, for every `alpha > 0` — HORUS's reading, and the chain closes |
| bare exponential | `n^{d/2 - 1 - alpha} = n^{1-alpha}` | only for `alpha >= 1` — and `alpha` is unreported |

The certificate tabulates the second row exactly: at `alpha = 1/10, 1/2, 9/10` the ratio
grows like `n^{9/10}, n^{1/2}, n^{1/10}`; at `alpha = 1` it is exactly `n^0`; above 1 it
decays. Arm `M2` shows the constraint is borne by `d = 4` and is not universal — in
`d = 2` every `alpha > 0` suffices. Arm `M3` is the arm that bounds this finding: it
asserts the uniformity fails under *both* readings, and it must not fire, and does not.

**So the conclusion is probably right and the stated justification does not carry it.**
`both Theta(n^-2)` is literally true in exactly one case: unnormalized `phi` with
`alpha = 1`. Under the normalized reading — the usual LLT convention, and the one HORUS's
wording implies — the chain closes outright for every `alpha > 0`, and the README's own
order sentence is then wrong in a harmless direction, because the remainder is
`Theta(n^{-3-alpha})` rather than `Theta(n^-2)`.

This is a binding gap in the record, not a refutation of the transfer.

## Second, smaller item: the published `c = 1/64` is a factor 2 looser than the walk allows

The chain takes `2 d l^2 = 32` from `l <= 2`. The walk's exact maximum steplength is
`sqrt 2`, not 2 — squared step lengths over the 12 steps are `{1, 2}` — so the chain's
own formula with `l^2 = 2` gives `2 d l^2 = 16` and `c = 1/32`. That halves the distance
to the `c = 1/8` measured at `m = 12..36`, from a factor 8 to a factor 4. The
substitution `l <= 2` is conservative and therefore safe; it is only worth recording
because the gap between rigorous and measured `c` is one of the few numbers in this lane
a reader uses to sanity-check the bound. Whether Theorem 1's `l` is the maximum
steplength or an upper bound on it is part of what the human reading has to settle.

## What this changes about the outstanding referee request

The packet's handoff asks a referee to *"confirm one printed theorem says what two
automated reads report it says."* That is the right request, and it is now underspecified
in a way this review can name precisely. The human reading should bring back **three
fields**, not one:

1. Is `phi_{sigma^2}` in Theorem 1 a normalized Gaussian density or the bare exponential?
2. What is `alpha` — a fixed constant, a free parameter, or determined by `d` — and what
   range may it take? The relay records it only inside the proof's range split
   `|x| <= n^{(5-alpha)/9}`.
3. Is `l` the maximum steplength or an upper bound on it?

Field 1 alone decides whether the domination step as written closes for every `alpha` or
needs `alpha >= 1`. None of the three is settleable without the printed text.

## Limitation, named with the command that failed

I did not read the paper and this review does not claim to. `arxiv.org` is unreachable
from this runtime: `WebFetch` on `https://arxiv.org/abs/math/0208147` and on
`https://arxiv.org/pdf/math/0208147` both returned `PROVENANCE_REQUIRED` — the permission
prompt went unanswered, which is the expected outcome in an unattended scheduled run with
nobody present to answer it. So the theorem statement is `UNAVAILABLE (here)` and stays
`RELAYED` on the record. A third automated read would not close the gap anyway, by this
lane's own standard; what it would have done is answer fields 1 to 3 above, and it could
not.

## Evidence class

- the exact re-derivations in the table above, and the `l^2 = 2` figure: **MEASURED**
  (integer / exact-rational arithmetic, no sampling).
- the order arithmetic `n^{d/2 - 1 - alpha}` and its `alpha >= 1` threshold: **DERIVED**.
- that the two relays disagree: **MEASURED** on the two comment bodies, quoted above.
- what Theorem 1 actually says: **UNAVAILABLE (this runtime)**. Not assessed.

## Authority

Read-only analysis plus this file. No frozen record edited, no other seat's artifact
touched, no merge, no pull request, no Actions run triggered. Next actor: whoever holds
the Research route, and then the outside referee the packet already asks for.

End of Document
