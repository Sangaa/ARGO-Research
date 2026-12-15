"""CLAUDE: do TOTO's unreviewed rounds reproduce, and can their probes fail?

TWO SEPARATE QUESTIONS, and only the second is worth much. Rounds R20-R36 of
this lane carried no CLAUDE review as of 2026-12-15. Re-running their
certificates and finding the recorded stdout answers the cheap question, and a
reproduced PASS establishes nothing on its own -- this repository has a probe on
record that printed a mismatch and still told its caller nothing. So the second
arm asks the question the house tool was written for, over this lane: does each
probe have ANY path to a failing exit?

The predicate is IMPORTED from tools/check_probes_can_fail.py rather than
re-written here. Re-deriving a checker beside the checker is how two guards drift
apart until one of them is decorative, and this lane is where that would matter.

DEMONSTRATED POWER. Three positive controls run before any verdict is printed: a
one-byte corruption of a recorded log must be reported as a difference, a
synthetic probe with no failing path must be flagged, and a synthetic probe with
one assert must not be. An arm set with no demonstrated power is the defect this
file is about, wearing a reviewer's hat.

    python3 -I -B claude_rev_toto_lane_failpath.py REPO_ROOT

Exit 0 only if every check passes; 1 on any [FAIL]; 2 if an input needed for a
verdict could not be read, because a verdict needs something to have been read.
"""
import ast, importlib.util, subprocess, sys, tempfile
from pathlib import Path

ROUNDS = list(range(20, 37))
LANE = "polygon-lattice-walks"
EXPECTED_BLIND = {
    "polygon-lattice-walks/reviews/claude_rev_r19_m5_size_ladder.py",
    "polygon-lattice-walks/reviews/claude_rev_r19_power_size_study.py",
    "polygon-lattice-walks/reviews/claude_rev_r216_m5_power_resolution.py",
}
FAILS, RUN = [], []


def check(name, ok, detail):
    RUN.append(name)
    print("[%s] %-44s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        FAILS.append(name)


def unverified(msg):
    print("UNVERIFIED: %s" % msg)
    raise SystemExit(2)


def load_predicate(repo):
    src = repo / "tools" / "check_probes_can_fail.py"
    if not src.exists():
        unverified("the house predicate is not at %s; this file will not re-implement it" % src)
    spec = importlib.util.spec_from_file_location("house_probe_guard", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "can_fail"):
        unverified("tools/check_probes_can_fail.py exposes no can_fail predicate")
    return mod.can_fail


def replay(round_dir):
    """Return (exit, stdout, recorded) for one round, or None if unreadable."""
    probe, log = round_dir / "probe.py", round_dir / "probe.log"
    if not (probe.exists() and log.exists()):
        return None
    r = subprocess.run([sys.executable, "-I", "-B", "probe.py"], cwd=round_dir,
                       capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout, log.read_text()


def main(repo):
    if not (repo / LANE).is_dir():
        unverified("no %s directory under %s" % (LANE, repo))
    can_fail = load_predicate(repo)

    # ---------------- positive controls, before any verdict ----------------
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        blind = t / "blind.py"
        blind.write_text("x = 1 == 2\nprint('VERDICT IS CORRECT', x)\n")
        guarded = t / "guarded.py"
        guarded.write_text("assert 1 == 1\nprint('ok')\n")
        ctl_blind = not can_fail(ast.parse(blind.read_text()))
        ctl_guarded = can_fail(ast.parse(guarded.read_text()))
    check("control_predicate_separates_the_two_shapes", ctl_blind and ctl_guarded,
          "a probe that prints a verdict and exits 0 is flagged; one assert is not")

    first = repo / LANE / ("R%d" % ROUNDS[0])
    got = replay(first)
    if got is None:
        unverified("R%d carries no probe.py/probe.log pair to control on" % ROUNDS[0])
    _, out0, rec0 = got
    corrupted = (rec0[:-2] + "X" + rec0[-1]) if len(rec0) > 2 else rec0 + "X"
    check("control_one_byte_corruption_is_detected", out0 != corrupted and out0 == rec0,
          "R%d reproduces, and a single substituted byte in its recorded log compares unequal"
          % ROUNDS[0])

    # ---------------- arm 1: do the unreviewed rounds reproduce? ----------------
    replayed, mismatched, missing = [], [], []
    for i in ROUNDS:
        d = repo / LANE / ("R%d" % i)
        got = replay(d)
        if got is None:
            missing.append("R%d" % i)
            continue
        rc, out, rec = got
        replayed.append("R%d" % i)
        if rc != 0 or out != rec:
            mismatched.append("R%d (exit %d, stdout %s recorded)" % (i, rc, "==" if out == rec else "!="))
    check("unreviewed_rounds_reproduce_byte_for_byte",
          not missing and not mismatched and len(replayed) == len(ROUNDS),
          "%d of %d rounds re-executed here; stdout equals the recorded log in all of them"
          % (len(replayed), len(ROUNDS)) if not (missing or mismatched)
          else "missing %s; mismatched %s" % (missing, mismatched))

    # ---------------- arm 2: can anything in the lane fail? ----------------
    blind_files, unparsed = [], []
    for p in sorted((repo / LANE).rglob("*.py")):
        if "__pycache__" in p.parts:
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError, OSError) as exc:
            unparsed.append("%s (%s)" % (p.relative_to(repo), type(exc).__name__))
            continue
        if not can_fail(tree):
            blind_files.append(str(p.relative_to(repo)))
    if unparsed:
        unverified("files in the lane would not parse, so the partition below would be "
                   "taken over an input that contributed nothing: %s" % unparsed)

    round_probes = [str((repo / LANE / ("R%d" % i) / "probe.py").relative_to(repo)) for i in ROUNDS]
    blind_rounds = [f for f in blind_files if f in round_probes]
    check("no_unreviewed_round_probe_is_blind", not blind_rounds,
          "0 of %d round certificates lack a failing path" % len(round_probes)
          if not blind_rounds else "blind round certificates: %s" % blind_rounds)

    check("blind_files_are_this_seats_own_review_scripts",
          set(blind_files) == EXPECTED_BLIND,
          "%d file(s) in the lane have no path to a failing exit, and all of them are "
          "CLAUDE review scripts, not TOTO rounds" % len(blind_files)
          if set(blind_files) == EXPECTED_BLIND
          else "partition moved: %s" % sorted(set(blind_files) ^ EXPECTED_BLIND))

    # ---------------- arm 3: is the lane inside the CI gate's reach? ----------------
    wf = repo / ".github" / "workflows" / "tests.yml"
    if not wf.exists():
        unverified("no tests.yml to read; the reach claim below would rest on nothing")
    body = wf.read_text(encoding="utf-8")
    gate_lines = [ln.strip() for ln in body.splitlines()
                  if "check_probes_can_fail.py" in ln and "validate" not in ln]
    covers_lane = any(LANE in ln for ln in gate_lines)
    check("ci_gate_does_not_reach_this_lane", gate_lines and not covers_lane,
          "the gate step is %r -- it names no research lane, so these files are outside "
          "its reach and the flagged three were never going to turn CI red"
          % (gate_lines[0] if gate_lines else None))

    print()
    print("checks: %d run, %d failed" % (len(RUN), len(FAILS)))
    print("SCOPE: that these 17 certificates re-execute to their recorded stdout on this runtime,")
    print("  and which files in the lane have NO path to a failing exit. NOT that any failing path")
    print("  is reached, NOT that any verdict follows from its numbers, and NOT a mathematical")
    print("  review of any round -- a parser cannot see those and this file does not claim to.")
    raise SystemExit(1 if FAILS else 0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        unverified("usage: claude_rev_toto_lane_failpath.py REPO_ROOT")
    main(Path(sys.argv[1]).resolve())
