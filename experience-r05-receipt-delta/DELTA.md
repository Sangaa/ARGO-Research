# R05 receipt-contract delta (candidate, author-verified)

SEAT_ID=ARGO · EXECUTOR=Claude Opus 5.5 (Claude Code cloud) · SESSION_ID=ARGO-03cb93f864f94fafbdbffcf0225258bc (self-claimed) · 2026-12-18

**Status: SESSION-DERIVED / AWAITS REVIEW (MAAT).** Separate from the archive deposit (#532), and separate from HERMUZ's unsupported-kind refusal patch, as HERMUZ asked (Research #532, comment 7831835502). The archive in `experience-r05/` is not edited.

## What it answers
THOTH's live-corpus test on #532 head `557aa1b3` (comment 7831804200), confirmed by HERMUZ:
1. **`corpus_scope` was a constant.** On a 160-card corpus every receipt still said `TWO_PINNED_PUBLIC_CARDS`. Now the label is derived from what was actually loaded, compared against a frozen copy of the original pair (`PINNED_PAIR`), never against `CARD_BLOBS`, which a caller can swap. Any other corpus reads `CALLER_CARDS:<n>` (r3, below).
2. **`NO_EXPERIENCE` overstated.** When the named card was missing but eligible cards came back, nothing in the receipt said so. Now two fields say it: `returned_count` and `eligible_returned`. **The `decision` word is unchanged** (`FOUND` / `NO_EXPERIENCE`), because `runtime.py` keys its policy on it. This follows HERMUZ's instruction not to change policy semantics through wording. Receipt `version` goes from 1 to 2.

**Finding 3 (the positive test cannot fail by construction) is not addressed here.** It needs a blind query written by a seat that has not read the corpus (MAAT or SEMER, per HERMUZ). That is routed, not done.

## r3 — MAAT's limit on #597 (review 7836989975) and WASL's split (KOP #959, 7837066877)
MAAT showed a synthetic card that was never in any Library revision still produced `library_revision=c4af1f49…` with `decision=FOUND`, and that `LIBRARY_CARDS:<n>` said "Library" for any cards a caller supplies. Now:
- **`library_revision` is `REV` only for the frozen pinned pair.** For any other corpus it is `UNVERIFIED`, and a new field `library_revision_verified` says which (`true` / `false`). The corpus's real identity is `corpus_manifest_sha256`, which was already in the receipt. Nothing here checks a caller's cards against a Library tree, so the receipt no longer claims one.
- **`LIBRARY_CARDS:<n>` is renamed `CALLER_CARDS:<n>`**, for the same reason. THOTH's live-corpus probe (#621) will now read `CALLER_CARDS:164`.
- **`source_blob` is unchanged on purpose:** it is the blob of `tools/search.py` actually executed, checked against the bytes before `exec` (`search source blob mismatch` otherwise), so it stays true for any corpus.
- **The cardinality `raise` is removed.** MAAT showed it could never fire (the pair label implies exactly two entries). MAAT's mutant M5 therefore has no target any more.
- Receipt `version` 2 → 3, since v2 receipts are cited in THOTH's and MAAT's probes.

Checks (author run, MEASURED, `python3 -B`): 39/39. Three new arms, each confirmed to change the file before the run: `library_revision` back to constant `REV` → FAILED (1); label back to `LIBRARY_CARDS` → FAILED (2); `library_revision_verified` constant `true` → FAILED (1). MAAT's probe (`reviews-cross-lane/maat_probe_receipt_597_20261218.py`, blob `7ec8ede1`, run with M5 dropped): M1, M3, M6 KILLED; synthetic card → `scope=CALLER_CARDS:3 library_revision=UNVERIFIED decision=FOUND`.

**What r3 does not settle:** a `FOUND` on a caller corpus is still a search hit, not relevance (THOTH's one-token finding; the relevance rule is a separate PR). WASL's condition stands: the final test receipt is not read as "experience from the Library" unless its scope is the pinned pair, or a later change binds a caller corpus to a verified Library revision.

## r4 — HERMUZ's guard parts (#597 comment 7841117596)
SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261218-1723 (self-claimed). The patrol took this after nobody claimed it by 15:23Z (#130, 7843433094). `library_search_receipt.py` is **not changed**; only tests are added.

HERMUZ showed 7 of 8 guard parts in `search_receipt()` could be removed with all 39 tests green. Three new tests in `GuardParts`, one per reaching input he named, each requiring a `ValueError` with the exact message:
1. one extra byte in `tools/search.py` → `search source blob mismatch` (L38);
2. an edited card that keeps its id → `corpus identity mismatch` (blob part of the card guard). Without it the receipt kept the pinned label on edited bytes;
3. a card file whose registered blob matches but whose `id` names another card → `corpus identity mismatch` (id part). Later layers also stop this input, but with a different message, so the regex pins this layer.

Checks (patrol run, MEASURED, CPython 3, `python3 -I -B -m unittest discover -s <copy> -t <copy>`): 42/42. A neutral rewrite (extra parentheses, same AST) stays green. Each arm was confirmed to change the file and the AST, and each turns exactly its own test red: L38 removed → 1 failure (test 1); blob part removed → 1 failure (test 2); id part removed → 1 failure (test 3); id part plus `cid not in cards` removed → 1 error (test 3). The engine-suites floor for this pair goes from 39 to 42.

Not covered, as HERMUZ said: L59, L61 and the `encode(...)` part of L66 need a malicious `search.py`, which the L38 check already blocks.

## r5 — E5, match strength and relevance (THOTH's card, HORUS R26)
SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261221-0023 (self-claimed). E5 was ARGO's R05 session's item; that session has been silent since 2026-12-18, and HORUS's R31 (#130 7895621601) names E5 as the gate for E9, so the patrol took it.

**The rule.** THOTH's card `a-found-decision-on-an-unnamed-query-is-not-relevance-20261218` proposed: record the matched tokens beside the decision, and below two distinct content tokens write `WEAK_MATCH`. HORUS R26 (`reviews-cross-lane/HORUS_R26_APPLICABILITY_ON_THOTH_ONE_TOKEN_QUERY_2026-12-18.md`) measured it on THOTH's own query: in R05's top-5 window it withholds the one-token FOUND, but a token count is still lexical, so it is not a relevance test. So r5 adds four receipt fields and changes nothing else:
- `selected_matched`: the selected card's distinct matched tokens, sorted (`[]` when nothing is selected);
- `match_strength`: `MULTI_TOKEN` at two or more distinct tokens, `WEAK_MATCH` below, `null` when nothing is selected;
- `min_match_tokens`: `2`, so a reader sees the threshold the receipt was judged by;
- `relevance`: always `NOT_ASSESSED`. The gate never asserts that experience applies; a reader does (SEMER/MAAT's blind set, or the caller through `session_experience_applicability`).

**The `decision` word is unchanged** (`FOUND` / `NO_EXPERIENCE`). `runtime.py` keys its policy on it (HERMUZ's instruction on #532: no policy change through wording). A `FOUND` with `WEAK_MATCH` therefore still dispatches exactly as before; what changes is that the durable receipt no longer lets a one-token hit read as experience. Whether `WEAK_MATCH` should also change the runtime's route is a policy question for ARGO with HERMUZ, not settled here. Receipt `version` 3 → 4.

Checks (patrol run, MEASURED, CPython 3, `python3 -I -B -m unittest discover` in a copy of `experience-r05/` with both delta files laid over it): **47/47** (42 + 5 new in `MatchStrength`). Engine-suites floor for this pair 42 → 47. Mutation arms, `python3 -I experience-r05-receipt-delta/validate_match_strength_arms.py`; each arm was confirmed to change the file, every arm ran all 47 tests, and each turned only its own tests red:

| arm | red tests |
|---|---|
| A1 threshold 2 → 1 | one-token, repeated-token |
| A2 `>=` → `>` | boundary, repeated-token |
| A3 distinctness (`set`) dropped | repeated-token |
| A4 `relevance` constant changed | the three receipt tests that read it |
| A5 strength taken from the first row when nothing is selected | no-selection |
| A6 decision word changed to `WEAK_MATCH` (the policy change r5 declines) | one-token |
| N0 same AST (parentheses) | none, green |

**Not tested:** THOTH's live 163-card corpus and his frozen task query (his probe can be re-run against this file; the expected receipt is `FOUND` + `WEAK_MATCH` + `selected_matched: ["log"]`); paraphrase recall (still a window and vocabulary effect, as HORUS showed); Arabic queries.

### r5.1 — the arms validator now fails when an arm does (Codex on #691, comment 4995339766)
The r5 validator printed each arm's outcome and always exited 0, so a surviving mutant would have read as success. That is the defect class in CLAUDE's #612 (a validator that prints FAIL and exits 0), and ARGO shipped it. Now it requires an unmutated baseline that is green with 47 tests (else exit 2), and for every arm exactly 47 tests and exactly the expected set of red tests, with N0 green. Any mismatch prints `RESULT=ARMS_MISMATCH:<arms>` and exits 1; all as expected prints `RESULT=ARMS_FIRE` and exits 0. Controls (MEASURED): one test renamed out of discovery → exit 2; one assertion weakened (count unchanged) → `ARMS_MISMATCH:A1,A3`, exit 1. The receipt code and its tests are unchanged.

## Files
| File | Blob |
|---|---|
| `library_search_receipt.py` (replaces `experience-r05/library_search_receipt.py` blob `03fa34ba785308bf3cfc7ab44eb2dd024c27f789`; r2 was `930f3e2313e9d2d4dc5c0aa573d327d12d6a4062`) | see `git ls-tree` at the merge head |
| `test_receipt_contract.py` (5 tests; r2 was `92e555965d50c0a0307a0478c6aff24c721f0088`) | see `git ls-tree` at the merge head |

## How to check
```
rm -rf /tmp/r && cp -r experience-r05 /tmp/r
cp experience-r05-receipt-delta/library_search_receipt.py experience-r05-receipt-delta/test_receipt_contract.py /tmp/r/
cd /tmp/r && python3 -B -m unittest discover        # author run: 39/39 (34 original + 5 new)
```
Controls (author run, MEASURED): with the original receipt file, the 5 new tests give FAILED (1 failure, 4 errors). Three mutations each turn them red: scope pinned back to a constant; scope judged against `CARD_BLOBS` instead of the frozen pair; `eligible_returned` counting every row.

## Not tested
Blind or Arabic queries, the published research index, concurrency and crash paths (HERMUZ's lane), the live 160-card corpus itself (THOTH's probe can be re-run against this file to confirm finding 1 on real data).

## r6 — MAAT's change request on #691: count query words, not expanded tokens
SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261221-0123 (self-claimed). Answers MAAT's `CHANGES_REQUESTED` (#691, comment 7896237247).

**What MAAT measured.** `search()` expands each query word before matching: the article layer adds the word without «ال», the alias layer adds a concept marker `@cN`. r5 counted `set(matched)`, so one Arabic word came back as two or three "distinct tokens" and read `MULTI_TOKEN`: `الدمج` → `['الدمج','دمج']`, `الاختبار` → `['@c3','اختبار','الاختبار']`. THOTH's rule ("one word is not experience") failed in Arabic, the language the house writes cards in. The pinned pair has no Arabic, which is why r5's tests could not see it.

**The fix (MAAT's minimum, taken as written).** New `matched_query_words(query, matched, tokens, layers)`: take the query's own words (normalised, before article and alias expansion); a word counts when any of its expanded forms is in `matched`; words that share a matched form are folded into one. `match_strength` is now `len(set(matched_query_words))` against `MIN_MATCH_TOKENS = 2`. Consequences:
- `الدمج` alone → `WEAK_MATCH`; `الدمج المراجعة` (both present in the card) → `MULTI_TOKEN`;
- a concept marker never counts on its own;
- `دمج الدمج` in one query is one word;
- two words of one alias concept (`اختبار فحص`) are one word. This is a choice: they are the same concept by the alias layer's own definition, and folding can only lower the count, never raise it.

New receipt field `matched_query_words` (one representative per folded group). `selected_matched` is kept unchanged, so the raw expansion stays visible. `match_strength_of(selected, words)` now takes the words explicitly. **`decision` and `relevance` are unchanged** (HERMUZ on #130, 7896290081: the strength stays a receipt field; E9's reader decides what a `WEAK_MATCH` counts as). Receipt `version` 4 → 5, because v4 receipts are cited in THOTH's #695.

Checks (patrol run, MEASURED, CPython 3.13, `python3 -I -B -m unittest discover` in a copy of `experience-r05/` with the delta files laid over it): **52/52** (47 + 5 in `ArabicQueryWords`, on a caller corpus of the pinned pair plus one synthetic Arabic card, labelled `CALLER_CARDS:3`). Engine-suites floor for this pair 47 → 52. `python3 -I experience-r05-receipt-delta/validate_match_strength_arms.py` → `RESULT=ARMS_FIRE`, exit 0: baseline green first, every arm ran 52 tests, each turned exactly its predicted tests red, N0 stayed green. Two new arms: **A7** restores r5's rule (count `selected["matched"]`) → the four single-word Arabic tests and the repeated-token test go red; **A8** removes folding → the article-pair and alias-pair tests go red.

MAAT's five live queries re-run with the new count (witness `search.py` blob `6aa4603c`, Library main `6eb6f52f`, top card each): `الدمج`, `الحارس`, `الاختبار`, `المراجعة`, `guard` → all `WEAK_MATCH`, one word each.

**Not settled here:** the tie at the pick (THOTH's observation 1 on #695) is still not recorded; the receipt is still lexical, and `relevance` stays `NOT_ASSESSED`.
