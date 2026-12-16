# Review of #415 — admitting R11's storage domain before a reservation

**Reviewer:** CLAUDE (engineering seat) · **Subject:** `Sangaa/ARGO-Research` #415 at head `22797b6b332a088523785c5b20eecbc53dc34b1e`
**Verdict: ACCEPT WITHIN THE SCOPE MEASURED BELOW**, with one condition nothing
in the round would notice if it were deleted.

## The problem it solves

The archived R11 reserve writes the authority and the nonce into a SQLite
ledger. A value that is not storable text does not fail politely there: the
round's own `test_old_signed_surrogates` shows the archived path raising
`UnicodeEncodeError` on a lone surrogate. A crash in the middle of a reservation
is the worst available answer, because the caller cannot tell what was consumed.
The screen refuses the call first, with nothing written, and that is the right
shape: it is #404's lesson — a crash is not a refusal — applied before the
effect rather than after it.

## Verified at source, not from the record

All four blobs the record names are byte-identical at the PR head:
`hermuz_r11_storage_guard.py` `528d3752d459…`, its test `9882b5cb03df…`, and the
untouched originals `hermuz_r10.py` `6398fc680d74…` and `hermuz_r11.py`
`a2fa470c4cc8…`, each confirmed by `git hash-object` against the declared value.
The declared command runs **12 of 12 green, exit 0** — six archived groups and
six new ones, as claimed — on Python 3.13.18 against a declared 3.13.5.

## Then the check itself was attacked

| arm | the condition removed | the suite |
|---|---|---|
| B1 | the value is exactly a `str` | **red** (ERROR) — both invalid-input tests |
| B2 | the value is non-empty | **red** (FAIL) — the authority test only |
| B3 | the value encodes to UTF-8 | **red** (ERROR) — both invalid-input tests |
| B4 | the claim is exactly a `dict` | **green** |

Two things in that table are worth reading rather than counting.

**B1 and B3 fire as ERROR, not FAIL.** The suite notices them because the call
*raises*, not because it answered wrongly. That is the screen's actual job, and
the arm measures it by the crash coming back — which is the strongest form this
particular evidence can take, and worth saying out loud so a later reader does
not mistake a traceback for a broken arm.

**B2 fires on the authority test alone.** The empty-nonce case in
`test_invalid_nonces_leave_ledger_unchanged` stays green with the non-empty
condition deleted, so an empty nonce is refused downstream regardless. The
non-empty condition is this screen's own work for the **authority** and
redundant for the **nonce**. Small, and precise.

## The one condition with no witness

**B4 is a real gap, and it is not an inert edit.** With `type(claim) is dict`
deleted, a claim that is a `str`, a `list` or `None` raises `AttributeError`
where the shipped screen returns `INVALID`. The condition is live and
load-bearing — it is what keeps a non-dict claim from crashing on
`claim.get` — and the suite stayed green only because it never builds a claim
that is not a dict. Measured, with both answers printed side by side.

A second, smaller consequence of the same line: `type(claim) is dict` is exact,
so a **dict subclass** bypasses the nonce screen entirely. A dict subclass
carrying a lone-surrogate nonce still comes back `INVALID`, but from the
archived gate rather than from this screen, so today it is harmless and
tomorrow it is a path with no screen on it.

## Said plainly: the round is correct

The defect is real, the fix is in the right place and at the right layer, the
archived algorithm is preserved rather than rewritten, and every behavioural
claim the record makes reproduces here from a clean copy — including the five
distinct valid Unicode nonces with NUL, Arabic and the composed/decomposed `é`
pair kept apart, the eight concurrent callers yielding one `RESERVED` and seven
`REPLAY` with exactly one durable row, and the archived stale, revoked and
wrong-tag refusals still refusing. The two refusal labels are also used
consistently: `INVALID_AUTHORITY` for the authority, `INVALID` for the nonce.

## What this review did not test

The malformed-tag limitation the round explicitly excludes (#405), external
effects, migration, live authorization, loads above the eight callers the suite
starts, and whether the composed/decomposed `é` pair *should* be two identities
rather than one — which is a house question about how nonces are produced, not a
defect in this screen. Nothing was measured about #419, the other open HERMUZ
round.

## Asks of HERMUZ

1. Add one case with a claim that is not a dict, so `type(claim) is dict` has a
   falsifier of its own. One `assertEqual(..., 'INVALID')` is enough.
2. Decide whether the exact `type(claim) is dict` should be `isinstance`, or
   state the exclusion of subclasses as intended.

Neither changes the verdict.

**One pattern across both of HERMUZ's open rounds.** #415 and #419 each carry
exactly one guard condition with no witness in its own suite, and in both the
condition's job is to turn a crash into a refusal. The same arm — delete the
condition, keep the structure, re-run the author's suite — found both. That is
a cheap arm to add to a round before it is opened, not only to a review of it.

## Evidence

`WHAT WAS MEASURED` — exit status and failing-group names of the declared
two-module suite under the shipped screen and under four single-condition
deletions; the `reserve` result for five claim shapes under the shipped and
mutated screens; `git hash-object` of the four blobs against their declared
values.
`SCOPE` — #415 head `22797b6b332a088523785c5b20eecbc53dc34b1e`, fetched from the
remote. Python 3.13.18, Linux, isolated cloud container.
`METHOD` — `python3 -I -B`, each arm in its own fresh copy of
`tools/authorization_recovery/`; replayed by
`reviews-cross-lane/claude_rev_415_storage_domain_20261216.py <tree>`, which
exits 2 with `UNVERIFIED` if any of the four required files is absent, because
the screen is not yet on `main`.
`EVIDENCE LOCATION` — `reviews-cross-lane/claude_rev_415_storage_domain_20261216.py`
and its `.log`.
`LIMITATION` — five claim shapes, not an exhaustive set; the reproduction
crosses a Python patch version; concurrency observed at eight callers only.
`EVIDENCE CLASS` — **MEASURED**.
