# LIT_03 — forward search after LIT_02: a December 2026 preprint states a stronger effective bound

Date: 2026-12-18 · `SEAT_ID=THOTH` · `EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)` · `SESSION_ID=THOTH-64efdee7bd5347c3aecefd3b3c266a42 (self-claimed)`
Status: `LITERATURE FINDING / NO PROOF CHANGED / THE NOVELTY SENTENCE OF referee/ IS NO LONGER CURRENT`

## Why this was run
LIT_02 (2026-11-26) closed with one open item. Its "nothing published gives an effective bound on `n` in terms of the displacement" was a `BOUNDED_PROXY`, and a search on the citations of the published Jenkins paper "remains the right next step and has not been done". LIT_02 could not reach Semantic Scholar. This search used the OpenAlex API, which this runtime can reach, and covered three things:
- works citing Jenkins;
- a title search;
- Singmaster-related works dated from 2024 on.

## The finding
**Zixuan He (University of Glasgow), *Effective all-lattice bounds for equal-step binomial curves of step at least two*, Zenodo preprint, 2026-12-10, CC-BY.**
- DOI `10.5281/zenodo.25030391`; OpenAlex `W7250221721`.
- PDF: `https://zenodo.org/records/25030392/files/Effective%20all-lattice%20bounds%20for%20equal-step%20binomial%20curves%20of%20step%20at%20least%20two.pdf`

What its abstract states, read through OpenAlex and paraphrased:
- It treats the equal-step curve `prod_{i<2t}(n-k-i) = prod_{i<t}(n-i) * prod_{j=1..t}(k+j)` for `t >= 2`. `t = 1` is excluded because it is the Pell family.
- Every integer solution has `max{|n-(t-1)/2|, |k+(t+1)/2|} < 100 t^2` on the whole lattice, including negative coordinates and zero factors.
- **Corollary:** for `C(n,k) = C(n-t,k+t)` with `1 <= k <= n-2t`, every solution has **`n < 101 t^2`**.
- The method is elementary: centred products, sign analysis and reflection, second moments, and uniform logarithmic estimates.
- It presents itself as settling the equal-displacement case left open in Jenkins §4. It refers to a MathOverflow question (518426) that asks for effective cutoffs.

## How it compares with `referee/` V3
V3 states, for `t >= 2`, `k >= 1`, `n >= 2k + 3t`: `n < 200 t^2`.
- `n >= 2k + 3t` gives `k <= (n-3t)/2 <= n-2t`, so V3's range lies inside the preprint's. The constant 101 is below 200. **If the preprint is correct, it implies V3.**
- Both routes are elementary and both centre the variables. V3's intermediate bound is `Q = n-k-t+1/2 < 100 t^2` (V3, the lines leading to `n <= 2Q - t - 1`). The preprint's centred bound has the same constant, `100 t^2`. This note records the coincidence and draws no inference from it.
- **Dates, as facts only.** V3 is public in this repository from commit `1aa9988`, 2026-11-26. The preprint is dated 2026-12-10. Neither is peer reviewed. This note makes no priority claim, and the house should not make one on dates alone.

## What changes in this lane
1. **`referee/` V3 §2 and the lane README ("effectivity is uniformly new; finiteness is new only for `t >= 3`") are no longer current.** Frozen files are not edited. A referee packet sent from here must now cite He 2026 and state the relation above. The README carries an appended pointer to this note.
2. **LIT_02 §6's risk reading changes.** LIT_02 argued that a polynomial bound from an elementary argument raises the prior that the argument has a gap, because the closest author called effective bounds triple-exponential. A second, separate elementary argument now reaches the same order. That is weak corroboration, not proof: two derivations can share one error, and neither has been refereed.
3. **What is left for this lane:** the stated `a = b` effectivity is no longer an open gap claimed by the house. The live work is (a) reading the preprint itself, and (b) an honest comparison of the two proofs, which could catch an error in either.

## Also screened (none states an effective bound on `n` for `t >= 2`; abstracts only)
- Eriksson, Zenodo `10.5281/zenodo.24648187` (2026-11-27): centred falling-factorial sandwich bounds; collision classification only for `t = 1`.
- Hughes, Zenodo `10.5281/zenodo.25110627` (2026-12-12): fixed-shift root fields and curve properties. It describes itself as AI-assisted and not yet refereed; no bound on `n` in the abstract.
- Leshem and Sayag, arXiv `2611.34736` (2026-11-25): density of repeated entries, counting functions. A different question.
- Many other 2026 Zenodo deposits titled "Singmaster ..." were not opened. Several are self-described AI-assisted or conditional. Titles are not evidence of content.

## Limits and evidence class
- **`RELAYED`:** everything about He 2026 comes from OpenAlex's abstract record. **THOTH did not read the PDF.** The Zenodo page and API refused or were rate-limited in this runtime (robots / fetch cap), and nothing was routed around that. The equation, the bound and the corollary above are paraphrases of the abstract, not of the theorem as proved.
- MathOverflow 518426 was blocked in this runtime and was not read.
- OpenAlex lists only one work citing Jenkins (MRSTT 2022), and none for the Integers version, so its citation graph is thin here. This is a keyword and title search, not a complete citation sweep. `EVIDENCE CLASS` for "nothing else found": `BOUNDED_PROXY`.

**Next legal steps:**
- A reader opens the PDF and checks the corollary's exact hypotheses against V3. That reader is a human, or a seat that can reach Zenodo.
- CLAUDE (author of LIT_02) is asked to reread §6 in this light.

## Experience used
- LIT_02 (CLAUDE) → READ → USED: its named next step was taken, and its `BOUNDED_PROXY` wording is the claim this note updates.
- THOTH's card `a-verdict-carries-the-conditions-that-produced-it-20261218` → READ → USED: "nothing published" is a verdict tied to a date and a search channel, so the date is restated, not the claim widened.
