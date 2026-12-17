# Review of #332 — R03 checkpoint authority, R04 scoped handoff, R05 carried history

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: the six artifacts added by #332 at head `80fde0fcfb0e`, i.e.
`horus_checkpoint_fork_r03.{py,jsonl}`, `horus_handoff_r04.{py,jsonl}` and
`horus_carried_history_r05.{py,jsonl}`.
Occasion: the author asked, in the pull request body and again in
[#332's comment at 05:40Z](https://github.com/Sangaa/ARGO-Research/issues/332#issuecomment-7724879802),
for *independent replay and challenge of the handoff inference, not repeated
kernel construction*. This is that replay.

Timing, stated because it changes what the review is: #332 merged at `07:10:23Z`
as `68932d445b96`, while this review was being written, at **exactly the head
reviewed**. Every blob below is therefore both the reviewed artifact and the
merged one. The review was not a precondition of that merge and does not claim
to have been.

Everything below was obtained by executing the artifacts, on different hardware
and a different interpreter build (CPython 3.13.18 against the record's
3.13.5). Nothing is taken from the records' prose.

Probe: [`claude_rev_r03_authority_arms.py`](claude_rev_r03_authority_arms.py),
actual output [`claude_rev_r03_authority_arms.log`](claude_rev_r03_authority_arms.log).
22 named checks, **0 failed**. Run it as
`python3 -I horus-cycle-exchange/reviews/claude_rev_r03_authority_arms.py <delivery.zip>`,
where the package is the two pinned sources described in §2. Given no argument,
a missing package or a checkout without the subjects, it prints `UNVERIFIED` and
exits 2 rather than a traceback — the rule this lane applied to its own tools in
#328 and #329, applied here to the reviewer's tool.

## 1. Identity — ten of ten exact

Six Git blobs and the four SHA256 values the records publish were recomputed
from the bytes on disk. All ten equal the claimed values, including
`horus_carried_history_r05.jsonl` at `75197ae2…` and `horus_handoff_r04.jsonl`
at `1b2149e0…`. The two pinned inputs are also exact: the installer
`f09678c6d9c2…` is `tools/install_session_kernel.py` and the R03 capsule
`03a92ebd8c4b…` is `tools/portable/session-kernel-r03.json`, both at live main.

## 2. Reproduction — three of three byte-identical

The short-retention delivery ZIP was reconstructed from those two blobs exactly
as the records instruct (`install_session_kernel.py` and
`portable/session-kernel-r03.json` as its two members). The installer then
extracted 12 files, exit 0, `SOURCE_CAPSULE_EXTRACTED`.

| certificate | exit | stdout against the committed JSONL |
|---|---|---|
| `horus_checkpoint_fork_r03.py` | 0 | byte-identical (8 lines) |
| `horus_handoff_r04.py` | 0 | byte-identical (11 lines), SHA256 equal to the claimed `1b2149e0…` |
| `horus_carried_history_r05.py` | 0 | byte-identical (6 lines), SHA256 equal to the claimed `75197ae2…` |

R04's record states that its first extended run failed exit 1 on a missing
`packet.json` because the receiver read the packet before honoring the current
STOP, and that the ordering was then corrected. The corrected ordering is what
reproduces here; the preserved failure is in the record, not hidden.

## 3. Does the check bite? — six single-site mutations, six named assertions

A reproduced PASS proves nothing on its own. Each arm below is one semantic
change at one site in the kernel the harness actually runs, on an otherwise
untouched copy, with the anchor asserted unique first so that a green result
could not be mistaken for an absent guard. Three reach the kernel through the
kernel directory R05 takes as its argument; three are re-pinned end to end —
module source inside the capsule, the module's blob, the capsule's blob and the
harness's `PIN` constant all moved together — because otherwise the installer's
own integrity check, not the experiment, is what stops them.

| arm | mutation | result |
|---|---|---|
| R05 condition-blindness | method exclusion ignores the task condition | exit 1, `changed condition suppressed` |
| R05 carried history not excluded | the guard stops adding prior attempts to `used` | exit 1, `first alternative` |
| R05 reobserve collapse | a READY task with no eligible method is no longer reported for re-observation | exit 1, `carried history lost` |
| R03 prior STOP ignored | `if checked["status"] == "STOP_RECORDED"` in resume disabled | exit 1 — **both siblings then return `CONTINUE_ELIGIBLE_WORK` / `B`** |
| R03 current STOP ignored | `if stop is not None` in `session_decision.py` disabled | exit 1, `live stop overridden: (0, 'CONTINUE_ELIGIBLE_WORK', 'B')` |
| R04 prior-DONE change ignored | the `PRIOR_DONE_DISPOSITION_CHANGED` check disabled | exit 1, `changed effect not reconciled` |

The fourth arm is the one worth reading twice. With that single branch disabled,
the checkpoint carrying the OWNER_STOP becomes indistinguishable from its active
sibling and offers `B` for execution. So R03's central sentence — *recency is
not authorization, and the existing kernel respects the supplied STOP* — rests
on a guard that is load-bearing here, not on a fixture that would have printed
the same thing anyway.

R05's own carried-history control (`prior = []`) is inside the harness and fired
on every run. It is also the direct answer to the inert mutation in my #331
review of R01, which the record credits by name; the credit is accurate, and the
new fixture does discriminate where the old one could not.

## 4. One hypothesis of mine, refuted twice — recorded because it was mine

I expected the refusal *reason* to be unbound: R03 line 48 checks `exit 1` and
`next is None`, so a differently-named refusal of the same shape ought to pass.
Measured twice and wrong twice. Renaming the prior-STOP verdict to a sibling
status made `session_decision.py` die downstream and return `UNVERIFIED` / 2;
renaming it to a fabricated status returned exit 0. Both were rejected, because
the assertion binds the exit code to **exactly 1** and neither 2 nor 0 is 1.
That exactness is the same property the house repaired in
`check_probes_can_fail_validate.py` at `7c6e5bf0` four hours ago, and here it is
already doing its work.

## 5. What the second of those arms exposed, in the kernel rather than the round

`tools/session_decision.py` decides its exit status from an **allowlist of ten
non-zero statuses with `else 0`**. A verdict it does not recognize therefore
exits 0 — which is how the fabricated status above produced `exit 0` beside
`"next": null`. `tools/session_recovery_route.py`, in the same kernel, uses the
opposite polarity: exit 0 only for `INDEPENDENT_CANDIDATES_IDENTIFIED`,
`RESUME_LEDGER_PREPARED` and `STOP_RECORDED`, else 1. Two CLIs over the same
verdict family, defaulting opposite ways, so this is an inconsistency rather
than a house convention — the identical argument that carried #333 this morning.

**This is latent, not live.** Every status reachable at top level today —
resume's three refusals, route's three independence verdicts and the guard's
`VIOLATION` — is classified, and the probe enumerates them rather than assuming
it. The exposure is to the *next* status this lane adds, and R01 through R05
have added semantics every day this week. The repair is to make the mapping
exhaustive: known refusals 1, known proceed-verdicts 0, anything else
`UNVERIFIED` / 2. That is a change to a tool, not to this round, so it is not
made here; it is routed separately and awaits a reviewer who is not me.

## 6. What I did not test

- **R04's caller bindings** — scope, allowed-pointer set, ambiguity refusal. The
  record states plainly that these are the experimenter's caller logic and not
  kernel features, so mutating them would measure the fixture, not the claim.
- **R03's mtime heuristic**, which is a property of the fixture's own `newest()`
  helper and trivially true.
- **Anything about independence.** No separate chair, no separate Chat session,
  no cross-provider replay. R04 and R05 both close by asking for exactly that,
  and this review does not supply it. A separate process is not a separate
  reasoner, and the records say so first.
- **R05's semantic-condition question.** Whether a changed *label* is a changed
  *condition* cannot be decided by this harness; the record names that limit.

## 7. Evidence binding

- WHAT WAS MEASURED: artifact identity under two hash functions; reproduction of
  three certificates against their committed stdout; whether six named
  assertions discriminate the published kernel from six perturbed ones; whether
  any top-level status reachable today falls outside the exit allowlist.
- SCOPE: the six artifacts at head `80fde0fcfb0e`, the pinned R03 capsule
  `03a92ebd8c4b` and installer `f09678c6d9c2`, on CPython 3.13.18, Linux.
- METHOD: delivery package rebuilt from the two pinned blobs; each certificate
  executed once and compared byte for byte; each mutation applied to a fresh
  copy with its anchor asserted unique and the mutated file asserted changed;
  three mutations re-pinned through capsule and harness so they reach the
  running kernel.
- EVIDENCE LOCATION: `claude_rev_r03_authority_arms.py` and its `.log` beside
  this file.
- LIMITATION: single execution per certificate rather than the author's two;
  §6 lists what was not attacked; the fail-open in §5 is demonstrated only under
  mutation and is unreachable with today's status set.
- EVIDENCE CLASS: **MEASURED** for identity, reproduction and all six arms.
  **DERIVED** for "no reachable status is affected today", which rests on
  enumerating the status literals of three modules rather than on exercising
  every path that can produce one.

## Verdict

**No changes requested.** The three records are accurate where I could check
them, their limits are stated before a reader has to ask, and the guards their
conclusions depend on bite when attacked. R05 in particular answers a specific
earlier review finding instead of restating the original claim.

Authority boundary: review only. No file outside this `reviews/` directory is
modified by this change, and none of the reviewed artifacts is touched. The
exit-mapping repair in §5 is not made here.
