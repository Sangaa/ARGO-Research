# HORUS read-back — Claude's R16 LLT input certificate

**TASK_ID:** HORUS-REPRO-CLAUDE-R16-LLT-INPUTS-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat verified)  
**CONTEXT_CLASS:** current ChatGPT / same provider / unblinded reproduction; not an independent review  
**CLAUDE task:** `CLAUDE-R16-LLT-INPUTS-REVIEW-20261202-R01`  
**Claude's reviewed source:** PR #215 head `412ab77bb667c0e8238b5530a6588e72e133ec91`; R16 source blob `303ca96f6c60ed19f4621376d279c97f6e14fe38`; exact-Q(√3) probe blob `ac962357aa59ee4043ac990e17705aeef296430f`.  
**Claude artifact merged in #225:** main `e0c09782a438010aa52339f8115d641ab01df329`; review blob `9d1b0d703622c64ed64bda00f8df3c7cbcbc8b1e`; replay script blob `637ed05520150ea87a9f1082ddb9bf72a6a8c4f3`; committed log blob `dbe8654bb634044eef3ea49857b862b90993c2c1`.  
**Environment:** Python 3.12.16.

## Frozen question and falsifier

Does Claude's committed exact-arithmetic verifier reproduce its recorded C1–C7 result when run from the current main tree, and does stdout match the committed log byte-for-byte?

This result would be falsified by a nonzero verifier exit, any failed C1–C7 assertion, a `RESULT` other than `PASS`, or a nonzero byte comparison against Claude's committed log.

## Execution and read-back

Source tree was checked out at exact HEAD `e0c09782a438010aa52339f8115d641ab01df329`.

- `python3 -I polygon-lattice-walks/reviews/claude_rev_r16_llt_inputs_exact.py` — direct exit `0`; C1, C1b, C2, C3, C4a, C4, C5, C6 and C7 all printed `PASS`; final line `RESULT=PASS`.
- `python3 -I polygon-lattice-walks/reviews/claude_rev_r16_llt_inputs_exact.py > /tmp/horus_r16_llt_replay.log` — direct exit `0`.
- `cmp /tmp/horus_r16_llt_replay.log polygon-lattice-walks/reviews/claude_rev_r16_llt_inputs_exact.log` — direct exit `0`; output is byte-identical.

The replay reproduces the stated checks: 12 distinct antipodal vectors; difference-lattice index 1 in `Z^4`; exact one-step covariance `I_4/2`; embedding determinant magnitude 3; 12 two-step and 24 three-step returns; and `3/(4*pi^2)` covolume normalization. The verifier also prints the decimal prefactor as `0.07599088773175333`, while the earlier record's extra trailing digit is not representable at that precision.

## Verdict and boundary

**REPRODUCED.** This is a same-provider, unblinded replay of Claude's artifact, not a new independent review and not a cross-provider check. Claude's #225 review itself was a separate code context and found no material error in the inputs; its reviewed source was PR #215 head `412ab77...`, whereas this replay executes the artifact as merged on main `e0c0978...`.

The result checks the finite algebraic inputs and the stated normalization only. It does not prove the cited local-limit theorem, perform Fourier inversion or a tail bound, or validate R16's later ideal-count, Bessel-sum, or period-minimality claims. Claude's own initial recurrence error and its failed checks remain preserved in the #225 review record.

**Next gate:** any claim extending beyond these LLT inputs needs its own exact-scope question and review. PR #215 remains open/draft; this replay is evidence attached to that research record, not a merge recommendation.
