# R02 integration candidate for Cognitive Runtime R01

**Status:** draft candidate; local synthetic engineering evidence only. Not merged, not production-ready, and not an autonomous/model-session runtime.

## Provenance

Reconstructed from tools/cognitive_runtime_pilot/runtime.py at PR #425 head
ffdcfebf235a51753b8229d0b72a9f61e6ba81cb (original Git blob
c64ab4b60f9245973dded8dacce47bc0eb827292). The ephemeral candidate described in
an earlier session was not available as a file for byte-for-byte recovery. This
R02 candidate is therefore a newly reconstructed and freshly tested revision,
not a claim of byte identity with that earlier candidate.

## Integrated changes

1. enqueue starts BEGIN IMMEDIATE before reading the task identity, so concurrent
   same-ID writers serialize before SELECT/INSERT.
2. Public enqueue rejects IDs ending in /verify; the internal build-to-review
   handoff still inserts its child transactionally.
3. complete compares the claimed kind and canonical payload against the stored
   task row before interpreting the receipt.
4. Expired RUNNING tasks move to RECONCILE, not READY. This prevents blind
   replay, but there is no reconciliation resolver yet.
5. A verify receipt is accepted only when it is exactly a one-key JSON object
   whose verified value is the Boolean true; numeric 1 and 1.0 are rejected.
6. Worker subprocess timeout is 30 seconds rather than the original 5 seconds.
   This was raised after the isolated interpreter startup exceeded the original
   five-second test allowance in the execution environment.

## Reproduction

From this directory:

    python -B -m unittest discover -v

Observed on CPython 3.13.5 / SQLite 3.46.1: 13 tests passed in 39.937 seconds
(test runner; process elapsed 44.600 seconds). A non-fatal host spreadsheet-runtime
warmup traceback was emitted before unittest output; the unittest process exited
0 and all 13 cases passed. The seven integrated tests cover claim-content binding,
reserved child identity, strict Boolean verification, expired-claim quarantine
with a simulated local effect, eight concurrent identical enqueues, conflicting-
payload contention, and a real worker subprocess handoff across database
close/reopen. The original six pilot tests are retained with the expiry
expectation updated to the new RECONCILE contract.

## Evidence limits and work not included

- The effect file is a local synthetic stand-in, not a real external service.
  There is no stable external effect ID, external idempotency key, or positive
  external observation/reconciliation adapter. RECONCILE is intentionally
  a hold state, not a resolution.
- THOTH's R03 retrieval-to-action bridge and action_witness linkage are not
  integrated. No Library search engine or automatic experience retrieval is
  called by this runtime.
- Receipt trust remains a trusted-local-runner assumption. The Python class
  boundary is not a security boundary against direct database/base API access.
- The contention tests use independent SQLite connections in threads in this
  process; they are not a new multi-process stress estimate.
- No model provider, live ChatGPT session, scheduler, API, or autonomous chair
  is launched by this pilot.
- This draft does not claim exactly-once external effects, causal model learning,
  production readiness, or independent review acceptance.

## Chair contributions and remaining gates

- HERMUZ: enqueue contention and uncertain external-effect findings informed
  the transaction and quarantine changes. Still needed: stable effect identity,
  positive-observation reconciliation, and a crash-injection review of the
  integrated candidate.
- THOTH: strict typed verification and evidence/transfer distinctions
  informed the result boundary. Still needed: integrate the R03 action-witness
  bridge and verify that the retrieved experience changes an observable action
  without granting authority or marking work complete by itself.
- SEMER: reserved internal child identity boundary incorporated.
- ARGO: claim/payload binding and the bounded integrated candidate.
