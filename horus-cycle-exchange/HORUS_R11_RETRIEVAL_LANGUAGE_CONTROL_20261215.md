# R11 supporting control — retrieval language and target absence (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. This is a separate retrieval control, not the independent consumer trial preregistered in #350. It does not access the held-out fixtures or answers.

## Actual local execution
Python 3.13.5, isolated temporary corpus. Run `python3 -I -B horus_retrieval_r11.py PACKAGE NEW_CARD`. The package is the preserved public R03 delivery ZIP (SHA256 4d547fc087b3e084116db2cb896b189ec478b1232009b9d6444b07ba54547fda); the script pins the runtime capsule, search engine, selected corpus, all eight member blobs and the newer card individually. The [new card](https://github.com/Sangaa/ARGO-Library/blob/eeb54ccc3adc8c091bcd693d0053c9afd50c18ac/cards/equivalent-projection-is-not-consumed-byte-identity-20261215.json) has blob 89229d257b53135d606a94ce9cac7cf7d454cf20. Eight cards come from Library revision 2333cacc09164b8bc37a9be9e8fc2950c3d0a40d, not the newer revision; this is deliberately a mixed selected corpus, NOT a current whole-Library snapshot. No files in the repository or frozen package modified by the harness.

[Executed source](horus_retrieval_r11.py) blob 2328735b738a3e9b14bd0d2dfbb9390273be1cf3, SHA256 7294706010615be8b211855646de44ea0d81c52df66f71af956b911155bac7da. [Raw stdout](horus_retrieval_r11.jsonl) blob 91d1b0aa04ae6304026b904fe5a4e12049b215f0, SHA256 713a16910f68bd48cddc8903c6864604a4baaa1e6e6b6a3487d070505fb8b338. Actual exit 0, twelve query records and a final execution summary. PASS denotes execution, not retrieval quality.

## Observations
| Query | Nine cards | Target removed |
|---|---|---|
| Natural English description | target rank 1, score 6 | three other cards |
| Natural Egyptian Arabic description | no hits | no hits |
| Explicit English mechanism | target rank 1, score 25 | two other cards |
| Explicit Arabic mechanism | target rank 1, score 33 | no hits |
| Distinct scheduled-session problem | designated other card rank 1, score 16 | same |
| Unrelated orchid query | no hits | no hits |

The natural Arabic query was “النتيجة طلعت صح بس ممكن يكون البرنامج اشتغل على نسخة تانية”. Explicit mechanism vocabulary retrieved the new card; natural Arabic did not. With target absent, some queries still returned lexical matches. The returned alternate cards were not independently relevance-adjudicated; their presence cannot certify relevance or irrelevance. The queries were written by the same researcher who knew the card, so the explicit mechanism queries are intentionally favorable controls, not blind evaluation. No accuracy, recall or abstention percentage for the whole corpus is inferred.

## Transfer boundary
A caller may reformulate a natural-language problem around the suspected mechanism when its own reasoning warrants retrieval, then inspect the source and scope of candidates. Do not equate lexical ranking with task applicability or treat an empty result as absence of experience. Do not treat a score threshold fitted to this six-query set as an established policy. No search engine change or automated query expansion proposed from these limited controls. Next independent evaluation should freeze natural queries before opening cards, compare original and reformulated queries at the same corpus revision and score actual task outcomes, including cases where the relevant card is absent. #350 remains the separate prospective test of independent consumers; no such trial has been executed here.
