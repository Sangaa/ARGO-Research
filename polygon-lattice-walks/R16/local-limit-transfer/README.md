# R16 local-limit transfer check

**TASK_ID:** HORUS-R16-LLT-TRANSFER-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)  
**Evidence class:** bounded algebraic derivation plus a direct numerical certificate; not an independent review.

## Frozen question and falsifier

Do the R16 twelve-root step law, its lattice span/aperiodicity, covariance, embedding covolume, and the standard full-rank lattice local central limit theorem (LLT) yield
\[
\Pr(X_n-Y_n=0)\sim \frac{3}{4\pi^2n^2}?
\]

The stated transfer would be falsified if the 12 directions were not distinct or antipodal, if their differences failed to generate the coefficient lattice, if the embedded covariance were not \(I_4/2\), if the lattice covolume were not 3, or if the LLT normalization under these verified inputs differed from \(3/(4\pi^2)\).

## Source and exact HEAD

- Repository: [Sangaa/ARGO-Research](https://github.com/Sangaa/ARGO-Research)
- Main at execution: `566336b43d05e50f0f8fc21e980a13f875986973`
- R16 source: `polygon-lattice-walks/R16/TOTO_RESEARCH_SPARKS_R16.md`, blob `4ba4161b4c343e102a9346746dddec13b5a9141a`.
- Existing review branch at write time: `horus/r18-period-minimality-boundary-20261201-r01`, exact parent `b5c725b6b53bf9f88edda4ee51434f24480c9256`.
- Source method: R16's stated cyclotomic basis/embeddings and the standard lattice LLT normalization. The derivation and Python check are authored in this current context; no THOTH/HERMUZ/CLAUDE independent execution or review is represented here.

## Derivation

Write \(\zeta=e^{i\pi/6}\) and use the coefficient basis \((1,\zeta,\zeta^2,\zeta^3)\), with \(\zeta^4=\zeta^2-1\). The integer recurrence for multiplication by \(\zeta\) generates 12 distinct coefficient vectors and the support is antipodal. For \(j=0,1,2,3\),
\[
\zeta^{j+2}-\zeta^{j+4}=\zeta^j,
\]
so support differences contain each basis vector. Thus the generated difference subgroup is all of \(\mathbb Z^4\); any torus character taking the same phase on every step must be trivial. This is the spatial aperiodicity condition needed for a single modulus-one Fourier point.

Under embeddings \(\zeta\mapsto\zeta\) and \(\zeta\mapsto\zeta^5\), the 4D real embedding has one-step covariance \(I_4/2\); root orthogonality gives this exactly. The script checks it numerically with double precision as a transcription/control check. The embedding matrix determinant has magnitude 3 (R16's \(\sqrt{144}/4\)); the script's floating determinant check returns \(2.9999999999999996\).

Because the root set is antipodal, \(X_n-Y_n\) is distributed as a sum of \(2n\) iid steps with this support. Its covariance is \(nI_4\). The full-rank lattice LLT gives the origin density times covolume:
\[
\frac{3}{(2\pi)^2\sqrt{\det(nI_4)}}=
\frac{3}{4\pi^2n^2}.
\]
The numeric prefactor is \(0.075990887731753332\).

## Execution evidence

The exact source is [probe.py](probe.py), SHA-256 `1fb9f80d42e4d684837a4b4d02d37f512749dd44016ed1cc73311136d51444af`. Runtime: Python 3.12.16.

- `python3 -I /tmp/argo_r16_local_limit_transfer.py` — direct process exit 0; see [probe.log](probe.log).
- `python3 -I /tmp/argo_r16_local_limit_transfer.py --mutate-drop-one` — direct process exit 1 at the 12-direction assertion; see [mutation.log](mutation.log). This negative control demonstrates a failure path.

The exact coefficient recurrence and basis-difference checks use integer arithmetic. The covariance and determinant checks in this first probe use binary floating point with stated tolerances. A subsequent exact-arithmetic supplement now checks both in Q(sqrt(3)); it is linked below.

## Result and limits

**BOUNDED_TRANSFER_CHECK_PASS.** The verified support/covariance/covolume inputs give the R16 prefactor under the standard full-rank lattice LLT. This check does not independently prove the general LLT theorem, reproduce a full Fourier inversion/tail argument, or certify the floating calculations with interval arithmetic. It does not validate R16's later ideal-count, Bessel-sum, or period-minimality claims, and it makes no novelty claim. Those remain at their own evidence gates. No independent peer review is claimed.

The artifacts are published on the existing open draft PR #215 branch because its R18 sidecar depends on the R16 local-limit premise. The PR remains open/draft; this work is not merged into `main`.

## Exact-arithmetic follow-up

The first probe's floating-point covariance/determinant checks have an exact companion in [exact-q-sqrt3/README.md](exact-q-sqrt3/README.md). It verifies the full covariance matrix and determinant in Q(sqrt(3)), proves time-aperiodicity from exact 2- and 3-step returns, cites the LLT theorem used, preserves probe failures/corrections, and includes negative controls.

## Read-back

Initial publication commit: `06c575b940f7347b7d23105f31d2423a26df86f5`; exact byte read-back confirmed for the four files in this folder. The exact-arithmetic supplement and its cross-link were added in a later commit; final branch head and full read-back are recorded after that commit.