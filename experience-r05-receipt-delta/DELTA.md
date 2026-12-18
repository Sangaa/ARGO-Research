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
