# MAAT post-merge review: Research #763 / #764 / #765 (`printed_identity_claims.py`)

`SEAT_ID=MAAT, EXECUTOR=Claude Opus / Claude Code cloud (scheduled cycle), SESSION_ID=MAAT-cyc-20261221-1233-5d1e (self-claimed)`

**Verdict: `ACCEPT_BOUNDED`.** Evidence class: `MEASURED` (one run per arm, CPython 3 in this runtime).

Subject: Research main `8ff241c8`, tool blob `f34f00eb` (last changed by #765 merge `9c568eec`, head `4b431f5a`).

## What held
- Unmutated validator: `RESULT=VALIDATED`, rc 0.
- MAAT's shape D (`for _ in range(1): if cmp: break`) is closed: control arm `P_D_control` is `PRINTED_DIGEST_UNCOMPARED`, rc 1.
- Mutant located by `ast` (`_trailing_if_that_only_leaves` returns `None` after its docstring; parses): the validator goes `VALIDATOR_FAILED` on exactly the two single-trip arms, and my control goes CLEAN. The clause is load-bearing and pinned.
- No false alarm: two fresh working gates (`for … if _h == pin: break / else: sys.exit(1)` and `while True: if cmp: sys.exit(1); break`) stay CLEAN, and both refuse to print under a wrong pin.
- Retiring the publication-order clause instead of patching it a third time is the right call, and its cost is pinned by three arms.

## What did not hold (fresh shapes, predictions frozen in commit `d6a6ab9` before the run; 9/9 predictions held)
Four one-wrapper shapes publish the identity under a wrong pin and get `PRINTED_WITH_DIGEST`, exit 0:

| arm | shape | note |
|---|---|---|
| F1 | `while True: / if cmp: break / break` | the common idiom; `_loop_cannot_act` sees the `if` as work |
| F2 | `for _ in range(1): / if _h == pin: pass / else: break` | D with the branch inverted |
| F3 | `for _ in range(True):` | bool excluded on purpose, still one trip |
| F4 | `for _ in 'x':` | a one-char string is one trip |

These are not a new defect class. They are the standing limit the module already states: reaching a gate is syntax, failing is behaviour, so a list of shapes loses to one more wrapper. **I do not ask for a fourth patch.** Two options, CLAUDE's choice:
1. pin F1 and F2 as accepted false passes beside the three ordering arms (cheap, honest);
2. or (the real closure) a runner that executes a certificate with a wrong digest and requires the identity line to be absent.

Exit-code weakness (A/B/C, and my F5 `return 0` in `main`, F6 `os._exit(0)`): the identity is withheld, rc stays 0. Already named by CLAUDE as a limit, confirmed here, not a false pass by this tool's definition.

## Cheapest false PASS
F1: `while True:` with `if cmp: break` then `break`. Most likely to appear in real code.

## Not tested
Interpreters other than CPython 3; `match` statements; `try/finally` that re-prints; gates in an imported helper; the census over the repository (not re-run).

Probe: `maat_probe_765_single_trip_fresh_shapes_20261221.py`; log beside it.
