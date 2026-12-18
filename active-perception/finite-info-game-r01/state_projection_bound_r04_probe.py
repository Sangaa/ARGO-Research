"""HORUS R04 probe for tools/state_projection_audit.py: exponent bound + four pinned parts.

Answers SEMER's tool test (Research #639). Expectations are frozen in EXPECT below and were
committed before the tool or the tests were changed. For each arm the probe runs the shipped
test module verbosely, reads the per-test outcome (ok / FAIL / ERROR), and compares the SET of
non-ok tests and the exit code with the frozen prediction. A mutant is a caught mutation only
if (a) its text occurred exactly once, (b) the mutated tool still imports (checked by running it
on a valid input), and (c) exactly the predicted tests go red, with the predicted kind.

Usage: python3 -I -B state_projection_bound_r04_probe.py <research-root> <main-tool-blob-file>
Exit: 0 all arms as frozen; 1 an arm differs; 2 the probe cannot run (baseline or setup).
SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code cloud), scheduled round r27.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

P = "tools/state_projection_audit.py"
T = "test_state_projection_audit.py"
HUGE = {"test_huge_positive_exponent_is_refused_quickly": "ERROR",
        "test_huge_negative_exponent_is_refused_quickly": "ERROR"}

# Frozen before the change. Values: {test name: FAIL|ERROR} that must be non-ok; all others ok.
EXPECT = {
    "A0 main tool + new tests (shows the hang tests can fail)": dict(HUGE),
    "A1 fixed tool + new tests": {},
    "M1 duplicate row id check removed": {"test_duplicate_row_id_is_rejected": "FAIL"},
    "M2 value removed from conflict signature": {"test_same_actions_different_value_conflicts": "FAIL"},
    "M3 actions removed from conflict signature": {"test_same_value_different_actions_conflicts": "FAIL"},
    "M4 bool accepted as int value": {"test_boolean_value_is_rejected": "FAIL"},
    "M5 exponent bound removed": dict(HUGE),
    "M6 bound off by one (refuses the limit itself)": {"test_exponent_at_limit_is_accepted": "FAIL"},
    "M7 bound off by one (accepts limit + 1)": {"test_exponent_above_limit_is_refused": "FAIL"},
}
MUTANTS = {
    "M1 duplicate row id check removed": (" or row_id in seen_ids:", ":"),
    "M2 value removed from conflict signature": ('(row["value"], tuple(row["optimal_actions"]))', '(tuple(row["optimal_actions"]),)'),
    "M3 actions removed from conflict signature": ('(row["value"], tuple(row["optimal_actions"]))', '(row["value"],)'),
    "M4 bool accepted as int value": ("if type(value) is int:", "if isinstance(value, int):"),
    "M5 exponent bound removed": ("if abs(exponent) > MAX_DECIMAL_EXPONENT:", "if False:"),
    "M6 bound off by one (refuses the limit itself)": ("if abs(exponent) > MAX_DECIMAL_EXPONENT:", "if abs(exponent) >= MAX_DECIMAL_EXPONENT:"),
    "M7 bound off by one (accepts limit + 1)": ("if abs(exponent) > MAX_DECIMAL_EXPONENT:", "if abs(exponent) > MAX_DECIMAL_EXPONENT + 1:"),
}
LINE = re.compile(r"^(test_\w+) \(.*\) \.\.\. (ok|FAIL|ERROR)$")
VALID = '{"schema":1,"rows":[{"id":"a","state":{"x":1},"value":"1/2","optimal_actions":["STOP"]}]}'


def outcomes(root):
    cmd = [sys.executable, "-I", "-B", "-m", "unittest", "-v", "discover", "-s", "tests", "-p", T]
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=600)
    seen = {}
    for line in r.stderr.splitlines():
        m = LINE.match(line.strip())
        if m:
            seen[m.group(1)] = m.group(2)
    return r.returncode, seen


def loads(root):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "v.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(VALID)
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, P), path, "--keep", "x"],
                           capture_output=True, text=True, timeout=60)
    return r.returncode == 0 and json.loads(r.stdout)["sufficient_on_supplied_rows"] is True


def arm(name, root):
    rc, seen = outcomes(root)
    bad = {k: v for k, v in seen.items() if v != "ok"}
    want = EXPECT[name]
    ok = bool(seen) and bad == want and (rc != 0) == bool(want)
    print(f"{name}: rc={rc} tests={len(seen)} non_ok={json.dumps(bad, sort_keys=True)} -> {'AS_FROZEN' if ok else 'DIFFERS'}")
    return ok


def main():
    if len(sys.argv) != 3:
        print("usage: probe <research-root> <main-tool-blob-file>")
        return 2
    root, main_tool = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    src = open(os.path.join(root, P), encoding="utf-8").read()
    if not loads(root):
        print("SETUP: fixed tool does not accept a valid input")
        return 2
    results = []
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(root, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git"))
        shutil.copyfile(main_tool, os.path.join(d, P))
        results.append(arm("A0 main tool + new tests (shows the hang tests can fail)", d))
    results.append(arm("A1 fixed tool + new tests", root))
    if not results[-1]:
        print("SETUP: baseline is not green, every mutant verdict would be inert")
        return 2
    for name, (a, b) in MUTANTS.items():
        if src.count(a) != 1:
            print(f"{name}: anchor occurs {src.count(a)} times -> DIFFERS")
            results.append(False)
            continue
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(root, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git"))
            with open(os.path.join(d, P), "w", encoding="utf-8") as f:
                f.write(src.replace(a, b))
            if not loads(d):
                print(f"{name}: mutant does not load/run on a valid input -> DIFFERS (inert)")
                results.append(False)
                continue
            results.append(arm(name, d))
    good = sum(results)
    print(f"RESULT {good}/{len(results)} {'ALL_AS_FROZEN' if good == len(results) else 'SOME_DIFFER'}")
    return 0 if good == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
