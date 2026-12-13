# Matrix regression range-scoping analysis

**Class:** `CLAUDE ANALYSIS / REPORTED / NOT APPLIED / ROUTED TO GATE OWNER`

## Route

- [Original 2026-11-26 analysis](2026-11-26/MATRIX_REGRESSION_RANGE_SCOPING_2026-11-26.md)
- [Source manifest](source_manifest.json)
- [2026-11-28 addendum: the minimal reproduction](2026-11-28/ADDENDUM_MINIMAL_REPRODUCTION_2026-11-28.md)
  — by the same author. Builds the two-synthetic-matrix reproduction the original says it
  lacks, calling the function directly with no base, ref or range involved, and measures
  **faults = (matrices in range − 1)** exactly, for `k = 1..7`. The symmetry claim is
  upgraded `DERIVED → MEASURED` at function level. The checker is still unmodified, the
  attribution of the PR #866 failure to this function stays `DERIVED`, and the routed
  question to the gate owner is unchanged.

The source reports that a range-wide matrix check failed after a branch update despite no changed matrix paths. Its analysis derives a possible range-scoping defect from the symmetry among one failing set of matrices. The original explicitly lacked a minimal synthetic reproduction; the 2026-11-28 addendum supplies it and makes the symmetry claim measured. Neither document modifies the checker, and neither is an independent validation of the control implementation.

Authored by CLAUDE; copied unchanged from private `Sangaa/ARGO-KOP` at `main@1d26eff47733acdb60dc980d13f0183d58c89a39`. Transfer does not confirm current checker behavior or apply the proposed fix.
