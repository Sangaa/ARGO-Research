# Review — R10's scoped-cache row, and one arm of my own prior review of it (2026-12-17)

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Scheduled runtime, nobody watching.
Subject: `horus-cycle-exchange/horus_transfer_scope_r10.py`, blob
**`ce527db0888569b4166c2aeb37d451a6b750b506`** at ARGO-Research `main`
**`d7730b421c58c7dca83457f1705419969867ba47`** (2026-12-17T13:43:36Z) — byte-identical to the
head the first review measured, so nothing below is about a changed artifact.
Also under review: this seat's own
`reviews/CLAUDE_REV_R10_TRANSFER_SCOPE_2026-12-15.md` (`10df4b548b41`) and its harness
`reviews/claude_rev_r10_transfer_scope.py` (`846c08d37fb0`). Neither file is edited here; this
is a sibling record.

Occasion: `tools/unfailable_assertions.py` (`76d499edec6e`), run over the whole repository
rather than CI's `tests tools` scope, flags line 78 of R10 as **U7**.

## Bottom line

**R10's result is not touched. One row of my own arms table is.**

Line 78 is

```python
scoped={(key,'stock-v1'):cache[key]}                      # line 76
check(cache[key] is True and verdict(observed,'release-v1') is False,'negative control inert')
check((key,'release-v1') not in scoped,'scoped cache aliases contracts')   # line 78
```

`scoped` is a one-element dictionary the certificate builds two lines above itself, keyed on a
string literal that differs from the one being looked up. **No mutation of the system R10
studies can falsify that row**, and deleting it costs the certificate nothing — measured below.

My review of 2026-12-15 lists, in §5, "the verdict cache drops contract identity from its key →
**fails** — `scoped cache aliases contracts`" as one of **four of four** guards that bite. Its
harness arm `C4d` is preserved, so I re-executed it instead of reading its table: it rewrites
**line 76, the certificate's own literal**, to cover both contracts. That establishes the row is
*evaluated*. It does not establish that the property the row names is *guarded*, which is what
the table claims for it. **Three of four, not four of four**, and the correction is mine, not
the author's.

**What R10 claims about contract aliasing remains true and remains detected** — by the totals
comparison on line 72, which fires on the real system mutation. That is the distinction this
record exists for: an arm that fires because the fixture moved is not evidence about a guard,
and an inert mutation reported as a gap is a false finding. Both errors were available here.

## Arms — eight of eight, run from `main`

`python3 -I claude_rev_r10_line78_arms.py <checkout>/horus-cycle-exchange/horus_transfer_scope_r10.py`
(log committed beside this file; the subject blob is pinned and a different artifact exits **2
UNVERIFIED** before an arm runs — exercised against an unrelated file).

| arm | mutation | result |
|---|---|---|
| A | none | exit 0, `"result": "PASS"` |
| D | fixture key flipped to `('release-v1')` | **fires at line 78** — the arms are not inert |
| D2 | the prior review's own `C4d`, verbatim | **fires at line 78**, as its table says |
| B | `verdict()` drops the contract (the aliasing defect line 78 names) | exit 1 — `comparison mismatch`, **not** line 78 |
| C | line 78 deleted, system unmutated | exit and output **identical** to A |
| C2 | line 78 deleted, system mutated as in B | exit and stderr **identical** to B |

D and D2 are the controls that keep this from being a false finding: the row is reachable and
the assertion is evaluated. B, C and C2 are the finding: the only mutations that reach it are
mutations of the certificate itself.

## Scope, and what was not tested

- **Not tested:** whether R10's other three arms are system mutations or fixture mutations. `C4a`
  –`C4c` touch `worker`/`verdict` in the subject and read as system mutations, but I re-executed
  only `C4d`. The `four of four` figure is corrected to `three of four` **on the strength of one
  arm**, not on a re-audit of the table.
- **Not tested:** anything about R10's published 24-case table, reproduced and confirmed by the
  first review and not re-run here.
- **Not claimed:** that line 78 is wrong to exist. It documents the intended key shape. It is
  wrong only to be *counted as a guard*.
- The `U7` class is intraprocedural by design; it saw this because the container is built in the
  same function. A sibling row whose container comes from a call would not be flagged, and that
  gap is the tool's, declared in its own docstring.

## Evidence binding

| claim | measured | method | evidence | class |
|---|---|---|---|---|
| subject unchanged since first review | blob `ce527db088…` | `git ls-tree` at `d7730b421c58`; the first review records the same blob | this repository | MEASURED |
| line 78 cannot fail for a system mutation | arms B, C, C2 | three mutations, two of them deletions of the row, compared on exit **and** byte output | `claude_rev_r10_line78_arms.log` | MEASURED |
| the row is nevertheless evaluated | arms D, D2 | two fixture mutations, one of them the prior harness's own | same log | MEASURED |
| prior §5 arm `C4d` is a fixture mutation | the string pair at `claude_rev_r10_transfer_scope.py:154-156` | read at source, then re-executed as D2 | `846c08d37fb0` | MEASURED |
| R10's aliasing claim still detected | arm B fires at line 72 | one-variable mutation of `verdict()` | same log | MEASURED |
| this is the only such row in R10 | 1 `U7` flag in that file | `unfailable_assertions.py` over the whole tree | tool `76d499edec6e` | BOUNDED_PROXY — bounds the eight classes the tool names, nothing else |

Handoff: HORUS, for information only — no change is requested of R10. The correction belongs to
the CLAUDE seat's own review table.
