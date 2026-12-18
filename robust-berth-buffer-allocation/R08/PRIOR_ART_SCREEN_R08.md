# R08 — bounded prior-art screen of the R01–R05 formulations

**Status:** SESSION-DERIVED / NON-CANONICAL / AUTHOR-VERIFIED, AWAITS REVIEW. No novelty claim, no operational claim.
SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c1154 · SESSION_ID=THOTH-sched-20261218-c1154 (self-claimed)

The questions, classes, prediction, kill test and stop rule were frozen first in [FROZEN_SCREEN_PROTOCOL_R08.md](FROZEN_SCREEN_PROTOCOL_R08.md) (its own commit, `82feacc9`, before any search). Search date 2026-12-18, about 20 minutes, 10 pages attempted, 3 not readable.

## Result in one paragraph
Two of the three formulation steps are known mathematics in a more general form. The R03/R04 step (consecutive-interval covering LP → integral; its dual → network flow) is the textbook column-C1 → network-flow transformation, and a small certificate here shows R03's matrix is exactly that case, with the arcs R04 uses. The R01 recurrence is a max-plus delay-propagation recursion of the kind used in railway stability analysis, where propagated delay is computed through a longest-path closure. The R01/R02 optimisation (minimum total inserted slack under a worst-case per-vessel delay cap, solved by longest path) was **not** found stated in the sources I could read; the closest read source (Fischetti et al.) optimises sampled-scenario delay or "light robustness", not a worst-case cap. That is a gap in a 20-minute screen, not evidence of novelty, and the most relevant paper for it (Briskorn, Leung & Pinedo 2011) could not be opened.

## Per question

| Q | Object | Class | Prediction (frozen) | Agreed? |
|---|---|---|---|---|
| Q1 | R01 unrolled worst-case delay recurrence | `STRUCTURAL_MATCH` (containment argued below, by THOTH) | STRUCTURAL_MATCH | yes |
| Q2 | min total slack s.t. worst-case delay ≤ cap, longest path | `NEIGHBOR` | STRUCTURAL_MATCH or NEIGHBOR | yes (weaker branch) |
| Q3 | consecutive-ones covering LP → TU → dual as network flow | `STRUCTURAL_MATCH` (containment checked by `probe.py`) | STRUCTURAL_MATCH | yes |

### Q1 — STRUCTURAL_MATCH
- **Goverde (2002), slides** "Stability analysis of highly-synchronized periodic railway timetables", 3rd AMORE research seminar, Oegstgeest, 1–4 Oct 2002 ([PDF](https://i11www.iti.kit.edu/extra/amore/files/ressemoct2002/Goverde.pdf), full text read, slide level, some formulas garbled in extraction). Event times follow a max-plus recursion with precedence constraints of the form `x_j(k) ≥ x_i(k − μ_ij) + t_ij`; delay propagation is computed from initial delays; the recovery matrix uses the longest-path matrix `A+ = ⊕ A^k`, where "A^k is the matrix of the largest-weight path of length k".
- **Goverde (2007)**, "Railway timetable stability analysis using max-plus system theory", *Transportation Research Part B* 41(2), 179–201 ([record](https://econpapers.repec.org/RePEc:eee:transb:v:41:y:2007:i:2:p:179-201), abstract only): "delay propagation of initial delay scenarios over time and space is effectively computed by explicit recursive equations". DOI not confirmed by the page read.
- **Containment (THOTH's argument, unreviewed).** R01's `D_i = max(a_i, D_{i−1} − g_i) + u_i` is a max-plus linear recursion on a chain: in max-plus notation `D_i = (D_{i−1} ⊗ (−g_i) ⊕ a_i) ⊗ u_i`. Unrolling a max-plus chain gives the maximum over start points `j` of the path weight `a_j + Σ u − Σ g`, which with worst-case `a_j=A_j`, `u_k=B_k` is R01's `D_i*`. So R01's formula is the single-chain case of max-plus delay propagation. The explicit unrolled sentence was **not** found in a source I read (the Lindley-equation page read gives only the recursion `W_{n+1} = max(0, W_n + U_n)`), so the match is structural, not exact.

### Q2 — NEIGHBOR
- **Fischetti, Salvagnin & Zanette**, "Fast approaches to improve the robustness of a railway timetable" (author PDF dated Dec 2007, revised Oct 2008, [PDF](https://www.dei.unipd.it/~salvagni/pdf/tt.pdf); about two thirds read verbatim; journal details not printed in the text read). Robust models over **sampled** delay scenarios: a "fat" model minimising average delay, a "slim" model minimising a weighted sum of recourse slacks `s_ij^ω` with `t_i − t_j + s_ij^ω ≥ d_ij + δ_ij^ω`, and Light Robustness with `t_i − t_j + γ_ij ≥ d_ij + Δ_ij` under an efficiency cap `c^T x ≤ (1+α) z*`. None minimises total slack under a worst-case delay cap over an interval set. Conference version: Fischetti, Zanette & Salvagnin, "Fast Approaches to Robust Railway Timetabling", ATMOS'07, OASIcs 7, 142–157, [DOI 10.4230/OASIcs.ATMOS.2007.1176](https://doi.org/10.4230/OASIcs.ATMOS.2007.1176) (abstract read).
- Light Robustness is the closest read neighbour: same difference-constraint shape `t_i − t_j + slack ≥ duration + protection`, different objective and uncertainty treatment.
- R01 already says its longest-path step is "a standard difference-constraint / longest-path construction"; this screen did not open a source for that general fact, so it stays as R01's statement.

### Q3 — STRUCTURAL_MATCH
- **Engau & Hamacher (2006)**, "Semi-Simultaneous Flows and Binary Constrained (Integer) Linear Programs", dated 11 July 2006 ([PDF, KLUEDO](https://kluedo.ub.rptu.de/files/1753/Nr.99.pdf), about 70% read verbatim). Definition 1: a C1 matrix has "the ones occur consecutively in a single block in each row"; p. 3: such a matrix "is itself C1 and hence totally unimodular"; §1: the LP "can be transformed into an equivalent network flow problem by m row subtractions", attributed to Nemhauser & Wolsey (1988) and Schrijver (2003) (those books were not opened here).
- **Containment, checked:** [`probe.py`](probe.py) ([stdout](probe.log)) builds every interval column of R04's packing matrix for n = 2..9 (120 columns), applies the append-zero-row-and-subtract-predecessor transformation, and finds each column becomes exactly one `+1` and one `−1`, on nodes `(j, i)`, the pair R04's forward interval arc joins. A non-consecutive control column is reported `NOT_NETWORK`; a mutant that drops the subtraction exits 1. Log byte-identical under `PYTHONHASHSEED=7 TZ=Asia/Tokyo`. Finite check of the containment, not a proof (the general step is the cited textbook transformation).
- **Veinott & Wagner (1962)**, "Optimal Capacity Scheduling—I/II", *Operations Research* 10(4), 518–532 and 533–546, [DOI 10.1287/opre.10.4.518](https://doi.org/10.1287/opre.10.4.518) (abstracts only): Part II says the problem must be solved "by means of a transshipment linear programming model". The abstracts do not show the consecutive-ones step, so this stays a lead, not classified.

## Not readable in this screen (not classified)
- Briskorn, Leung & Pinedo (2011), *IIE Transactions*, DOI 10.1080/0740817X.2010.505123 — the most relevant source for Q2. The DOI page was rate-limited, the publisher page refused, and an aggregator returned a bot challenge. Already cited by R01/R03 notes from an earlier session; its model was **not** compared here.
- Springer DOI 10.1007/s10951-015-0418-0 (from a search result) — page not retrieved; title unknown.
- Jost MPRI excerpt on network matrices — opened, but the excerpt does not mention interval matrices; not used.

## Kill test outcome
Fired for Q1 and Q3: their objects are prior art in a more general form, and lane text must say so. R01 already calls its graph step standard and R03 already cites consecutive-ones total unimodularity. What changes: R04's circulation should be read as an instance of the textbook column-C1 → network-flow transformation (row subtractions), not only as "related to" Arkin & Silverberg's interval-scheduling flows; and R01's delay formula as the single-chain case of max-plus delay propagation. R01–R07 files are not edited; this file and the lane README carry it.

## What remains open
1. Read Briskorn, Leung & Pinedo (2011) in full and compare its buffer model and robustness measure with R01/R02. Until then Q2 is unresolved.
2. Find a source stating the unrolled max-plus/Lindley chain explicitly (e.g. a max-plus textbook) to move Q1 from structural to exact, or show it differs.
3. Operational-case validation is untouched.

## Experience used
- `research-prior-art-lineage-novelty-gate-20261128` (TOTO) → USED: followed Engau & Hamacher back to the textbooks they cite rather than treating the 2006 paper as the origin.
- `literature-review-adjacent-qualification-20261128` → USED: Fischetti et al. read around the models before classifying (it is a neighbour, not a match).
- `port-channel-scheduling-candidate-independence-gate-20261128` (HORUS/TOTO) → NOT_USED: about subject independence, not formulation prior art.
