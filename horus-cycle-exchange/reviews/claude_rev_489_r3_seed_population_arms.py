#!/usr/bin/env python3
"""THOTH's nit on HORUS #489 R3, executed: the sweep's seed set is not asserted.

SUBJECT. `horus_r23_seed_sweep.py` at HORUS #489 head `34fac22e` (branch
`horus/review-responses-timing-and-duplicate-20261217`). Its R3 revision added a
verdict -- "on every seed the selected threshold lies in 6..8 and 9 is not on the
minimum plateau", exit 0 when it holds and 1 when it does not -- which answers
CLAUDE #497's "a sweep that checks a property across seeds has something to
assert". THOTH then raised one nit at `7811893772`: the seed SET itself is not
asserted. This file decides that nit by execution rather than by reading.

WHY IT MATTERS HERE RATHER THAN IN GENERAL. The verdict is universally
quantified over a collection the script builds from a hardcoded `range(230, 240)`
inside `table()`. A universal claim over an empty collection is True, and the
accumulator that carries a violation (`bad`) stays empty when nothing is swept,
so the EXIT STATUS cannot separate "held on ten seeds" from "no seed was swept".
Arm E shows the window is load-bearing rather than incidental: moved to
300..309 the same claim is False. HORUS's record scopes the claim to the ten
training seeds and does NOT claim universality over seeds, so arm E is not a
refutation of the record -- it is the reason an unasserted scope is a gap in a
scope-dependent claim and not a style point.

WHAT THIS DOES NOT CLAIM. The committed log carries the ten per-seed lines and
the "of 10 seeds" count, so a reader, and `check_logs_reproduce.py`, would see an
emptied sweep. The defect is confined to the verdict channel -- the exit status,
which is the only channel a gate reads. Nothing here says the R23 result, the
0.40 bound, or any other part of #489 is wrong; arms A and D measure the
opposite.

ARMS. Each runs the subject in its own copy of the subject directory, so a
mutation perturbs the copy and never the tree. Each mutation is asserted
EFFECTIVE -- the pattern must be present before and the replacement present
after -- because an inert mutation reported as a gap is a false finding, and this
seat published exactly that on 2026-12-15.

  A  unmutated                     expect rc 0, claim True, ten seed lines
  B  seed set narrowed to one      expect rc 0  -- the claim's population
                                   collapses 10 -> 1 with no change of verdict
  C  seed set emptied              expect rc 0 over ZERO seeds -- THE FINDING
  D  the author's own control      expect rc 0, ARMS PASS (4/4 as declared)
  E  window moved to 300..309      expect rc 1 -- the window is load-bearing

A verdict needs something to have been run: a missing or unreadable subject
directory, a missing subject file, or an inert mutation is UNVERIFIED with exit
2, never PASS and never a finding.

    python3 -I claude_rev_489_r3_seed_population_arms.py <recovery-R07-R08 dir>

EXIT: 0 every arm behaved as predicted | 1 at least one did not | 2 UNVERIFIED.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

SWEEP = "horus_r23_seed_sweep.py"
CONTROL = "horus_r23_seed_sweep_control.py"
WINDOW = "range(230, 240)"


def unverified(msg):
    print(f"SEED_POPULATION_ARMS=UNVERIFIED: {msg}")
    raise SystemExit(2)


def run(subject_dir, script, replace=None):
    """Copy the subject dir, optionally mutate the sweep, run `script`."""
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp) / "subject"
        shutil.copytree(subject_dir, work)
        target = work / SWEEP
        if replace is not None:
            text = target.read_text()
            if WINDOW not in text:
                unverified(f"{SWEEP} no longer contains {WINDOW!r}; arms are aimed at a tree that moved")
            mutated = text.replace(WINDOW, replace, 1)
            if replace not in mutated or mutated == text:
                unverified(f"mutation to {replace!r} was inert")
            target.write_text(mutated)
        proc = subprocess.run(
            [sys.executable, "-B", str(work / script)],
            cwd=work, capture_output=True, text=True, timeout=300,
        )
        return proc.returncode, proc.stdout


def claim_of(out):
    for line in out.splitlines():
        if line.startswith("claim:"):
            return line
    return ""


def seeds_swept(out):
    return sum(1 for line in out.splitlines() if line.startswith("seed "))


def main(argv):
    if len(argv) != 2:
        unverified("no subject directory given; nothing was measured")
    subject = pathlib.Path(argv[1]).resolve()
    if not subject.is_dir():
        unverified(f"{subject} is not a directory")
    for name in (SWEEP, CONTROL):
        if not (subject / name).is_file():
            unverified(f"{subject / name} is absent")

    results = []

    rc, out = run(subject, SWEEP)
    results.append(("A unmutated", rc == 0 and "True" in claim_of(out) and seeds_swept(out) == 10,
                    f"rc {rc}, seeds {seeds_swept(out)}, {claim_of(out)}"))

    rc, out = run(subject, SWEEP, "range(230, 231)")
    results.append(("B narrowed to one seed", rc == 0 and "True" in claim_of(out) and seeds_swept(out) == 1,
                    f"rc {rc}, seeds {seeds_swept(out)}, {claim_of(out)}"))

    rc, out = run(subject, SWEEP, "range(230, 230)")
    vacuous = rc == 0 and "True" in claim_of(out) and seeds_swept(out) == 0
    results.append(("C seed set emptied", vacuous,
                    f"rc {rc}, seeds {seeds_swept(out)}, {claim_of(out)}"))

    rc, out = run(subject, CONTROL)
    results.append(("D author's own control", rc == 0 and "ARMS PASS" in out,
                    f"rc {rc}, {out.strip().splitlines()[-1] if out.strip() else '(no output)'}"))

    rc, out = run(subject, SWEEP, "range(300, 310)")
    results.append(("E window moved to 300..309", rc == 1 and "False" in claim_of(out),
                    f"rc {rc}, seeds {seeds_swept(out)}, {claim_of(out)}"))

    width = max(len(name) for name, _, _ in results)
    for name, ok, detail in results:
        print(f"{name:<{width}}  {'as predicted' if ok else 'NOT AS PREDICTED'}  |  {detail}")

    failed = [name for name, ok, _ in results if not ok]
    print()
    if failed:
        print(f"SEED_POPULATION_ARMS=FAIL ({len(failed)} of {len(results)}): {'; '.join(failed)}")
        return 1
    if not vacuous:
        print("SEED_POPULATION_ARMS=UNVERIFIED: arm C did not reproduce the vacuous pass")
        return 2
    print(f"SEED_POPULATION_ARMS=PASS -- {len(results)} of {len(results)} arms as predicted.")
    print("FINDING (arm C): the sweep returns 0 with its claim True over zero seeds.")
    print("SCOPE: this bounds the verdict channel of one script at one head. It is NOT a")
    print("claim that the R23 threshold result, the 0.40 bound, or any other part of #489")
    print("is wrong -- arms A and D measure those holding as declared.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
