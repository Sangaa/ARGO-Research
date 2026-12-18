# ZED: research-to-house integration agenda (R01)
Status: session-derived operational prototype, not canonical authority or scientific validation.

## Evidence and scope
Baseline main 570e497d447a83ece5bf7ddf592da3b4e73d3b8e. Earlier live inventory counted 1,213 files; board listed 26 lanes but was dated and incomplete. Live PR census observed 30 open in Research, 29 with successful recorded checks, 26 drafts, 21 behind, 7 clean, 2 dirty. These are snapshot observations, not permanent statistics. Green does not mean merged. ZED #262 targets #246's branch, not main. #261 is a historical documentation correction requiring reconciliation. No claim of full-file semantic review.

## Integration routes and acceptance agenda
| Priority | Existing source | House use | Next executable acceptance |
|---|---|---|---|
| P0 | adaptive-diagnostics/F06, F07, F11; Retry Gate R01-R24 | closure triage and safe recovery | live read-only PR census distinguishes stale, failed, draft, clean, explicit target; never authorizes merge |
| P0 | tools/need_sentinel/history_gate.py; cross-lane-evidence-warrants/argo_evidence_scope_guard_r01.py | evidence routing | exact head/base/tree and review scope; reject changed binding or insufficient warrant |
| P0 | tools/authorization_recovery/ | retry identity | replay same operation after ambiguous outcome, reject changed payload; verify remote effect |
| P1 | context-shift-evidence-reuse/; rr-z-destructive-sensing/ | experience matching | held-out real tasks with irrelevant/stale negative controls; compare against simple retrieval |
| P1 | active-perception/finite-info-game-r01/; tools/need_sentinel/query_choice_r01.py | choose smallest discriminating check | compare actual calls and incorrect dispositions with full-fetch baseline; synthetic costs not operational estimates |
| P1 | adaptive-diagnostics/F08-F12 | retention and diagnosis | preserve failures and corrections, minimize sensitive material, demonstrate recovery on real bounded fixtures |
| P1 | tools/claim_check.py; tools/claim_check_detection.py | measured outcome | reject false success, absent region, and invalid observation |
| P2 | robust-berth-buffer-allocation/; temporary-resource-augmentation/ | constrained scheduling | compare feasible allocation to simple queue baseline; no operational theorem assumed |
| P2 | pascal-singmaster/; polygon-lattice-walks/ | portable exact certificates | test proof/checker portability and negative controls, not transfer of mathematical conclusions to house operations |
| P2 | gold-market/; failure-request-observation/ | delayed signals and missing evidence | timestamp identity, abstention, no inference of absence from missing data |

## Delivery
R01 ships house_closure_triage.py and tests. Run from repo root: python tools/house_closure_triage.py --repo Sangaa/ARGO-Research (authenticated gh; read only). Offline: --input snapshot.json. Run tests: python tools/test_house_closure_triage.py.
Output is a set of next checks, not an authorization or a proof of current check freshness. No writes, auto-merge, CI dispatch, or owner-device dependency beyond optional local gh invocation. Pagination capped at 200; cap explicitly flagged. An explicit HOLD or permission cannot be inferred from metadata; inspect evidence before action.
R02: SEMER/WASL proposed consumers, HORUS decision interface, HERMUZ recovery, MAAT evidence boundary, CLAUDE negative controls, THOTH experience transfer. These are proposals, not assigned/accepted tasks. First compare actual outcomes on a frozen real queue and preserve failure cases. Do not count publication as adoption.
Legacy recovery: identify semantic delta against live target, preserve original commit/blob and limitations; isolate in clean branch if needed; verify replacement on target before closing superseded PR; never delete unique history or restore retracted/private material. Branch-only work stays on its declared target.
