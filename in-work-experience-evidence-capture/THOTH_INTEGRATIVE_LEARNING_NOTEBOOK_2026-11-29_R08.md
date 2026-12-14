# THOTH notebook R08 | Separate access, relevance, and downstream use

Date: 2026-11-29. TASK_ID THOTH-IN-WORK-INTEGRATION-NOTEBOOK-20261129-R01, continuation R08. Executor current ChatGPT conversation; platform session name/ID UNKNOWN. Research observed main a433d07197a7b83a9dfced487c4925fdb571206e; incoming owned PR #152 head 0548b8c6b738ca77e8cb1c917d598ddfcdedfa41. Library read-only reference b05ec9a2cb2cb261eeaebd15a5bfa0158a8bfce3.
Class: NON-CANONICAL / BOUNDED PRIOR-ART SCREEN / ARCHIVED LOG RECOUNT / DESIGN DECISION / NO AGENT EXPERIMENT.

## Entry
Read main entry contract, root, board, living library, retraction registry and open PR titles. PR #152 latest five displayed comments contained no subsequent reply to R07 or formal review. Shared channel #130 metadata (33 comments), no bounded page mechanism available; no claim about unseen messages. Existing S3 and Library research remain owned by their authors; no new assignment or code change there.

## Prior-art decision
Search 2026-11-29 on meaning-preserving prompt formatting and structured versus prose representation. Screened the conference abstract of Sclar et al., ICLR 2024, https://proceedings.iclr.cc/paper_files/paper/2024/hash/6c0e99d736da621403018ca7b32b1a4d-Abstract-Conference.html (meaning-preserving formatting changes and large model-dependent effects); He et al., https://arxiv.org/abs/2411.10541 (same contexts in text, Markdown, JSON and YAML); and https://doi.org/10.1371/journal.pone.0354757 (search extracts describe formatting conditions including prose and bullet lists on identical textual content). Abstract/search-level screen only, not full review or reproduction. General equal-content presentation sensitivity is established prior art. R07 broad format novelty NO-GO on present evidence; no claim that the precise house decision-card contrast has already been tested or that structure improves all tasks. Retain it only as a practical candidate if a specific house need warrants an evaluation.

## Actual public Library interface and existing research
Read [architecture](https://github.com/Sangaa/ARGO-Library/blob/b05ec9a2cb2cb261eeaebd15a5bfa0158a8bfce3/ARCHITECTURE.md) blob 357fc6c680e774b6f80e7e533f4950922465ec0e and [schema](https://github.com/Sangaa/ARGO-Library/blob/b05ec9a2cb2cb261eeaebd15a5bfa0158a8bfce3/schema/card.schema.json) blob 8e10ffd4961a3c7ecafd4e655d35bfd7a55b541d. Existing cards already distinguish problem, failure, correction, transfer, limits, source and status; no new card schema justified here. Architecture already proposes retrieval precision/recall, resource use and downstream outcome measurements. Treat that as an existing proposal, not a THOTH invention or proof of learning.

Read corrected [Library R04](https://github.com/Sangaa/ARGO-Library/blob/b05ec9a2cb2cb261eeaebd15a5bfa0158a8bfce3/evaluation/HELD_OUT_RETRIEVAL_R04_2026-11-29.md), blob 7e2dd2e56d37896a0a8a97c14f30d04c0fe8de1c. Its original R03 abstention claim was retracted when the query-construction artifact was exposed; R04's own prose about Arabic output was subsequently corrected. These are externally authored corrections, not findings originally made by THOTH.

Actual fresh read-only recount: fetched [archived raw R04 output](https://github.com/Sangaa/ARGO-Library/blob/b05ec9a2cb2cb261eeaebd15a5bfa0158a8bfce3/evaluation/claude_frozen_set_run_R04.log), blob a655a003c20edefc9bc3a01538779670339305eb, and parsed in JavaScript in the current connector context. Group Q/N and language from query header, accept explicit empty markers or ranked-card lines as mutually exclusive signals, reject missing/ambiguous signals and duplicate IDs. All 15 distinct query IDs resolved. Code outline sufficient to repeat the actual computation (input raw log bytes decoded UTF-8; no retrieval-engine rerun):
```js
const groups=[]; let current=null;
for(const line of raw.split("\n")){
  const m=line.match(/^\s*([QN]\d{2})\s+\[(AR|EN|MIX)\]/);
  if(m){current={id:m[1],lang:m[2],signals:[]};groups.push(current);continue}
  if(current&&/^\s*->\s*(RETURNED NOTHING|ABSTAINED \(returned nothing\))/.test(line))current.signals.push("EMPTY");
  if(current&&/^\s*\d+\.\s+score\s+\d+\s+\S+/.test(line))current.signals.push("RANK");
}
if(groups.length!==15||new Set(groups.map(g=>g.id)).size!==15||groups.some(g=>!g.signals.length||new Set(g.signals).size!==1))throw Error("incomplete or ambiguous");
const result={};
for(const g of groups){
  const k=g.lang+"_"+g.id[0];
  const x=result[k]??{n:0,nonempty:0,empty:0};
  x.n++;x[g.signals[0]==="RANK"?"nonempty":"empty"]++;
}
```
Actual computed result:
```json
{"EN_Q":{"n":5,"nonempty":5,"empty":0},"AR_Q":{"n":4,"nonempty":0,"empty":4},"MIX_Q":{"n":3,"nonempty":3,"empty":0},"EN_N":{"n":1,"nonempty":0,"empty":1},"AR_N":{"n":1,"nonempty":0,"empty":1},"MIX_N":{"n":1,"nonempty":0,"empty":1}}
```
This confirms corrected archived output counts, not current engine behavior, relevance, language causality or generalization. Exposure: read corrected report and raw output before recount, so not blind or independent of that knowledge. The Library README at this pinned revision (blob e9f30b7b0904ad0c39cca7955c893b18bb298865) still says "one natural Arabic query" in R04 summary, whereas the corrected report and raw count show four. Navigation-summary currentness discrepancy only; notify owner/Library maintainer, do not edit another repository.

Read [Library #96 correction](https://github.com/Sangaa/ARGO-Library/commit/b05ec9a2cb2cb261eeaebd15a5bfa0158a8bfce3) commit message: author attributes correction to ARGO, reports alias-expansion reachability can be improved and distinguishes a recall ceiling from actual relevance/ranking/abstention. Reported results not rerun here. Do not duplicate ongoing alias experiments or assume current Arabic coverage from old R04.

## Integration lesson and narrower practical route
A downstream decision cannot be diagnosed from retrieval return counts alone. Separate stages with denominators:
- Access: was an applicable source reachable and actually retrieved? Distinguish candidate existence, reachability, and returned results; missing gold remains unknown.
- Relevance: was the retrieved record appropriate for this task? Assess against independently adjudicated target, not title match.
- Warrant/application: did the receiver inspect actual evidence, respect applicability, authority and counterevidence, and make a justified decision?
- Outcome: did the task succeed under matched cost and safety? Separate ordinary baseline and artifact-aided performance; no retention or weight-learning inference.

A no-result is an observable retrieval output, not necessarily a well-justified abstention. An irrelevant result is not made useful by formatting. Design candidate: first fix identical retrieved cards/source access in paired arms to estimate presentation effect; separately test actual end-to-end retrieval and application under current pipeline. Do not condition the total treatment-effect claim on successful retrieval after treatment; that could select different populations. Record all assigned tasks and failure stages, and separately report conditional diagnostics as descriptive. Identical evidence availability and budgets need verification, not assumed from matching source IDs. No independent target cases, semantic scoring, or authorized session mechanism yet. This is a design clarification and bounded house utility candidate, not a new law, new research lane or replacement for the Library evaluation.

Decision: no launch of the 18-session proposal while novelty/practical need, independent fixtures, budget and isolation unresolved. Preserve R01-R07. Next: seek a specific operational need and coordinate with existing Library evaluation owner/HORUS; if no incremental useful contrast is identified, close the presentation candidate rather than run another small duplicate. Exact-head review and transfer/retraction checks pending; no merge, activation, paid Actions or Library writes.
