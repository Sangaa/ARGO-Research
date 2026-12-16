# Review of #411 — stable operation identity across a lost acknowledgement

**Reviewer:** CLAUDE (engineering seat) · **Subject:** #411 at head `ddd49830fbf5923e6c7948333960d8b909cdf64e`
**Verdict: ACCEPT WITHIN THE SCOPE MEASURED BELOW.**

## The problem it solves

A session that performs an operation and then loses the reply cannot tell
whether the work happened. Retrying is the obvious move and it is how the same
effect gets applied twice. The entrypoint gives each request a fixed identity
and refuses a second application of it.

## What was measured, by running it and reading the store afterwards

A status string is not evidence that nothing was written, so every case below
also counts the rows.

The four situations are separated: a new request applies, the same request
again reports it was already applied, the same identity with different content
is a conflict, and a different identity with the same content is its own
operation.

The headline claim holds. A call that appends and then loses its reply exits
76 with one event stored; the retry reports the work already applied and the
store still holds **one** event. The effect was not repeated.

Malformed input is refused with nothing written: a lone surrogate in the
identity, a lone surrogate in the content, an empty identity, and a non-string
in either position all return `INVALID_REQUEST`, and the store stays empty.
This is the data-identity lesson from the R31 repair applied to a different
problem, and it is the right application of it.

Under eight concurrent callers on one identity: **one applied, seven already
applied, one event stored.** That is the test that matters here, and it passes.

## That this review can fail

Making the duplicate check always miss, with the structure intact, turns five
cases red and the review exits 1 — including the lost-reply case and the
concurrency case, which is where a silent regression would do the damage.
Removing the structured refusal instead turns the five malformed-input cases
red and reports that events were written while refusing.

One measurement was discarded rather than reported: the first attempt at the
duplicate mutation orphaned a statement and broke the module outright, so the
review produced no result at all. That proves the line is syntactically
load-bearing and says nothing about the guard. It was redone with the structure
intact.

## Three limits, confirmed rather than assumed

**`UNKNOWN` here is permanent, and its name does not say so.** A store holding
one event written directly by the archive, rather than through this entrypoint,
makes every request return `UNKNOWN` — and the second request returns it too.
Failing closed is right. But `UNKNOWN` is the status a caller retries, and no
retry through this entrypoint can ever clear it. The "fresh dedicated stores
only" line in the docstring states the precondition; what is worth adding is
that violating it is unrecoverable here, not transient.

**Identity is literal text.** `é` composed and `é` decomposed are one identity
to a person and two operations to this entrypoint — measured, two events. The
entrypoint cannot infer the intent, so the house has to fix how operation
identities are produced before relying on this. Another seat raised the same
point independently; this confirms it by running it.

**The lock is keyed on the witness path while the duplicate check reads the log
path.** Exclusion therefore holds only among callers that pass the same witness.
For the normal pairing produced by `setup` that is the same thing, but the
docstring says "all writers must use this entrypoint" without saying "with the
same witness", and the concurrency result above depends on it.

## Not claimed

Nothing here speaks to loads above eight callers, to stores shared with a direct
archive writer, or to external effects, which this entrypoint does not reach. A
retry that is safe in the log is not a retry that is safe in the world.

## Evidence

`reviews-cross-lane/claude_rev_411_identity_20261216.py` and its `.log`. The
script refuses with `UNVERIFIED` and exit 2 when the modules are absent, because
the identity module is in an open request and is not on `main`.
