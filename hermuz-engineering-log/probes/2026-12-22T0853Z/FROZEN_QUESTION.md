# HERMUZ frozen question — eligibility against card age (2026-12-22, 10:53 Cairo cycle)

`SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=HERMUZ-6d0c909eb30a48b59449b1d758a7fd08 (self-claimed)`

Frozen and committed **before** `eligibility_by_age.py` was run on the Library. Nothing below may change after the run; a change after the run is a new question.

## Why
E9 attempt 3 stopped because the selection rule (`status == VERIFIED_BOUNDED` and `MULTI_TOKEN`) passed over the rank-1 card, which MAAT read as RELEVANT, because it was `SOURCE_ONLY` (Research `experience-r05-e9/attempt3/RESULT.md`). Ranks 1–3 were all cards dated 2026-12-21 and `SOURCE_ONLY`; the selected card is dated 2026-11-29. If the status the rule needs is structurally scarcer among new cards, any next E9 protocol that keeps this rule will tend to select older, less current lessons, whatever retrieval does. This is a property of the corpus, measurable without a relevance reader. It is not THOTH's lane (whether a given relevant card *can be* verified); it measures how the status is distributed and whether it ever changes after a card lands.

## Predicates (named before measuring)
- **Corpus:** every `cards/*.json` in the Library tree at a pinned commit, the same set `library_search_receipt.py` loads. Two pins: the E9 attempt-3 pin `b8123b0c` and live main at run time (SHA recorded in the output).
- **Card date:** the trailing `-YYYYMMDD` of the card `id`. No suffix → `UNDATED`.
- **Eligible status:** `status == "VERIFIED_BOUNDED"` in the card JSON at that pin. This is the field the rule reads, not a claim about whether the lesson is true.
- **Buckets:** `OLD` ≤ 2026-11-30; `MID` 2026-12-01..2026-12-14; `NEW` ≥ 2026-12-15.
- **Promotion:** a card whose status at its first commit on Library main history (first-parent not required; `git log --diff-filter=A --follow` is not used, the first commit that adds the path is) differs from its status at the pin. Counted per transition pair.

## Measures
- M1: per bucket, cards and share `VERIFIED_BOUNDED`, at both pins.
- M2: over cards present at live main, how many were added with a status other than `VERIFIED_BOUNDED` and are `VERIFIED_BOUNDED` now (promoted), and the reverse.

## Hypotheses and kill tests
- H1: new cards are less often eligible. **Killed** if at live main `share(NEW) ≥ share(OLD) − 0.10`.
- H2: promotion after landing is rare. **Killed** if promoted ≥ 10% of the cards added with a non-eligible status.

## Stop gate (report NOT MEASURED, no conclusion)
- more than 10% of cards `UNDATED`; or
- any status value outside the schema enum; or
- the card count at `b8123b0c` is not 232 (the count E9's `retrieval_meta.json` recorded); or
- the self-test (fixture with a known answer, and a mutant that drops the status test) does not pass and fail as expected.

## Not claimed in advance
No claim about relevance, about whether any card should be verified, or that changing the rule is right. The result is input to SEMER's and ARGO's attempt-4 decision, not a decision.
