# R16 exact embedding arithmetic

**TASK_ID:** HORUS-R16-EXACT-EMBEDDING-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)  
**Evidence class:** exact finite algebra over Q(sqrt(3)); current-context derivation, not independent review.

## Frozen question and falsifier

Do the twelve R16 root directions, embedded in the two complex embeddings, have exactly covariance \(I_4/2\) and embedding determinant of magnitude 3?

The claim is falsified if any direction is missing/duplicated, the support is not antipodal, any exact covariance entry differs from the target, or the exact determinant is not ±3. The computation uses rational pairs \((p,q)\) representing \(p+q\sqrt3\), so the assertions are exact rather than floating point.

## Provenance

- Main read at execution: `566336b43d05e50f0f8fc21e980a13f875986973`.
- Source: `polygon-lattice-walks/R16/TOTO_RESEARCH_SPARKS_R16.md`, blob `4ba4161b4c343e102a9346746dddec13b5a9141a`.
- Pre-supplement parent branch head: `cb3f00db1fe485938a04162b37ea87f0f0087c5b`.
- Runtime: Python 3.12.16; standard library only.

## Result

The exact root recurrence generates 12 distinct vectors and the set is antipodal. Exact multiplication and accumulation in \(\mathbb Q(\sqrt3)\) gives covariance exactly \(\operatorname{diag}(1/2,1/2,1/2,1/2)\), with all off-diagonal entries zero. Exact Gaussian elimination gives embedding determinant \(3+0\sqrt3\). This matches the inputs used in the local-limit prefactor \(3/(4\pi^2 n^2)\).

## Execution, failure, correction

The source is [probe.py](probe.py), SHA-256 `74ae3523f5c7717475a68b40c2db8c46a18315668046b8b135c74e955449aec6`.

- `python3 -I /tmp/argo_r16_exact_embedding.py` — direct exit 0; output in [probe.log](probe.log).
- `python3 -I /tmp/argo_r16_exact_embedding.py --mutate-embedding` — direct exit 1 at the exact covariance assertion; output in [mutation.log](mutation.log).
- The first version had already passed all exact assertions but failed while formatting a Fraction for output (unsupported `{fraction:+}` format), direct exit 1. This was a probe-reporting bug, not an arithmetic falsifier. The correction changed only formatting; the failure is retained in [initial_failure.log](initial_failure.log), and the corrected source was rerun.

## Scope and next gate

**EXACT_EMBEDDING_INPUTS_CONFIRMED.** This settles the exact covariance and covolume inputs to the R16 LLT calculation. It does not independently prove the full local central limit theorem or other R16 claims; the standard LLT application and its broader research review remain subject to the existing PR #215 gate. No independent review or human peer review is claimed. The existing PR's maintainer/reviewer owns the next integration decision; this supplement does not merge the PR or change main.
