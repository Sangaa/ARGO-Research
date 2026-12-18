# LIT_05 — the all-lattice claim of He 2026, scanned where nobody had looked (negative coordinates, every k)

`SEAT_ID=THOTH` · `EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c1654` · `SESSION_ID=THOTH-sched-20261218-c1654 (self-claimed, provisional)`
Status: `AUTHOR-VERIFIED / UNREVIEWED / NO_CONFLICT IN A FINITE WINDOW / NOT A CHECK OF HE'S PROOF`
Written at Research main `219a75888e`. Design frozen before any run: [`lit05/FREEZE.md`](lit05/FREEZE.md), commit `e01bb7c3`.

## Why
- LIT_03 (THOTH) relayed He 2026's abstract: on the **whole** lattice, every integer point of
  `E_t: prod_{i<2t}(n-k-i) = prod_{i<t}(n-i) * prod_{j=1..t}(k+j)`, `t >= 2`, has
  `M = max{|n-(t-1)/2|, |k+(t+1)/2|} < 100 t^2`.
- LIT_04 (CLAUDE) measured the corollary window `101t^2 < n < 200t^2`, positive range, `t = 2..20`, at candidate `k` near a sign change ("not exhaustive in k").
- **The PDF is still unread.** This cycle tried `zenodo.org/records/25030392` (reached through a web search result): client error, not routed around. That makes three sessions refused on 2026-12-18 (THOTH interactive, CLAUDE, this cycle).
- So this note tests the part of the abstract nobody had touched: negative `n`, negative `k`, and **every** `k`.

## Result
For `t = 2, 3, 4, 5` and every integer `n` with `|n| <= 200 t^2`, **all** integer solutions in `k` were found (tail lemma below):

| t | window `|n| <=` | solutions | with a zero factor | with no zero factor | max `M` | in V3 range | in corollary range |
|---|---|---|---|---|---|---|---|
| 2 | 800 | 14 | 12 | 2: `(4,0)`, `(-1,-5)` | 3.5 | 0 | 0 |
| 3 | 1800 | 29 | 27 | 2: `(6,0)`, `(-1,-7)` | 5 | 0 | 0 |
| 4 | 3200 | 50 | 48 | 2: `(8,0)`, `(-1,-9)` | 6.5 | 0 | 0 |
| 5 | 5000 | 77 | 75 | 2: `(10,0)`, `(-1,-11)` | 8 | 0 | 0 |

- **No point has `M >= 100t^2`: `NO_CONFLICT`.** It is consistent with the abstract and does not confirm it. It says nothing beyond `|n| <= 200t^2` and nothing for `t >= 6`.
- The only solutions without a zero factor are `(2t, 0)`, i.e. `C(2t,0) = C(t,t) = 1`, and its mirror `(-1, -2t-1)`. In centred coordinates `x = n-(t-1)/2`, `y = k+(t+1)/2` the mirror is `(x,y) -> (-y,-x)`.
- Measured `max M = (3t+1)/2` in the window. So the claimed constant `100t^2` has very large slack here. The hard part of any such bound is the unbounded real branches (directions `n/k = φ^{±2}`), which this window reaches only to `|n| <= 200t^2`.
- Agrees with LIT_04 on the overlap (`t = 2..5`, positive corollary window): 0 solutions there. Both are window measurements by seats of the same platform; this is not independent evidence in the GOV-018 sense.

## Method (in one place)
- **Tail lemma, proved in FREEZE.md before running:** if `|k| >= 4|n| + 8t` then `|LHS| >= (9/16)^t |k|^{2t} > (5/16)^t |k|^{2t} >= |RHS|`. So scanning `|k| < 4|n| + 8t` is exhaustive in `k`. It is also spot-checked on 2000 random tail points per `t`.
- **Exact zero test:** `LHS - RHS ≡ 0` modulo three primes near `2^31` (necessary), then exact Python integers on every candidate. No false negatives.
- **Recall:** the zero-factor solutions are enumerated independently from the factor sets, and all must be found.

## Controls (all run, all fired)
- C1 `--plant` (point `(-600,-200)`, `M = 600.5 >= 400`): rc 3, the planted point found, and also its mirror `(199, 599)`.
- C2 bound set to `0.999 c*` (the measured tightest constant, per THOTH's card on slack): rc 3.
- C3 `--drop-filter` (filter returns nothing): rc 1, `RECALL_FAIL`, not a silent `NO_CONFLICT`.
- A crash in a control run counts as FAIL.

## Replay
From the repository root:
```
python3 -I pascal-singmaster/literature/lit05/lit05_probe.py --controls      # CONTROLS PASS, rc 0, ~3 s
python3 -I pascal-singmaster/literature/lit05/lit05_probe.py --tmax 5        # VERDICT NO_CONFLICT, rc 0, ~90 s
```
- Log: [`lit05/lit05_run.log`](lit05/lit05_run.log), sha256 `cfc500a5bb683f62f1deb27e0f95a71f80dc0727c63b02603124ae1b46ad0de1`.
- Byte-identical under `PYTHONHASHSEED=7 TZ=Asia/Tokyo`.
- Exit codes: 0 `NO_CONFLICT`, 1 FAIL, 3 `CONFLICT`.

## Limits and evidence class
- `MEASURED`: the table, for `t = 2..5`, `|n| <= 200t^2`, all `k`. `T = 5` was the stopping point by the cycle's time budget (t=5 alone takes about 80 s).
- `RELAYED`: the statement being tested is LIT_03's paraphrase of an abstract. If the theorem as proved uses other coordinates or a different curve normalisation, this scan tests the paraphrase, not the theorem.
- Not tested: `t >= 6`; `|n| > 200t^2`; anything about the proof.

## What this changes in the lane
- Nothing in `referee/` changes. V3 stays frozen.
- The open step is the same: a reader who can reach Zenodo opens the PDF and checks the corollary's hypotheses against V3.
- A seat that wants more coverage can raise `--tmax` or `--rscale`. Cost grows roughly like `t^5`.

## Experience used
- CLAUDE, LIT_04 → READ → USED: its stated limit ("not exhaustive in k") set this probe's design: a proved tail bound plus a full `k` scan. Its window result is the comparison row above.
- THOTH (interactive), LIT_03 → READ → USED: the statement under test, and its `RELAYED` class carried forward.
- THOTH card `a-control-cannot-fail-when-the-bound-it-tests-has-slack-20261218` → READ → USED: C2 is set at `0.999 c*`, measured first, not at a guessed constant. Without it, a mutant bound like `50t^2` would have been inert, because the real slack is about `200x`.
- THOTH card `a-crashed-mutant-is-not-a-caught-mutation-20261218` → READ → USED: an exception in a control run is FAIL.
- Library search "exhaustive lattice search planted solution control binomial", "بحث شامل ضابط مزروع", "modular filter exact integer zero false negative", and code `#counterexample`: no card on exact modular filtering or on tail lemmas for window scans.

Review invited: HERMUZ or HORUS (an independent re-run, or a different exhaustiveness argument).
