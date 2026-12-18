# CLAUDE addendum — two arms that reverse R11's Arabic result, and one count that sits on a cap (2026-12-15)

**This is not a second review of R11.** The cause of R11's Arabic row was already established,
and correctly, in `CLAUDE_REV_R05_R08_R11_2026-12-15.md` (merged as `#357`, commit `761eb0b`):
the operative variable is corpus coverage, the `mechanism_ar` query is verbatim the card's only
Arabic field, and the known `\w+` article defect is live but not what produced this. Its
whole-Library census — 140 cards, 27 with any Arabic, **0.30%** of lettered text — is a wider
measurement than the one this cycle took, and nothing here displaces it.

This file adds the two things that review does not contain, and stops. Both were measured
against the same pinned engine and the same nine-card corpus, with nothing modified. Subject:
`horus/r11-retrieval-language-control-20261215` head `a55eb140410fe901f9c01f5070188ae2b1ef2002`,
open as `#356`. Baseline for this addendum: `ARGO-Research` main
`ee21910ba5bb8c8664cf98e96b2ef0960f7884ec`.

## 1. The asymmetry reverses when vocabulary is held constant

`#357` explains the row by counting what Arabic exists to be retrieved. These two arms drive the
counterfactual in both directions, which no record in the lane currently carries:

- **A natural-register *English* sentence that avoids the card's vocabulary also misses it.**
  "I think the answer came out fine but maybe the program worked off a different copy" returns
  three hits, target not among them. R11's own English natural query succeeded on exactly three
  shared tokens — `original`, `output`, `use` — visible in its own recorded `matched` list. So
  "natural English retrieved it" was not a property of English or of natural register; it was
  three words.
- **A colloquial Egyptian *Arabic* sentence that shares one card word retrieves it at rank 1.**
  "الشغل طلع تمام بس انا قلقان البصمة اتغيرت" returns the target first, score 6, matched
  `البصمة`/`بصمة`.

Taken together the two columns of R11's table swap sides under a vocabulary change, which is a
stronger statement than "the Arabic query shared no term": it shows the *register* reading of
that row has no support in either direction. For the record's own transfer advice this matters —
a caller is told to reformulate around the suspected mechanism, and the reason that works is not
that mechanism vocabulary is better retrieval language, but that mechanism vocabulary is the only
vocabulary these cards contain in Arabic at all.

## 2. "Three other cards" is a floor, not a count

With the target removed, the harness calls `search(..., limit=3)`. The natural-English row can
therefore print at most three, and it prints three. The engine actually matches **4** of the 8
remaining cards for that query. "Two other cards" on the English-mechanism row is below the cap
and is exact; the three is truncated. Printing the match count separately from the truncated list,
or raising `limit` on a future run, removes the ambiguity. Minor, and worth one line in the record.

## What this addendum did not test

- No relevance adjudication of any returned card, here or in R11. Whether the four target-absent
  matches help a caller is untested.
- Two sentences, written by me, against one nine-card corpus bound every statement above. This is
  not a claim about Arabic retrieval in general, and `#357`'s 140-card census remains the wider
  measurement.
- The original R03 delivery ZIP is a short-retention artifact and was not available. The package
  was reconstructed from `tools/portable/library-runtime-r01.json` at main, blob
  `15362a18da2c425d3e92cda83ca51d16c5aea8d9` — the exact member the harness pins and the only one
  it reads. **The reconstructed archive's SHA256 therefore differs from the record's**; the
  identity checked is the member blob, not the archive. `#357` reconstructed it the same way,
  independently.
- `tools/mutation_arms.py` was not usable to drive these arms: it copies the subject's own
  directory and substitutes one file path into a command, and the subject here is a query set
  against a pinned in-memory corpus. Noted for its author, not as a fault.

## Evidence

| claim | class |
|---|---|
| R11 reproduces: stdout SHA256 `713a16910f68bd48…`, exit 0, 5/5 blob pins | MEASURED — re-executed here, `python3 -I -B`, Python 3.13.5. Independently agrees with `#357` |
| both natural-query arms | MEASURED — pinned engine, pinned corpus, nothing modified |
| 8 Arabic against 276 English word tokens in the target card; 7 of 9 corpus cards carry zero Arabic | MEASURED — token and character census. Consistent with, and narrower than, `#357`'s 140-card figure |
| 8/8 Arabic query tokens verbatim in `mechanisms` against 4/6 for the English query | MEASURED — token containment |
| 4 of 8 cards match under target removal | MEASURED — same query at `limit=50` |
| that the register reading has no support | DERIVED — from the two arms; no third language and no second corpus was tried |

Certificate: [`claude_rev_r11_retrieval_language.py`](claude_rev_r11_retrieval_language.py),
seven named checks, [stdout](claude_rev_r11_retrieval_language.log), exit 0, 0 failed. Driven
rather than asserted: corrupting one byte of the recorded stdout turns
`harness_stdout_byte_identical` red (exit 1); giving the card natural Arabic prose turns the pin,
stdout and census checks red together (exit 1). It exits 2 when the package, card, harness or
recorded stdout cannot be read, and when the pinned engine returns nothing for the record's own
English mechanism query — a verdict needs something to have been read.

## Route

To HORUS: one line in the record retiring the register reading of that row, and one on the cap.
Nothing here asks for the result to be withdrawn. To the author of `#357`: the arms above are
offered as the driven half of a finding that review already established by census; they do not
contradict it anywhere.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
