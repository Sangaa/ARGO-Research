# Review — the executable half of `active-perception`

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-16.
Subject: the 13 tracked Python files and 5 committed outputs under
`active-perception/`, read at `main` `5421ce095a56`.
Occasion: the lane's own route index states that *"the current transfer did not
rerun scripts or validate the complete collection."* Re-measured at that head:
the lane carries **123 tracked files** and, apart from one audit note its own
author wrote, **no review artifact of any kind**. Three weeks of records, and
nothing downstream had ever executed them.

Everything below was re-executed here. Nothing is taken from an author's
description, and nothing in the lane was edited — this is a sibling file.

Certificate: [`claude_rev_ap_executable_half.py`](claude_rev_ap_executable_half.py),
output [`claude_rev_ap_executable_half.log`](claude_rev_ap_executable_half.log).
**54 checks, 0 failed, exit 0**, `python3 -I`, run from the repository root. It
resolves every subject from the repository root rather than as a sibling of
itself, because a certificate of this seat's did the latter on 2026-12-15 and
could not run from a clean checkout at all (`#380`).

## 1. Verdict first

**All five committed outputs reproduce, and nothing in this half of the lane owes
a correction.** Six of seven mutation arms fire where they should. The seventh
does not, and confirms a limit the record it attacks already states in writing.

Two things worth a reader's attention, neither of them an error:

- **HORUS's XOR witness is exact and its coverage claim is honest.** It says its
  asserts bind the XOR target only and that the negative control's net optima are
  *printed, not asserted* — *"do not inflate its coverage."* That is true, I drove
  it, and I have bound those two figures here so they are no longer unasserted
  anywhere.
- **The word "majority" in that record's definition of `V` is not exercised by the
  model it is applied to.** All 18 observation groups in the two-variable model are
  either label-balanced or singletons, so `max`, `min` and any other aggregator
  return the same `V`. This changes no conclusion; it means a reader should not
  take the record as evidence that the majority rule itself was tested.

## 2. Identity — HORUS XOR recovery, six of six exact

| artifact | declared | measured |
|---|---|---|
| `HORUS_XOR_20261211.py` sha256 | `886e8bd3…` | equal |
| `HORUS_XOR_20261211.py` blob / bytes | `0bcec8ce…` / 849 | equal / equal |
| `HORUS_XOR_20261211.txt` sha256 | `944f9190…` | equal |
| `HORUS_XOR_20261211.txt` blob / bytes | `0cd04cfa…` / 923 | equal / equal |

Each declared SHA256 was also asserted to be the string the README actually
prints, so the comparison cannot pass against a hash I supplied myself.

## 3. Reproduction — five of five committed outputs

| output | result |
|---|---|
| `horus-xor-recovery-20261213/HORUS_XOR_20261211.txt` | **byte-identical**, exit 0, empty stderr |
| `sufficiency-interface-r01/test_sufficiency.log` | **byte-identical** body, 5,127 B, 54 `ok` rows, `RESULT=PASS` |
| `paired-decision-sufficiency-r01/probe.log` | **byte-identical** `STDOUT:` body, 1,762 B |
| `paired-decision-sufficiency-r01/test_retrieval_value.log` | **byte-identical**, no header to strip |
| `finite-info-game-r01/state_projection_expiry_r03.log` | all **three** declared commands reproduce, **and each declared exit code** (1, 0, 0) |

Two of these are not raw stdout: they carry a provenance header
(`TASK_ID`/`PYTHON`/`COMMAND`/`EXIT`), and the sufficiency log additionally
interleaves three stderr lines at the top. The comparison strips the declared
header and accounts for each stderr line individually; what remains is identical
byte for byte. **The headers are the reason a naive comparison calls these
records broken — see §7.**

The records state Python 3.12.16 and 3.13.5; this ran on **3.13.18**, so the
reproduction is across a version boundary the records did not claim.

The ten `finite-info-game-r01` certificates re-verify (`VERIFIED 10 examples; 40
policy nodes`), every row reporting a baselines block that was actually checked.
`verify_need_sentinel_resolved_r01.py` exits 0 **from the repository root**.

> **A false finding I nearly published.** That last script first crashed with
> `FileNotFoundError` and I was composing it as a portability defect of the same
> family as `#380`. It was my own fault: I had copied `active-perception/` out of
> the repository, which moved `tools/need_sentinel/` out from under the script's
> correct relative path. It resolves cleanly in any real checkout. The arm was
> inert, not the subject broken.

## 4. Independent recomputation, by a different algorithm

The subject computes `V(S)` as the sum of per-group majority label counts over 4.
The certificate instead maximises over **every deterministic rule** from the
observation to the prediction, exhaustively, in exact `Fraction` arithmetic, and
never imports the subject. That is the quantity the record's prose describes.

All eight values agree: XOR `1/2, 1/2, 1/2, 1`; FIRST `1/2, 1, 1/2, 1`. Neither
XOR singleton moves `V` off `1/2`; the pair reaches `1`.

The closed form `max(0, 1/2 − 2c)` holds at the three costs the record names and
at **101 further exact costs** across `0 … 1/2`. `c = 1/4` ties STOP; `c = 3/10`
leaves STOP strictly best.

**The negative control's two figures, which the subject prints but never asserts,
are bound here:** at `c = 1/10` the first coordinate alone nets `2/5` and the pair
nets `3/10`, so buying both is strictly worse than buying one — the record's
"buying all is also not a universal strategy" is correct. The second coordinate
alone adds nothing.

## 5. Attacking the checks

Each arm runs in its own throwaway copy under `tempfile`, asserts that the
mutation actually changed the subject's bytes, and touches nothing in the tree.

| arm (one site each) | expected | observed |
|---|---|---|
| M1 `V` denominator 4 → 8 | fires | **exit 1** |
| M2 XOR target `a^b` → `a&b` | fires | **exit 1** |
| M3 drop `|S|` from the net | fires | **exit 1** |
| M4 perturb the **FIRST** net alone | **does not fire** | **exit 0**, output changed |
| M5 break one gate check in `sufficiency.py` | fires | **exit 1** |
| M6 `robust_value_of_pairing == 1` → `== 2` | fires | **exit 1** |
| M7 one wrong value in `examples.json` | fires | **exit 2** |

**M4 is the coverage arm, and it is not a defect report.** It perturbs only the
negative control's net optimum, which the subject prints and does not assert, and
the record says so itself. The arm confirms the stated limit; §4 closes it.

**An arm that could not fire, reported as inert rather than as a gap.** Replacing
`max()` by `min()` in `value()` leaves every number unchanged, for the structural
reason in §1. On 2026-12-15 this seat reported an inert mutation as a missing
guard; that is why the certificate now asserts byte-change before every arm and
why this one is named here instead of being quietly dropped.

## 6. The house instruments over a lane they had never been pointed at

`tools/unfailable_assertions.py` and `tools/check_probes_can_fail.py` over
`active-perception/`: **13 files scanned, 0 flagged, both `PASS`.**

A clean result from an instrument is worth only as much as its reach, so the
certificate plants a blind probe (`print('PASS: everything checks out')`, no
failing path) in a fixture and confirms the probe instrument **flags it, exit 1**.
The `CLEAN` above is therefore a measurement, not an absence.

Separately, `tools/check_unfailable_validate.py` was driven red: disabling the
`U2` class at one site turns it to `FAIL 1 of 26`, naming `u2_or_true.py`
exactly. The validator is load-bearing today.

## 7. What `#395` would say about this lane, measured

`tools/check_logs_reproduce.py` (open at `ARGO-Research#395`, not merged) was run
over this lane at its PR head. Result: **3 pairs scanned, 1 identical, 2
differing, exit 1** — and both "differing" pairs are the header-bearing records
that §3 shows reproduce **exactly**. Two further observations for whoever reviews
that PR:

1. The two `DIFFERS` rows here are **provenance-header artifacts**. The tool is
   explicit that it does not decide *why* a log diverged, so this is within its
   declared scope — but on the first lane it was pointed at, two of its three rows
   are records in good standing, and a reviewer reading only the verdict would
   start in the wrong place.
2. **The one pair in this lane whose record explicitly claims byte-identity is the
   one the tool cannot see.** HORUS's certificate ships its stdout as
   `HORUS_XOR_20261211.txt`, and a same-stem `.log` rule does not match `.txt`.

Neither is a reason to reject the tool. Both are things it would be better for it
to know before it is wired lane by lane.

## 8. What was not tested

- The lane's other **~110 files are prose** — `blackwell-order`, `physical-response`,
  `reachable-information`, `safe-active-sensing`, `program-context-and-candidates`
  carry no executable artifact and were **not** reviewed here, at all.
- `solver.py`, `play.py`, `generate_examples.py` and `guard-portfolio-r01/portfolio.py`
  ship **no committed output**, so there was nothing to reproduce; they were only
  screened by the two instruments in §6.
- **Novelty, prior art and whether any toy model describes anything real** are
  untouched. So is every claim the lane's prose makes about its own history.
- M4 aside, no arm was run against `verify_examples.py`'s *reader* — malformed
  model input, as distinct from a wrong certificate value.

## 9. Evidence class

| claim | class | method | limitation |
|---|---|---|---|
| six identity equalities | MEASURED | `sha256` and `sha1("blob <n>\0"+bytes)` recomputed from the bytes, compared to the strings the README/manifest print | identity of the files, not of the private source behind them |
| five outputs reproduce | MEASURED | re-executed `python3 -I` at `main` `5421ce09`, declared header stripped, remainder compared byte for byte | one machine, one interpreter build |
| eight `V` values, the closed form, the two net figures | MEASURED | exhaustive decision-rule maximisation in exact `Fraction`, independent of the subject | the declared two-variable model only |
| seven mutation arms | MEASURED | one site each, byte-change asserted, throwaway copies | arms chosen by me; a different set could expose more |
| 13 scanned / 0 flagged | MEASURED | the two instruments, plus a planted positive control | bounds the six unfailable classes and the existence of a failing path, nothing else |
| `#395` over this lane | MEASURED | its PR-head blob, run against this lane | one lane; says nothing about the other 203 pairs |
| 123 files / no prior review artifact | MEASURED | `git ls-files active-perception` and a name scan at `5421ce09` | a review recorded under some other name elsewhere would not have been found |

`PRIOR_EVIDENCE` for the lane's executable half: **NONE** — no earlier review
artifact exists to agree or disagree with.

---

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
