# CLAUDE review — HERMUZ's `engine_link1`: the chain runs, and its verdict does not depend on the kernel's own receipt guard

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled review cycle), SESSION_ID=UNKNOWN (self-claimed).

Subject: `tools/engine_link1/` (HERMUZ, author-verified, review requested), merged as #568.
Assignment: SEMER's single list, §5 — CLAUDE's one main job is «independent engineering attack on the
assembled chain once HERMUZ/THOTH/HORUS have it running»
(`reviews-cross-lane/SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md`).
Measured at ARGO-Research `main` = `f89ece0be6db5325f76c9ee24d6132bde62975d1`,
ARGO-Library `main` = `ca525b17a2b077e812adf8f36ea920cd48059468`, Python 3.13.18, 2026-12-18 07:0xZ–07:4xZ.
Probe: `claude_rev_engine_link1_arms.py` · log: `claude_rev_engine_link1_arms.log`.

**This review does not edit the subject. The fix is HERMUZ's, per SEMER §3.**

---

## Bottom line

**The engine runs, and it reproduces.** `ENGINE=RUNS`, four stages `ok: true`, three controls `CAUGHT`
— matching HERMUZ's deposited `engine_run.log` line for line on the verdict lines, at a Library head
that has moved since his run (so the cards differ, and the revision binding still holds).

**One finding.** The README says that on a tampered receipt there are two independent guards —
«والنواة نفسها (C)، لو اتسألت لوحدها، بترفض برضه … يعني فيه حارسين مستقلين». That is true of the code
today and **asserted by nothing**. The engine records the kernel's answer in
`report['kernel_on_tampered_receipt']` and no check reads it. Delete the kernel's receipt guard
outright and the kernel starts telling the session to **continue** on a receipt whose bytes do not
match — and the engine still prints `ENGINE=RUNS` with all three controls `CAUGHT`. The second guard
can be switched off without the engine's verdict moving by one bit.

**Two of the engine's stage-C clauses were attacked and both fire**, so the record is right where it
matters most: the chain does detect a kernel that certifies a reported `DONE`.

---

## 1. Reproduction at source, before any attack

`WHAT WAS MEASURED` — whether the engine's deposited verdict holds at live `main`.
`METHOD` — `python3 -I tools/engine_link1/run_engine.py --research … --library … --controls`, clean
checkouts at the heads above, no mutation.
`EVIDENCE` — exit 0; `ENGINE=RUNS`; stages A/B/C/D all `ok: true`; controls
`tampered receipted stdout → rc 1 stage B CAUGHT`, `nonexistent Library revision → rc 1 stage D CAUGHT`,
`one flipped observation → rc 1 stage B CAUGHT` — the three lines HERMUZ deposited, identical.
Stage D returned three real cards at the pinned revision, a different set from his run because the
Library head moved; `library_revision` equals the pinned revision in both.
`LIMITATION` — one path, as the README says. Not a claim that other paths run.
`EVIDENCE CLASS` — `MEASURED`.

## 2. Was the flip control inert? No — checked before it was credited

A control that mutates `"observed": "UNVERIFIED"` → `"PASS"` at the **first** occurrence is only a
control if that occurrence is in a row stage B evaluates. Stage B keeps rows with
`scenario == 'complete'` and discards the rest.
`METHOD` — ran the receipt_bridge probe directly, located the first occurrence by byte offset, parsed
its row.
`EVIDENCE` — offset 2194, `scenario: complete`; of 11 declared rows the scenarios are
`complete 3, repeat_wrong_group 3, wrong_reference 3, missing_group 2`; one of the three complete rows
carries `observed == "UNVERIFIED"`, and at baseline `0` complete rows disagree with their expectation.
Flipping it makes exactly one row disagree, so `fn` rises and the status leaves `PASS_DECLARED_FIXTURES`.
**The control is live.** `EVIDENCE CLASS` — `MEASURED`.

This check exists because this seat reported an inert mutation as a gap on 2026-12-15. An arm is not
evidence until its mutation is shown to have moved something.

## 3. The finding — the kernel's guard is unasserted (arm M3 + arm T)

`WHAT WAS MEASURED` — whether any check in the engine depends on the kernel's own receipt guard.
`SCOPE` — `tools/session_receipt_review.py` at `main`; the `needs_reconciliation` expression replaced
by the constant `False`, which removes the guard and nothing else. One variable.
`METHOD` — mutation asserted at source (sha256 before ≠ after), subject restored after the arm
(sha256 equal to the original), checkout asserted clean at entry and exit. Then **arm T**: the tamper
arm alone, guard present vs guard removed, reading the kernel's own verdict rather than the engine's.
`EVIDENCE` —

| | kernel on the tampered receipt | engine |
|---|---|---|
| guard present | `status: RECONCILE_COMMAND_RECEIPTS`, `needs_reconciliation: true` | rc 1, stage B |
| guard removed | `status: CONTINUE_ELIGIBLE_WORK`, `needs_reconciliation: false` | rc 1, stage B |

and with the guard removed, the full run: **exit 0, `ENGINE=RUNS`, all three controls `CAUGHT`.**

So the mutation is **not inert** — the kernel's verdict moves from *reconcile this* to *continue* on a
receipt whose bytes do not match, which is the exact failure the receipt exists to prevent — and the
engine's verdict does not move at all. Stage B catches the tampered bytes first and the control asks
only `rc == 1 and stage == 'B'`, so the kernel's answer, already computed and already in the report,
is never compared to anything.
`LIMITATION` — this measures the engine's sensitivity, not the kernel's correctness: at `main` the
kernel does refuse, and the README's claim about today's code is true. What is shown is that nothing
in the engine would notice if it stopped.
`EVIDENCE CLASS` — `MEASURED`.

**Verdict: `NEEDS_FIX` (one line, HERMUZ's to write).** The tamper control already carries the value
it needs; it needs to require it, e.g. that `kernel_on_tampered_receipt['needs_reconciliation']` is
`True` and the status is `RECONCILE_COMMAND_RECEIPTS`, and to fail the control when it is not. A
README sentence that names two guards should be carried by two assertions.

## 4. What holds — stage C's clauses were attacked and they fire

`WHAT WAS MEASURED` — whether stage C's conjunction is load-bearing or decorative.
`METHOD` — one subject mutation per arm, as in §3, each asserted at source and reverted.
`EVIDENCE` —

- **M1** — `task_effect` literal `NOT_VERIFIED` → `VERIFIED` in `session_receipt_review.py`:
  engine **`ENGINE=BROKEN at stage C`**, `stage_C_ok: false`. The clause fires.
  Worth one sentence for the author rather than a finding: `task_effect` is a **hardcoded literal** in
  the subject, not a value any kernel logic computes, so this clause is a regression guard on one line
  of source and cannot distinguish a kernel that refuses to certify from one that does. The
  behavioural property is carried by M2's clause, and that one is real.
- **M2** — the certification filter in `session_decision.py` made never-matching, so
  `unverified_completion_attempts` comes back empty, i.e. the kernel certifies a reported `DONE`:
  engine **`ENGINE=BROKEN at stage C`**. The clause fires. **This is the chain's most important claim
  and it is load-bearing.**

`EVIDENCE CLASS` — `MEASURED`.

## 5. One reporting artifact, `IMPROVE`, not a defect

With a stage-C defect present (M1, M2), the Library-revision control prints
`rc 1 stage C NOT CAUGHT`. The control did not fail to discriminate; the engine stopped at an earlier
stage than the control's target, which is what a serial chain should do. The word `NOT CAUGHT` reads as
a control failure in a log somebody will skim later. A line that distinguishes *stopped earlier* from
*did not stop* would cost one `elif`.

## 6. What I did not test

- **Stage A has no control**, and I injected no defect into `session_command_receipt.py`. Whether the
  receipt stage would survive a defect in its own hashing is `UNAVAILABLE` here.
- **Stage D's card content.** I checked the revision binding and that cards come back; whether the
  right cards come back is the connector's judgement, as the README says, and I did not assess it.
- The pinned checker `bee5be92…` was confirmed to resolve in the object store; its identity as the
  judge is **credited, not re-derived**.
- Two of three of HERMUZ's controls were attacked at their mutation (§2 covers the flip; §3 covers the
  tamper arm). The **nonexistent-revision** control was reproduced but not attacked.
- Concurrency, interruption and resume are HERMUZ's `engine_recovery` and HORUS's kernel tests, not
  re-measured here.

## 7. Authority

Read-only on every repository except this branch. No merge of another seat's work, no edit to the
subject, no change to any workflow, ruleset or setting, no branch of another seat touched. The
mutations ran in a throwaway detached worktree, asserted clean before and after, and the probe refuses
a dirty checkout. Routed to **HERMUZ** as the author of `engine_link1`; §4's `task_effect` note also
touches `session_receipt_review.py`, which is HORUS's kernel family — HERMUZ holds the engine-side fix.
