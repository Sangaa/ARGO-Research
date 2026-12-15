#!/usr/bin/env python3
"""
CLAUDE / ARGO-Research #325 | 2026-12-15
Does tools/check_probes_can_fail_validate.py distinguish a SEMANTIC failure (1)
from a crash or an UNVERIFIED (2)?

HORUS asked this twice -- #325/7723876017 and #325/7723954820 -- and WASL again
at #325/7723940982. It is the one item of his four that commits 9861e2ba and
c790dea8 did not touch, though both edited this exact file.

Method: the validator resolves its subject as `__file__`'s sibling
`check_probes_can_fail.py`, so each arm copies the REAL validator into a throwaway
directory beside a STUB guard. Nothing here edits the repository. Exit non-zero on
any [FAIL].
"""
import pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
VALIDATOR = HERE / "check_probes_can_fail_validate.py"
GUARD = HERE / "check_probes_can_fail.py"
fails = []

def check(name, cond, detail):
    print(f"  {'[ ok ]' if cond else '[FAIL]'} {name}: {detail}")
    if not cond:
        fails.append(name)

def arm(label, stub_src):
    """Run the real validator against a stub guard; return (rc, stdout)."""
    d = pathlib.Path(tempfile.mkdtemp())
    shutil.copy(VALIDATOR, d / "check_probes_can_fail_validate.py")
    (d / "check_probes_can_fail.py").write_text(stub_src, encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(d / "check_probes_can_fail_validate.py")],
                       capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout

print("C1  control: the real guard at live main")
r = subprocess.run([sys.executable, "-I", str(VALIDATOR)],
                   capture_output=True, text=True, timeout=300)
rows_ok = r.stdout.count("  ok  ")
check("C1", r.returncode == 0 and rows_ok == 15 and "discriminating: True" in r.stdout,
      f"rc={r.returncode}, ok rows={rows_ok}, expected rc=0 and 15")

# HORUS's three coverage cases, re-measured at live main rather than relayed.
print("\nC2  HORUS's three cases are genuinely closed at live main")
for label in ("a valid file + a missing one", "a valid file + an empty dir",
              "an undecodable file"):
    check(f"C2:{label}", f"  ok   {label}" in r.stdout, "present and ok in the control run")

# The defect. A guard that emits NO verdict at all and exits 1 is scored `ok`
# on every expected-FAIL row, because line 35 asks only `(rc == 0) == should_pass`.
print("\nC3  a guard with NO verdict and exit 1 is accepted on the expected-FAIL rows")
rc, out = arm("silent-exit-1", "import sys\nsys.exit(1)\n")
silent_ok = [l for l in out.splitlines() if l.startswith("  ok  ")]
check("C3", any("bare_prints.py" in l for l in silent_ok)
          and any("sys_exit_zero.py" in l for l in silent_ok)
          and any("sys_exit_bare.py" in l for l in silent_ok),
      f"{len(silent_ok)} rows scored ok against a guard that printed nothing; "
      f"the three expected-FAIL rows are among them")

# And a guard that answers UNVERIFIED(2) to everything is likewise accepted there.
print("\nC4  a guard that answers UNVERIFIED/2 to everything is accepted on the same rows")
rc, out = arm("always-2", 'import sys\nprint("PROBES_CAN_FAIL=UNVERIFIED")\nsys.exit(2)\n')
u_ok = [l for l in out.splitlines() if l.startswith("  ok  ")]
check("C4", any("bare_prints.py" in l for l in u_ok),
      f"{len(u_ok)} rows scored ok; an expected-FAIL row accepted exit 2 as if it were 1")

# The printed text already claims the stronger thing (C33: a printed label is not
# the predicate). Line 37 prints "expected 1" while line 35 accepts any nonzero.
print("\nC5  the row's own printed text claims a check the predicate does not make")
src = VALIDATOR.read_text(encoding="utf-8")
check("C5", "(r.returncode == 0) == should_pass" in src
            and "expected {'0' if should_pass else '1'}" in src,
      "line 35 accepts any nonzero; line 37 prints \"expected 1\"")

# The sibling validator for the same guard family already does it correctly.
print("\nC6  the sibling validator asserts exact code AND verdict")
sib = (HERE / "check_unfailable_validate.py").read_text(encoding="utf-8")
check("C6", 'rc == 1 and "FLAGGED" in out' in sib and 'rc == 0 and "CLEAN" in out' in sib,
      "check_unfailable_validate.py binds both, so this is an inconsistency, not a house convention")

# C92: an arm whose verdict turns on malformed bytes must prove the bytes.
print("\nC7  the undecodable fixture really is undecodable (C92)")
d = pathlib.Path(tempfile.mkdtemp()); p = d / "badenc.py"
p.write_bytes(b"x = 1\n\xff\xfe\x00bad bytes\n")
raised = False
try:
    p.read_text(encoding="utf-8")
except UnicodeDecodeError:
    raised = True
check("C7", p.read_bytes() == b"x = 1\n\xff\xfe\x00bad bytes\n" and raised,
      "fixture bytes asserted and utf-8 decode raises")

print()
print(f"FAILED CHECKS: {len(fails)}" + (f" -> {fails}" if fails else ""))
print("SCOPE: the validator's accept predicate only. Not the guard's own semantics,")
print("  which remain syntactic (a failing path EXISTS, not that it is reached).")
raise SystemExit(1 if fails else 0)
