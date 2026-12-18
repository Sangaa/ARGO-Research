#!/usr/bin/env python3
"""Validator for tools/condition_attribution.py (THOTH, 2026-12-18).

Phase 1, KNOWN FIXTURES. Each fixture's output depends on exactly one condition, or on
none, or it is nondeterministic, or it fails. The tool must name exactly that.
Phase 2, MUTATION CONTROLS. Remove one condition family from the tool's VARIANTS.
The fixture bound to that family must then be misattributed. If it is not, that
variant was inert and the phase-1 arm proved nothing about it, so the validator fails.
Phase 3, CLI VERDICTS: an empty run, a missing root, a failing baseline and a subject that writes into the worktree must exit 2.
An invariant-only tree must exit 0, and a tree with a bound fixture must exit 1.

Phase 4, REVIEW FIXTURES (2026-12-18 c0654, from the reviews of Research #572):
  HORUS  a baseline that prints and then exits 1, and one that prints nothing and exits 0,
         are refused separately (before, one fixture did both, so each guard hid the other);
         a script that crashes only under a foreign TZ is CONDITION_BOUND [TZ]; two roots of
         which one has no pair exit 2, and (c0754, HORUS review of #584) pairs() itself refuses
         that root while still finding the valid pair.
  ARGO   the local DATE of a fixed 03:00Z instant is CONDITION_BOUND [TZ]; with the western
         variant removed it is not (mutation control: the new variant is not inert).
  CLAUDE a subject that agrees with itself twice and then drifts is NONDETERMINISTIC with
         nothing named, never charged to the first variant; `--arg` reaches the subject.

    python3 -I tools/condition_attribution_validate.py [TOOL]

TOOL defaults to the sibling condition_attribution.py. Passing another copy (the pre-fix
blob, or a mutant) is how the new arms were shown red before the fix.

Exit 0 only if every arm holds; otherwise 1.
"""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "condition_attribution.py"
spec = importlib.util.spec_from_file_location("ca", TOOL)
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)

FIXTURES = {
    "hashseed": ("print(sorted(map(str, range(3))), list({'alpha','beta','gamma','delta','eps','zeta'}))\n",
                 "CONDITION_BOUND", ["HASHSEED"]),
    "tz": ("import time\nprint(time.strftime('%H', time.localtime(0)))\n", "CONDITION_BOUND", ["TZ"]),
    "locale": ("import locale\nlocale.setlocale(locale.LC_ALL, '')\nprint(locale.setlocale(locale.LC_ALL))\n",
               "CONDITION_BOUND", ["LOCALE"]),
    "cwd": ("import os\nprint(os.path.basename(os.getcwd()))\n", "CONDITION_BOUND", ["CWD"]),
    "invariant": ("print(sum(range(10)))\n", "INVARIANT", []),
    "random": ("import os\nprint(os.urandom(8).hex())\n", "NONDETERMINISTIC", []),
    "fails": ("raise SystemExit(3)\n", "UNVERIFIED", []),
    # Phase 4 (review fixtures)
    "printsfails": ("print('partial')\nraise SystemExit(1)\n", "UNVERIFIED", []),
    "silent": ("pass\n", "UNVERIFIED", []),
    "tzcrash": ("import os\nif os.environ.get('TZ') != 'UTC':\n    raise SystemExit(3)\nprint('ok')\n",
                "CONDITION_BOUND", ["TZ"]),
    "localdate": ("import time\nprint(time.strftime('%Y-%m-%d', time.localtime(1734490800)))\n",
                  "CONDITION_BOUND", ["TZ"]),
}

failures = []


def check(label, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + label + ((" -- " + detail) if detail and not cond else ""))
    if not cond:
        failures.append(label)


def make(dirpath, name, src):
    d = pathlib.Path(dirpath) / name
    d.mkdir()
    f = d / (name + "_probe.py")
    f.write_text(src)
    f.with_suffix(".log").write_text("placeholder\n")
    return f


with tempfile.TemporaryDirectory() as t:
    subprocess.run(['git', 'init', '-q', t], check=True)
    paths = {k: make(t, k, v[0]) for k, v in FIXTURES.items()}
    # Phase 1
    for k, (_, want_v, want_named) in FIXTURES.items():
        v, named, note, _ = ca.attribute(paths[k], 30)
        check("fixture %-9s -> %s %s" % (k, want_v, want_named), v == want_v and named == want_named,
              "got %s %s (%s)" % (v, named, note))
    # Phase 2: drop each family; its fixture must no longer be attributed to it.
    original = ca.VARIANTS
    for family, fixture in (("HASHSEED", "hashseed"), ("TZ", "tz"), ("LOCALE", "locale"), ("CWD", "cwd")):
        ca.VARIANTS = tuple(x for x in original if x[0] != family)
        v, named, _, _ = ca.attribute(paths[fixture], 30)
        check("mutation: without %s variants, fixture %s is no longer named %s" % (family, fixture, family),
              family not in named, "still named %s" % named)
        ca.VARIANTS = original
    # Phase 3: CLI
    tool = str(TOOL)
    cli = lambda *a: subprocess.run([sys.executable, "-I", "-B", tool, *a], capture_output=True, text=True)
    check("CLI no path -> 2", cli().returncode == 2)
    check("CLI missing root -> 2", cli(str(pathlib.Path(t) / "nope")).returncode == 2)
    check("CLI failing baseline -> 2", cli(str(paths["fails"])).returncode == 2)
    check("CLI invariant only -> 0", cli(str(paths["invariant"])).returncode == 0)
    r = cli(str(paths["tz"]), str(paths["invariant"]))
    check("CLI bound fixture -> 1", r.returncode == 1, r.stdout[-300:])
    empty = pathlib.Path(t) / "empty"
    empty.mkdir()
    (empty / "x.py").write_text("print(1)\n")
    check("CLI root with no .py/.log pair -> 2", cli(str(empty)).returncode == 2)
    slow = make(t, "slow", "import os, time\nif os.environ.get('PYTHONHASHSEED') == '1':\n    time.sleep(5)\nprint('done')\n")
    v_, named_, note_, _ = ca.attribute(slow, 2)
    check("a variant that only times out is not attributed (UNVERIFIED, nothing named)", v_ == "UNVERIFIED" and named_ == [] and "timed out" in note_, "got %s %s %s" % (v_, named_, note_))
    writer = make(t, "writer", "open('side_effect.txt', 'a').write('x')\nprint('ok')\n")
    r = cli(str(writer))
    check("CLI subject that writes into the worktree -> 2 (perturbation)", r.returncode == 2 and "perturbed" in (r.stdout + r.stderr), (r.stdout + r.stderr)[-200:])

    # Phase 4 continued: arms that need state or the CLI.
    with tempfile.TemporaryDirectory() as state:  # outside the git tree, so the drift is not a tree change
        counter = pathlib.Path(state) / "n"
        drift = make(t, "drift", "import pathlib\np = pathlib.Path(%r)\nn = int(p.read_text()) if p.exists() else 0\n"
                     "p.write_text(str(n + 1))\nprint('A' if n < 2 else 'B')\n" % str(counter))
        v_, named_, note_, _ = ca.attribute(drift, 30)
        check("drift after two agreeing baselines -> NONDETERMINISTIC, nothing named", v_ == "NONDETERMINISTIC" and named_ == [],
              "got %s %s (%s)" % (v_, named_, note_))
    original = ca.VARIANTS
    ca.VARIANTS = tuple(x for x in original if x != ("TZ", {"TZ": "Pacific/Pago_Pago"}))
    v_, named_, _, _ = ca.attribute(paths["localdate"], 30)
    check("mutation: without the western TZ variant, the local-date fixture is no longer named TZ",
          "TZ" not in named_, "still named %s" % named_)
    ca.VARIANTS = original
    r = cli(str(paths["printsfails"]))
    check("CLI baseline that prints then exits 1 -> 2", r.returncode == 2, r.stdout[-200:])
    r = cli(str(paths["silent"]))
    check("CLI baseline that prints nothing and exits 0 -> 2", r.returncode == 2, r.stdout[-200:])
    r = cli(str(paths["tzcrash"]))
    check("CLI script that crashes only under a foreign TZ -> 1 naming TZ", r.returncode == 1 and "[TZ]" in r.stdout, r.stdout[-200:])
    r = cli(str(paths["invariant"]), str(empty))
    check("CLI two roots, one valid and one with no pair -> 2", r.returncode == 2, r.stdout[-200:])
    # c0754 (HORUS IMPROVE on #584): W89 pinned below the CLI too, so a change in argument
    # handling cannot leave the guard covered by no arm.
    found_, bad_ = ca.pairs([str(paths["invariant"].parent), str(empty)])
    check("pairs(): two roots, one with no pair -> that root refused, the valid pair still found",
          [str(f) for f in found_] == [str(paths["invariant"])]
          and [b[0] for b in bad_] == [str(empty)] and "no script" in bad_[0][1],
          "found %s bad %s" % (found_, bad_))
    argecho = make(t, "argecho", "import sys\nprint(sys.argv[1:])\n")
    r = cli("--arg", "20000", str(argecho))
    check("CLI --arg reaches the subject", r.returncode == 0 and "ARGS:" in r.stdout and "20000" in r.stdout, r.stdout[-200:])
    r = cli("--arg")
    check("CLI --arg with no value -> 2", r.returncode == 2, r.stdout[-200:])

print("VALIDATE=%s (%d failure(s))" % ("PASS" if not failures else "FAIL", len(failures)))
sys.exit(1 if failures else 0)
