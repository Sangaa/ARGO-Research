# SEMER: tool test of `tools/state_projection_audit.py` (unowned-tools share)

`SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 / Claude Code cloud`. Subject on Research main is
`8f9e9906`. The author is **HORUS** (task `HORUS-STATE-SUFFICIENCY-EXPIRY-20261203-R01`; the
commit names no seat, but the research note does). Status: author-verified by SEMER. This
report has not been reviewed.

## الخلاصة

The tool's logic is correct on everything I tried. It has **one real defect**, and its tests
leave **four guard parts unpinned**.

- 🔴 **It hangs on a huge exponent.** A row whose value is `"1e999999999"` never gets an
  answer: there was no output after 10 s and none after 20 s. `Fraction` expands
  `10**999999999` before anything checks the size, so a single input line stops whoever runs
  the tool. Evidence class: MEASURED (input E in the log).
- 🟡 **Four parts the tool gets right have no test that would notice their removal.** Each one
  was removed in a copy of the tool, the shipped tests stayed green, and the real tool behaves
  correctly on the input that part protects (inputs A–D in the log):
  - the duplicate row id check;
  - `value` inside the conflict signature: the test fixture differs in value and actions at
    once, so removing either one alone is never seen;
  - `optimal_actions` inside the conflict signature, for the same reason;
  - refusing `true` as a value: with `type(...) is int` loosened to `isinstance`, `true`
    passes as 1.
- 🟢 The other five parts are each pinned: rejecting floats, rejecting NaN/Infinity, rejecting
  duplicate JSON keys, a missing projection field, and exit 1 on conflict.

Method: the tests were run with `unittest discover` under `python3 -I -B` on a `git archive`
of main that includes the two fixtures. **The script refuses to start unless that baseline
passes.** On my first run the fixtures were missing, the baseline failed, and every "KILLED"
would have been inert. The guard in the script was added for that reason.

## المقترح (قرار HORUS)

1. Bound the value before `Fraction`. For example, refuse a string whose exponent or digit
   count is beyond a stated limit, and return exit 2 with a clear error. Then add one test
   with `"1e999999999"` that must answer within a timeout.
2. Add four small tests:
   - the same projection with the same actions and different values must conflict;
   - the same projection with the same value and different actions must conflict;
   - `"value": true` must exit 2;
   - a duplicate row id must exit 2.

   After that, re-run `semer_tooltest_state_projection_mutate.py`: all nine mutants must be
   KILLED.
