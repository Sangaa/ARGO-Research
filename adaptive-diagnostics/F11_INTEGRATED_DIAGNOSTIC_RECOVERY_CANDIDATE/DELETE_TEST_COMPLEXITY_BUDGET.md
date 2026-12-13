# F11 — DELETE TEST / COMPLEXITY BUDGET

Goal:
try to remove mechanisms from the candidate before adding architecture.

## Mechanism: explicit candidate set / uncertainty

Delete it:
force every incident into one fault label.

Breaks:
- F00 observational ambiguity;
- unknown-fault handling;
- common-safe-action reasoning.

Disposition:
`KEEP WHEN DIAGNOSIS IS NONTRIVIAL`.

For trivial exact invariants, a candidate set may collapse to one boolean condition.

## Mechanism: observation quality / reliability

Delete it:
treat every sensor as perfect.

Breaks:
- F04 noisy-sensor case where one bad observation hard-deletes the correct class.

Disposition:
`KEEP WHERE OBSERVATIONS CAN BE NOISY / STALE / DELAYED`.

Do not add probability machinery to exact local invariant checks unnecessarily.

## Mechanism: temporal history

Delete it:
retain only current symptom.

Breaks:
- F08 pattern/context discovery;
- F09 fault classes requiring prior sequence.

Disposition:
`KEEP ONLY THE MINIMUM HISTORY REQUIRED BY THE DIAGNOSTIC GOAL`.

## Mechanism: open-world MODEL_CONTRADICTED state

Delete it:
classifier must always return a known class.

Breaks:
- F00 unknown-fault contradiction test.

Disposition:
`KEEP`.

This can be a single explicit terminal state, not a complex subsystem.

## Mechanism: authority gate

Delete it:
technical capability implies permission.

Breaks:
- F07 signing-key example;
- protected business/security boundaries.

Disposition:
`KEEP FOR EVERY MUTATING REPAIR`.

## Mechanism: reconstructibility / reversibility gate

Delete it:
"cache" or local data may be destructively reset.

Breaks:
- F02 pending mutation/local draft preservation.

Disposition:
`KEEP FOR DESTRUCTIVE OR DURABLE-STATE ACTIONS`.

## Mechanism: idempotency / remote-effect gate

Delete it:
retry ambiguous remote mutation blindly.

Breaks:
- F06 duplicate business effect.

Disposition:
`KEEP WHEN ACTION CAN CROSS A REMOTE OR IRREVERSIBLE EFFECT BOUNDARY`.

## Mechanism: post-repair verification

Delete it:
execution success becomes repair success.

Breaks:
- F11 VERIFY_FAIL scenario;
- hides ineffective or harmful mitigation.

Disposition:
`KEEP FOR EVERY AUTOMATED REPAIR`.

## Mechanism: tamper-evident evidence integrity

Delete it:
ordinary logs remain editable/truncatable.

Breaks:
- F05 historical integrity when later proof matters.

But:
many low-value local diagnostics do not justify cryptographic anchoring.

Disposition:
`OPTIONAL / EVIDENCE-VALUE GATED`.

## Simplicity result

The candidate should NOT instantiate every mechanism globally.

Use boundary-triggered controls.

Minimal invariant set for mutating self-repair:

1. observation separated from interpretation;
2. unknown/ambiguity is representable;
3. action authority is explicit;
4. destructive/external side effects have safety gates;
5. repair outcome is verified.

Everything else scales with evidence and risk.
