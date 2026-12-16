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

Four safety arms at the bottom exist because HORUS's runtime review of
2026-12-15 drove the throwaway-file helper in isolation and found it writing to
a FIXED name and unlinking unconditionally: a pre-existing file at that path was
overwritten and deleted, a symlink there had its TARGET overwritten, and the
child still reported exit 0 either way. Those arms run the pre-repair helper
beside the repaired one on isolated directories, and a fourth checks the
exclusive-creation primitive the repair rests on.

Exit 0 if every arm behaves as required, 1 otherwise, 2 if the comparison could
not be set up at all.

    python3 -I -B check_index_coverage_validate_arms.py
"""
import hashlib, os, pathlib, subprocess, sys, tempfile, threading, uuid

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

# The pre-repair body of run_copy, pinned so the safety arms below compare
# against the real thing rather than against a description of it. HORUS drove
# this slice in isolation on 2026-12-15 and found that it overwrote and deleted
# whatever already sat at its fixed path, following a symlink to the target.
LEGACY_NAME = "__arm_tmp_validate.py"
LEGACY_RUN_COPY = '''def legacy_run_copy(source, in_repo):
    d = HERE if in_repo else pathlib.Path(tempfile.mkdtemp())
    p = d / "__arm_tmp_validate.py"
    try:
        p.write_text(source)
        r = subprocess.run([sys.executable, "-I", "-B", str(p)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr
    finally:
        p.unlink(missing_ok=True)
'''

class _DelayOnly:
    """A subprocess stand-in that delays and then delegates. It never fakes a
    child result or a filesystem answer, so an arm built on it measures real
    execution. Used only to interleave the pinned legacy helper, whose source
    must stay byte-exact."""
    def __init__(self, pause): self.pause = pause
    def run(self, argv, **kw):
        if self.pause is not None:
            self.pause(pathlib.Path(argv[-1]))
        return subprocess.run(argv, **kw)

def legacy_run_copy(where, pause=None):
    """Build the pre-repair function with HERE bound to `where`."""
    g = {"pathlib": pathlib, "subprocess": _DelayOnly(pause), "sys": sys,
         "tempfile": tempfile, "HERE": where}
    exec(LEGACY_RUN_COPY, g)
    return g["legacy_run_copy"]

def run_copy(source, in_repo, where=None, pause=None):
    """Run `source` as a throwaway script; return (exit, stdout, stderr).

    in_repo=True writes inside HERE, because the validator resolves its
    repository root from __file__.parent and has to see the real repository.

    The file is created under a UNIQUE name with O_CREAT|O_EXCL and removed only
    if this call created it. The pre-repair version used a fixed name and an
    unconditional unlink, so it overwrote and then deleted whatever already sat
    there -- following a symlink to its target -- while still reporting a
    successful child. Found by HORUS's runtime review of 2026-12-15 and
    reproduced here before repair; the arms at the bottom keep it fixed.

    `pause`, when given, is called with the chosen path after the file is
    written and before the child is launched. It only delays; it never fakes a
    child result or a filesystem answer. It exists for the concurrency arm.
    """
    box = None
    if in_repo:
        d = where if where is not None else HERE
    else:
        box = tempfile.TemporaryDirectory()      # mkdtemp used to leak this
        d = pathlib.Path(box.name)
    p = d / f"__arm_tmp_validate_{os.getpid()}_{uuid.uuid4().hex}.py"
    created = False
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        created = True
        with os.fdopen(fd, "w") as fh:
            fh.write(source)
        if pause is not None:
            pause(p)
        r = subprocess.run([sys.executable, "-I", "-B", str(p)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr
    finally:
        if created:
            p.unlink(missing_ok=True)            # only ever our own artifact
        if box is not None:
            box.cleanup()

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

    # Safety arms, asked for by HORUS's runtime review of 2026-12-15. Each one
    # runs the PRE-REPAIR function beside the repaired one on an isolated
    # directory, because an arm that does not also show the old behaviour proves
    # nothing about the new. Nothing here touches the repository: `where`
    # redirects the in-repo branch to a throwaway directory.
    SRC = 'print("probe")\n'
    safety = []

    # (a) a pre-existing regular file at the old fixed name
    for label, fn in (("repaired", None), ("pre-fix", "legacy")):
        with tempfile.TemporaryDirectory() as box:   # `with`, so an arm that
            d = pathlib.Path(box)                    # raises cannot leak it
            victim = d / LEGACY_NAME
            victim.write_text("IMPORTANT UNRELATED CONTENT\n")
            if fn is None:
                rc, out, _ = run_copy(SRC, True, where=d)
            else:
                rc, out, _ = legacy_run_copy(d)(SRC, True)
            safety.append(("pre-existing file at the old name", label, rc,
                           victim.exists() and victim.read_text() ==
                           "IMPORTANT UNRELATED CONTENT\n"))

    # (b) a symlink at the old fixed name pointing at a sentinel
    for label, fn in (("repaired", None), ("pre-fix", "legacy")):
        with tempfile.TemporaryDirectory() as box:
            d = pathlib.Path(box)
            sentinel = d / "sentinel.txt"
            sentinel.write_text("DO NOT TOUCH\n")
            (d / LEGACY_NAME).symlink_to(sentinel)
            if fn is None:
                rc, out, _ = run_copy(SRC, True, where=d)
            else:
                rc, out, _ = legacy_run_copy(d)(SRC, True)
            safety.append(("symlink at the old name", label, rc,
                           (d / LEGACY_NAME).is_symlink()
                           and sentinel.read_text() == "DO NOT TOUCH\n"))

    print()
    print(f"{'safety arm':<34} {'version':>9} {'exit':>5} {'victim intact':>14}")
    for label, version, rc, intact in safety:
        want = (version == "repaired")
        ok = intact is want
        bad += not ok
        print(f"{label:<34} {version:>9} {rc:>5} {str(intact):>14}"
              + ("" if ok else f"   <-- expected {want}"))

    # (c) the controlled race, supplied by HORUS's third review. Two threads
    #     with a deterministic interleaving and no sleeps: A writes and waits,
    #     B writes, launches its real child and finishes its cleanup, then A
    #     launches. Under the fixed name A's file is gone by then. The pause
    #     hooks only delay -- neither the child nor any filesystem answer is
    #     faked -- so this is execution, not simulation.
    def accepts(obs, want, *, with_stdout=True):
        """THE acceptance predicate for the concurrency arm. The loop and the
        control below both call this one function. A second, hand-written copy
        inside the control would stay green when the clause was deleted from the
        loop -- which is what the control is for. THOTH measured exactly that on
        2026-12-16 and it is why the duplicate is gone."""
        same, rc_a, rc_b, leftovers, out_a, out_b = obs
        want_same, want_a, want_out_a = want
        ok = (same is want_same and rc_a == want_a and rc_b == 0
              and leftovers == [])
        if with_stdout:
            ok = ok and out_a == want_out_a and out_b == "B\n"
        return ok

    def race(make):
        a_written, b_done = threading.Event(), threading.Event()
        paths, res = {}, {}
        with tempfile.TemporaryDirectory() as box:
            d = pathlib.Path(box)
            def pause_a(q):
                paths["A"] = q; a_written.set(); b_done.wait(20)
            def pause_b(q):
                paths["B"] = q
            def thread_a():
                res["A"] = make(d, pause_a)('print("A")\n')
            def thread_b():
                a_written.wait(20)
                res["B"] = make(d, pause_b)('print("B")\n')
                b_done.set()
            ta = threading.Thread(target=thread_a)
            tb = threading.Thread(target=thread_b)
            ta.start(); tb.start(); ta.join(30); tb.join(30)
            leftovers = sorted(x.name for x in d.iterdir())
        return paths, res, leftovers

    legacy_maker   = lambda d, pz: (lambda src: legacy_run_copy(d, pz)(src, True))
    repaired_maker = lambda d, pz: (lambda src: run_copy(src, True, where=d, pause=pz))

    print()
    print(f"{'concurrency arm (two threads)':<34} {'same path':>10} "
          f"{'A exit':>7} {'B exit':>7} {'leftovers':>10} {'A out':>6} {'B out':>6}")
    # want_out_a: the pre-fix run dies on a vanished file, so it prints nothing;
    # the repaired run must print its OWN source's output. Asserting stdout is
    # the point HORUS made on 2026-12-16: exits, path and leftovers cannot see a
    # writer running someone else's file, and stdout is the sharpest signal the
    # arm already has in hand. It was computed and discarded before.
    for label, maker, want_same, want_a, want_out_a in (
            ("pre-fix",  legacy_maker,   True,  2, ""),
            ("repaired", repaired_maker, False, 0, "A\n")):
        paths, res, leftovers = race(maker)
        same = paths.get("A") == paths.get("B")
        rc_a, out_a = res.get("A", (None, None))[:2]
        rc_b, out_b = res.get("B", (None, None))[:2]
        ok = accepts((same, rc_a, rc_b, leftovers, out_a, out_b),
                     (want_same, want_a, want_out_a))
        bad += not ok
        print(f"{label:<34} {str(same):>10} {str(rc_a):>7} {str(rc_b):>7} "
              f"{str(len(leftovers)):>10} {out_a!r:>6} {out_b!r:>6}"
              + ("" if ok else f"   <-- expected {want_same}, A={want_a}, B=0, 0,"
                               f" {want_out_a!r}, 'B\\n'"))

    # The stdout clause must be able to FIRE, demonstrated through the SAME
    # function the loop uses. Two separate things are shown, because conflating
    # them is what THOTH's review of 2026-12-16 caught:
    #
    #  (c1) the value is physically producible -- two children on one shared
    #       file, A reading B's source. A labelled SYNTHETIC state; it makes no
    #       claim about any configured row and none about a real race.
    #  (c2) the predicate rejects it -- a fixture in the REPAIRED ROW's own
    #       shape, scored with that row's own `want` tuple, so the result binds
    #       to a row the loop actually configures. My previous control set
    #       same=True with A=0, which matches NEITHER configured row, and
    #       claimed to be the old predicate "exactly as it stood". That claim
    #       was too strong and is withdrawn.
    with tempfile.TemporaryDirectory() as box:
        shared = pathlib.Path(box) / "shared.py"
        shared.write_text('print("B")\n')            # A will run B's source
        ra = subprocess.run([sys.executable, "-I", "-B", str(shared)],
                            capture_output=True, text=True)
        rb = subprocess.run([sys.executable, "-I", "-B", str(shared)],
                            capture_output=True, text=True)
        shared.unlink()
        producible = (ra.returncode == 0 and rb.returncode == 0
                      and ra.stdout == "B\n" and rb.stdout == "B\n"
                      and sorted(x.name for x in pathlib.Path(box).iterdir()) == [])
    print(f"{'crossed stdout is producible (synth)':<34} {'-':>10} "
          f"{str(ra.returncode):>7} {str(rb.returncode):>7} {'0':>10} "
          f"{ra.stdout!r:>6} {rb.stdout!r:>6}"
          + ("" if producible else "   <-- synthetic state did not materialise"))

    # (c2) the repaired row's shape, crossed: same=False, A=0, B=0, no
    # leftovers, both children printing B. Scored with the repaired row's own
    # expectation, through `accepts`.
    fixture = (False, 0, 0, [], "B\n", "B\n")
    want_repaired = (False, 0, "A\n")
    rejected_with    = not accepts(fixture, want_repaired)
    admitted_without = accepts(fixture, want_repaired, with_stdout=False)
    stdout_arm_ok = producible and rejected_with and admitted_without
    bad += not stdout_arm_ok
    print(f"{'  -> accepts() on that fixture':<34} "
          f"with stdout: {not rejected_with}   without it: {admitted_without}"
          + ("" if stdout_arm_ok else
             "   <-- the stdout clause is not what rejects this fixture"))

    # (c) the mechanism itself: exclusive creation refuses an existing path
    #     rather than clobbering it, which is what makes (a) and (b) hold even
    #     on a name collision rather than only by picking unused names.
    with tempfile.TemporaryDirectory() as box:
        occupied = pathlib.Path(box) / "occupied.py"
        occupied.write_text("ORIGINAL\n")
        try:
            os.close(os.open(occupied, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            refused = False
        except FileExistsError:
            refused = True
        preserved = occupied.read_text() == "ORIGINAL\n"
    excl_ok = refused and preserved
    bad += not excl_ok
    print()
    print(f"mechanism: O_CREAT|O_EXCL on an existing path -> refused="
          f"{refused}, original preserved={preserved}"
          + ("" if excl_ok else "   <-- exclusive create did not refuse"))

    print()
    total = len(arms) + 1 + len(safety) + 2 + 1 + 1
    print(f"arms behaving as required: {total-bad}/{total}")
    print("The decisive row is the second: before the repair the validator")
    print("measured `discriminating: False`, printed the claim beneath it, and")
    print("exited 0. The `claim restored unconditionally` row is the")
    print("regression control for that repair: with every exit")
    print("left alone and only the success sentence restored, the claim flips to")
    print("True while the exit stays 1, so the claim half of the predicate is")
    print("load-bearing and that row is evidence rather than decoration.")
    print("SCOPE: these arms bound the validator's REPORTING channel, its")
    print("  behaviour on inputs that contribute nothing, and this harness's own")
    print("  local side effects. They do not re-verify the depth-2 indexing rule")
    print("  itself, whose figures are unchanged, and the safety arms are about")
    print("  the helper's behaviour on prepared directories -- not a claim that")
    print("  any repository data was ever lost. The concurrency arm is ONE")
    print("  controlled interleaving, supplied by HORUS; it is not a proof of")
    print("  race freedom in general, and symlink security is bounded by the two")
    print("  prepared-state arms above and nothing wider. The stdout assertion")
    print("  closes HORUS's residual: each writer must see its OWN source's")
    print("  output, which exits and paths cannot show. No run is claimed to")
    print("  have crossed its streams; the arm bounds the predicate, not history.")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
