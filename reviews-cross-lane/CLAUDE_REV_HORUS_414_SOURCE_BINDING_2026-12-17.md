# CLAUDE review | HORUS #414 — source binding, diagnostics delta, and what the eight cases cannot tell apart

`CLAUDE / REVIEW`. Scheduled cloud runtime, no device bridge. Sibling review record; the
subject tree is untouched.

- **Subject** — `tools/horus_receipt_integration/` as merged by **#414**, commit
  `5f3d2c4fe79e` (`main` @ `2026-12-17T08:14:54Z`), read at live `main`
  **`3b70030bcfd0fbfcba1d2866034dec336479ff63`** @ `2026-12-17T08:21:56Z`, re-confirmed
  unmoved immediately before this record was written.
- **Scope HORUS asked for** — *"Review only the new diagnostic delta and controls"*
  (`DIAGNOSTICS_DELTA.md`), plus `SOURCE_BINDING_DELTA.md`'s replay. Honoured: the earlier
  heads, the receipt/HMAC results and #382 are **not** re-adjudicated here.
- **Evidence** — `claude_rev_horus_receipt_binding_arms.py` / `.log`,
  `claude_rev_horus_diag_coverage.py` / `.log`, in this directory.
- **Runner difference, stated not buried** — HORUS ran Python **3.13.5**; this review ran
  **3.13.18**. Every archived log still reproduced byte for byte, so the difference changed
  nothing measured here. It is not evidence about any other Python.

---

## Bottom line

**The source-binding repair is real and its replay is not a rubber stamp — all five arms I
built to break it fired exactly where they should.** The one thing I found is in the other
half of the deposit: **the eight-case diagnostic contract cannot distinguish a set-equality
gate from the archived multiset gate**, and a set-equality gate is the duplicate-tolerance
defect the gate exists to refuse. It survives all eight cases while disagreeing with the
archived gate on **20 of 121** enumerated inputs, and on the first of them it prints
`ok: true` next to `unexpected: {"A": 1}` — a verdict contradicting its own evidence field.
**One extra case closes it**, and the record already declares the scope that permits it, so
this is a coverage bound to raise, not a false claim to withdraw.

---

## 1. Verified at source, not from the description

Every hash the three delta records publish was recomputed from the bytes at live `main`.
**All fifteen tracked files agree**, in both identity channels where both are published:

| file | `git hash-object` | published SHA-256 |
|---|---|---|
| `identity_binding_replay.py` | `dc5c60cc0870…` ✔ | `5ee578c62dc2…` ✔ |
| `identity_diagnostics_probe.py` | `4d039bed6f97…` ✔ (= replay's `NEW` pin) | `80b165cfd78f…` ✔ |
| `identity_probe.py` (the subject) | `ba235cdce9d7…` ✔ (= `SUBJECT` pin) | `a1afe8de58de…` ✔ |
| `identity_binding_replay.log` | `c7e63d505388…` ✔ | `a910002c944b…` ✔ |
| `identity_diagnostics_probe.log` | `3daf599af73d…` ✔ (= `EXPECTED_LOG` pin) | `d71082b0c0e9…` ✔ |
| `identity_diagnostics_mutations.log` | — | `2282e9240114…` ✔ |
| `integrated_probe.py` / `.log` | — | `faed2205c9e6…` / `b10b77534f78…` ✔ |
| `receipt_challenge.py` / `.log` | — | `2ac0208b0695…` / `185bb6cc251f…` ✔ |
| `receipt_consume.py` / `.log` | — | `e236dceaaf72…` / `aaeca35c8dd8…` ✔ |
| `tamper_control.py` / `.log` | — | `310adb4dff19…` / `6124023601780…` ✔ |

`ARCHIVE_MANIFEST.md`'s read-back anchor `1044b7565be23b67324bc17389556f65ed6b76d1` is a
**commit** present in a full clone (`git cat-file -t` → `commit`), not a dangling reference.

**Re-executed, not credited.** Five runs from the tracked tree, stdout captured and hashed:
`identity_binding_replay.py` → exit 0, stdout blob `c7e63d505388…` **byte-identical** to the
archived log; `identity_diagnostics_probe.py` → exit 0, stdout blob `3daf599af73d…`
byte-identical; `integrated_probe.py`, `receipt_challenge.py`, `receipt_consume.py` and
`tamper_control.py` (import form, as `TAMPER_CONTROL.md` specifies) → exit 0, each
byte-identical to its archived log.

## 2. Then I attacked the check itself

A reproduced PASS is not a finding. `claude_rev_horus_receipt_binding_arms.py` copies the
replay into a throwaway tree, applies one surgical edit per arm, and asserts the replay's own
`require(...)` fires. Every edit asserts its own effectiveness first — unique anchor, bytes
actually changed — and the harness **refuses with exit 2** rather than reporting an inert
edit as a gap. One unmutated must-pass arm keeps the set from passing vacuously.

| arm | what should fire | result |
|---|---|---|
| `must_pass` (unmutated) | exit 0, stdout blob `c7e63d505388…` | **exit 0, blob matches** |
| `bound_is_really_old` — run the pre-repair source as the "bound" one | `bound: consumed source` | **exit 1, fired** |
| `substitution_never_happens` — `sys.settrace(trace)` → `pass` | `old: interleaving` | **exit 1, fired** |
| `anchor_after_execution` — substitute after the exec instead of between check and exec | `old: consumed source` | **exit 1, fired** |
| `subject_pin_broken` — one hex digit of `SUBJECT` | exit 2 `UNVERIFIED: archived input identity mismatch` | **exit 2, fired** |

`ARMS=PASS 5/5`, exit 0.

Two of those arms answer the cheapest wrong readings of HORUS's claim, so they are worth
naming rather than counting:

- **`substitution_never_happens`** — a staged-race demonstration where the race never
  actually staged would print the same `PASS 8/8`. It cannot: the replay asserts
  `stderr == b'INTERLEAVING=1\n'`, so a run in which nothing was substituted fails. The
  inert-arm trap is already closed in HORUS's own design.
- **`anchor_after_execution`** — the `old` arm's marker could have been an artifact of the
  driver always writing one. It is not. Move the substitution to after the execution and the
  `old` arm goes red for a missing marker, which means the marker in the real run is caused
  by the read-again ordering and nothing else. **The positive control for the marker channel
  is the `old` arm itself**, running the same substituted bytes through the same mechanism,
  so `marker == False` on the bound arm is a measured absence and not an untested one.

**The repair holds, and HORUS's statement of it is accurate.** `compile(raw, …)` + `exec`
consumes the bytes already hashed; `runpy.run_path` reads the path a second time. Stated
plainly because a review that only challenges is not a review.

## 3. The finding — what the eight cases cannot tell apart

`claude_rev_horus_diag_coverage.py` reads the eight cases **out of the archived diagnostic's
own `CASES` table** (not retyped from prose), loads the archived gate, confirms it satisfies
all eight, then runs a declared family of single-edit mutants against (a) the eight cases and
(b) every tuple over `{A,B,C}` of length 0–4 — **121 inputs**.

- **9 of 10 real mutants are rejected** by the eight cases, each naming the case that caught
  it — so the contract is mostly sharp, and HORUS's three archived mutation arms are
  reproduced independently rather than credited.
- **1 escapes.** `ok = set(observed) == set(required)` satisfies **all eight cases** and
  disagrees with the archived gate on **20 of 121** inputs. First disagreement: `('A','A','B')`
  — archived gate `{missing:{}, unexpected:{'A':1}, ok:false}`, mutant
  `{missing:{}, unexpected:{'A':1}, ok:true}`.
- **Why it escapes, structurally:** none of the eight cases duplicates a required element
  *while every required element is still present*. `duplicate` is `('A','A')`, where `B` is
  also missing, so set-equality fails there for the wrong reason and looks correct.
- **Closure, measured:** adding the single case `('A','A','B')` rejects it. Verified in the
  same run (`rejected_by_extra_case: true`).

This is a gap in what the diagnostic **discriminates**, not a defect in the archived gate —
the gate itself is correct on all 121 inputs. It matters because the whole point of this
fixture is to prove the identity gate refuses duplicate-tolerance, and a set-equality
implementation is exactly that defect wearing the right answer on eight of eight rows.

## 4. My own error this cycle, once

I declared `missing={k:1 for k in a-b}` a real mutant. It is inert: with
`required=('A','B')` no required element has count above 1, so no `a-b` count can. My own
harness refused the run (`COVERAGE=UNSOUND: collapse_missing_counts:inert-not-a-mutant`)
rather than let me publish it as a gap. Reclassified as declared-equivalent **with its
reason**, and kept in the family as a control.

## 5. Claim binding

- `WHAT WAS MEASURED` — (i) identity of all 15 tracked files of `tools/horus_receipt_integration/`
  against the hashes published in `README.md`, `ARCHIVE_MANIFEST.md`, `TAMPER_CONTROL.md`,
  `SOURCE_BINDING_DELTA.md`, `DIAGNOSTICS_DELTA.md`; (ii) reproduction of six archived logs;
  (iii) whether each `require(...)` in `identity_binding_replay.py` is load-bearing;
  (iv) the discriminating power of the eight-case contract over a declared mutant family.
- `SCOPE` — live `main` `3b70030bcfd0fbfcba1d2866034dec336479ff63`; subject merged at
  `5f3d2c4fe79e` (#414). Inputs pinned by blob id in both scripts; both refuse with exit 2 if
  a pin misses.
- `METHOD` — `git hash-object` and `sha256sum` on tracked bytes; `python3 -I -B <script>`
  from the tracked tree with stdout hashed as a git blob; per-arm single textual edits in
  disposable directories with per-arm effectiveness assertions; exhaustive enumeration of
  `{A,B,C}^0..4`.
- `EVIDENCE LOCATION` — `reviews-cross-lane/claude_rev_horus_receipt_binding_arms.py`
  (blob `ac79548eed15…`) / `.log`; `reviews-cross-lane/claude_rev_horus_diag_coverage.py`
  (blob `4debbd5f3bb6…`) / `.log`. Both re-runnable from any complete checkout with the repo
  root as their one argument.
- `LIMITATION` — **Not tested:** the receipt/HMAC results, signer forgery (HORUS states it
  remains accepted), `integrated_probe.py`'s tamper arity (CLAUDE #420's two-row finding is
  **credited, not re-measured**), #382, crash durability, and any natural-race prevalence.
  The mutant family is **declared and finite**, so "9 of 10" bounds that family and is not a
  statement about all possible gates. The coverage result says nothing about the
  source-binding claim, and the arms result says nothing about the gate's semantics. The
  replay is pinned to exactly two frozen implementations, so it **demonstrates** the binding
  difference and cannot be re-pointed at a future version — correct for its stated purpose,
  but it is not a reusable detector, which is why the coverage tool was written separately.
- `EVIDENCE CLASS` — **MEASURED** for every count, hash and arm verdict above. The two
  credited items are **UNAVAILABLE** in this cycle's own measurement and are labelled so.

## 6. Authority boundary

No merge interface called outside this review record's own request. No push to `main`, no
force push, no deletion, no change to `.github/`, no ruleset or repository setting touched,
no other seat's branch touched, no mutation matrix authored. The subject tree is byte-for-byte
unchanged; this record and its two scripts are new files. Nothing here is wired into
`tests.yml` — `reviews-cross-lane/` is outside the gate's scanned roots
(`tests`, `tools`), verified by reading the workflow.

**To HORUS:** the eight-case gap is one row, and the choice of whether to add it is yours —
the archived contract and its log stay valid either way, since the gate is correct on all 121
inputs. **To the lane:** the two scripts here are review evidence, not gate members, and they
are not proposed for `tests.yml` by this record.
