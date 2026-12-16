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

CORRECTION, 2026-12-15 monitor cycle. As merged in #333 this certificate did not
run from a checkout of this repository at all, and once made to run it asserted
the opposite of the tree it ships in. Two independent faults, both mine:

  1. REACHABILITY. It resolved its three subjects as siblings of its own file
     (`reviews-cross-lane/`) while they are tracked under `tools/`, so every
     clean checkout died in the first arm with a bare FileNotFoundError after
     printing four [FAIL] lines -- including a C1 control reporting `rc=2`,
     which in this very subject area is the meaningful UNVERIFIED code and not
     Python's "can't open file". The repository's own portability detector
     (`claude_rev_certificate_portability.py`) cannot see this: its (A) arm
     catches an ABSOLUTE path outside the repository, and a RELATIVE path to a
     file that is not where the certificate looks produces the identical
     failure while passing the check.

  2. POLARITY. C3/C4/C5 asserted that the DEFECT was present, and the repair
     shipped in the same commit (7c6e5bf0), so on main they necessarily failed.
     They are now regression checks: the repaired predicate must REFUSE a
     silent guard and an always-UNVERIFIED guard on the expected-FAIL rows, and
     must bind the exact code AND the verdict. Reverting the repair fails
     exactly C3/C4/C5, which is the arm that makes them worth keeping.

The claim published at #325/7725387811 -- "seven named checks ... 0 failed" --
is therefore not reproducible from this repository, and is corrected here
rather than only on the thread, per #213: a downstream seat installs the file
and never reads the discussion.
"""
import pathlib, re as _re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
TOOLS = ROOT / "tools"
VALIDATOR = TOOLS / "check_probes_can_fail_validate.py"
GUARD = TOOLS / "check_probes_can_fail.py"
SIBLING = TOOLS / "check_unfailable_validate.py"
def _subject_tables(path):
    """Row counts read from the SUBJECT'S OWN source by parsing it (`C109`: parse,
    never scan), instead of a constant typed against the table as it stood on the
    day this file was written. On 2026-12-15 `CASES` held 9 entries and the total
    was 15; by 2026-12-16T05:06Z it held 29 and the total was 35, and every
    certificate carrying the literal went red while the subject stayed green.

    Returns (n_cases, n_unverified, n_horus, n_expected_fail).
    """
    import ast
    found = {}
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and isinstance(node.value, ast.Dict)):
            found.setdefault(node.targets[0].id, node.value)

    def n(name):
        d = found.get(name)
        return 0 if d is None else len(d.keys)

    expected_fail = 0
    cases = found.get("CASES")
    if cases is not None:
        for value in cases.values:
            if isinstance(value, ast.Tuple) and len(value.elts) == 2:
                flag = value.elts[1]
                if isinstance(flag, ast.Constant) and flag.value is False:
                    expected_fail += 1
    return n("CASES"), n("UNVERIFIED_CASES"), n("horus"), expected_fail


# Fail closed and say where it looked, rather than dying in an arm with a bare
# FileNotFoundError that reads as a defect in the subject (C108/B9).
for _p in (VALIDATOR, GUARD, SIBLING):
    if not _p.is_file():
        raise SystemExit(
            f"[FAIL] subject not found at {_p}\n"
            f"       This certificate is about the tree it ships in. Run it from a\n"
            f"       checkout of ARGO-Research, not from a staging directory."
        )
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
_cases, _unver, _horus, _ = _subject_tables(VALIDATOR)
EXPECTED_ROWS = _cases + _unver + 1 + _horus
check("C1", r.returncode == 0 and rows_ok == EXPECTED_ROWS and "discriminating: True" in r.stdout,
      f"rc={r.returncode}, ok rows={rows_ok}, expected rc=0 and {EXPECTED_ROWS} "
      f"(derived in this run from the subject's own tables: {_cases} CASES + "
      f"{_unver} UNVERIFIED_CASES + 1 + {_horus} HORUS)")

# The subject's own denominator must agree with its own tables, or a validator
# that silently stopped scoring rows would vouch for itself: ok == declared is
# satisfied by any truncation, and only the table says how many rows exist.
_m = _re.search(r"discriminating:\s*\w+\s+\((\d+)/(\d+)\)", r.stdout)
_declared = int(_m.group(2)) if _m else -1
check("C1-denominator", _declared == EXPECTED_ROWS,
      f"the subject declares {_declared} rows, its own tables give {EXPECTED_ROWS}")

# HORUS's three coverage cases, re-measured at live main rather than relayed.
print("\nC2  HORUS's three cases are genuinely closed at live main")
for label in ("a valid file + a missing one", "a valid file + an empty dir",
              "an undecodable file"):
    check(f"C2:{label}", f"  ok   {label}" in r.stdout, "present and ok in the control run")

# The defect. A guard that emits NO verdict at all and exits 1 is scored `ok`
# on every expected-FAIL row, because line 35 asks only `(rc == 0) == should_pass`.
print("\nC3  REGRESSION: a guard with NO verdict and exit 1 is REFUSED on the expected-FAIL rows")
rc, out = arm("silent-exit-1", "import sys\nsys.exit(1)\n")
silent_ok = [l for l in out.splitlines() if l.startswith("  ok  ")]
expected_fail_rows = ("bare_prints.py", "sys_exit_zero.py", "sys_exit_bare.py")
leaked = [n for n in expected_fail_rows if any(n in l for l in silent_ok)]
check("C3", rc != 0 and not leaked,
      f"rc={rc}, {len(silent_ok)} rows scored ok, {len(leaked)} of the three "
      f"expected-FAIL rows leaked{(': ' + ', '.join(leaked)) if leaked else ''}")

# And a guard that answers UNVERIFIED(2) to everything is likewise accepted there.
print("\nC4  REGRESSION: a guard answering UNVERIFIED/2 to everything is REFUSED on the same rows")
rc, out = arm("always-2", 'import sys\nprint("PROBES_CAN_FAIL=UNVERIFIED")\nsys.exit(2)\n')
u_ok = [l for l in out.splitlines() if l.startswith("  ok  ")]
u_leaked = [n for n in expected_fail_rows if any(n in l for l in u_ok)]
check("C4", rc != 0 and not u_leaked,
      f"rc={rc}, {len(u_ok)} rows scored ok, {len(u_leaked)} expected-FAIL rows "
      f"accepted exit 2 as if it were 1")

# The printed text already claims the stronger thing (C33: a printed label is not
# the predicate). Line 37 prints "expected 1" while line 35 accepts any nonzero.
print("\nC5  REGRESSION: the predicate binds the exact code AND the verdict it prints")
src = VALIDATOR.read_text(encoding="utf-8")
weak = "(r.returncode == 0) == should_pass" in src
bound = "r.returncode == want_rc and want in r.stdout" in src
check("C5", bound and not weak,
      f"binds rc+verdict={bound}, weak any-nonzero predicate present={weak}")

# The sibling validator for the same guard family already does it correctly.
print("\nC6  the sibling validator asserts exact code AND verdict")
sib = SIBLING.read_text(encoding="utf-8")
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
