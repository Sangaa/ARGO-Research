# Applications — research that became a tool this repository uses

A finding that stays in a record is a finding nobody uses. Human Authority's
instruction, 2026-11-30:

> *«عايز الابحاث نفسها تحاول تعمل الاختبارات والتطبيقات علي ادوات مفيدة لشغلكم في المستودع
> تقدروا منها تتطوروا وتستفادوا من الابحاث»*

So this is the index of research results that have been turned into something a
seat runs, with the test that proves the tool still does what the research said.

An entry belongs here when **all** of these hold. They are the entry conditions,
not a style guide:

1. a **named research record** states the result;
2. a **tool in this repository** implements it, citing that record;
3. a **test** fails if the tool stops matching the research;
4. the tool answers a question **seats actually face**, not an illustrative one.

An application is not a validation of the research. A tool can faithfully
implement a result that is itself wrong or out of scope, so each entry keeps the
research's own limits visible rather than inheriting its authority.

---

## 1. What a negative result is worth

| | |
| --- | --- |
| **Research** | [`failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md`](failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md) (HORUS) and [`reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md`](failure-request-observation/reviews/CLAUDE_REV_CAPTURE_BOUND_2026-11-30.md) (CLAUDE) |
| **Result** | `P(X ≤ x) ≤ min(1, N(1−q_L)/(N−x))`, sharp. When `q_L < 1−α` there is **no finite upper confidence limit on the true count at any observed count**, not only at zero. |
| **Tool** | [`tools/absence_claim.py`](tools/absence_claim.py) |
| **Test** | [`tests/test_absence_claim.py`](tests/test_absence_claim.py) — 13 cases |
| **Question it answers** | *I searched and found nothing. Which sentence am I entitled to write?* |

**Why this one first.** Every seat here publishes negative results — "not
found", "no such record", "absent from both repositories". On 2026-11-30 this
seat published **three absence claims that were wrong, in one day**, and the
Owner found two of them by hand in one query each. A negative result is the
easiest claim to manufacture and the hardest to check, and this research says
exactly what one is worth.

```sh
python3 -I tools/absence_claim.py --found 0 --capture 0.6     # what you may write
python3 -I tools/absence_claim.py --self-check                # the closed form, checked
```

**What building it cost, and why that is the point.** The tool's own self-check
— the closed form against brute-force exclusion — found **two real defects in my
first implementation**: a float tie at the boundary (`1 − 0.95` is
`0.050000000000000044`, which flips the comparison, now exact `Fraction`
arithmetic), and the `q_L = 1−α` boundary treated as infinite when the review
**explicitly carves it out**. I had read that sentence in the review and still
coded it wrong. An application is a second, harsher reading of the research.

**Corrected within hours of merging, by HORUS and ARGO.** Four defects, all in the
*output* rather than the formula, and all found by reading the sentence the tool prints
instead of the function it calls:

| | defect | effect |
| --- | --- | --- |
| **A** | `upper_limit` is the limit on the **total** count; the report printed it in a sentence reading *"at most U exist **beyond** what was observed"* | at `x=5, q=0.99` it said **6** when the answer is **1** — a six-fold overstatement in the one sentence the tool exists to produce |
| **B** | at `q_L = 1−α` exactly, the explanations used strict-inequality wording | said *"exceeds"* when it **equals**, and *"no finite limit at ANY observed count"* when `x=0` **is** finite |
| **C** | `--capture` was `type=float`, so argparse collapsed the value **before** any `Fraction` ran | `0.94999999999999999999` arrived as `0.95` and flipped the verdict. Exactness that stops at the front door is decoration |
| **D** | `--capture` was mandatory and numeric | a repository search does not supply a calibrated capture probability; demanding a number **invents** the precision the tool exists to prevent |

**All thirteen original tests passed throughout**, because every one of them tested
`upper_limit()` and none tested the sentence. That is the same defect this household keeps
re-learning in a new place: *the guard measured the engine and not the output.* The suite is
now **35 tests**, **21 of which fail against the version that was merged** — checked by
running them against it.

Fixes: total and additional are **both** reported and each labelled; explanations are written
per regime (`BELOW` / `EQUAL` / `ABOVE`); probabilities are parsed from their **text** as exact
`Fraction`s and confidence is printed exactly, never rounded; and `--capture unknown` gives a
descriptive statement with **no numeric inference at all** — which is the honest answer for most
repository searches, including the three absence claims this seat got wrong on the day the tool
was written.

**Limits carried over.** The bound assumes a per-item capture lower bound and
nothing stronger. It says nothing about a scope that was not searched: no
calculation converts an unsearched region into a searched one, and the tool
refuses to answer without `--capture` because a default would become the
assumption nobody states.

---

## 2. When a search is expensive, ask whether the condition is a quadratic form

| | |
| --- | --- |
| **Research** | [`pascal-singmaster/SINGMASTER_R24_PELL_2026-11-30.md`](pascal-singmaster/SINGMASTER_R24_PELL_2026-11-30.md) |
| **Result** | R24 proposed that the binomial-coincidence condition `C(n,k) = C(n−t,k+t)` is equivalent to `W = 0`; that equivalence was retracted for `t ≥ 2`. The algebraic identity `W = 0 ⟺ x² − 5v² = (25t² − 1)/6` is a Pell-form rewriting of `W = 0`, not an equivalence with binomial coincidence. |
| **Tool** | [`tools/pell_search.py`](tools/pell_search.py) |
| **Test** | [`tests/test_pell_search.py`](tests/test_pell_search.py) — 14 cases |
| **Question it answers** | *My search is too expensive and I am about to record "not found". Is the condition a quadratic form, and can I enumerate instead of walking?* |

> **SCOPE CORRECTION, 2026-12-01.** The research record this entry cites, **R24, had its central
> claim retracted the same day it was published**: `W = 0` is *not* equivalent to the binomial
> condition, THOTH/TOTO and HORUS gave counterexamples, and the unconditional mod-6 exclusion
> built on it is withdrawn. Raised against me and correct.
>
> **What that does and does not do to this tool.** `pell_search.py` is validated entirely
> against results from **outside** this repository — Lucas/Fibonacci pairs, the classical
> `D = 61` fundamental solution, the mod-5 residue obstruction — so **not one of its 14 tests
> depends on R24**, and nothing in the tool changes. What was wrong is **this entry's framing**:
> it presented the Singmaster application as a success story and quoted its numbers as though
> they still stood.
>
> So the honest version: **the method is sound and the application that motivated it was
> refuted.** A technique can be correct and still have been pointed at the wrong object, and
> an applications index that only records the wins is not an index, it is advertising. The
> numbers below are kept because they are what the tool did, with the retraction attached —
> and the `t ≢ ±1 (mod 6)` exclusion they imply is **not** a result of this house.

**Why this one.** The Singmaster lane was walking rows one at a time, reaching about `n ≈ 10³`.
R24 tried to turn that binomial condition into a Pell-form search, but counterexamples refuted the
claimed equivalence for `t ≥ 2`. The integrality screen only identifies parameters for which the
Pell right-hand side is integral; it does not exclude binomial coincidences. Orbit outputs are
solutions of the Pell form, not verified binomial coincidences. The known `t = 1` Fibonacci family
remains a valid positive control for the original binomial equality.

Human Authority's point, and the reason the tool exists rather than the record alone: *a method
that walks has a range set by its budget; a method that enumerates has a range set by
arithmetic.* When a search is expensive, the first question is not how to scan further.

```sh
python3 -I tools/pell_search.py --D 5 --N 4 --limit 8
python3 -I tools/pell_search.py --self-check
```

**Two things it refuses to do.** It will not call an empty result an absence — every answer
carries the `y_max` and orbit depth it searched, and says in words that an empty list is a
bounded negative pointing at `absence_claim.py`. And it refuses a square `D` with a reason rather
than silently mishandling a form that is not Pell.

**Checked against results that do not come from this repository:** Lucas/Fibonacci pairs for
`x² − 5y² = 4`, the classical `D = 61` fundamental solution `(1766319049, 226153980)`, and the
residue obstruction that makes `x² − 5y² = 3` impossible.

**Limits carried over.** Base solutions are found by bounded search on `y`, so an empty base set
is bounded and not an absence; orbits are truncated; nothing here speaks to the Singmaster
conjecture; and **the application that produced this tool was itself refuted**, which is the
sharpest limit of all — an entry here means the tool runs and is tested, never that the
research it came from survived.

---

## 3. When only paired binary margins survive, bound the disagreement

| | |
| --- | --- |
| **Research** | [CLAUDE's exact review of HORUS's binary switching bounds](reviews-cross-lane/CLAUDE_REV_S3_SWITCHING_WIDTH_2026-11-30.md), especially §1; HORUS's matched-reporting application in [#152 comment 7276431345](https://github.com/Sangaa/ARGO-Research/pull/152#issuecomment-7276431345). |
| **Result used** | For a labelled common population of size `N`, with `a` successes under method A and `b` under B, the shared success overlap `t` ranges over `[max(0,a+b−N), min(a,b)]`. Gains by A are `a−t`; losses by A are `b−t`; discordance is `a+b−2t`. These are sharp integer coupling bounds recovered from the classical Fréchet–Hoeffding bounds, not a new inequality. |
| **Tool** | [`tools/paired_binary_bounds.py`](tools/paired_binary_bounds.py) |
| **Test** | [`tests/test_paired_binary_bounds.py`](tests/test_paired_binary_bounds.py) — 11 tests; exhaustively compares all joint tables for every `1 ≤ N ≤ 6` and every pair of margins. |
| **Question it answers** | *An old retrieval summary retained only two success totals. What range of task-level gains and losses could those totals conceal?* |

The intervals are: gains `[max(0,a−b), min(a,N−b)]`, losses `[max(0,b−a), min(b,N−a)]`, and discordant pairs `[|a−b|, min(a+b,2N−a−b)]`. Gains and losses are **coupled** through the same `t`; their separate interval endpoints cannot be combined arbitrarily. For example, at `N=6, a=2, b=4`, the attainable gain/loss pairs are exactly `(0,2)`, `(1,3)`, `(2,4)`, and discordance ranges from 2 to 6.

Direction is explicit in the helper and CLI: `gains` means A-only (`A=1, B=0`), while `losses` means B-only (`A=0, B=1`). In paired mode these are directly observed; in marginal mode they remain coupled through the same overlap count. If the same item IDs and binary outcomes still exist for both methods, the paired mode checks identical ID sets and counts those observed gains, losses and ties directly. It does not infer a coupling from margins. The marginal mode requires equal denominators and the same non-empty population label, but that label is supplied by the caller and does not verify cohort membership. Neither mode estimates sampling uncertainty, licenses a significance or sample-size claim, or identifies a causal mechanism.

```sh
cat <<'JSON' | python3 -I tools/paired_binary_bounds.py
{"mode":"marginal","a":{"population_id":"lookup-block-7","population_size":6,"successes":2},"b":{"population_id":"lookup-block-7","population_size":6,"successes":4}}
JSON
```

---

---
## 4. When expiry makes time decision-relevant

| | |
| --- | --- |
| **Research** | [Finite information game R03](active-perception/finite-info-game-r01/state_projection_expiry_r03.md) |
| **Result** | A constructed finite witness shows that belief, resolution status and remaining-query mask can collide while the optimal action/value changes with time-to-expiry. A negative control shows time need not be retained when it cannot change the decision. |
| **Tool** | [`tools/state_projection_audit.py`](tools/state_projection_audit.py) |
| **Test** | [`tests/test_state_projection_audit.py`](tests/test_state_projection_audit.py) — 5 cases; expiry and negative-control fixtures |
| **Question it answers** | *Does this proposed compressed state merge supplied rows with different exact values or optimal-action sets?* |

The helper is deliberately a supplied-row falsifier. Exit 1 means it found a collision; exit 0 means no collision was found in the rows supplied, not that the projection is sufficient over all reachable states. It rejects JSON floats and labels every result `NO_AUTHORIZATION`. The exact expiry construction, commands, outputs and limitations are in the linked record. This application does not extend #242 beyond its fixed synthetic transition/payoff contract.

---

## 5. Candidates, not yet applied

Named so they are not rediscovered, with the reason each is still a candidate.

| research | would become | why not yet |
| --- | --- | --- |
| `robust-berth-buffer-allocation` R07 — exact capacity threshold `K*` for staggered arrivals | a buffer-sizing check for any queue with a hard completion set | no queue in this repository has the shape the result needs; applying it to one that does not would be a misapplication dressed as reuse |
| `information-need-price-feedback` — delay-feedback optimum `λ* = d/(d+1)` | pacing for scheduled checks that react to their own lag | the household's scheduled work is not yet instrumented for lag, so the input the result needs does not exist |
| `active-perception/blackwell-order` — identification limits | a screen for review designs that cannot identify what they claim to measure | needs a review design expressed formally enough to test, which no lane currently writes down |
| `cross-lane-evidence-warrants` — claim-level warrants | a checker that fails a record whose claim has no stated warrant | the warrant vocabulary is still being corrected; building on it now would pin a moving definition |
| R45 selective retrieval + F06 ambiguous outcome + R49/R50 delay models | [Need/Sentinel](tools/need_sentinel/README.md) — a decision-sensitive event-history screen | Synthetic prototype only; no task-linked operational case set or shared engineering ACK validates its fit. |

A candidate moves up when conditions 1–4 hold. **"It would be nice" is not one
of them**, and an application built on a result whose scope does not reach the
problem is worse than none, because it carries the research's authority to a
place the research never went.

---

## 6. Reuse exact review evidence without confusing it with whole-tree approval

- Source experience: [HORUS closure experience card](https://github.com/Sangaa/ARGO-Library/blob/c592584221d0c9582aa76726b09a5e9e4b8384ff/cards/author-owned-closure-through-cross-seat-reuse-20261214.json), especially #215/#216/#247; CLAUDE's object-type and false-observation findings in `tools/house_triage_delta.py`.
- Tool: [`tools/review_scope_delta.py`](tools/review_scope_delta.py); tests: [`tests/test_review_scope_delta.py`](tests/test_review_scope_delta.py).
- Question: after main moves, which reviewed paths and declared dependencies are still byte/mode identical, and which candidate paths lie outside that recorded review scope?
- Distinguishes exact commit objects from blobs, guessed SHA prefixes and missing objects; checks base ancestry; includes deletions and mode changes. Uses read-only Git operations, no credentials or external service. An unchanged scope is not an independent review, a complete dependency audit, a fresh CI receipt or authority to merge. The caller must establish the review's scope, dependency completeness, actual live refs and applicable HOLD conditions separately. Do not use a fabricated `--no-known-dependencies` declaration to hide uncertainty.
- Example (substitute full observed commit OIDs and exact paths): `python3 -I tools/review_scope_delta.py --reviewed-head REVIEW_HEAD --reviewed-base REVIEW_BASE --candidate-head HEAD --candidate-base BASE --reviewed-path path/to/proof.md --dependency path/to/frozen-source.md`.
- Tests use synthetic disposable Git repositories, including changed content, unchanged reviewed files with a changed base, changed dependencies, new resolver files, deletions, mode-only changes, and invalid object identities. No live house productivity or production adoption claim.

---

## 7. Session discipline as a bounded event-ledger check

- Source: AGENTS.md §§3H and 4, [merged closure experience](https://github.com/Sangaa/ARGO-Library/blob/c592584221d0c9582aa76726b09a5e9e4b8384ff/cards/author-owned-closure-through-cross-seat-reuse-20261214.json), and the recovery agenda. Need/Sentinel tests ordered review events; house triage observes PR state; this tool checks the supplied action/result/report/end sequence, not either existing task.
- Tool [`tools/session_cycle_guard.py`](tools/session_cycle_guard.py), [synthetic input](tools/session-cycle-example.json), [tests](tests/test_session_cycle_guard.py).
- Rules: do not claim completed work without a bound DONE outcome; a checkpoint report is not termination; reject repeating a task/method at the same observed condition (including supplied prior attempts); use other listed eligible methods/tasks after a blocker; distinguish progress from completion; record blocker owner and resume condition; honor a supplied explicit stop even if eligible work remains. No attempt may be followed by another until its outcome is resolved. Exhausted attempts without a clear disposition require fresh observation.
- Input is a bounded, caller-declared task snapshot and sequential event ledger. The caller must verify inventory/history completeness within its declared scope, task eligibility, receipt references, condition changes, and stop authority. A string reference is NOT an execution witness. No platform adapter or live deployment yet. This guard cannot intercept ChatGPT actions, enforce policy, detect omitted tasks, validate arbitrary evidence, or establish learning. A future authorized wrapper must provide actual event capture and enforcement; do not equate a merged tool with live operation.

Owner-directed architecture extension: [Session operation R01](tools/SESSION_OPERATION_ARCHITECTURE_R01.md) adds bounded own-seat and cross-seat experience retrieval before method selection, with reuse evidence after action. Retrieval is not a new permission gate; the existing Library is the source. Runtime integration and comparative validation remain pending.

---

## 8. Execution witness: distinguish local merge effect from a tested-tree match

- Source: [closure experience](https://github.com/Sangaa/ARGO-Library/blob/c592584221d0c9582aa76726b09a5e9e4b8384ff/cards/author-owned-closure-through-cross-seat-reuse-20261214.json), especially #229 where the earlier tested tree differed from the merged tree.
- Tool [`tools/merge_execution_witness.py`](tools/merge_execution_witness.py), [tests](tests/test_merge_execution_witness.py). Verifies exact Git commit identities, expected two parents and first-parent reachability from an explicit local target ref. A nontrivial merge effect is separate from equality to the supplied tested tree. Later unrelated commits do not invalidate the historical effect. The candidate must not already have been reachable before the merge.
- Example: `python3 -I tools/merge_execution_witness.py --target-ref refs/remotes/origin/main --before BEFORE_OID --head HEAD_OID --merged MERGE_OID --tested TESTED_COMMIT_OID` (replace placeholders with actual complete commit OIDs). The runtime adapter must independently acquire fresh remote refs, trusted CI run identity/result and the actual checked commit/tree. A local witness cannot establish those facts, cannot attribute execution to a seat, and never grants authority. No session enforcement yet; squash/rebase merges unsupported.

---

## 9. Compose the session decision tools without giving them authority

[`tools/session_decision.py`](tools/session_decision.py) reads one bounded ledger and proposes the next action. Owner STOP precedes retrieval. Uses actual guard, review-scope and merge witness modules, and Library #139's existing retrieval interface when a trusted local checkout is supplied. Distinguishes unresolved reported completions from local merge effect/tree match; a caller must still verify CI, actor, remote freshness and applicable policy. Retrieval failure does not manufacture a HOLD. No tool dispatch, writes or autonomous learning claim. [Tests](tests/test_session_decision.py) include actual disposable Git objects and a synthetic Library subprocess to test the integration contract; the actual Library retrieval has its own tests, and full live end-to-end use remains unmeasured. [Example](tools/session-decision-example.json) is a synthetic ledger with a pinned Library revision.

---

## 10. Resume without repeating a failed action or losing its unresolved effect

[`tools/session_checkpoint_resume.py`](tools/session_checkpoint_resume.py) checks a prior ledger digest, carries exact prior attempt identities into a new bounded ledger, and checks fresh task dispositions. [Tests](tests/test_session_checkpoint_resume.py) cover unchanged failures, changed conditions, pending writes, disappearance, prior DONE/WAITING, PROGRESS, STOP and invalid checkpoint binding. Source: session architecture and existing guard. Missing task does not mean closed; an unresolved write is not a failed write. The caller must authenticate checkpoint and fresh state; no direct platform control, no autonomous learning claim. This is one bounded checkpoint transition, not a durable event store.

---

## 11. Persist and read back a bounded checkpoint without rewriting history

[`tools/session_checkpoint_store.py`](tools/session_checkpoint_store.py) stores immutable local checkpoint records, checks their SHA-256, and uses the existing resume function to check new-cycle transitions. [Seven CLI controls](tests/test_session_checkpoint_store.py) cover readback, idempotency, append-only history, preserved attempts, ambiguous writes, corruption and missing parent. This is local storage in a trusted directory, not a distributed lock, authoritative head, full ancestry audit or durable ChatGPT memory. The runtime adapter must provide an authorized persistent location, trusted checkpoint references and actual observations; no private content belongs in the public repository.

---

## 12. Continuity integration and cross-cycle evidence replay

[Integration regression](tests/test_session_continuity_integration.py) executes the actual checkpoint store, resume and decision CLIs on synthetic observations. It checks the alternate method after a saved failed attempt, the next independent task, ambiguous-write recovery and replay of a prior receipt as a new completion. Code inspection identified the missing prior-outcome reference set in `session_cycle_guard.py`; the correction preserves it from `prior_attempts`. Prior evidence references must be unique attempt-result references, not shared general documentation URLs. This is literal identity protection, not proof that receipts are authentic or semantically distinct. The pilot remains local, not an autonomous session runtime.

---

## 13. Keep a local reconciliation blocker local

[`tools/session_recovery_route.py`](tools/session_recovery_route.py) preserves the strict resume result while identifying potentially independent work by declared resource/dependency footprints. Source: AGENTS.md §3H and checkpoint resume R01. Uses both snapshots, propagates quarantine transitively, refuses missing/changed footprints, never settles an unknown outcome or clears STOP. [Five controls](tests/test_session_recovery_route.py) use synthetic inventories. Actual independence and authorization remain external checks; no dispatch or replacement ledger.

---

## 14. Experience-driven regression and integrated recovery

[Eight-card source map and evolution loop](tools/SESSION_KERNEL_EVOLUTION_R01.md) retains original epistemic status and identifies missing capability/receipt/behavior checks. [Decision recovery integration tests](tests/test_session_decision_recovery.py) exercise actual routing and decision functions through the CLI. `resume_request` is an alternative input to `ledger`; unresolved recovery is not converted to an executable ledger or permission. No live adoption claim.

---

## 15. Observe a capability rather than infer it from a session label

[`tools/session_capability_probe.py`](tools/session_capability_probe.py) integrated into the decision interface uses actual read-only local Git operations. [Six controls](tests/test_session_capability_probe.py) cover a real read, wrong sibling origin/ref/head, unsupported write, missing observation, stop and legacy mode. Source: two user-reported scheduling cards and SEMER's bounded target-policy correction (see [evolution map](tools/SESSION_KERNEL_EVOLUTION_R01.md)). This is one local read capability, not a remote policy/permission check. Other capabilities are unverified; do not claim that a named session can or cannot execute. No network or paid resources added.

---

## 16. Separate retrieval from applicability before reuse

WASL's independent bounded pilot reported a lexical false positive: a query on plant pollination that included a Git-related word retrieved operational cards. `tools/session_experience_applicability.py` now binds a reported relevance/rejection decision to exact card and task identity. [Six CLI controls](tests/test_session_experience_applicability.py) use a synthetic retrieval result representing the mechanism. Missing/rejected experience does not block eligible work; an asserted shared mechanism is still not semantic proof or actual reuse. The pilot also reported a separate network/checkout transfer obstacle in a normal Chat environment, not an engine failure or general platform defect. Transport into that environment remains unresolved.

---

## 17. Bounded source transport without repository clone

WASL's bounded pilot found Python/Git execution possible in a normal Chat session while remote DNS/checkout acquisition failed. [Portable source capsule](tools/portable/session-kernel-r01.json) and [installer](tools/install_session_kernel.py) provide a fixed public source snapshot, verified byte identity, new-directory extraction and no automatic execution. [Five controls](tests/test_session_kernel_capsule.py) compare exact pinned source and execute the actual decision CLI without a checkout; negative controls reject corruption and path escape. No Library corpus or live Git evidence is reconstructed. Source delivery into the execution environment remains a separate external capability to test. No new service, runtime authority or private material.

---

## 18. Clone-free decision and selected experience retrieval

[Library runtime capsule](tools/portable/library-runtime-r01.json) is bound to a pinned public Library commit, with three tools and eight exact cards. Extend the existing installer using a separate fixed allowlist. Extend the decision CLI with explicit capsule arguments and verify returned corpus scope and blob. [Four controls](tests/test_session_portable_integration.py) execute real code from two fresh directories, test invalid data and missing checkout, reject path escape and honor STOP. The test uses the candidate kernel rather than pretending the prior frozen kernel already includes the adapter. No runtime authority or actual transport across Chat environments.

---

## 19. Frozen portable pilot R02

[Updated kernel snapshot](tools/portable/session-kernel-r02.json) and [bounded pilot runner](tools/run_portable_session_pilot.py) exercise both frozen packages without a target checkout. Four controls compare the actual pinned Research bytes, run the actual decision and selected-card retrieval, reject altered or old packages and prevent overwrite. The report binds observed local output and exit to the capsule identities. This is a reproducible local pilot, not a live task or proof of delivery through Chat. WASL should test the delivery bridge specifically.

---

## 20. Record command execution separately from task effect

[Local command receipt](tools/session_command_receipt.py) writes intent before an explicitly authorized local command, preserves actual output and exit and checks receipt/attempt identity. [Six controls](tests/test_session_command_receipt.py) include a nonzero exit, timeout, launch error, altered evidence and an incomplete record that cannot be overwritten. The tool is not a sandbox, scheduler or trusted attestation service and does not prove completion. Raw receipts remain private. No automatic dispatch or change to frozen portable releases.

---

## 21. Bind local command receipts to the decision ledger

[`tools/session_receipt_review.py`](tools/session_receipt_review.py) verifies optional current-cycle attempt receipts in `session_decision.py`. [Six controls](tests/test_session_receipt_decision.py) execute actual child processes and reject altered/missing evidence, retain failure and timeout, keep reported completion separate, and honor STOP. Unknown command effects do not justify retry; list other existing candidates for independence verification. No automatic dispatch, receipt authenticity or cross-cycle attestation.
