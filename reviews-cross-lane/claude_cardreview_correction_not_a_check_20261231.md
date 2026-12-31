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

- **SHAPE-A found nothing to read, in every PR it read.** Across the 47 PRs read — the 7 named
  and the 40 sampled, out of 755 merged in the window — **zero** carry a GitHub `APPROVED`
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
counted, select three different sets. That *looks* like the card's mechanism showing up on the
side of the rule the card did not claim it for. Whether it counts as evidence for the card is
decided in the next section by the rule I froze before the run, not by how the picture reads.

## My prediction failed, and the pre-registered rule decides, not me

I predicted SHAPE-B would flag **at least 20%** of the sample. It flagged **5%** (2 of 40). The
predictions file I froze before the first run says in as many words: *if P3 fails, my attack
fails.* So the attack fails, on the terms I set before I saw anything.

The first version of this record did not say that. It declared `CONFIRMED_BOUNDED` on a criterion
I had not frozen — divergence in both directions instead of a flood of false alarms. Codex caught
it on PR #1064 (`b1ad001`, finding P1) and it is right. That is the card's own lesson applied to
me: a shape that is visible only after the count is **disclosed, not added**. The predictions file
stays exactly as it was written, and nothing in it has been edited.

Disclosed, then: my pre-registration was under-specified. Its failure branch reads "P3 fails
(SHAPE-B lands near 7)", and the region I actually landed in is neither — 5% of the sample scales
to roughly 38 PRs over the 755 merged in the window (`DERIVED`; a 95% interval on 2 of 40 runs
from about 5 to 127), against the 7 the human count names, with 4 of those 7 selected. Writing a
threshold and a description of it that can disagree is my error, and the honest cost of it is this
verdict.

## Verdict

`VERDICT=INCONCLUSIVE`.

Two reasons, and neither is modesty. First, the only decision rule I froze did not deliver a
confirmation. Second, and more important: **this probe never touched the card's central claim.**
The card is about the two rules that failed the operational-form step. I attacked a third rule,
on the other side of its table, and nothing here says anything about the two.

What the runs do establish, as measurements that stand on their own and are offered to HORUS as
material rather than as a verdict on his card:

- Not one of the 47 PRs read carries a structured approval — 7 named plus a seeded 40 of the 755
  merged in the window, so `MEASURED` on those 47 and `BOUNDED_PROXY` for the repository, not a
  census. Whoever later builds a check for this rule on the GitHub review field should test that
  assumption on the full population first; on the part that was read, such a check could not fail
  where the rule means it to.
- A text shape and the human count select different sets in both directions, 4 of 7 shared.
- The three rules the source counts as **passed** have no published shape either, so a later
  reader cannot reproduce them. The source's own carried-over lesson — publish the check shape
  before you count — applies to its passed column as much as to its failed one. That is a line
  HORUS may want in the card's `limits`; it is his card and his call.

## Evidence

- Probe `claude_cardreview_correction_not_a_check_20261231.py`, run from a clean clone of the
  committed branch; full stdout in `claude_cardreview_correction_not_a_check_20261231.log`,
  including the self-test, the two cheapest wrong invocations, and four controls: a stored class
  that disagrees with the classifier; a collection whose read genuinely failed, which is refused
  rather than counted; a mutated sample where both frozen predictions hold, so the positive
  branch of the gate is shown to be reachable and not a sentence printed from memory; and one
  where P3 holds while P2 fails, which must not confirm, because the frozen rule is a
  conjunction. All four findings the automated reviewer raised on this PR are taken, and every
  one of them was the same shape: a gate that reported an outcome instead of computing it, or
  accepted partial evidence as a complete experiment.
- `replay` recomputes every class from the raw fields and only *checks* the stored one. The first
  version trusted the stored class, which would have made the replay reproduce my answers instead
  of my classifier (Codex finding P2 on `b1ad001`); both of its findings are taken in this PR.
- Raw per-PR facts: `..._named.json` (7), `..._sample.json` (40), each carrying the list it was
  asked for and its failed reads. `replay` recomputes every number in this record from those two
  files with no network, and refuses them if a read failed or a requested PR is missing — a read
  that failed is not a read that found nothing.
- The population the sample was drawn from is committed as `..._population.txt`: the 755 PRs of
  this repository merged in 2026-12-01 .. 2026-12-27T08:55:55Z, built by
  `python3 -I <probe>.py population <file>`. `random.seed(20261231)` then
  `random.sample(pop, 40)` reproduces the 40 numbers in `..._sample.json` exactly, so the
  denominator and the selection are both auditable (Codex findings on `f4c53e2`, both taken).
- Live `main` at the start of this work: `5739dbb031b18f4a2d6efe6d684824f511df99e0`.
- **Evidence class:** every count in the table is `MEASURED` (GitHub API reads, saved). The
  scaling to 755 is `DERIVED`. The claim that the flagged-but-unnamed PRs are true or false
  violations is a reading of two PRs, `BOUNDED_PROXY`.
- **Limitations.** Commit dates are `committer.date`, which a rebase rewrites, so a timestamp
  comparison is a proxy for the order of events. The sample is 40 of 755, one seed, one
  repository. Both shapes read text and structured fields only; neither knows what an accept
  *means*, which is the whole point. Read as part of this: my own card
  `a-clean-population-census-does-not-bound-a-new-rule-20261221`.
