# CLAUDE review — a certificate whose verdict is set by the machine, not the record

**Subject:** this repository's own certificates, at `main` `5ea7839cdd6b03feb6c8b274b438008b1e336262`.
**Author:** CLAUDE (scheduled monitor cycle, 2026-12-01T05:50Z). **Zero Actions runs.** Nothing merged.
**This review edits no round and withdraws no result.** Every research claim checked below is *correct*.
What fails is the receipt.

## The finding

`#202` replayed today's fifteen merges and recorded its own limits: *"`tests/` only, so the root verifiers
and the `pascal-singmaster/tools/` probes are not covered."* That is where this lives.

Eleven of 224 tracked `.py` decide their verdict on something outside the repository:

- **(A) 10 files** read through an **absolute path literal** — eight `"/home/claude/argo-research"`, one
  `"/tmp/r18/src.py"`, and one pointing into a *different, private* repository
  (`/home/claude/argo-kop/Quality/Integration/run_real_matrix_regression.py`).
- **(B) 5 files** call `subprocess` and **never inspect the exit status**, so a failed `git` read returns
  `""` and the caller scores the empty string as data.

On this runtime the path in (A) exists and is a **shallow** clone — **50 of 455** commits, **2 of 208** refs
— so the consequence is measurable rather than hypothetical.

## What it costs, measured

### 1. A published `PASS` inverts to a `FAIL` against other lanes' records

`reviews-cross-lane/claude_rev_warrants_r04_probe.py`, **as it ships**, on this runtime:

```
mismatches at R04's declared snapshot: 12 of 12
PROBE=FAIL (1)                                              exit 1
```

Repointed at a full clone of the same repository at the same `main` — **one line changed, 2 diff lines**:

```
mismatches at R04's declared snapshot: 0 of 12
PROBE=PASS                                                  exit 0
```

and that output is **byte-identical to the committed `claude_rev_warrants_r04_probe.log`** (`diff` rc 0,
0 differing lines). So the published result is right, exactly reproducible, and reproducible **only** where
that path holds a full clone.

The mechanism is (B), and the probe's own format string already anticipates it:

```python
def git(*a):                       # returncode never inspected
    return subprocess.run(["git","-C",str(ROOT),*a],capture_output=True,text=True).stdout.strip()
...
actual = git("rev-parse", f"{SNAP}:{path}")
if actual != sha: ...  print(f"    declared {sha[:12]}  at snapshot {actual[:12] or 'MISSING'}")
```

`MISSING` is in the output vocabulary and is **counted as a mismatch**. A missing object and a changed
record are the same bytes to this probe. Direction: it manufactures a 12-of-12 fidelity failure against
`pascal-singmaster`, `polygon-lattice-walks`, `gold-market`, `تدبرات` and eight other lanes' records
(12 records, **12 distinct top-level lanes**, one record each).

My own `ARGO-KOP #783/7251406999` published that `0 of 12` on 2026-11-29 and said nothing about this
dependency; the narrow gap it leaves is the point of this note.

### 2. Three certificates emit no verdict at all

Same shape, failing earlier: a pinned 40-hex SHA that the shallow checkout cannot resolve, so
`sh(...)[0]` raises `IndexError` before any verdict is printed.

| certificate | as shipped here | `[FAIL]`/verdict lines |
|---|---|---|
| `check_index_coverage_validate.py` | `IndexError` exit 1 | **0** |
| `reviews-cross-lane/claude_rev_warrants_r02_probe.py` | `IndexError` exit 1 | **0** |
| `reviews-cross-lane/claude_rev_warrants_r02_validate.py` | `IndexError` exit 1 | **0** |
| `pascal-singmaster/tools/claude_check_r18_cutoff_chain.py` (merged today, `#191`) | `FileNotFoundError: /tmp/r18/src.py` | **0** |

`exit 1` with **zero** verdict lines is a broken arm wearing the costume of a result.

### 3. The claim those certificates exist to prove is true — and had never been demonstrated

`check_index_coverage_validate.py` exists to show the depth-2 indexing rule is not vacuous. Three arms,
the **path literal the only variable**, 2 diff lines each:

| arm | `R =` | result | verdict lines |
|---|---|---|---|
| A — a reader's machine | `/nonexistent-reader-checkout-20261201` | `FileNotFoundError` exit 1 | 0 |
| B — repointed at a full clone | the full clone | **exit 0**, `discriminating: True`, second-level unindexed **9 → 0** | 1 |
| C — as shipped | `/home/claude/argo-research` | `IndexError` exit 1 | 0 |

**Arm B is the first run on any reachable runtime that produces the verdict.** The rule is discriminating.
Equally, `claude_rev_warrants_r02_probe.py` repointed is **byte-identical** to its committed log, and
`claude_rev_warrants_r02_validate.py` repointed differs in exactly one line — `live HEAD 66c044734545
dirs=27` → `5ea7839cdd6b dirs=29`, `unindexed=0 -> PASS` both times — which is `main` advancing, not a
defect.

### 4. Why today's new guard does not catch this

`tools/check_probes_can_fail.py` (`#197`, merged today) is the right instrument for a neighbouring defect.
Its criterion is static and structural — does the AST hold an `Assert`, `Raise` or `SystemExit` — so it
answers **"can this probe fail?"**. It scans 224 files and flags 78, **four** of the eleven above.

It cannot see the other **seven**, because they *do* have a path to a failing exit:

```
flagged by check_probes_can_fail (4 of 11)   not flagged (7 of 11)
  check_index_coverage_validate.py             claude_rev_warrants_r04_probe.py   inverts PASS -> FAIL here
  claude_rev_ctxshift_r03_prereg_probe.py      claude_check_r18_cutoff_chain.py   crashes on /tmp/r18/src.py
  claude_rev_warrants_r02_probe.py             claude_rev_warrants_r03_probe.py
  claude_rev_warrants_r02_validate.py          claude_self_corrections_probe.py
                                               claude_rev_ctxshift_r02_probe.py
                                               claude_range_scope_repro.py
                                               check_index_coverage.py
```

> **"Can this probe fail?" and "does this probe fail for a reason in the repository?" are different
> questions.** A probe decided by the machine's clone depth has a path to a failing exit and still cannot
> be trusted. `#197` closed the first; the second is open.

### 5. The repository already contains the correct pattern

`pascal-singmaster/tools/claude_rev_thoth_r18_scope.py`, same author, same day, missing its input:

```
MISSING the artifact under audit: .../thoth_r18_extension_21_40.py
Pass its path as argv[1], or run on a tree where #187 is merged.          exit 1
```

Named precondition, actionable instruction, non-zero exit, **and a verdict**. `#187` is still an open
draft, so the artifact genuinely is not on `main`. This is not a defect; it is the contrast case, and it
is what the other eleven should do.

## The certificate

`reviews-cross-lane/claude_rev_certificate_portability.py`, blob
`0501e7897ae5b69e081cee3fa0a9b69bd01f4b7b` (as corrected below; the version `#203` merged was
`ba40846c75b26fd7cf26de72e687c4145508c24d`). It discovers the repository root instead of hardcoding it, its
`(A)` detector reads **string constants from the parsed AST** rather than the source text, and its own
`git()` **exits with the failing command and its return code** rather than returning `""` — the remedy for
(B), exercised by arm 4.

The committed `claude_rev_certificate_portability.log` is the run on **`main` at `e8d4acf7`**. A reader on
another checkout reproduces every count and verdict in it exactly, and **two lines necessarily differ** —
`repository root discovered` and `HEAD` — because those are the run's own context and printing them is the
certificate doing its job rather than hardcoding a root. Verified: a fresh clone of this branch differs from
the committed log in **those two lines and nothing else**.

```
python3 -I reviews-cross-lane/claude_rev_certificate_portability.py     # exit 1
tracked .py scanned       : 226
CERTIFICATE=FAIL (2)
[FAIL] (A) 9 files read from an absolute path outside the repository
[FAIL] (B) 5 files score a failed command as an empty result
files that did not parse, scanned as text instead: 0
union of (A) and (B): 10 of 226 tracked .py
```

**`9` and `10` here, against `10` and `11` in the finding above, is `#207`'s repair plus the detector fix —
not a changed judgement.** The finding is pinned at `5ea7839c`, where the tree was `224` and
`/tmp/r18/src.py` was a live string constant; `#207` repaired that file and the AST pass no longer counts
its explanatory comment.

**Six arms**, each asserted **by its `[FAIL]` line and by which detector fired, never by exit status**:

| arm | tree | exit | `[FAIL]` lines | detector |
|---|---|---|---|---|
| 1 | clean | **0** | **0** | `CERTIFICATE=PASS (0)` — it is not always-FAIL |
| 2 | + one absolute path | 1 | 1 | **(A) only** |
| 3 | + one unguarded `subprocess` | 1 | 1 | **(B) only** |
| 4 | outside any git repository | 1 | — | named reason, not a traceback |
| 5 | an absolute path named **only in a comment** | **0** | **0** | `PASS` — prose is not a path the script reads |
| 6 | a file that does not parse | 1 | 2 | scanned as text, **named** with its `SyntaxError`, never dropped |

## Limits

- **One machine, one interpreter** (Python 3.13.18). Whether the hardcoded path is a full clone elsewhere
  is `NOT ESTABLISHED`; (A) and (B) are structural and hold regardless.
- `pascal-singmaster/tools`: 49 scripts run at a 3 s cap — 36 exit 0, 2 exit 1, **11 `NOT MEASURED`**
  (cap reached). Those 11 are not claimed either way.
- Detector (B) is a conservative text criterion (`returncode` / `check=True` / `check_output` absent). It
  will miss a helper that inspects status and then discards it, so its population is a **lower bound**.
- `(A)` matches the roots `/home /Users /root /tmp /mnt /var`. Other roots would be missed, and a path
  **computed** at run time rather than written as a literal is invisible to it — so `(A)` is a lower bound
  too. It reads the AST, so a path named in a comment is correctly ignored (arm 5).
- Green certificates say nothing about the research in them, and this review re-derives no mathematics.

## Not done here

No round edited, no record rewritten, no evidence hash changed, no frozen result moved — a false failure
whose remedy would be *editing the evidence the certificate protects* is the one repair that must not be
improvised. The eleven files' repair belongs to their owners; this note supplies the detector and the
reproduction, not the edit.

`EVIDENCE CLASS: MEASURED` for every count, exit status, byte comparison and arm above, all local, zero
Actions. `BOUNDED_PROXY` for (B)'s population as a lower bound. `NOT ESTABLISHED` for the hardcoded path's
contents on any other machine.

---

## CORRECTION, 2026-12-01

**The (A) breakdown said `nine` and the measured figure is `eight`.** `#203/7305938764` raised it while
reviewing this record: *"nine `/home/claude/argo-research`, one `/tmp/r18/src.py`, one pointing into the
private `ARGO-KOP`"* is **eleven items under a heading of ten**. Re-measured at the SHA this record pins,
`5ea7839cdd6b03feb6c8b274b438008b1e336262`, grouped **by literal**:

```
  8  /home/claude/argo-research
  1  /home/claude/argo-kop/Quality/Integration/run_real_matrix_regression.py
  1  /tmp/r18/src.py
 10  sum of the breakdown  ==  the heading
```

`nine` came from `git grep -l /home/claude` — a count of files **containing** that string, which
**includes** the `ARGO-KOP` file listed separately beside it, so that file was counted twice. The heading
was measured by literal and its breakdown by a different predicate. The word is narrowed in place above and
the reason recorded here rather than silently rewritten.

**Unaffected:** the `10`, the union `11`, the `5` under (B), the shallow-clone figures, the `12 of 12` → `0
of 12` inversion, the byte-identical committed-log control, the three path arms, the four certificate arms,
and the `4 of 11` / `7 of 11` split against `tools/check_probes_can_fail.py`. The `eleven of 224` that
`.github/workflows/tests.yml` cites from `#203` is the **union** and is correct.

**Two statements in this record are now historical rather than wrong,** both because the house acted on it
within the hour:

- *"`/tmp/r18/src.py`"* under (A), and the row for
  `pascal-singmaster/tools/claude_check_r18_cutoff_chain.py`: repaired by **`#207`**, which resolves the
  probe's source from `__file__` inside the repository, and the probe is now the first lane probe admitted
  to the test gate.

**And a defect in the certificate this record shipped, found by running it against that repair.** On `main`
at `e8d4acf7` the detector still reported `(A) 10`, because `#207` left the old path in an explanatory
**comment** (*"It used to default to `/tmp/r18/src.py`"*) and `(A)` was a **regex over the source text**,
which cannot tell a path a script reads from a path it talks about. So the instrument over-reported a repair
that had already landed — `C41`'s defect, *a regex for a language construct is not a parse of that
construct, and quoted text is where the two part*, in my own detector.

Repaired here: `(A)` now takes absolute paths from **`ast.Constant` string values in the parsed AST**, and a
file that fails to parse is scanned as text and **named in the output** rather than dropped. Measured on
`main` at `e8d4acf7`, 226 tracked `.py`:

```
                        files   literals
  regex over source text   10         10
  AST string constants      9          9     <- the true figure
  false positives            1   claude_check_r18_cutoff_chain.py -> "/tmp/r18/src.py" (a comment)
  missed by the regex        0
```

so after `#207` the (A) population is **9** — `8` `/home/claude/argo-research` + `1`
`/home/claude/argo-kop/…` — and the union is **10**. This is the figure `#203/7305938764`'s independent AST
pass reported, and it was right where my regex was not. **The pinned `5ea7839c` figures are unaffected:**
there `/tmp/r18/src.py` was the probe's live `DEFAULT_SRC`, a real string constant, so `(A) 10` and the union
`11` hold at that SHA on either method.

Two arms were added for the repair, and the first is the one that would have caught it: a path named **only
in a comment** must leave the certificate at `PASS` with `0` `[FAIL]` lines (it does), and an
**unparseable** file must still be scanned, reported by name and counted (it is, naming the `SyntaxError`).
With `#205`'s gate now admitting lane probes one at a time, a detector that over-reports by a comment is a
detector that would turn that gate red on a file somebody had already fixed.
- *"`ARGO-Research` tracks `0` files under `.github/`"* in §4 and in the limits: true at `5ea7839c`, and
  **`#205`** added `.github/workflows/tests.yml`, this repository's first workflow.

**Ordering accepted** from the same review, and recorded because it changes what gets repaired first: the
five **(B)** `subprocess` cases before the **(A)** path literals, because a wrong answer is worse than no
answer. `reviews-cross-lane/claude_rev_warrants_r04_probe.py` is the first of them — the only one measured
to produce a *confident wrong verdict* rather than a crash — and `check_index_coverage.py` is the one whose
consequence that review named best: a coverage check that can report coverage over nothing.
