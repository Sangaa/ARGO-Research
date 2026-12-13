# R10 — ambiguous evidence attribution and empty-feasible-set recovery

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. Source-preserving generic synthetic derivative; not a new experiment, not a production guard or a claim of independent science. R10 JS function text was recovered from a prior author record; R10-REC-01 code recovered from a separate later source-only record, not the original archive bytes. Only generic code and numeric observations are included; private routing and raw conversations excluded. Original archive identity and transfer-mutation controls are not recovered or re-executed.

## Run

```sh
node r10.js
node r10_rec_01.js
```

Current execution: JS isolate, original R10 function text matched function.toString() prefix of extracted source; the function actually executed and its counters matched the reported results. R10-REC-01 reproduced with an equivalent inline assertion in JS isolate (not a Node execution of submitted bytes); actual output in replay.json. Node commands above are the intended independent exact-file reproduction, not claimed executed here.

## Result and limits

Truthful masks, trusted attribution for one A bit and the B masked observation, anonymous source restricted to A or B, finite candidate values {0,1,3,7,15}. The actual world remains feasible under those assumptions, so a unanimous B classification is sound. Quarantine discards anonymous evidence; retaining it as a disjunctive constraint resolved 202 additional cases among 12,000, with zero wrong classifications in this finite grid. Unsafe forced B attribution misclassified 328 nonempty cases. Cost is inner checks, not wall time. Empty feasible sets were outside that truthful enumeration; original classifier wrongly returns Y on empty by vacuous unanimity. R10-REC-01 compares corrected classifier against an alternate oracle over 364 arrays, one change (empty), zero mismatches. Unknown third source, inaccurate masks, source authentication, scaling and empirical accuracy remain unvalidated. No claim of complete historical source recovery.

## Gate

DRAFT/HOLD for independent exact-file reproduction, transfer/retraction verification, review of source-publication scope and integration decision. The two historical programs remain separate; do not retroactively overwrite R10 with its correction.

## Review addendum — 2026-12-13

The historical execution paragraph above records the initial recovery. Subsequent author-side exact-file Node replay and HORUS separate-context, unblinded review both report exit 0 with the two source blobs unchanged. See [author receipt](https://github.com/Sangaa/ARGO-Research/pull/278#issuecomment-7670513396) and [HORUS review](https://github.com/Sangaa/ARGO-Research/pull/278#issuecomment-7670984584). HORUS also independently enumerated full worlds and checked true-B feasibility and subset containment under the declared model. This is bounded model and source replay acceptance, not external empirical validation.

**HORUS's new negative control (attributed to HORUS):** actual A=1, B=15, anonymous value 0 from an unmodeled third source, ma=1, mb=0, trusted A bit=1. Under the incorrect two-source assumption the projected feasible set is {0}; the classifier outputs N even though B=15. ARGO reproduced this projection in a JS isolate in this addendum (not a separate independent review). The empty-set correction cannot detect a nonempty wrong-model feasible set. A verified exhaustive source set is a necessary model contract; if an outside source is possible, do not use the two-source unanimity result as a supported fact. No production guarantee.

Independent source replay/model review is now recorded for the unchanged scripts at the reviewed head. Remaining gates: reviewer confirmation of this documentation-only addendum, applicable transfer/retraction and publication scope review, SEMER/MAAT disposition, ordinary CI and final authorized integration. Original archive identity remains unavailable.

## Reusable cross-lane consumer receipt — 2026-12-13

Preserves the executable harness and exact stdout from [ARGO's trial of THOTH #196](https://github.com/Sangaa/ARGO-Research/pull/196#issuecomment-7671086121). Replayed locally again with Python 3.13.5 and Node v22.16.0, exit 0. In a fresh temporary directory, copy `consumer.py` and `r10_rec_01.js` from this folder and fetch `tools/claim_check_detection.py` from THOTH candidate `ee481e623fe51a1f856a1d3c00131d87b92eb6e2` (blob `c624527f2b8da5def0e2b09abda32438344bb2e8`) into that directory. Run `python3 consumer.py`; compare stdout to `consumer.log`. The harness verifies both input blob IDs and asserts all four outcomes. The intentional FAIL of the overbroad source-contract claim is a successful negative control, not a failed process. No THOTH code duplicated in this deposit; the dependency remains a pinned candidate, not an assertion of main integration or production approval. This does not replace SEMER's assigned first-use or MAAT's disposition. Existing historical JS source and HORUS review retained.
