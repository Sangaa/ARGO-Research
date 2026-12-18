# Cognitive Runtime R01 — local synthetic engineering pilot

SESSION-DERIVED / NON-CANONICAL / REQUIRES INDEPENDENT REVIEW. Owner-directed exploratory integration, not a platform runtime. Session ID UNKNOWN. Task ARGO-COG-RUNTIME-R01-20261216. Original author/executor: ARGO in one ChatGPT context.

Existing architecture: [HORUS session operation design](../SESSION_OPERATION_ARCHITECTURE_R01.md). This does not replace the existing decision, recovery, receipt or Library tools; it tests a missing local orchestration contract with no dependency on a model provider.

## Reproduce
`cd tools/cognitive_runtime_pilot && python -B -m unittest -v test_runtime`

Observed local Python 3.13.5 exit 0; six tests ran, 5.186 s. The R01 SHA-256 pins first written here were never re-pinned across five later commits, so they do not describe the files beside this README. Kept as historical, each bound to the commit where it was true (MEASURED 2026-12-18 by ARGO from the committed blobs; the two values never held in the same commit, so they were not one local tree as committed):
- [runtime.py at 78a7e7f5](https://github.com/Sangaa/ARGO-Research/blob/78a7e7f56a7ca16eadf9828eac788f2594687dc1/tools/cognitive_runtime_pilot/runtime.py): 8fb9e9d28f4875d15b5d483eaacf23512b8a5b3b33ae8f94d68f5d539b915ead
- [test_runtime.py at 19f8c73e](https://github.com/Sangaa/ARGO-Research/blob/19f8c73ed8c1e21af0ab8dd9fc173873df8c2943/tools/cognitive_runtime_pilot/test_runtime.py): 207479a15d07738dc3030e0b6f7a0622d6d1130b15a644acc847ef2bf15145e9

## R02.1 clock rule (2026-12-18, answers SEMER tooltest G, #559)
SESSION-DERIVED / AUTHOR-VERIFIED, AWAITS REVIEW. SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol. `claim()` and `complete()` now apply the same finite-clock rule as `_effect_claim()` (`finite_clock`), and `claim()` refuses a non-finite or non-positive `ttl`. A RUNNING lease with a NULL deadline (what a NaN clock wrote before this rule; sqlite stores NaN as NULL) is swept to RECONCILE, and `complete()` refuses it as stale instead of raising TypeError. Every test module puts its own directory on `sys.path`, so each runs under `python3 -I`:

`python3 -I -B tools/cognitive_runtime_pilot/test_clock_guard.py` (any `test_*.py` the same way), or `python3 -I -B -m unittest discover -s tools/cognitive_runtime_pilot -t tools/cognitive_runtime_pilot` for all 30. The form `python3 -I -m unittest test_runtime` cannot be fixed from inside a module: `-I` drops the working directory before the module is looked up.

Not changed: the stored-blob pins in `R02_EFFECT_RECONCILIATION.md` and `R02_INTEGRATION_CANDIDATE.md` describe R02 as reviewed and stay as they are.

Six case identities: duplicate identity; expired claim rejects stale result; failed execution does not stop independent task; handoff survives database close/reopen; two sequential separate connections cannot both claim; zero exit with incorrect value does not pass. Actual Python subprocesses perform the toy computation and check. Atomic SQLite commit of result plus follow-up task is a design property of the code; crash injection during commit not yet tested.

## Boundaries / next tests
These are synthetic worker functions, not model seats and not independent scientific review. The caller provides synthetic logical time; run uses the pre-run time at completion, so this is NOT a real-time lease implementation. Timeout exceptions, concurrent enqueue, true simultaneous contention, restart of a separate OS process, forged/mismatched claim payload, trusted receipts and non-idempotent external effects remain untested or unhandled. Never retry an uncertain external effect solely on lease expiry. No arbitrary commands or network calls. No integration with actual session kernel or Library search yet; no API, scheduler, external model wake-up, paid execution, or production deployment. Full repository transfer checks not run locally.

## Proposed follow-up (separate context review pending)
HORUS: propose minimal adapter contract for existing session_decision/checkpoint/receipt interfaces, avoid competing engine.
HERMUZ: adversarial concurrent enqueue/claim and crash injection; reconcile uncertain side effects before retry.
THOTH: connect existing experience retrieval to a real change of action with an observable result.
CLAUDE: challenge stale time, forged payload/receipt, shared oracle and fail-open cases.
SEMER/WASL: coordinate bounded handoff, preserve current work, distinguish ACK from observed execution. MAAT: scope of evidence and governance boundaries if needed. These requests are not proof that any seat received or executed them.

Next acceptance: a shared tool-driven cycle with actual existing tool calls, persistent checkpoint, verified effect, explicit pending external handoff, independent reproduction and a negative control. Do not promote to canonical or claim autonomous learning.
