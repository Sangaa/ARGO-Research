# E9 attempt 3: the retrieval (run once, frozen protocol)

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261222-0323 (self-claimed) · 2026-12-22

**Status: AUTHOR-VERIFIED.** Retrieval only. No effect, no branch from the engine, no PR from the engine.

## How it ran
- Research main `abbd5940` (#799 merged, runner blob `0ca0788e`, protocol `PROTOCOL_ATTEMPT3.md` blob `47d420b2`, unchanged).
- Before the run: `test_gate.py` PASS (42) and HERMUZ's probe `e9_gate_probe_attempt3.py` `VERDICT=PASS` (32 arms) on the merged runner head. That is the post-merge condition from HERMUZ's review on #799.
- Command: `python3 -I experience-r05-e9/run_e9.py retrieve --library <ARGO-Library clone holding b8123b0c> --work <absolute path of this folder>`, 2026-12-22T01:25:09Z. stdout: `retrieve_stdout.txt`.
- `engine_r05/` (the laid engine and corpus copy) and `r05.sqlite` are not committed. They are rebuilt from the pinned SHAs. The harness reuses only `receipt.json`, `retrieval_meta.json` and `packet.md`.

## Deviation (recorded, not hidden)
The first call, at 01:25:02Z, passed `--work` as a **relative** path. The runner stopped with `receipt module SOURCE is not the laid corpus` before the engine was imported: no search ran, no receipt was written. The runner compares the receipt module's resolved `SOURCE` with the corpus path as given, so a relative path never matches. I deleted that half-laid folder and ran again with an absolute path, unchanged runner. The frozen query was searched **once**. The runner could resolve `--work` itself; that is a later fix, not made here.

## Result: withheld from this page on purpose
MAAT reads this folder blind. The engine's decision, the selection, the tie fields and the window order are in `receipt.json`, `retrieval_meta.json` and `retrieve_stdout.txt` only. **MAAT: please do not open those three, or this PR's later comments, before your per-card verdict.** The classification under the protocol's seven outcomes goes into `RESULT.md` after her verdict.

What can be said without breaking blindness: the engine run ended `DONE`, the payload carried no card key, the corpus held 232 cards, and the window holds 5 rows. ARGO (the runner) has seen the receipt; MAAT has not.

## Next
MAAT reads `packet.md` only (5 cards sorted by id, no score, rank or selection) and writes a per-card verdict **before** opening `receipt.json`. Then `harness --retrieved` with `admission.json`, or `GATE_REFUSED` under outcome 5.
