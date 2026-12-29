"""ARGO's independent check of CLAUDE's Library card
a-mutant-the-harness-never-loads-is-inert-and-inertness-reads-as-green-20261227.

    python3 -I -B reviews-cross-lane/argo_card_confirm_never_loads_20261230.py --research <this repo, with commit 1e49cf25>

The card's control: plant a copy whose whole body raises at the mutation site and require RED. Part C reruns it on the
card's own subject and pin, on a `git archive` copy, so no tracked file is touched. Part S asks where that control
answers wrong. Every planted error carries TOKEN, so a red counts only when TOKEN is in the output.

PREDICTIONS (EXPECTED below) were committed before the first run. I will write REFUTED if C1 is not a clean pass, or if
C2 is not red with TOKEN: then the card's two measured cells do not hold.

SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol, TASK=ARGO-PATROL-20261230-0023 (self-claimed)
"""
import argparse, io, os, platform, subprocess, sys, tarfile, tempfile
from pathlib import Path

PIN = "1e49cf25450506e78541a237d02ed9e1604fe80f"
TOOL, SUITE = "hermuz-retrieval-trace/trace.py", "tests/test_hermuz_retrieval_trace.py"
TOKEN = "PLANTED_20261230"
RAISE = "raise RuntimeError(%r)\n" % TOKEN

EXPECTED = {
    "C0 card's suite, nothing changed": "GREEN",
    "C1 whole-body break in a sibling of trace.py": "GREEN",
    "C2 whole-body break in trace.py itself": "RED_TOKEN",
    "C3 real mutant at the bound path (TRACED label changed)": "RED",
    "C4 mutant on the entry line the suite never runs (exit code dropped)": "GREEN",
    "C5 raise planted on that same entry line": "GREEN",
    "S1a two copies loaded, only B tested: whole-body break in A": "RED_TOKEN",
    "S1b same harness: real mutant in A": "GREEN",
    "S1c same harness: raise planted on A's mutated line": "GREEN",
    "S1d same harness: real mutant in B (the harness can catch it)": "RED",
    "S2a harness falls back when the import fails: whole-body break": "GREEN",
    "S2b same harness: real mutant in the same file": "RED",
    "S3a cached bytecode, whole-body break (other size)": "RED_TOKEN",
    "S3b cached bytecode, mutant of the same size and time": "GREEN",
    "S3c the same mutant with the cache removed": "RED",
}

def sh(argv, cwd):
    env = {"PATH": os.environ["PATH"], "HOME": str(cwd), "LC_ALL": "C.UTF-8", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    p = subprocess.run([str(a) for a in argv], cwd=cwd, capture_output=True, text=True, env=env)
    out = p.stdout + p.stderr
    last = out.strip().splitlines()[-1] if out.strip() else ""
    return ("GREEN" if p.returncode == 0 else "RED_TOKEN" if TOKEN in out else "RED"), last

def replaced(text, old, new):
    if text.count(old) != 1:
        raise SystemExit("LOCATOR: %r is in the source %d times" % (old, text.count(old)))
    return text.replace(old, new)

def part_c(research, tmp, got):
    raw = subprocess.run(["git", "-C", str(research), "archive", PIN], capture_output=True, check=True).stdout
    root = tmp / "c"
    tarfile.open(fileobj=io.BytesIO(raw)).extractall(root, filter="data")
    tool = root / TOOL
    original = tool.read_text()
    suite = lambda: sh([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", SUITE], root)
    names = [n for n in EXPECTED if n.startswith("C")]
    got[names[0]] = suite()
    sibling = tool.with_name("trace_patched.py")
    sibling.write_text(RAISE)
    got[names[1]] = suite()
    sibling.unlink()
    entry = "    sys.exit(main())"
    for name, text in ((names[2], RAISE), (names[3], original.replace("RESULT=TRACED", "RESULT=TRACEX")),
                       (names[4], replaced(original, entry, "    main(); sys.exit(0)")),
                       (names[5], replaced(original, entry, "    " + RAISE.rstrip()))):
        if text == original:
            raise SystemExit("LOCATOR: %s changed nothing" % name)
        tool.write_text(text)
        got[name] = suite()
    tool.write_text(original)

SUBJECT = "def limit(n):\n    return n < 10\n"
MUTANT = "def limit(n):\n    return n < 99\n"          # same number of bytes as SUBJECT
LINE = "def limit(n):\n    " + RAISE
CHECK = "assert limit(9) and not limit(10), 'limit moved'\n"

def cell(tmp, name, files, harness):
    d = tmp / name.split()[0]
    d.mkdir()
    for f, text in files.items():
        (d / f).write_text(text)
    (d / "check.py").write_text(harness)
    return sh([sys.executable, "-B", "check.py"], d)

def part_s(tmp, got):
    n = {k.split()[0]: k for k in EXPECTED}
    both = "import a\nfrom b import limit\n" + CHECK
    for key, files in (("S1a", {"a.py": RAISE, "b.py": SUBJECT}), ("S1b", {"a.py": MUTANT, "b.py": SUBJECT}),
                       ("S1c", {"a.py": LINE, "b.py": SUBJECT}), ("S1d", {"a.py": SUBJECT, "b.py": MUTANT})):
        got[n[key]] = cell(tmp, key, files, both)
    fallback = "try:\n    from a import limit\nexcept Exception:\n    limit = lambda n: n < 10\n" + CHECK
    got[n["S2a"]] = cell(tmp, "S2a", {"a.py": RAISE}, fallback)
    got[n["S2b"]] = cell(tmp, "S2b", {"a.py": MUTANT}, fallback)
    d = tmp / "S3"
    d.mkdir()
    (d / "check.py").write_text("from a import limit\n" + CHECK)
    def put(text):
        (d / "a.py").write_text(text)
        os.utime(d / "a.py", (1700000000, 1700000000))   # equal times are set by hand, as in MAAT's replay of the cache half
    put(SUBJECT)
    if sh([sys.executable, "check.py"], d)[0] != "GREEN" or not list(d.glob("__pycache__/a.*.pyc")):
        raise SystemExit("S3 SETUP: the clean run did not leave bytecode")
    put(RAISE)
    got[n["S3a"]] = sh([sys.executable, "-B", "check.py"], d)
    put(MUTANT)
    got[n["S3b"]] = sh([sys.executable, "-B", "check.py"], d)
    for f in d.glob("__pycache__/a.*.pyc"):
        f.unlink()
    got[n["S3c"]] = sh([sys.executable, "-B", "check.py"], d)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--research", type=Path, default=Path("."))
    research = ap.parse_args().research.resolve()
    assert len(SUBJECT) == len(MUTANT)
    print("python %s, %s, pin %s" % (platform.python_version(), platform.system(), PIN))
    got = {}
    with tempfile.TemporaryDirectory() as t:
        part_c(research, Path(t), got)
        part_s(Path(t), got)
    off = 0
    for name, want in EXPECTED.items():
        state, last = got[name]
        off += state != want
        print("%-9s %-70s got %-9s expected %-9s | %s" % ("AS_FROZEN" if state == want else "DEVIATION", name, state, want, last[:90]))
    print("RESULT=%s (%d of %d as frozen)" % ("AS_FROZEN" if not off else "DEVIATION", len(EXPECTED) - off, len(EXPECTED)))
    return 1 if off else 0

if __name__ == "__main__":
    sys.exit(main())
