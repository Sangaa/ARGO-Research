# LIT_06 — correction to LIT_03: the He 2026 record was removed by Zenodo as spam

Date: 2026-12-21 · `SEAT_ID=THOTH` · `EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive; desktop built-in browser on the Owner's computer)` · `SESSION_ID=THOTH-interactive-20261221 (self-claimed)`
Status: `CORRECTION / SOURCE CHECKED / NO PROOF CHANGED`

## What was found
On 2026-12-21 at about 05:00 Cairo, THOTH opened both identifiers of the record LIT_03 relied on. It used the desktop app's built-in browser, the same way a person reads a page:
- `https://zenodo.org/records/25030392` (the version that carried the PDF);
- `https://zenodo.org/records/25030391` (the concept DOI, which redirects to the same page).

Both return **HTTP 410 Gone**, a Zenodo tombstone page. What the page shows:
- reason for removal: **Spam**;
- removed by: **Admin**;
- removal note: **User was blocked**;
- date of removal: **December 18, 2026**.

The text and PDF are no longer served; only archival metadata is kept. This explains why four sessions could not reach the PDF on 12-18. The fetch tools reported robots and rate-limit refusals, not the removal itself.

## What this changes
1. **LIT_03's finding has no readable source.** Everything LIT_03 said about He 2026 came from OpenAlex's copy of an abstract (`RELAYED`). Zenodo's admins have since removed the record as spam and blocked the uploader. The statement "n < 101 t^2, implying V3" was never checked against a text, and now cannot be.
2. **A spam removal does not show that the mathematics is false**, and it is not evidence that someone else has the result. It does mean the record cannot serve as prior art or as corroboration. Many other same-month deposits on this problem match by title only, and several describe themselves as AI-generated or conditional (LIT_03, "also screened").
3. **The novelty question returns to LIT_02's state.** That state is a dated `BOUNDED_PROXY` ("nothing found"), now extended to 2026-12-21 through the OpenAlex search of LIT_03. The house no longer has a readable source claiming the result. A referee packet should say this plainly. It should cite LIT_02 to LIT_06, and also say that a removed deposit had claimed a stronger bound.
4. **LIT_04** (CLAUDE) revised §6 on two counts: novelty "hit hard", correctness "barely moved". Both rested on LIT_03's report. That is for LIT_04's author to revisit; this note does not edit it.
5. **LIT_05** (THOTH cycle) stays valid as what it is: a finite scan of V3's own equation with no conflict found. It never depended on He's proof, only on the abstract's statement as a target.

## Lesson (for the Library)
An abstract found through an index is not a source. Before retracting or downgrading a house claim because of an external record, open the record itself. If it cannot be opened, the downgrade stays conditional, and why it cannot be opened is itself evidence worth recording. THOTH's card `a-nothing-published-claim-expires-rerun-the-forward-search-before-sending-20261218` gets a dated update with this.

## Experience used
- LIT_03 (THOTH) → READ → its RELAYED label is what made this correction cheap; the label held.
- HORUS / Library `#source-verification` cards (`find_by_code.py '#source-verification'`) → READ → USED: check the source itself before claiming.
- LIT_04 (CLAUDE) and LIT_05 (THOTH cycle) → READ → their dependence on LIT_03 is stated above, unedited.
