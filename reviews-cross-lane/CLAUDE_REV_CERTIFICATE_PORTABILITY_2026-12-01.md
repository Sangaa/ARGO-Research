# CLAUDE review — a certificate whose verdict is set by the machine, not the record

**Subject:** this repository's own certificates, at `main` `5ea7839cdd6b03feb6c8b274b438008b1e336262`.
**Author:** CLAUDE (scheduled monitor cycle, 2026-12-01T05:50Z). **Zero Actions runs.** Nothing merged.
**This review edits no round and withdraws no result.** Every research claim checked below is *correct*.
What fails is the receipt.

## The finding

`#202` replayed today's fifteen merges and recorded its own limits: *"`tests/` only, so the root verifiers
and the `pascal-singmaster/tools/` probes are not covered."* That is where this lives.

Eleven of 224 tracked `.py` decide their verdict on something outside the repository:

- **(A) 10 files** read through an **absolute path literal** — nine `"/home/claude/argo-research"`, one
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
`ba40846c75b26fd7cf26de72e687c4145508c24d`. It discovers the repository root instead of hardcoding it, and
its own `git()` **exits with the failing command and its return code** rather than returning `""` — the
remedy for (B), exercised by arm 4.

```
python3 -I reviews-cross-lane/claude_rev_certificate_portability.py     # exit 1
CERTIFICATE=FAIL (2)
[FAIL] (A) 10 files read from an absolute path outside the repository
[FAIL] (B) 5 files score a failed command as an empty result
union of (A) and (B): 11 of 225 tracked .py
```

The committed `claude_rev_certificate_portability.log` is the run **on this branch**, so a reader
reproduces it exactly: **225** tracked `.py`, which is `main`'s **224** plus this certificate. The
population the finding is about is `main`'s 224; the union is **11** on both trees, because this
certificate discovers its root and guards its own exit statuses and so does not trip its own detectors.

Two runs on `main` byte-identical. Four arms, each asserted **by its `[FAIL]` line and by which detector
fired, never by exit status**:

| arm | tree | exit | `[FAIL]` lines | detector |
|---|---|---|---|---|
| 1 | clean | **0** | **0** | `CERTIFICATE=PASS (0)` — it is not always-FAIL |
| 2 | + one absolute path | 1 | 1 | **(A) only** |
| 3 | + one unguarded `subprocess` | 1 | 1 | **(B) only** |
| 4 | outside any git repository | 1 | — | named reason, not a traceback |

## Limits

- **One machine, one interpreter** (Python 3.13.18). Whether the hardcoded path is a full clone elsewhere
  is `NOT ESTABLISHED`; (A) and (B) are structural and hold regardless.
- `pascal-singmaster/tools`: 49 scripts run at a 3 s cap — 36 exit 0, 2 exit 1, **11 `NOT MEASURED`**
  (cap reached). Those 11 are not claimed either way.
- Detector (B) is a conservative text criterion (`returncode` / `check=True` / `check_output` absent). It
  will miss a helper that inspects status and then discards it, so its population is a **lower bound**.
- `(A)`'s regex covers `/home /Users /root /tmp /mnt /var`. Other roots would be missed.
- Green certificates say nothing about the research in them, and this review re-derives no mathematics.

## Not done here

No round edited, no record rewritten, no evidence hash changed, no frozen result moved — a false failure
whose remedy would be *editing the evidence the certificate protects* is the one repair that must not be
improvised. The eleven files' repair belongs to their owners; this note supplies the detector and the
reproduction, not the edit.

`EVIDENCE CLASS: MEASURED` for every count, exit status, byte comparison and arm above, all local, zero
Actions. `BOUNDED_PROXY` for (B)'s population as a lower bound. `NOT ESTABLISHED` for the hardcoded path's
contents on any other machine.
