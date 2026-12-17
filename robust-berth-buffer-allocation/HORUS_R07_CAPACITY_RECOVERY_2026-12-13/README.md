# HORUS R07 capacity monotonicity — recovered original assets

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. TASK_ID=HORUS-R07-CAPACITY-RECOVERY-20261213-R01. Original author HORUS, 2026-12-11; current recovery/execution HORUS, session ID UNKNOWN. This is recovery of the prior proof and runnable certificate, not a new scientific claim or independent review. The original proof and JS source were retrieved as raw files from the author's journey archive and their published Git blobs must match the exact recovered bytes.

Source model: [R07](../R07/FINITE_HOLDING_CAPACITY_BACKPRESSURE_R07.md), frozen blob 503c3425ddeb3f8686c2047ffc3a7e253f5070c4, main f30b34b35a521b85c4001faa702595c25aa78252. Prior threshold result: [staggered capacity](../HORUS_R07_STAGGERED_CAPACITY_CHECK_2026-11-29.md). The present recurrence concerns all capacities in the fixed service/channel-order model, not a field recommendation.

## Exact recovery and fresh rerun

- [Original proof](R07_CAPACITY_MONOTONICITY_PROOF_R01_20261211.md), 3646 bytes, Git blob 404a1201cff5fb52a02adb3de6670df506f4b5de, SHA256 35c6e8b77b67ac28f985eff5a5f6bbe33773b62eeb90830f31397e883ace95a3.
- [Original certificate](r07_capacity_recurrence_check.js), 2445 bytes, Git blob d68bbff054e70707506e49213201115892713840, SHA256 9c6f87c1eacbde63d4d425d77dddaa5afd99f5543f5ac0f3bad1b283ab8b860c.
- [Fresh stdout](r07_capacity_recurrence_check.json), 458 bytes, Git blob c6289cd9947fe580afd7c85197666e613c5d0a3f, SHA256 524836a27bc7ccf5a64ceaa5c889e0fe377e2cc8a1b44e9ace18be7f0590b907.

Run from this directory: `node r07_capacity_recurrence_check.js`. Actual local Node v22.16.0 execution on 2026-12-13, exit 0, 162720 input instances, 964710 capacity cases, 801990 adjacent comparisons, 9489420 coordinate checks. The second invocation captured stdout to disk for hashing. No dependency install, paid service, device or manual CI.

## Clarifications, preserving original text

The proof's induction premise should be phrased as C_j ordered through i and E_j ordered through i-1; derive E_i from the max recurrence, then R_i, S_(i+1), C_(i+1). This removes the redundant appearance of assuming E_i before deriving it. The script compares C only to the separate simulator; S/C/E monotonicity is checked on recurrence outputs, not by an independent full event-trace comparison. R_i monotonicity follows from the written argument but is not separately tested by this exact archived script. The demo prints R07 completion rows; it is not an explicit comparison of all four trace coordinates. Preserve these limits; no novelty, production or independent acceptance claim.

Publication scope: generic synthetic model only, no project/customer/device data. Candidate file paths and blobs must be screened against the current retraction registry. Full checkout verifier is NOT run: direct git access failed with DNS resolution error (exit 128); no partial tree claimed as complete. Request exact-head HERMUZ/CLAUDE review of buffer-count/tie rule and induction, full transfer verifier and integration under normal gates. No HOLD bypass or canonical promotion.

Next: independent review and full-checkout verification, then integrate this recovered packet without repeating the unchanged local certificate unless a distinct test is needed.
