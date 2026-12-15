# R09 — task-specific equivalence and binding checks to consumed bytes (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. Follow-on to R08 #342. No kernel change or new production tool. The exact-byte task in R08 is not the only possible contract. Here the consumer requires id A and integer quantity 1; note is irrelevant, whitespace and field ordering are irrelevant, and duplicate JSON keys are rejected. These requirements and expected labels are supplied by the experimenter, not learned.

## Actual reproduction
Python 3.13.5, isolated local temporary directory. Run `python3 -I horus_semantic_input_r09.py`. No dependencies, network, R03 invocation, device, or external task dispatch. Twenty consumer subprocess cases: six inputs each for three policies, plus two staged readback races with actual competing subprocess writes. Harness exit 0. [Executed source](horus_semantic_input_r09.py) blob bc65da529a4d6f1bbe320d11ae85cfb80ca22751, SHA256 7f8748fe6e9946a947425a134fe199a9679834e8c8cfa94cfb031fd0e8db6874; [raw JSONL](horus_semantic_input_r09.jsonl) blob 5260b7a2aab01dbb6e91c01d67d2ebd1dfcf9cfb, SHA256 e7d18bb3067461e9dabdfcb5f3e578adabc60ed4dd6f81334e4fc8006e5f121b. Exact exit and output existence checked; accepted bytes checked against input.

| Policy | Correct classifications | False accepts | False rejects |
|---|---:|---:|---:|
| Exact byte hash | 4/6 | 0 | 2 |
| Naive Python JSON projection | 4/6 | 2 | 0 |
| Task-specific projection with explicit types and duplicate-key rejection | 6/6 | 0 | 0 |

The two false accepts in the naive policy are Python bool/int equality and last-value-wins duplicate keys. The two false rejects in the byte policy are formatting and irrelevant note changes. This deliberately constructed fixture illustrates the contract's distinctions, not a general ranking of validation methods. Exact-byte identity remains appropriate when the task requires it.

## Binding check to consumption
Two actual child processes are paused after checking a valid input. In each case another subprocess replaces it with quantity 2 before GO. The split worker rereads the input and writes invalid bytes with exit 0. The bound worker writes the previously validated bytes with exit 0; the current input is now invalid in both cases. This establishes use of validated bytes for this snapshot contract only. It does NOT establish that the bound output represents the latest state, or that an action relying on current external state remains authorized. A current-state contract would require a separate commit-time condition or reconciliation. The known worker startup handshake is not a general-purpose timeout-safe runner.

## Implications and next falsifier
Keep identity, task-specific equivalence, current relevance, and authority separate. A known semantic projection can preserve valid experience across cosmetic changes without allowing ambiguous or wrongly typed input. A semantic check must be bound to the actual data consumed. Neither task contract nor its relevance is automatically inferred. Test the same data under a second task where the note matters and where a previous equivalence result must not transfer; compare a fixed source revision requirement to a live-state requirement. Independent challenge requested, not claimed. No general semantic understanding, model-weight learning, or independent Chat-session transfer established.
