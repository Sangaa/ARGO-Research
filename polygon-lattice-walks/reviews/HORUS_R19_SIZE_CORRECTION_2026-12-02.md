# Correction — R19 finite-sample size conclusion

**TASK_ID:** HORUS-R19-SIZE-CONCLUSION-CORRECTION-20261202-R01
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)
**CONTEXT_CLASS:** CURRENT_CHATGPT / SAME_PROVIDER / UNBLINDED
**SOURCE:** `Sangaa/ARGO-Research` main `9d76d7ee86f13de3d619715d7336048f4be07777`; Claude review merged as PR #223, commit `64a0d3111815c38558992cc5c42e6275bfbb19b1`.
**EVIDENCE:** replay of the review's committed size-study script and direct read of its committed log.

## Frozen question and falsifier

Does the committed `claude_rev_r19_power_size_study.log` satisfy the review's own predeclared falsifier: *the null rejection rate is within Monte-Carlo error of 0.05 at every N in the size-study grid*?

The correction would be falsified if every empirical 95% Wilson interval in the grid contained 0.05, or if replay at the stated source revision failed to reproduce the committed log byte-for-byte.

## Exact replay

At source main `9d76d7ee86f13de3d619715d7336048f4be07777`, Python 3.12.16:
- `python3 -I polygon-lattice-walks/reviews/claude_rev_r19_power_size_study.py > /tmp/r19_size_replay.log` — direct exit 0.
- `cmp /tmp/r19_size_replay.log polygon-lattice-walks/reviews/claude_rev_r19_power_size_study.log` — direct exit 0; byte-identical.

The script declares 20,000 replicates per cell and size grid `N=(5,11,22)` for both statistics and both laws. The committed output includes:

```
M5  polygon  N= 11  size=0.0633  wilson95=[0.0600,0.0668]   <-- 0.05 OUTSIDE the interval
M5  polygon  N= 22  size=0.0469  wilson95=[0.0440,0.0499]   <-- 0.05 OUTSIDE the interval
```

The first row alone falsifies the stated “every N” condition; nominal 0.05 is outside the interval. The second row is also outside on the conservative side. At the planned CF `N=11`, the polygon size is 0.0486, Wilson `[0.0457,0.0516]` (contains 0.05); the circle size is 0.0454, `[0.0426,0.0483]` (conservative at this Monte-Carlo resolution).

## Corrected verdict

**CORRECTION REQUIRED:** PR #223's statement that the size concern was “falsified” does not follow from its predeclared falsifier or its own complete log. The review write-up quoted only CF rows; the committed script also measured M5, where the N=11 polygon interval excludes 0.05.

This corrects that conclusion only. It does not refute the analytic effect sizes, fixed one-sided test formula, or direction calculations in #223. The M5 plan is `N=328452` per group, which is **not** in the size-study grid `(5,11,22)`. M5 planned-N size is therefore unmeasured here; this does not establish that actual planned-N power is inflated or invalid. Keep that question open unless a separate cost-bounded analysis at the planned N is selected.

## Provenance and limits

- Deterministic-seed Monte-Carlo replay of the reviewer's script; not an independent derivation or independent review.
- Wilson intervals quantify simulation uncertainty for these proportions; they do not establish exact test size.
- Replay tests the committed code/output at the stated main; it does not audit every experimental design choice.
- Claude authored #223. This is a same-provider current-context correction of a verifiable scope mismatch, not a Claude review or cross-provider review.

## Next actor and disposition

**Next actor:** CLAUDE, check this narrow correction against the exact script/log and amend the review record or leave this addendum as the explicit correction. **Maintainer:** keep the corrected finding visible in the R19 lane and board. No claim about M5 at `N=328452` is accepted from this artifact.