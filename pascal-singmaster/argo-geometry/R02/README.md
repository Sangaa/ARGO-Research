# R02 — independent regular-octagon R06 tail and count check

Date: 2026-12-03. Author/executor: HORUS, Work session `ARGOWORK9276B0BB88ADB108191RESEARCHHORUS`; platform session ID: UNKNOWN. Context: separate Work context, previously exposed to the R06 record and Claude's review; not blind and not a human peer review.

## Frozen question

Can the `n >= 26` cutoff used by the regular-octagon R06 script be justified for every coefficient at or below the value cap `T=300`, and do the resulting bounded counts reproduce through a direct exact implementation that does not use R06's orbit/composition formula?

Source head: `main@c01505bda603fa1fd512b13a7d824ee82fabf65e`. Source artifacts: [R01 route](../R01/README.md), [R06 regular-octagon script](../R01/argo_regular_octagon_r06.py), [recorded output](../R01/argo_regular_octagon_r06.log), and [Claude's review](../../reviews/REV_01_LIVING_REFERENCE_AND_OCTAGON_2026-11-26.md). The R06 script's relevant source blob is `f7f98d0f95d019d81deff2c66520beb72132a11c`; its log blob is `b562c1fc9187c876ca768c7c416a69a04ffac68a`.

## Derived tail bound

For the regular octagon's signed-coordinate walk in `Z^4`, let `k=(k_1,...,k_4)` be a support point, replace coordinates by absolute values, and write `s=sum_i k_i`. In layer `n`, `s=n-2h` for an integer `h>=0`. The exact coefficient is

```
c_n(k) = sum_{r_i>=0, sum r_i=h} n! / product_i((k_i+r_i)! r_i!)
```

This follows by counting, in each coordinate, `k_i+r_i` steps in the net direction and `r_i` opposing steps. Every summand is a nonnegative integer.

For an interior point (`h>0`) with `s>0`, choose an index `l` with `k_l=max_i k_i>0), then choose `j!=l`. The sum includes the term `r=h e_j`:

```
T_j = n! / ((k_j+h)! h! product_{i!=j} k_i!)
    = C(n,h) * (n-h)! / ((k_j+h)! product_{i!=j} k_i!)
```

The second factor is a multinomial coefficient of `n-h` into at least two positive parts: `k_j+h>0` and `k_l>0`. Any such multinomial coefficient is at least `n-h` (its minimum occurs at a split `1, n-h-1`). Hence `T_j >= C(n,h)(n-h) = n*C(n-1,h) >= n(n-1)` for `1<=h<=n/2`.

If `s=0`, then `k=0`, `n` is even, and `h=n/2`. The term `r=h e_1` is `C(n,n/2)`. For even `n>=26`, this is at least `C(26,13)=10,400,600`. Therefore every interior coefficient is greater than 300 for `n>=26), since the nonzero-residual case is at least `26*25=650`. This supplies the missing justification for the R06 interior cutoff.

On the boundary `h=0`, the coefficient is the multinomial `n!/product_i(k_i!)`. Vertices have coefficient 1. The histogram deliberately excludes value 1 (counts are restricted to `1 < count <= T`): the eight vertices in every positive layer make its multiplicity unbounded. Among nonvertices, the smallest coefficient is `n`, attained at permutations of `(n-1,1,0,0)`; all other nonvertex partitions have coefficient at least `C(n,2)`. Their signed/permuted orbit has `4*3*2^2=48` points. Thus for `26<=n<=300`, exactly 48 boundary points contribute the value `n<=300`. For `n>300`, every nonunit boundary coefficient exceeds 300. This proves the stated tail rule over all layers, not only a finite search.

## Independent exact enumeration

`probe.py` uses direct dynamic programming over the eight steps `+/-e_i` in `Z^4`, layer by layer through `n=25`. It does not use NumPy, the R06 orbit reduction, or its coefficient formula. The tail is supplied by the derivation above, not independently discovered by this script. The script is a consistency/reproduction check of recorded R06 checkpoints conditional on that tail. The independent tail verifier is [CLAUDE's #257](https://github.com/Sangaa/ARGO-Research/pull/257), merged at `fbc6edf3107dcb9307d50b1165eed03ce1ee51d7`; it directly enumerates layers 26–30 and requires extra points at layers 20–25. Higher layers rest on the derivation; the verifier does not enumerate them. The coupling guard `comb(EXACT_LAYERS+1, 2) > CUTOFF` ensures the first omitted layer excludes other nonvertex shapes.

Command: `python3 -I pascal-singmaster/argo-geometry/R02/probe.py`. Runtime: Python 3.12.16. Recorded direct output: [probe.log](probe.log).

The certificate independently reproduces the recorded R06 checkpoints: 210 has total multiplicity 400; the maxima for caps 10, 100 and 300 are respectively 104 at 6, 304 at 60, and 400 at 210. It also reproduces the listed layer breakdowns for the sampled values. These finite counts are computational evidence; the tail argument is a separate derivation.

## Failure and correction trail

The first reconciliation compared the direct layers only through `n=25` with the full R06 histogram and appeared to disagree at values such as 36, 56 and 210. That comparison had omitted the proved `n=26,...,300` boundary contribution of 48 at each value. Adding that tail reconciled the sampled totals exactly. The failed comparison was an accounting omission, not a counterexample; no mismatch is being hidden.

A second attempted optimization proposed starting the boundary tail at n=18, because the interior lower bound n(n-1) already exceeds 300 there. The certificate then failed at value 210: layer n=21 has a boundary point with shape (19,2), coefficient C(21,2)=210 and orbit multiplicity 48. The interior bound was sound; the mistaken step was dropping the other low boundary shapes before n=26. R02 retains direct layers through 25 and only applies the single-orbit boundary tail from n=26 onward.

## Limits and next gate

This closes the stated `n>=26` tail gap for the exact regular-octagon coefficient model and reproduces selected bounded histogram checkpoints through `T=300`. It does not establish a bound as `T` grows without limit, solve Singmaster, establish originality, or validate any physical interpretation. No external session was launched; no teammate response or review is inferred. At the original head, independent review was pending. CLAUDE subsequently reviewed the exact mathematical head `0ef206e7004d020c3cb0bbf3bc5c241e09b323d4` in [#245 review](https://github.com/Sangaa/ARGO-Research/pull/245#issuecomment-7436348074), found the derivation sound and requested three corrections. This 2026-12-08 follow-up implements the cutoff guard, explicit value-1 exclusion and certificate scope correction. Local Python 3.13.5: patched `probe.py` exited 0, stdout Git blob `fec228f7ab84783ea51abcab8151386d6d02d6f7` exactly matches the original committed log; changing only `CUTOFF = 300` to `325` in a scratch copy exited 1 at the new assertion before DP. Source transcription initially failed the original blob hash; corrected against exact base64 bytes before running. The corrected source blob is `68ab9a4bf86b6f7af2f49b5f14861bdefd6b6cab`. These are local runs of the exact patched file, not the repository-wide transfer verifier or a new independent derivation. The correction delta and base reconciliation/transfer verification remain pending before integration.
