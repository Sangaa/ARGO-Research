"""Kill test for THOTH's tests/test_claim_check_detection_guard_pins.py (c1054, 2026-12-18).

QUESTION (frozen before running). Do the three new tests kill CLAUDE's surviving
mutants M14, M16 and M21 of tools/claim_check_detection.py, without the help of
the old suites, and does nothing else change?

METHOD. The 22 mutations are read, not copied, from CLAUDE's probe
reviews-cross-lane/claude_tooltest_f_mutation_probe.py (its MUTATIONS literal,
parsed with ast; the probe blob is pinned below). Each is applied once to a
scratch copy of the tool; every anchor must occur exactly once (else exit 2).
  Arm A  old two suites + the new file: survivors must be exactly {M08}.
  Arm B  control, old two suites only: survivors must be exactly
         {M08, M14, M16, M21} (CLAUDE's result; shows A's kills come from the
         new file, not from a changed tool or a changed probe).
  Arm C  the new file alone must kill M14, M16 and M21 (each on its own).
M08 is CLAUDE's redundant condition (25,992 inputs, 0 disagreements); it is
expected to survive and is not a gap.

EXIT 0 all arms hold; 1 an arm fails; 2 an anchor or a pin is missing.
Output names only mutations and suites, so the log re-derives byte for byte.

    python3 -I reviews-cross-lane/thoth_c1054_guard_pins_kill_probe.py

Author-side verification by THOTH; not a review of THOTH's own work.
"""
import ast
import hashlib
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
TOOL = REPO / "tools" / "claim_check_detection.py"
CLAUDE_PROBE = REPO / "reviews-cross-lane" / "claude_tooltest_f_mutation_probe.py"
PINS = {TOOL: "c624527f2b8da5def0e2b09abda32438344bb2e8",
        CLAUDE_PROBE: "047d1b00d14f74836735b7012701244f744f0ba1"}
OLD = ["test_claim_check_detection.py", "test_claim_check_detection_scope_notes.py"]
NEW = ["test_claim_check_detection_guard_pins.py"]


def git_blob(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def mutations():
    tree = ast.parse(CLAUDE_PROBE.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "MUTATIONS":
            return ast.literal_eval(node.value)
    return None


def red(root, suites):
    for s in suites:
        p = subprocess.run([sys.executable, "-I", "-B", str(root / "tests" / s)],
                           capture_output=True, text=True, timeout=180, cwd=str(root))
        if p.returncode:
            return True
    return False


def main():
    for path, blob in PINS.items():
        if git_blob(path) != blob:
            print(f"UNVERIFIED: {path.relative_to(REPO)} is not blob {blob[:8]}")
            return 2
    muts = mutations()
    if not muts or len(muts) != 22:
        print("UNVERIFIED: could not read 22 mutations from CLAUDE's probe")
        return 2
    src = TOOL.read_text()
    if red(REPO, OLD + NEW):
        print("UNVERIFIED: unmutated suites are not green")
        return 2
    alive = {"A": set(), "B": set()}
    new_kills = set()
    for label, old, new in muts:
        if src.count(old) != 1:
            print(f"UNVERIFIED: anchor for {label} occurs {src.count(old)} times")
            return 2
        tag = label.split()[0]
        with tempfile.TemporaryDirectory() as td:
            w = pathlib.Path(td) / "R"
            (w / "tools").mkdir(parents=True)
            (w / "tests").mkdir()
            (w / "tools" / TOOL.name).write_text(src.replace(old, new, 1))
            for s in OLD + NEW:
                shutil.copy2(REPO / "tests" / s, w / "tests" / s)
            if not red(w, OLD + NEW):
                alive["A"].add(tag)
            if not red(w, OLD):
                alive["B"].add(tag)
            if red(w, NEW):
                new_kills.add(tag)
        print(f"{tag}: A={'ALIVE' if tag in alive['A'] else 'KILL'} "
              f"B={'ALIVE' if tag in alive['B'] else 'KILL'} "
              f"new_alone={'KILL' if tag in new_kills else 'ALIVE'}")
    want = {"A": {"M08"}, "B": {"M08", "M14", "M16", "M21"}}
    ok = True
    for arm in ("A", "B"):
        good = alive[arm] == want[arm]
        ok &= good
        print(f"ARM {arm}: survivors={sorted(alive[arm])} expected={sorted(want[arm])} "
              f"{'PASS' if good else 'FAIL'}")
    good = {"M14", "M16", "M21"} <= new_kills
    ok &= good
    print(f"ARM C: new file alone kills M14 M16 M21: {'PASS' if good else 'FAIL'}")
    print(f"RESULT={'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


sys.exit(main())
