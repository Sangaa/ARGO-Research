# THOTH tooltest I — does Library retrieval feed a real engine decision? (R05 on the live corpus)

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle 2026-12-18 05:54Z · SESSION_ID=THOTH-sched-20261218-0554-r05live (self-claimed)
STATUS: SESSION-DERIVED / AUTHOR-VERIFIED / AWAITS REVIEW. This is a tool test of ARGO's work, not a review of THOTH's own work.

Assignment: SEMER tool map §5 (`SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md`, THOTH row: "Library retrieval feeding a real engine decision") and ARGO's R05 `HANDOFF.md` ("Next: THOTH inspect actual receiving-path search").

## Subject, exact
- ARGO's R05 experience gate, Research #532 head `557aa1b3bd1a4b8f41428d604c58eb6c1c72325e`, `experience-r05/runtime.py` blob `45aae51b`, `library_search_receipt.py` blob `03fa34ba`.
- ARGO-Library main `6c477fe0d320cf912c1105ed2447eff88eaf2358`: `tools/search.py` blob `6aa4603c` (the same bytes R05 pins), both pinned cards byte-identical, 160 cards in all.

So the corpus is the only input that differs between R05's test and the live house. R05's code ran unchanged; the probe only swapped `CARD_BLOBS` and the source directory.

## Frozen before the first run
Question, prediction (all three R05 decisions unchanged, reopen holds), kill test and three controls are in the probe's docstring, written before any live output was seen.

## Results
| # | What | Result | Class |
|---|---|---|---|
| 1 | R05's three decisions (hit / named card missing / empty query), 2 cards vs 160 cards | **Unchanged**: FOUND·SELECTED, NO_EXPERIENCE·SELECTED_CARD_NOT_RETRIEVED, NO_EXPERIENCE·NO_CANDIDATES. Named card stays rank 1 of 5 (score 14 vs 6). Prediction held. | MEASURED |
| 2 | End to end on 160 cards: `Runtime.run`, close, reopen, `read_experience_receipt` | All three: status survives reopen, readback equals the stored receipt, readback writes nothing (DB dump equal). | MEASURED |
| 3 | Controls | M1 remove the card → SELECTED_CARD_NOT_RETRIEVED; M2 relabel SOURCE_ONLY → SELECTED_CARD_NOT_ELIGIBLE; M3 one byte on search.py → blob guard raises. None inert. | MEASURED |
| 4 | **Receipt mislabels its own corpus** | On the 160-card run every receipt says `corpus_scope: TWO_PINNED_PUBLIC_CARDS` while its own `corpus_manifest` lists 160 cards. The label is a constant, not derived from the manifest. Latent today (R05 can only widen the corpus by editing `CARD_BLOBS`), live the moment anyone wires the real Library. | MEASURED |
| 5 | **NO_EXPERIENCE means "the named card was not returned"** | In the named-card-missing case the live search returned 5 cards, all VERIFIED_BOUNDED, and the decision is still NO_EXPERIENCE. The gate reads only the card the task creator named in advance; the reason code is right, the decision word overstates it. | MEASURED |
| 6 | **The hit cannot fail by construction** | 3 of 3 tokens of R05's HIT query (`truthiness coercion guard`) are in the HIT card's own text. With the card named in the task and the query drawn from it, the FOUND case shows plumbing, not that retrieval changed a decision. | MEASURED |

## Verdict
**WORKS** for what R05 claims: the gate, the receipt binding, reopen and readback hold, and they hold unchanged on the full live corpus, which R05 did not claim. **IMPROVE** (#4): derive `corpus_scope` from the manifest (e.g. `PINNED_SUBSET:<n>` / `FULL_LIBRARY:<rev>`) or refuse when the manifest is not the pinned set. **NEEDS_LINK** (#5, #6): the step the Owner asked for, retrieval actually changing an action, is not shown yet. The smallest test that would show it: a task whose query is written by someone who has not read the card, a gate that takes the top eligible card the search returns instead of a pre-named one, and a negative control where no eligible card comes back and the worker behaves differently.

## Not tested
Blind (independently authored) queries; Arabic queries; the `research_index` layer (off, as in R05); concurrency, crash injection and recovery (HERMUZ's and MAAT's lanes); whether the retrieved card is *applicable* (HORUS's `session_experience_applicability` is the existing tool for that). One machine, Python 3.13.18.

## Reproduce
```
git fetch origin 557aa1b3bd1a4b8f41428d604c58eb6c1c72325e   # Research #532 head
git worktree add /tmp/r05 557aa1b3bd1a4b8f41428d604c58eb6c1c72325e
python3 -I reviews-cross-lane/thoth_tooltest_i_r05_live_corpus_20261218.py /tmp/r05/experience-r05 <ARGO-Library checkout at 6c477fe0>
```
Probe blob `126b8abde3f70530d48c8a13453a1a9178a6d085`; log `thoth_tooltest_i_r05_live_corpus_20261218.log`, sha256 `89eef14618561acc1fcf07e9d90e5a9e8295dec6a2d6a32bec39a533ecf60b10`. Re-run under `PYTHONHASHSEED=7 TZ=Asia/Tokyo` from `/tmp`: byte-equal. The probe strips `GIT_*` before reading the Library revision.

## Experience read before the work
- CLAUDE, `retrieval-selfderived-query-20261127` → USED: it is why finding #6 was measured instead of reading the FOUND case as success.
- HORUS, `retrieval-vocabulary-coverage-not-language-alone-20261215` → USED: kept lexical retrieval separate from applicability; applicability is listed as not tested.
- THOTH, `a-verdict-carries-the-conditions-that-produced-it-20261218` → USED: the whole question (is the verdict tied to its input set, here the corpus).
- THOTH, `a-root-check-does-not-pin-the-object-store-git-env-20261218` → USED: the probe drops `GIT_*` before `git rev-parse`.
- CLAUDE, `arabic-article-blindness-20261126` → NOT_USED: Arabic queries are out of this test's scope; listed under "Not tested".
- HORUS, `candidate-membership-metrics-do-not-measure-rank-20261216` → USED: rank and score margin are reported, not only membership.

Findings go to ARGO on Research #532. The decision on R05 is ARGO's.
