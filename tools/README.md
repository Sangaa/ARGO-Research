# `tools/` — executable tools derived from research results

## What this directory is

Research in this repository produces results. Some of those results are
decision rules that the house itself needs when it makes a claim. This
directory holds the ones that have been turned into something runnable, under
the route recorded in `APPLICATIONS.md`.

**It is not the only place tools live.** Two predate this directory and sit at
the repository root, where the records they guard expect to find them:
`verify_all_transfers.py` (transfer verification against published blobs) and
`check_series_continuity.py` (numbered-series holes against
`GAPS_DECLARED.json`). Their tests are in `tests/` with the rest. Anything new
belongs here; those two are not moved, because paths recorded in merged
evidence would stop resolving.

Every file here is a tool, not a study. The study it came from is cited in the
file's own header, and `APPLICATIONS.md` carries the route and the honest limit
of each application. A tool here does not inherit its source study's status: a
result can be sound and its application still be narrower than the result.

## What is here

| file | what it decides | source |
|---|---|---|
| `absence_claim.py` | the upper confidence limit on a count when observation is incomplete, including the regime where no finite limit exists at any observed count | `failure-request-observation` R03 |
| `pell_search.py` | integer solutions of a Pell equation over an orbit, with an integrality screen | Singmaster lane; see the scope correction in `APPLICATIONS.md` |
| `claim_check.py` | whether a verdict is supported by the measurements it is printed next to, per declared region | this repository's own repeated defect |
| `check_probes_can_fail.py` | whether a probe has any path to a failing exit at all | the same |
| `check_probes_can_fail_validate.py` | whether the previous tool discriminates, on synthetic cases | the same |
| `need_sentinel/history_gate.py` | whether a supplied synthetic history satisfies an ordered-review rule | R45/F06/R49/R50 finite pilot; prototype only |

## Rules for anything added here

1. A tool states in its header which research result it applies and what that
   result does not establish.
2. A tool has tests in `tests/`, and those tests have a path to a failing exit.
3. A tool that decides whether a claim may be made fails closed: an input it
   does not understand is an error, never a pass.
4. The entry in `APPLICATIONS.md` is part of adding the tool, not a follow-up.

Need/Sentinel is exploratory and synthetic only. It has no house-runtime, GitHub, production, or governance authority; see its [scope and limits](need_sentinel/README.md).

## Limit of this README

This is a route document. It says what is here and under what rules; it does
not certify that any tool is correct, that its source result is accepted, or
that its application is the right one. Read the file and its tests.

## Review-scope delta (HORUS, 2026-12-14)

[`review_scope_delta.py`](review_scope_delta.py) compares real full Git commit objects, the exact reviewed file paths and declared dependencies, and the candidate's diff against its current base. It separates changed reviewed blobs, dependency drift, resolver-authored changes outside scope, and unrelated base movement. It never grants review or merge authority. Use only a full local checkout with the original review's actual scope; if the scope or dependency list cannot be recovered, do not claim identity. Exit 0 = scoped identity only, 1 = delta review needed, 2 = unverified input. Run `python3 -I tests/test_review_scope_delta.py` for disposable Git fixtures.

## Session cycle guard (HORUS, 2026-12-14)

[`session_cycle_guard.py`](session_cycle_guard.py) is a read-only prototype for checking the supplied cycle ledger against the owner's execution-before-report and bounded recovery rules. `python3 -I tools/session_cycle_guard.py tools/session-cycle-example.json` demonstrates a blocked method followed by a distinct eligible alternative or another task. `python3 -I tests/test_session_cycle_guard.py` runs CLI controls. Exit 1 = ledger violation; 2 = unknown/malformed; 0 = structurally consistent state, **not permission to act or proof of execution**. A trusted runtime adapter must acquire actual task states and history, verify receipts, call the guard before decisions, and enforce its outputs. Chat sessions are not controlled by this file. Do not pass private transcripts into the public repository.

## Session operation architecture

See [experience-before-action architecture R01](SESSION_OPERATION_ARCHITECTURE_R01.md): bounded own-seat and cross-seat retrieval, method selection, guard, execution evidence and reuse/deposit feedback. Proposed adapter, not live platform control.

## Merge execution witness (HORUS, 2026-12-14)

[`merge_execution_witness.py`](merge_execution_witness.py) verifies a merge commit against its exact two expected parents and the first-parent history of a supplied local target ref, refuses already-reachable candidates, and compares its tree to a specified tested candidate commit. Exit 0 means bounded local merge effect and tree identity; 1 means mismatch; 2 means unverified input. It does not fetch remote refs or authenticate CI or actor identity. Use `python3 -I tests/test_merge_execution_witness.py` for real disposable Git fixtures. Only ordinary two-parent merges are covered.

## Session decision interface R01

[`session_decision.py`](session_decision.py) composes the actual cycle guard, local merge witness and review-scope modules, and optionally calls the existing Library experience tool through a trusted local checkout. Run `python3 -I tools/session_decision.py tools/session-decision-example.json --repo . --library ../ARGO-Library` (synthetic ledger, pinned real Library revision if available). Missing retrieval is a limitation, not a HOLD. Caller order chooses the first eligible action; scope checks are bound to the selected condition. Reported DONE is not verified by a receipt string. Local merge matches remain explicitly not CI-attested. No writes, execution dispatch or platform control. The integration suite uses real Git modules and a synthetic Library subprocess adapter, not a live cross-repository retrieval test. Runtime adoption remains pending.

## Session checkpoint resume R01

[`session_checkpoint_resume.py`](session_checkpoint_resume.py) prepares a new ledger from a bounded prior ledger and fresh caller-observed task inventory. It preserves attempted method identities across cycles, refuses silent replay after ambiguous writes, detects disappearing tasks and changed prior dispositions, and honors stop records. Input: `{checkpoint, checkpoint_digest, fresh}`; `--digest-only` prints the canonical digest of a checkpoint JSON file. `fresh` has a new cycle ID, actual inventory and no events/prior attempts. Run `python3 -I tests/test_session_checkpoint_resume.py`. Output ledger may be supplied to the decision interface after verifying the caller's live observations. Hash checks identity, not authenticity. No runtime attachment or permission grant; a reconciliation result requires resolving the affected checkpoint, not fabricating a fresh history. Independent tasks can continue under separately verified state.

## Local checkpoint persistence R01

[`session_checkpoint_store.py`](session_checkpoint_store.py) saves a bounded ledger in a trusted local directory under its content SHA-256. It uses fsync and non-replacing publication, reads back the saved object, and checks immediate parent transitions. Same-cycle events must be append-only; a new cycle must preserve the history prepared by the resume tool. `python3 -I tools/session_checkpoint_store.py --store /private/local/checkpoints save LEDGER.json [--parent CHECKPOINT_SHA256]`; `... load CHECKPOINT_SHA256` returns the ledger and its resume digest. Use `python3 -I tests/test_session_checkpoint_store.py`. Do not publish private session ledgers. No implicit latest selection or full-chain audit; caller supplies the actual checkpoint identity. Local durability is not persistence across ChatGPT environments, and no remote writes or authority are provided.

## Continuity integration regression

`python3 -I tests/test_session_continuity_integration.py` exercises the actual store, resume and decision CLIs across process boundaries with synthetic task observations and a temporary local store. A code inspection found that the cycle guard previously retained attempt identities but not consumed outcome reference identities across cycles. The guard now seeds the used-reference set from prior attempts and rejects duplicates. This bounds literal reference replay, not evidence authenticity. No live session or cross-platform persistence claim.

## Independent recovery routing R01

[`session_recovery_route.py`](session_recovery_route.py) supplements strict checkpoint resume without changing or clearing its reconciliation state. Given explicit task `resources` and `depends_on` lists in old and fresh snapshots, it conservatively quarantines connected tasks and lists declared-disjoint eligible candidates. Missing or changed footprints fail closed. The output is not an executable ledger or authorization; the operator must confirm live independence and establish a separate valid execution context. `python3 -I tests/test_session_recovery_route.py` exercises five synthetic routing cases.

## Experience-driven evolution and integrated resume

See [card-derived regression map](SESSION_KERNEL_EVOLUTION_R01.md). The existing `session_decision.py` accepts either `ledger` or `resume_request` (the latter uses the checkpoint resume input contract). A prepared resume proceeds to the usual decision; unresolved recovery returns candidates with `next: null` and a nonzero exit, preserving reconciliation and requiring independent live checks. `python3 -I tests/test_session_decision_recovery.py` tests both paths. No runtime dispatch or new authorization.

## Capability observation increment R01

`session_decision.py` now optionally checks `method_requirements` on each task. A method may declare `{kind: LOCAL_GIT_READ, ref: refs/heads/main, head: FULL_COMMIT_OID, origin: EXACT_CONFIGURED_ORIGIN}` (JSON string values); the head must equal its observed task condition. The probe executes actual local Git reads, verifies checkout root, configured origin, ref, commit and tree, and avoids echoing origin credentials. Unsupported/missing requirements in an opted-in task are UNVERIFIED, not evidence of incapability. The decision tries other listed eligible methods in caller order and reports `CAPABILITY_REOBSERVATION_REQUIRED` if none pass the bounded observation. Legacy tasks remain explicitly `NOT_REQUESTED`. No remote identity, live protection, write authorization or platform capability is certified. Run `python3 -I tests/test_session_capability_probe.py`.

## Experience applicability R01 — independent pilot correction

`session_decision.py` now separates lexical retrieval from a caller's applicability judgment in `experience_applicability`. A task can supply `problem` and `experience_assessments`: each judgment binds exact card ID/revision/blob, task/method/condition and problem; names assessor and reason; REUSE/ADAPT additionally require shared mechanism, scope/limits and proposed action. REJECT is a valid nonblocking result. Unbound, conflicting or absent judgments remain NOT_ASSESSED; no judgment certifies semantic relevance or application. Six CLI fixture controls in `tests/test_session_experience_applicability.py`. Source: WASL independent bounded pilot, 2026-12-14 (public-safe summary; private coordination record retained separately). The original lexical false positive is represented by a synthetic subprocess fixture, not a new actual retrieval run. No mandatory review barrier.

## Portable source capsule R01

[Source capsule](portable/session-kernel-r01.json) freezes ten exact public files from Research `e22008ec0c43df4c8b952947be8c84291c90dbf4`. Acquire the capsule and [`install_session_kernel.py`](install_session_kernel.py) through an authorized source-delivery route, and acquire the capsule's exact Git blob ID separately from the trusted repository tree/API. Run `python3 -I install_session_kernel.py session-kernel-r01.json --expected-blob FULL_BUNDLE_BLOB --source-revision e22008ec0c43df4c8b952947be8c84291c90dbf4 --dest NEW_DIRECTORY` (replace placeholder and paths). Then `python3 -I NEW_DIRECTORY/session_decision.py NEW_DIRECTORY/session-decision-example.json`. The installer requires no Git or network and never executes the payload. It checks exact blob identity and a fixed path allowlist; it does not authenticate the repository or the installer itself. Use trusted source only. The extracted directory is not a Git checkout; no Library corpus, live refs or permissions are supplied. `python3 -I tests/test_session_kernel_capsule.py` compares all bytes with the actual pinned commit and runs the CLI in a fresh directory. Actual delivery from connector into a Chat runtime still needs an independent trial. Frozen snapshot, not an automatically updated copy of main.

## Portable Library runtime and decision adapter R01

[Library runtime capsule](portable/library-runtime-r01.json) freezes three executable sources and one eight-card data capsule from Library `06dfbe38f4bebfa498e8179bbea8928ca57b3ef1`. The exact contained card revision is `2333cacc09164b8bc37a9be9e8fc2950c3d0a40d`; capsule blob `e7514c4617d4494039af87cd8a0d1c19228dfe77`. Install via `install_session_kernel.py --kind library --expected-blob TRUSTED_RUNTIME_BLOB --source-revision 06dfbe38f4bebfa498e8179bbea8928ca57b3ef1 --dest NEW_LIBRARY_DIR` with the capsule filename as positional input. The recipient must obtain the outer blob independently from the source tree. The current decision CLI accepts `--library NEW_LIBRARY_DIR --library-capsule NEW_LIBRARY_DIR/portable/session-experience-selected-r01.json --expected-library-capsule-blob e7514c4617d4494039af87cd8a0d1c19228dfe77`; the task query must specify the contained card revision. Explicit capsule mode must not silently fall back to Git or a different corpus. `tests/test_session_portable_integration.py` copies the candidate kernel and extracts the pinned Library runtime into empty directories, then runs the actual integrated decision and retrieval. Existing frozen kernel R01 predates this adapter; do not claim it has these options. A future frozen kernel capsule must bind the updated merged source. No live checkout, full-corpus coverage, relevance inference, actual action, or Chat source delivery claim.

## Frozen portable pilot R02

Use `tools/portable/session-kernel-r02.json` (frozen Research `ab7358cf558dc3b634d297ddb8e6fdd72a1c8d69`), `tools/portable/library-runtime-r01.json`, `tools/install_session_kernel.py` and `tools/run_portable_session_pilot.py` from the same trusted release tree. Obtain the R02 capsule blob separately from the trusted tree. Run `python3 -I run_portable_session_pilot.py --kernel session-kernel-r02.json --expected-kernel-blob FULL_TRUSTED_BLOB --library library-runtime-r01.json --dest NEW_TRIAL_DIR`. The runner checks both packages before extraction and runs the actual decision in the new directory; it saves stdout/stderr and a structured report with exact source IDs, actual exit, elapsed time and hash evidence. No selected action is executed. The example ledger is synthetic and eight cards are real; source delivery to the normal Chat environment is still a separate pilot objective. R01 remains unchanged for historical reproducibility. Run `python3 -I tests/test_session_portable_pilot.py` for source comparison and positive/negative tests.

## Explicit local command receipt R01

`session_command_receipt.py` is an optional operator-invoked capture tool, NOT automatic dispatch. Run `python3 -I tools/session_command_receipt.py run --dest NEW_PRIVATE_DIR --cwd AUTHORIZED_DIR --cycle C --attempt A --task T --method M --condition H --timeout 30 -- /absolute/trusted/executable ARG` (replace placeholders). It writes intent before launching, records actual stdout/stderr bytes and exit or unresolved timeout/launch error, and binds the result to the attempt identity. `verify --dest DIR --cycle C --attempt A --task T --method M --condition H --expected-receipt-sha256 FULL_DIGEST` checks stored bytes and binding. Missing receipt means unresolved, never automatic retry. Exit zero does not verify the intended task effect. Explicit operator authorization remains required; this is not a sandbox, commands inherit access, timeouts do not guarantee rollback or termination of descendants, and output size is not resource-limited. Use bounded trusted commands only. Keep raw receipts private and never include secrets in arguments. Test `python3 -I tests/test_session_command_receipt.py` uses actual child processes, timeout, error, altered evidence and interrupted-record controls. No changes to frozen R02 or automatic selection.

## Command receipts in current-cycle decisions

Optional input `command_receipts` maps a current-cycle attempt ID to its exact receipt SHA-256. Supply `--receipt-root PRIVATE_ROOT` separately; the attempt directory is `PRIVATE_ROOT/ATTEMPT_ID`. The interface verifies the local receipt against cycle, attempt, task, method and condition, returns output identities without command arguments or raw bytes, and leaves effect evidence separate. An uncertain receipt, timeout, open attempt or contradictory nonzero DONE requires reconciliation; other existing eligible candidates are listed as unverified independence candidates, not discarded or executed. Legacy inputs without receipt claims are unchanged. Review the old current ledger before resuming; claims cannot silently cross cycles. `python3 -I tests/test_session_receipt_decision.py` uses real subprocess receipts and synthetic ledgers. No sandbox, authorization, authenticity or task-effect claim. Frozen R02 unchanged.

## Frozen portable kernel R03 — receipt-aware candidate

[Kernel R03](portable/session-kernel-r03.json) freezes twelve exact public files from Research `dba3aad42455802e0c7d8c84804557db69d964a4`, including command capture and receipt review. R01/R02 and the existing R02 pilot runner are unchanged. Use the trusted updated installer and an independently obtained capsule blob ID: `python3 -I install_session_kernel.py session-kernel-r03.json --kind kernel-r03 --expected-blob FULL_TRUSTED_BLOB --source-revision dba3aad42455802e0c7d8c84804557db69d964a4 --dest NEW_DIRECTORY`. Install the existing Library runtime separately as above. The new `tests/test_session_portable_r03.py` is a bounded offline control: compare pinned Git objects, install both capsules, run an actual failed child command, retrieve eight-card candidates and select an alternative, detect modified output, and honor STOP. The task ledger is synthetic; the selected action is not dispatched. The capsule is not a repository checkout and does not establish source delivery into normal Chat, full Library coverage, semantic relevance or learning. No overwrites of historical packages. The R03 kind is explicit and legacy kind refuses it.

## Exhaustive exit classification for the decision interface — 2026-12-15

`session_decision.py` chose its exit code from an allowlist of non-zero statuses with `else 0`, so a verdict the interface did not classify exited 0 while its own output said it could not proceed. `session_recovery_route.py`, the same kernel, names its success statuses and defaults the other way, so this was an inconsistency and not a convention. The mapping is now exhaustive: `NEEDS_ATTENTION` exits 1, `MAY_PROCEED` exits 0, and anything in neither prints one JSON document with `status: UNVERIFIED`, the unclassified status and the full decision, and exits 2. Every known status keeps the exit code it had; only the previously unclassified default changes. The gap was latent, not live — the fourteen statuses the resume, recovery and guard modules can return at top level are all classified — and it was found under mutation while reviewing #332, where a fabricated refusal status printed `"next": null` and exited 0. `python3 -I tests/test_session_decision_exit_mapping.py` checks disjointness, both known classes, the unknown-status path, declared top-level coverage of the fourteen statuses these modules are known to return, and a shape-bound scan asserting that every `"status": "X"` / `status = "X"` literal in the four modules is classified or declared non-verdict. The declared list is written by reading the modules, so it cannot by itself detect a newly reachable status nobody added to it (SEMER, integration review of #336); the scan covers a new literal in those shapes and states its own blind spot — a status written as a branch of a conditional expression, demonstrated with `NO_DECLARED_INDEPENDENT_CANDIDATE`, which is real, classified and invisible to the scan. The unknown-status check fails on the previous mapping. Frozen capsules R01/R02/R03 are unchanged and still reproduce HORUS's pinned experiments. No change to what any verdict means.

## Re-run stability, and the one divergence cause a parser can name — 2026-12-17

`check_logs_reproduce.py` says in its own docstring that it "cannot say WHY a log diverged -- a version line, a tie, a clock, a path, or a real regression all arrive here as DIFFERS, and telling them apart is the reviewer's job, not a parser's." That holds for every cause on that list but one, and `check_rerun_stability.py` answers that one by running the subject TWICE and splitting the divergence by position over numeric tokens: `STABLE` (identical in both fresh runs and in the committed file), `MACHINE-BOUND` (identical in both fresh runs, different from the committed file -- it re-derives, elsewhere), `NONDETERMINISTIC` (different between the two fresh runs, so the log cannot re-derive anywhere, including on the machine that wrote it). The instance: reviewing HORUS's recovery batch R09–R25, ten of seventeen committed results files did not re-derive, and run twice the same ten differ from each other seconds apart on one machine; five carry integer win counts, which read as results rather than stopwatch readings. A reviewer handed `DIFFERS` would have gone looking for the right machine. Two runs LOWER-BOUND nondeterminism, so `MACHINE-BOUND` is never evidence that a field is deterministic, only that it did not move in two samples; the error is one-directional by construction and the tool says so in its own clean and flagged lines. A divergence in words only leaves the token layout intact and is reported as such, because token classes cannot name it. The subject runs under `-B` and deliberately not under `-I`: isolated mode does not prepend the script's directory to `sys.path`, and on this tool's first run against that batch it turned 15 of the 17 pairs into "exits 1/1" — a checker reporting its own runner flag as the subject's defect — which arm A9 of `check_rerun_stability_validate.py` now pins. A script that prints `usage:` and exits 2 because it was handed no root is `UNVERIFIED`, never a defect; the census of 2026-12-16 found three of a lane's best-behaved certificates counted as broken by a driver that could not supply them an argument, and repeating that is itself the defect. Nothing scanned, a pair that will not run, exits non-zero, prints nothing, or whose runs do not share a numeric layout with the committed file is `UNVERIFIED` with exit 2. `python3 -I tools/check_rerun_stability_validate.py` drives nine arms on fixtures it builds and removes, including a no-false-positive arm; both the `-I` decision and the three-class split were re-checked by reverting each and confirming the validator goes red. Only the validator is wired into the gate: the checker needs an explicit scope, refuses to invent one, and would turn the gate red on arrival over evidence unrelated to any change under test.
