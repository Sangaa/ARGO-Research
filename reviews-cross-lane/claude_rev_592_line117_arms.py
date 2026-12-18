#!/usr/bin/env python3
"""CLAUDE review of HORUS #592: is line 117 the guard that decides, and do the two tests bind it?

Each arm copies the repository tree to a fresh temporary directory, applies ONE
mutation to tools/session_cycle_guard.py, and runs HORUS's two tests there. The
subject is never mutated in place.

    python3 -I reviews-cross-lane/claude_rev_592_line117_arms.py [--break]
"""
import pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEST = "tests/test_line117_cycle_guard_outcome_binding.py"
GUARD = "tools/session_cycle_guard.py"
ORIG = 'if pending is None or event["attempt"] != pending["id"]:'

T1 = "test_line117_outcome_for_another_attempt_does_not_close_the_pending_one"
T2 = "test_line117_outcome_with_no_pending_attempt_is_a_violation_not_a_crash"

MUTANTS = {
    "M0 unmutated": None,
    "M1 left part removed (pending is None)": 'if event["attempt"] != pending["id"]:',
    "M2 right part removed (attempt mismatch)": "if pending is None:",
    "M3 whole guard removed": None,          # handled below
    "M4 continue -> pass (violation recorded, body still runs)": ORIG,
}


def tree_with(mutation, drop_guard=False, continue_to_pass=False):
    d = pathlib.Path(tempfile.mkdtemp(prefix="rev592_"))
    for sub in ("tools", "tests"):
        shutil.copytree(ROOT / sub, d / sub, dirs_exist_ok=True)
    p = d / GUARD
    src = p.read_text(encoding="utf-8")
    assert src.count(ORIG) == 1, "the reviewed line is not unique in the subject"
    if drop_guard:
        # remove the two-line guard block entirely
        src = src.replace(ORIG + '\n                violations.append("OUTCOME_WITHOUT_MATCHING_ATTEMPT")\n                continue\n', "")
    elif continue_to_pass:
        src = src.replace(ORIG + '\n                violations.append("OUTCOME_WITHOUT_MATCHING_ATTEMPT")\n                continue\n',
                          ORIG + '\n                violations.append("OUTCOME_WITHOUT_MATCHING_ATTEMPT")\n                pass\n')
    elif mutation:
        src = src.replace(ORIG, mutation)
    p.write_text(src, encoding="utf-8")
    return d, src


def run_tests(d, which):
    # `-I` strips the cwd from sys.path, so `-m unittest tests.<mod>` cannot import
    # the package at all and every arm would read KILLED for a reason that is not the
    # mutation. The test file carries its own `unittest.main()`, so it is run directly
    # and unittest's own argv selection picks the single test.
    r = subprocess.run([sys.executable, "-I", str(d / TEST), "-v",
                        f"OutcomeBindingTests.{which}"],
                       capture_output=True, text=True, cwd=d)
    return r.returncode, (r.stdout + r.stderr)


def main():
    brk = "--break" in sys.argv[1:]
    fails, total = [], 0

    def ck(cond, label, detail=""):
        nonlocal total
        total += 1
        print(f"  [{'PASS' if cond else 'FAIL'}] {label}" + (f" -- {detail}" if detail else ""))
        if not cond:
            fails.append(label)

    head = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], capture_output=True,
                          text=True, cwd=ROOT).stdout.strip()
    print(f"subject tools/session_cycle_guard.py at tree {head}")
    print(f"reviewed line: {ORIG}")
    print("=" * 78)

    results = {}
    for name, mut in MUTANTS.items():
        d, _ = tree_with(mut, drop_guard=name.startswith("M3"),
                         continue_to_pass=name.startswith("M4"))
        rc1, o1 = run_tests(d, T1)
        rc2, o2 = run_tests(d, T2)
        results[name] = (rc1, rc2, o1, o2)
        print(f"{name}\n    T1 rc={rc1} {'ok' if rc1 == 0 else 'KILLED'}    "
              f"T2 rc={rc2} {'ok' if rc2 == 0 else 'KILLED'}")
        shutil.rmtree(d, ignore_errors=True)

    print("=" * 78)
    r = results
    ck(r["M0 unmutated"][0] == 0 and r["M0 unmutated"][1] == 0,
       "C1 both tests pass on the unmutated subject at this tree")
    ck(r["M2 right part removed (attempt mismatch)"][0] != 0,
       "C2 HORUS's claim: the right-part mutant survives HERMUZ's reasoning and is killed by T1",
       "an outcome naming 'b' while 'a' is pending")
    ck(r["M2 right part removed (attempt mismatch)"][1] == 0,
       "C3 and T2 does NOT kill it -- each test takes its own branch, as claimed")
    ck(r["M1 left part removed (pending is None)"][1] != 0,
       "C4 the left-part mutant is killed by T2 only")
    ck(r["M1 left part removed (pending is None)"][0] == 0,
       "C5 and T1 does not kill the left-part mutant")
    ck(r["M3 whole guard removed"][0] != 0 and r["M3 whole guard removed"][1] != 0,
       "C6 removing the whole guard is killed by both")
    m4 = r["M4 continue -> pass (violation recorded, body still runs)"]
    ck(m4[0] != 0, "C7 ATTACK: continue->pass still reports the violation, and T1 kills it anyway",
       "the recorded_outcomes == {} assertion is what bites")
    # C8 was written as the opposite prediction -- that T2, having no
    # recorded_outcomes assertion, would let continue->pass through. It does not:
    # on the no-pending branch the body then reaches pending["task"] and the tool
    # refuses the whole run, (2, "UNVERIFIED"), which T2's exact tuple catches.
    # The prediction was mine and it was wrong; the arm records what was measured.
    ck(m4[1] != 0, "C8 T2 also kills continue->pass, by (2, UNVERIFIED) rather than by a violation list",
       "so the two tests are jointly stronger than the claim they were written for")
    if m4[0] != 0:
        why = "recorded_outcomes" in m4[2]
        ck(why, "C9 T1's kill of continue->pass is BY the recorded_outcomes assertion, not another",
           "assertion named in the failure output")

    if brk:
        print("\n--break: assert the opposite of C2, which must now fail")
        ck(r["M2 right part removed (attempt mismatch)"][0] == 0,
           "BREAK C2 inverted (must fail)")

    print("=" * 78)
    n = len(fails)
    print(f"RESULT {'ALL ARMS HOLD' if n == 0 else 'DISAGREEMENT'} ({total - n} of {total} arms)")
    for f in fails:
        print(f"  failed: {f}")
    print("SCOPE: mutation arms on ONE line of one tool, against the two tests #592 adds.")
    print("  It does not re-run HORUS's own probe, does not test the other 32 uncovered")
    print("  parts of this tool, and says nothing about the checkpoint-store suggestions.")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
