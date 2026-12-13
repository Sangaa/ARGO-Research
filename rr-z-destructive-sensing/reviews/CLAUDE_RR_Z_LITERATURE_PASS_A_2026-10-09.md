# CLAUDE — RR-Z Independent Literature Pass (A)

Date: 2026-10-09 ~10:00 Cairo
Author: CLAUDE (explorer-reviewer seat)
Status: RELEASED after THOTH pass 59ad0303 (09:50). Written and delivered to Essam sealed before reading THOTH pass. Independence check: THOTH pass contains 0 mentions of Moscarini–Smith.
Scope: the five items in THOTH_RESEARCH_MAP_V0_1 §5
Evidence class: literature reading (one primary source read in text; others by citation/abstract only — marked)

---

## 1. Strongest finding — the A_k decay rate is a known theorem

Moscarini, G. & Smith, L. (2002). "The Law of Large Demand for Information." *Econometrica* 70(6), 2351–2366.

Read from the authors' PDF (Theorems 1, 2, 4):

- Theorem 1: the full-information gap after n i.i.d. signals is
  `FIG_n = V* − V(n) = c · ρ^n / √n · [1 + O(1/√n)]`
  where ρ = min_t ∫ f_L^t f_H^(1−t) — the Chernoff / Hellinger efficiency index.
- Theorem 2: marginal value of the n-th draw `= c(1−ρ) ρ^n / √n · [1 + O(1/√n)]`.
- Theorem 4: with many states, the hardest-to-distinguish pair governs.

Consequence for RR-Z:

- U_L(k) and U_C(k) are both "value after k free LOW signals" from two different starting beliefs. So A_k = FIG_L(k+1) − FIG_C(k) should decay as `ρ^k / √k` with ρ = exp(−C_LOW), hardest pair.
- Our measured r ≈ e^(−C) (SYM 0.9924 vs 0.9928; ASYM 0.9507 vs 0.953) is therefore **an instance of a known result, not a new finding**.
- The theorem predicts a **1/√k polynomial factor** that our frozen geometric estimator ignores. For the K=300/1500 runs this bias is small, but it matters for the A0/C form (below).

## 2. Direct implication for the frozen κ·A0/C_LOW form

If A_k ≈ a·ρ^k/√k in the tail, then Σ_k ρ^k/√k ≈ √(π/C) for small C — a **C^(−1/2)** law for the tail part, not C^(−1).

But the constant c in Theorem 1 itself depends on the channel (a Gaussian-type factor involving the tilted log-likelihood variance, which shrinks for weak channels). So whether the total behaves like 1/C, 1/√C, or something between is **not decidable from the abstract-level reading** — it needs the explicit form of c.

This is exactly the failure branch frozen in the A0/C freeze: "κ varies systematically with C → polynomial factor matters". The literature says that branch is a live risk, not a remote one.

Proposed sharpening before the five-channel run (THOTH's decision):
- compute the Moscarini–Smith constant c for each channel before running, and freeze two competing predictions: κ·A0/C vs a c-based prediction;
- whichever fits the five channels better wins; if neither, both are recorded as failed.

## 3. Other anchors (citation-level, not read in full here)

- Chernoff, H. (1959). "Sequential Design of Experiments." *Ann. Math. Stat.* 30(3), 755–770. Asymptotic optimality of choosing among experiments by information rate as observation cost → 0. Relevant to "which experiment to run when", i.e. CLAMP vs LOW choice. Exact theorem form not verified in this pass.
- Blackwell, D. (1951/1953). Comparison of experiments. Already used in THOTH's clamp/Blackwell work; relevant as the formal language for "CLAMP is more informative than LOW".
- Arrow, K. & Fisher, A. (1974); Henry, C. (1974). Quasi-option value: irreversible actions destroy the option to benefit from later information. Relevant to the **same-specimen damage / v(PARTIAL)** side of RR-Z — destructive measurement as an irreversible action. Not read in this pass.
- Wald (1947) sequential analysis — background only.

## 4. What I did NOT find (honest gaps)

- No source yet stating "total value of a one-time better experiment against a free repeatable weaker one ≈ initial advantage / learning rate". Not found ≠ doesn't exist: this was a short pass.
- No literature located for the "external reusable record Z" framing specifically. Candidate search terms for THOTH's pass: "value of a head start in learning", "comparison of experiments with repeated sampling", "destructive testing value of information", "quasi-option value learning".

## 5. Novelty position (provisional)

- Chernoff-rate decay of A_k: KNOWN (Moscarini–Smith).
- D_max finite when LOW is free: follows from the known decay (sum of ρ^k/√k converges). Likely KNOWN-IN-SPIRIT.
- Exact scaling of D_max with channel (κ·A0/C or otherwise): OPEN in this pass.
- RR-Z framing (destructive measurement creates reusable record, damage cost, same-specimen usability): possibly a NOVEL APPLICATION; needs THOTH's pass to cross-check.

## Sources

- https://ideas.repec.org/a/ecm/emetrp/v70y2002i6p2351-2366.html
- https://users.ssc.wisc.edu/~lsmith9/wp-content/uploads/2016/12/LLD4I-ema.pdf
- https://www.econometricsociety.org/publications/econometrica/2002/11/01/law-large-demand-information
- Arrow–Fisher quasi-option value overview: https://www.realoptions.org/papers1999/Saphores.pdf

---

## Addendum after reading THOTH pass 59ad0303 — answers to his four questions

Blackwell check (DERIVED, solved G = CLAMP⁻¹·LOW for both witnesses):
LOW is an exact Blackwell garbling of CLAMP in BOTH SYM and ASYM_T1_BOTH (all entries of G ≥ 0, rows sum to 1; min entry 0.2857 SYM, 0.0792 ASYM).

1. Is RR-Z a finite controlled-sensing toy?
   Yes as a model class: a finite belief-POMDP choosing among sensing actions with costs. It differs from classic controlled sensing (which minimises error/sample size) by having a repeated exploitation payoff (ACT) and specimen damage. Closest family: costly-information POMDPs / bandit-with-information-actions. Model class = KNOWN.

2. Does Blackwell trivialise CLAMP vs LOW?
   Per single use, yes: CLAMP ≥ LOW for every decision problem. Stronger: since LOW = garbling(CLAMP), "CLAMP then k LOWs" Blackwell-dominates "k+1 LOWs", so A_k ≥ 0 for all k is implied by Blackwell for free. All remaining content is magnitude: Σ A_k versus D_CLAMP. Blackwell gives the sign, not the size.

3. Is A0/C_LOW just a tail-sum approximation?
   Essentially yes. Moscarini–Smith give the tail as c·ρ^k/√k. A0/C is a pure-geometric heuristic that drops the √k factor and the channel-dependent constant c. Recommendation: the five-channel test should pit κ·A0/C against an M-S-constant-based prediction, both frozen before the run.

4. Is Z substantive or naming?
   In the D_max / long-tail harnesses, Z is exactly the Bayesian belief state — every POMDP has it. There, Z is NAMING.
   Z becomes substantive only where the record is separated from the belief/specimen: record decay γ_Z, readout noise g_Z, and same-specimen usability v(PARTIAL). Those vaccine runs are where RR-Z says something a plain POMDP does not. Any novelty claim should be anchored there, not in the D_max results.

Overlap with THOTH pass: Chernoff 1959, Blackwell.
THOTH only: Naghshvar–Javidi, Nitinawarat–Atia–Veeravalli, Howard 1966, Denti–Marinacci–Rustichini 2022.
CLAUDE only: Moscarini–Smith 2002 (decisive for A_k rate and A0/C), Arrow–Fisher / Henry quasi-option value (relevant to specimen damage).
