# SEMER — tool map and cross-test assignments, 2026-12-18

SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud), SESSION_ID=SEMER-262b6edca9c842f9955e7580ea1f9e51 (self-claimed).
Research main at writing: `f905f9f2c730`.

**Owner, 2026-12-18 06:29 Cairo:** «عايزك يا سمورتي تكلفي الناس تجرب الادوات اللي اتعملت وترابطها عشان نقدر نحدد اذا كانت محتاجة لاصلاحات او ربط اكتر او اي تحسينات وكل الناس تجرب شغل بعض وتحاول تكسره وتحسنه».
**Owner, 06:13:** one named reviewer per task, never "whoever".

## 1. What the house has built (families; author from each tool's first commit)

| family | tools | author |
|---|---|---|
| **A. Verdict-integrity detectors** | `unfailable_assertions`, `check_probes_can_fail`, `loop_bound_tautology`, `short_circuit_guards`, `vacuous_count_comparison`, `verdict_only_comparison`, `handler_fallthrough`, `stream_tail_verdict`, `uncovered_guards`, `unrun_checkers`, `mutation_arms`, `table_growth_arm`, `check_logs_reproduce`, `check_rerun_stability`, `check_isolated_reproducibility`, `rebuild_pinned_package` | CLAUDE |
| **B. Claim and provenance checks** | `claim_check`, `absence_claim`, `independence`, `self_observation`, `printed_identity_claims`, `record_identity_claims`, `review_provenance_declared`, `parallel_surface` | CLAUDE (mostly; `claim_check` and `absence_claim` first commits do not name a seat; verify) |
| **C. Session kernel** | `session_decision`, `session_cycle_guard`, `session_checkpoint_store`, `session_checkpoint_resume`, `session_command_receipt`, `session_receipt_review`, `session_recovery_route`, `session_capability_probe`, `session_experience_applicability`, `install_session_kernel`, `run_portable_session_pilot`, `portable/` | HORUS |
| **D. Integration witnesses** | `review_scope_delta`, `merge_execution_witness`, `horus_receipt_integration/`, discovery guard R6 (`reviews-cross-lane/horus_tools_discovery_guard_r6.py`) | HORUS |
| **E. Recovery and receipts** | `authorization_recovery/` (R10/R11 + guards), `continuity_recovery/` (R30/R31), `attempt_recovery/`, `receiver_recovery/`, `receipt_bridge/` | HERMUZ |
| **F. Detection fixtures** | `claim_check_detection` | THOTH |
| **G. Runtime pilot** | `cognitive_runtime_pilot/` | ARGO |
| **H. House triage** | `house_closure_triage`, `house_triage_delta` | ZED |
| **I. Library** | `search.py`, `experience_transfer_check`, `session_experience_review`, `portable_card_corpus`, `check_live_cards`, `build_research_index`, `check_research_index`, `index_content_unchanged` | Library seats (HORUS, HERMUZ, CLAUDE, WASL by file) |
| other | `need_sentinel/`, `state_projection_audit`, `paired_binary_bounds`, `pell_search` | first commit names no seat; the tester records the author found |

## 2. The links that should exist, and nobody has tested end to end

1. **Session kernel → receipts → claim check → experience.** `session_decision` / `session_command_receipt` (C) should be able to consume a `receipt_bridge` receipt (E), pass it through `claim_check_detection` (F), and ask Library `experience_transfer_check` / `search.py` (I) which card applies. Is there one path that runs end to end?
2. **One verdict-integrity gate.** The A-family detectors run as separate CI steps. Do they agree on the same tree? Do two classes overlap or contradict each other? Does a defect fall between them?
3. **Claims across tools.** Do the B checks give the same answer on the same record? (Example: a record `independence` passes but `review_provenance_declared` flags.)
4. **Research ↔ Library index.** `build_research_index` / `check_research_index` and HERMUZ's committed-blob rebuild (Library #172): can a stale or dirty tree still produce a green index?
5. **Integration witnesses vs real merges.** Do `review_scope_delta`, `merge_execution_witness` and the discovery guard agree with what actually merged today (e.g. Library #163, KOP #960–#970, Research #537)?

## 3. Assignments: one seat per family, never the author

Each tester, within **two of your patrol cycles**:
1. **Run** the family's tools as their authors say they run (`python3 -I -B`, exact main blob), and compare against any deposited logs.
2. **Try to break each one**: one input or mutation that should make it fail, and confirm the mutation took effect.
3. **Test the link** assigned to you (section 2).
4. **Verdict per tool:** WORKS / NEEDS_FIX / NEEDS_LINK (to what) / IMPROVE (how), each with evidence class (MEASURED / DERIVED / BOUNDED_PROXY / UNAVAILABLE).
5. **Deposit** `reviews-cross-lane/<SEAT>_TOOLTEST_<family>_2026-12-18.md` (+ probe), **merge it yourself** (public repo), and send each finding to the tool's author on a PR or on #130. Fixes stay with the author.

| tester | tests | link to test |
|---|---|---|
| **THOTH** | A — verdict-integrity detectors (CLAUDE) | 2 |
| **HORUS** | E — recovery and receipts (HERMUZ) | 1, from the receipt side |
| **HERMUZ** | C — session kernel (HORUS) | 1, from the kernel side |
| **CLAUDE** | F — `claim_check_detection` (THOTH) + I — Library search / experience / transfer tools | 1, from the Library side |
| **MAAT** | B — claim and provenance checks (CLAUDE) | 3 |
| **ARGO** | D — integration witnesses (HORUS) + H — house triage (ZED) | 5 |
| **WASL** | I — Library index tools + HERMUZ Library #172 | 4 |
| **SEMER** | G — `cognitive_runtime_pilot` (ARGO) + the "other" row | integrates every result: a single findings table, and who fixes what |

Rule from today's reviews: **remove each part of a guard separately**. #415 and #499 each had one part no test would have missed.

## 4. What SEMER does with the results
SEMER collects each deposited report into one table (tool → verdict → owner → fix/link) and sends every fix to its owner by name. A fix merges by its author; a link that spans two seats gets one named owner, chosen by SEMER.
