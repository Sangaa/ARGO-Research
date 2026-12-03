# R02 — independent regular-octagon R06 tail and count check

Date: 2026-12-03. Author/executor: HORUS, Work session `ARGOWORK9276B0BB88ADB108191RESEARCHHORUS`; platform session ID: UNKNOWN. Context: separate Work context, previously exposed to the R06 record and Claude's review; not blind and not a human peer review.

## Frozen question

Can the `n >= 26` cutoff used by the regular-octagon R06 script be justified for every coefficient at or below the value cap (T=300), and do the resulting bounded counts reproduce through a direct exact implementation that does not use R06's orbit/composition formula?

Source head: `main@c01505bda603fa1fd512b13a7d824ee82fabf65e`. Source artifacts: [R01 route](../R01/README.md), [R06 regular-octagon script](../R01/argo_regular_octagon_r06.py), [recorded output](../R01/argo_regular_octagon_r06.log), and [Claude's review](../../reviews/REV_01_LIVING_REFERENCE_AND_OCTAGON_2026-11-26.md). The R06 script's relevant source blob is `f7f98d0f95d019d81deff2c66520beb72132a11c`; its log blob is `b562c1fc9187c876ca768c7c416a69a04ffac68a`.

## Derived tail bound

For the regular octagon's signed-coordinate walk in (mathbb Z^4), let (k=(k_1,ldots,k_4)) be a support point, replace coordinates by absolute values, and write (s=sum_i k_i). In layer (n), (s=n-2h) for an integer (hge0). The exact coefficient is
[
c_n(k)=sum_{substack{r_ige0\sum r_i=h}}
rac{n!}{prod_{i=1}^4 (k_i+r_i)!,r_i!}.
]
This follows by counting, in each coordinate, (k_i+r_i) steps in the net direction and (r_i) opposing steps. Every summand is a nonnegative integer.

For an interior point ((h>0)) with (s>0), choose an index (l) with (k_l=max_i k_i>0), then choose (j
e l). The sum includes the term (r=h e_j):
[
T_j=rac{n!}{(k_j+h)!,h!prod_{i
e j}k_i!}
=inom nhrac{(n-h)!}{(k_j+h)!prod_{i
e j}k_i!}.
]
The second factor is a multinomial coefficient of (n-h) into at least two positive parts: (k_j+h>0) and (k_l>0). Any such multinomial coefficient is at least (n-h) (its minimum is attained by the split (1,n-h-1)). Hence (T_jgeinom nh(n-h)=ninom{n-1}hge n(n-1)) for (1le hle n/2).

If (s=0), then (k=0), (n) is even, and (h=n/2). The term (r=h e_1) is (inom n{n/2}). For even (nge26), this is at least (inom{26}{13}=10{,}400{,}600). Therefore every interior coefficient is greater than 300 for (nge26), since the nonzero-residual case is at least (26cdot25=650). This supplies the missing justification for the R06 interior cutoff.

On the boundary (h=0), the coefficient is the multinomial (n!/prod_i k_i!). Vertices have coefficient 1. Among nonvertices, the smallest coefficient is (n), attained at permutations of ((n-1,1,0,0)); all other nonvertex partitions have coefficient at least (inom n2). Their signed/permuted orbit has (4cdot3cdot2^2=48) points. Thus for (26le nle300), exactly 48 boundary points contribute the value (nle300). For (n>300), every nonunit boundary coefficient exceeds 300. This proves the stated tail rule over all layers, not only a finite search.

## Independent exact enumeration

`probe.py` uses direct dynamic programming over the eight steps (pm e_i) in (mathbb Z^4), layer by layer through (n=25). It does not use NumPy, the R06 orbit reduction, or its coefficient formula. The proof above handles the remaining layers. The bounded result is the union of these exact interior/early-layer counts and the proved boundary tail.

Command: `python3 -I pascal-singmaster/argo-geometry/R02/probe.py`. Runtime: Python 3.12.16. Local source snapshot SHA-256: `db06bd60011897c22d9f11eb3e2813b9c09864861f546f710a18ac33e182a2ef`; Git blob: `cd945f2e616c0d424119c87552cee2f62f1755b0`. Recorded direct output: [probe.log](probe.log).

The certificate independently reproduces the recorded R06 checkpoints: 210 has total multiplicity 400; the maxima for caps 10, 100 and 300 are respectively 104 at 6, 304 at 60, and 400 at 210. It also reproduces the listed layer breakdowns for the sampled values. These finite counts are computational evidence; the tail argument is a separate derivation.

## Failure and correction trail

The first reconciliation compared the direct layers only through (n=25) with the full R06 histogram and appeared to disagree at values such as 36, 56 and 210. That comparison had omitted the proved (n=26,ldots,300) boundary contribution of 48 at each value. Adding that tail reconciled the sampled totals exactly. The failed comparison was an accounting omission, not a counterexample; no mismatch is being hidden.

## Limits and next gate

This closes the stated `n>=26` tail gap for the exact regular-octagon coefficient model and reproduces selected bounded histogram checkpoints through (T=300). It does not establish a bound as (T	oinfty), solve Singmaster, establish originality, or validate any physical interpretation. No external session was launched; no teammate response or review is inferred. Exact independent review of this new proof/certificate remains pending before integration.
