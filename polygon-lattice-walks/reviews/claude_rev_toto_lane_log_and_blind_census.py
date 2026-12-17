#!/usr/bin/env python3
"""
Certificate for CLAUDE_REV_TOTO_LANE_LOG_AND_BLIND_CENSUS_2026-12-16.md.

It re-measures the record's two headline censuses and then DRIVES the two house
instruments red, because a census that reproduces a count proves only that the
count was copied correctly.

Two deliberate design choices, both of them findings of the record it certifies:

  * It takes no required argument, and finds the repository root from its own
    location, so a caller with no arguments -- `tools/check_logs_reproduce.py`
    among them -- can run it to completion. Three certificates in this very
    directory take REPO_ROOT in argv and therefore answer UNVERIFIED to that
    driver forever; see the record's section 4.
  * It prints repository-RELATIVE paths only. Four logs in this directory
    diverge on a fresh checkout for no reason but an absolute path their
    certificate printed, and one of them records a previous session's
    scratchpad. A certificate that cannot be re-run elsewhere is not evidence
    elsewhere.

A verdict needs something to have been read. Any arm whose fixture does not
build, any instrument that is absent, and any scan that covers nothing is
UNVERIFIED with exit 2 -- never a pass.

    python3 -I claude_rev_toto_lane_log_and_blind_census.py [REPO_ROOT]
"""
import ast, importlib.util, os, pathlib, shutil, subprocess, sys, tempfile

LANE = "polygon-lattice-walks"
FAILS, SKIPS = [], []


def ck(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  {detail}" if detail else ""))
    if not ok:
        FAILS.append(name)


def vol(line):
    """A figure that is true of ONE tree goes to stderr, not into the log.

    This certificate censuses a file population, so its totals change the
    moment anybody adds a Python file -- including this file. Writing them to
    stdout would make its own committed log diverge on the next commit, which
    is the exact defect section 3 of the record reports in four other logs in
    this directory. The totals are still printed, still read, and still bind
    the record; they are simply not asserted to be reproducible, because they
    are not. Everything on stdout is.
    """
    print(f"[tree-dependent] {line}", file=sys.stderr)


def unverified(why):
    print(f"\nTOTO_LANE_CENSUS=UNVERIFIED\n  {why}\n  This is not a pass and not a failure.")
    sys.exit(2)


def find_root(argv):
    if len(argv) > 1:
        return pathlib.Path(argv[1]).resolve()
    here = pathlib.Path(__file__).resolve()
    for p in here.parents:
        if (p / "tools" / "check_probes_can_fail.py").is_file() and (p / LANE).is_dir():
            return p
    unverified("could not locate the repository root from this file's own position")


def load_predicate(root):
    """Import the house predicate. Never re-implement it beside itself."""
    path = root / "tools" / "check_probes_can_fail.py"
    if not path.is_file():
        unverified(f"the house predicate is absent at tools/check_probes_can_fail.py")
    spec = importlib.util.spec_from_file_location("_house_cpf", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def blind_over(root, mod, sub="."):
    """(blind paths, scanned count, unparsed count) under root/sub, repo-relative."""
    base = (root / sub).resolve()
    blind, scanned, unparsed = [], 0, 0
    for f in sorted(base.rglob("*.py")):
        if {"__pycache__", ".git"}.intersection(f.parts):
            continue
        scanned += 1
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, OSError, UnicodeDecodeError, ValueError):
            unparsed += 1
            continue
        if not mod.can_fail(tree):
            blind.append(f.relative_to(root).as_posix())
    return blind, scanned, unparsed


def run(args, cwd, timeout=600):
    return subprocess.run([sys.executable, "-I"] + args, cwd=cwd,
                          capture_output=True, text=True, timeout=timeout)


def main():
    root = find_root(sys.argv)
    print("=" * 78)
    print("TOTO lane: committed-log reproduction and the repository-wide blind census")
    print("=" * 78)

    # Identity of the tree, without printing where it happens to live.
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                          capture_output=True, text=True)
    vol(f"tree HEAD: {head.stdout.strip() if head.returncode == 0 else 'UNAVAILABLE'}")
    vol(f"python: {sys.version.split()[0]}")

    mod = load_predicate(root)

    # ---- C1  the repository-wide blind population -------------------------
    print("\nC1  blind population, whole repository (the open item of 2026-12-15 section 5)")
    blind_all, scanned_all, unparsed_all = blind_over(root, mod, ".")
    if scanned_all == 0:
        unverified("no Python file was read, so there is no population to report")
    if unparsed_all:
        unverified(f"{unparsed_all} file(s) would not parse; a population over unread files is not a population")
    by_lane = {}
    for p in blind_all:
        by_lane[p.split("/")[0]] = by_lane.get(p.split("/")[0], 0) + 1
    vol(f"scanned {scanned_all} python files repository-wide")
    print(f"     {len(blind_all)} file(s) with no path to a failing exit, by lane:")
    for lane, n in sorted(by_lane.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"       {n:>3}  {lane}")
    ck("C1: the blind population is non-empty and attributable by lane",
       len(blind_all) > 0 and len(by_lane) > 0, f"{len(blind_all)} files over {len(by_lane)} lanes")

    # ---- C2  the gate's reach, measured by running the gate's own command --
    print("\nC2  the CI gate's own argument, run as CI runs it")
    wf = root / ".github" / "workflows" / "tests.yml"
    if not wf.is_file():
        unverified("tests.yml is absent, so the gate's reach cannot be read")
    gate_line = [l.strip() for l in wf.read_text().splitlines()
                 if "check_probes_can_fail.py" in l and "validate" not in l]
    print(f"     gate step: {gate_line[0] if gate_line else 'NOT FOUND'}")
    import glob
    ci_args = sorted(glob.glob(str(root / "tests" / "test_*.py")))
    if not ci_args:
        unverified("the gate's own glob matched no file in this tree")
    as_ci = run(["tools/check_probes_can_fail.py"] + [str(pathlib.Path(a).relative_to(root)) for a in ci_args], root)
    widened = run(["tools/check_probes_can_fail.py", "tests", "tools", "pascal-singmaster", LANE], root)
    print(f"     as CI runs it (tests/test_*.py): exit {as_ci.returncode}")
    print(f"     widened to tests tools pascal-singmaster {LANE}: exit {widened.returncode}")
    ck("C2: the gate is green on its own argument while the population is non-empty",
       as_ci.returncode == 0 and len(blind_all) > 0,
       "so no file in C1 could ever have turned it red")
    ck("C2b: the same gate goes red the moment its paths include the lanes",
       widened.returncode != 0, f"exit {widened.returncode}")

    # ---- C3  the lane's own blind count, against the 2026-12-15 record -----
    print(f"\nC3  this lane's blind count, against CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15")
    blind_lane, scanned_lane, _ = blind_over(root, mod, LANE)
    rounds = [p for p in blind_lane if "/reviews/" not in p]
    vol(f"scanned {scanned_lane} python files in {LANE}")
    print(f"     blind {len(blind_lane)}; of those, round certificates {len(rounds)}:")
    for p in blind_lane:
        print(f"       {p}")
    ck("C3: not one of TOTO's round certificates in this lane is blind",
       len(rounds) == 0, "the 2026-12-15 record's clean bill for the rounds still holds")

    # ---- C4  must-fire: a healthy file stripped of its only failing path ---
    print("\nC4  must-fire arms, each on its own fixture tree")
    with tempfile.TemporaryDirectory() as td:
        fx = pathlib.Path(td) / "fx"
        shutil.copytree(root / LANE, fx / LANE, symlinks=True)
        shutil.copytree(root / "tools", fx / "tools", symlinks=True)
        base_blind, base_scanned, _ = blind_over(fx, mod, LANE)
        if base_scanned != scanned_lane or len(base_blind) != len(blind_lane):
            unverified("the fixture does not reproduce the subject's own count, so no arm over it is attributable")
        vol(f"fixture baseline: {base_scanned} scanned")
        print(f"     fixture baseline reproduces the subject's blind count: {len(base_blind)}")

        # A healthy file whose ONLY failing path is one or more asserts.
        # The first version of this arm commented out every line that STARTS
        # with `assert`, picked `R09/probe.py`, and reported a guard that did
        # not fire. Two of that file's asserts are written `if n==3: assert ...`
        # and survived the edit: the mutation was INERT, not the guard absent.
        # Neutralisation is now done on the syntax tree, and the arm asserts
        # that the mutant really has no failing-path construct left BEFORE it
        # reads the count -- an inert mutation now reports as inert.
        class _DropAsserts(ast.NodeTransformer):
            def visit_Assert(self, node):
                return ast.copy_location(ast.Pass(), node)

        victim = None
        for f in sorted((fx / LANE).rglob("*.py")):
            if "__pycache__" in f.parts:
                continue
            try:
                tree = ast.parse(f.read_text(encoding="utf-8"))
            except (SyntaxError, ValueError, UnicodeDecodeError):
                continue
            if not mod.can_fail(tree):
                continue
            mutant = ast.fix_missing_locations(_DropAsserts().visit(tree))
            if not mod.can_fail(mutant):          # asserts were its ONLY path
                victim = (f, ast.unparse(mutant))
                break
        if victim is None:
            SKIPS.append("C4a: no file in this lane fails solely through asserts")
            print("     [SKIP] C4a: no file in this lane fails solely through asserts")
        else:
            vf, mutant_src = victim
            orig = vf.read_text()
            rel = vf.relative_to(fx).as_posix()
            vf.write_text(mutant_src)
            # Inertness control, read from the mutant on disk, before any count.
            reread = ast.parse(vf.read_text(encoding="utf-8"))
            inert = mod.can_fail(reread)
            ck("C4a-inertness: the mutant on disk really has no failing path left",
               not inert,
               "an inert mutation would make the next line a false finding" if inert else f"subject {rel}")
            if not inert:
                after, _, _ = blind_over(fx, mod, LANE)
                ck("C4a: stripping one file's only failing path puts exactly that file on the list",
                   len(after) == len(base_blind) + 1 and rel in after and rel not in base_blind,
                   f"{len(base_blind)} -> {len(after)}, named {rel}")
            vf.write_text(orig)
            back, _, _ = blind_over(fx, mod, LANE)
            ck("C4a-revert: restoring the file restores the count, so the arm moved the "
               "subject and not the fixture",
               len(back) == len(base_blind))

        # A blind file given a reachable failing path leaves the list.
        if base_blind:
            target = fx / base_blind[0]
            orig = target.read_text()
            target.write_text(orig + "\n\nif len(__import__('sys').argv) > 99:\n    raise SystemExit(1)\n")
            after, _, _ = blind_over(fx, mod, LANE)
            ck("C4b: giving one blind file a failing path takes exactly that file off the list",
               len(after) == len(base_blind) - 1 and base_blind[0] not in after,
               f"{len(base_blind)} -> {len(after)}, removed {base_blind[0]}")
            target.write_text(orig)
        else:
            SKIPS.append("C4b: this lane has no blind file to repair in a fixture")
            print("     [SKIP] C4b: this lane has no blind file to repair in a fixture")

    # ---- C5  refusal arms: the tool must refuse, not pass ------------------
    print("\nC5  refusal arms on the instrument itself")
    absent = run(["tools/check_probes_can_fail.py", "no-such-root-" + os.urandom(4).hex()], root)
    ck("C5a: a named root that does not exist is UNVERIFIED, exit 2",
       absent.returncode == 2 and "UNVERIFIED" in absent.stdout, f"exit {absent.returncode}")
    with tempfile.TemporaryDirectory() as td:
        (pathlib.Path(td) / "empty").mkdir()
        emp = run(["tools/check_probes_can_fail.py", str(pathlib.Path(td) / "empty")], root)
        ck("C5b: a root that contributes no Python file is UNVERIFIED, exit 2",
           emp.returncode == 2, f"exit {emp.returncode}")
        bad = pathlib.Path(td) / "bad"
        bad.mkdir()
        (bad / "broken.py").write_text("def (:\n")
        unp = run(["tools/check_probes_can_fail.py", str(bad)], root)
        ck("C5c: a file that will not parse is UNVERIFIED, exit 2, never a pass",
           unp.returncode == 2, f"exit {unp.returncode}")

    # ---- C6  the log driver, driven red ------------------------------------
    print("\nC6  the log-reproduction driver, driven red on a fixture")
    drv = root / "tools" / "check_logs_reproduce.py"
    if not drv.is_file():
        unverified("tools/check_logs_reproduce.py is absent")
    with tempfile.TemporaryDirectory() as td:
        fx = pathlib.Path(td) / "fx"
        (fx / "sub").mkdir(parents=True)
        good = fx / "sub" / "g.py"
        good.write_text("print('one')\nprint('two')\n")
        (fx / "sub" / "g.log").write_text("one\ntwo\n")
        ok = run([str(drv), "--no-tree-check", "sub"], fx)
        ck("C6a: a pair whose stdout equals its log reproduces, exit 0",
           ok.returncode == 0 and "IDENTICAL" in ok.stdout, f"exit {ok.returncode}")
        (fx / "sub" / "g.log").write_text("one\ntwO\n")
        bad = run([str(drv), "--no-tree-check", "sub"], fx)
        ck("C6b: one byte changed in the log makes that pair DIFFERS, exit 1",
           bad.returncode == 1 and "DIFFERS" in bad.stdout, f"exit {bad.returncode}")
        (fx / "sub" / "g.log").write_text("one\ntwo\n")
        argvtaker = fx / "sub" / "needs_argv.py"
        argvtaker.write_text(
            "import sys\n"
            "if len(sys.argv) < 2:\n"
            "    print('usage: needs_argv.py ROOT'); raise SystemExit(2)\n"
            "print('scored', sys.argv[1])\n")
        (fx / "sub" / "needs_argv.log").write_text("scored /x\n")
        av = run([str(drv), "--no-tree-check", "sub"], fx)
        ck("C6c: a certificate that REQUIRES argv is reported UNVERIFIED by this driver, "
           "which cannot supply one",
           av.returncode == 2 and "UNVERIFIED" in av.stdout,
           "the driver cannot distinguish a correct refusal from a broken probe")

    print("\n" + "=" * 78)
    if SKIPS:
        for s in SKIPS:
            print(f"SKIPPED: {s}")
    if FAILS:
        print(f"TOTO_LANE_CENSUS=FAIL ({len(FAILS)}): {', '.join(FAILS)}")
        return 1
    print("TOTO_LANE_CENSUS=PASS -- every check above holds, and each instrument was "
          "driven red on a fixture before its count was believed.")
    print("SCOPE: whether a failing path EXISTS and whether a committed log re-derives "
          "on a fresh checkout. Not whether any mathematics in this lane is correct, "
          "not whether a failing path is reached, and not why any log diverged.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
