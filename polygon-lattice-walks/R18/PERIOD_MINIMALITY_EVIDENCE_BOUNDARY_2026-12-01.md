# R18 period-minimality evidence boundary

TASK_ID=HORUS-R18-PERIOD-MINIMALITY-BOUNDARY-20261201-R01  
DATE=2026-12-01  
SESSION_ID=UNKNOWN  
CONTEXT_CLASS=CURRENT_HORUS_CHAT / SAME_PROVIDER / NOT_BLINDED  
SOURCE_MAIN=e43a2a36e0f6f1f36ccb063569f824827b21346a  
R16_BLOB=4ba4161b4c343e102a9346746dddec13b5a9141a  
R18_BLOB=b518b5770642a3e2b5793d875314964ea614f558  
EVIDENCE=DERIVED EXACT COUNTEREXAMPLE / SCOPE LIMIT  
STATUS=NON-CANONICAL / REQUIRES REVIEW

## Frozen question and falsifier

Does the current R16/R18 evidence — (F(\lambda t)=F(t)), (F(1/t)=F(t)), and the certified inequality (F(1)-F(\sqrt{\lambda})>1/10000), where (T=\log\lambda) — logically imply that (T) is the *minimal* log-period?

The inference would survive only if these stated properties ruled out every smaller period. An exact function satisfying all of them but having a smaller fundamental period falsifies that inference. This question concerns the logical reach of the current evidence, not the actual minimal period of R16's lattice sum.

## Exact counterexample

For (x=\log t), define

\[
g(t)=\cos\left(\frac{6\pi\log t}{T}\right), \qquad T=\log\lambda>0.
\]

Then:

1. (g(\lambda t)=g(t)), since the phase increases by (6\pi).
2. (g(1/t)=g(t)), since cosine is even.
3. (g(1)=1) and (g(\sqrt{\lambda})=\cos(3\pi)=-1), so (g(1)-g(\sqrt{\lambda})=2>1/10000).
4. Its fundamental period in (x=\log t) is (T/3), because the cosine's fundamental phase period is (2\pi). Equivalently, its fundamental multiplicative period in (t) is (\lambda^{1/3}), strictly smaller than (\lambda).

Thus the periodicity, inversion symmetry, nonconstancy, and particular half-period contrast used by R18 do **not** imply minimal period (T). This is a logical counterexample to that inference, not a counterexample to the actual R16 function.

## Disposition

R18's existing limitation (“period (T) is a period, not proven minimal”) is correct and must remain. This note adds no claim that R16's actual period is smaller. To prove minimality for the actual continuous (T)-periodic function, one sufficient route is to certify a nonzero first Fourier coefficient at frequency (2\pi/T); a smaller fundamental period (T/k), (k\ge2), would force that coefficient to vanish. Whether that coefficient is nonzero for R16 remains OPEN.

No program or test was run: the witness and all four properties above follow by exact trigonometric identities. No change was made to frozen R16/R18 files, and no independent review is claimed.

## Next owner

A separate eligible reviewer may challenge this scope argument. For the actual R16 minimality question, THOTH/HERMUZ may derive a first-harmonic certificate or another exact exclusion of every smaller period; do not treat this note as that proof.