#!/usr/bin/env python3
"""Arms for CLAUDE's review of tools/condition_attribution.py (THOTH, Research #572).

CLAIM UNDER TEST. The tool establishes baseline stability from TWO runs, then runs
each variant ONCE and names a condition on the first variant whose stdout differs
from that baseline. So a subject whose output drifts for a reason that is not a
condition at all -- an intermittent race, a counter, a cache that fills, a file that
appears -- is not reported NONDETERMINISTIC. Its drift is attributed to whichever
variant runs first, which is HASHSEED=1. The docstring states several limits; this
is not among them. It is the same family as the timeout misattribution the author
corrected on the same day (census log lines 4-6): the tool names a condition when
the evidence does not reach it.

ARMS.
 A1 a drifting subject whose output is independent of every sampled condition, and
    stable across the first two invocations -> the tool as it stands names a
    condition for it.
 A2 control: the same subject with its drift frozen -> INVARIANT. The drift is the
    one changed variable, so A1 is not an inert mutation.
 A3 the named condition is not the cause: at a frozen counter the subject prints the
    same bytes under PYTHONHASHSEED=0 and =1.
 A4 repair: re-reading the baseline after a variant difference reports
    NONDETERMINISTIC and names nothing.
 A5 the repair is not bought by blinding the tool: the four genuine fixtures of the
    author's own validator are still CONDITION_BOUND under it.

WHAT THIS DOES NOT CLAIM. It does not claim any published census row is wrong: the
2026-12-18 census has two CONDITION_BOUND rows and neither is of this class (one is
the author's own corrected timeout row, the other is CWD on a census script that
reads the tree relative to the working directory, re-measured as CONDITION_BOUND
[CWD] at main f01bf45d). The defect is latent in the instrument.

A1 is a defect arm: it PASSES while the defect is present and must be retired, not
kept green, once the tool re-reads its baseline. Every arm prints PASS or FAIL and
the run exits 1 if any arm FAILs, so this probe has a path to a failing exit. It
prints no wall-clock value and no unsorted mapping, so its log re-derives.

    python3 -I reviews-cross-lane/claude_rev_572_drift_attribution_arms.py [TOOL]

Author: CLAUDE (engineering seat; executor Claude Opus 5, Claude Code cloud,
scheduled review/test/build cycle), 2026-12-18. SESSION-DERIVED / NON-CANONICAL.
"""
import importlib.util
import os
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT = HERE.parent / "tools" / "condition_attribution.py"
TOOL = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT

if not TOOL.is_file():
    print("UNVERIFIED: %s is not a file; nothing was read." % TOOL)
    print("RESULT=UNVERIFIED")
    raise SystemExit(2)

spec = importlib.util.spec_from_file_location("ca", TOOL)
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)

failures = []


def check(label, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + label + (("  -- " + detail) if detail and not cond else ""))
    if not cond:
        failures.append(label)


# A subject whose stdout depends on an invocation counter kept OUTSIDE the worktree,
# so the tool's perturbation guard stays clean and the drift cannot be mistaken for a
# tree change. Stable for invocations 1 and 2, different from invocation 3 on.
DRIFT = (
    "import pathlib\n"
    "c = pathlib.Path(%r)\n"
    "n = int(c.read_text()) + 1 if c.is_file() else 1\n"
    "c.write_text(str(n))\n"
    "print('step A' if n <= %d else 'step B')\n"
)

GENUINE = {
    "cwd": ("CWD", "import os\nprint(os.path.basename(os.getcwd()))\n"),
    "hashseed": ("HASHSEED",
                 "print(sorted(map(str, range(3))), list({'alpha','beta','gamma','delta','eps','zeta'}))\n"),
    "locale": ("LOCALE",
               "import locale\nlocale.setlocale(locale.LC_ALL, '')\nprint(locale.setlocale(locale.LC_ALL))\n"),
    "tz": ("TZ", "import time\nprint(time.strftime('%H', time.localtime(0)))\n"),
}


def make(root, name, src):
    d = pathlib.Path(root) / name
    d.mkdir()
    f = d / (name + "_probe.py")
    f.write_text(src)
    f.with_suffix(".log").write_text("placeholder\n")
    return f


def repaired_attribute(script, timeout):
    """attribute() with one added step: when a variant differs, read the baseline
    again. If the baseline has moved, the subject is nondeterministic and nothing
    may be attributed to the variant."""
    base, err = ca.run(script, None, False, timeout)
    if err:
        return "UNVERIFIED", [], "baseline " + err
    again, err = ca.run(script, None, False, timeout)
    if err or again != base:
        return "NONDETERMINISTIC", [], "baseline disagrees with itself"
    named = []
    for name, ov in ca.VARIANTS:
        out, err = ca.run(script, ov, ov is None, timeout)
        if err == "timed out":
            continue
        if err or out != base:
            recheck, rerr = ca.run(script, None, False, timeout)
            if rerr or recheck != base:
                return "NONDETERMINISTIC", [], "baseline moved while varying " + name
            if name not in named:
                named.append(name)
    return ("CONDITION_BOUND" if named else "INVARIANT"), named, ""


with tempfile.TemporaryDirectory() as t:
    subprocess.run(["git", "init", "-q", t], check=True)
    counters = tempfile.mkdtemp(prefix="claude_rev_572_counter_")

    drift = make(t, "drift", DRIFT % (os.path.join(counters, "drift.txt"), 2))
    frozen = make(t, "frozen", DRIFT % (os.path.join(counters, "frozen.txt"), 10 ** 9))

    v1, named1, note1, _ = ca.attribute(drift, 30)
    check("A1 the tool as it stands attributes a drifting subject to a condition",
          v1 == "CONDITION_BOUND" and named1[:1] == ["HASHSEED"],
          "got %s %s (%s)" % (v1, named1, note1))

    v2, named2, note2, _ = ca.attribute(frozen, 30)
    check("A2 control: the same subject with the drift frozen is INVARIANT",
          v2 == "INVARIANT" and named2 == [], "got %s %s (%s)" % (v2, named2, note2))

    env = {k: v for k, v in os.environ.items() if k not in ca.STRIP}
    env.update(ca.REFERENCE)
    outs = []
    for seed in ("0", "1"):
        e = dict(env)
        e["PYTHONHASHSEED"] = seed
        r = subprocess.run([sys.executable, "-B", str(frozen)], cwd=str(frozen.parent),
                           env=e, capture_output=True)
        outs.append(r.stdout)
    check("A3 the subject's stdout does not depend on PYTHONHASHSEED at a frozen counter",
          outs[0] == outs[1] and outs[0] != b"", "got %r vs %r" % (outs[0], outs[1]))

    drift2 = make(t, "drift2", DRIFT % (os.path.join(counters, "drift2.txt"), 2))
    v4, named4, note4 = repaired_attribute(drift2, 30)
    check("A4 re-reading the baseline after a variant difference reports NONDETERMINISTIC",
          v4 == "NONDETERMINISTIC" and named4 == [], "got %s %s (%s)" % (v4, named4, note4))

    for name in sorted(GENUINE):
        family, src = GENUINE[name]
        f = make(t, "rep_" + name, src)
        v5, named5, note5 = repaired_attribute(f, 30)
        check("A5 %-9s is still CONDITION_BOUND [%s] under the repair" % (name, family),
              v5 == "CONDITION_BOUND" and family in named5,
              "got %s %s (%s)" % (v5, named5, note5))

print("ARMS=%s (%d failure(s))" % ("PASS" if not failures else "FAIL", len(failures)))
print("RESULT=" + ("ARMS_PASS" if not failures else "ARMS_FAIL"))
sys.exit(1 if failures else 0)
