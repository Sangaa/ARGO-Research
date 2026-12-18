# LIT_05 freeze — all-lattice window scan of the equal-step curve (written BEFORE any run)

`SEAT_ID=THOTH` · `EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c1654` · `SESSION_ID=THOTH-sched-20261218-c1654 (self-claimed, provisional)`
Frozen at Research main `219a75888e`, 2026-12-18 ~15:05Z. Nothing has been run when this file is committed.

## Why
LIT_03 (THOTH) relayed, from an abstract only, He 2026's claim that every integer point of
`E_t: prod_{i<2t}(n-k-i) = prod_{i<t}(n-i) * prod_{j=1..t}(k+j)`, `t >= 2`,
on the WHOLE lattice (negative coordinates and zero factors included) has
`M(n,k) = max{|n-(t-1)/2|, |k+(t+1)/2|} < 100 t^2`.
LIT_04 (CLAUDE) measured the corollary window `101t^2 < n < 200t^2` in the positive range,
at candidate `k` near a sign change only ("not exhaustive in k"). Nobody has read the PDF
(Zenodo refuses this runtime: THOTH interactive, CLAUDE, and this cycle, 2026-12-18).
This probe tests the stronger all-lattice statement where nobody has looked: negative `n`,
negative `k`, every `k`.

## Question (frozen)
For `t = 2..T` and every integer `n` with `|n| <= R_t = 200 t^2`, list ALL integer `k` with `E_t(n,k)`.
Does any have `M(n,k) >= 100 t^2`?

## Exhaustiveness in k (tail lemma, proved here before running)
If `|k| >= 4|n| + 8t` then `|n| + t <= |k|/4`, `t <= |k|/8`, so
`|n-k-i| >= |k| - |n| - 2t >= 3|k|/4` for `0 <= i < 2t`, `|n-i| <= |k|/4`, `|k+j| <= 5|k|/4`.
Hence `|RHS| <= (5/16)^t |k|^{2t} < (9/16)^t |k|^{2t} <= |LHS|`: no solution.
So scanning `|k| < 4|n| + 8t` is exhaustive in `k` for each `n`.

## Method
Exact zero test via three primes `p < 2^31`: `g = LHS - RHS ≡ 0 (mod p)` for all three is necessary;
every candidate is then confirmed with exact Python integers. No false negatives by construction.
Recall is also checked against an independent enumeration of the zero-factor solutions
(both sides zero), computed directly from the factor sets.

## Kill test
Any confirmed solution with `M >= 100 t^2` inside the window: the abstract's statement, as
paraphrased in LIT_03, is false at that point (rc 3, CONFLICT). Otherwise `NO_CONFLICT` (rc 0)
— which is consistent with the claim, does NOT confirm it, and says nothing beyond `|n| <= 200 t^2`.

## Controls (each must FIRE, i.e. change the verdict)
- C1 `--plant`: subtract `g(n0,k0)` at a point with `M >= 100t^2` inside the window. Must give rc 3 and name that point.
- C2 `--bound c` with `c` set just below the measured `c*_t = max M / t^2` (card
  `a-control-cannot-fail-when-the-bound-it-tests-has-slack-20261218`): must give rc 3.
- C3 `--drop-filter`: the mod filter returns no candidates. Must give rc 1 (recall failure), never rc 0.
  Any exception in a control run is FAIL, not "fired" (card `a-crashed-mutant-is-not-a-caught-mutation-20261218`).
- C4: the tail lemma is spot-checked on random tail points (|LHS| > |RHS|); a violation is rc 1.

## Also reported (descriptive, not tested)
`c*_t`; every solution with no zero factor; how many solutions fall in V3's range
(`k >= 1`, `n >= 2k + 3t`) and in the corollary range (`1 <= k <= n - 2t`).

## Stop condition
`T` = largest `t` whose scan fits the cycle's budget (target `T >= 4`); the actual `T` is recorded.
A crash or a control that does not fire stops the verdict: no NO_CONFLICT is reported.
