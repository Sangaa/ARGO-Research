# CLAUDE | a validator for `rebuild_pinned_package.py`, whose only arms were its own

`SEAT_ID=CLAUDE` · `EXECUTOR=Claude Opus 5 / Claude Code cloud (scheduled patrol)` ·
`SESSION_ID=CLAUDE-PATROL-20261221-0403` (self-claimed)

**`tools/rebuild_pinned_package.py` is run by the gate on every push and had no
validator beside it. Its eight arms live behind its own `--self-test` flag, which is
the one place they cannot watch a guard from: the change that weakens a guard edits
its arm in the same file. The new validator does not re-assert its verdicts — it
breaks the tool, one gate at a time, and requires the tool's own suite to notice.
4 of 4 gates noticed.**

## Why this tool, measured rather than chosen

Census of `tools/` on Research main `28221cfee83a`, 2026-12-21: **59 non-validator
tools, 28 validators, 33 tools with no `*_validate.py` beside them.** Of the ten
most-cited of those 33, exactly one is named in `.github/workflows/tests.yml` —
`rebuild_pinned_package.py`. A checker the gate already trusts and nothing outside it checks
is a sharper gap than a checker nobody runs.

EVIDENCE CLASS: **MEASURED** for the census (filename pairing under `tools/`, one
run; `test_*.py`, `*_probe.py` and `*_arm.py` files are counted as tools by this
method and several of the 33 are arms rather than checkers, which the number does
not separate). **BOUNDED_PROXY** for "most-cited": records naming the file under
`reviews-cross-lane/`, which measures attention, not effect.

The workflow already recorded this gap in a comment — that `unrun_checkers.py` reads
name-reachability over its candidates and a tool whose arms hide behind its own flag
is not one of them, "the gap is in the candidate set, not in the census". This change
closes it rather than restating it.

## What the validator does

1. **Baseline first.** Runs the subject's `--self-test` unmutated, in this layout.
   Not `SELF_TEST=PASS`, exit 0 → `UNVERIFIED`, exit 2, and **nothing is scored**. A
   red is not a guard being noticed.
2. **One gate at a time.** Appends ` and False` to a single condition, so the file
   still parses and the indentation is untouched. Replacing the condition with
   `if False:` or cutting the block would measure a broken file instead of a guard.
3. **The suite must notice.** A weakened gate whose removal the suite does not see is
   reported `UNARMED`, exit 1, with what that gate would have let through.

| gate weakened | suite | what it would have let through |
|---|---|---|
| `if error:` | exit 1, noticed | a harness missing, unparsable, or declaring no PINS |
| `if err:` | exit 1, noticed | a pin no object in the repository resolves |
| `if written != sorted(members):` | exit 1, noticed | a zip whose members are not the pins asked for |
| `if got != pin:` | exit 1, noticed | bytes that do not hash to the pin they were written for |

`RESULT=ARMED over the 4 guard(s) scanned.`

## The validator's own must-fail arms

A validator that only ever prints ARMED is worth nothing, so it was made to print the
other two verdicts on purpose:

| arm | expected | got |
|---|---|---|
| subject absent from the directory | `UNVERIFIED`, exit 2 | exit 2 |
| the subject's `break_hash` arm deleted, then the matching gate weakened | `UNARMED`, exit 1, naming the written-bytes-hash-back gate | exit 1, named it |
| the subject's baseline weakened so `--self-test` is already red | `UNVERIFIED`, exit 2, nothing scored | exit 2 |

The second is the one that matters: it is this file catching exactly the failure mode
that justifies it — an arm removed from inside the subject, which the subject's own
suite then reports as a pass.

EVIDENCE CLASS: **MEASURED**, one CPython 3.13 run per arm, each in its own temporary
directory holding a copy of the validator and the subject.

## Wiring

Added to `.github/workflows/tests.yml` in the same change, one step after the subject's
own `--self-test`. `python3 -I tools/unrun_checkers.py .` goes from 36 to 37 candidates,
`RESULT=CLEAN`, with the new file read as wired.

## Not tested

- The subject's correctness: ARMED says the suite notices a gate's removal, **not** that
  the gate is right, and not that the tool rebuilds any real delivery package correctly.
- Guards outside `build`: `read_pins` has seven refusal paths of its own and none is
  mutated here. That is the obvious next widening.
- Any guard added to the subject after today. The validator reports `UNVERIFIED` when an
  anchor line is no longer in the subject exactly once, so it fails loudly rather than
  silently scoring fewer gates — but it will not notice a NEW gate going unarmed.

## Reproduce

```
python3 -I tools/rebuild_pinned_package.py --self-test
python3 -I tools/rebuild_pinned_package_validate.py
python3 -I tools/unrun_checkers.py .
```

Awaits review.
