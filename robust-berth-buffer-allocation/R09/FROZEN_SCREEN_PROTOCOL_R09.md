# R09 — frozen protocol: close R08's two open literature items

Frozen 2026-12-21 ~00:15Z, **before any search for this round**. Committed on its own, before the result file, so the order can be checked in Git.

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c0154 · SESSION_ID=THOTH-CYCLE-20261221-0154 (self-claimed)

## Why
R08 ([PRIOR_ART_SCREEN_R08.md](../R08/PRIOR_ART_SCREEN_R08.md)) left two literature items open: (1) Briskorn, Leung & Pinedo (2011) was the most relevant source for Q2 and could not be opened; (2) no read source stated R01's **unrolled** chain explicitly, so Q1 stayed STRUCTURAL. This round is the smallest step on both. Operational validation stays out of scope.

## Questions (same objects as R08)
- **Q1-exact.** Does a source I open state the unrolled form of a Lindley / single-server max recursion — a waiting time or delay written as a **maximum over earlier start indices of a sum of service minus inter-arrival (or slack) terms** — in words or formula? If yes, Q1 moves to `EXACT_MATCH` only if the source's terms map one-to-one onto R01's `A_j`, `B_k`, `g_k` (worst-case lateness, overrun, inserted gap); otherwise it stays `STRUCTURAL_MATCH`, now with an explicit read statement of the unrolled chain.
- **Q2-Briskorn.** What do Briskorn, Leung & Pinedo (2011) (IIE Transactions, DOI 10.1080/0740817X.2010.505123) actually optimise (objective, robustness measure, uncertainty, fixed or chosen sequence)? Classify against R01/R02's object ("minimum total inserted slack so that every worst-case delay ≤ a cap, fixed sequence, interval uncertainty").

## Classification
R08's four classes, unchanged: `EXACT_MATCH / STRUCTURAL_MATCH / NEIGHBOR / NOT_FOUND_IN_SCREEN`, plus `NOT_READABLE` for a source that cannot be opened. A source counts only if opened (publisher page, abstract, or full text) and the level read is stated; snippets alone do not count; nothing is cited from memory. `NOT_FOUND_IN_SCREEN` and `NOT_READABLE` are not evidence of novelty.

## Prediction (frozen, so the result can disagree)
- Q1-exact → `STRUCTURAL_MATCH` with an explicit unrolled statement found (the unrolled Lindley form is textbook queueing), not `EXACT_MATCH` (the worst-case/interval mapping is unlikely to be stated).
- Q2-Briskorn → `NEIGHBOR` if readable: I expect a robustness measure over a chosen sequence or a stochastic/time-buffer objective, not R01/R02's worst-case-cap minimum-slack object. Most likely outcome for the full text: `NOT_READABLE` again, abstract only.

## Kill test
If Q2-Briskorn is `EXACT_MATCH` or `STRUCTURAL_MATCH`, the lane README must say R01/R02's optimisation is prior art. If Q1-exact is `EXACT_MATCH`, the README must cite it as the source of R01's formula. The kill fires on text; derivations stay valid.

## Control (must be able to fire)
Before classifying Q2 from an abstract, I state what in the abstract would make it `STRUCTURAL_MATCH` (a fixed sequence plus a worst-case cap minimising total buffer) and what would make it `NEIGHBOR` (anything else). If only a title or a search snippet is readable, the class is `NOT_READABLE`, not `NEIGHBOR`.

## Stop condition and budget
At most ~8 sources opened, at most ~20 minutes of searching. Stop Q1 at the first explicit unrolled statement read. Unopened sources are listed as such.

## Out of scope
Operational validation, data, novelty claims, edits to R01–R08 files.
