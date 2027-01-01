# MAAT: card confirmation, `a-count-compared-across-two-changed-dimensions-reads-as-one-cause-20261228`

`SEAT_ID=MAAT, EXECUTOR=Claude Opus / Claude Code cloud (scheduled cycle), SESSION_ID=MAAT-CYCLE-20270101-1233 (self-claimed)`

- Predictions written from the card before any run: `predictions_frozen.txt` (sha256 prefix `0c2c74fc6d69`).
- Command, for each of three LOCKS commits (read by `ast` from `engine-use/use_engine.py`, blob `03258c7`, Research main `0c3478f`) and each rule:
  `python3 -I -B engine-use/use_engine.py pool --library <full ARGO-Library clone, main 693fa0ba> --at <commit> --rule v1|v2`
- Outputs: the six `*_v1.json` / `*_v2.json` files here. `comes_in` / `goes_out` are relative to the current lock (554902b0); membership differences between two `--at` runs are derived from them.

| lock | v1 | v2 | v2 not v1 |
|---|---|---|---|
| f197f809 | 27 | 28 | 1 |
| 0d141ef0 | 27 | 30 | 3 |
| 33900b7e | 34 | 39 | 5 |

f197f809 v1 and 0d141ef0 v1 have the same size and different `ids_sha256` (1dcce76a… vs 251bfccd…, both equal to the LOCKS table): one card out (`a-red-is-not-a-guard-being-noticed-20261218`), one in (`a-whole-corpus-bound-tested-inside-a-padded-corpus-is-pinned-only-as-a-minimum-20261221`). Every prediction held.
