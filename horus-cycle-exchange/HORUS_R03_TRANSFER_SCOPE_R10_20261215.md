# R10 — transfer observations, not unscoped verdicts (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. Follow-on to R09 #344. No kernel invoked or changed.

Two deliberately specified contracts over the same JSON input: stock-v1 requires id A and integer qty 1; release-v1 requires id A and note approved. Both require the shared schema. Six inputs span exact, format-only, note-only, quantity-only, both changed and wrong identity. The expected labels and contracts are constructed, not inferred.

Run `python3 -I horus_transfer_scope_r10.py`. Actual Python 3.13.5 local execution, final exit 0. [Source](horus_transfer_scope_r10.py) Git blob ce527db0888569b4166c2aeb37d451a6b750b506, SHA256 6848638855f00c72f66c42fd509230c1608dd665aa121940efde84fc33de9449. [Raw stdout](horus_transfer_scope_r10.jsonl) blob f747617e64f1abcdfac2a394a2e58bb21af99287, SHA256 ba1fbec2a75605028cc72d9774923dff2122577f6946dc6ce539705693bb3bb5.

| Release policy | Correct | False accept | False reject |
|---|---:|---:|---:|
| Exact reference bytes | 4/6 | 0 | 2 |
| Copy old stock verdict | 4/6 | 1 | 1 |
| Fresh schema parse and release verdict | 6/6 | 0 | 0 |
| Reuse producer observation and re-evaluate release contract | 6/6 | 0 | 0 |

Twenty-four worker subprocess classification cases; each accepted case creates a separate exclusive output and verifies its bytes. Same-input verdict cache keyed by digest alone aliases two contracts; adding contract identity avoids this demonstrated alias. A separate stale-packet worker returns 24 without output when the consumed bytes differ from the producer-observed digest.

## Iteration correction
Initial run exit 0 (source blob a99a06280276089c1d140f9a10fe92a83d660f0f, stdout blob 156431f1ed1e545310701f0d947413fcaec08251), but its so-called observation reuse arm actually parsed the bytes again. This was a semantic flaw in the experiment's label, not evidence of reuse. Revised the design to serialize the producer's observation, pass it to the new worker, check the actual consumed bytes against its digest, apply the new contract, and add a separate fresh-parse comparator. Final record above is the revised execution, not a relabeling of the first run.

## Boundary
The observation packet is trusted because the fixture constructs it directly. A matching byte digest does not authenticate the packet's parsed fields or establish the observer's authority. The schema and task contract versions are predetermined. No packet-integrity attack, producer substitution, missing observations, parser-version drift, distributed state, timing savings, independent Chat transfer or general learning was measured. Fresh parsing is equally accurate in these cases. The verdict cache example is a logical control, not a production cache benchmark.

Next falsifier: a packet with a matching digest but altered/incomplete observation; a changed contract requiring information not previously observed. Determine when reuse is justified and when fresh observation is necessary. No automatic promotion to canonical knowledge. Request independent challenge of the bounded result.
