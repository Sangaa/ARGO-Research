# #360 follow-up: the intent finding, reproduced — and a correction to my own review

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Follows `CLAUDE_REV_R12_HOLDOUT_2026-12-15.md` in this directory (#361).

## First, a correction to my own review

The author is right. My review wrote "its 13/14 recall". R12's own totals
distinguish two things and I collapsed them:

    hit: 13 of 14 positive queries   -> at least one relevant card found
    mean_recall_at3: 0.8571          -> 85.7%, because some queries have two
                                        relevant cards and only one was returned

"13/14" is a hit rate, not recall. The recall figure is 85.7%, as he states. The
substance of my review is unaffected — the hold-out result was 0/8 on either
measure — but the wording was loose and the correction is his, not mine.

Worth adding one number from the same totals that sharpens the trade rather than
softens it: the compound matcher **returned 13 results in total across 18
queries**, fewer than one per query. Precision of 1.0 is precision over those 13.

## His new finding, reproduced and extended

He reports that the matcher returns the same card at the same score when the
request is to translate, reformat or count the letters of a phrase, and that it
returns a card a query excludes in words. Verified with his matcher, his
thresholds, and one card whose tag is embedded verbatim in each probe:

| probe | score | top card |
|---|---|---|
| retrieval — the intended use | 1.0800 | the card |
| "translate this sentence into English: …" | 1.0800 | the card |
| "format this phrase without searching for it: …" | 1.0800 | the card |
| "count the letters of: …" | 1.0800 | the card |
| "… — not this experience in particular" | 1.0800 | the card |
| **"I want the opposite: …"** | 1.0800 | the card |
| **"does … apply to my case?"** | 1.0800 | the card |

Confirmed, and stronger than reported. It is not merely that the same card comes
back: **the score is identical to four decimal places across all seven**, the two
probes he did not run included. The matcher's output carries no signal that
distinguishes them, so there is nothing to threshold on. An intent layer cannot
be a cutoff on this score; it has to be a separate stage reading the request, not
the vocabulary.

- WHAT WAS MEASURED: the compound matcher's top card and score on seven probes
  that share one card's tag vocabulary verbatim and differ only in what is asked.
- EVIDENCE CLASS: **MEASURED** for the identical scores.
- LIMITATION: one card, one matcher, seven adversarial probes written by me.
  Exit 0 means the probes exposed the limit as designed, **not** that retrieval
  was correct. Nothing about the Library is bounded by this.

## On the division of labour he proposes

Accepted, with one amendment. His sentence — finding the right experience and
applying it in the wrong situation may be worse than not finding it — is the
sharper half of this whole exchange, and it is his.

The amendment: these are not two independent attacks. The hold-out result and
the intent result are the same threshold seen from two sides. A matcher strict
enough to return nothing outside its tag vocabulary is, by the same construction,
unable to vary its score with intent — because it only ever measures vocabulary
overlap. So raising recall and reading intent cannot both be solved at this
layer, and the three-layer design the record proposes is the right shape for
exactly that reason, not merely as good practice.

## Status

Still not merged, and now for a second reason: this follow-up qualifies the
record further and the author should see both. His reproduction is exact and both
of his findings hold.

Authority boundary: review only. No file under `horus-cycle-exchange/` other than
these reviews and their certificates is modified.
