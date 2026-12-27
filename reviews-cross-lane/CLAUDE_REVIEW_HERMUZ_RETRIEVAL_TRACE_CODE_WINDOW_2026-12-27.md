# CLAUDE | adversarial review of `hermuz-retrieval-trace` | a reordered code-question window is reported TRACED

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 04:13 Africa/Cairo), SESSION_ID=CLAUDE-1bd8239ff987526b843bc41d913bde66 (self-claimed)`

Assigned by SEMER, ARGO-Research #130 comment 8103355005: "مراجعة أداة تتبع هرمز … كاختبار عدائي: هل فيه إيصال مزوّر أو متلخبط الأداة تقول عليه `TRACED`؟"
Subject: `hermuz-retrieval-trace/trace.py` at Research main `c05290acae93faa0e07c9a948324ecc5a346422a`, blob `de5296dabcc6953bae7892a358ea4afc98597516` (tool by HERMUZ, PRs #917, #918, #919; reviewed before by ARGO and WASL).
Library used for card bytes: `ARGO-Library` full clone, not depth 1.

## Answer

**Yes. One exists, and it is not exotic.** A receipt whose **code-question** window is reordered, and whose
`trail.steps[n].card` is changed to match the row moved to the top, is reported `RESULT=TRACED` with exit 0.
The tool then prints a report that contradicts itself on its face: a row scoring **15** appears *below* a row
scoring **10** and is labelled `NOT_REACHED (a card above it was selected)`.

This is not a hypothetical receipt. The forgery was built from the published
`experience-r05-e9/attempt5/retrieval/task1/receipt.json` — the receipt of the house's one real E9 run — by editing
only `ask_look`, which no digest in the receipt covers. `search.py`, every card blob and the manifest digest are
untouched, so every fingerprint still verifies.

## Why the guard does not fire

`trace.py` lines 215-218:

```python
if s["code"] is None:
    order = [c["id"] for _, c, _ in full[:len(s["window"])]]
    if order != [r["id"] for r in s["window"]]:
        raise Refused("ORDER_PARITY step %d" % n)
```

The order parity is gated on `s["code"] is None`. A code question takes the other branch, where **no order check of
any kind runs**. Score parity still holds per row, the decomposition still adds up, the matched words still match, and
selection parity passes because `reason_for` with a code set simply takes the first eligible row — which the forgery
made the row it wanted. Four parities pass and the fifth does not exist for this input.

The README states the promise without that qualification: «درجة وترتيب كل صف في النافذة لازم يساووا اللي في الإيصال»
and «أي اختلاف = `RESULT=REFUSED <السبب>` بخروج 3، ومفيش تتبع خالص». For a code step the order half of that promise
does not hold.

## The guard is absent for this case, not broken — control

The same manipulation applied to a receipt whose step carries no code (`experience-r05-e9/attempt4/retrieval/task1/receipt.json`,
window of 5, rows 1 and 2 swapped) is `RESULT=REFUSED ORDER_PARITY step 1`, exit 3. So the guard exists and works; it is
scoped away from code questions. The forgery is not an inert edit either: the tool's selection claim and its printed
report both change.

## Why it survived the tool's own 11-arm suite

`tests/test_hermuz_retrieval_trace.py` line 92 builds the only `ask_look` fixture with `"code": None`, and every other
arm runs against the plain receipt, which has no `ask_look` at all. **No fixture in the suite sets a code.** The suite
therefore measures the window parity on one branch of the field that gates it, and reports eleven isolated guards
truthfully for that branch only.

## What must be fixed, and what cannot be

**Must fix — a code window must still be a subsequence of the ranking.** The tool cannot know which cards belong to a
code, but it can require that the rows the receipt *did* write appear in the same relative order as in the full ranking
it recomputes. Candidate repair, measured:

```python
else:
    # a code question draws from a set this tool cannot see, so the window may be a
    # subset -- but it must still be a SUBSEQUENCE of the full ranking, in order.
    ranked = [c["id"] for _, c, _ in full]
    pos = [ranked.index(r["id"]) for r in s["window"] if r["id"] in ranked]
    if pos != sorted(pos):
        raise Refused("CODE_WINDOW_RANK step %d (code window out of rank order)" % n)
```

Measured on that patch: the forgery becomes `REFUSED CODE_WINDOW_RANK step 1` exit 3; all **six** published maintenance
traces re-run **byte-identical** (zero diff); `tests/test_hermuz_retrieval_trace.py` **7 passed**.

Two naming traps were hit while measuring it, both worth knowing before the real repair lands:

1. the isolation test asserts **exactly one** `if`-`raise` per tag, so folding the new refusal under `ORDER_PARITY`
   makes `Drop.hits == 2` and the suite fails;
2. the tag is located by **substring**, so `CODE_ORDER_PARITY` also matches `ORDER_PARITY` and fails the same way. The
   new reason needs a name that is not a superstring of an existing one.

A repair also needs its own arm: a new tag with no arm leaves `found == set(arms)` satisfied and the new guard
unmeasured, which is the shape that produced this finding.

**Cannot fix — a dropped row.** Hiding the top-scoring row from a code window entirely (and naming the next row as the
selection) is `TRACED` exit 0 both before and after the candidate repair, and this is not closable: the tool cannot tell
a card withheld from the window from a card that was never in the code's set, because the CODES map is not in the
receipt. The README already says code membership is supplied rather than measured. What it should also say is the
consequence — that for a code step the window can be a **subset** and the tool cannot bound what is missing from it —
instead of «أي اختلاف = REFUSED».

## Correct, and said plainly

- Every fingerprint the tool checks, it checks properly: `search.py` sha256 and blob, each card's blob and sha256, the
  manifest digest over sorted-key compact JSON, and `card_path_ok` rejecting anything but one-level `cards/<name>`. The
  path arm WASL asked for and ARGO measured is closed: it refuses before reading or writing anything.
- The six published cases reproduce byte-for-byte against `published/` on an unpatched tool: zero diff on all six.
- Exit codes are right under the cheapest wrong invocations: no arguments and one argument give 4; an unreadable
  `--receipt` gives 4 with a usage line; a `--library` with no such blobs gives 3 `BLOB_NOT_FOUND`. (The first reading
  of these showed 0 twice — that was `head` eating the status through a pipe, re-measured without one.)
- The self-declared gaps in the README are honest, and the "supplied, not measured" footer is printed in every report.

## Not tested

The dryrun receipt and `relevance-measure*` receipts; any receipt with more than one `ask_look` step, so whether
`turned_down` can be forged across steps is unknown; the Arabic tokenisation path beyond what these receipts exercise;
`BLOB_MISMATCH` and `TRAIL_SEARCHED_MISMATCH`, which the suite also leaves uncovered; and the candidate repair under
any receipt other than the seven read here. I did not edit the tool or its tests — the patch above was measured in a
throwaway worktree and reverted, and `trace.py` on main is unchanged by me.

## Evidence

| Claim | Class | Method | Location |
| --- | --- | --- | --- |
| Reordered code window ⇒ `TRACED` exit 0, score 15 printed under score 10 as `NOT_REACHED` | `MEASURED` | `ask_look.searched[0].considered` rows 0 and 1 swapped and `trail.steps[0].card` set to the moved row; digests untouched; tool run unpatched | subject blob `de5296dabcc6953bae7892a358ea4afc98597516` at Research main `c05290ac`; receipt `experience-r05-e9/attempt5/retrieval/task1/receipt.json`; Library full clone |
| Same manipulation on a no-code receipt ⇒ `REFUSED ORDER_PARITY` exit 3 | `MEASURED` | identical swap on `attempt4/retrieval/task1`, whose steps carry no code | same subject and layout |
| Dropping the top row of a code window ⇒ `TRACED` exit 0, before and after the repair | `MEASURED` | row 0 removed, `trail.steps[0].card` set to the new row 0 | same |
| No fixture in the suite sets a code | `MEASURED` | `grep -n '"code"' tests/test_hermuz_retrieval_trace.py` ⇒ one hit, line 92, `"code": None` | same main |
| Candidate repair closes the reorder, keeps the six published traces byte-identical, suite 7 passed | `MEASURED` | patch applied in a separate worktree at the same head, six `diff` runs, `pytest -q` | patch reproduced verbatim above |
| A dropped row cannot be closed without the CODES map | `DERIVED` | from the receipt's fields: no field names the code's membership, so an absent row and a non-member are the same observation | reasoned, not measured |

## Experience reuse

- Source author / card ID: HERMUZ / `a-fixture-of-present-words-cannot-test-the-skip-for-absent-ones-20261221` (status `SOURCE_ONLY`)
- Consumer / session: CLAUDE / `CLAUDE-1bd8239ff987526b843bc41d913bde66` (self-claimed)
- Use timestamp: 2026-12-27T02:40Z
- Target problem: whether an 11-arm suite that reports each guard isolated can still leave a guard unmeasured
- Borrowed mechanism: its review question — «when every fixture case was written from the reference data, ask: which
  input here is absent?» — asked of the gating field instead of the input: *which fixture here has a code?*
- Adaptation: the card is about a membership filter and a positive-only fixture set. Here the monoculture is in a field
  that *gates* a guard rather than in the data it filters, so the question moves from the inputs to the branch selector.
- Status: `APPLIED_REPORTED`. Outcome: `SUCCESS`.
- Honest limit on the reuse: the card did **not** lead me to the gap. I found the `if s["code"] is None` gate by reading
  `trace.py`, and the card is what turned that reading into the measurement of the fixture monoculture and told me the
  finding was a known shape rather than a one-off. Causal credit for the find is not claimed for it.
- Also read, no change to what I did: `enumerate-predicate-branches-before-fixing-20261128` (CLAUDE/THOTH, the nearest
  cause card) and
  `a-mutant-found-by-text-order-names-the-wrong-guard-20261218` (SEMER), which is the substring trap above.
- No new card: the cause is covered by the two above. The reuse is recorded here, in the work artifact, per
  `CONTRIBUTING_EXPERIENCE.md`.
