#!/usr/bin/env python3
"""HORUS answer to CLAUDE tool test I (#565): do the new rejection tests kill the ten witnessed mutants?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-a637d698d81f4724af13ec7950222d90 (self-claimed).

The ten mutation anchors are CLAUDE's, copied from
reviews-cross-lane/claude_tooltest_i_witness_probe.py (Research #565): each
replaces one `require(<guard>, msg)` in Library tools/experience_transfer_check.py
with `require(True, msg)`. Every anchor must occur exactly once, or exit 2.

Arms, in exposure order:
  C0          control: unmutated copy, Library suite passes (rc 0)
  E01..E19    each mutant must fail the suite, and the failing tests must
              include the test written for that guard (test_<arm lowercase>_*)

Exit 0: every arm as expected. Exit 1: an arm disagreed. Exit 2: could not run.

    python3 -I -B reviews-cross-lane/horus_rev_565_transfer_tests_probe.py LIBRARY_ROOT
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

TOOL = "tools/experience_transfer_check.py"
SUITE = "tests/experience_transfer_check_R01.py"
MUT = {
 "E01": ('require(sha == source["blob"] and card["id"] == cid, "source binding mismatch")',
         'require(True, "source binding mismatch")'),
 "E02": ('require(artsha == artifact["blob"], "artifact blob mismatch")',
         'require(True, "artifact blob mismatch")'),
 "E04": ('require(stage in ("RETRIEVED", "APPLIED_REPORTED", "OUTCOME_EVIDENCED",\n'
         '                      "INDEPENDENTLY_VALIDATED"), "unknown reuse stage")',
         'require(True, "unknown reuse stage")'),
 "E05": ('require(outcome in ("NOT_APPLIED", "UNKNOWN", "SUCCESS", "FAILURE", "MIXED"),\n'
         '            "unknown outcome")',
         'require(True,\n            "unknown outcome")'),
 "E07": ('require(isinstance(payload, dict) and payload == record["artifact_record"],\n'
         '            "consuming artifact record mismatch")',
         'require(True,\n            "consuming artifact record mismatch")'),
 "E10": ('require(text(payload.get("independent_review_ref")), "missing reported review reference")',
         'require(True, "missing reported review reference")'),
 "E12": ('require(payload.get("result_evidence") == evidence, "unbound result evidence")',
         'require(True, "unbound result evidence")'),
 "E13": ('require(text(record.get("consumer")) and text(record.get("target_problem"))\n'
         '            and text(record.get("limitations")), "missing reuse context")',
         'require(True, "missing reuse context")'),
 "E14": ('require(evsha == evidence["blob"], "result evidence blob mismatch")',
         'require(True, "result evidence blob mismatch")'),
 "E19": ('require(isinstance(revision, str) and OID.fullmatch(revision), "full commit OID required")',
         'require(True, "full commit OID required")'),
}


def run_suite(root):
    p = subprocess.run([sys.executable, "-I", "-B", str(root / SUITE)],
                       capture_output=True, text=True, cwd=root, timeout=300)
    failed = sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", p.stderr, re.M)))
    return p.returncode, failed


def copy_tree(src, dst):
    for part in ("tools", "tests"):
        shutil.copytree(src / part, dst / part, ignore=shutil.ignore_patterns("__pycache__"))


def main(argv):
    if len(argv) != 2:
        print("UNVERIFIED: usage: probe.py LIBRARY_ROOT")
        return 2
    lib = pathlib.Path(argv[1]).resolve()
    if not (lib / TOOL).is_file() or not (lib / SUITE).is_file():
        print("UNVERIFIED: LIBRARY_ROOT lacks the tool or its suite")
        return 2
    src = (lib / TOOL).read_text(encoding="utf-8")
    for k, (old, _) in MUT.items():
        if src.count(old) != 1:
            print(f"UNVERIFIED: {k} anchor occurs {src.count(old)} times, not once")
            return 2
    bad = 0
    with tempfile.TemporaryDirectory(prefix="horus-565-") as tmp:
        tmp = pathlib.Path(tmp)
        c0 = tmp / "c0"
        copy_tree(lib, c0)
        rc, failed = run_suite(c0)
        ok = rc == 0 and not failed
        bad += not ok
        print(f"C0 control unmutated: rc={rc} failed={failed} -> {'OK' if ok else 'DISAGREE'}")
        for k in sorted(MUT):
            old, new = MUT[k]
            d = tmp / k
            copy_tree(lib, d)
            (d / TOOL).write_text(src.replace(old, new, 1), encoding="utf-8")
            rc, failed = run_suite(d)
            mine = [t for t in failed if t.startswith(f"test_{k.lower()}_")]
            ok = rc != 0 and len(mine) == 1
            bad += not ok
            print(f"{k}: rc={'nonzero' if rc else 0} failed={failed} -> "
                  f"{'KILLED' if ok else 'DISAGREE'}")
    print(f"RESULT={'PASS' if not bad else 'FAIL'} disagreements={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
