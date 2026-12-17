#!/usr/bin/env python3
"""
The reproduction checker must itself discriminate.

WHY THIS FILE EXISTS AND IS NOT OPTIONAL. Twice on 2026-12-15 a guard in this
family was changed, looked right, and was not a guard: `check_probes_can_fail_
validate.py` scored an expected-FAIL row on `(returncode == 0) == should_pass`,
so a probe returning 2 instead of 1 -- or printing no verdict at all -- passed it
15/15 while the row printed "expected 1". Both times the fix was a case the suite
did not exercise. So every verdict `check_logs_reproduce.py` can reach is driven
here from a fixture built for it, and each row binds BOTH the exit status and the
verdict word, never the exit alone.

Each fixture is a throwaway tree. Nothing in the repository is read or run.

    python3 -I tools/check_logs_reproduce_validate.py
"""
import pathlib, subprocess, sys, tempfile

TOOL = pathlib.Path(__file__).resolve().parent / "check_logs_reproduce.py"
if not TOOL.is_file():
    print(f"UNVERIFIED: subject absent at {TOOL}")
    sys.exit(2)

PRINTS_OK = "print('alpha')\nprint('beta')\n"
LOG_OK = "alpha\nbeta\n"
PRINTS_OTHER = "print('alpha')\nprint('GAMMA')\n"
EXITS_2 = "print('alpha')\nimport sys\nsys.exit(2)\n"
SILENT = "pass\n"
HANGS = "import time\ntime.sleep(30)\nprint('alpha')\n"
WRITES = "import pathlib\nprint('alpha')\nprint('beta')\npathlib.Path('side_effect.txt').write_text('x')\n"
# A certificate of the kind this repository actually ships: it REQUIRES a root in argv
# and refuses with a non-zero exit when given none, because a verdict over nothing read
# is not a pass. Before the argument channel existed, this arrived as a bare "exited 2".
NEEDS_ARG = ("import sys\n"
             "if len(sys.argv) < 2:\n"
             "    sys.stderr.write('usage: p.py REPO_ROOT\\n')\n"
             "    sys.exit(2)\n"
             "print('alpha')\nprint('beta')\n")
# Runs clean with no argument and breaks if one is forced on it: the regression guard
# for the two-stage design.
BREAKS_ON_ARG = ("import sys\n"
                 "if len(sys.argv) > 1:\n"
                 "    sys.exit(3)\n"
                 "print('alpha')\nprint('beta')\n")
ALWAYS_FAILS = "import sys\nsys.stderr.write('broken\\n')\nsys.exit(4)\n"

CASES = [
    # name, {relpath: content}, roots, extra args, expect_exit, expect_verdict_word
    ("matching pair reproduces",
     {"a/p.py": PRINTS_OK, "a/p.log": LOG_OK}, ["a"], [], 0, "REPRODUCES"),
    ("one changed line is DIFFERS, not a pass",
     {"a/p.py": PRINTS_OTHER, "a/p.log": LOG_OK}, ["a"], [], 1, "DIFFERS"),
    ("a probe that exits non-zero is UNVERIFIED, not DIFFERS and not a pass",
     {"a/p.py": EXITS_2, "a/p.log": "alpha\n"}, ["a"], [], 2, "UNVERIFIED"),
    ("a probe that prints nothing is UNVERIFIED even against an empty log",
     {"a/p.py": SILENT, "a/p.log": ""}, ["a"], [], 2, "UNVERIFIED"),
    ("a probe that does not finish is UNVERIFIED, never a timeout treated as clean",
     {"a/p.py": HANGS, "a/p.log": "alpha\n"}, ["a"], ["--timeout", "2"], 2, "UNVERIFIED"),
    ("a root with a .py but no .log contributes nothing and cannot pass",
     {"a/p.py": PRINTS_OK}, ["a"], [], 2, "UNVERIFIED"),
    ("an absent root cannot pass",
     {"a/p.py": PRINTS_OK, "a/p.log": LOG_OK}, ["nowhere"], [], 2, "UNVERIFIED"),
    ("no root at all cannot pass",
     {"a/p.py": PRINTS_OK, "a/p.log": LOG_OK}, [], [], 2, "UNVERIFIED"),
    ("UNVERIFIED outranks DIFFERS, so a 1 never hides an unread pair",
     {"a/p.py": PRINTS_OTHER, "a/p.log": LOG_OK, "b/q.py": EXITS_2, "b/q.log": "alpha\n"},
     ["a", "b"], [], 2, "UNVERIFIED"),
    ("a probe that perturbs the tree cannot report a clean pass",
     {"a/p.py": WRITES, "a/p.log": LOG_OK}, ["a"], [], 2, "UNVERIFIED"),
    ("--no-tree-check keeps the same verdict but drops the tree claim",
     {"a/p.py": PRINTS_OK, "a/p.log": LOG_OK}, ["a"], ["--no-tree-check"], 0, "REPRODUCES"),
    # --- the argument channel (ARGO-Research #426 reported this tool blind to these) ---
    ("a probe that requires an argument, with none offered, is UNVERIFIED and SAYS it cannot tell",
     {"a/p.py": NEEDS_ARG, "a/p.log": LOG_OK}, ["a"], [], 2, "none was offered"),
    ("the same probe, given the argument, is measured and reproduces",
     {"a/p.py": NEEDS_ARG, "a/p.log": LOG_OK}, ["a"], ["--probe-arg", "ROOT"], 0, "REPRODUCES"),
    ("and the verdict names the invocation it compared, never leaving it unidentified",
     {"a/p.py": NEEDS_ARG, "a/p.log": LOG_OK}, ["a"], ["--probe-arg", "ROOT"], 0,
     "measured with 1 argument(s)"),
    ("an argument is NOT forced on a probe that already ran with none",
     {"a/p.py": BREAKS_ON_ARG, "a/p.log": LOG_OK}, ["a"], ["--probe-arg", "ROOT"], 0,
     "REPRODUCES"),
    ("a probe that fails with the argument too is not called an argument refusal",
     {"a/p.py": ALWAYS_FAILS, "a/p.log": LOG_OK}, ["a"], ["--probe-arg", "ROOT"], 2,
     "not an argument refusal"),
    ("a required argument that does not help still cannot pass",
     {"a/p.py": ALWAYS_FAILS, "a/p.log": LOG_OK}, ["a"], ["--probe-arg", "ROOT"], 2,
     "UNVERIFIED"),
]

rows, failed = [], 0
for name, files, roots, extra, want_rc, want_word in CASES:
    with tempfile.TemporaryDirectory(prefix="clr_val_") as td:
        base = pathlib.Path(td)
        for rel, content in files.items():
            p = base / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
        # A git repository, so the tree check is exercised rather than silently UNAVAILABLE.
        for cmd in (["git", "init", "-q"],
                    ["git", "-c", "user.email=v@x", "-c", "user.name=v", "add", "-A"],
                    ["git", "-c", "user.email=v@x", "-c", "user.name=v", "commit", "-qm", "f"]):
            subprocess.run(cmd, cwd=base, capture_output=True, text=True, timeout=120)
        cp = subprocess.run([sys.executable, "-I", str(TOOL)] + extra + roots,
                            cwd=base, capture_output=True, text=True, timeout=600)
        word_seen = want_word in cp.stdout
        ok = cp.returncode == want_rc and word_seen
        rows.append((ok, name, want_rc, cp.returncode, want_word, word_seen))
        if not ok:
            failed += 1

print(f"{'':<4}{'exit':>10} {'verdict':>22}   case")
for ok, name, want_rc, got_rc, want_word, word_seen in rows:
    tag = "ok  " if ok else "FAIL"
    print(f"{tag:<4}{f'{got_rc}/{want_rc}':>10} {f'{want_word}:{word_seen}':>22}   {name}")

print(f"\n{len(rows) - failed}/{len(rows)} rows bound both the exit status and the verdict word")
if failed:
    print("FLAGGED: the subject did not discriminate on the rows above.")
    sys.exit(1)
print("discriminating: True")
print("SCOPE: these verdicts on these fixtures. It does not establish that the tool is")
print("  correct about any real certificate, only that each verdict it can reach is reachable")
print("  and distinguishable from the others.")
