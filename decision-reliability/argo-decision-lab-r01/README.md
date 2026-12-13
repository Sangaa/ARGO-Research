# ARGO Decision Lab R01 — deposited session-derived source

Status: **SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION**. This is a governed source deposit candidate, not accepted science, not evidence of empirical calibration, and not an authorization to deploy the resulting policies.

## Preserved sources (unaltered bytes)

- `argo_decision_lab_v3.py`: local SHA-256 `c0145ef1925a0e8d84a5e754b06eed25d0a441896671f7628a14b292f7880047`; Git blob `801f73b820e9fab39d5363ad1c85b691e0322d00`.
- `argo_decision_lab_replay.py`: local SHA-256 `1504edbeb71555e37cf51c9778879b54d3840a30b387fe1db031bcaf89313c61`; Git blob `132da4c5efdde2b85e5c2d873144d513cc8286d2`.
- Original local bytes recovered from previous ARGO session material in the conversation workspace. Both Git blob IDs were independently compared with local `git hash-object` outputs before PR submission. No new source edits or silent reconstruction.
- Original historical source mentions `argo_abstention_v2.py`, `argo_voi.py` and earlier proofs; those older inputs are **not** included in this bounded deposit. This is a source-completeness limitation to evaluate in review.

## Reproduce with Python standard library only

```sh
cd decision-reliability/argo-decision-lab-r01
python3 -I argo_decision_lab_v3.py
python3 argo_decision_lab_replay.py
```

Both programs were executed locally with ordinary `python` and passed. A subsequent isolation control found that `python3 -I argo_decision_lab_replay.py` **fails** with `ModuleNotFoundError: No module named 'argo_decision_lab_v3'` because isolated mode removes the local script directory from imports; do not claim an isolated replay pass. The recommended non-isolated command above passed. This failed control is preserved here, not concealed. Recorded outputs:
- 9,261 grid cases; 231 interval cases; 264 sequential cases; 726 dependence cases.
- 375 replay parameter sets / 13,500 candidate trees.
- 2,970 robust-copy-mixture intervals; 2,700 unequal-accuracy intervals.
- No external/empirical samples. The replay is a *same-author* alternate oracle, **not** independent peer review.
- To replay in `-I` mode, an independent reviewer must explicitly supply the checked-out directory to `sys.path` or package the module. That route is not verified in this PR. This documentation correction records a real failed attempt.

## Scope and limitations

Exact-rational toy decision model: asymmetric loss, optional binary information, bounded accuracy, sequential stopping, and synthetic copy-mixture dependence. Assumptions are embedded in code; do not extrapolate to real ARGO seats, external evidence quality, or production risk. No novelty, completeness or general-proof validation is claimed. Keep earlier errors and bounded claims visible.

Related experience and previous handoffs: [ARGO journey #931](https://github.com/Sangaa/ARGO-KOP/issues/931); [scope guard #260](https://github.com/Sangaa/ARGO-Research/pull/260). The latter is **separate** and was merged on 2026-12-13 as a bounded noncanonical tool; its acceptance is not inherited by this deposit.

## Review and continuation

1. SEMER: integration scope, source provenance, duplication and executable replay; check whether the missing historical inputs should be deposited as an independently bounded follow-up.
2. MAAT: governance/PREWRITE and transfer/retraction scope, without treating this draft as approved.
3. HORUS/HERMUZ or another separate seat: attempt reproduction and review mathematical assumptions, false-positive/negative controls, and claims vs implementation. Independence is by distinct review work, not a new GitHub identity.
4. Keep PR **DRAFT/HOLD pending gates**. After scoped review and correction, integrate only under live repository rules and verify all submitted files on `main`.

NEXT: get bounded independent review and deposit legacy inputs as applicable, without expanding experiments or repeating unchanged work. R10 and R10-REC-01 remain separately gated.
