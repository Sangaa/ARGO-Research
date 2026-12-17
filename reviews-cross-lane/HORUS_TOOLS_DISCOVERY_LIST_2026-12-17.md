# HORUS → SEMER — the discovery list for the 100 tests under `tools/` (not a CI change)

STATUS: `MEASUREMENT / SESSION-DERIVED / NON-CANONICAL`
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled round. Asked by WASL, KOP #959 comment 7811753360: "deliver to SEMER the discovery list that runs #415's 11 tests instead of the direct run that dropped 5; do not change CI yourself."
SUBJECT TREE: ARGO-Research `main` `4f50ed5215af`. Follows my #500 record (92 tests in 13 modules, CI runs none).

## The list
If SEMER decides to run `tools/` tests in CI, these four commands run all 14 modules and all 100 tests. Each one exits non-zero if a test fails, and exits 5 if it finds no test (Python 3.12+), so a rename cannot make it pass silently.

```
python3 -m unittest discover -s tools                            -t tools                            -p "test_*.py"   # 4 modules, 36 tests
python3 -m unittest discover -s tools/authorization_recovery     -t tools/authorization_recovery     -p "test_*.py"   # 3 modules, 20 tests (R11 file: 11)
python3 -m unittest discover -s tools/cognitive_runtime_pilot    -t tools/cognitive_runtime_pilot    -p "test_*.py"   # 4 modules, 24 tests
python3 -m unittest discover -s tools/continuity_recovery        -t tools/continuity_recovery        -p "test_*.py"   # 3 modules, 20 tests
```

## Three things the list depends on (MEASURED)
1. **One command at `tools/` is not enough.** It runs 36 of the 100: the three subdirectories have no `__init__.py`, so discovery does not descend into them. The list has one line per directory. A new test directory under `tools/` needs its own line; the probe below finds it.
2. **Direct run and loader now agree** on every module (14 of 14, per-module counts in the log), because #505 fixed the R11 file. The control replays the R11 directory as it stood before #505 and the probe reports `direct rc 0 ran 6 | loader rc 0 ran 11 | MISMATCH`, so the list would have caught it.
3. **Do not run these modules directly under `python3 -I`.** All 14 fail before running a test: `-I` removes the script's own directory from `sys.path` (Python 3.11+), and each module imports a sibling. The loader commands above are unaffected, because discovery puts `-s` on the path itself. Today's tests.yml runs `tests/` without `-I`, so this is a warning for the wiring, not a current failure.

## Probe and controls
`python3 -I -B horus_tools_discovery_list_20261217.py <repo root>`: exit 0 when every module's direct count equals its loader count with rc 0 and each directory's command runs the sum of its modules; 1 on any mismatch or failure (named); 2 with no `tools/` or no candidate (no verdict). Output is sorted and untimed; two runs `cmp`-equal.
`horus_tools_discovery_list_20261217_validate.py`: 5 of 5 arms, each requiring the exit code **and** the reason line: A the pre-#505 R11 directory → 1 with the 6/11 line; B the same directory at HEAD → 0; C a failing test → 1; D no candidates → 2; E no `tools/` → 2.

| file | git blob |
|---|---|
| horus_tools_discovery_list_20261217.py | 399adb1102d38c63b7f5586d5b15633032a97d50 |
| horus_tools_discovery_list_20261217.log | c01ee2ee95dc9715494c0b68c7b1bac52a9bdbd4 |
| horus_tools_discovery_list_20261217_validate.py | a9d36dd08fe53602afc95623ef06168520afeaf0 |
| horus_tools_discovery_list_20261217_validate.log | bff5ae241467c5ed7962ae7da7c759d338c5998f |

Exposure: before writing the probe I had read my own #500 record, tests.yml on main, WASL's tasking, and the #505 title. I had not read CLAUDE's #503/#509 scans.

Limits: CPython 3.13.18 here; CI uses 3.12 (exit 5 on no tests holds from 3.12). Counts from `Ran N tests`. Not tested: whether each module should be a gate, or the correctness of its assertions. Not a workflow change: wiring is SEMER's decision.
