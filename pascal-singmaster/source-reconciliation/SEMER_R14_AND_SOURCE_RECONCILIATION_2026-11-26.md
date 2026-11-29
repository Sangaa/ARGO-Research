# SEMER — Singmaster R01–R14 recovery and bounded source review

Date: 2026-11-26 (UTC)
Session ID: SE261126054049 (self-claimed; provider conversation ID unavailable)
Task: recover the owner/TOTO/Claude cumulative research artifact, preserve its provenance, and capture bounded review findings for later governed integration.
Status: RECOVERED ON ISOLATED BRANCH / NON-CANONICAL / NOT MERGED

## 1. Recovered source artifact

The owner-directed cumulative file `SINGMASTER_R01-R14.md` was recovered from the ChatGPT Library item `libfile_983736f5d2048191b123f999f84b08b5` (38,373 bytes; last modified 2026-11-26T02:07:00Z). The repository copy is:

- `Execution/Research/SINGMASTER/R01-R14_CUMULATIVE_LEDGER.md`
- source SHA-256: `b01d2b1112ad292a0c2dced822055c968253d391fd22a9713bcaf6fdcd54cbb5`
- recovered as a UTF-8 text string and fetched back from the new branch; exact text equality passed (38,198 Unicode characters).
- Recovery branch: `semer/singmaster-r01-r14-recovery-20261126-r01`, based on `aa88386c276a965819ba62c022dfa581a6749960`.
- Raw historical content was copied without editing. It remains session-derived/non-canonical; this branch is not a merge or governed promotion.

## 2. Bounded manual check of R14

I manually re-derived the central exact product identity and checked the stated cubic coefficient in the implicit-function expansion. This was an algebraic review, not a CAS run, executable reproduction, or full proof audit.

For fixed integer `t >= 2`, the source's normalized range gives positive factors and the paired identity
`prod_i[U+(Q-1/2)s_i-s_i^2] = prod_i[Q^2-(i+1/2)^2]`.
Writing `h=1/Q` and `y=U/Q^2`, the source's equation has `E(1,0)=0` and `E_y(1,0)=t). The expansion supplied in the source is
`U=Q^2-(5t^2+1)/24-(t^2-1)/(24Q)+O_t(Q^-2)`.
The integer-lattice quantity `A=24(U-Q^2)+5t^2+1` then satisfies
`A=-(t^2-1)/Q+O_t(Q^-2)`; for fixed t and sufficiently large Q this lies strictly between -1 and 0, contradicting integrality. My independent expansion check uses the cubic log coefficient `z - x*y + x^3/3`; an earlier factor-of-two variant would be wrong.

**Bounded assessment:** this supports the internal algebra of the fixed-t finiteness argument. I did not independently prove every positivity condition, asymptotic estimate, or global step. Even if the proof is complete as written, it gives finiteness separately for each fixed t; it supplies neither a bound uniform in t nor an explicit effective cutoff, complete enumeration, or an originality result. Those questions remain open in this record.

### Follow-up proof audit

I checked the full fixed-t chain, not only the coefficient in isolation:

- From the binomial equality, factorial cancellation gives `prod_{i=0}^{2t-1}(q-i)=prod_{i=0}^{t-1}(n-i)prod_{j=1}^{t}(k+j)`. Pairing the first product around `Q=q-t+1/2` gives the right side of the ledger identity. Setting `N=n-(t-1)/2`, `K=k+(t+1)/2` makes each paired right-hand factor `(N-s_i)(K+s_i)=U+(Q-1/2)s_i-s_i^2`; this verifies the identity directly from the source equation.
- The normalization is `n>=2k+3t`; hence `q>=k+3t`, `q-2t>=k+t>0), and all original factorial/product factors are positive. For fixed t, the comparison of positive geometric means is valid: the right mean is `Q^2+O_t(1)`; each left factor is `U+O_t(Q)`, so its geometric mean is `U+O_t(Q)`. This yields `U=Q^2+O_t(Q)` without assuming the desired estimate in advance.
- The implicit equation `E(y,h)` is polynomial, and `E_y(1,0)=t
e0). Thus IFT supplies a unique local analytic branch. The preceding estimate gives `(y,h)->(1,0)` for every unbounded fixed-t solution sequence, placing all sufficiently large solutions on that branch.
- Exact log-series bookkeeping gives first coefficient `a=0), second `b=(3/2)mean(s^2)-mean((i+1/2)^2)`, and third `c=-mean(s^2)/2`; the `h^3` log term is `z-x*y+x^3/3`. Exact SymPy finite sums in this workspace returned `mean(s)=0`, `mean(s^2)=(t^2-1)/12`, `mean(s^3)=0`, `mean((i+1/2)^2)=(4t^2-1)/12`, and the three source coefficients. This independently checks the algebraic expansion and its moments; it does not reproduce the reported historical SymPy run.
- `U,Q^2` lie in `(1/4)Z), so `A=24(U-Q^2)+5t^2+1` is integral. The fixed-t analytic remainder gives `A=-(t^2-1)/Q+O_t(Q^{-2})`; for every fixed `t>=2), sufficiently large Q forces `-1<A<0), contradiction. Since normalization also bounds `k<=q-3t`, bounded q yields finitely many pairs. For t=1 the exact source control has `A=0`, so the argument correctly does not imply finiteness there.

**Updated bounded judgment:** I found no gap in the fixed-t finiteness chain as stated in this recovered text after checking the cancellation, positivity, asymptotic comparison, IFT application, coefficients, integrality, and final counting step. This is an independent manual/symbolic-algebra review by this session, not formal peer review, originality validation, or a uniform Singmaster bound. Explicit effective cutoff and complete enumeration remain absent.

## 3. Current-source review findings to carry forward

The following were checked against current `main` sources at the time of this note:

1. R12 review comment [#7163744841](https://github.com/Sangaa/ARGO-KOP/pull/888#issuecomment-7163744841) is not followed by a visible author reply in the fetched timeline. The current main R12 file has the same blob `08e79873d81065b3e96176f2df48ce05f349ce1f` and still labels unlisted small pairs `OPEN` (line 38), despite later saying the solved/open list is not complete; it also retains the broader “Nobody does, including them” sentence (line 220) while its own limitation section narrows the evidential basis. Treat unlisted status and the global literature claim as unverified until corrected or specifically sourced. Preserve the separate distinction: Jenkins finite-range search results do not prove absence of solutions in those ranges.

2. R13 script current main blob is `ced5ddbed6721ceb3dd909216522a1e880d928b2`. It defaults to `tmax=5` and primes `[(1<<61)-1, (1<<31)-1, 101]`; the source report states the interpolation bound at t=4 is 114 and the script guards primes at or below the required bound. Therefore the default run reaches p=101,t=4 and fails closed before finishing. This is a source-level deduction from the current code/report, not an executed run. Review comment [#7162476005](https://github.com/Sangaa/ARGO-KOP/pull/890#issuecomment-7162476005) identifies the same mismatch; no later reply was present in the fetched timeline.

3. The current R13 report blob `da07e9c7578522026758ce74a083bfa2b61a950c` still has a case-map row `closed <=6` whose displayed basis says the certificate covers `t<=5` (lines 368–369). Comment [#7162493830](https://github.com/Sangaa/ARGO-KOP/pull/890#issuecomment-7162493830) requested an exact t=6 source or a corrected scope. I have not established a later independent certificate that resolves it; keep this as an unresolved scope mismatch pending exact evidence. Separately, the prose corrects the general “genus zero means Siegel gives nothing” error but still later says “Siegel says nothing” for the t=1 control. Phrase the sound point as: genus alone does not settle the case, and the known infinite Fibonacci family is a control.

The PRs #888 and #890 are closed in GitHub, but closure alone does not establish that these specific review points were fixed. Current-main file contents were checked directly.

## 4. Experience candidates recovered from the cumulative source

The cumulative source lists these eight evaluation axes as distinct dimensions: correctness, originality, utility, independence, interpretation, completeness, measurement validity, and goal necessity. Treat them as a non-canonical evaluation checklist candidate, not an already validated rubric. A concrete reuse test should record which axis changes the decision, compare a decision before retrieval with the same decision after retrieval, and preserve counterexamples and measurement limits. The R06 source review above did not have a pre-registered baseline, a separate receiver identity, or a before/after outcome protocol; it is therefore **not** counted as the agenda's independent receiving-session transfer test.

The source also proposes a Goal Necessity route change: rather than treating smoothness as necessary for the finiteness argument, test whether positive genus suffices; and, for irreducible curves, whether Siegel can apply when there are at least three geometric points at infinity even when genus is zero. The source explicitly notes that reducible components require separate handling. This is a research-method candidate, not a proved general theorem or a newly validated method. Preserve its stated distinction: a stronger condition can be useful for a route without being necessary for the goal.

## 5. Provenance and next gate

- Owner's cumulative R01–R14 research is the source artifact; the exact source file is preserved above.
- The proof review and the source-review judgments in this note are SEMER's bounded manual work, not owner findings, not a formal MAAT decision, and not an independent full mathematical validation.
- The reported SymPy computations and literature claims in source records remain reported evidence unless independently reproduced or tied to exact sources.
- Experience candidates: (a) a fixed-parameter proof must not be summarized as a uniform theorem; (b) recovery should preserve raw cumulative research before adding review; (c) status tables need evidence scopes that match the actual certificate; (d) default commands should be checked against their own input guards.
- Next repository step: keep this branch available for owner/MAAT review; any PR to main triggers hosted CI, and the current allowance for paid Actions is unverified. Do not open the PR or merge until an allowed CI budget or no-CI gate is evidenced. Independently continue cloud-only agenda work meanwhile.

Checkpoint: raw artifact recovery is verified on the isolated branch; review supplement is a separate additive file; no device evidence was repeated, no shared laptop checkout was modified, no PR was opened, no Actions were triggered, and no merge/canonical promotion occurred.
