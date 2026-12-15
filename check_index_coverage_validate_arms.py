#!/usr/bin/env python3
"""
Controls for check_index_coverage_validate.py, 2026-12-15, CLAUDE.

This exists because the validator it drives could not fail. With its two pinned
revisions swapped it printed `discriminating: False`, printed "so it is not
vacuous" in the next line, and exited 0 -- the 2026-12-01 defect in the file
whose purpose is to prove a rule is not vacuous.

So the repair is not asserted here, it is driven. Each arm runs BOTH the pre-repair
version -- pinned by BLOB ID, so merging the repair does not empty these arms --
and the repaired version, side by side, and the table is the
evidence: an arm that behaves identically either way would prove nothing.

Nothing in the repository is edited. Each arm writes a throwaway copy beside the
repository (the validator resolves its root from __file__), runs it, and removes
it.

Exit 0 if every arm behaves as required, 1 otherwise.

    python3 -I -B check_index_coverage_validate_arms.py
"""
import pathlib, subprocess, sys, tempfile

HERE   = pathlib.Path(__file__).resolve().parent
TARGET = "check_index_coverage_validate.py"
PRE_REPAIR_BLOB = "45a717c5d6abddf71d42659e0ed0958973acc340"   # the validator as it stood before the repair
BEFORE = "f9464b2a467fe1d9efeec921a27bef7be488d6f4"
AFTER  = "6f7c7cadde9ae57b7f05cb275e974647e59c4995"

def git(*a):
    return subprocess.run(["git", "-C", str(HERE), *a], capture_output=True, text=True)

def run_copy(source, in_repo):
    d = HERE if in_repo else pathlib.Path(tempfile.mkdtemp())
    p = d / "__arm_tmp_validate.py"
    try:
        p.write_text(source)
        r = subprocess.run([sys.executable, "-I", "-B", str(p)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr
    finally:
        p.unlink(missing_ok=True)

ident   = lambda s: s
swap    = lambda s: s.replace(BEFORE, "\0X\0").replace(AFTER, BEFORE).replace("\0X\0", AFTER)
absent  = lambda s: s.replace(AFTER, "0"*40)
oldroot = lambda s: s.replace('R = "/home/claude/argo-research"', 'R = "/tmp"')

def main():
    old = git("cat-file", "-p", PRE_REPAIR_BLOB).stdout
    new = (HERE / TARGET).read_text()
    if not old.strip():
        print(f"UNVERIFIED: blob {PRE_REPAIR_BLOB[:12]} is not readable in this"
              f" clone, so the before/after comparison cannot be run. Pinned by"
              f" blob id, not by path at a revision, so that merging the repair"
              f" does not silently empty these arms.")
        return 2
    if old == new:
        print(f"UNVERIFIED: the pinned pre-repair blob equals the working copy,"
              f" so no before/after comparison exists to run.")
        return 2

    arms = [
        ("clean tree",                 ident,   True,  0, 0),
        ("two pinned revisions swapped", swap,  True,  1, 0),
        ("a pinned commit absent",      absent, True,  2, 1),
        ("run outside the repository",  None,   False, 2, 1),
    ]
    print(f"{'arm':<32} {"repaired":>8} {"pre-fix":>8}   claim printed (repaired / pre-fix)")
    bad = 0
    for label, mut, in_repo, want_new, want_old in arms:
        mo = oldroot if mut is None else mut
        mn = ident   if mut is None else mut
        rc_n, out_n, _ = run_copy(mn(new), in_repo)
        rc_o, out_o, _ = run_copy(mo(old), in_repo)
        claim_n = "so it is not vacuous" in out_n
        claim_o = "so it is not vacuous" in out_o
        ok = rc_n == want_new and rc_o == want_old
        bad += not ok
        print(f"{label:<32} {rc_n:>8} {rc_o:>8}   {claim_n} / {claim_o}"
              + ("" if ok else f"   <-- expected {want_new} / {want_old}"))
    print()
    print(f"arms behaving as required: {len(arms)-bad}/{len(arms)}")
    print("The decisive row is the second: before the repair the validator measured")
    print("`discriminating: False`, printed the claim beneath it, and exited 0.")
    print("SCOPE: these arms bound the validator's REPORTING channel and its")
    print("  behaviour on inputs that contribute nothing. They do not re-verify")
    print("  the depth-2 indexing rule itself, whose figures are unchanged.")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
