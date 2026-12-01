# RR-Z — reusable records in destructive sensing

**Route index.** This folder preserves the RR-Z research record that began on 2026-10-07, including the failed initial model, corrected finite-horizon formulation, derivations, computation scripts and state snapshots, negative/corrective results, and the Claude and HERMUZ review records. The historical source files remain in ARGO-KOP; this is a curated copy of the RR-Z lane, not a merge of its historical branch.

## Research question and bounded result

The motivating question was whether a destructive measurement can be rational when it creates an external record (Z) that can be reused in later decisions. The 2026-10-07 technical note gives a finite toy controlled-sensing model. Its bounded result is that a destructive action can be optimal in that model when the value of exploiting its reusable record across later decisions repays its one-time damage cost.

The first pure-task, one-terminal-payoff formulation did **not** establish the desired result. The structural-domination note records why the attempted LOW-before-CLAMP advantage collapses under its stated assumptions. The study then changed the model to make repeated exploitation of (Z) explicit. Protocol freezes, first runs, corrections, scripts, state files, and bounded witnesses are retained so the change in question and the failed route can be reconstructed.

## Source-reconciliation addendum — 2026-11-29

Four records missing from the current lane were recovered from the original THOTH transaction and kept byte-for-byte in [records/](records/) with a [source manifest](SOURCE_RECONCILIATION_MANIFEST_2026-11-29.json). They include a timeboxed Moscarini–Smith constant attempt that exits with a missing theoretical constant and two records about the separate multi-specimen backlog. This preserves the history without opening or authorizing that backlog.

## Evidence and current status

- **Local theorem/model result:** conditional on the finite toy model and its assumptions. The technical note is an internal research anchor, not a final journal paper.
- **Computed witnesses and checks:** archived scripts and run/state records support bounded examples. Scripts are preserved as source evidence; they have not been rerun as part of this transfer.
- **Robustness:** the source records a local open-region result around specified witnesses, with several decay/noise/discount and joint-map probes. It does not establish a global robustness theorem.
- **Independent model check:** HERMUZ's 2026-10-10 Blackwell/garbling re-verification reports a bounded pass for the stated witnesses, not a universal theorem.
- **Prior art:** Claude's two literature passes identify known value-of-information / Blackwell and Moscarini–Smith connections, and related destructive-sampling / irreversibility work. The passes state their source-depth limits; they are not systematic reviews. The current novelty line was subsequently closed/bounded in THOTH's 2026-10-10 closure synthesis.
- **Empirical scope:** there is no empirical non-destructive-testing result, industrial validation, or general claim that destructive testing is beneficial.
- **Continuation:** the later multi-specimen/across-lots record-reuse direction is explicitly an idea/backlog item, not an admitted follow-up project. Do not continue it automatically.

Nothing in this folder is human peer reviewed. A bounded mathematical result, computational witness, literature report, and conjectural extension remain distinct evidence classes.

## Route

- [Core technical note](records/PAPER_TECHNICAL_NOTE_RR_Z_AMORTIZED_DESTRUCTIVE_SENSING_2026-10-07.md)
- [Initial model and correction trail](records/RESEARCH_RR_PURE_TASK_TERMINAL_PROTOCOL_FREEZE.md) · [first run](records/RESEARCH_RR_PURE_TASK_TERMINAL_FIRST_RUN.md) · [structural domination result](records/RESEARCH_RR_STRUCTURAL_DOMINATION_THEOREM.md)
- [Multi-step external-record protocol](records/RESEARCH_RR_EXTERNAL_RECORD_MULTISTEP_PROTOCOL_FREEZE.md) · [first run](records/RESEARCH_RR_EXTERNAL_RECORD_MULTISTEP_FIRST_RUN.md)
- [RR-Z closure and return point](records/THOTH_RR_Z_CURRENT_CLOSURE_SYNTHESIS_2026-10-10.md) · [2026-10-07 return point](records/THOTH_RR_Z_RETURN_POINT_2026-10-07.md) · [no-auto-continuation board](records/THOTH_RR_Z_NO_CLAUDE_CONTINUATION_BOARD_2026-10-10.md)
- [Claude literature comparison](records/THOTH_CLAUDE_LITERATURE_COMPARISON_V0_1_2026-10-09.md) · [Claude pass A](reviews/CLAUDE_RR_Z_LITERATURE_PASS_A_2026-10-09.md) · [Claude pass B](reviews/CLAUDE_RR_Z_LITERATURE_PASS_B_GAMMA_G_V_2026-10-09.md) · [THOTH literature gate](records/THOTH_LITERATURE_GATE_PASS_V0_1_2026-10-09.md)
- [HERMUZ independent re-verification](reviews/HERMUZ_REVIEW_RR_Z_BLACKWELL_REVERIFY_2026-10-10.md) · [work order](records/HERMUZ_WORK_ORDER_RR_Z_BLACKWELL_REVERIFY_2026-10-10.md) · [THOTH response](records/THOTH_CONSUMPTION_HERMUZ_BLACKWELL_REVERIFY_2026-10-10.md)
- [Computational scripts](code/) · [state snapshots and correction addenda](state/)
- [Source map and copied-file fingerprints](SOURCE_MANIFEST.md)

## Provenance and exclusions

The RR-Z materials were recovered from three historical ARGO-KOP branches: [THOTH's research branch](https://github.com/Sangaa/ARGO-KOP/tree/thoth/rr-external-record-multistep-20261007), [Claude's literature branch](https://github.com/Sangaa/ARGO-KOP/tree/claude/rr-z-literature-pass-20261009), and [HERMUZ's re-verification branch](https://github.com/Sangaa/ARGO-KOP/tree/hermuz/rr-z-blackwell-reverify-20261010). These branches are historically diverged from KOP main; they were read selectively and were not merged. Source files and histories remain intact.

The shared THOTH historical branch also contains separate Qur'an-tadabbur work and unrelated house/project material. Those files are not part of RR-Z and were not copied. Phone and project-specific repositories/material were not moved. The family celebration archive remains at its KOP source location and was not copied into this research lane.

