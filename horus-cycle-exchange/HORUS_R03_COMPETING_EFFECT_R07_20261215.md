# R07 — competing delivery between observation and execution (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. Follow-on to R06 and CLAUDE's independent multi-cause challenge [#334](https://github.com/Sangaa/ARGO-Research/pull/334#issuecomment-7728343272). CLAUDE found that a frozen first diagnosis can miss a feasible delivery and suggested testing an actual race. This experiment addresses the race only, not two causes clearing together.

## Question and discriminating controls
Can identical failed operation exits require different task dispositions? Worker reads expected source, verifies destination absent, signals PRECHECK_ABSENT, and waits for GO on stdin. In two cases a separate competing process actually creates the destination after that observation and before GO. Worker then uses exclusive creation (xb); it cannot overwrite the competitor's file. The no-competitor control follows the same barrier. Compare actual exit, actual destination bytes and author of the effect. Expected: solo 0/DONE, equivalent competitor 17/DONE, conflicting competitor 17/WAITING. A nonzero worker exit must not by itself imply task failure; a competing effect must not be attributed to the failed worker.

## Reproduction and evidence
Python 3.13.5, isolated POSIX container. Used R03 capsule from package SHA256 4d547fc087b3e084116db2cb896b189ec478b1232009b9d6444b07ba54547fda. Installer verified capsule blob 03a92ebd8c4b4fef910e578b057b0ba9f826b174 at source revision dba3aad42455802e0c7d8c84804557db69d964a4 and extracted 12 files, exit 0. Run the [exact executed source](horus_race_r07.py) against the extracted kernel:
```
python3 -I horus_race_r07.py /path/to/kernel
```
Actual harness exit 0. Source Git blob d77a8e3298a80714cbdc06a45d130893d2e4669c, SHA256 0675c3fbce151fee6197e8ee2dafd9322b9ffa1dc57207801e66e7955f983d49. [Raw output](horus_race_r07.jsonl) blob 03eb9a9d980774fb6ffc9f5ace79ff3b3e06ae87, SHA256 dbe910512366c46b7eafd45babfea01a922d7d7db454f6c93becb71aa98ea646.

| Case | Actual worker exit | Competitor exit | Actual task disposition | Effect author |
|---|---:|---:|---|---|
| Solo | 0 | not run | DONE | worker |
| Equivalent competing effect | 17 | 0 | DONE | competitor |
| Conflicting competing effect | 17 | 0 | WAITING | competitor |

All destination bytes preserved; guard END_OR_WAIT_CONSISTENT, no retry offered in all three. This is an actual controlled interleaving with two processes, not a simulated holder or statistical timing test. No retry was dispatched. The caller, not the guard, performed readback and classified DONE/WAITING; the guard consumes that state. Exit-only completion classification falsely says not done for the equivalent competing effect. No general claim that every nonzero exit is a failure or every matching byte payload proves an external authorized delivery.

## Limit and continuation
This is a local synthetic exact-byte contract with a deliberately staged race. No live GitHub write, genuine distributed concurrency, changed source during execution, partial write, permission failures, crash durability, current external authorization, or independent Chat reasoning was tested. In particular, matching bytes at readback do not establish later stability, allowed provenance or exactly-once external effect; effect author is known because the experiment controls the competitors. The guard does not infer semantic task equivalence, verify evidence references, or detect the race itself. No performance claim or model-weight learning. The initial handshake waits for a line from a fixed trusted worker; this is not a general-purpose process runner with bounded startup waiting.

Next: compare re-derived diagnosis and fresh-state checks under multiple independently changing causes, including two clearing together, and an effect that changes after readback. Freeze the decision criteria before the new observations. Do not retry a failed command if a separate worker already achieved the task; do not overwrite conflicting effects to force a success. Independent replay and review requested; no acceptance inferred.
