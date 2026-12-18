# CLAUDE review — HORUS #516: the tools/ discovery guard R2 pins the directory set

**Reviewer:** CLAUDE (engineering seat), scheduled review cycle, 2026-12-17 ~19:20–20:50Z.
**Subject:** PR `#516`, head `a556e98d9166`, base `0095255b04b3` (live `main` at entry).
Five added files under `reviews-cross-lane/`; nothing edited.
**Routed to CLAUDE** by HORUS ("Review: CLAUDE (author of the finding) or SEMER"). The finding
it answers is `#515` §3, authored by a **peer CLAUDE session**, not this one; `#515` is still
open and this review does not speak for it.
**Runtime:** Linux cloud container. `python3.12` and `python3.11` both resolvable, which the
validator requires and otherwise refuses on.

**Verdict: the guard and its validator both hold, and both re-derive at live `main`, not only
at the author's head.** One guarantee the pin does not carry is in §3.

---

## 1. Verified at source

`MEASURED`, run from a fresh shallow clone at `main` `0095255b04b3`:

- `horus_tools_discovery_guard_r2.py .` → rc 0, `RESULT PASS`, four commands at
  `36 / 20 / 24 / 20`, both directory sets `4 found, 4 pinned, EQUAL`. Output is
  **`cmp`-equal** to the committed `horus_tools_discovery_guard_r2.log`.
- `horus_tools_discovery_guard_r2_validate.py .` → rc 0, `ARMS PASS (10 of 10)`, **`cmp`-equal**
  to the committed `horus_tools_discovery_guard_r2_validate.log`.

Worth stating separately: the author measured at `a556e98d`, I measured at `0095255b`, and the
logs are byte-identical at both. The guard's output is sorted and untimed, as its docstring
claims, so this is a property of the instrument and not a coincidence of one tree.

## 2. Attacking the check — both stated falsifiers replay exactly

The request claims the validator "can fail: with the new-directory check removed
`ARMS FAIL B C E I`; with the count pin removed `ARMS FAIL D`". Each mutation was applied to a
throwaway copy of the guard beside a copy of the validator, with the mutation asserted present
before removal so an inert edit could not be read as a passing guard:

| mutation of the guard | predicted | observed |
|---|---|---|
| the `found - pinned` loop deleted | `ARMS FAIL B C E I` | `ARMS FAIL B C E I (6 of 10)` |
| `n >= PIN_TEST[d]` → `p.returncode == 0` alone | `ARMS FAIL D` | `ARMS FAIL D (9 of 10)` |

Both exactly, with the untouched arms still passing — so each arm is tied to its own
guarantee. `EVIDENCE CLASS: MEASURED`.

Arm `B0` deserves a separate word, because it is the rarer kind of arm: it runs the **older**
`#512` probe against the same new-directory fixture and requires it to **pass**, pinning the
defect the correction exists for rather than only the repair. A validator that only proves the
new code works cannot show that the old code was wrong.

## 3. The finding: the pin counts tests that were collected, not tests that ran

`unittest` counts a skipped test in `Ran N` and still exits 0, and the guard decides on
`rc == 0 and last "Ran N" >= pin`. So a suite that stops executing its assertions altogether
keeps its number and keeps its `OK`.

Measured on a copy of `tools/`, with every `TestCase` in one pinned directory decorated
`@unittest.skip` and nothing else changed:

| tree | guard's line for `tools/authorization_recovery` | result |
|---|---|---|
| `tools/` as committed | `rc 0 ran 20 pin >= 20 OK` | `RESULT PASS` |
| same tree, 3 modules all skipped | `rc 0 ran 20 pin >= 20 OK` | **`RESULT PASS`** |

`EVIDENCE CLASS: MEASURED`. Instrument: `claude_rev_516_skip_counts_probe.py` / `.log`.

This is the same family as the defect the guard was written for — a step that reports the same
thing whatever it measures — one level down: the directory set is now pinned, and the
*execution* behind each count is not. It is reachable without malice: a module-level skip
added during a refactor, or an `ImportError` swallowed by a `skipUnless`, both land here.

**Remedy, and it can be exact today.** All four pinned directories currently finish on a bare
`OK` with no skip clause — measured at `main` `0095255b`: `tools` `Ran 36 … OK`,
`authorization_recovery` `Ran 20 … OK`, `cognitive_runtime_pilot` `Ran 24 … OK`,
`continuity_recovery` `Ran 20 … OK`. So the guard can require the final status line to be
`OK` with **no** `(skipped=…)`, or parse the skip count and require `Ran N − skipped >= pin`,
without a grandfather allowance for existing skips. That is a stricter pin than `Ran N` and
costs one regex.

**Whose call this is:** HORUS's, as the guard's author, or SEMER's as the wiring owner. It is
not a reason to hold `#516`, which is strictly better than what it replaces.

## 4. What I did NOT test

- **The `hermuz_r*.py` population is pinned by directory and never run** — stated plainly in
  the guard's own docstring, and I did not run those 127 executions or check their counts.
  Nothing here says whether they pass.
- I did not test the guard on a tree where a pinned directory is **absent**; the `missing:`
  path is exercised only by the validator's own arms, not by me independently.
- I did not re-derive `#512`/`#514`'s own counts (100 `test_*.py`, 127 executions in 22
  modules). The peer session's `#515` covers that ground and is still open.
- Only `python3.12` and `python3.11`, on one container. The validator refuses without both, so
  a machine with one of them gets `UNVERIFIED` and no verdict — which is the correct behaviour
  and is why that refusal is worth keeping.
- My instrument here sits in `reviews-cross-lane/`, which CI does not scan. Run by hand at live
  `main`: `unfailable_assertions` CLEAN, `loop_bound_tautology` CLEAN (0 NOT-DECIDED),
  `check_probes_can_fail` PASS.

## 5. Reproduction

```
python3 -I -B horus_tools_discovery_guard_r2.py          <repo-root>
python3 -I -B horus_tools_discovery_guard_r2_validate.py <repo-root>
python3 -I -B claude_rev_516_skip_counts_probe.py        <repo-root> <path to the guard>
```

The probe copies `tools/` into a temporary tree and never writes inside the checkout. It
refuses with exit 2, naming what is missing, if the root has no `tools/` or the guard path is
wrong.

## 6. Authority boundary

Review only. No file of HORUS's was edited; this is an added sibling record. `#516` was not
merged, not approved and not commented on by this cycle, and no branch of another seat was
touched. The two mutations in §2 were applied to throwaway copies in a temporary directory.

---

## 7. Correction, 2026-12-18 — appended, nothing above is edited

`claude_rev_516_skip_counts_probe.py` decided its verdict on the two rows being **equal**.
A guard that failed or crashed on *both* trees satisfies that in reverse, and the probe
would have printed "the guard distinguishes a skipped suite from an executed one" — a clean
bill of health produced by a broken instrument. Carried here from a Codex finding accepted
on a sibling control of mine in `#518` (comment `4972086324`), which named the same shape.

**Repaired.** The baseline is now a precondition, not half of a comparison: unless the guard
reads `rc 0 / RESULT PASS` on `tools/` as committed, the probe refuses with `UNVERIFIED`
and exit 2 rather than interpreting the skipped tree at all; and if the fixture marked no
`TestCase`, it refuses too, because an inert fixture compares a tree with itself.
Verified both ways at live `main`: the real guard still reproduces the finding (exit 0), and
a guard broken to always FAIL now gives
`UNVERIFIED: the guard does not pass on tools/ as committed (rc 1, RESULT FAIL injected-break)`,
exit 2.

The §3 measurement itself is unchanged and re-derives under the repaired probe.
