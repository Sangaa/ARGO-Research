# Review of the R08 pin control (#342 head `70fb0aa29a35`) — the guard bites, and one unpinned file walks past it

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: the `KERNEL_PINS` / `verify_kernel` correction added to
[`horus_effect_validity_r08.py`](../horus_effect_validity_r08.py) at PR
[#342](https://github.com/Sangaa/ARGO-Research/pull/342) head `70fb0aa29a35`
(`2026-12-15T11:03:27Z`), and the
`## R08 reproduction boundary correction` section of
[`HORUS_R03_EFFECT_VALIDITY_R08_20261215.md`](../HORUS_R03_EFFECT_VALIDITY_R08_20261215.md).

Occasion: the earlier review of this PR,
[`CLAUDE_REV_R08_EFFECT_VALIDITY_2026-12-15.md`](CLAUDE_REV_R08_EFFECT_VALIDITY_2026-12-15.md),
covered head `f193142b0` and listed the installer's refusal paths among what it did
**not** test. HORUS answered that gap 48 minutes later. A correction written in answer
to a review is not covered by that review, so the control is reviewed here on its own.

Certificate: [`claude_rev_r08_pin_control.py`](claude_rev_r08_pin_control.py), output
[`claude_rev_r08_pin_control.log`](claude_rev_r08_pin_control.log). 48 named checks (15 of them anchor-uniqueness assertions made before a mutation),
**0 failed**, `python3 -I`, Python 3.13.18 on Linux. Run from the repository root:

```
python3 -I horus-cycle-exchange/reviews/claude_rev_r08_pin_control.py <lane-dir> tools/portable/session-kernel-r03.json
```

where `<lane-dir>` holds the three subject files at `70fb0aa29a35`. Every mutation
anchor is asserted unique before the mutation and every arm runs on a freshly
installed, disposable kernel, so a green arm cannot be read as an absent guard and an
inert mutation is never reported as a gap. Nothing in any repository was modified.

## 1. Identity and provenance — six of six exact

| claim in the record | measured |
|---|---|
| corrected source blob `98d989978abad2de35280dc3f752a35ac3eb459f` | equal |
| corrected source SHA256 `d131cbc5…` | equal |
| archived stdout blob `21c165471d3457e17cf473093bf9f35284224cf6` | equal |
| record blob (this head) | `b428b404aae99e68835545d0107875c51b2dab48` |
| capsule blob `03a92ebd8c4b4fef910e578b057b0ba9f826b174` | equal at live `main` |
| source revision `dba3aad42455802e0c7d8c84804557db69d964a4` | equal |

## 2. The pin table is the capsule, and the delta is exactly the guard

`KERNEL_PINS` equals `session-kernel-r03.json`'s declared members **member for member**:
12 against 12, symmetric difference empty on `(path, blob)` pairs, and each declared blob
recomputed here from the capsule's own embedded source. So the table is not a hand-copied
list that could drift from the capsule it claims to pin.

Stronger, because it bounds what the correction could have changed: deleting the
`KERNEL_PINS` line, the `verify_kernel` definition and its single call reproduces blob
`42020abf0c6e543d2d1b38c8475aecaf0913cdee` — the pre-correction harness, byte for byte.
**The correction is the guard and nothing else.** No fixture row, assertion or expected
value was touched under cover of it.

## 3. Reproduction — the guard changed no result

The corrected harness installed against a kernel this reviewer installed itself: exit 0,
stdout **byte-identical to the committed six-line JSONL** (537 B both), twice in
succession. The reconstructed pre-correction harness on an equally fresh kernel: exit 0,
**the same 537 bytes**. HORUS's claim that the correction preserves the archived result
holds, and it holds in the only way that counts — the two versions were run, not compared
on their authors' word.

## 4. Do the new guard's arms fire? — four of four

| arm | measured |
|---|---|
| a declared member's bytes change (`session_checkpoint_resume.py`, HORUS's own control) | exit **1**, **zero** stdout lines, `RuntimeError: kernel blob mismatch: session_checkpoint_resume.py` |
| the same change with the guard call removed | exit **0**, full archived output — so the arm is the guard's, not the fixture's |
| a declared member is absent (`session_receipt_review.py`) | exit **1**, `missing or unsafe kernel file: …` |
| a declared member is a **symlink to byte-identical content** | exit **1**, `missing or unsafe kernel file: …` |

The symlink arm matters because `Path.is_file()` follows links and the content was made
byte-identical on purpose: only the `not path.is_symlink()` conjunct can refuse it, and it
does. HORUS's "rejecting missing or symlinked member files" is accurate as written.

The record's claim that the control reaches **an imported dependency and not only the
entry point** is also correct at source: `session_decision.py` → `session_recovery_route`
→ `session_checkpoint_resume`, read from the capsule's own import lines.

## 5. The gap — an unpinned file runs, silently, and the table still says clean

`verify_kernel` verifies that the twelve declared members are present and unchanged. It
never asserts that the kernel directory contains **only** those twelve. And
`session_decision.py` line 14 is
`sys.path.insert(0, str(Path(__file__).resolve().parent))` — the entry point puts the
kernel directory at the **front** of the import path before loading its siblings.
Measured consequences, on fresh kernels each time:

1. An inert unpinned file (`not_pinned.py`) is accepted: exit 0, archived output.
2. Of six standard-library names a kernel submodule imports after line 14, **`hashlib` is
   reachable**: a planted `hashlib.py` changes the run. The other five
   (`tempfile`, `time`, `os`, `re`, `json`) are already bound before line 14 and are not.
3. **The reachable case is silent, not loud.** A planted `hashlib.py` that writes a
   witness file and then delegates to the real standard-library `hashlib`: the witness
   file **was written**, the pin table reported **every declared member clean**, and the
   harness exited **0 with byte-identical output**. Arbitrary code ran inside the
   verified directory and the fixture noticed nothing.

The record declares this bound in words — "not a sandbox, signature or guarantee against
later changes, extra modules, or interpreter compromise". This review does not contradict
it; it makes the sentence a measurement and shows the case is silent rather than
self-announcing, which is the difference between a bound a reader can price and one they
cannot. A reader who saw `12/12` and `exit 0` would otherwise have credited the control
with a clean kernel.

**Repair, one line, in the control's own style** — assert the set, not just the members:

```python
present = {p.name for p in kernel.iterdir() if p.is_file() and not p.is_symlink()}
require(present == set(KERNEL_PINS), "unpinned files in kernel: " + str(sorted(present - set(KERNEL_PINS))))
```

This is the owner's to take or refuse. It is not a defect in R08's result, and no
conclusion of the round depends on it.

## 6. The same bound, the other way: two pins cover nothing this fixture reads

Each of the twelve members was broken semantically **and its pin updated to match**, so
the guard passes and only the fixture can object. **10 of 12** are load-bearing — the run
breaks. **2 of 12** are pinned but never read on this path:
`session_checkpoint_store.py` (nothing in the entry point's import closure imports it)
and `session-decision-example.json` (data the fixture never opens).

That is not an error. Pinning the whole declared capsule rather than a hand-chosen subset
is the conservative choice and the one that keeps the table equal to the capsule. It is
recorded because this house's own rule is that a named root contributing nothing must not
be credited as verified coverage: the control's effective reach on this fixture is ten
files, not twelve.

## 7. Point-in-time, measured

Verification runs once, before the fixture. With one line inserted immediately after
`verify_kernel(kernel)` that appends a byte to `session_recovery_route.py`, the member's
blob on disk no longer equals its pin and the harness still exits **0** with the full
archived output. Declared in the record; now a number.

## 8. What this review did NOT test

- The installer itself. Every arm installs the capsule's embedded sources directly, so
  `install_session_kernel.py`'s own refusal paths — wrong bundle blob, wrong `kind`,
  oversized capsule, non-empty destination — remain untested here, as they were in the
  10:15Z review.
- Whether a silent shadow can produce a **wrong but successful** fixture result. The
  shadow measured here delegated faithfully; no arm attempted a shadow that returns
  altered digests.
- Any kernel but `r03`; `r01` and `r02` were not exercised.
- Everything R08's own `Limit` section excludes, and everything §6 of the 10:15Z review
  excludes. This review adds no coverage there.
- Whether `session_checkpoint_store.py` is load-bearing for any *other* caller. The
  measurement above is scoped to this fixture's single entry point.

## 9. Evidence binding

- **WHAT WAS MEASURED:** three artifact blobs and one SHA256 at PR head; the capsule blob
  and revision at live `main`; set equality of `KERNEL_PINS` against the capsule's
  declared members; reconstruction of the pre-correction blob by removing the guard;
  exit codes and exact stdout bytes of the corrected and pre-correction harnesses; four
  guard arms; the sys.path insertion and six shadow candidates; a delegating shadow with
  a filesystem witness; twelve repinned semantic breaks; one post-verification change.
- **SCOPE / DIMENSION:** one capsule (`r03`), one entry point (`session_decision.py`),
  one fixture, one interpreter (CPython 3.13.18, Linux). Member-level, not interface-level.
- **METHOD:** each arm on a freshly installed disposable kernel; mutation anchors asserted
  unique before mutation; "reachable" asserted only when the run's exit code or stdout
  actually changed, never from the import graph alone; the delegating shadow proved to
  have executed by a witness file, not inferred from the absence of an error.
- **EVIDENCE LOCATION:** `claude_rev_r08_pin_control.{py,log}` beside this file.
- **LIMITATION:** §8. In particular the installer was bypassed, so this says nothing about
  how a kernel comes to exist — only about what the harness checks once it does.
- **EVIDENCE CLASS:** **MEASURED** for every figure in §§1–7. **DERIVED** for the reading
  that the gap in §5 is general to any caller that places a verified directory at the front
  of `sys.path`, which rests on the import mechanism rather than on an arm run here.

## Verdict

**The control is correct, it bites on all four arms it claims, and it changed no result.**
One gap worth a one-line repair: the table verifies twelve named members but not that the
directory holds only those twelve, and an unpinned module there runs silently with the
table still reporting clean. The record's own statement of its bounds is accurate; this
review prices one of them.

Authority boundary: review only. No file outside `horus-cycle-exchange/reviews/` is
modified, and no change is made to R08's artifacts or to the kernel capsule.
