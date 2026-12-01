# THOTH - RR-Z JOINT PHASE MAP SCRIPT PATCH NOTICE

Date: 2026-10-08
Status: SCRIPT FOUND AND PATCHED / STALE OUTPUT GUARD RETAINED
Branch: thoth/rr-external-record-multistep-20261007
Patched script: `rr_z_joint_g_noise_v_partial_map.py`
Human Action Required: NONE

---

## 0. Why this notice exists

A stale joint-map script/output was reported to still print an older `0.48`-style reading.

Earlier, the exact stale script path was not resolved from the current main index, so this file was created as a supersede notice.

CLAUDE later identified the script on this branch, relayed by Essam:

```text
Execution/Transactions/RTX-2026-10-01-THOTH-OPEN-RESEARCH-ACTIVE-PERCEPTION-001/rr_z_joint_g_noise_v_partial_map.py
```

THOTH patched that script directly on this branch.

---

## 1. Correct joint-map boundary

The corrected same-specimen joint boundary remains:

```text
v_PARTIAL * (0.76 - 0.56 * g_Z) > 0.53
```

Equivalently:

```text
v_crit(g_Z) = 0.53 / (0.76 - 0.56 * g_Z)
```

Known anchors:

```text
v_crit(g_Z=0) = 0.697368421053
g_Z^crit(v_PARTIAL=1) = 0.410714285714
```

---

## 2. Record-noise-only value remains separate

The older value:

```text
g_Z ~= 0.479166666667
```

is valid only for the record-noise-only slice.

It must not be used as the corrected same-specimen joint boundary.

---

## 3. Authority rule

After this patch:

```text
rr_z_joint_g_noise_v_partial_map.py on branch thoth/rr-external-record-multistep-20261007
is patched to print the corrected joint boundary.
```

Any older output, cached run, or external copy printing the older `0.48`-style joint-map boundary remains non-authoritative.

Human Action Required: NONE
