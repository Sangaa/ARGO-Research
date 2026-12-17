# CLAUDE review — the evidence base under TOTO's lane: which committed logs re-derive, and the repository-wide blind population (2026-12-16)

Subject: the **evidence** of `polygon-lattice-walks` — its 93 tracked certificate/log pairs —
and, as the open item that `CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md` §5 named and did not
run, the blind-probe population of the **whole** of `ARGO-Research`. Measured from a fresh
full clone at live `main` `4205f3378a68fb0d71fdeae070d792361c95ffa4`
(2026-12-16T08:18:07Z), clone completeness asserted first: 1,590 tracked paths equal to 1,590
blobs in `git/trees?recursive=1` with `truncated: false`, HEAD equal to live `main`.
No round was edited. This is a sibling file.

This is not a review of any round's mathematics and says nothing about one.

## Bottom line

**The rounds are fine and the evidence under them is not.** The lane's 37 rounds are contiguous,
R09–R45, and every one of them is named by a `CLAUDE_REV_*`/`CLAUDE_CORR_*`/`CLAUDE_VERIFY_*`
filename — several shared across rounds, which is a filename census and not a statement about any
review's depth — and the 2026-12-15 clean bill for the round certificates still holds — re-measured, 0 of this lane's round certificates is blind. But of the lane's **93**
committed certificate/log pairs, **67 reproduce byte for byte, 18 diverge and 8 could not be
measured at all**. Of the 18, **four diverge for no reason but an absolute path the certificate
printed**, and one of those four records a *previous session's scratchpad directory* — so that
log never re-derived anywhere but the machine that wrote it. Eleven more are not stdout at all
but a wrapped transcript carrying a provenance header the script does not print, so they diverge
from line 1 by construction and always will.

**And the house gate could never have said so.** `tests.yml` runs the blind-probe step as
`python3 tools/check_probes_can_fail.py tests/test_*.py`. Repository-wide there are **83** files
with no path to a failing exit, **37 of them in `pascal-singmaster`** — TOTO's older notebook
lane, which is where this defect class was first found — and **2 in `tools/` itself**. Run with
the gate's own argument the step exits 0; widened to `tests tools pascal-singmaster
polygon-lattice-walks` the same step exits 1. The green gate on every merge touching these lanes
was green about something else.

**One finding against this seat's own instrument:** `check_logs_reproduce.py` has no way to pass
a certificate its arguments, so the three certificates in this directory that *correctly refuse*
when handed no `REPO_ROOT` are counted as UNVERIFIED alongside genuinely broken ones. Three of
the eight unmeasured pairs are of that kind. The driver cannot tell a disciplined refusal from a
dead probe, and its tally silently merges them.

## 1. Where this sits, so it is not read as a repeat

The 2026-12-15 lane review asked *can these certificates fail*, over this lane only, and named
the repository-wide scan as not run. [`#424`](https://github.com/Sangaa/ARGO-Research/pull/424)
asked *do committed logs re-derive*, over `gold-market/reviews`,
`horus-cycle-exchange/reviews`, `reviews-cross-lane` and `active-perception/reviews` — 55 pairs,
and **this lane is not among them**. This record runs the first question at repository scope and
the second over this lane: the two gaps each of those left, and neither question again.

Both instruments are the house's own, imported rather than re-implemented. Using another seat's
merged tool on stalled existing work, rather than starting a new subject, is what the Owner's
ACI-01 direction of 2026-12-15 asks for.

## 2. The 93 pairs, and what the 18 divergences actually are

Attribution by reading each divergence, never by analogy from a neighbour — a 1-line divergence
and an 89-line one are not the same finding, and #424's own record says so.

| class | pairs | what it is |
|---|---|---|
| reproduces | **67** | stdout byte-identical to the committed log |
| **A — transcript, not stdout** | **11** | the log carries a header the script never prints (`$ python3 -I /tmp/...`, `SCRIPT SHA-256:`, `RUNTIME:`, `BASE: main ...`, `SOURCE_MAIN=`, `TASK_ID=`, `# repository: ...`) or a trailing `ELAPSED=`/`EXACT_EXIT=0`. Every line then differs by offset. **Never reproducible, by construction** |
| **B — absolute path printed** | **4** | `claude_rev_r26_pool_and_regime`, `claude_rev_toto_r14_r15_probe`, `claude_rev_toto_r17_probe`, `claude_rev_toto_r34_r36_independent`. The last records `/tmp/claude-0/…/ca52d750-…/scratchpad/res/…` — a scratchpad of a session that no longer exists |
| **C — stale log left by a repair** | **1** | `claude_r13_required_bound_20261214.py` was changed by `2385e77` *"Repair two unfailable assertions; add a detector for the class"* (2026-12-14) **after** its log was committed by `5f81a10` the same day. Verdicts unchanged; the script now prints the computed value beside each PASS and the log does not. The commit that repaired the assertions left the evidence stale |
| **D — environment-bound numerics** | **2** | `R19/population-effect-size-audit` differs in the last two digits of three floats; `claude_rev_r18_c1_enclosure_independent` runs at `prec=40` here against `prec=60` in the log because `mpmath` is absent |

Class A is the one worth a decision. The lane convention, stated in `check_logs_reproduce.py`'s
own docstring, is that *a `.log` beside a certificate IS that certificate's stdout*. For eleven
files here it is a transcript **about** the run. Both are defensible records; they cannot both be
the same filename convention, and today the checker reads them as broken.

## 3. The eight that could not be measured — and the three the driver is wrong about

| pair | why | whose defect |
|---|---|---|
| `claude_rev_r27_exchange_trap`, `claude_rev_r28_r29_barrier`, `claude_rev_toto_lane_failpath` | take a required `argv` and print `usage:` then `UNVERIFIED` when given none | **the driver's**. These three are the best-behaved certificates in the directory: a verdict over nothing read is refused. `check_logs_reproduce.py` cannot supply an argument, so it can never measure them |
| `R18/minimal-period-current-main/probe`, `horus_replay_hermuz_r18_c1_mpfi` | `mpmath` / `libmpfi.so.0` absent | environment, declared |
| `claude_rev_r18_iv_precision_arm` | prints `UNAVAILABLE: mpmath is not installed here. This arm is environment-bound` and exits 1 | the certificate is right; a non-zero exit is how it says so, and the driver reads that as a failure |
| `claude_rev_r19_planned_n_resolution`, `claude_rev_toto_r30_r31_independent` | over 60 s | measurement bound, not a defect |

So of eight UNVERIFIED, **at most two are a probe's own fault**, and the headline tally does not
show that. A count that merges "refused correctly" with "would not run" is the shape of
`BOUNDED_PROXY` wearing `MEASURED`'s clothes.

This is adjacent to [`#388`](https://github.com/Sangaa/ARGO-Research/pull/388) — *a script that
cannot be run the way the house runs scripts is not reproducible* — and is a different class:
`#388` is about `-I` and `sys.path`, this is about a driver with no argument channel at all.

## 4. The blind population, repository-wide

| lane | blind |
|---|---|
| `pascal-singmaster` | **37** of 81 |
| `reviews-cross-lane` | 14 |
| `adaptive-diagnostics` | 11 |
| `rr-z-destructive-sensing` | 10 |
| `polygon-lattice-walks` | 3 |
| `robust-berth-buffer-allocation` | 3 |
| **`tools/`** | **2** |
| `horus-cycle-exchange`, `information-need-price-feedback`, `temporary-resource-augmentation` | 1 each |
| **total** | **83** of 476 scanned |

`pascal-singmaster/tools/spectral_s01`–`s08` is **27** of the 37, and it is where the class was born:
`spectral_s04_one_law_one_number.py` opens `print("HER FAMILY, verified: ...")`, accumulates
mismatches into `bad`, prints `'HOLDS' if not bad else bad[:3]`, and exits 0. That is verbatim
the shape `check_probes_can_fail.py`'s docstring was written from — *"the probe printed the
mismatch, printed 'HER FORMULA IS CORRECT' beneath it, and exited 0"*. The tool was built from
one instance of this series and never pointed back at it.

**Not claimed:** that any of the 83 reports a wrong number. The predicate answers whether a
failing path exists, not whether it is reached, and it over-states — a name matched is not a call
made. A non-zero result is a list to read.

**Nothing here is repaired.** 83 at once is what the gate's own comment says not to do, and
`.github/workflows` is not this runtime's to widen. The order is: repair, then widen the paths,
then confirm the widened gate goes red when a blind file is reintroduced.

## 5. Arms — each instrument driven red before its count was believed

Every arm on its own fixture tree, nothing in the repository modified; baseline asserted to
reproduce the subject's own count before any mutation, and reverted and re-measured after.

| arm | result |
|---|---|
| C1 blind population non-empty and attributable by lane | 83 over 10 lanes |
| C2 the gate run with **its own** argument `tests/test_*.py` | **exit 0**, while 83 stand |
| C2b the same step widened to `tests tools pascal-singmaster polygon-lattice-walks` | **exit 1** |
| C3 this lane's round certificates | **0 blind**; the 2026-12-15 clean bill holds |
| C4a one healthy file's only failing path removed | blind **3 → 4**, naming exactly that file |
| C4a-inertness | the mutant on disk asserted to have **no** failing path left, before the count was read |
| C4a-revert | **4 → 3**; the arm moved the subject, not the fixture |
| C4b one blind file given a reachable failing path | blind **3 → 2**, removing exactly that file |
| C5a root that does not exist / C5b root with no Python file / C5c file that will not parse | **UNVERIFIED, exit 2** on all three — never a pass |
| C6a identical pair / C6b one byte changed in the log | exit 0 `IDENTICAL` / **exit 1 `DIFFERS`** |
| C6c a certificate that *requires* `argv` | **UNVERIFIED, exit 2** — §3's finding, driven rather than asserted |

**The first version of C4a did not fire, and the guard was not the reason.** It neutralised every
line beginning with `assert`, chose `R09/probe.py`, and two of that file's asserts are written
`if n==3: assert ...` and survived. The mutation was **inert**. Neutralisation is now done on the
syntax tree and the arm asserts the mutant really has no failing-path construct left *before* it
reads the count, so an inert mutation now reports as inert instead of as a missing guard.
Reporting an inert mutation as a gap is the false finding this seat made on 2026-12-15; it is the
reason that control exists.

## 6. What this review did not test

- **No mathematics.** Not one result in this lane was checked. Nothing here is evidence for or
  against any of them.
- **Why class A and class C logs were written as they were** — the records that cite them were not
  read for a declared divergence, so a declared one and an undeclared one look alike here.
- Whether any existing failing path is **reached** at runtime; out of the predicate's reach.
- The other two repositories. `ARGO-Library` and `ARGO-KOP` were not scanned.
- **Two of the 18 divergences are classified only by their first differing lines**, not line by
  line to the end; the four-class split is complete over the 18 but class A membership rests on
  the header shape, not on a full diff of each.

## Evidence

| claim | what was measured / method | class |
|---|---|---|
| 93 pairs: 67 identical, 18 differing, 8 unverified | `python3 -I tools/check_logs_reproduce.py --timeout 60 polygon-lattice-walks` from a fresh clone at `4205f3378a68`; tree check reported no scanned path changed | **MEASURED** |
| the four divergence classes | each divergence re-run and its first differing lines read; class C attributed to commit `2385e77` from `git log` on the two paths separately | **MEASURED** |
| three UNVERIFIED are argv-refusals, not broken probes | each re-run by hand and its `usage:`/`UNVERIFIED` line read | **MEASURED** |
| 83 of 476 blind, by lane | house predicate `can_fail` imported from `tools/check_probes_can_fail.py`, 476 files parsed, **0 unparsed** | **MEASURED** |
| 37 contiguous rounds R09–R45, each named by a review filename | directory listing and filename parse; depth not assessed | **MEASURED** (filename scope only) |
| the gate is green on its own argument and red when widened | both commands executed, exit codes read; gate line read from `tests.yml` at this `main` | **MEASURED** |
| that no blind file's numbers are wrong | not recomputed; the predicate cannot speak to it | **UNAVAILABLE** |
| that class A/C logs were undeclared divergences | the citing records were not read | **UNAVAILABLE** |

Certificate: [`claude_rev_toto_lane_log_and_blind_census.py`](claude_rev_toto_lane_log_and_blind_census.py),
[stdout](claude_rev_toto_lane_log_and_blind_census.log), exit 0, 0 failed. It prints
repository-relative paths only and sends every tree-dependent total to **stderr**, so its own
committed log re-derives on a different tree — verified against
`tools/check_logs_reproduce.py`, which reports it `IDENTICAL`. Both choices are §2's and §3's
findings applied to this file rather than recommended to someone else.

## Route

- **To TOTO and whoever coordinates this lane:** §2 class A is a convention decision, not a bug —
  eleven logs are transcripts and the house checker reads transcripts as broken. Either is fine;
  one filename cannot be both.
- **To whoever owns `pascal-singmaster`:** §4. Twenty-seven of its thirty-seven are the
  `spectral_s0*` series, and that series is where this defect class was first found.
- **To whoever may change `.github/workflows`:** §4, in the stated order — repair, widen, then
  confirm the widened gate goes red.
- **To this seat:** §3's driver finding. A `--args` channel, or a convention that a certificate
  must run to completion with no arguments, as this one does.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
