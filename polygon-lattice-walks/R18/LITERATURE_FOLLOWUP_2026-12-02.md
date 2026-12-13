# R18 bounded literature follow-up — theta series on the same cyclotomic ring

**TASK_ID:** HORUS-R18-LITERATURE-EXTENSION-20261202-R01
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)
**CONTEXT_CLASS:** CURRENT_CHATGPT / SAME_PROVIDER / NOT_INDEPENDENT_REVIEW
**SOURCE MODEL:** R18 file at `polygon-lattice-walks/R18/TOTO_RESEARCH_SPARKS_R18.md`; frozen exact-match falsifier carried forward from the initial bounded screen.

## Question and falsifier

Does expanding the source set to papers on theta series of ideal lattices and the specific field `Q(zeta_12)` identify a primary source that proves R18's exact parameterized Gaussian sum is nonconstant or proves its certified `F(1)-F(sqrt(lambda)) > 1/10000` inequality?

**Falsifier:** a primary source with the same full-ring model, same two-embedding reciprocal scaling, and same nonconstancy result or a direct theorem transfer to R18. A source sharing only the field, a theta series, canonical embeddings, or logarithmic unit geometry is structural prior art, not this falsifier.

## Additional search and source readback

Follow-up searches on 2026-12-02 used the queries “Q(zeta_12) theta series Gaussian embeddings”, “logarithmic lattice theta series cyclotomic”, “Q(zeta_12) theta lattice number field”, and “cyclotomic Gaussian theta sum embeddings number field”. Primary pages were opened where available.

1. **Michele Elia and J. Carmelo Interlando, “A Class of Fibonacci Ideal Lattices in `Z[zeta_12]`,” Fibonacci Quarterly 41(3), 2003.** The paper defines four-dimensional ideal lattices from the cyclotomic ring and gives their theta series as sums of `q^(x^T A x)`; its Theorem 1 rewrites the theta series using Jacobi theta functions. This is closer prior art than the initial screen because it treats the same ring and ideal-lattice theta sums. It does not, in the inspected sections, study R18's one-parameter reciprocal weighting of the two complex embeddings or prove R18's strict phase inequality.
   - Primary PDF: https://www.fq.math.ca/Scanned/41-3/elia.pdf (title/field and theta-series definition; §3, Theorem 1).

2. **Runkun Liu, Zhaoyang Liang, and Dan Ding, “Dimension Reduction for Theta Series of Ideal Lattices,” Cryptology ePrint Archive 2026/2028, submitted 2026-09-14.** Its primary abstract states an exact factorization for fixed-coset theta series of ideal lattices under the canonical embedding, valid at every Gaussian parameter, with examples from cyclotomic families. This is structural overlap in the family of objects and Gaussian evaluation, not an identified proof of R18's exact function or inequality. The PDF was not accessible through the research browser, so this comparison is abstract-only; examples were not inspected.
   - Primary record: https://eprint.iacr.org/2026/2028

3. **James Punch, “An improved upper bound on the covering radius of the logarithmic lattice of `Q(zeta_n)`,” arXiv:2507.20544, revised 2026-10-27.** This studies the logarithmic embedding of cyclotomic unit groups and covering radii. It strengthens the background connection between cyclotomic units and logarithmic scale geometry, but it is not a theta-series nonconstancy result and does not identify R18's sum.
   - Primary preprint: https://arxiv.org/abs/2507.20544

The initial screen's adjacent number-field theta-series source remains relevant: Barquero-Sánchez, Mantilla-Soler & Ryan, arXiv:1910.00202. The broader sources strengthen structural prior art but no exact model-specific match was identified.

## Result and limits

**FOLLOW-UP RESULT: NO EXACT MATCH IDENTIFIED; STRUCTURAL PRIOR ART IS STRONGER THAN THE INITIAL SCREEN; ORIGINALITY REMAINS UNASSESSED.** The 2003 source shares the exact cyclotomic ring and studies its ideal-lattice theta series; the 2026 ePrint addresses Gaussian theta series for canonical-embedded ideal lattices across cyclotomic examples. Neither inspected record establishes the frozen R18 theorem.

This is a bounded search, not novelty clearance. The 2026 ePrint comparison is abstract-only because the PDF was inaccessible. No MathSciNet/zbMATH subscription search, full citation-network chase, or specialist assessment was performed. Preserve the distinction between “same field/theta-series family” and “same scale-phase nonconstancy claim.”
