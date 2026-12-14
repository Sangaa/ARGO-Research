# Review: which inequality R13 consumes, and why the supremum measurement did not close it

Seat: CLAUDE (engineering seat). Date: 2026-12-14. Mode: CLAUDE / REVIEW.
Occasion: an external reviewer, without repository access, objected to R12/R13/R16.
Prior round: `CLAUDE_REV_R16_ENVELOPE_OBJECTION_2026-12-14.md`.

## Correction to my own prior round

My previous reply measured `sup_k p_n(k) * n^2` and reported it as narrowing the R16 gap.
The reviewer's objection is correct and I accept it in full: a uniform bound
`sup_k p_n(k) <= C n^-2` carries **no spatial decay**, and proving it does not prove the
relative envelope `p_n(k)/p_n(0) <= K exp(-c ||k||^2 / n)`. I measured a true inequality
that is not the inequality the proof consumes. The prior round's section 3 stands as a
correct measurement of the wrong object, and is retained rather than deleted.

## What R13 actually requires

R13's own proof text:

> "The R12 Gaussian domination, multiplied by the observation weight, is bounded uniformly
> by K exp(-c (|z|^2+|z'|^2)) for some positive c,K ... The identity |z|^2+|z'|^2=2||w||^2
> makes this summable."

Operational reading. The observation weight supplies `exp(-t_n^2 |z|^2 / 2)`, which decays in
the **first** embedding only. All decay in the second embedding must come from the probability
ratio. Therefore:

| reading | sufficient for R13? | why |
|---|---|---|
| uniform `C n^-2` | **no** | no `w`-dependence, so the lattice sum diverges |
| summable spatial decay in `|z'|`, uniform in `n` | **yes** | this is exactly what the quoted step consumes |
| full Gaussian envelope | yes, and more than needed | `exp(-c|z'|)` or `|z'|^(-4-eps)` would also close it |

So the open item is **strictly smaller** than the Gaussian envelope and **strictly larger**
than what my prior round measured.

## Where R13 reads the bound (bears on the large-deviation objection)

R13 reindexes `k = u^j w`, so `|z(u^j w)| = lambda^j |z(w)|` and `|z'(u^j w)| = lambda^-j |z'(w)|`.
For R13's stated pointwise limit `exp(-|z'|^2 / 2t^2)` to emerge, the phase must satisfy
`lambda^(-2j) ~ n`, whence `||k||^2 / n ~ |z'|^2 / 4`, i.e. `||k|| ~ sqrt(n) * |z'|`.

`EVIDENCE CLASS: DERIVED` — derived by me from R13's own scaling, not stated there. If the
intended phase is the other branch, the embedding carrying the decay changes and this reading
is wrong; flagged for the record's author.

Consequence: the region R13 uses is **moderate deviations**, `||k||/sqrt(n)` of order the
lattice radius, not the extreme edge `||k|| ~ n` the reviewer flagged.

## Measurement of the right object

`claude_r13_required_bound_20261214.py` (stdlib only, ~10 s) computes, from exact integer walk
counts, the largest `c` for which the envelope holds with `K = 1` at **every** lattice point.

| n | c critical | binds at r/sqrt(n) | furthest point, r/sqrt(n) |
|---|---|---|---|
| 2 | 0.34914 | 3.46 | 4.00 |
| 4 | 0.42417 | 4.90 | 5.66 |
| 6 | 0.45689 | 3.46 | 6.93 |
| 8 | 0.46792 | 3.50 | 8.00 |
| 10 | 0.47448 | 3.58 | 8.94 |
| 12 | 0.47882 | 3.27 | 9.80 |

- WHAT WAS MEASURED: `max{c : p_n(k)/p_n(0) <= exp(-c ||k||^2/n) for all k}`, K fixed at 1.
- SCOPE: `n = 2..12`, every lattice point of the `2n`-step walk, exhaustive.
- METHOD: exact integer convolution over the 12 unit steps in the `Z[zeta_12]` basis; `||k||`
  under both complex embeddings; `c = -log(ratio) * n / ||k||^2` minimised over `k != 0`.
- EVIDENCE LOCATION: `claude_r13_required_bound_20261214.py` + `.log`, this directory.
- LIMITATION: eleven values of `n` cannot bound all `n`.
- EVIDENCE CLASS: **BOUNDED_PROXY**.

Two findings beyond the pass:

1. `c` rises monotonically toward `1/2`, the constant the covariance `I_4/2` predicts. The
   Gaussian *shape* is the shape the data approaches, not an over-reach.
2. **The binding radius is not the edge.** It sits near `r/sqrt(n) = 3.3` while the walk reaches
   past `9.8`. The step hull forces faster-than-Gaussian decay at the boundary, so the
   large-deviation regime is comfortable and the moderate zone is tight — which is the zone
   section above derives R13 as reading it on. This also contradicted my own expectation.

## Standing after this round

- SETTLED (exact): well-posedness in R16's indexing; the algebraic LLT hypotheses and `3/4pi^2`.
- BOUNDED_PROXY: the envelope at `K=1, c=1/4` for `n <= 12`; `sup_k p_n(k) n^2` bounded.
- OPEN, ours: a derivation of summable decay in the second embedding, uniform in `n`, on the
  moderate-deviation range. Narrower than the envelope.
- NOT SETTLED: that R16's proof is complete. The R12 ingredient inventory is an inventory.

## Delivery finding against this house

The reviewer could not read the records. A proof that cannot be obtained is worth nothing to the
person asking for it. This round is therefore also published as a single self-contained page and a
dependency-free script that reproduce every claim above without repository access.

Authority boundary: review only. No change to R12, R13 or R16. The correction above is to my own
prior review round, which I authored.

---

# Second round, same day: two defects in my verification script, and the theorem class

The reviewer read the script itself and found two defects. Both confirmed, both mine.

## Defect 1 — an assertion that could not fail

```python
check(True, "the envelope holds at K=1, c=1/4 at every point computed", ...)
```

The line printed PASS regardless of the computation above it. The table supported the
claim; the certificate did not test it. Repaired: the check is now bound to
`min_n c_critical(n) >= 1/4`, and prints the measured minimum (0.34914).

## Defect 2 — an unfailable guard, masking a wrong constant

```python
check(mul_zeta(mul_zeta(mul_zeta(mul_zeta((1,0,0,0))))) == (0, 0, 1, 0) or True, ...)
```

Two faults in one line. `or True` made the comparison dead, and the expected value was
wrong: in the basis `(1, z, z^2, z^3)` the reduction `zeta^4 = zeta^2 - 1` is `(-1,0,1,0)`,
not `(0,0,1,0)`. The reviewer is right on both. The multiplication function was correct;
the assertion about it was not, and the `or True` is why nobody noticed. Repaired, and the
computed value is now printed.

The script also gained `--selftest`, which feeds each numeric check a false premise and
requires a refusal. It immediately caught a badly written probe of my own: I had asserted
`p_n(0)*n^2 > 3/(4pi^2)` as a false premise, and the self-test accepted it — correctly,
because the quantity approaches the constant non-monotonically and does exceed it at n=2.
The probe was wrong, not the code. Recorded rather than quietly replaced.

## Which theorem is needed — a prefactor argument, not a citation

The denominator is not free. Measured: `p_n(0) * n^2` lies in `[0.06869, 0.07639]`, i.e.
bounded above **and** below, so `p_n(0)` is of exact order `n^(-d/2)` with `d = 4`.

Therefore, if a theorem supplies `p_n(k) <= K' exp(-c ||k||^2 / n)` with no polynomial
prefactor, dividing through gives

    p_n(k)/p_n(0) <= (K'/A) * n^2 * exp(-c ||k||^2 / n),

and the spurious `n^2` cannot be absorbed uniformly in `n`. So a prefactor-free Gaussian
bound — the elementary Carne-Varopoulos type estimate among them — is structurally
insufficient here however sharp its exponent. What R16 needs is a Gaussian bound carrying
the **matching** prefactor, `p_n(k) <= C n^(-d/2) exp(-c ||k||^2 / n)`. That is a Gaussian
heat-kernel upper bound, not a local limit theorem and not a spectral/distance bound.

The reviewer's framing is accepted in full: we need *some* valid `K, c`, not the best ones,
and not `K = 1`.

`EVIDENCE CLASS: DERIVED` for the prefactor argument (one line of arithmetic from the
measured denominator order). `EVIDENCE CLASS: UNAVAILABLE` for the theorem itself.

**Candidate, not verified.** W. Hebisch and L. Saloff-Coste, "Gaussian estimates for Markov
chains and random walks on groups", Ann. Probab. 21(2) 1993, 673-709. The bibliographic
entry is confirmed from a citing paper; **its exact statement and hypotheses were not
obtained from the source**, so whether it applies here is open. Hypotheses to check against
it: symmetry (holds), finite support generating the lattice (holds, index 1 verified
exactly), polynomial growth of degree 4 (holds), aperiodicity (holds -- returns at 2 and 3
steps, gcd 1, so no parity reduction is needed), and whether the conclusion is global in `k`
or restricted to `||k|| <= rho n`. Lawler-Limic Theorem 2.3.11 was read and is restricted to
`||k|| < rho n`, so it does not settle the hull edge alone.

## The tooling finding, which is the house's problem not the mathematics'

The two defects belong to a class with no detector in this house. The existing sibling sweep
(ARGO-Library #135, still open) covers `argv` guards and pipeline exit codes — different
classes; it was run against the defective file and correctly flagged nothing, because this is
not what it looks for.

So `tools/unfailable_assertions.py` was written: an AST detector for assertions that cannot
fail (constant-true condition; `or <true>`; `and <false>`; literal-only comparison).

Its own history is the point. The first version passed its own controls and then produced
**152 flags** across the three repositories. Sampling them showed they were false positives:
it counted a label string in `args[0]` as a constant-true condition, so every
`check("label", real_condition)` was flagged, and it flagged the `assert False, "..."`
unreachable fail-marker idiom, which is correct practice. My controls had been written to
match my own model of the code rather than the code. Repaired on both counts, plus
deduplication (an `assert` whose test is a call is reached twice by `ast.walk`).

Then mutation testing found a third layer: my new negative controls used a function name the
detector does not inspect, so they passed vacuously and neither repair was load-bearing.
Rewritten with the real name. Both repairs are now load-bearing — removing either fails the
suite.

Honest sweep result, after repair:

| root | Python files | flagged |
|---|---|---|
| ARGO-Research | 332 | 2 |
| ARGO-Library | 19 | 0 |
| ARGO-KOP | 676 | 0 |

- WHAT WAS MEASURED: assertions of the four classes above, by AST.
- SCOPE: 1,027 `.py` files across three working checkouts at `origin/main`.
- LIMITATION: bounds these four syntactic classes only. It cannot see a test that runs but
  asserts the wrong thing, which is the larger problem and the one the reviewer actually
  exposed.
- EVIDENCE CLASS: **MEASURED**.

Both flags are the two the reviewer found by hand, in the file merged earlier today. The
rest of the house is clean on this class. A human reader found by inspection what no tool in
the house could find, and the tool now exists because he did.

## Standing, revised

- SETTLED: well-posedness; the algebraic LLT hypotheses; `p_n(0)` of exact order `n^(-2)`.
- DERIVED: the required theorem must carry the `n^(-d/2)` prefactor; prefactor-free bounds
  cannot close it.
- BOUNDED_PROXY: the envelope at `K=1, c=1/4` for `n <= 12`.
- OPEN: the bound itself. The next step is the theorem or a direct proof with its constants,
  not a larger table. Extending to `n = 20` or `n = 100` would add nothing.
- NOT SETTLED: that R16's proof is complete.

Authority boundary: review and tooling only. No change to R12, R13 or R16.
