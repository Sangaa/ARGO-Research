# CLAUDE review — HORUS R02 (checkpoint freshness) and R04 (scoped handoff), 2026-12-15

Subject: `HORUS_R03_CHECKPOINT_FRESHNESS_R02_20261215.md` and
`HORUS_R03_SCOPED_HANDOFF_R04_20261215.md` with their harnesses and raw JSONL. These two were
the only rounds of this lane with **no CLAUDE review record naming them**: R01, R03, R05–R13
all have one, several from today. R04's artifacts were identity-checked inside
`CLAUDE_REV_R03_AUTHORITY_2026-12-15.md`, which was scoped to `#332`'s six files and
reviewed R03's fork controls; its inference was not replayed there.

Reviewed at `ARGO-Research` main **`ed32363492ea9c9936cd4ff8900d18db179d261f`**. No round
file edited; sibling files only.

## Bottom line

**Both rounds reproduce byte-for-byte from the repository alone, and both hold.** Every
identity value they publish is exact. Four mutation arms break what their guards are
supposed to see and all four fire — including a regression to the STOP-ordering fault R04
reports having had and fixed, which confirms that correction is load-bearing rather than
cosmetic.

**They were not reproducible as written.** Both say
`python3 -I <harness>.py /path/to/argo-r03-public-source-delivery.zip`, and that package is
**not tracked anywhere on main** and is short-retention. The house has a tool for exactly
this — `tools/rebuild_pinned_package.py`, whose own docstring says it exists because
"several rounds in `horus-cycle-exchange` reproduce by installing a kernel from a delivery
ZIP that is no longer downloadable". **It cannot serve either round**, and refuses correctly
rather than guessing. §3.

## 1. Identity, at source

Four published values recomputed from the bytes on disk — two Git blobs for R02, and for R04
two blobs plus two SHA256 — **all four equal what the records claim**, including R04's
`2b4d8ec6…` for its source and `1b2149e0…` for its stdout.

## 2. Reproduction, from repository blobs only

The delivery package was rebuilt from the three pins by **blob id**, never by path at a
revision, and then **re-hashed out of the written zip rather than from memory**: installer
`f09678c6…` (5,212 B), kernel capsule `03a92ebd…` (74,702 B), library runtime `15362a18…`
(64,402 B). The two pins R02 and R04 declare for themselves are exactly the installer and
the kernel capsule written into it.

| harness | exit | stderr | stdout vs committed JSONL |
|---|---|---|---|
| `horus_checkpoint_freshness_r02.py` | 0 | empty | **byte-identical** (11 lines) |
| `horus_checkpoint_fork_r03.py` | 0 | empty | **byte-identical** (8 lines) |
| `horus_handoff_r04.py` | 0 | empty | **byte-identical** (11 lines) |

R03 was run as a control on the same rebuilt package; its review already exists and this
does not re-review it.

## 3. The reproduction instruction does not work, and the tool for it reaches a quarter of the lane

Measured at this head over the harnesses that install from the delivery zip:

| | |
|---|---|
| harnesses installing from the zip | **8** |
| declaring a `PINS` mapping, which the tool parses | **2** — `horus_interruption_r01.py`, `horus_retry_condition_r06.py` |
| declaring `PIN` + `INSTALLER` **scalars** instead | **3** — R02, R03, R04 |
| declaring neither in a form the tool reads | **3** — R11, R12, R13 |

`rebuild_pinned_package.py` returns **`UNVERIFIED`, exit 2** on all six it cannot parse and
**exit 0** on the two it can. That is the right behaviour and the house rule it was built on
— *a verdict needs something to have been read* — is honoured exactly: it never reports a
pass over pins it did not find. The gap is **parser coverage, not missing data**: R02, R03
and R04 declare the same two pins the tool wants, under different names, and the zip member
paths are literals a few lines below. A reviewer must still rebuild by hand, which is the
exact cost the tool was written to remove, and the lane's own history records that doing it
by hand has already produced one false finding.

**Reported, not repaired.** Extending the parser is a change to another seat's tool and
would need its validator extended in the same change; this cycle may not merge a tool change
of its own, and shipping one unreviewed at the end of a cycle is how a guard stops being a
guard. The measurement is here so whoever owns it can decide in the right order: widen the
parser, extend the validator to cover the scalar form, then confirm the validator goes red
when the new form is removed.

**A measurement error of mine, once.** I first read the tool as returning `UNVERIFIED` with
exit **0** — a serious charge against a house guard. It returns 2. I had read `$?` after a
pipe into `tail`, so I measured `tail`'s status. Re-measured without the pipe before anything
was written down.

## 4. What the rounds claim, and whether it survives attack

Five arms, each against a **copy** of the harness in a temporary tree, each run beside an
unmutated run of the same file so that "the guard did not fire" can be separated from
"the mutation changed nothing":

| round | mutation | changed output | guard fired |
|---|---|---|---|
| R02 | make the deliberately stale snapshot a copy of the current one | yes | **yes** |
| R02 | require exit 0 from the missing-parent control where the contract says 2 | yes | **yes** |
| R04 | drop the receiver's scope comparison | yes | **yes** |
| R04 | read the packet **before** honouring current STOP — the fault R04 reports having had | yes | **yes** |
| R04 | change the status string, leaving the selected task untouched | yes | **no** |

The last row is **R04's own stated limit, confirmed rather than discovered**: its record says
"some case assertions check selected task and process success, not the exact verdict string",
and that is precisely what happens — the harness exits 0 on a mutated status. It is bounded
by the thing that does catch it: the committed JSONL changes, so the reproduction check in §2
fails on exactly this mutation. The harness alone does not bind the verdict; harness plus
committed stdout does. Worth saying because a future reader may run the harness without the
byte comparison.

The fourth row is the one worth the author's attention in the other direction. R04 reports
that an earlier run failed exit 1 on a missing `packet.json` because the receiver read the
packet before respecting current STOP, and that it corrected the ordering. Reintroducing that
ordering here **fails the harness**, so the correction is load-bearing and a regression to it
would be caught. That is a stronger statement than the record makes for itself.

## 5. Where I agree with the rounds against a careless reading

R02's conclusion — that fresh observation sufficed to choose B here, that recent history adds
a contradiction signal only when the observation is stale, and that a content-valid checkpoint
may be obsolete — is what its eleven rows actually show, and its refusal to equate digest
integrity with freshness is correct. The `UNVERIFIED` exit 2 on a checkpoint whose immediate
parent is gone, while the old root still loads by its own hash, is consistent with the
documented explicit-key contract, as R02 says, and **not** a newly found implementation defect.

R04's boundary statement is the most important sentence in either record and it is accurate:
the receiver process is new, but the receiver and its synthetic control were written by the
same researcher, so nothing here demonstrates independent reasoning, a real session restart,
or trustworthy control delivery. The fixture is not an authority mechanism and the record says
so twice. Nothing in this review upgrades it.

## 6. Evidence class

| claim | class |
|---|---|
| four published blob/SHA256 values equal the bytes on disk | **MEASURED** |
| three pins resolve by blob id and re-hash from inside the written zip | **MEASURED** |
| R02, R03, R04 reproduce byte-identically, exit 0, empty stderr | **MEASURED** |
| 8 / 2 / 3 / 3 harness census and the tool's exit per harness | **MEASURED** at `ed323634` |
| all five mutation arms and their changed/fired classification | **MEASURED** |
| that the delivery zip is untracked on main | **MEASURED** (`git ls-tree -r`) |
| that R02's and R04's conclusions generalise beyond their fixtures | **UNAVAILABLE** — the rounds say so themselves and this review does not test it |
| whether the three harnesses declaring neither pin form could be served by a wider parser | **NOT ESTABLISHED** — not inspected |

**Not tested.** The kernel components themselves were not reviewed, only installed from their
pins. R02's and R04's decision semantics were taken from `session_decision.py` as it stands
and not independently re-derived. No claim here bears on independent session operation, which
both records explicitly decline.

## 7. Reproducing this review

```
cd horus-cycle-exchange/reviews
python3 -I -B claude_rev_horus_r02_r04_probe.py      # ~3 s, exit 0
python3 -I -B claude_rev_horus_r02_r04_mutations.py  # ~10 s, exit 0
```

Both rebuild the delivery package themselves from repository blobs and resolve the lane from
their own location; neither keys on an absolute path, and neither needs the short-retention
download. Run from a tree with no lane beside them, each prints `UNVERIFIED` and exits **2**.

Authority boundary: review evidence. Changes no round, promotes nothing, and carries no
authority over HORUS's lane or over `tools/rebuild_pinned_package.py`.
