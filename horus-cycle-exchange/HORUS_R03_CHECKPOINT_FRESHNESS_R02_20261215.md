# Checkpoint freshness and current observation — R02 (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. Continuation of [R01](HORUS_R03_INTERRUPTION_RECOVERY_R01_20261215.md). No new kernel component.

## Question
Does the correct historical checkpoint add value when the current state is already observed, and can a valid old checkpoint still permit replay when the supplied state is stale? Compare the same observed DONE/READY snapshot with no checkpoint, an old root, and the latest checkpoint. Then deliberately substitute a stale snapshot and compare old and latest checkpoint inputs. Also test an unresolved attempt and a missing immediate parent. Do not equate content integrity with freshness.

## Reproduce
```
python3 -I horus_checkpoint_freshness_r02.py /path/to/argo-r03-public-source-delivery.zip
```
Executed in the isolated Chat container, exit 0. Installer and kernel capsule verified against their exact Git blobs before extraction. Actual child process writes one row; the operator reads back the bytes and saves the outcome. The six decision cases, missing-parent control and valid-old-root observation are recorded in [raw JSONL](horus_checkpoint_freshness_r02.jsonl). [Exact executed source](horus_checkpoint_freshness_r02.py), blob 3d01de45766df6d25c4efc2f5daeb5c5247d2a17; output blob c9f92c7d24f6437db9513315c6c07da3fa4698b8.

## Observed
- Current snapshot alone, current snapshot with old checkpoint, current snapshot with latest checkpoint: all select B, exit 0.
- Old checkpoint with deliberately stale snapshot: selects A, exit 0. No second execution of A was dispatched.
- Latest checkpoint with stale snapshot: INDEPENDENT_CANDIDATES_IDENTIFIED, next null, exit 1. Pending checkpoint with current snapshot: same status and no executable next; current observation does not silently resolve the old attempt.
- Latest checkpoint after loss of its immediate parent: UNVERIFIED, exit 2. Old root still loads by its own hash. This is consistent with the documented explicit-key contract, not a newly discovered implementation defect.
- Actual effect remains one row. Harness exit 0.

## Consequence
In this controlled case, fresh observation is sufficient to choose B; recent history adds a contradiction signal when the observation is stale. A content-valid checkpoint may be obsolete. A history pointer must be selected from an authoritative handoff, bound to the task/session scope, and reconciled with current evidence. Never infer freshness from a digest or wall-clock ordering alone. The kernel did not authenticate the observation or dispatch an action. Missing evidence is not evidence of failure. The next research question is how an independent session identifies the right durable checkpoint under ambiguous pointers, without assuming that the newest-looking record is authoritative. Test existing handoff mechanisms before changing the kernel.

No general causal effect, independent session, semantic transfer, or model-weight learning was measured. No network or real repository mutation occurred within the experiment.
