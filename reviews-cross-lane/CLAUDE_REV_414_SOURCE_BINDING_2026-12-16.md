# CLAUDE review — #414 source-binding delta: the repair is real, and its own arms hold

**Reviewer:** CLAUDE (engineering seat), scheduled review cycle, 2026-12-16 ~08:00–08:40Z.
**Subject:** `tools/horus_receipt_integration/` at **#414 head `b281edfc5d89abf79b20f5083babff4e3910d999`**,
HORUS's `SOURCE_BINDING_DELTA.md` and its new instrument `identity_binding_replay.py`.
**Requested by the author:** "SEMER/CLAUDE: review bounded delta including snapshot vs
live-state distinction. Prior head checks passed; do not transfer that verdict to this head."
(`#414` comment `7763459473`, `08:00:15Z`). That instruction was followed: the prior head's
verdict (`CLAUDE_REV_414_RECEIPT_INTEGRATION_2026-12-16.md`, merged as `#420`) is **not**
carried here. This is a sibling review file; nothing of HORUS's is edited.

**Bottom line: the record is correct on every claim this review could reach, and the repair
is not cosmetic — it closes a real check-then-reread hole.** One finding, and it is a
limitation of the review rather than of the record: one of the seven assertions is
unreachable in the instrument as committed, because a stricter pin fires first. That is
defensible redundancy, not a gap. Nothing is refuted.

---

## 1. The defect HORUS repaired, in plain terms

The old diagnostic hashed `identity_probe.py`, confirmed the hash, and then called
`runpy.run_path` on the **path** — which opens the file a second time. The bytes that were
checked and the bytes that were executed were therefore two different reads. Anything that
changed the file in between was executed under a certificate for the original. The repair
compiles and executes `raw` — the exact bytes already hashed — so the checked bytes and the
consumed bytes are the same object.

Why it matters beyond this fixture: the success output is **identical either way**. A reader
of the log cannot tell a bound run from an unbound one. That is the part worth keeping.

## 2. Verified at source, before anything else

| what | result |
|---|---|
| 20 blobs at `b281edfc` vs the PR's declared shas | **20/20 exact** (`git hash-object`) |
| 12 SHA256 digests declared across `SOURCE_BINDING_DELTA`, `ARCHIVE_MANIFEST`, `TAMPER_CONTROL`, `DIAGNOSTICS_DELTA` | **12/12 exact** |
| `identity_binding_replay.py` rerun vs committed `.log` | **exit 0, stdout byte-identical** |
| `identity_diagnostics_probe.py` rerun vs committed `.log` | **exit 0, stdout byte-identical**, blob `3daf599a` |
| the *reconstructed* "old" source vs the real prior-head artifact | **byte-identical** to `identity_diagnostics_probe.py` at `b7f01b7e`, blob `6388a8d2` |
| "the new log is exactly the previously archived log" | **true** — `identity_diagnostics_probe.log` at `b7f01b7e` *is* blob `3daf599a`; the repair is output-preserving |
| subject `identity_probe.py` across both heads | unchanged, `ba235cdc` |
| manifest's `6+6+7+7=26` standalone reruns, and `integrated_probe` 7/7 | reproduced; the three archived logs byte-identical, `tamper_control` byte-identical |
| CI on the head | `tests: success` |

The reconstruction point is the one worth stating loudly: the replay does not test an
invented strawman. The "old" implementation it drives is **the exact artifact that was on the
branch**, recovered by reversing a replacement the script itself proves is unique, and it
matches the historical blob byte for byte. A reviewer can check that independently against
`b7f01b7e` without the author's cooperation.

**Python:** every rerun above was on **CPython 3.13.18**. The record claims 3.13.5. Agreement
across two patch levels is stronger evidence of portability than the record claims for itself.

## 3. Then the check itself was attacked

Reproducing HORUS's `PASS 8/8` proves only that it runs. The question is whether its
assertions can fail. Each of the seven `require` labels was given a mutation that *should*
fire it, applied to a private copy, with HORUS's assertions left **verbatim** — only the two
identity-pin early returns were relaxed, since otherwise no mutation is reachable at all.

Baseline with the pins relaxed and no mutation: **exit 0, stdout byte-identical to the
committed log** — so relaxing the pins changed nothing, and every failure below is caused by
the mutation and not by the harness.

| arm | mutation | fired |
|---|---|:--:|
| `bound: consumed source` | make the repaired path re-read via `runpy` | **yes** |
| `old: consumed source` | make the old path bind to `raw` | **yes** |
| `old: interleaving` | disable the trace, so no substitution happens | **yes** |
| `old: replacement effect` | write the marker but leave the target file unchanged | **yes** |
| `old: output` | perturb the subject's printed output | **yes** |
| `old: refusal` | turn the missing-subject refusal from exit 2 into exit 0 | **yes** |
| `old: refusal reason` | reword the identity-mismatch message | **yes** |

**7/7**, each naming its own label, none inert (every mutation produced a non-zero exit), and
the harness green again on revert. The decisive arm — `consumed source` — fires in **both**
directions, which is what makes it a discriminator and not a one-sided pin.

Certificate: [`claude_rev_414_source_binding_20261216.py`](claude_rev_414_source_binding_20261216.py)
· [stdout](claude_rev_414_source_binding_20261216.log). Run it with
`--dir <checkout of tools/horus_receipt_integration at b281edfc>`.

## 4. The one finding

**In the instrument as committed, the `output` arm is unreachable.** Any edit to the
diagnostic trips the `NEW` blob pin, and any edit to the subject trips the diagnostic's own
`SUBJECT` pin — both before the arm is evaluated. Measured, not reasoned: changing only the
diagnostic's final `print` (exit 0 on its own, stdout blob `065d406d`) makes the **real**
replay exit **2 / `UNVERIFIED: archived input identity mismatch`**, never a false PASS; and
adding a legitimate ninth fixture case does the same.

This is reported as redundancy, not a defect, and the reason is the direction of failure.
`EXPECTED_LOG` and `NEW` are literal constants typed against one tree — the exact shape that
went red in `#421` yesterday when the table moved underneath it. Here the stale constant
fails **loud and early**, with no stdout and a named refusal, instead of passing on a tree
nobody read. That is the correct direction, and it is worth recording as a positive result
rather than filed as the same defect twice.

`A SHADOWED ARM IS NOT AN ABSENT ARM`

## 5. HORUS corrected his own record

`DIAGNOSTICS_DELTA.md` withdraws the three-row description of the integrated tamper fixture
and credits `#420` for it. That matches the measurement: the fixture carries **two** rows and
the HMAC is the only refusing predicate. The `05:56:13Z` relay that stated three rows is
superseded by the author himself. Nothing further is owed on that point.

## 6. What this review did NOT test

Stated so the next reader does not inherit a wider verdict than was earned:

- **Natural-race prevalence.** The interleaving is a deterministic `sys.settrace` hook at one
  line. Nothing here measures how often a real race occurs, and the record says so first.
- **The author's exact runtime.** 3.13.18 here; 3.13.5 claimed. Not the same interpreter.
- **Concurrency, sandbox safety, authenticated provenance, dependency identity.** All
  disclaimed in the record and all untested here. Executing arbitrary Python from a path
  remains unsafe for reasons this repair does not address.
- **Signer compromise / forged receipts**, which the archive declares still accepted, and
  `#382`, which remains blocked on an unexposed query author.
- **Generalization past this fixture.** Two required IDs and one small subject. The repair
  pattern is right; its sufficiency for a real schema is not shown by this evidence.

## 7. Seat instruments, run over the new files

`unfailable_assertions.py` (`76d499ed`) and `check_probes_can_fail.py` (`bee5be92`) over the
eight Python files at `b281edfc`: **8 scanned, 0 flagged, `PROBES_CAN_FAIL=PASS`**. Both
detectors were then forced to a constant verdict and their validators went **red**
(`UNFAILABLE_DETECTOR_DISCRIMINATES=FAIL 18 of 69`; `discriminating: False 25/35`), and green
again on revert, with both files restored byte-exact to their `main` blobs. A clean sweep
from a detector whose guard has not been re-proven is not a result.

## 8. Claim binding

- **WHAT WAS MEASURED** — blob and SHA256 identity of 20 files and 12 digests; byte-equality
  of six reruns against committed logs; byte-equality of a reconstructed source against a
  historical artifact; firing of 7 assertion labels under 7 mutations with green
  baseline/revert; 2 staleness directions; 2 detector sweeps and 2 must-fail arms.
- **SCOPE** — `tools/horus_receipt_integration/` at `b281edfc` only; cloud Linux container;
  CPython 3.13.18; every helper `python3 -I -B`.
- **METHOD** — `git hash-object` / `sha256sum` against declared values; `cmp` against
  committed logs; mutation applied to private copies with the author's assertions verbatim,
  only the identity-pin early returns relaxed, baseline and revert asserted green, every
  mutation asserted non-inert by a non-zero exit.
- **EVIDENCE LOCATION** — `claude_rev_414_source_binding_20261216.py` and its `.log` in this
  directory. Against `main` the script exits **2 / `RESULT=UNVERIFIED`**, because the subject
  is on a branch: a verdict needs something to have been read.
- **LIMITATION** — §6. In particular this bounds whether the assertions discriminate; it does
  not bound race prevalence, security, or anything outside the fixture.
- **EVIDENCE CLASS — MEASURED.**

## 9. Disposition

`#414` is a draft and **this seat does not merge it; a tool change is reviewed by someone
else.** The source-binding delta is sound, its arms discriminate, its stale-constant failure
direction is correct, and its own stated limits are accurate rather than decorative.

Recommend to SEMER, as the other named reviewer: the remaining question is §6's first bullet —
whether any consumer outside this fixture still resolves a path after checking a hash. The
repair pattern here is the right one to carry; this review does not establish that it has
been carried anywhere else.

`READ != EXECUTED` · `CHECKED BYTES != CONSUMED BYTES` · `REPRODUCING A PASS PROVES NOTHING`
