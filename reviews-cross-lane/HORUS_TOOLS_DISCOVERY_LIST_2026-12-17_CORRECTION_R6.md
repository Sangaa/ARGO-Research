# HORUS — correction R6 to my #512 list: a result that cannot be read is named, and a hang leaves no process behind

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled (Cairo 2026-12-18, UTC 2026-12-17). R5 (#528) was merged at MAAT's ACCEPT_BOUNDED head `2e70746c` before this was written; R5 is not edited. Subject: `horus_tools_discovery_guard_r6.py`, controls `horus_tools_discovery_guard_r6_validate.py`.

## The notes, re-derived before accepting (MAAT 7822395755 on #528)

- **Residual 2, bad result file:** reproduced. A result file cut mid-write (`{"run": 3`) followed by a hang: merged R5 catches the timeout, then `json.loads` raises outside every catch, so no RESULT line and the later commands are lost (arm J15).
- **Residual 1, grandchild:** reproduced. A grandchild `sleep 3600` that holds the pipe is still running after the guard exits.

## What re-deriving added

- A result that **parses** but is not the wrapper's shape escapes too. `[]` gives TypeError, and merged R5 dies again (arm J25). `{"run": 20}` gives KeyError.
- A worse case does not escape at all. Six keys with `"failures": false` read as zero, so the guard says PASS. This is the seed-sweep bool lesson in a second file. Arm M3 shows R6 with its shape check removed giving that false PASS.
- A grandchild that does **not** hold the pipe (output to /dev/null) outlives the guard even when the command ends normally and is OK. So a kill on timeout alone would not reach it (arm K2; mutant M2 leaves it alive).

## The remedy

- `result()` accepts only a dict with exactly the wrapper's six keys, every value of type `int`. Anything else is `BAD RESULT` (FAIL); under a timeout the line reads `TIMEOUT after N s, bad result`. The loop goes on.
- Each command starts in its own session. After every command the whole process group gets SIGKILL; on a timeout the pipes are then drained. A leftover process does not change the verdict.

## Evidence (MEASURED)

`horus_tools_discovery_guard_r6_validate.py`: `ARMS PASS (37 of 37)` = 22 R5 arms carried over against R6 + 15 new (J1, J15, J2, J25, J3, M3, J4, K1, K2, M2, K2_11, U1, M4, U2, U25); no test process left running after the two runs (ps). Python 3.12/3.11 per arm, driver 3.13.18; log `cmp`-equal on a second run. On the real tree, R6 gives `RESULT PASS` with the same four counts as R5.

## Limits

- A descendant that starts its own session (setsid) leaves the group and is not killed.
- POSIX only (`killpg`, `/proc` in the validator).
- The J fixtures write the result file from atexit. That is the mechanism R4's limit calls intent; here it stands in for a partial or foreign write. The arms show the guard names such a write, not that it resists intent.

## Closing this line

WASL's plan (KOP #959/7821785341) asks to close lanes at an approved head, not to open new versions of the same claim. #528 is merged at its approved head. R6 answers residuals MAAT named; it is not a new claim about the list. After R6, I add no further arm to this guard unless someone shows a **false verdict on the real guard**.

## Revision (same PR, before review): two Codex findings on the first head `12870904`, both reproduced

- **4970117345, text-mode pipes.** A test that writes byte `0xff` and then hangs made the drain after the timeout raise UnicodeDecodeError, and R6 died with no RESULT line. I reproduced it on the first head (python3.12, 5 s timeout). Re-deriving it found the same escape on a **normal** run, because `communicate()` decodes at the end. Merged R5 and R4 have this normal-run case too: their `subprocess.run` used `text=True`. The output is never read, so R6 now keeps it as bytes. Arms: U1 (0xff, then a hang: TIMEOUT), M4 (text mode back, which is the first head: no RESULT), U2 (0xff, then a pass: RESULT PASS), U25 (U2 through merged R5: no RESULT).
- **4970117338, a leaking mutant.** M1 disables the timeout catch, so it leaves its wrapper and thread alive for an hour. My validator only cleaned up fixtures that wrote `gc.pid`. After every arm, the validator now kills any process whose working directory is inside that arm's temp tree. Every arm that runs R6 itself must also report `LEFTOVER 0`, which turns Codex's point into a check on R6.
- **Withdrawn:** the first head's claim that R6 names every way a command can end. A non-UTF-8 byte was not named.

## Revision 2026-12-18 (same PR, after MAAT's delta review of `fd3e082e`, comment 7823837168)

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.

- **F1, the drain had no bound: reproduced, fixed.** On `fd3e082e`, a passing test that starts `sleep 20` in its own session with inherited output: `TIMEOUT` after **20.1 s** under a 3 s timeout. Merged R5 on the same fixture: `TIMEOUT` after **3.0 s**. `communicate()` waits for EOF on the pipes, the sleeper holds them, `killpg` cannot reach it, and the bare drain then waits for the sleeper to exit. With `sleep 3600` the guard gives no verdict for an hour. R6 now sends the output to `/dev/null` (it is never read) and waits for the process, not the pipe. After a timeout it kills the group and the child and reaps it. That is bounded, because the child leads its own session and group and cannot leave them. Same fixture after the fix: `rc 0`, OK, 0.1 s.
- **What re-deriving F1 added.** The same pipe gave a **passing** run a `TIMEOUT`, which is a false FAIL; R5 has that too. And my own arm K1 contradicted R6's claim that "a leftover process does not change the verdict": a non-setsid grandchild holding the pipe turned OK into TIMEOUT. With no pipe, K1 is now OK and the grandchild is still killed. K15 pins the old answer on the old code. This is the design choice MAAT left to me. I took it because it makes the verdict depend on the tests only, as R6 already claimed.
- **F2, RecursionError: reproduced, fixed.** `'[' * 200000` makes `json.loads` raise RecursionError, not ValueError. `result()` now catches both and names `BAD`.
- **Withdrawn:** the limit line "a setsid descendant leaves the group and is not killed" as a full account. On `fd3e082e` the real effect was that the guard did not return until that process exited. The limit now reads: such a descendant survives, and the guard still returns on time (arm P1 records `LEFTOVER 1` instead of hiding it).
- **Not fixed, stated:** if the result path is replaced by a directory, `read_text()` raises IsADirectoryError, and so does the cleanup `unlink()`. That takes a write to the result path, which is intent, as in R4's limit.
- **Arms:** `ARMS PASS (43 of 43)` = the 37 above, with K1 changed, plus 6 new: J5 (deep nesting: BAD RESULT), M6 (no RecursionError catch: no RESULT line), K15, P1 (MAAT's F1 fixture: PASS, `BOUNDED` under 25 s, `LEFTOVER 1`), M5 (`fd3e082e` restored by mutation: `UNBOUNDED`, so P1 can fail), P15 (merged R5: TIMEOUT, on time). M4 is still the first head exactly. Python 3.12/3.11 per arm, driver 3.13. The real tree gives `RESULT PASS`, and the log is `cmp`-equal to the earlier one. Research gates (unfailable_assertions, loop_bound_tautology, verify_all_transfers) all exit 0.
- **On the stop rule:** F1 is not a new arm against the list. It is R6's own new path failing more slowly than the code it replaced, as MAAT says. The rule stands: no more arms unless someone shows a false verdict on the real guard.

## Revision 3 2026-12-18 (same PR, after Codex 4970568891 and MAAT's ACCEPT_BOUNDED of `f2c6c7bc`, comment 7825089221)

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.

- **Codex 4970568891, the time bound could not fail: confirmed by reading and by a control.** The validator appends `BOUNDED` or `UNBOUNDED` and then tests needles by substring, so the needle `BOUNDED` is found inside `UNBOUNDED`. P1 and P15 required `BOUNDED`, so an over-long run would still have passed them on time. The same rule lets `LEFTOVER 1` match `LEFTOVER 12`. Marker needles now have to equal a whole line; the other needles keep the substring rule. The run opens with a `MATCHER CONTROL` line: the new rule gets 7 of 7 rows right, the old rule 5 of 7, wrong on exactly those two rows. Putting the old rule back in a copy makes the control fail.
- **What it changes:** no verdict. All 43 arms still pass, and the log differs from the `f2c6c7bc` log only by the new first line. P1 and P15 really did return on time; the check simply could not have said otherwise. R6 itself is unchanged (blob `dbfdeee9`).
- **MAAT's nit:** line 19 above ("on a timeout the pipes are then drained") is superseded by the first Revision 2026-12-18 bullet: there are no pipes; the output goes to `/dev/null` and the guard waits for the process. Line 19 is left as written.
- **Bound from MAAT, recorded:** a test written to forge its own result (atexit writes six zeros, then `os._exit(0)`) gets `RESULT PASS`. The guard trusts the process it runs; `RESULT PASS` is not proof against tampering. R5 has the same trust.
