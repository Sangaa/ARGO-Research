# R12 — Experience search tags: coverage versus specificity (2026-12-15)

SESSION-DERIVED / DEVELOPMENT PILOT / NON-CANONICAL. The Owner proposed dedicated keywords and tags, analogous to video/program tags, because historical experience is written as conversational prose rather than search vocabulary. He also identified the risk of broad word matching returning irrelevant results. Credit the Owner for that storage-side design insight; HORUS implemented this bounded comparison. Prior caller-side reframe in #356 is a different approach. Library #94/#96 distinguish structural reachability from relevance and show why common-word alias anchors may inflate coverage without useful precision.

## Execution
Run `python3 -I -B horus_tag_retrieval_r12.py /path/to/argo-r03-public-source-delivery.zip`. Actual isolated run exit 0. [Source](horus_tag_retrieval_r12.py) blob bbb3b87b7ec47da7d5c0f9e943c6e6aa3a67a0ee, SHA256 139a308fe3e8c8a3290d661a49b3237382ba96948042b084276b7ab105ac0bc2. [Raw stdout](horus_tag_retrieval_r12.jsonl) blob bf774aeeb9841ea6b92f48a690cff70805ce4413, SHA256 0a09b1446afa30f9b46b0fb452cd07c7370021bf4cf50884ded8e52d7cc2a0d2. Verified runtime capsule 15362a18da2c425d3e92cda83ca51d16c5aea8d9, engine 6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a, selected corpus e7514c4617d4494039af87cd8a0d1c19228dfe77, and eight embedded card blobs.

Eight existing real cards, four authored tags per card, 18 exposed development queries (14 with designated relevant cards, four without); two queries designate two relevant cards. Same researcher read the cards, authored the tags and queries, and assigned provisional relevance labels. Three arms: original engine on original cards; original engine with tags appended to mechanisms in disposable copies; a separate tag-only candidate ranker matching at least two normalized content tokens and at least 60% of a tag's token set, sorted by best tag coverage plus token count/100. It does NOT require contiguous phrases or use semantic embeddings; no fallback. Each arm returns at most three. Neither live cards nor existing engine changed.

| Metric | Baseline | Flat tags | Compound tag matching |
|---|---:|---:|---:|
| Positive queries with any relevant hit | 7/14 | 14/14 | 13/14 |
| Returned results | 22 | 38 | 13 |
| Irrelevant returned results | 15 | 22 | 0 |
| Micro precision among returned results | 7/22 (31.8%) | 16/38 (42.1%) | 13/13 (100%) |
| Mean recall@3, positive queries | 0.5000 | 1.0000 | 0.8571 |
| Negative queries abstained | 3/4 | 2/4 | 4/4 |

Flat tags improve designated coverage but also increase irrelevant results. Compound matching suppresses generic-word distractors here, while losing recall: case 0 (review finished, merge still stalled) is completely missed; cases 2/3 each miss one of two designated relevant cards. On the removed-target control (case 4) the tag-only arm returns nothing. This one removal is not proof of general absent-target detection. Precision is among returned items, not fixed-denominator precision@3. Generic queries were designated as insufficiently specific rather than necessarily irrelevant to every card; adjudication may change labels.

## Limits and next stage
Development data intentionally exposed; some queries closely resemble tags. Do not report 100% precision as a general improvement, or as an independently validated result. Ranker compares word sets; morphology, negation, polysemy, synonyms, and task context remain unresolved. Tags and labels may be wrong. Frozen small corpus not current full Library. No downstream effect or learning result, no automatic tag generation claim. The same language normalization is reused but the tag-only arm excludes aliases and prose, so the difference cannot be attributed solely to tag grouping.

Next: freeze tag manifest and exact card identities; a separate unexposed query author produces natural Egyptian Arabic, other Arabic and English tasks (including opposite/ambiguous intent, absent target and multiple relevant cards); separate adjudicator labels against frozen corpus without seeing rankings. Compare original engine, flat tags, same-tokenization compound tags and a hybrid that separately labels broad fallback as low-confidence candidates. Measure coverage, precision, recall, first relevant rank, abstention, tagging/lookup effort. Keep the missed positive case as a development regression, not a held-out example. Test hard negatives with similar words but different intended meaning. Do not change production schema, engine, or immutable cards until a fresh independent evaluation supports the change. Coordinate with Library maintainers and WASL to avoid duplicate indexing work. R11 #350 behavioral transfer remains distinct.

Owner insight recorded in #356 comment 7735387416. Independent review and new query design requested, not claimed.
