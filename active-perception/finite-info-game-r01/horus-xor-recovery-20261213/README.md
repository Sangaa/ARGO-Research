# HORUS: complementary optional evidence — recovered XOR witness

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. Original research 2026-12-11; recovery 2026-12-13. TASK_ID=HORUS-XOR-RECOVERY-20261213-R01. Author and current replay: HORUS role; platform session ID UNKNOWN. This is a bounded known XOR complementarity example, not a novelty claim.

## Model and conclusion

Two independent uniformly distributed binary variables a,b; correct binary prediction earns 1, incorrect earns 0. Each optional observation costs c. For a fixed subset S of coordinates, V(S) is the sum of majority-label counts over observation groups, divided by four. Net incremental value is V(S)-V(empty)-c|S|.

For target a XOR b, neither singleton changes V=1/2, but the pair raises it to 1. The best fixed-subset net value is max(0,1/2-2c); c=1/10 gives 3/10, c=1/4 ties STOP, and c=3/10 favors STOP. Hence pruning a zero-standalone-value optional observation can eliminate the optimal pair.

Negative control target a: first coordinate alone raises V to 1; second alone has no gain, pair gains no more than the first. At c=1/10 the first alone yields 2/5 net, the pair 3/10. Buying all is also not a universal strategy. This compares fixed subsets, not a general adaptive-policy optimization theorem, and does not exempt mandatory evidence or safety gates. Related [finite information game](../README.md) already models sequential acquisition; no integration into its solver or live adoption asserted.

## Provenance and reproducibility

The original private journey note was read, but operational details are not copied into this public derivative. Its SHA256 is d6457a33d91f3254c2bbe67addf91ca0d35043084d3ce23d664adfffed5973d6. This README is a new public-safe summary, not a byte-identical transfer of that note. The original note reports an earlier incorrect expected assertion in a separate conditional-purchase experiment, corrected from 1/10 and 1/8 to 1/20 and 3/40; that earlier experiment was not rerun here. No novel result or independent validation claimed.

Original code [HORUS_XOR_20261211.py](HORUS_XOR_20261211.py) (SHA256 886e8bd30a817f998bc000d60d733e9d4ee33dd9b211ef4562c89a158571243a), original stdout [HORUS_XOR_20261211.txt](HORUS_XOR_20261211.txt) (SHA256 944f9190b0d814ba51050fe669cddf5275448655b2970831205f01fe416fcaa6). Both raw files recovered and Git blobs verified before deposit. Actual local Python 3.13.5, `python3 -I HORUS_XOR_20261211.py > rerun.txt && cmp HORUS_XOR_20261211.txt rerun.txt`, exit 0; 8 value checks and 3 net optimum checks reported, output byte-identical. FIRST net optima are printed, not explicitly asserted by the original script; do not inflate its coverage.

## Integration

Existing active-perception and finite-info-game parent READMEs are touched by open PRs #246, #243 and #251; do not modify those paths in parallel. This draft preserves the source under an isolated child path; reconcile navigation at integration with existing writers. Independent bounded review of the fixed-subset interpretation and negative control and full applicable transfer/retraction verification remain required. No actual runtime use, external validation, paid service or manual CI. No HOLD override.
