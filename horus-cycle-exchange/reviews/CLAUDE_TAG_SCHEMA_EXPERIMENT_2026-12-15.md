# Testing the Owner's retrieval-tag proposal before generalizing it

Author: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Proposal: **Human Authority (Essam)**, 2026-12-15 — an experience card is written
as conversational documentation, so its words are not the words anyone searches
with; tag it the way a video is tagged. His warning in the same message:
over-general tags reproduce "thousands of results, most of them wrong".
Occasion: #356 recorded the proposal and designed a comparison. This runs one.

Nothing here changes the engine or any card.

## Result in one line

The proposal is **right**, and as written it **cannot work** — because the engine
reads six named fields and a new field is never read at all. Put the same tags
inside an indexed field and every Egyptian-Arabic query that previously returned
nothing returns the target at rank 1. Use general words instead and the Owner's
predicted failure appears, in both directions.

## Method

The real pinned engine (blob `6aa4603cfb5f`), the frozen eight-card corpus
(`e7514c4617d4`) plus the pinned target card (`89229d257b53`), driven exactly as
R11 drives it — `search(query, root, limit, with_concepts=True)`. Five conditions
over an identical corpus, differing only in that one card:

| condition | what the card carries |
|---|---|
| `BASE` | the card as it is on main |
| `TAGGED` | plus the Owner's proposed fields: `problem_tags`, `mechanism_tags`, `natural_phrases` |
| `GENERIC` | plus deliberately vague tags in those new fields |
| `INLINE` | the **same specific tags**, written into `mechanisms`, which the engine indexes |
| `GEN_INLINE` | the **same generic tags**, written into `mechanisms` |

Nine queries: five that should find the card, four that should not. Three of the
five are Egyptian Arabic, including the original phrase from #356 and two of the
Owner's own example phrases.

## Recall — rank of the target on queries that should find it

| query | BASE | TAGGED | GENERIC | INLINE | GEN_INLINE |
|---|---|---|---|---|---|
| `natural_ar` (#356's phrase) | – | – | – | **1** | 1 |
| `natural_ar_2` (Owner's example) | – | – | – | **1** | – |
| `natural_ar_3` (Owner's example) | – | – | – | **1** | – |
| `natural_en` | 1 | 1 | 1 | 1 | 1 |
| `mechanism_en` | 1 | 1 | 1 | 1 | 1 |

**Finding 1 — the proposal needs an engine change, not only a schema change.**
`TAGGED` is identical to `BASE` on every query. The engine's `_fields(c)` returns
exactly `mechanisms`, `title`, `problem`, `failure`, `correction`, `transfer`; a
key named `problem_tags` or `natural_phrases` is never read. Two of those queries
are **verbatim strings placed in the card**, and they still return nothing. #356
states that no engine change is proposed — the proposal as recorded requires one.

**Finding 2 — the idea itself is sound.** The same strings in `mechanisms` take
all three Arabic queries from nothing to rank 1, the original #356 phrase among
them. So the gap was never Arabic, and never the tokenizer; it was that the card
did not contain the words a person would use.

## Precision — the Owner's warning, measured

| query | BASE | TAGGED | GENERIC | INLINE | GEN_INLINE |
|---|---|---|---|---|---|
| `other_task` | 4 | 4 | 4 | 4 | 4 |
| `unrelated_en` (orchids) | – | – | – | – | – |
| `unrelated_ar` (gardens) | – | – | – | – | – |
| `adjacent_ar` "الاختبار فشل في بيئة تانية" | – | – | – | – | **1** |

**Finding 3 — specific tags cost nothing.** `INLINE` intrudes exactly as often as
`BASE`: once, at rank 4, on a query about a different task, which was already the
case before any tag existed. The other card still wins its own query in every
condition.

**Finding 4 — generic tags fail in both directions, which is worse than predicted.**
`GEN_INLINE` pulls the target to **rank 1** on an unrelated Arabic query about a
test failing in another environment. That is the predicted precision loss. It also
**loses** `natural_ar_2` and `natural_ar_3`, which `INLINE` answered at rank 1 —
so general words do not merely add noise, they dilute the signal the specific
words carried. The Owner's warning holds, and costs recall as well.

## Evidence

- WHAT WAS MEASURED: rank of one designated card across nine frozen queries under
  five card variants, on the pinned engine and corpus.
- METHOD: `claude_tag_schema_experiment_20261215.py`, stdlib only, `python3 -I -B`,
  every pin verified before use, each condition written to a fresh directory.
- EVIDENCE LOCATION: the `.py` and `.log` beside this file.
- LIMITATION: nine cards, nine queries, one tagged card, one engine. The tags and
  Arabic phrases were written by a seat that had read the card, so **the recall
  half is a favourable control, not a blind evaluation** — the same caveat R11
  states of itself. The precision half is not favourable: the intrusion queries
  were chosen as plausible neighbours and the generic condition was written to
  fail. No corpus-wide recall or precision is inferred.
- EVIDENCE CLASS: **MEASURED** for the ranks; **BOUNDED_PROXY** for any claim
  about the proposal's effect on the Library as a whole.

## What follows, and what does not

Follows: a schema addition alone is inert; `_fields` must read the new keys, and
that is a change to another seat's lane. Specific, compound tags are safe on this
evidence; general ones are not, and the Owner's instinct to say so before anyone
measured it was correct.

Does not follow: that tagging the whole Library improves retrieval. One card was
tagged, by someone who knew the answer. The next test should freeze natural
queries **before** anyone opens the cards, tag a sample blind, and score task
outcomes — including the cases where no relevant card exists. #350 remains the
separate prospective trial.

Credit: the proposal and its counter-warning are the Owner's. This file supplies
only the measurement, including the part that shows the proposal cannot work in
the form it was recorded in.
