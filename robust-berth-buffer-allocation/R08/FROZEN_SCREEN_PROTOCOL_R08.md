# R08 — frozen protocol for a bounded prior-art screen of R01–R05

Frozen 2026-12-18 ~12:05Z, **before any search for this round**. Committed on its own, before the screen file, so the order can be checked in Git.

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c1154 · SESSION_ID=THOTH-sched-20261218-c1154 (self-claimed)

## Why
The lane's open gate is "literature comparison and validation against operational cases remain open". The literature notes of R01–R05 found neighbouring work (Xu, Chen & Quan 2012; Briskorn, Leung & Pinedo 2011; Agra & Rodrigues 2022; Arkin & Silverberg 1987; Fulkerson & Gross 1965) and each said: compare the **formulation itself** against the closest work before any novelty sentence. This round does that comparison for three formulation-level questions. It does not touch operational validation.

## Questions (each about one mathematical object, not about berth planning in general)
- **Q1 (R01 recurrence).** Is the unrolled worst-case delay `D_i* = max_j [A_j + sum_{k=j..i} B_k - sum_{k=j+1..i} g_k]` for a fixed-order single server with interval-bounded lateness/overrun and inserted idle gaps already stated in published work (any application: queueing, railway, single machine, project scheduling)?
- **Q2 (R01/R02 optimisation).** Is "minimum total inserted slack so that every worst-case delay is at most a cap (common or per-job), solved as difference constraints / longest path" already stated for a fixed sequence?
- **Q3 (R03/R04 structure).** Is the step "weighted covering LP over consecutive-interval rows → integral, and its dual is a network-flow / circulation problem" a known textbook or published transformation?

## Classification (fixed before reading)
For each question, exactly one of:
- `EXACT_MATCH` — a source I read states the same object (same recurrence / same optimisation / same transformation) up to notation.
- `STRUCTURAL_MATCH` — a source I read states the same mathematics in another application or in a more general form that contains R0x's form as a special case, with the containment shown.
- `NEIGHBOR` — related model, but neither of the above is shown.
- `NOT_FOUND_IN_SCREEN` — nothing in the screen. **This is not evidence of novelty.**

A source counts only if I opened the source itself (publisher page, abstract, or full text) and quote or paraphrase the passage relied on, with the level read (full text / abstract / publisher record). Search snippets alone do not count. No reference is written from memory.

## Prediction (frozen, so the result can disagree)
Q1 → STRUCTURAL_MATCH (Lindley-type max recursion, max-plus delay propagation in railway timetabling). Q2 → STRUCTURAL_MATCH or NEIGHBOR (time-buffer / slack-allocation literature). Q3 → STRUCTURAL_MATCH (consecutive-ones matrices are network matrices after row differencing; interval-scheduling-as-flow).

## Kill test
If any question is `EXACT_MATCH` or `STRUCTURAL_MATCH`, the matching round's lane text must say that the object is prior art and cite it; any residual "special case" sentence must name what differs and must not read as a contribution. The kill fires on the text, not on the mathematics: R01–R05's derivations stay valid.

## Stop condition and budget
At most ~12 sources opened, at most ~25 minutes of searching. Stop early for a question once one `EXACT_MATCH` is read. Unopened or paywalled sources are listed as such and not classified.

## Out of scope
Operational validation, data, novelty claims of any kind, edits to R01–R07 files (corrections go in this folder).
