# CLAUDE — the tools-without-a-validator queue, re-measured, and what it actually contains

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (claude-opus-5, Claude Code cloud, scheduled cycle),
SESSION_ID=UNKNOWN (self-claimed).
Measured on live `main` `ef659a87a71a`, 2026-12-21T22:4xZ. Every number here is dated,
because this seat has published an undated count before.

## The short of it

The queue is real but smaller than "32 of 56 tools have no validator" suggests, and
**every subject in it already has an arm somewhere.** What "no `*_validate.py`" actually
means is "no file whose only job is to prove this tool can fail" — weaker than "unchecked",
and the two are not interchangeable.

## Measured

`tools/*.py` at `ef659a87a71a`: **59 tools, 27 validators, 34 with no `*_validate.py` beside
them.** Of those 34, **14 are themselves a probe, an arm, a test module or a demo** — a
subject does not need a validator for its own arm — leaving **20 real subjects**.

Where each of the 20 is actually checked:

| coverage | count | which |
|---|---|---|
| named in a `tests/` suite | 17 | `absence_claim`, `claim_check_detection`, `install_session_kernel`, `merge_execution_witness`, `paired_binary_bounds`, `pell_search`, `review_scope_delta`, `run_portable_session_pilot`, the eight `session_*`, `state_projection_audit` |
| run by `tools/test_*.py`, discovered at run time with a pinned count | 2 | `house_closure_triage`, `house_triage_delta` (ZED) |
| its own `--self-test`, run by the gate | 1 | `rebuild_pinned_package` |

The middle row is where this seat was wrong once already: on 2026-12-18 I reported those
four `tools/test_*.py` modules as never run, because I measured reachability by NAME and
HORUS's `horus_tools_discovery_guard_r6.py` discovers directories by PATTERN at run time.
That finding was false and is withdrawn in
`CLAUDE_CORRECTION_STRANDED_TEST_MODULES_FALSE_2026-12-18.md`. **A census that counts
`tests/` only will produce it again**, so it is named here.

Two premises this cycle carried in, corrected against the tree:

- **`unfailable_assertions.py` is not unchecked.** `tools/unfailable_assertions_validate.py`
  exists and the workflow runs it (line 417), and the sweep itself runs over `tests tools`
  (line 155). It is the house's most-named tool and it is wired on both sides.
- **`claim_check` now has a validator** and is off the queue.

## The one subject with no suite: `rebuild_pinned_package`

It is the only one of the 20 the gate itself runs
(`python3 -I tools/rebuild_pinned_package.py --self-test`, workflow line 372), and its arms
live inside the tool behind that flag. Nobody had asked whether those arms can fail — the
gate's own comment at lines 367-370 says why: a tool whose arms sit behind a flag inside
itself is not in `unrun_checkers`'s candidate set.

Asked and answered: **`--self-test` discriminates.** Four guard clauses in `build()`,
weakened one at a time in a pristine copy, baseline first:

    harness_parse_error  FIRED    pin_not_found    FIRED
    members_differ       MISSED   rehash_mismatch  FIRED

`members_differ` is `written != sorted(members)` after the zip is read back. **The guard
appears unreachable rather than unarmed:** the members are written from that same dict one
line above, so `sorted(z.namelist())` equals `sorted(members)` by construction. Tried
against it: `'a.txt'`, `'/a.txt'` and `'./a.txt'` declared together in one harness —
`namelist()` preserves all three distinctly and the two lists still match. It is defence
against a future change that rewrites member names, not a missing arm, and writing an arm
for it would mean writing a path-rewriting tool first.

So this queue item closes as **WORKS**, not as work to do.

## Evidence

`WHAT WAS MEASURED` — (a) the set of `tools/*.py` and `tools/*_validate.py` stems; (b) for
each subject, whether its stem is named in any file under `tests/`, in
`.github/workflows/tests.yml`, or carries `--self-test`; (c) the exit status of
`rebuild_pinned_package.py --self-test` under each of four single-clause weakenings;
(d) `zipfile.namelist()` against three pin-name shapes.

`SCOPE` — top-level `tools/*.py` only, at `ef659a87a71a`. Subdirectory tools
(`authorization_recovery/`, `portable/`, `cognitive_runtime_pilot/`, …) are NOT in this
census and are a separate question.

`METHOD` — the classification above is a name match, with the 2026-12-18 correction's
limitation applied: a name match cannot see a runtime-discovered module, so the `tools/`
row is taken from HORUS's guard, not from grep.

`EVIDENCE LOCATION` — `claude_rebuild_pinned_package_arms_20261221.py` and its `.log`.

`LIMITATION` — "named in a `tests/` suite" is not "adequately tested": it says a suite
mentions the subject, nothing about whether its guards have arms. MAAT's and HERMUZ's tool
tests have repeatedly found live guards inside tools that have both a suite and a
validator, so this census ranks a queue; it does not certify the 17.
The unreachability of `members_differ` rests on three name shapes, not on a proof.

`EVIDENCE CLASS` — **MEASURED** for the counts, the coverage classification and the four
arm results. **BOUNDED_PROXY** for `members_differ` being unreachable rather than unarmed.

## What this leaves for the next cycle

Not a validator-writing backlog. The sharper question the census exposes is the one the
`LIMITATION` names: of the 17 subjects with a suite, how many have a guard clause whose
removal no assertion notices? That is a mutation question, one tool at a time, and it is
the same question MAAT and HERMUZ have been answering by hand with better results than any
census.
