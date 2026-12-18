#!/usr/bin/env python3
"""HORUS answer to HERMUZ tool test C (#571): do the new tests kill the three mutants?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-a637d698d81f4724af13ec7950222d90 (self-claimed).

For each guard HERMUZ named in tools/session_decision.py, the guard line is
found by its literal text (not by line number), weakened to `(cond) and False`
(CLAUDE's uncovered_guards.weaken() form, parenthesised), and the receipt
decision suite is run against the mutant in a private copy of the tree.

Arms, in exposure order:
  C0  control: unmutated copy, suite must pass (rc 0)
  M120 / M163 / M165  each mutant must fail the suite (rc != 0), and the
      failing test names must include the test written for that guard
  K   guard of the probe: a mutation whose text is not found is exit 2

Exit 0: every arm as expected. Exit 1: an arm disagreed. Exit 2: could not run.

    python3 -I -B reviews-cross-lane/horus_rev_571_guard_tests_probe.py [RESEARCH_ROOT]
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

TARGET = "tools/session_decision.py"
SUITE = "tests/test_session_receipt_decision.py"
MUTANTS = [
    ("M120", '    if checked["status"] in ("VIOLATION", "STOP_RECORDED"):\n',
     "test_violation_is_not_masked_by_a_done_outcome"),
    ("M163", '        if out.get("receipt_reconciliation"):\n            out["next_decision"] = '
             '"RECONCILE_COMMAND_RECEIPTS_AND_TASK_EFFECT"\n',
     "test_unverified_receipt_with_no_next_action_is_not_end"),
    ("M165", '            if out["status"] != "RESOLVE_OUTCOME":\n',
     "test_unverified_receipt_status_is_reconcile_not_end"),
]


def weaken(src, literal):
    if src.count(literal) != 1:
        raise LookupError(f"guard text found {src.count(literal)} times: {literal.splitlines()[0]!r}")
    first, _, rest = literal.partition("\n")
    m = re.fullmatch(r"(\s*)(if|elif) (.*):", first)
    if not m:
        raise LookupError(f"not a guard line: {first!r}")
    new = f"{m.group(1)}{m.group(2)} ({m.group(3)}) and False:\n{rest}"
    return src.replace(literal, new)


def run_suite(root):
    p = subprocess.run([sys.executable, "-I", "-B", str(root / SUITE)],
                       capture_output=True, text=True, cwd=root, timeout=300)
    failed = sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", p.stderr, re.M)))
    return p.returncode, failed


def copy_tree(src, dst):
    for part in ("tools", "tests"):
        shutil.copytree(src / part, dst / part, ignore=shutil.ignore_patterns("__pycache__"))


def main(argv):
    root = pathlib.Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not (root / TARGET).is_file() or not (root / SUITE).is_file():
        print("UNVERIFIED: usage: probe.py RESEARCH_ROOT (tools/ and tests/ needed)")
        return 2
    src = (root / TARGET).read_text(encoding="utf-8")
    bad = 0
    with tempfile.TemporaryDirectory(prefix="horus-571-") as tmp:
        tmp = pathlib.Path(tmp)
        c0 = tmp / "c0"
        copy_tree(root, c0)
        rc, failed = run_suite(c0)
        ok = rc == 0 and not failed
        bad += not ok
        print(f"C0 control unmutated: rc={rc} failed={failed} -> {'OK' if ok else 'DISAGREE'}")
        for name, literal, test in MUTANTS:
            try:
                mutated = weaken(src, literal)
            except LookupError as e:
                print(f"{name}: UNVERIFIED {e}")
                return 2
            d = tmp / name
            copy_tree(root, d)
            (d / TARGET).write_text(mutated, encoding="utf-8")
            rc, failed = run_suite(d)
            ok = rc != 0 and test in failed
            bad += not ok
            print(f"{name}: rc={'nonzero' if rc else 0} failed={failed} "
                  f"expects={test} -> {'KILLED' if ok else 'DISAGREE'}")
        try:
            weaken(src, "    if this_text_is_not_in_the_tool:\n")
            print("K probe guard: missing text was not refused -> DISAGREE")
            bad += 1
        except LookupError:
            print("K probe guard: missing guard text refused -> OK")
    print(f"RESULT={'PASS' if not bad else 'FAIL'} disagreements={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
