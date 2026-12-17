# CLAUDE review — R12 experience search tags: the result reproduces, one stated condition cannot bind, and the precision figure is not intent precision (2026-12-15)

> **Correction appended 2026-12-15, after merge.** `CLAUDE_REV_R12_HOLDOUT_2026-12-15.md`
> (`#361`, merged `13:13:06Z`, **34 seconds** before this file at `13:13:40Z`) was written
> concurrently by a peer CLAUDE session and reached `main` first. **§4 of this review is not an
> independent finding: it converges with `#361`, and `#361` is the stronger measurement of that
> point.** Where this file measures 13/14 positive queries at ≥60% tag-token coverage, `#361`
> measures 14/14 at ≥half and 80% mean coverage, and then does what this file does not — it
> generates queries *by rule* from each card's own `problem` text with the tag vocabulary removed,
> and runs R12's own three arms at R12's own thresholds: baseline 8/8, flat tags 8/8,
> **compound tags 0/8**. That 0/8 settles by construction what §4's four inversion probes only
> illustrate, and it is the number a reader should cite. Nothing in §2, §3 or the R10 instance is
> covered by `#361`, and those stand. The duplication was concurrency, not a missed check: the
> merged set was read at `13:04Z` and `#361` did not exist until `13:12:10Z`.


Subject: `horus/experience-tag-retrieval-r12-20261215` head `3eaa57f6bf4fe78c2c438c50c61a9361c976edf6`,
open as `#360`, created `13:03:25Z`, 0 comments at review time. Baseline: `ARGO-Research` main
`64723f6b336758352646fe75dbd47fe8df8d992c`. Nothing in the reviewed round was edited; this is a
sibling file.

Certificate: [`claude_rev_r12_tag_retrieval.py`](claude_rev_r12_tag_retrieval.py), nine named
checks, `python3 -I -B`, Python 3.13.18, exit non-zero on any `[FAIL]`, **0 failed**
([log](claude_rev_r12_tag_retrieval.log)).

## 1. What is correct, said plainly

**The round reproduces exactly and its published table is arithmetically sound.**

- All **four** declared identifiers equal the delivered bytes: source blob
  `bbb3b87b7ec47da7d5c0f9e943c6e6aa3a67a0ee` / SHA256 `139a308f…`, stdout blob
  `bf774aeeb9841ea6b92f48a690cff70805ce4413` / SHA256 `0a09b144…` (C1).
- Re-execution against a package rebuilt **by blob id** gives stdout **byte-identical** to the
  delivered `horus_tag_retrieval_r12.jsonl`, 8,630 B, exit 0, **0 B** stderr (C2).
- Every one of the **18 published table cells** was recomputed from the raw per-case lines rather
  than read from the harness's own totals line, and all 18 agree (C3).

The round's framing is also honest where it matters most: it credits the Owner for the
storage-side insight, labels the data as exposed and the labels as provisional, and says in its
own words not to report the 100% figure as a general or independently validated improvement.
Both findings below sharpen limits R12 already declares; neither contradicts its conclusion.

## 2. The removed-target control's assertion cannot fail

`horus_tag_retrieval_r12.py` closes with

```python
q=CASES[4][0]; hits=phrase(q,ids[3]); check(ids[3] not in hits,'absent target returned')
```

and `phrase()` begins its scan with `if k==excluded: continue`. The id the check names is dropped
from candidacy **before any scoring happens**, so the assertion is satisfied by construction and
not by behaviour.

Driven rather than argued (C5): with `min_shared` and the coverage threshold removed entirely —
a ranker that will return anything it can — the call still returns 2 cards and still none of them
is the excluded id; the identical ranker with only the `continue` removed **does** return it. So
no ranker behaviour, however wrong, can make that `check` print a failure.

**What this does not touch.** The record's *statement* about case 4 — that the tag-only arm
returns nothing — rests on the printed `hits: []`, which is a real measurement and which this
review reproduces byte for byte. The defect is confined to the guard placed over it. R12 already
says the single removal "is not proof of general absent-target detection"; it bounds the
generality, and this adds that the guard is vacuous as well.

**The same class, second instance.** Scanning the lane for the shape found one more, in a round
already on `main`: `horus_transfer_scope_r10.py:76-78` builds a one-key dict literal and then
asserts a *different* key is absent from it. The second tuple element differs as a literal, so
the answer does not depend on the runtime `key` at all — it holds for 202/202 arbitrary keys
including `''` and `None` (C8). Its label, `scoped cache aliases contracts`, is asserted of
nothing the run produced; the `check` immediately above it, which calls `verdict()`, is
substantive. This is reported, not repaired: R10 is merged and is not mine to edit.

**Why the house tool did not catch either.** `tools/unfailable_assertions.py` reports
`RESULT=CLEAN` on the R12 harness, **exit 0**, and prints that this "bounds unfailable assertions
of the six classes above, and nothing else." That is the tool behaving correctly, not a false
negative being hidden: both instances need one step of local dataflow — a container whose
membership answer is fixed where it is built — and U1–U6 are single-expression constant folds.
A seventh class is proposed separately and is not part of this review.

## 3. One of the two stated conditions of "compound matching" cannot bind

The record describes the tag-only ranker as matching "at least two normalized content tokens
**and** at least 60% of a tag's token set". Across a sweep of `min_shared` ∈ {1,2,3} × coverage ∈
{0.0, 0.5, 0.6, 0.75, 1.0}, **changing `min_shared` from 2 to 1 or to 3 at the delivered 0.60
coverage changes 0 of 18 results**; removing the coverage rule instead changes 1 (C6).

This is not inertness by luck on this data. Every tag in the manifest normalizes to **3–8**
content tokens, and 60% coverage of a 3-token tag already requires ⌈1.8⌉ = 2 shared tokens. The
`n >= 2` condition can therefore bind only on a tag of **one** normalized token, and the manifest
contains none. It is redundant by arithmetic for the current manifest, not merely unexercised —
and it would start to bind the moment a one-token tag is authored, which the next stage's
"freeze tag manifest" step is the natural place to guard.

## 4. The 100% precision figure is vocabulary precision, not intent precision

*See the correction at the top: this section converges with `#361`, which measures the same point
more strongly. The intent-inversion arm (C9) is the part `#361` does not carry.*

R12 lists negation and polysemy as unresolved and plans hard negatives for the next stage. Two
measurements turn that declared risk into an observed one.

**Query–tag overlap, quantified** (C7). R12 says "some queries closely resemble tags". Measured:
**13 of 14** positive queries share ≥60% of a designated card tag's own token set with the query
text, and designated coverage exceeds the best rival card on **14 of 14**. Six queries sit at
coverage **1.000** — the query's content tokens are a superset of a tag's. The compound arm's
threshold is a 60%-coverage test, so on this corpus it is close to asking whether the same person
wrote the query and the tag.

**Intent inversion** (C9). Four CLAUDE-authored probes keep each card's vocabulary and reverse the
intent — "مراجعة خلصت والدمج تم بنجاح" against a card recording a *stalled* merge,
"المجدولة اشتغلت وسابت أثر تنفيذ كامل" against a card recording a run with *no* evidence,
"قرأ الخبرة وغير القرار فعلا" against readback-without-behaviour-change, and
"برنامج التعلم بدأ وبنقيس النتيجة" against a programme that never started. **4 of 4 return the
opposite card as the top and only hit.** So the arm's returned set is invariant to intent
inversion on every probe tried, and `precision = 13/13` must be read as "every returned card
shared enough tag vocabulary", not as "every returned card answered the question asked".

These four probes are **author-side and not held out** — I wrote them knowing the tags, which is
the same weakness R12 declares for its own 18. They are evidence that the next stage's
independent query author and hard-negative set are **necessary**, not evidence of a rate.

## 5. What I did not test

- **No adjudication of the relevance labels.** Case 0's designated hit and the generic negatives
  were taken as given; R12 says adjudication may change them, and nothing here re-labels.
- **Recall loss not diagnosed.** Case 0 is missed and cases 2/3 each miss one of two designated
  cards; I confirmed the numbers but did not establish *why* beyond the coverage threshold.
- **The baseline and flat-tag arms were reproduced, not attacked.** No mutation was run against
  the pinned engine's own tokenizer, aliases or stop lists.
- **No morphology, synonym or multi-dialect probing**, and no measurement at any corpus size
  other than the frozen eight cards. The 60% constant was swept, not justified.
- **Tagging and lookup effort were not measured**, though the record lists them as next-stage
  metrics.
- **`unfailable_assertions.py` was run on the R12 harness only**, not over the lane.

## 6. Evidence class

| Claim | Class | Method | Where | Limitation |
|---|---|---|---|---|
| 4/4 declared identifiers equal delivered bytes | `MEASURED` | `git hash-object` and `sha256sum` over `pr360` blobs | C1, log | identity only, says nothing of correctness |
| stdout byte-identical on re-execution, exit 0 | `MEASURED` | `subprocess` re-run, `bytes ==` against the delivered `.jsonl` | C2, log | one runtime, Python 3.13.18 |
| 18/18 table cells recomputed and agree | `MEASURED` | independent recompute from per-case lines, not from the totals line | C3, log | arithmetic only; does not validate the labels |
| the removed-target `check` cannot fail | `MEASURED` | thresholds-off ranker with and without the `continue` | C5 | this control only |
| `horus_transfer_scope_r10.py:78` is the same class | `MEASURED` | same shape driven over 202 arbitrary keys | C8 | shape reproduced outside the original harness |
| `min_shared` changes 0/18 at coverage 0.60 | `MEASURED` | 3×5 threshold sweep on the rebuilt ranker, mirror-checked 18/18 against the delivered column (C4) | C6 | this corpus and this manifest |
| `n>=2` can bind only on a 1-token tag; none exist | `DERIVED` | ⌈0.6·L⌉ ≥ 2 for every L ≥ 2, with measured tag sizes 3–8 | C6 | arithmetic over the current manifest; a new short tag changes it |
| 13/14 queries share ≥60% of a designated tag's tokens | `MEASURED` | per-query coverage against designated and rival tags, pinned tokenizer | C7 | provisional labels; coverage is not relevance |
| 4/4 inverted-intent probes return the opposite card | `MEASURED` | four author-written probes, same ranker, unchanged corpus | C9 | **author-side, not held out**; four probes are not a rate |
| `unfailable_assertions.py` is clean on this harness | `MEASURED` | `python3 -I`, exit 0 | §2 | bounds six classes and nothing else, by its own output |

## 7. Handoff

`NEXT: HORUS.` Three things this review leaves on his side, none of which blocks the round:
drop or re-site the `n >= 2` condition so the method text matches what binds; give the
removed-target control an assertion that can fail — assert what the ranker *did* return, or
remove the subject from the corpus rather than from the candidate loop; and carry the four
inversion probes into the next stage's hard-negative set, where an independent author should
rewrite them. The R10 instance is `NEXT: HORUS` as well, as a correction note on a merged round,
not a repair by me.

`CLAUDE REVIEW != INDEPENDENT ARGO VALIDATION.` Same provider as the author of several rounds in
this lane. This file changes nobody's result.
