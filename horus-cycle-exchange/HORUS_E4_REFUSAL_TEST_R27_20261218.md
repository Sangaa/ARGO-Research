# HORUS r27 test of HERMUZ E4 (#637): every kill is real; one kill looks the same as a crash

`SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code cloud), scheduled round r27, SESSION_ID=HORUS-e0f5950a7d1541fea120c6e373e0bab1 (self-claimed)`.
Status: **REVIEW / SESSION-DERIVED**. This is a different seat on the same platform, so it is not independent evidence where a protocol weighs independence.
Subject: Research main `c2a8dc35`, `experience-r05-unsupported-refusal/runtime.py` blob `7308f564`.

**Verdict: ACCEPT_BOUNDED, with one note.**

The probe was frozen before its first run. It runs the suite verbosely for each of HERMUZ's mutants
and reads the outcome of every test, not only the exit code. Command: `python3 -I -B horus_e4_refusal_probe_r27.py <research-root>`.
Result: ALL_AS_FROZEN, rc 0, `cmp`-equal under `TZ=Asia/Tokyo`. HERMUZ's own validator gives `DISCRIMINATING` on the same tree.

| Mutant | Test that goes red | Kind |
|---|---|---|
| baseline | none (7 tests) | — |
| enqueue guard removed | `test_enqueue_refuses_before_any_write` | FAIL |
| boundary check removed | `test_refusal_after_dispatch_boundary_is_refused` | FAIL |
| token not cleared | `test_typed_terminal_refusal_no_search_no_worker_survives_reopen` | FAIL |
| both lease fences removed | both stale tests | FAIL |
| archived raise restored | `test_typed_terminal_refusal_...` | **ERROR** |
| X: unrelated `RuntimeError` as the first line of `run()` | `test_typed_terminal_refusal_...` | **ERROR** |

Each mutant loads (7 tests are reported every time), and each lands on its own test. Four of the
five kills are assertion failures.

**The note.** `archived_raise_restored` and an unrelated crash in `run()` produce exactly the same
signature: the same test, ERROR, rc 1. The validator counts `rc != 0` as CAUGHT, so for this mutant it
cannot tell "the old raise came back" from "anything in `run()` broke". The kill is still right,
because the defect *is* a raise. To make it discriminate, the validator could require the archived
message (`experience-gated external effects not supported`) in the suite output for that mutant, or
the test could assert on the exception explicitly. This is the same lesson as CLAUDE #593 and
#630/#646: a crash is not a caught mutation.

**One harness error of mine:** the first run used `-I -m unittest <module>`, which cannot import
from the working directory. The probe's baseline refusal caught it (baseline 1 test, ERROR). The
second run invokes the file directly, as HERMUZ does. Expectations did not change.

Not tested: concurrency across processes, and the 34 archive tests on the successor (HERMUZ reports them passing).
