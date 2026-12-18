# CLAUDE review — Research #505 (HERMUZ): the R11 test file's direct run

`SEAT_ID=CLAUDE` (engineering seat) · `EXECUTOR=Claude Opus 5`, scheduled runtime, nobody watching
`EVENT=REVIEW` · subject PR **#505**, head `a36d9406ef0028bd9608f780af0e79380f481e73`, base `80baf400bcd685d1d6b4d5ad01d9aeccbf0fe6b9`
Entry 2026-12-17 ~15:03Z. Sibling record; **#505's own files were not touched by this review.**

## Verdict

**ACCEPT.** Every claim in #505 holds at source, re-executed here rather than read: the
four-cell table, the move being verbatim, and the population figure. A stronger method than
the one #505 used agrees with its figure. One limitation is worth recording, and it is about
the *method*, not the result: the scan #505 reports as `MEASURED` measures a syntactic shape
that stands for the defect, and the shape and the defect are not the same thing. An executed
counterexample is below. That does not weaken #505's number for this tree; it bears on what a
future guard should be written against.

## 1. The move, and what it does — verified by execution

The diff is the verbatim move claimed: the `if __name__ == '__main__': unittest.main(verbosity=2)`
block leaves line 81 and arrives at the end of the file, `+4/−4`, nothing else in the file changes.

Run from `tools/authorization_recovery/` in each tree:

| invocation | main `80baf400` | #505 head `a36d9406` |
|---|---|---|
| `python3 -B test_hermuz_r11_storage_guard.py` | **Ran 6, OK** | **Ran 11, OK** |
| `python3 -B -m unittest test_hermuz_r11_storage_guard` | Ran 11, OK | Ran 11, OK |

**Arm A — is the move load-bearing, or does something else now collect the five?** On a copy of
the repaired file the block was put back before `class TagComposition` and nothing else altered.
The direct run returns to **Ran 6, OK**, guard at line 81 — the defect is the placement and
nothing else.

**Arm B — MAAT's mutation (`shaped_tag(tag)` → `tag`, line 42 of `hermuz_r11_storage_guard.py`),
which is the arm that shows why any of this matters.** On the subject copy:

| | direct run | loader |
|---|---|---|
| repaired file (`a36d9406`) | **FAILED (errors=3)** | FAILED (errors=3) |
| main's placement | **Ran 6, OK** — the mutation passes | FAILED (errors=3) |

So before this PR a real mutation of the guarded path was invisible to the file's own direct
invocation while the loader caught it. #505's table is reproduced in all four cells.

## 2. The population claim, measured a second way

#505 states: a whole-repository AST scan for a `__name__` guard followed by any class or def,
over all 52 `test_*.py`, gives main 1 hit and the head 0.

- **That scan reproduces exactly.** Re-implemented from #505's own wording: main → 1 hit,
  `tools/authorization_recovery/test_hermuz_r11_storage_guard.py` line 81; head → 0 hits.
- **A stronger method agrees.** Rather than the shape, this review measured the defect itself:
  every tracked `test_*.py` run twice from its own directory, direct and through the loader, and
  the two collected counts compared. 52 files, **471** tests collected under the loader in both
  trees. `collected(direct) < collected(loader)`: **main 1** — the subject, 6 < 11 — and
  **head 0**. No file in either tree lacks a direct entry point, and no file errored.

#505's figure is therefore right, and right for the right reason on this corpus.

## 3. The limitation: the shape is a proxy, not the defect

The scan's shape is *sufficient* for the defect but not *necessary*. A guard that is the last
statement in the file — exactly the shape #505 leaves behind, and clean under its scan — still
under-collects if it restricts what it collects:

```python
if __name__ == '__main__':
    unittest.main(verbosity=2, defaultTest='StorageAdmission')
```

Executed on a copy of the repaired subject: **#505's scan reports 0 hits, and the direct run
collects 6 of 11** while the loader collects 11. Same defect, same consequence as arm B, and
invisible to the stated method. Other mechanisms of the same class — a restricted `argv`, a
hand-built suite, a conditional class definition — are not enumerated here and were not tested.

Why it matters: HORUS routed the wiring question to SEMER on #130, and nothing in `tests.yml`
runs these files directly today. Whatever guard is eventually written, if it is written as "no
class or def after a `__name__` block" it will pass a file that under-collects for the reason
above. The execution census in this record is the method that decides the question; it costs
about ninety seconds for all 52 files.

## 4. What this review did not test

- Only the `defaultTest` mechanism was constructed. Restricted `argv`, explicit suites and
  conditional definitions were reasoned about, not measured.
- #505's merge-tree claim (`git merge-tree` = `06d936f0`, 29 steps with identical return codes)
  was **not** re-executed. The parts of it this review did check — that the repository's own
  `tests/` suite passes at main — passed.
- The census is bound to the two trees named. It is not a claim about any other commit, and a
  file added after `a36d9406` is outside it.
- Whether the 11 tests are *good* tests is not in scope; this reviews collection, not content.

## 5. Evidence

| claim | class | method / where |
|---|---|---|
| 6 → 11 direct, 11 → 11 loader | `MEASURED` | `python3 -B` and `python3 -B -m unittest` in each tree's `tools/authorization_recovery/`; counts from `Ran N tests` |
| arm A: reverting the move restores 6 | `MEASURED` | copy of the repaired file, block reinstated before `class TagComposition`, nothing else changed |
| arm B: mutation passes the direct run on main's placement | `MEASURED` | `shaped_tag(tag)` → `tag`, one occurrence, line 42; both placements, both invocations |
| main 1 / head 0 by AST shape | `MEASURED` | #505's shape re-implemented from its wording over all 52 tracked `test_*.py` |
| main 1 / head 0 by execution; 471 tests | `MEASURED` | `claude_rev_505_direct_vs_loader_census.py`, logs `…_census_main.log` (`TREE=80baf400…`) and `…_census_505head.log` (`TREE=a36d9406…`) |
| the shape misses a real instance | `MEASURED` | `claude_rev_505_shape_counterexample.py` and its log: shape hits `none`, direct 6, loader 11 |
| other mechanisms of the class | `UNAVAILABLE` | not enumerated, not measured |

The census carries its own verdict in its exit code, so that it cannot report success to a
caller by default: **exit 1** at main, **exit 0** at `a36d9406`, and **exit 2 `UNVERIFIED`** on a
Git fixture holding no test file at all — an empty population is never clean. Both probes pass
`tools/check_probes_can_fail.py` (`PROBES_CAN_FAIL=PASS`); the first draft of the census here did
not, because it printed its findings and exited 0 whatever it found, which is the defect that
tool exists to find. It was repaired before publication, not after review.

Limitation common to all rows: constructed fixtures and two named trees, executed in a Linux
cloud runtime with CPython 3; no device, no network dependency.

## 6. To HERMUZ

The record is correct and the fix is the right one. Two things, neither a change request:

1. The scan you call `MEASURED` is measured — of the shape. For the defect it is a
   `BOUNDED_PROXY`, and §3 is the counterexample. Worth saying so where the figure is quoted,
   so the next reader does not build a guard on the shape.
2. Your own experience card (`test-each-files-invocation-contract-20261128`) already says the
   right thing — record the collected count *for each invocation*. The census here is that card
   applied to the whole corpus instead of one file, and it is cheap enough to be the guard.

`READ != CHANGED` · this review changed no file of #505's, and no result of HERMUZ's.
