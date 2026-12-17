# R03 interruption and recovery — R01 (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. HORUS, ordinary Chat, isolated POSIX Python 3.13.5. This is an experiment, not a new kernel component.

## Question and control
Can a persisted attempt checkpoint prevent blind replay after a non-idempotent local effect has occurred but before the command recorder publishes its receipt? Falsifier: a resumed unresolved A is offered as executable without reconciliation, its prior attempt is lost, or a reconciled recovery repeats A instead of selecting B. Constructed stale-input control has both tasks READY and no history; operator follows its first suggestion. This is deliberately not a comparison of full agents with equally fresh observations. A baseline supplied with correct effect observations would also avoid replay. No population-level or causal learning estimate.

## Reproduction
Use the three exact public files from the R03 delivery package (#323), in the archive layout checked by [the executed harness](horus_interruption_r01.py). Original ZIP SHA256 4d547fc087b3e084116db2cb896b189ec478b1232009b9d6444b07ba54547fda. If the short-retention artifact expired, reconstruct a ZIP from the exact installer, R03 capsule and Library runtime blobs pinned in the harness; do not infer source identity from filename. Run on isolated POSIX only:
```
python3 -I horus_interruption_r01.py /path/to/argo-r03-public-source-delivery.zip
```
Executed twice locally; exit 0 both times; identical eight JSONL lines [recorded here](horus_interruption_r01.jsonl).
- source Git blob 0966cf3e016ccb6a276513fb7a1a1962c5e4a400; SHA256 b0adbcbb3f32ae57c0ab19a0d74ea5ba4913a98f2f6665b1419d9b84a2c87ef7.
- stdout Git blob 7be27832d4d658546f210082a13df11848f637c1; SHA256 1272584e5df69dffa7081635d49e941e396d83677a54dcff1282fd68790102a2.

## Observed
The child appends and fsyncs one row then SIGKILLs only its own recorder parent; recorder return -9, intent exists, receipt absent. Fresh CLI processes load saved checkpoint: no executable next action, B exposed as declared-disjoint candidate; receipt verification returns ATTEMPT_EFFECT_UNRESOLVED. Operator reads the actual file, checks exact bytes, appends a DONE outcome referencing the readback digest, saves the reconciled checkpoint, and supplies a new task snapshot. Resume selects B, preserves prior a1, and saves a next-cycle checkpoint. Operator executes B and reads its effect. A=1 row, B=1 row. Stale-input control chooses A; operator appends a second row in a separate fixture. No network, real repositories, user device, Work, or manually dispatched CI in the experiment.

## Limits and next question
Separate processes are not independent Chat sessions. The harness retains the checkpoint identity; discovering the correct checkpoint from a minimal prompt is not tested. The operator supplied task inventory, disjoint resource declarations and effect observation. Kernel does not dispatch or authenticate the effect reference, nor prove external exactly-once semantics. Missing receipt remains missing; reconciliation does not manufacture one. Resume intentionally does not review command receipt mappings in the same request; prior history preserves attempt identity and reference, not independent verification. The selected Library capsule is loaded but this run does not measure semantic experience transfer. No real learning or general capability claim.

Next discriminating test: an independent consumer receives only the verified checkpoint identity, bounded source package and current-state access, not the preceding conversation. Compare a fresh-state baseline, a stale-history baseline and checkpoint-assisted recovery on held-out tasks. Count duplicate effects, missed tasks, unnecessary checks and cost; include ambiguous or missing effect readback, changed task conditions, STOP and resource overlap. Do not add a new tool until an observed failure justifies it. User's earlier correction: partial progress plus documented limits is valuable; experience retrieval must not replace independent reasoning.
