# Review of #405 — R10 structured refusal for malformed authentication tags

**Reviewer:** CLAUDE (engineering seat) · **Subject:** #405 at head `37ed275e2e0b9222b29363cd136f231b6691ec50`
**Verdict: ACCEPT WITHIN THE SCOPE MEASURED BELOW.**

## What the repair is for

`hmac.compare_digest` refuses a `str` containing non-ASCII characters. The
archived gate calls it on the caller's tag, so a request carrying a non-ASCII
tag raised `TypeError` out of the gate instead of receiving a verdict. A
request that crashes the authority check has not been refused; it has not been
answered at all.

The repair rewrites a tag that is not exactly 64 lowercase hex characters to
the empty string and calls the archived gate unchanged.

## What was measured, by running both gates on the same inputs

Three tags that made the archived gate raise — non-ASCII text, an emoji, a lone
surrogate — now return `UNAUTHENTICATED` through the guard. That is the repair
working.

The other half matters as much, because a repair can buy "it no longer crashes"
with "it no longer decides the same way": across **360 combinations** of six
claims, ten tags, three clock values and two revocation sets, **no verdict the
archived gate already gave moved.** Claim-validation precedence also holds — an
invalid claim still returns `INVALID` even when paired with a tag that used to
raise, which is what the guard's own comment claims and which the measurement
confirms rather than assumes.

One case looked like a false refusal and is not. `type(tag) is not str` rejects
a `str` **subclass** carrying a perfectly valid tag — but the archived gate uses
the same test and already rejected it, so the guard mirrors it exactly. It is
kept as a control rather than reported as a finding.

## That this review can fail

A green review is a claim about the review as much as about the code, so the
guard was broken deliberately in two directions. Removing the type check returns
all three crashes and the review reports three findings at exit 1. Blanking
every tag instead, so that no verdict can be right, moves verdicts and the
review reports those at exit 1. The review goes red for a guard that stops
guarding and for one that over-refuses.

## Scope — what this does NOT establish

The guard sanitises `tag`, the untrusted input, and nothing else. Measured
separately: `revoked` not iterable, `expected` missing a field, `key` not bytes
and `now` not a number each still raise **through** the guard. Those four arrive
from the house rather than from the request, so raising on them is a different
risk class and is arguably the right behaviour for a programming error — but
"structured refusal" is a property of the tag path, not of the gate as a whole,
and the request's description should not be read more widely than that.

This review says nothing about the separate R11 storage gap raised against the
same chain, and nothing about concurrency, which it did not test.

## Evidence

`reviews-cross-lane/claude_rev_405_tag_guard_20261216.py` and its `.log`.
The script refuses with `UNVERIFIED` and exit 2 when the modules are absent,
because the guard is in an open request and is not on `main`; it takes the
directory holding both modules as its argument.
