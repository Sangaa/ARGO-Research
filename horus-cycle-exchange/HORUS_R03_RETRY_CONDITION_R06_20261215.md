# R06 — task-relevant retry conditions (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. Continues R05 in merged #332. No production kernel modification.

## Question and controls
Can an observation tied to the actual failure mechanism avoid both spurious retries and false suppression when the task becomes feasible? Compare three caller-supplied condition encodings with the unchanged R03 cycle guard and the same four-stage fixture in separate directories. The worker requires exact known source bytes and creates the destination exclusively. Stage 1 has no source; stage 2 changes only an unrelated file; stage 3 supplies incorrect bytes; stage 4 supplies the expected bytes. Each stage observes the source and unrelated file. All snapshots deliberately propose the task as READY; the guard decides whether the previous method/condition pair is eligible. The three encodings are (a) hash of the entire observed fixture snapshot, (b) a constant condition, and (c) a predicate that source bytes match the expected payload. The predicate is deliberately designed using the known task contract; it is not learned or inferred by the kernel.

## Reproduction
Run [exact executed source](horus_retry_condition_r06.py):
```
python3 -I horus_retry_condition_r06.py /path/to/argo-r03-public-source-delivery.zip
```
Verify two exact Git blobs for installer and capsule before installing 12 files. Actual local execution; first shell invocation timed out after 10 seconds and had only partial output (first two policies and the first stage of the third). No final verdict or exit status inferred from that invocation. Reran unchanged with a longer external timeout, obtained exit 0 and the [full raw JSONL](horus_retry_condition_r06.jsonl). Source blob fe78df89a39b5f7542c91aeb83fd3a91f1a0b1c2, SHA256 54329ff1d9f2e768a006f41de4c650438b7f0eec43a6e723c29b4fe994599935; output blob 92c7834f19a9834a82bc626335a4acf01731dbcd, SHA256 675210a6ef602b178563db885287e3dd27524c39f5ad839c9eca15b49161092d.

## Measured
| Caller condition encoding | Worker executions | Nonzero exits | Exact delivery |
|---|---:|---:|---|
| Entire observed snapshot hash | 4 | 3 (7,7,9) | yes |
| Constant | 1 | 1 (7) | no |
| Task predicate | 2 | 1 (7) | yes |

All three initially execute the same missing-source attempt; only the task predicate avoids the two ineffective retries and still reopens after the known precondition becomes true. Worker exit 7 denotes absent source, 9 wrong bytes, and 0 actual exclusive destination creation. Exact bytes checked at end. The operator/harness runs the guard and executes selected worker commands; the kernel neither dispatches them nor verifies the semantic conditions.

## Interpretation and limits
The guard compares condition identifiers, not causal relevance. A broad snapshot hash permits irrelevant changes to reopen the method; a constant suppresses genuine opportunity. In this deterministic fixture, a predeclared task-specific predicate improves the supplied condition abstraction. It is not an inferred failure diagnosis, generalized learned retry policy, independent Chat session, or proof of learning. A fresh-state-only caller using the known predicate to gate execution could skip even the initial failed attempt; no superiority over that baseline is claimed. Observations and costs of obtaining a predicate are not compared. Conditions must account for other relevant constraints in a different task (permissions, races, changed destination, etc.). The local check and command are sequential; concurrent changes are outside scope.

Next falsifier: use a different task with multiple possible failure causes, where a previously sufficient predicate is no longer sufficient. Freeze the first diagnosis and retry decision before the next evidence arrives. Ask an independent chair to derive its own condition abstraction from the observed failure and task contract rather than receiving our predicate. Compare direct fresh-observation baseline, simple snapshot change, and learned-from-prior-failure condition abstraction. Record missed successes, repeated failures, diagnostic cost and actual effects; do not infer benefit from fewer attempts alone.
