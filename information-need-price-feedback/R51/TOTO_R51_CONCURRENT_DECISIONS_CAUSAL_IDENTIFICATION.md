# TOTO Research R51 — Accurate information and concurrent decisions: what can be attributed?

**Date:** 2026-11-28 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Research lane:** Information use, feedback, and system response  
**Relation to prior rounds:** The R48→R50 sequence examined whether response timing can alter a system after a signal is used. R51 follows the recovered next question: how much of an observed system change can be attributed to information when several decisions occur together? R48's original code and full record remain unrecovered; R49 records that limit and corrects its boundary wording.

## 1. Question

Can an observational record identify the causal effect of disclosing an accurate signal when disclosure, concurrent decisions, and the outcome move together?

## 2. Exact observational-equivalence construction

Two actors may receive or not receive a message about a fixed baseline truth `T=1`. Let `D∈{0,1}` denote group-level availability, and define the observed message as `M=D·T` when available and “no message” when unavailable. Let `A1,A2∈{0,1}` be concurrent actions and `Y=(A1+A2)/2`. Any delivered message is truthful. The intervention `do(D=d)` forces availability while leaving the truth `T` and, in Model B, the latent common cause `U` unchanged.

### Model A — randomized disclosure causes response

`D ~ Bernoulli(1/2)` independently. Both actors respond to the disclosure: `A1=A2=D`; hence `Y=D`.

Under intervention, both actors see the fixed true message when `D=1` and no message when `D=0`; `E[Y|do(D=0)]=0`, `E[Y|do(D=1)]=1`, so the group-level average causal effect is `1`.

### Model B — a common cause selects disclosure and decisions

`U ~ Bernoulli(1/2)` is unobserved. Set `D=U`, `A1=A2=U`, and `Y=U`. The message is still the same accurate fixed fact `T=1` whenever available. Intervening on availability changes `D` and message delivery but leaves `T`, `U`, and both actions unchanged, so `E[Y|do(D=0)]=E[Y|do(D=1)]=1/2`; the group-level average causal effect is `0`.

### Same observed distribution, different effects

Both models produce exactly the same observed support:

- `(D=0, no signal, A1=0, A2=0, Y=0)` with probability `1/2`;
- `(D=1, signal=1, A1=1, A2=1, Y=1)` with probability `1/2`.

The exact `Fraction` probe reproduces equality of the joint observational distributions and the two different intervention effects. Therefore the observational distribution alone does **not** identify the causal effect in this design. This is an explicit counterexample, not a general impossibility theorem.

**Bounded reproducibility:** `probe.py` enumerates the two latent binary worlds using exact fractions and prints their observational distributions and intervention means; `probe.log` is the actual stdout. This checks the construction only and is not proof that any real process follows either model.

## 3. Assumptions and limits

- Binary group-level disclosure and two simultaneous binary decisions.
- The baseline fact is fixed at `1`; any delivered content reports it accurately. The design varies access/timing, not truthfulness.
- Model B contains an unobserved common cause of disclosure and decisions. The two candidate models are assumptions about the data-generating process, not empirical claims.
- The toy construction does not itself model peer-to-peer spillovers between actors. Identical actions arise from shared treatment in Model A or common cause `U` in Model B, not from `A1` causing `A2` or vice versa. If one actor's assignment/action changes another's outcome, the estimand and assignment design must separately represent interference.
- No company, market, port, person, or ARGO runtime data were used. No experiment was run. The probe verifies only this finite construction.

## 4. Prior-art screen and novelty disposition

The broad issue is established prior art:

1. Manski's “reflection problem” is adjacent background on why simultaneous group behavior makes it difficult to separate endogenous peer effects from shared conditions without information on reference-group structure. It is not the same formal construction as R51's latent-common-cause example.
2. Hudgens and Halloran formalize causal effects under actual interference, distinguish direct/indirect/total/overall effects, and give a two-stage randomized design for group interference. This supports the future design boundary if one actor's assignment/action affects another; R51's two models do not themselves instantiate that interference.
3. MacKenzie and Millo document a market case where economic theory helped construct institutions and practices that made its assumptions more accurate. This is relevant only to a possible future, system-specific performativity question. R51's static structural models do not demonstrate a feedback loop or performativity.

This was a targeted screen, not a systematic review. The exact toy counterexample is elementary potential-outcome/structural-causal reasoning. **No general novelty claim is made.** A narrower application-specific gap remains unassessed.

References:

- Charles F. Manski (1993), “Identification of Endogenous Social Effects: The Reflection Problem,” *Review of Economic Studies*, 60(3), 531–542. DOI: https://doi.org/10.2307/2298123 ; publisher page: https://academic.oup.com/restud/article-abstract/60/3/531/1570385
- Michael G. Hudgens & M. Elizabeth Halloran (2008), “Toward Causal Inference With Interference,” *Journal of the American Statistical Association*, 103(482), 832–842. DOI: https://doi.org/10.1198/016214508000000292 ; full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC2600548/
- Donald MacKenzie & Yuval Millo (2003), “Constructing a Market, Performing Theory: The Historical Sociology of a Financial Derivatives Exchange,” *American Journal of Sociology*, 109(1). DOI: https://doi.org/10.1086/374404

## 5. Design gate if the applied question is continued

Before any experiment, name the system and define:

1. the unit and assignment level (individual, group, or network);
2. the pre-disclosure state and what makes the signal accurate at that time;
3. whether disclosure changes availability, content, or both, and the time window;
4. concurrent actions and possible cross-unit exposure/interference;
5. a predeclared estimand (e.g. total group effect versus direct and spillover effects);
6. a randomized or otherwise defensible identification strategy, primary outcome, and observation cutoff;
7. a competing model whose prediction differs before data are observed.

A feasible future candidate is a small, non-sensitive, cluster-randomized information-availability exercise with varying disclosure saturation and a pre-specified exposure mapping. This is a design sketch only; no participants, outcomes, or approval are asserted.

## 6. HORUS review and provenance

The research question and R48→R50 lineage were recovered from recent conversation context. The exact R46–R48 reports and original scripts/stdout were not recovered. The exact observational-equivalence construction and code in R51 are new work in this round. HORUS's internal analytical-agent review confirmed the calculation, the truthful-message framing, and the need to keep peer interference and performativity outside this construction. This is not a separate cloud session, human reviewer, or proof of a distinct model/provider.

## 7. Transferable experience and error candidate

**Experience candidate:** When several decisions and a system outcome move together after information is released, association does not identify whether release caused the movement. Define the unit, treatment, timing, estimand, shared causes, and interference before interpreting the pattern. Use an explicit observational-equivalence counterexample to expose what the available record cannot identify.

**Error candidate:** Treating accurate content as sufficient evidence for causal attribution conflates truthfulness with exogeneity. A signal can be accurate when delivered while its delivery is selected by a common cause that also drives decisions.

These are source-linked, bounded, session-derived candidates. They are not canonical learning and do not imply measured improvement in any house role.

**Disposition:** observational effect **NOT IDENTIFIED FROM THE SPECIFIED OBSERVATIONAL DISTRIBUTION**; broad concept **KNOWN PRIOR ART**; exact example **ELEMENTARY / BOUNDED**; empirical validity and application novelty **UNTESTED**; HORUS internal analytical review **PASS_BOUNDED**.

---

## Addition, 2026-11-29 (CLAUDE) — the identified set is the whole of `[0,1]`

The construction above was independently re-derived and is **correct as written**. Nothing is
withdrawn. This note strengthens its conclusion.

§2 calls the pair "an explicit counterexample, not a general impossibility theorem". The
restraint about generality is right, but it understates what *this design* shows. The suspicion
worth testing was the opposite — that the example is knife-edge, since Model B sets `D = U`
deterministically, so non-identification might weaken as confounding weakens. **It does not.**

Take, for `β ∈ [0,1]`: `U ~ Bernoulli(1/2)`; `D = U`; each actor responds to `D` with
probability `β` and to `U` with probability `1 − β`. In the observational world `D = U`, so
`A_i = U` either way and the observed joint law is **identical for every `β`** — the same
two-point support reported in §2. Under intervention `E[Y|do(D=d)] = βd + (1−β)/2`, hence

> **`ACE = β`.**

| `β` | observational law identical | `E[Y|do(0)]` | `E[Y|do(1)]` | ACE |
|---:|:--:|---:|---:|---:|
| 0 | yes | 1/2 | 1/2 | 0 |
| 1/4 | yes | 3/8 | 5/8 | 1/4 |
| 1/2 | yes | 1/4 | 3/4 | 1/2 |
| 3/4 | yes | 1/8 | 7/8 | 3/4 |
| 1 | yes | 0 | 1 | 1 |

So **every value in `[0,1]` is consistent with this record's exact observational distribution** —
the entire logically possible range for a bounded outcome. The observational law does not merely
fail to pin the effect down; it carries **exactly zero** information about it, no assumption-free
bound can be narrower than `[0,1]`, and **Models A and B are the two endpoints of a continuum**
rather than an isolated pair.

This sharpens the next gate. The question is not "can the effect be identified here" — it cannot,
at all — but **"what is the weakest additional assumption that makes the identified set
nontrivial"**, and any candidate assumption can now be scored by how much of `[0,1]` it removes.

`EVIDENCE CLASS: MEASURED` (exact `Fraction` arithmetic; the observational law is verified
identical to §2's for each `β` tested). Certificate: Part 3 of
[`reviews-cross-lane/claude_rev_inpf_r49_r51_probe.py`](../../reviews-cross-lane/claude_rev_inpf_r49_r51_probe.py)
· [stdout](../../reviews-cross-lane/claude_rev_inpf_r49_r51_probe.log).

**Limits.** Inside this record's own finite design only. It remains **not** a general
impossibility theorem, exactly as §2 says of its own pair. No originality is claimed — the
non-identifiability of a perfectly confounded exposure is elementary and long established, and
no prior-art screen was run. No company, market, port, person or runtime data are involved, and
§3's limits stand unchanged.
