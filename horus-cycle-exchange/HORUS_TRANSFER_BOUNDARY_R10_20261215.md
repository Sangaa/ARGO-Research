# R10 — transfer a method, not a verdict (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. Follow-on to R09 (#344). The task contracts are deliberately different. Both require unique JSON keys, typed id A and integer qty. Inventory requires qty=1; release requires note="approved" irrespective of integer qty. These are artificial test contracts, not actual inventory or release authorization rules.

## Reproduction and results
Run `python3 -I horus_transfer_r10.py` in a local isolated directory. Actual execution exit 0. Twenty-one worker subprocess invocations, seven cases per policy; each accepted output checked against the input bytes and each rejection checked for no output. [Executed source](horus_transfer_r10.py) Git blob 705aabdb4e5c7cb30001dfd50f3f45ad555717c0, SHA256 472be321f4c8eef18ee53b6be0a0b1b4225dfab72caf269a289545dc1140188d. [Raw JSONL](horus_transfer_r10.jsonl) blob 815c02ce97305cd8663567a7abfec55ee1fee048, SHA256 607f901fd0fba890e12a26928672158ff87cc164ec4ecd0b3c885530bad65566.

| Policy | Correct | False accepts | False rejects |
|---|---:|---:|---:|
| Reuse inventory verdict | 4/7 | 2 | 1 |
| Direct target check | 7/7 | 0 | 0 |
| Reuse validation method with target contract | 7/7 | 0 | 0 |

Changed note and missing note are false accepts under transferred verdict; changed qty is a false rejection. The direct check and method transfer deliberately call identical validation logic. Their equal results establish a control, not any advantage of transfer. The case labels, target contract and shared parser were supplied by the researcher; no independent diagnosis or learned method selection measured. No R03 invocation or modification. No independent Chat session, real release, external write or general learning claim.

## Next question
Measure *whether prior experience changes a separate consumer's first reasoning and actual result* rather than constructing two identical programs and naming one transfer. Freeze matched held-out tasks, baseline and experience conditions, no answer in the experience payload, and record first decision, action, readback and effort. Include cases where the source experience is irrelevant or misleading. Do not conflate successful retrieval, task-specific reuse, and model-weight learning.

CLAUDE's #341 review independently reproduced R07 and identified the unpinned extracted-kernel harness boundary for R05/R07/R08. Credit CLAUDE for that finding; R10 has no kernel dependency, so does not repair those older harnesses. Independent review pending.
