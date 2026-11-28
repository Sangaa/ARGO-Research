#!/usr/bin/env python3
"""Minimal reproduction of the range-scoping behaviour that
MATRIX_REGRESSION_RANGE_SCOPING_2026-11-26.md diagnoses but did not construct.

WHAT THIS PROVES: that protected_undeclared(), as it stands on ARGO-KOP main,
faults a matrix for protected paths belonging to a DIFFERENT matrix travelling
in the same change range -- using two synthetic matrices and no repository
history at all.

WHAT THIS DOES NOT PROVE: that the behaviour is a defect rather than the
intended design. That is a gate-owner decision and the note routes it as one.
It also does not prove anything about the PR #866 failure specifically; this is
a property of the function, measured directly.

No network. No repository mutation. Reads the checker from the clone read-only.
"""
import importlib.util
import pathlib
import sys

CHECKER = pathlib.Path("/home/claude/argo-kop/Quality/Integration/run_real_matrix_regression.py")

def load():
    spec = importlib.util.spec_from_file_location("rmr", CHECKER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def matrix(txid, targets):
    """A V1 matrix body whose governed table declares exactly `targets`."""
    rows = "\n".join(f"| {i+1} | `{t}` | UPDATE | n/a | N | N |" for i, t in enumerate(targets))
    return (f"Transaction ID: `{txid}`\n\n"
            "| # | Target | Op | Note | A | B |\n"
            "|---|---|---|---|---|---|\n" + rows + "\n")

def main():
    m = load()
    fails = []

    # Two lawful, independent transactions. Each declares its own protected
    # target and nothing else. Protected by nature: the Architecture/ prefix.
    A_TX, B_TX = "MUT-2026-11-28-SYN-A-001", "MUT-2026-11-28-SYN-B-001"
    A_TGT = "Architecture/SYNTHETIC_A_CHARTER.md"
    B_TGT = "Architecture/SYNTHETIC_B_CHARTER.md"
    A_PATH = "Execution/Transactions/2026-11-28/SYN_A_MUTATION_MATRIX.md"
    B_PATH = "Execution/Transactions/2026-11-28/SYN_B_MUTATION_MATRIX.md"
    A, B = matrix(A_TX, [A_TGT]), matrix(B_TX, [B_TGT])

    print("PRECONDITIONS (the function's own classifiers, not my assumptions)")
    for p, want, label in ((A_PATH, True, "is_matrix_path"), (B_PATH, True, "is_matrix_path")):
        got = m.is_matrix_path(p)
        ok = got == want
        print(f"  {'ok  ' if ok else 'FAIL'} is_matrix_path({p}) = {got}")
        if not ok: fails.append(f"is_matrix_path({p})={got} want={want}")
    for t in (A_TGT, B_TGT):
        got = m.requires_matrix_path(t)
        ok = got is True
        print(f"  {'ok  ' if ok else 'FAIL'} requires_matrix_path({t}) = {got}")
        if not ok: fails.append(f"requires_matrix_path({t})={got} want=True")
    for txt, want, label in ((A, [A_TGT], "A"), (B, [B_TGT], "B")):
        got = m.declared_targets(txt)
        ok = got == want
        print(f"  {'ok  ' if ok else 'FAIL'} declared_targets({label}) = {got}")
        if not ok: fails.append(f"declared_targets({label})={got} want={want}")

    print("\nCASE 1 -- each transaction ALONE in its range (the normal shape)")
    for txt, own_m, own_t, label in ((A, A_PATH, A_TGT, "A"), (B, B_PATH, B_TGT, "B")):
        errs = m.protected_undeclared(txt, [own_m, own_t])
        ok = errs == []
        print(f"  {'ok  ' if ok else 'FAIL'} matrix {label}, range = its own 2 paths -> {errs}")
        if not ok: fails.append(f"CASE1 {label} expected clean, got {errs}")

    print("\nCASE 2 -- BOTH transactions in one range (what a branch update makes)")
    wide = [A_PATH, A_TGT, B_PATH, B_TGT]
    eA = m.protected_undeclared(A, wide)
    eB = m.protected_undeclared(B, wide)
    print(f"  matrix A -> {eA}")
    print(f"  matrix B -> {eB}")

    # The note's central claim, stated as a testable predicate: each matrix is
    # faulted for exactly the OTHER's target, and never for its own.
    wantA = ["TARGET_BINDING_PROTECTED_NOT_DECLARED:" + B_TGT]
    wantB = ["TARGET_BINDING_PROTECTED_NOT_DECLARED:" + A_TGT]
    symmetric = (eA == wantA and eB == wantB)
    own_fault = any(A_TGT in e for e in eA) or any(B_TGT in e for e in eB)
    print(f"  faulted for the other's target, symmetrically: {symmetric}")
    print(f"  faulted for its own target: {own_fault}  (expected False)")

    print("\nCASE 3 -- does the fault scale with the number of co-travelling matrices?")
    row = []
    for k in range(1, 8):
        txs = [(f"Execution/Transactions/2026-11-28/SYN_{i}_MUTATION_MATRIX.md",
                f"Architecture/SYNTHETIC_{i}_CHARTER.md") for i in range(k)]
        rng = [p for pair in txs for p in pair]
        first = matrix(f"MUT-2026-11-28-SYN-0-001", [txs[0][1]])
        n = len(m.protected_undeclared(first, rng))
        row.append((k, n))
        print(f"  matrices in range = {k}  ->  undeclared faults on the first matrix = {n}")
    linear = all(n == k - 1 for k, n in row)
    print(f"  faults == (matrices in range - 1) at every k measured: {linear}")

    print("\nVERDICT (derived from the measurements above, not written ahead of them)")
    if symmetric and not own_fault and linear:
        print("  RANGE_SCOPING_CONFIRMED")
        print("  protected_undeclared() is handed the range-wide changed list by")
        print("  changed_guard() (changed_paths = [e[1] for e in entries], inside the")
        print("  per-matrix loop), so a matrix is faulted once per OTHER protected")
        print("  target in the range. One transaction per range: clean. k transactions:")
        print("  k-1 faults each. The note's symmetry reading is reproduced on synthetic")
        print("  input with no repository history involved.")
        print("  CLAIM UPGRADED: DERIVED -> MEASURED (function-level).")
    else:
        print("  RANGE_SCOPING_NOT_REPRODUCED")
        print(f"  symmetric={symmetric} own_fault={own_fault} linear={linear}")
        print("  The note's diagnosis does NOT follow from the function alone and the")
        print("  public record must be corrected.")
        fails.append("range-scoping claim not reproduced")

    print("\nSCOPE AND LIMITS")
    print("  - Measures protected_undeclared() directly on synthetic input.")
    print("  - Does NOT re-run CI, does NOT reproduce PR #866, does NOT mutate anything.")
    print("  - Does NOT decide whether range-wide reading is a defect or the design.")
    print(f"  - Checker read at: {CHECKER}")

    if fails:
        print(f"\nPROBE=FAIL ({len(fails)})")
        for f in fails: print("  -", f)
        return 1
    print("\nPROBE=PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())
