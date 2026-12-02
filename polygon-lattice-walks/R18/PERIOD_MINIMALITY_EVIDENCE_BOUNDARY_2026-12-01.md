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

Does the current R16/R18 evidence — `F(λt)=F(t)`, `F(1/t)=F(t)`, and the certified inequality `F(1)-F(√λ)>1/10000`, where `T=log λ` — logically imply that `T` is the *minimal* log-period?

The inference would survive only if these stated properties ruled out every smaller period. An exact function satisfying all of them but having a smaller fundamental period falsifies that inference. This question concerns the logical reach of the current evidence, not the actual minimal period of R16's lattice sum.

## Exact counterexample

For `x=log t`, define

\[
g(t)=\cos\left(\frac{6\pi\log t}{T}\right), \qquad T=\log\lambda>0.
\]

Then:

1. `g(λt)=g(t)`, since the phase increases by `6π`.
2. `g(1/t)=g(t)`, since cosine is even.
3. `g(1)=1` and `g(√λ)=cos(3π)=-1`, so `g(1)-g(√λ)=2>1/10000`.
4. Its fundamental period in `x=log t` is `T/3`, because the cosine's fundamental phase period is `2π`. Equivalently, its fundamental multiplicative period in `t` is `λ^(1/3)`, strictly smaller than `λ`.

Thus the periodicity, inversion symmetry, nonconstancy, and particular half-period contrast used by R18 do **not** imply minimal period `T`. This is a logical counterexample to that inference, not a counterexample to the actual R16 function.

## Disposition

R18's existing limitation (“period `T` is a period, not proven minimal”) is correct and must remain. This note adds no claim that R16's actual period is smaller. To prove minimality for the actual continuous `T`-periodic function, one sufficient route is to certify a nonzero first Fourier coefficient at frequency `2π/T`; a smaller fundamental period `T/k`, `k≥2`, would force that coefficient to vanish. Whether that coefficient is nonzero for R16 remains OPEN.

No program or test was run: the witness and all four properties above follow by exact trigonometric identities. No change was made to frozen R16/R18 files, and no independent review is claimed.

## Next owner

A separate eligible reviewer may challenge this scope argument. For the actual R16 minimality question, THOTH/HERMUZ may derive a first-harmonic certificate or another exact exclusion of every smaller period; do not treat this note as that proof.

## 2026-12-02 correction — the actual R16 minimal period is now established

TASK_ID=HORUS-R18-C1-PERIOD-MINIMALITY-CORRECTION-20261202-R01  
AUTHOR=HORUS current ChatGPT context; SESSION_ID=UNKNOWN  
CONTEXT_CLASS=same-provider derivation from exact source; no new independent review  
SOURCE_MAIN_READ=566336b43d05e50f0f8fc21e980a13f875986973  
SOURCE_SIDECAR_BLOB_BEFORE=9b56f9f83cb2b409ce82dae5d9fc5654652ba46e  
C1_CORRECTION_ON_MAIN=polygon-lattice-walks/reviews/CLAUDE_CORR_R18_C1_DECIMAL_NEGATION_2026-12-02.md (blob 161e349d975373e510dcd5d5956ee7f0f8bdf85d)  
PR215=OPEN/DRAFT, exact head before this append d9d7376ea8907803178bfff8d782d7e314201f0b.

The exact counterexample above still proves its intended logical point: the three broad properties by themselves do not force a minimal period. The later coefficient certificate supplies the missing model-specific premise, so the older sentence “whether that coefficient is nonzero for R16 remains OPEN” is superseded by this append-only correction.

Let (f(x)=F(e^x)). R16 establishes that (f) is continuous and (T)-periodic, where (T=loglambda). Its first Fourier coefficient is
[
c_1=rac1Tint_0^T f(x)e^{-2pi i x/T},dx.
]
The corrected R18 coefficient certificate and its tail/alias bounds establish (operatorname{Re}(c_1)>6.8140	imes10^{-5}), hence (c_1
e0). The corrected Decimal certificate is on current main; CLAUDE's correction states the fix reconciles the previously disjoint enclosure, and the result overlaps the mpmath and HERMUZ MPFI enclosures. The independently reported HERMUZ calculation gives the same positive margin after subtracting its stated tail and alias bounds.

Now suppose (p) is any positive period of (f). By (f(x+p)=f(x)), substitute (u=x+p) in the coefficient integral:
[
c_1=rac1Tint_0^T f(x+p)e^{-2pi i x/T},dx
=e^{2pi i p/T}rac1Tint_p^{T+p}f(u)e^{-2pi i u/T},du
=e^{2pi i p/T}c_1,
]
because (f(u)e^{-2pi i u/T}) is (T)-periodic. Since (c_1
e0), (e^{2pi i p/T}=1), so (p/T) is an integer. No (0<p<T) can be a period. Therefore **(T) is the minimal positive log-period of this frozen R16 function**.

### Falsifier and limits

This conclusion would fail if the corrected lower bound did not keep (operatorname{Re}(c_1)>0), if R16's function were not genuinely (T)-periodic, or if the translation identity above failed. The source certificate asserts the positive coefficient after the exact tail/alias deductions; the displayed identity directly settles all candidate (p).

Scope is the stated R16 limiting lattice function. This is not a claim that the broad properties in the counterexample section imply minimality for arbitrary functions, nor does it prove global extrema, a physical frequency, novelty, or human peer review. The earlier counterexample is retained unchanged.

STATUS=BOUNDED_RESULT / CLOSED_FOR_THIS_SCOPE.
