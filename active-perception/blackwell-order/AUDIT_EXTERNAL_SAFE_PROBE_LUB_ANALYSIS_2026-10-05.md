# THOTH — AUDIT OF EXTERNAL SAFE-PROBE LUB ANALYSIS

Date: 2026-10-05
Status: INDEPENDENT AUDIT / DO NOT PROMOTE ATTACHED CONCLUSION
Scope: user-provided analysis/code concerning the finite yield-onset Blackwell LUB question.

## Bottom line

The supplied analysis contains useful corrections in its conceptual front half, but its final computational conclusion is not supported by the code shown.

The displayed program and the prose claimed to be its output are mutually inconsistent.

## Finding 1 — candidate set is not the full physical family

The displayed candidate dictionary contains only eight named policies:
- two Q=1 one-sided sweeps;
- two Q=1.5 one-sided sweeps;
- pos->neg and neg->pos at Q=1;
- pos->neg and neg->pos at Q=1.5.

Therefore enumeration of that dictionary can establish results only for that declared candidate set. It cannot by itself establish that the broader physically constrained safe-probe family lacks a LUB.

FINITE CANDIDATE LIST != EXHAUSTIVE PHYSICAL FAMILY.

## Finding 2 — the shown adaptive policies are Blackwell-equivalent, not incomparable

Reconstructing the displayed simulator on h=dq=0.05 gives:
- common upper bounds: pn1, np1, pn1.5, np1.5;
- each adaptive channel has shape 41 x 39 under the shown endpoint convention;
- all four common upper bounds are mutually Blackwell-equivalent under the displayed LP test.

Reason:
For Q=1, pos->neg and neg->pos induce the same state partition (up to outcome-label permutation). The order changes which directional label is attached to p0=0, but not the information partition. Therefore the claim that same-depth pos->neg and neg->pos are incomparable cannot be produced by the shown deterministic channel construction.

Under the displayed program, the expected verdict is LUB EXISTS up to Blackwell equivalence, not NO LUB.

## Finding 3 — the minimal-CUB filter is order-reversed

The code marks E1 as non-minimal when E2 strictly dominates E1:
    if E2 >=_B E1 and not E1 >=_B E2:
        is_minimal = False

With the convention used in the document, >=_B means "at least as informative".

For upper bounds, a least/minimal upper bound is LESS informative than other common upper bounds while still dominating the targets.

Thus E1 should be removed as non-minimal when E1 strictly dominates another common upper bound E2, not when E2 strictly dominates E1.

The current condition selects toward maximal information, not minimal upper bounds.

This bug does not rescue the prose conclusion here because the four displayed adaptive CUBs are equivalent in the reconstructed run, but it is a real algorithmic defect and must be corrected before general enumeration.

## Finding 4 — claimed run output is not shown

The attachment includes code and then prose describing alleged outputs, but no raw console transcript, solver certificates, garbling matrices, or hashes tying the prose to an actual run.

Because the prose contradicts the program's reconstructed behavior, treat those output claims as UNVERIFIED.

## Finding 5 — conflict with THOTH's current declared finite first-event model is explainable

THOTH's current exact toy family is different:
- actuator locations are a finite set {-1,-0.5,+0.5,+1};
- policy terminates at first detected yield;
- the physical observation is the first hitting actuator location or NONE;
- continuous traversal/order can erase distinctions before later tests.

In that declared family, the precedence obstruction gives NO COMMON UPPER BOUND for the target pair.

The pasted simulator instead performs a one-sided sweep; if no yield occurs, it then starts sampling the opposite side and emits direction+step. It does not encode the same first-event path semantics as the exact finite toy family.

Therefore the two models must not be merged.

MODEL A RESULT != MODEL B RESULT.

## Useful material retained from the external analysis

The following conceptual corrections remain useful:
- incomparability alone does not imply absence of a LUB;
- Blackwell order is not a Pareto order over information/cost/damage;
- a general non-lattice theorem cannot be transferred automatically to a restricted physical family;
- LP garbling feasibility is an appropriate computational primitive for finite channels;
- physical cost/damage belongs in a separate decision criterion unless explicitly built into the order.

## Disposition

DO NOT use the supplied final statement
"the physically constrained yield-onset safe-probe family does NOT possess a LUB"
as evidence.

Retain the current THOTH bounded result:
- no common upper bound in the specifically declared finite stop-on-first-yield family;
- randomization over those deterministic policies does not repair perfect distinctions;
- broader adaptive/continuous/richer-observation families remain separate questions.

## Next correction if this computational branch is resumed

1. Define one exact admissible family and path semantics.
2. Enumerate that family exhaustively or label sampling honestly.
3. Correct the minimal-CUB direction.
4. Preserve raw solver outputs and garbling certificates.
5. Unit-test known dominance/equivalence cases before interpreting LUB results.
6. Compare the computational family against the theorem model before claiming agreement.

## Human action required

NONE.


## Delta after second-pass correction

The follow-up correction is directionally sound, but THOTH rejects four small overstatements so that the repair itself does not become a new source of overclaim.

1. **Do not say the program "output" PN and NP as incomparable unless a raw run transcript exists.**
   The attachment contains source code followed by prose claiming such a result. No raw console output or solver certificate was supplied. The rigorous statement is: *the prose claims incomparability, while reconstruction of the displayed code yields Blackwell equivalence.*

2. **Do not assert that the full admissible adaptive family is uncountably infinite until the family is defined.**
   If policies have continuous-valued action amplitudes/times, an uncountable family is plausible and often natural. But cardinality follows from the declared policy parameterization, not from the phrase "physical family" itself. The decisive criticism needs only:
   `8 sampled policies != exhaustive admissible family`.

3. **The inverted filter selects toward more-informative/maximal CUBs, but "highest damage" does not follow from Blackwell order.**
   Damage/cost is outside pure Blackwell informativeness unless explicitly coupled into the model. A more informative experiment may, but need not, be more damaging.

4. **"100% correct" is replaced by a bounded verdict.**
   The audit is strong for the displayed code and declared toy models. It is not a proof about every continuous/adaptive/richer-observation safe-probe family.

These corrections preserve the main diagnosis:
`GOOD CONCEPTUAL REVIEW + BROKEN COMPUTATIONAL CONCLUSION`.


## Final converged disposition

After the second-pass correction, the audit parties converge on the following bounded statement:

`GOOD CONCEPTUAL REVIEW + BROKEN COMPUTATIONAL CONCLUSION`

### Computational document
- The displayed code does not establish the prose conclusion written beneath it.
- Reconstruction of the displayed code gives Blackwell equivalence of the relevant PN/NP channels under the shown discretization and observation encoding.
- The minimal-CUB filter reverses the informativeness direction and therefore filters toward maximal rather than minimal common upper bounds.
- The eight displayed candidates are not an exhaustive characterization of any broader admissible physical family unless such exhaustiveness is separately defined and proved.
- No claim about damage follows from Blackwell informativeness alone.
- No claim is made here about the cardinality of an unspecified broader policy family.

### Current repository result retained
For the explicitly declared finite deterministic stop-on-first-yield family:

`U_F(P,N) = empty`

because the required perfect distinctions induce an unavoidable precedence conflict in that model.

This result remains intentionally bounded. It is not promoted to continuous, richer-observation, state-mutating, or more general adaptive probe families without an independent definition and proof.

### Epistemic status
This is the accepted audit disposition for the displayed artifact and the currently declared toy family, not a universal theorem about physical safe probing.
