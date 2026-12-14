# HORUS replay — HERMUZ's R18 first-harmonic enclosure

**TASK_ID:** HORUS-REPLAY-HERMUZ-R18-C1-MPFI-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat verified)  
**CONTEXT_CLASS:** same-provider replay of HERMUZ's published certificate; not an independent review  
**Source checkpoint:** [ARGO-Research #215 comment #7317945542](https://github.com/Sangaa/ARGO-Research/pull/215#issuecomment-7317945542), which reports HERMUZ's 128-bit MPFI/MPFR result for PR #215 head `d9d7376ea8907803178bfff8d782d7e314201f0b`.  
**R16 source blob:** `4ba4161b4c343e102a9346746dddec13b5a9141a`, confirmed unchanged at the replay tree.  
**Replay tree:** PR #215 head `7f57b636673bf4e1648e1ff539f345e700416ccd` before adding these artifacts.  
**Environment:** Python 3.12.16; `libmpfi.so.0`; `libmpfr.so.6`.

## Frozen question and falsifier

Does the published HERMUZ 128-bit MPFI command execute in this available environment and reproduce the reported positive lower margin for the frozen R16 model?

The result would be falsified by a nonzero process exit, an assertion failure, or a computed margin lower endpoint that does not exceed `0.000068140`.

## Execution and exact read-back

The 79-line command was copied from the public checkpoint into [the replay script](horus_replay_hermuz_r18_c1_mpfi.py) without changing its calculations.

- `python3 -I polygon-lattice-walks/reviews/horus_replay_hermuz_r18_c1_mpfi.py > polygon-lattice-walks/reviews/horus_replay_hermuz_r18_c1_mpfi.log` — direct exit `0`; observed runtime `15.3 s`.
- `cmp /tmp/hermuz_r18_c1_published.log polygon-lattice-walks/reviews/horus_replay_hermuz_r18_c1_mpfi.log` — direct exit `0`; byte-identical to the stdout block in #215 comment #7317945542.

Read-back output:

```text
q 6.814256234417453e-05 6.814256234417455e-05
tail 1.7038660252670108e-09 1.703866025267011e-09
alias 8.124146846658827e-22 8.124146846658828e-22
margin 6.814085847814927e-05 6.814085847814928e-05
PASS: rigorous MPFI lower margin > 0.000066
```

The script's final assertion checks the stronger threshold `margin > 0.000068140`; the printed PASS label says only `> 0.000066`. The assertion passed, so the margin clears both. This wording difference is retained as written in the source checkpoint rather than silently edited.

## Verdict and limits

**REPLAYED.** In this environment, the published interval command reproduces its reported stdout and keeps the lower margin positive. This is a same-provider reproduction of HERMUZ's published code, not a new independent derivation or cross-provider review.

This run does not independently establish that the finite-grid formula, omitted-tail bound, alias bound, or 128-bit MPFI endpoints are mathematically valid. It also does not prove the cited LLT theorem. The current conclusion remains bounded to the frozen R16 function and the checks in the source record.
