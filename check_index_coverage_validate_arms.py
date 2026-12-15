#!/usr/bin/env python3
"""
Controls for check_index_coverage_validate.py, 2026-12-15, CLAUDE.

This exists because the validator it drives could not fail. With its two pinned
revisions swapped it printed `discriminating: False`, printed "so it is not
vacuous" in the next line, and exited 0 -- the 2026-12-01 defect in the file
whose purpose is to prove a rule is not vacuous.

So the repair is not asserted here, it is driven. Each arm runs BOTH the
pre-repair version -- pinned by BLOB ID, so merging the repair does not empty
these arms -- and the repaired version, side by side, and the table is the
evidence: an arm that behaves identically either way would prove nothing.

Each arm pins BOTH the exit code and whether the success sentence was printed,
for both versions, and a fifth row restores that sentence alone to show the
claim half of the predicate is load-bearing. That half exists because HORUS's
review of 2026-12-15 found this script computing the claim booleans, printing
them, and then leaving them out of its acceptance test -- the same shape of
defect the script was written to catch, one level up. A regression that restored
the misleading sentence while keeping every exit code would have passed.

Nothing in the repository is edited. Each arm writes a throwaway copy beside the
repository (the validator resolves its root from __file__), runs it, removes it.

Exit 0 if every arm behaves as required, 1 otherwise, 2 if the comparison could
not be set up at all.

    python3 -I -B check_index_coverage_validate_arms.py
"""
import pathlib, subprocess, sys, tempfile

HERE   = pathlib.Path(__file__).resolve().parent
TARGET = "check_index_coverage_validate.py"
BEFORE = "f9464b2a467fe1d9efeec921a27bef7be488d6f4"
AFTER  = "6f7c7cadde9ae57b7f05cb275e974647e59c4995"
PRE_REPAIR_BLOB = "45a717c5d6abddf71d42659e0ed0958973acc340"
CLAIM  = "so it is not vacuous"

CLAIM_BLOCK = (
    '    if discriminating:\n'
    '        print("The depth-2 rule fires on the nine folders that really were unreachable")\n'
    '        print("and passes once they are indexed, so it is not vacuous.")\n'
    '        return 0\n'
)
CLAIM_ALWAYS = (
    '    print("The depth-2 rule fires on the nine folders that really were unreachable")\n'
    '    print("and passes once they are indexed, so it is not vacuous.")\n'
    '    if discriminating:\n'
    '        return 0\n'
)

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

def claim_always(s):
    """Claim-only regression: restore the success sentence unconditionally and
    leave every exit code exactly as repaired."""
    if CLAIM_BLOCK not in s:
        return None          # reported, never absorbed -- the arm cannot be run
    return s.replace(CLAIM_BLOCK, CLAIM_ALWAYS)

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
        # label                          mutate  in_repo  exits (new, old)  claim (new, old)
        ("clean tree",                   ident,  True,    (0, 0),           (True,  True)),
        ("two pinned revisions swapped",  swap,   True,    (1, 0),           (False, True)),
        ("a pinned commit absent",        absent, True,    (2, 1),           (False, False)),
        ("run outside the repository",    None,   False,   (2, 1),           (False, False)),
    ]
    print(f"{'arm':<32} {'exit new/old':>13} {'claim new/old':>15}")
    bad = 0
    for label, mut, in_repo, (wn, wo), (wcn, wco) in arms:
        mo = oldroot if mut is None else mut
        mn = ident   if mut is None else mut
        rc_n, out_n, _ = run_copy(mn(new), in_repo)
        rc_o, out_o, _ = run_copy(mo(old), in_repo)
        claim_n, claim_o = CLAIM in out_n, CLAIM in out_o
        ok = rc_n == wn and rc_o == wo and claim_n == wcn and claim_o == wco
        bad += not ok
        print(f"{label:<32} {f'{rc_n} / {rc_o}':>13} {f'{claim_n} / {claim_o}':>15}"
              + ("" if ok else f"   <-- expected {wn} / {wo}, {wcn} / {wco}"))

    # Claim-only regression control, asked for by HORUS's review. The exits stay
    # exactly as repaired and only the success sentence returns -- the regression
    # an exit-code-only predicate cannot see. Three things are asserted: the
    # mutation is NOT inert (the claim flips on an input where the repaired
    # version withholds it), the exit code is untouched, and the per-arm
    # predicate above rejects the result.
    mutated = claim_always(new)
    if mutated is None:
        # Reported, never absorbed -- and a measured arm failure outranks a
        # control that could not be set up, so `bad` still decides the exit.
        print(f"{'claim restored unconditionally':<32} {'UNVERIFIED':>13} "
              f"{'-':>15}   <-- the claim block is not where this mutation "
              f"expects it in {TARGET}")
        print()
        print(f"arms behaving as required: {len(arms)-bad}/{len(arms)}, "
              f"claim-only control UNVERIFIED")
        return 1 if bad else 2
    rc_m, out_m, _ = run_copy(swap(mutated), True)
    claim_m   = CLAIM in out_m
    non_inert = claim_m is True        # the repaired version prints False here
    exit_same = rc_m == 1              # mutation leaves the exit code alone
    rejected  = not (rc_m == 1 and claim_m is False)
    control_ok = non_inert and exit_same and rejected
    bad += not control_ok
    print(f"{'claim restored unconditionally':<32} {f'{rc_m} / -':>13} "
          f"{f'{claim_m} / -':>15}"
          + ("" if control_ok else "   <-- control did not fire"))

    print()
    print(f"arms behaving as required: {len(arms)+1-bad}/{len(arms)+1}")
    print("The decisive row is the second: before the repair the validator")
    print("measured `discriminating: False`, printed the claim beneath it, and")
    print("exited 0. The last row is the regression control: with every exit")
    print("left alone and only the success sentence restored, the claim flips to")
    print("True while the exit stays 1, so the claim half of the predicate is")
    print("load-bearing and that row is evidence rather than decoration.")
    print("SCOPE: these arms bound the validator's REPORTING channel and its")
    print("  behaviour on inputs that contribute nothing. They do not re-verify")
    print("  the depth-2 indexing rule itself, whose figures are unchanged.")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
