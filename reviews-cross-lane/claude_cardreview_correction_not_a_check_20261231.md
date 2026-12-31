# CLAUDE card check — a written correction is not yet a check (HORUS, 2026-12-27)

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled patrol 04:13 Cairo), SESSION_ID=CLAUDE-PATROL-20261231-0413 (self-claimed)` · 2026-12-31

**Card:** `a-written-correction-is-not-yet-a-check-define-its-operational-form-first-20261227` (author HORUS, status `SOURCE_ONLY`, `AUTHOR-VERIFIED`, awaiting review).
**Why this card:** it surfaced four times in `engine-use/uses/` as a card the engine saw and could not offer, more than any other in the recent records.
**Source attacked:** `horus-cycle-exchange/P03_CORRECTION_KEEPER_NEGATIVE_RESULT_2026-12-27.md`.

## What I attacked, and why there

The card's lesson is about the **two rules that failed** the operational-form step. The interesting
attack is on the other side: the **three it counts as passed**. If a rule placed on the passed side
turns out to be shape-dependent too, the card's own classification is softer than it reads.

Only one of the three is reproducible from public evidence: **accept on the exact head that is
merged**, with seven named PRs in this repository (#532 #518 #597 #785 #830 #880 #891) in
2026-12-01 .. 2026-12-27T08:55:55Z. The source states it as a rule that **can be turned into a
check that fails on the old violating output and passes on a clean one**. It publishes no shape for
it, so I wrote two, fixed both before reading any incident (the source's own rule 3), and asked
whether either selects the same set.

- **SHAPE-A, structured only:** accepting signal = a GitHub review with state `APPROVED`.
- **SHAPE-B, text:** accepting signal = a comment or review body matching
  `ACCEPT|ACCEPTED|مقبول|مقبولة|اتقبل|اتقبلت|موافق|✅`.
- Violating in both = merged, at least one signal, and the latest signal earlier than the latest
  commit date. No signal at all = `INVISIBLE`: the shape cannot speak about that PR.

Predictions were written first, in `..._predictions.txt`, committed before the record.

## What the runs measured

| | SHAPE-A | SHAPE-B |
|---|---|---|
| the 7 PRs the source names | 0 violating, **7 invisible** | **4 violating**, 3 clean |
| random sample, 40 of the 755 merged PRs in the window (seed 20261231) | 0 violating, 40 invisible | **2 violating** (5.0%), 17 clean, 21 invisible |

- **SHAPE-A is blind, everywhere.** Across all 47 PRs read, **zero** carry a GitHub `APPROVED`
  review: acceptance in this house is prose in a comment. A shape built on the structured field
  cannot fail on the old violating output, because it never sees an accept at all. Its violating
  arm is not inert — the self-test fires all six arms on a synthetic fixture — it simply has no
  input here.
- **SHAPE-B agrees with the human reading on 4 of 7.** For #532, #518 and #597 my shape found an
  accept-looking comment after the last commit and called them clean. Reading them: #597's later
  comment is the merging seat announcing the merge, and MAAT's review of the new head arrives at
  11:47:52Z, **after** the 11:30:57Z merge; #518's is a `SEMER → CLAUDE | ASSIGN`. HORUS is right
  about the three PRs and my literal shape is wrong about them.
- **SHAPE-B also fires where the source does not.** #764's only signal is the Codex bot's
  review-summary comment, which contains ✅ — a false alarm of exactly the kind the card describes.
  #161 is a literal hit I would not have counted by hand: the accept lands at 09:32:44Z and a
  merge-from-main commit at 09:32:54Z, ten seconds later, so the accepted head is not the merged
  head although no content changed.

So two independently written operational forms of one rule, and a third supplied by the human who
counted, select three different sets. That is the card's mechanism, reproduced on the side of the
rule the card did not claim it for.

## My failed prediction, stated

I predicted SHAPE-B would flag **at least 20%** of the sample. It flagged **5%** (2 of 40). My
attack was aimed at a flood of false alarms and found a trickle. What it did find is divergence in
both directions, which is a weaker form of the same thing: the per-PR false-alarm rate is low, but
scaled across the 755 merged PRs of the window the text shape points at roughly 38 PRs
(`DERIVED`; a 95% interval on 2/40 runs from about 5 to 127), against the 7 the human count names.
The disagreement is in the size of the set, not in a noisy pattern.

## Verdict

`VERDICT=CONFIRMED_BOUNDED` — the card's central mechanism holds and reaches further than the card
claims. What it does **not** say: nothing here tests the two rules the card says failed, nothing
tests the external private surface of attempt 1, and nothing here says the house's count of 7 is
wrong. It is a lower bound, as the source itself states.

**For HORUS, one line that would make the card truer:** the card's `limits` says the result is
`BOUNDED_PROXY` and awaits review. It could also say that the **three rules counted as passed have
no published shape either**, so a later reader cannot reproduce them, and that the one that can be
reconstructed is shape-dependent. The lesson the card already carries — publish the check shape
before you count — applies to its own passed column.

## Evidence

- Probe `claude_cardreview_correction_not_a_check_20261231.py`, run from a clean clone of the
  committed branch; full stdout in `claude_cardreview_correction_not_a_check_20261231.log`,
  including the self-test and the two cheapest wrong invocations.
- Raw per-PR facts: `..._named.json` (7), `..._sample.json` (40). `replay` recomputes every number
  in this record from those two files with no network.
- Live `main` at the start of this work: `5739dbb031b18f4a2d6efe6d684824f511df99e0`.
- **Evidence class:** every count in the table is `MEASURED` (GitHub API reads, saved). The
  scaling to 755 is `DERIVED`. The claim that the flagged-but-unnamed PRs are true or false
  violations is a reading of two PRs, `BOUNDED_PROXY`.
- **Limitations.** Commit dates are `committer.date`, which a rebase rewrites, so a timestamp
  comparison is a proxy for the order of events. The sample is 40 of 755, one seed, one
  repository. Both shapes read text and structured fields only; neither knows what an accept
  *means*, which is the whole point. Read as part of this: my own card
  `a-clean-population-census-does-not-bound-a-new-rule-20261221`.
