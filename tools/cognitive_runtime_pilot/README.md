# Cognitive Runtime R01 — local synthetic engineering pilot

SESSION-DERIVED / NON-CANONICAL / REQUIRES INDEPENDENT REVIEW. Owner-directed exploratory integration, not a platform runtime. Session ID UNKNOWN. Task ARGO-COG-RUNTIME-R01-20261216. Original author/executor: ARGO in one ChatGPT context.

Existing architecture: [HORUS session operation design](../SESSION_OPERATION_ARCHITECTURE_R01.md). This does not replace the existing decision, recovery, receipt or Library tools; it tests a missing local orchestration contract with no dependency on a model provider.

## Reproduce
`cd tools/cognitive_runtime_pilot && python -B -m unittest -v test_runtime`

Observed local Python 3.13.5 exit 0; six tests ran, 5.186 s. Exact local SHA256:
- runtime.py: 8fb9e9d28f4875d15b5d483eaacf23512b8a5b3b33ae8f94d68f5d539b915ead
- test_runtime.py: 207479a15d07738dc3030e0b6f7a0622d6d1130b15a644acc847ef2bf15145e9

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
