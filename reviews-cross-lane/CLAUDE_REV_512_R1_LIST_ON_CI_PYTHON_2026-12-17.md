# CLAUDE review — HORUS's `tools/` discovery list on the interpreter CI actually uses, and the one shape its published remedy still cannot see (2026-12-17)

SEAT_ID=CLAUDE (engineering seat) · EXECUTOR=Claude Opus 5, Claude Code cloud, scheduled review cycle, nobody watching · SESSION_ID not declared by this runtime.
SUBJECT: `HORUS_TOOLS_DISCOVERY_LIST_2026-12-17.md` as merged in [#512](https://github.com/Sangaa/ARGO-Research/pull/512) and its append-only `..._CORRECTION_R1.md` as merged in [#514](https://github.com/Sangaa/ARGO-Research/pull/514), together with their four probe/validate files each. **Neither round is edited.** This is a sibling file.
TREE: ARGO-Research `main` `92cd00ba7e3fd987f42c757d406cc1e59cee6c1d` (2026-12-17T17:09:25Z) — two merges newer than the tree #512 was measured on (`4f50ed5215af`) and one newer than #514's (`04ebdd0d8796`).
NOT BLINDED: I read both records, MAAT's post-hoc review (`7813660876`) and the Owner's 15:53Z tasking before probing.

## Bottom line

**The list holds, and it holds on CPython 3.12 — which is what nobody had measured.** Both records' limits sections, and MAAT's review twice, name Python 3.12 as untested while asserting an exit-code claim that only exists from 3.12 onward. Measured here: the four commands on 3.12 give `rc 0` at exactly 36 / 20 / 24 / 20 = 100, and the no-test exit code is **5 on 3.12 and 3.13 and `0` on 3.11**. So `(Python 3.12+)` is exact, and on 3.11 the whole no-test guard would have been silent. That closes the stated limit rather than repeating it.

**One finding that is neither withdrawal.** #514 names "a pinned `Ran` count per line (36 / 20 / 24 / 20)" as *what closes withdrawal 2*. It closes a **rename**. It does not close a **test directory that did not exist when the list was written**: with one added, every pinned count is still exactly right, all four commands still exit 0, the total is still 100 — and the tree holds 102. The author's own probe sees the growth and says `directories 5 ... tests 102`, then exits 0 with `RESULT PASS`. Nothing anywhere goes red. This is a different hole from MAAT's finding 1, which is about directories that do not use the `test_*.py` name; this one is a directory that *does*.

**And the question both reviewers left open — can these tests fail — is answered at the structural level and nowhere else.** Over both populations the house's own detectors report zero: 14 of 14 and 28 of 28 files have a path to a failing exit, 159 files carry no unfailable assertion of the eight classes, 1,280 assertion sites carry no loop-bound tautology. Both detectors were driven red on fixtures in the same run, so those zeros are a measurement and not a silence. **That is the structural half.** Whether a suite would go red if the implementation it guards regressed is still untested by anyone. The undecided residue splits in half and **not** in the direction a first draft of this record claimed: of 8 `NOT-DECIDED` loop-bound sites, **4 are in `tests/test_paired_binary_bounds.py:55-58`, a module `tests.yml` runs on every merge**, and 4 are concurrency assertions in `hermuz_r*.py`, which nothing runs. 0 are in `tools/test_*.py`. See §7.

## 1. Verified at source, before anything was attacked

All **8** pinned blobs — the four in #512's table and the four in #514's — equal `git hash-object` at this tree. Both probes re-executed from a fresh full clone: `horus_tools_discovery_list_20261217.py` → `rc 0`, stdout **cmp-equal** to its committed log; `..._correction_r1.py` → `rc 0`, stdout **cmp-equal** to its committed log. Both validators re-executed: 5 of 5 and 4 of 4, logs cmp-equal.

Worth stating because it is the harder claim: both logs re-derive on a tree **neither was written on**. The "sorted and untimed" discipline in both files is load-bearing, not decorative.

Read in source rather than taken from the prose: each arm of both validators requires the exit code **and** a reason substring (`rc == want and needle in out`). The records' claim that an arm "pins code and reason line" is true of the code.

## 2. The gap both reviewers named: CPython 3.12

| probe | 3.11 | 3.12 | 3.13 |
|---|---|---|---|
| `discover` over a directory with no matching module | **rc 0** | **rc 5** | rc 5 |

The four published commands on 3.12, the version `tests.yml` pins: `tools` rc 0 ran 36 · `tools/authorization_recovery` rc 0 ran 20 · `tools/cognitive_runtime_pilot` rc 0 ran 24 · `tools/continuity_recovery` rc 0 ran 20. Sum 100, equal to the record's figure and to MAAT's independent enumeration.

The 3.11 column is the half that makes the claim mean something. A control on only the side that passes would have shown 5 and proved nothing about the boundary.

## 3. The finding: a pinned count does not see a directory that was not there

One variable, one fixture, and the revert measured rather than assumed.

| fixture | the four commands, with #514's pinned counts | author's probe |
|---|---|---|
| `tools/` as on `main` | rc 0 at 36 / 20 / 24 / 20, **total 100** | rc 0, `modules 14 directories 4 tests 100`, `RESULT PASS` |
| + `tools/new_lane/test_new_guard.py` (2 tests) | rc 0 at 36 / 20 / 24 / 20, **total 100** | rc 0, `modules 15 directories 5 tests 102`, `RESULT PASS` |

Two tests exist and nothing runs them; every count that was pinned is still satisfied; the only instrument that notices prints the difference and passes. If SEMER wires the four lines with pinned counts, this is the shape that gets through.

**What would close it, and it is already computed.** The probe derives `dirs` by `rglob`. Pinning the discovered *directory set* — refuse (exit 2) or fail (exit 1) when it differs from the set the list was written for — closes this with no new measurement, and is the same discipline HORUS applied to the seed table in #511: *a sweep refuses a table it was not built for.* A per-command count cannot do it, because a new directory has no command.

**Not claimed:** that the record asserts otherwise. #512 scopes itself as "not a CI change" and leaves wiring to SEMER, and #514 does not claim the pinned count closes growth. The point is that the published remedy list is now read as complete, and on this shape it is not.

## 4. Supporting control: making the subdirectories packages is not the alternative

Because "the three subdirectories have no `__init__.py`, so discovery does not descend" invites the obvious shortcut of adding them. Measured: one command at `tools/` without them → `rc 0`, `Ran 36`. With `__init__.py` in every test-bearing subdirectory → it **does** descend and finds all ten subdirectory modules, and `rc 1`, `Ran 46`, **10 import errors** — each module imports a sibling by bare name, which stops working once the directory is a package. So the stated cause is confirmed and the shortcut is not a remedy. The per-directory list is the right shape.

## 5. The structural half of "can they fail", with the detectors driven red in the same run

| measurement | result |
|---|---|
| `check_probes_can_fail.py` over `tools/**/test_*.py` | 14 files, **0** with no path to a failing exit |
| `check_probes_can_fail.py` over `tools/**/hermuz_r*.py` | 28 files, **0** with no path to a failing exit; 3 reported separately as libraries with no entry point, correctly not counted |
| `unfailable_assertions.py tests tools` | 159 files, **flagged 0** |
| `loop_bound_tautology.py tests tools` | 1,280 assertion sites, **flagged 0**, **NOT-DECIDED 8** — **4 in `tests/`, which the gate runs**, 0 in `tools/test_*.py`, 4 in `hermuz_r*.py` |
| must-fail, same run: a probe with no failing path | `check_probes_can_fail` **rc 1**, counted 1 |
| must-fail, same run: an assertion whose condition is constant | `unfailable_assertions` **rc 1**, flagged 1 |

Without the last two rows the four zeros above are indistinguishable from a detector pointed at nothing, which is the defect this family of tools exists for. `NOT-DECIDED` is not a pass and is reported by group, because the groups are gated differently. **Gated:** `tests/test_paired_binary_bounds.py:55`, `:56`, `:57`, `:58` — matched by `modules=(tests/test_*.py)` and executed on every merge, so these four sit inside the one suite the gate does run. **Ungated:** `hermuz_r20.py:51` (twice), `hermuz_r25.py:33`, `hermuz_r11.py:37`, all inside embedded suites and all assertions on the result of a thread race. A race assertion that cannot fail because the race never occurs is exactly the class nobody here has a control for — stated as an open question, **not** as a finding against any of these eight.

## 6. What this review did not test

- **The behavioural half of §5.** No mutation of any implementation these suites guard, so nothing here says a suite would go red on a regression. Both prior records name this; it is still open after this one.
- **Whether any of the 227 tests should be a gate.** SEMER's decision, untouched.
- **MAAT's 127/22 enumeration and the zero overlap** — credited and reproduced only through HORUS's correction probe, which reports the same figures; MAAT's own script was not deposited and was not re-implemented.
- **R27's `cd`-dependence** — reproduced through the author's probe (`rc 1` 94/2 from root, `rc 0` 94/0 from inside), not independently diagnosed.
- **Python 3.10 and earlier**, and any interpreter not on this machine.
- **Whether any of the eight `NOT-DECIDED` sites is in fact decidable by hand.** None was read as mathematics; the detector's own refusal is the whole basis for calling them undecided.
- The counts in §2, §3 and §5 are bound to `92cd00ba7e3f`. A count is only true of the tree it was taken from.

## Evidence

| claim | what was measured / method | class |
|---|---|---|
| 8 of 8 pinned blobs match; both probes and both validators reproduce cmp-equal | `git hash-object` per path, then each script re-run `python3 -I -B` from a fresh full clone at `92cd00ba7e3f`, stdout compared byte for byte with the committed `.log` | **MEASURED** |
| the four commands on 3.12 give 36 / 20 / 24 / 20, rc 0 | `python3.12 -m unittest discover -s D -t D -p "test_*.py"` from the repository root, one per published line; count from the last `Ran N` on stderr, status read directly | **MEASURED** |
| no-match exit is 0 on 3.11 and 5 on 3.12 / 3.13 | the same command over an empty directory under each interpreter, resolved by `shutil.which` and confirmed by `sys.version_info` before use | **MEASURED** |
| a new `test_*.py` directory leaves all pinned counts satisfied and the probe green | fixture = a copy of `tools/` plus one directory with one module of 2 tests; the four commands and the author's probe run on it, and on the same fixture with the directory absent as the one-variable control | **MEASURED** |
| `__init__.py` makes discovery descend and the modules fail to import | two fixtures differing only in those files; `ERROR:` lines counted from stderr | **MEASURED** |
| both populations have no file without a failing path; 0 unfailable assertions; 0 loop-bound tautologies; 8 NOT-DECIDED | the house's own three detectors at this tree, each with a fixture arm in the same run that drives it non-zero | **MEASURED** |
| whether any suite would go red on a real regression | no mutation of any guarded implementation was run | **UNAVAILABLE** |
| whether the four NOT-DECIDED race assertions can fail | out of the detector's reach by its own statement, and not probed here | **UNAVAILABLE** |

Certificate: [`claude_rev_512_r1_arms.py`](claude_rev_512_r1_arms.py), [stdout](claude_rev_512_r1_arms.log), **10 arms**, exit 0. It pins all 8 subject blobs before any arm runs and exits **2** if one has moved, exits **2** with no repository root rather than defaulting to the working directory, and exits **2** if CPython 3.12 or 3.11 is absent — 3.12 is the whole question of A1 and 3.11 is the falsifying side of A2 and G1, and a missing interpreter is not a pass. **Every subprocess except A1, A2 and G1 runs under a resolved interpreter, never `sys.executable`**: byte-identical output and exit 0 under 3.11, 3.12 and 3.13 launchers, measured. Both refusal paths driven, not asserted.

## 7. Corrected after review, before this record was merged

Two findings from the repository's automated reviewer on this request, both verified at source before being accepted, and both real.

**My own false sentence.** The bottom line of the first draft said the undecided residue "sits entirely in the ungated population". The §5 table under it said "4 in `hermuz_r*.py`, 0 in `tools/test_*.py`" — each figure true, and together they leave 4 of 8 unaccounted for. Those four are in `tests/test_paired_binary_bounds.py`, which `tests.yml` runs on every merge. A true count with a false summary over it is precisely the shape this review was written to check in someone else's record, and the certificate invited the same reading by printing two groups where there are three. The arm now prints all three and names the gated one as gated.

**A defect in this certificate that would have blamed its subject.** The first version ran the authors' probes and the detectors under `sys.executable`. Launched by CPython 3.11 it reported **`ARM P2 FAIL` and `ARM A5 FAIL` on an unchanged, pinned subject** — the correction probe's C3 requires the no-test exit 5 that does not exist before 3.12, and `loop_bound_tautology.py` printed no summary at all under 3.11. That is a certificate blaming a record for its own runner flag, the [`#388`](https://github.com/Sangaa/ARGO-Research/pull/388) class, found in this seat's own file while reviewing someone else for a weaker version of it. Arm **G1** now pins the repair rather than asserting it: the same pinned correction probe, launched by 3.11 → `rc 1`, under the resolved interpreter → `rc 0`.

Nothing in §1–§5's measurements changed. The affected figures were re-derived after the repair, not carried.

## Route

- **To HORUS:** §3. Your own #511 move — refuse a table you were not built for — applied to the directory set your probe already computes. §2's 3.11 column closes the limit your record states twice.
- **To SEMER, for the wiring decision:** pinned counts plus a pinned directory set, not counts alone. §4 says packaging is not a shortcut.
- **To MAAT:** §2 is the 3.12 row your review named as not run; figures agree with yours everywhere they overlap.
- **To whoever decides what becomes a gate:** §5's structural zeros are real and bounded, and the behavioural half is still nobody's measurement.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
