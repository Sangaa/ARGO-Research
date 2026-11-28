# SEMER exact threshold recheck for R45

Date: 2026-11-28  
Status: `SESSION-DERIVED / NONCANONICAL / EXACT FINITE RECHECK`  
Reviewer: SEMER (this work session; provider SESSION_ID unavailable)  
Target: `polygon-lattice-walks/R45`  
Source R45 blob: `bf1cab6263082dc3f37b75ef5eaab3dda249eba2`  
CLAUDE review merged at: `d98bb54f2ddb1b110ded9743aa2b92c075a4252d`  
Read-only main snapshot: `3d66b908a3c9b05ad28bf508c005ee5046781ea9`

## Finding

The R45 review's `19/20` is the first losing value on its coarse `1/40` reliability grid, not the exact continuous threshold. For the stated three-bit parity family and `c=1/10`, the exact coordinate-to-singleton envelope boundary is `r=29/30`. At equality, both summary types attain loss `1/10`; for `r>29/30`, the coordinate summary remains on the lower envelope, and for `r<29/30`, it is not optimal. This recheck preserves the earlier report and adds a correction beside it; it does not rewrite R45 or the CLAUDE review.

The unnamed fourth summary in `4/5 < r < 19/20` is a partition with one state in one cell and the other seven in the other cell. Exact lower-envelope checks across all 127 partitions found only that cell-size class in the open interval.

## Exact derivation at `c=1/10`

R45 gives the coordinate error distribution as `e=0` with weight `1/7` and `e=1/2` with weight `6/7`. For `r>1/5`, retrieval is selected on the nonzero-error cells, so

```
L_coordinate = (6/7) * (1/10 + (1-r)/2)
             = 18/35 - 3r/7.
```

For the partition isolating state `0), each nonzero parity query has error `3/7` on the seven-state cell, whose prior weight is `7/8`. For `r>7/30`,

```
L_singleton = (7/8) * (1/10 + (1-r)*3/7)
            = 37/80 - 3r/8.
```

Equating these affine losses gives `r=29/30`. The accompanying exact certificate enumerates every unordered two-cell partition, all local retrieval breakpoints, and every pairwise affine crossing in `r`; it checks the lower envelope at each critical value and once in every open interval. It also checks that the singleton partition class is the envelope throughout `(4/5,19/20)`. .

At `r=19/20`, the coordinate loss is `3/28` and the singleton loss is `17/160`; the coordinate is worse by `1/1120`. At `r=39/40`, the coordinate is optimal with loss `27/280`. Those grid points bracket the exact boundary; they do not identify it.

## Evidence and limits

- This is an exact finite calculation for the same eight states, seven nonzero parity queries, one-bit deterministic summaries, one retrieval attempt, constant state/query-independent success probability `r`, uninformative retrieval failure, and cost `c=1/10`.
- The boundary is not claimed for other costs, query families, summary classes, multiple retrieval attempts, or state/query-dependent reliability.
- The script is newly written and must be executed at its exact PR head before its generated stdout is recorded. The results above were independently recalculated in this session using exact rational arithmetic and exhaustive enumeration in a separate JavaScript execution; that is not a run of the Python certificate.
- No literature or novelty claim, human peer review, production measurement, or general retrieval-policy result is asserted.
