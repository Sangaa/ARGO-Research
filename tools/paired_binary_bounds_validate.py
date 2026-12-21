#!/usr/bin/env python3
"""Show that the tests of tools/paired_binary_bounds.py can fail, in each direction.

HORUS R33, 2026-12-21. SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud),
scheduled round, SESSION_ID=HORUS-843760b4998d4c01a8699b3ccd284cc5 (self-claimed).

Each arm copies the tool and its test into a temporary tree, changes the tool
in one place, runs the test module, and compares the set of failing tests with
an expectation frozen below before the first run.

  * B0 runs the new tests against the tool as it was before the fix (blob
    52743b1b, read from git): the cost tests must fail and the guard tests pass.
  * Every mutation arm disables one part of the fixed tool. It counts as CAUGHT
    only if the exit code is non-zero AND the run completed the full number of
    tests AND exactly the expected tests failed. A crash at import is CRASH,
    never CAUGHT (Library card a-crashed-mutant-is-not-a-caught-mutation-20261218).
  * C1 is the control for that rule: an unrelated crash must read CRASH.

Exit 0: every arm as frozen. Exit 1: an arm deviated. Exit 2: setup error.
The printed log contains no timings, so a second run must be byte-identical.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = "tools/paired_binary_bounds.py"
TEST = "tests/test_paired_binary_bounds.py"
OLD_TOOL_BLOB = "52743b1b70bb1d682dc124500acfc1914a3df211"
TOTAL = 20

LARGE_API = "test_large_population_answers_in_closed_form"
LARGE_CLI = "test_large_population_cli_answers_and_counts_what_it_did_not_list"
CAP = "test_pair_list_cap_boundary"
SMALL = "test_small_cli_lists_every_pair"
EXHAUSTIVE = "test_exhaustive_small_populations_match_all_joint_tables"

# (arm, old text, new text, expected verdict, expected failing tests) -- frozen.
ARMS = [
    ("G1 whitespace label guard off",
     "if not isinstance(value, str) or not value.strip():",
     "if not isinstance(value, str):",
     "CAUGHT", {"test_rejects_whitespace_only_population_label"}),
    ("G2 whitespace item-id guard off",
     "if any(not isinstance(item_id, str) or not item_id.strip() for item_id in outcomes):",
     "if any(not isinstance(item_id, str) for item_id in outcomes):",
     "CAUGHT", {"test_rejects_whitespace_only_item_id"}),
    ("G3 mapping guard off",
     "if not isinstance(a_by_id, Mapping) or not isinstance(b_by_id, Mapping):",
     "if False:",
     "CAUGHT", {"test_cli_rejects_non_mapping_paired_input_with_exit_2"}),
    ("G4 null-sides guard off",
     "if not isinstance(a, dict) or not isinstance(b, dict):",
     "if False:",
     "CAUGHT", {"test_cli_rejects_null_marginal_sides_with_exit_2"}),
    ("G5 success-above-population guard off",
     "if a > n or b > n:",
     "if False:",
     "CAUGHT", {"test_rejects_success_count_above_population_with_its_own_message",
                "test_rejects_different_denominators_and_invalid_counts"}),
    ("E1 CLI always lists every pair",
     "if count <= PAIR_LIST_CAP else None",
     "if True else None",
     "CAUGHT", {LARGE_CLI, CAP}),
    ("E2 CLI never lists",
     "if count <= PAIR_LIST_CAP else None",
     "if False else None",
     "CAUGHT", {CAP, SMALL}),
    ("E3 cap off by one",
     "if count <= PAIR_LIST_CAP else None",
     "if count < PAIR_LIST_CAP else None",
     "CAUGHT", {CAP}),
    ("E4 unlisted count hidden",
     '"attainable_pairs_not_listed": 0 if listed is not None else count,',
     '"attainable_pairs_not_listed": 0,',
     "CAUGHT", {LARGE_CLI, CAP}),
    ("E5 marginal_bounds enumerates again",
     "    overlap_max = min(a, b)\n",
     "    overlap_max = min(a, b)\n"
     "    _all = tuple((a - t, b - t) for t in range(overlap_max, overlap_min - 1, -1))\n",
     "CAUGHT", {LARGE_API, LARGE_CLI}),
    ("E6 discordant closed form wrong",
     "discordant = (a + b - 2 * overlap_max, a + b - 2 * overlap_min)",
     "discordant = (a + b - overlap_max, a + b - 2 * overlap_min)",
     "CAUGHT", {EXHAUSTIVE, "test_equal_margins_allow_full_turnover_at_half",
                "test_unequal_margins_keep_gain_loss_coupled", LARGE_API, LARGE_CLI,
                "test_marginal_cli_labels_conditional_bounds"}),
    ("C1 control: unrelated crash at import",
     "from __future__ import annotations\n",
     "from __future__ import annotations\nraise RuntimeError('unrelated crash')\n",
     "CRASH", set()),
]

B0_EXPECTED = {LARGE_API, LARGE_CLI, CAP, SMALL}
FAILED_RE = re.compile(r"^(?:FAIL|ERROR): (test_\w+) ", re.M)
RAN_RE = re.compile(r"^Ran (\d+) tests? in ", re.M)


def run_suite(tree: Path) -> tuple[int, int | None, set[str]]:
    proc = subprocess.run([sys.executable, "-I", "-B", str(tree / TEST)], cwd=tree,
                          capture_output=True, text=True, timeout=600)
    ran = RAN_RE.search(proc.stderr)
    return proc.returncode, int(ran.group(1)) if ran else None, set(FAILED_RE.findall(proc.stderr))


def classify(rc: int, ran: int | None, failed: set[str]) -> str:
    if rc == 0 and ran == TOTAL and not failed:
        return "GREEN"
    if rc != 0 and ran == TOTAL and failed:
        return "CAUGHT"
    return "CRASH"


def make_tree(tool_text: str) -> Path:
    tree = Path(tempfile.mkdtemp(prefix="pbb_validate_"))
    (tree / "tools").mkdir()
    (tree / "tests").mkdir()
    (tree / TOOL).write_text(tool_text)
    shutil.copy(ROOT / TEST, tree / TEST)
    return tree


def arm(label: str, tool_text: str, verdict: str, expected: set[str]) -> bool:
    tree = make_tree(tool_text)
    try:
        rc, ran, failed = run_suite(tree)
    finally:
        shutil.rmtree(tree, ignore_errors=True)
    got = classify(rc, ran, failed)
    ok = got == verdict and failed == expected
    print(f"{'OK  ' if ok else 'DEVIATION'} {label}: rc={rc} ran={ran} verdict={got} "
          f"(frozen {verdict}) failed={sorted(failed)}")
    if not ok:
        print(f"     frozen failing set: {sorted(expected)}")
    return ok


def main() -> int:
    try:
        fixed = (ROOT / TOOL).read_text()
        old = subprocess.run(["git", "-C", str(ROOT), "cat-file", "blob", OLD_TOOL_BLOB],
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"SETUP ERROR: {exc}")
        return 2
    results = [arm("BASE fixed tool", fixed, "GREEN", set()),
               arm("B0 pre-fix tool (blob 52743b1b)", old, "CAUGHT", B0_EXPECTED)]
    for label, before, after, verdict, expected in ARMS:
        if fixed.count(before) != 1:
            print(f"SETUP ERROR: arm {label!r} anchor occurs {fixed.count(before)} times")
            return 2
        results.append(arm(label, fixed.replace(before, after), verdict, expected))
    deviations = results.count(False)
    print(f"RESULT={'AS_FROZEN' if not deviations else 'DEVIATED'} arms={len(results)} deviations={deviations}")
    return 0 if not deviations else 1


if __name__ == "__main__":
    raise SystemExit(main())
