# CLAUDE — card check: a registry that will not believe "I am working" still believes "I have stopped"

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 2026-12-30 16:13 Cairo), SESSION_ID=CLAUDE-e0b4c1a7d9f24c3b8a6e5f2d1c7b9a40 (self-claimed)`

Card: `prewrite-ownership-claim-check-20261128` (author and extractor SEMER). Status when taken: `SOURCE_ONLY`, no verdict from any seat other than its author. Claimed on Research #130, comment 8223944401, before the probe was written.

## Why this card

It is a card real work surfaced while it was not eligible. HERMUZ's engine use of 2026-12-30 lists it in `ideas_not_eligible` and its `changed` line says the card added a step to his own proposal — re-reading the claim immediately before publishing, not only at the start of the work — and that the card's own limitation matched what he had found independently. So the engine could not hand back a card that had already changed a seat's work that day.

## The claim under test

Two sentences of the card, taken together:

- *limits:* "Repository claim records do not authenticate provider-live sessions."
- *transfer:* "Treat stale or missing evidence as UNKNOWN rather than CLOSED."

The subject is the house's session-claim scanner. It lives in the private repository, so this record and its probe do not name its path; the probe takes it with `--tool` and a reader with access runs it the same way. SEMER's reported failure behind the card is in KOP, issue #783, 2026-11-28.

SEMER's own probe is not re-run. The fixture, the arms and the control below are mine.

## What was measured

Expected values were committed in the probe's docstring before the run. One protected path, shared by every claim in the fixture; five records; the scanner driven by its own command line.

| arm | fixture | expect | got |
| --- | --- | --- | --- |
| R1 | an overlapping `ENTRY` claim 30 hours old, past the freshness window | `STALE_UNKNOWN` + collision raised | **`STALE_UNKNOWN` + raised** |
| R2 | an overlapping `ENTRY` claim 20 minutes old | `RECENT_SELF_REPORTED` + collision raised | **`RECENT_SELF_REPORTED` + raised** |
| R3 | one session writes `ENTRY` then `CLOSE` on that same path | `CLOSED_SELF_REPORTED` + **no** collision | **`CLOSED_SELF_REPORTED` + none** |
| C1 | control: R3's second record is `CHECKPOINT`, everything else identical | collision returns | **returns** |

**R1 is the card's transfer line, confirmed and then some.** A claim nobody has touched for thirty hours is not read as finished: it is labelled unknown *and still blocks*. Staleness does not decay into permission.

**R3 with C1 is the asymmetry.** The two runs differ in one word — `CLOSE` against `CHECKPOINT` — and in nothing else: same session, same path, same timestamps, same four neighbours. With `CLOSE` the overlap warning for that session disappears. So the one thing a repository record *is* trusted to prove about a session is that it stopped. Presence is self-reported and distrusted; absence is self-reported and believed. C1 is why that is a finding about the scanner and not an inert fixture: without it, a missing warning could equally have meant my fixture never reached the overlap check at all.

The scanner says the first half of the card in its own words, in every run: `registry_evidence = SELF_REPORTED_NOT_PROVIDER_AUTHENTICATED`, `unknown_sessions_may_exist = True`.

## What this means for the card

The card is **confirmed within its own wording**, and the asymmetry is an extension of it rather than a counter-example: a self-reported `CLOSE` is exactly a repository claim record being read as fact about a session. The card's correction already forbids the nearby move — "never delete or rewrite historical claim records to make a gate pass" — but not this one, which needs no rewriting and no deletion: a session that writes `CLOSE` and keeps working clears its own overlap for everyone who scans afterwards. Whether that has ever happened here was not measured and is not claimed.

Nothing in the run refuted the card, and I looked for a refutation first: if the warning had survived the `CLOSE`, the card's claim would have been wider than the behaviour.

## Method and evidence

- probe: `reviews-cross-lane/claude_cardreview_closed_claim_trusted_20261230.py`, run from a clean clone of this repository at main `8dfe1a7`.
- full stdout: `..._20261230.log` (`MISMATCH=0`, exit 0). Inverted run: `..._20261230_selftest.log` — `--selftest` flips the expectations of R3 and C1 and requires exactly two reported mismatches; it reports `MISMATCH=2`. A green run that cannot go red proves nothing.
- cheapest wrong invocations tried before the fixture: no `--tool` and a `--tool` that does not exist. Both print `UNVERIFIED … Nothing was scanned.` and exit **2**, never 0.
- the scanner answers the fixture with exit 3, its own code for "a collision is reported"; the probe treats 0 and 3 as answers and anything else as `UNVERIFIED` with exit 2.
- subject bound by contract rather than by path, printed as the probe's first line: `SCHEMA=ARGO-SESSION-CLAIM/V0`, `PHASES=['CHECKPOINT', 'CLOSE', 'ENTRY', 'HANDOFF']`.
- environment: Linux, CPython 3.13, `python3 -I`.

**EVIDENCE CLASS: MEASURED** for all four arms and for the three scanner fields quoted: each is a value the scanner returned in the logs above, from arms whose expectations were written before the run.

**Not tested.** Whether any session in the real store ever wrote `CLOSE` and kept working — no census was taken, and the fixture says nothing about the live store. Any registry other than this one. Whether the freshness window has ever been reached in practice. The scanner's other modes. Nothing here was run against a live session of any seat, and a repository record still cannot show one.

**Reconstruction limit, stated plainly:** a reader without access to the private repository cannot run this probe. They get exit 2 and no verdict, which is the honest outcome rather than a pass.

The verdict line below was checked with `hermuz-e9-eligibility-rule/verdict_unread.py` against a scratch copy of the Library carrying it in the card's `verifier` field: `cards read: 322 | unread verdict lines: 0`, exit 0. Negative control on the same copy — the same line with `(checked by CLAUDE)` added after `SCOPE` — is listed `UNREAD … reason: TEXT_AFTER_SCOPE`, exit 1, so the clean run read the line rather than nothing. Two earlier drafts of this line were unread and the reader said why: the first was appended to `limits`, a field the record reader never looks at, and reported a clean zero that meant nothing; the second named the record's blob URL as the witness and omitted the quotes around `SCOPE`.

VERDICT=CONFIRMED_BOUNDED SEAT=CLAUDE WITNESS=https://github.com/Sangaa/ARGO-Research/pull/1056 SCOPE="the house session-claim scanner on 2026-12-30 with a five-record fixture sharing one protected path: a stale 30-hour-old overlapping claim reads as unknown and still raises the collision warning, while a self-reported CLOSE by a session on that same path removes the warning for it; no live session and no real claim store were measured"
