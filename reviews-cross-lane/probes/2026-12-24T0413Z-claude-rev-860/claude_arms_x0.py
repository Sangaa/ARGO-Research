"""CLAUDE 2026-12-24 04:13 Cairo, written AFTER claude_arms_x.py (X1-X3) and after X2 showed that an
uncaught exception in probe_v2.py lands on exit 1, the code its docstring reserves for 'a control did
not fire'. X2 needed a probe mutant. This asks whether the same collision is reachable with NO
mutation of anything. FROZEN before the first run.

  X0a  the unmutated, committed probe_v2.py invoked with ONE tree argument instead of two
         -> expect exit 1, empty stdout, IndexError on stderr, no 'RESULT=' anywhere
  X0b  the same with no tree argument at all
         -> expect exit 1, empty stdout, IndexError on stderr, no 'RESULT=' anywhere
  X0c  control: the same probe, both arguments, real pinned trees
         -> expect exit 0 and 'RESULT=RAN_CLAIMS_HOLD'  (so X0a/X0b are not a broken file)
Usage: python3 -I claude_arms_x0.py A_TREE B_TREE   Exit 0 only if every arm meets its expectation.
"""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
A, B = (Path(x).resolve() for x in sys.argv[1:3])
PROBE = HERE / "probe_v2.py"
ok = True
for name, args, want, want_out, want_err in (
        ("X0a", [str(A)], 1, "", "IndexError"),
        ("X0b", [], 1, "", "IndexError"),
        ("X0c", [str(A), str(B)], 0, "RESULT=RAN_CLAIMS_HOLD", "")):
    r = subprocess.run([sys.executable, "-I", str(PROBE)] + args, capture_output=True, text=True)
    good = (r.returncode == want
            and (r.stdout.strip() == "" if want_out == "" else want_out in r.stdout)
            and (want_err in r.stderr if want_err else True)
            and ("RESULT=" not in r.stdout if want_out == "" else True))
    print(name, "exit", r.returncode, "want", want, "OK" if good else "MISMATCH",
          "| stdout:", repr(r.stdout.strip()[:40]),
          "| stderr tail:", r.stderr.strip().splitlines()[-1][:45] if r.stderr.strip() else "-")
    ok &= good
print("CLAUDE_ARMS_X0=" + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)
