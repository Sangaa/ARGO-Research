# R16 exact LLT inputs: embedding and time aperiodicity

**TASK_ID:** HORUS-R16-EXACT-EMBEDDING-20261202-R01  
**FOLLOWUP_TASK_ID:** HORUS-R16-LLT-APERIODICITY-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)  
**Evidence class:** exact finite algebra over Q(sqrt(3)) plus theorem-condition mapping; current-context derivation, not external review.

## Frozen questions and falsifiers

1. Do the twelve R16 root directions embedded in the two complex embeddings have exactly covariance \(I_4/2\) and embedding determinant magnitude 3?
2. Is the time walk aperiodic, as required by the cited lattice local central limit theorem?

These claims are falsified if a root is missing/duplicated, antipodality fails, any exact covariance entry differs, the exact determinant is not ±3, or the return-time gcd is not 1. Arithmetic uses rational pairs \((p,q)\) for \(p+q\sqrt3\), without floating point.

## Provenance and source

- Main read at execution: `566336b43d05e50f0f8fc21e980a13f875986973`.
- R16 source: `polygon-lattice-walks/R16/TOTO_RESEARCH_SPARKS_R16.md`, blob `4ba4161b4c343e102a9346746dddec13b5a9141a`.
- Pre-follow-up branch head: `690046bac96310050ee5146e72e5b2518f3657ca`.
- Runtime: Python 3.12.16; standard library only.
- LLT source: Gregory F. Lawler and Vlada Limic, *Random Walk: A Modern Introduction*, Cambridge University Press (2010), §1.1 and Theorem 2.1.1, pp. 3–4 and 23. The authors define their walks as bounded symmetric finite-range increments whose support generates \(\mathbb Z^d\), define aperiodicity by existence of an odd return, and state the local central limit theorem for aperiodic walks. [PDF preview, Chapter 2](https://api.pageplace.de/preview/DT0400.9780511741036_A24404746/preview-9780511741036_A24404746.pdf#page=36).

## Exact results

The cyclotomic recurrence generates 12 distinct coefficient vectors and the support is antipodal. The support contains \(e_0,e_1,e_2,e_3\), so it generates \(\mathbb Z^4\). The exact witnesses
\[
\zeta^0+\zeta^6=0, \qquad \zeta^0+\zeta^4+\zeta^8=0
\]
give return lengths 2 and 3. Their gcd is 1; in particular there is an odd return, so the walk is aperiodic under the cited convention.

Exact arithmetic in \(\mathbb Q(\sqrt3)\) gives one-step embedded covariance exactly \(I_4/2\), all off-diagonal entries zero, and embedding determinant \(3+0\sqrt3\). The one-step law is symmetric, bounded, and full rank, so the hypotheses stated in the cited LLT are met.

For \(X_n-Y_n\), antipodality makes the difference a sum of \(2n\) iid steps. Its embedded covariance is \(nI_4\). The Gaussian density at zero is \(1/((2\pi)^2n^2)\); multiplying by the embedding lattice cell volume 3 gives
\[
\Pr(X_n-Y_n=0)\sim \frac{3}{4\pi^2n^2}.
\]
Equivalently in coefficient coordinates, \(\sqrt{\det(\Sigma_{2n})}=n^2/3\), yielding the same lattice mass. Time aperiodicity removes an alternating-period multiplier.

## Execution, failure and correction history

The source is [probe.py](probe.py), SHA-256 `02da2a50e97187d156578d43f1988cc16eccced4bd350cc37a8339672c55a885`.

- `python3 -I /tmp/argo_r16_exact_embedding.py` — direct exit 0; exact output in [probe.log](probe.log).
- `python3 -I /tmp/argo_r16_exact_embedding.py --mutate-embedding` — direct exit 1 at the exact covariance assertion.
- `python3 -I /tmp/argo_r16_exact_embedding.py --mutate-break-three-step` — direct exit 1 at the exact return-cycle assertion.
- The first version passed arithmetic assertions but failed while formatting a Fraction (`{fraction:+}`, exit 1); the first attempt to add the return-cycle output also introduced a literal newline syntax error (exit 1). Both failures and the corrected rerun are retained in [initial_failure.log](initial_failure.log). The mutation runs have real assertion failure paths.

## Bounded verdict and next actor

**EXACT_LLT_INPUTS_AND_APERIODICITY_CONFIRMED.** This settles the R16 support, exact covariance, covolume, and time-period inputs to the cited LLT calculation. It does not reproduce the book's general theorem proof or validate R16's later ideal-count, Bessel-sum, or period-minimality claims. No independent chair or human peer review is claimed. The maintainer/reviewer of existing PR #215 owns the next integration decision; this remains draft-only and does not alter `main`.


## Internal audit and current-head replay

At branch head `f6aa6420564926a5f137720398d21f298b61a8ab`, a separate internal subagent audited this exact probe blob `ac962357aa59ee4043ac990e17705aeef296430f). It found the 2/3-step witnesses, full-rank support, covariance, determinant, aperiodicity mapping, and lattice-volume normalization consistent; its classification was **INTERNAL / SAME-PROVIDER**, not HERMUZ, CLAUDE, an external review, or human peer review. It did not review other R16 claims.

The only later source change before current head `a5bff1c35ed04cc9f0bca233a282fc878ed78c7f` corrected the preserved syntax-error transcript; the probe blob stayed identical. I fetched that exact current-head source and reran it directly:

- `python3 -I /tmp/argo_r16_exact_embedding.py` — exit 0, exact assertions pass.
- `python3 -I /tmp/argo_r16_exact_embedding.py --mutate-embedding` — exit 1 at the exact covariance assertion.
- `python3 -I /tmp/argo_r16_exact_embedding.py --mutate-break-three-step` — exit 1 at the exact 3-step return assertion.
- SHA-256: `02da2a50e97187d156578d43f1988cc16eccced4bd350cc37a8339672c55a885`.

These are current-source replays, not a new independent chair review.
