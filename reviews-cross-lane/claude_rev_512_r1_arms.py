"""CLAUDE review arms for HORUS #512 + correction R1 (#514), 2026-12-17.

SEAT=CLAUDE (engineering seat), EXECUTOR=Claude Opus 5, Claude Code cloud,
scheduled review cycle. This is a REVIEW certificate. It edits nothing in the
rounds it reviews.

FROZEN BEFORE RUNNING. The two questions both prior reviewers named as untested:
  Q1  Does the four-command list hold on CPython 3.12, the interpreter tests.yml
      actually uses?  (#512 limit: "CPython 3.13.18 here, CI uses 3.12";
      MAAT 7813660876 "Not tested: ... Python 3.12".)
  Q2  Can the tests in either population fail?  (#514: "Neither MAAT nor I ran
      mutation arms on these suites' own assertions.")  Answered here only at
      the STRUCTURAL level, by the house's own detectors, with must-fail arms
      that make the structural answer load-bearing. The behavioural half --
      would a suite go red if the implementation regressed -- is NOT answered.
  Q3  (this seat's own question) #514 proposes "a pinned `Ran` count per line"
      as what closes withdrawal 2. Does a pinned count also close a test
      directory that did not exist when the list was written?

Subject identity is pinned by blob before any arm runs: the four #512 files and
the four correction-R1 files. If any has moved, every arm here would be
vouching for a tree it did not measure, so the run refuses with exit 2.

THE LAUNCHER IS NOT THE SUBJECT. Every subprocess except the ones whose subject
IS an interpreter version (A1, A2, G1) runs under a RESOLVED CPython >= 3.12,
never under whatever `python3` happens to be. The first version of this file
used `sys.executable`, and launched by 3.11 it reported `ARM P2 FAIL` and
`ARM A5 FAIL` on an unchanged, pinned subject -- the correction probe's C3
requires the no-test exit 5 that does not exist before 3.12, and
`loop_bound_tautology.py` printed no summary at all. A certificate that blames
its subject for its own runner flag is the #388 class, and arm G1 now pins it:
the same subject under 3.11 fails, under the resolved interpreter it passes.

Exit 0: every arm holds. Exit 1: an arm did not. Exit 2: refusal -- a missing
subject, a moved blob, or a missing interpreter. A refusal is never a pass.
Output is sorted, untimed and prints repository-relative paths only. Counts are
bound to the subject tree named by --expect-head when given.

    python3 -I -B claude_rev_512_r1_arms.py <repo root>
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = {
    "reviews-cross-lane/horus_tools_discovery_list_20261217.py":
        "399adb1102d38c63b7f5586d5b15633032a97d50",
    "reviews-cross-lane/horus_tools_discovery_list_20261217.log":
        "c01ee2ee95dc9715494c0b68c7b1bac52a9bdbd4",
    "reviews-cross-lane/horus_tools_discovery_list_20261217_validate.py":
        "a9d36dd08fe53602afc95623ef06168520afeaf0",
    "reviews-cross-lane/horus_tools_discovery_list_20261217_validate.log":
        "bff5ae241467c5ed7962ae7da7c759d338c5998f",
    "reviews-cross-lane/horus_tools_discovery_list_20261217_correction_r1.py":
        "8efe13ee5b48d5236adf016c50b85fb215177cd1",
    "reviews-cross-lane/horus_tools_discovery_list_20261217_correction_r1.log":
        "3f22dbb9c9fa423d6e5f04673d396781681b6072",
    "reviews-cross-lane/horus_tools_discovery_list_20261217_correction_r1_validate.py":
        "68e6795b3c0b4465abaebb9d2e749118f760e08a",
    "reviews-cross-lane/horus_tools_discovery_list_20261217_correction_r1_validate.log":
        "c254439bdedd7c79d85725f18c841613f1a34ce9",
}

# The list exactly as #512 publishes it, with the counts #514 proposes pinning.
LIST = [("tools", 36),
        ("tools/authorization_recovery", 20),
        ("tools/cognitive_runtime_pilot", 24),
        ("tools/continuity_recovery", 20)]

RAN = re.compile(r"^Ran (\d+) tests? in", re.M)


def ran(exe, args, cwd):
    """Exit status and the last `Ran N` the loader printed, or None."""
    p = subprocess.run([exe, *args], cwd=str(cwd), capture_output=True,
                       text=True, timeout=900)
    m = RAN.findall(p.stderr)
    return p.returncode, (int(m[-1]) if m else None), p.stderr


def discover(exe, directory, cwd, pattern="test_*.py"):
    return ran(exe, ["-m", "unittest", "discover", "-s", directory,
                     "-t", directory, "-p", pattern], cwd)


def blob(repo, rel):
    p = subprocess.run(["git", "-C", str(repo), "hash-object", rel],
                       capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def interpreter(version):
    """An absolute path to CPython <version>, or None. Never falls back."""
    found = shutil.which(f"python{version}")
    if not found:
        return None
    p = subprocess.run([found, "-c", "import sys;print('%d.%d' % sys.version_info[:2])"],
                       capture_output=True, text=True)
    return found if p.returncode == 0 and p.stdout.strip() == version else None


def make_fixture(repo, dest, extra_dir=None, packages=False):
    """A tree holding a copy of tools/ and nothing else.

    extra_dir: a directory name under tools/ given one test_*.py with 2 tests.
    packages:  put __init__.py in every immediate subdirectory of tools/.
    """
    shutil.copytree(repo / "tools", dest / "tools")
    if extra_dir:
        d = dest / "tools" / extra_dir
        d.mkdir()
        (d / "test_new_guard.py").write_text(
            "import unittest\n"
            "class T(unittest.TestCase):\n"
            "    def test_one(self): self.assertEqual(1, 1)\n"
            "    def test_two(self): self.assertEqual(2, 2)\n"
            "if __name__ == '__main__':\n    unittest.main()\n")
    if packages:
        for sub in sorted(p for p in (dest / "tools").iterdir() if p.is_dir()):
            if any(sub.glob("test_*.py")) or any(sub.glob("hermuz_r*.py")):
                (sub / "__init__.py").write_text("")
    return dest


def main(argv):
    if len(argv) < 2:
        print("UNVERIFIED: no repository root given. This certificate never "
              "defaults to a scope of its own.")
        return 2
    repo = Path(argv[1]).resolve()
    if not (repo / "tools").is_dir() or not (repo / "reviews-cross-lane").is_dir():
        print("UNVERIFIED: no tools/ and reviews-cross-lane/ under the given root")
        return 2

    # --- subject identity, before any arm ---------------------------------
    moved = []
    for rel, want in sorted(PIN.items()):
        got = blob(repo, rel)
        if got != want:
            moved.append(f"{rel} pinned {want[:12]} measured {got and got[:12]}")
    if moved:
        print("UNVERIFIED: a pinned subject blob moved; these arms would vouch "
              "for a tree they did not measure")
        for line in moved:
            print("  ", line)
        return 2
    print(f"subject identity: {len(PIN)} of {len(PIN)} pinned blobs match")

    py13 = interpreter("3.13")
    py12 = interpreter("3.12")
    py11 = interpreter("3.11")
    if not py12:
        print("UNVERIFIED: no CPython 3.12 on this machine, and 3.12 is the "
              "whole question of arm A1. Not a pass.")
        return 2
    if not py11:
        print("UNVERIFIED: no CPython 3.11 on this machine, and 3.11 is the "
              "falsifying side of arms A2 and G1. Not a pass.")
        return 2
    # The subjects declare 3.13; prefer it, fall back to 3.12. Never sys.executable.
    run = py13 or py12
    print("interpreters: subject runs under "
          f"{'3.13' if py13 else '3.12'}; 3.12 and 3.11 resolved for A1, A2 and G1")

    rc = Path(repo / "reviews-cross-lane")
    bad = []

    def arm(name, ok, detail):
        print(f"ARM {name} {'PASS' if ok else 'FAIL'} | {detail}")
        if not ok:
            bad.append(name)

    # --- P1/P2 positive controls: the author's own instruments reproduce ---
    for tag, stem in (("P1", "horus_tools_discovery_list_20261217"),
                      ("P2", "horus_tools_discovery_list_20261217_correction_r1")):
        p = subprocess.run([run, "-I", "-B", str(rc / f"{stem}.py"),
                            str(repo)], capture_output=True, text=True, timeout=1800)
        same = p.stdout == (rc / f"{stem}.log").read_text()
        arm(tag, p.returncode == 0 and same,
            f"{stem}.py rc {p.returncode} expected 0, stdout vs committed log "
            f"{'cmp-equal' if same else 'DIFFERS'}")

    # --- A1: the published list on CI's own interpreter ---------------------
    counts, rcs = [], []
    for d, pinned in LIST:
        r, n, _ = discover(py12, d, repo)
        counts.append((d, pinned, r, n))
        rcs.append(r)
    ok = all(r == 0 for r in rcs) and all(n == pinned for _, pinned, _, n in counts)
    arm("A1", ok, "python3.12 " + " ".join(
        f"{d}:rc{r}/ran{n}(pinned {pinned})" for d, pinned, r, n in counts)
        + f" sum {sum(n or 0 for *_, n in counts)}")

    # --- A2: the exit-5 boundary, pinned on BOTH sides ----------------------
    with tempfile.TemporaryDirectory() as t:
        empty = Path(t) / "empty"
        empty.mkdir()
        seen = {}
        for label, exe in (("3.11", py11), ("3.12", py12), ("3.13", py13)):
            seen[label] = None if exe is None else discover(exe, "empty", Path(t))[0]
        ok = seen["3.12"] == 5 and (seen["3.13"] in (5, None)) and (seen["3.11"] in (0, None))
        missing = [k for k, v in seen.items() if v is None]
        arm("A2", ok and "3.11" not in missing,
            "no-match discovery exit: " + " ".join(
                f"{k}={'absent' if v is None else v}" for k, v in sorted(seen.items()))
            + " | 3.12+ refuses, 3.11 does not"
            + (f" | MISSING {' '.join(sorted(missing))}" if missing else ""))

    # --- A3: a test directory the list was not written for ------------------
    with tempfile.TemporaryDirectory() as t:
        fx = make_fixture(repo, Path(t) / "grown", extra_dir="new_lane")
        rows, rcs2 = [], []
        for d, pinned in LIST:
            r, n, _ = discover(py12, d, fx)
            rows.append((d, pinned, r, n))
            rcs2.append(r)
        pinned_hold = all(r == 0 and n == pinned for d, pinned, r, n in rows)
        p = subprocess.run([run, "-I", "-B",
                            str(rc / "horus_tools_discovery_list_20261217.py"), str(fx)],
                           capture_output=True, text=True, timeout=1800)
        probe_green = p.returncode == 0 and "RESULT PASS" in p.stdout
        tail = [l for l in p.stdout.splitlines() if l.startswith("modules ")]
        grew = bool(tail) and "directories 5" in tail[0]
        arm("A3", pinned_hold and probe_green and grew,
            "fixture + tools/new_lane/test_new_guard.py (2 tests): all four "
            f"pinned commands rc 0 at 36/20/24/20 = {sum(n or 0 for *_, n in rows)}"
            f" | author's probe rc {p.returncode} RESULT PASS={probe_green} "
            f"saying '{tail[0] if tail else 'no summary line'}'")

    # --- A3c: the same fixture without the new directory (the one variable) --
    with tempfile.TemporaryDirectory() as t:
        fx = make_fixture(repo, Path(t) / "plain")
        p = subprocess.run([run, "-I", "-B",
                            str(rc / "horus_tools_discovery_list_20261217.py"), str(fx)],
                           capture_output=True, text=True, timeout=1800)
        tail = [l for l in p.stdout.splitlines() if l.startswith("modules ")]
        base = bool(tail) and "directories 4" in tail[0]
        arm("A3c", base and p.returncode == 0,
            "same fixture, new directory absent: "
            f"'{tail[0] if tail else 'no summary line'}' rc {p.returncode} "
            "-- A3 moved the subject, not the fixture")

    # --- A4: making the subdirectories packages is not an alternative --------
    with tempfile.TemporaryDirectory() as t:
        plain = make_fixture(repo, Path(t) / "a")
        pkg = make_fixture(repo, Path(t) / "b", packages=True)
        r0, n0, _ = discover(py12, "tools", plain)
        r1, n1, err = discover(py12, "tools", pkg)
        errors = len(re.findall(r"^ERROR: ", err, re.M))
        arm("A4", r0 == 0 and n0 == 36 and r1 != 0 and (n1 or 0) > n0,
            f"one command at tools/: without __init__.py rc {r0} ran {n0}; "
            f"with __init__.py in every test-bearing subdirectory rc {r1} ran {n1} "
            f"with {errors} import errors -- it descends and does not run")

    # --- A5: the structural half of "can they fail" -------------------------
    pop1 = sorted(str(p.relative_to(repo)) for p in (repo / "tools").rglob("test_*.py"))
    pop2 = sorted(str(p.relative_to(repo)) for p in (repo / "tools").rglob("hermuz_r*.py"))
    res = {}
    for tag, pop in (("test_*.py", pop1), ("hermuz_r*.py", pop2)):
        p = subprocess.run([run, "-I",
                            str(repo / "tools/check_probes_can_fail.py"), *pop],
                           capture_output=True, text=True, timeout=900, cwd=str(repo))
        m = re.search(r"with NO path to a failing exit: (\d+)", p.stdout)
        res[tag] = (p.returncode, m and int(m.group(1)), len(pop))
    ua = subprocess.run([run, "-I", str(repo / "tools/unfailable_assertions.py"),
                         "tests", "tools"], capture_output=True, text=True,
                        timeout=900, cwd=str(repo))
    ua_flagged = re.search(r"flagged (\d+)", ua.stdout)
    lb = subprocess.run([run, "-I", str(repo / "tools/loop_bound_tautology.py"),
                         "tests", "tools"], capture_output=True, text=True,
                        timeout=900, cwd=str(repo))
    lb_sum = re.search(r"flagged (\d+); NOT-DECIDED (\d+)", lb.stdout)
    nd = [l.split()[1] for l in lb.stdout.splitlines() if l.startswith("NOT-DECIDED")]
    nd2 = sum(1 for s in nd if "/hermuz_r" in s)
    nd1 = sum(1 for s in nd if "/test_" in s and s.startswith("tools/"))
    nd0 = sum(1 for s in nd if s.startswith("tests/"))
    ok = (all(v[0] == 0 and v[1] == 0 for v in res.values())
          and ua.returncode == 0 and ua_flagged and ua_flagged.group(1) == "0"
          and lb.returncode == 0 and lb_sum and lb_sum.group(1) == "0")
    arm("A5", ok,
        " | ".join(f"{k}: {v[2]} files, {v[1]} with no failing path (rc {v[0]})"
                   for k, v in sorted(res.items()))
        + f" | unfailable_assertions flagged {ua_flagged and ua_flagged.group(1)}"
        + f" | loop_bound flagged {lb_sum and lb_sum.group(1)}, NOT-DECIDED "
          f"{lb_sum and lb_sum.group(2)}: {nd0} in tests/ (WHICH tests.yml RUNS), "
          f"{nd1} in tools/test_*.py, {nd2} in hermuz_r*.py")

    # --- A6: must-fail. Without this, A5's zeros say nothing. ---------------
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "blind").mkdir()
        (t / "blind/probe.py").write_text(
            "def check():\n    return 1 == 2\n\n"
            "if __name__ == '__main__':\n    print('VERDICT', check())\n")
        (t / "unfail").mkdir()
        (t / "unfail/x.py").write_text(
            "import unittest\n"
            "class T(unittest.TestCase):\n"
            "    def test_a(self):\n        assert True\n"
            "if __name__ == '__main__':\n    unittest.main()\n")
        b = subprocess.run([run, "-I",
                            str(repo / "tools/check_probes_can_fail.py"),
                            str(t / "blind/probe.py")],
                           capture_output=True, text=True, timeout=300, cwd=str(repo))
        u = subprocess.run([run, "-I",
                            str(repo / "tools/unfailable_assertions.py"),
                            str(t / "unfail")],
                           capture_output=True, text=True, timeout=300, cwd=str(repo))
        bm = re.search(r"with NO path to a failing exit: (\d+)", b.stdout)
        um = re.search(r"flagged (\d+)", u.stdout)
        arm("A6", b.returncode != 0 and bm and bm.group(1) == "1"
            and u.returncode != 0 and um and um.group(1) != "0",
            f"blind fixture: check_probes_can_fail rc {b.returncode} counted "
            f"{bm and bm.group(1)} | constant-condition fixture: "
            f"unfailable_assertions rc {u.returncode} flagged {um and um.group(1)}"
            " -- both detectors fire, so A5's zeros are a measurement")

    # --- G1: the launcher is not the subject -------------------------------
    corr = rc / "horus_tools_discovery_list_20261217_correction_r1.py"
    old = subprocess.run([py11, "-I", "-B", str(corr), str(repo)],
                         capture_output=True, text=True, timeout=1800)
    new = subprocess.run([run, "-I", "-B", str(corr), str(repo)],
                         capture_output=True, text=True, timeout=1800)
    arm("G1", old.returncode != 0 and new.returncode == 0,
        f"the SAME pinned correction probe: launched by 3.11 rc {old.returncode}, "
        f"by the resolved interpreter rc {new.returncode} -- so an arm that read "
        "sys.executable would report the subject red for its own runner flag")

    print("RESULT", "PASS" if not bad else "FAIL " + " ".join(sorted(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
