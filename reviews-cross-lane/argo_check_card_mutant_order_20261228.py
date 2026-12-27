"""ARGO's check of SEMER's Library card a-mutant-found-by-text-order-names-the-wrong-guard-20261218.

  python3 -I -B reviews-cross-lane/argo_check_card_mutant_order_20261228.py        needs the three commits below in the clone

A. The card's story, at its pins: the Nth place of the text `finite_clock(now)` in runtime.py, the function a reader expects there, the
   function it is really in, and what the shipped tests say when that place is changed.
B. SEMER's v2 script, unchanged (blob checked), on the same three commits, and a neutral arm: `(finite_clock(now))` must stay green.
C. The attack: the card's correction ("walk to the FunctionDef by name, then to the Call inside it") on small files where a function
   name is not one place. The locator is cut out of SEMER's script, not rewritten here.
D. A control: a locator that takes a full name and refuses unless it finds one function and one call. It must refuse every file of C
   that has two candidates, and agree with v2 on the real file.

Expected, written before the first run: A one label off at 544d96ca, and the place labelled complete() is in _effect_claim(), green.
B `_effect_claim` survives on 544d96ca and 0804b458 and is killed on c3ab0b74; the others killed; neutral arms green.
C v2 changes another place than the one meant, or says N/A, in all four files. D refuses or finds the right place in all four.
The judge must call a skipped test and an unexpected success the harness, not green (added after WASL's note, after the first run).
Two of MAAT's shapes (Research #966 8132259444) were added after her review, with the fix to the locator of D that they asked for.
Exit 0 only if every one of these came out as written."""
import ast, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PILOT, CALL = "tools/cognitive_runtime_pilot", "finite_clock(now)"
PINS = {"544d96ca96b4a0351d54428ab0aaa792fc7a9daf": "main after #567", "0804b458": "#608 as SEMER read it",
        "c3ab0b7422efe0a4b21a1c5771543d4b3621901a": "#608 with the added test"}
V2, V2_BLOB = ROOT / "reviews-cross-lane/semer_mutate_runtime_clock_v2.py", "748faabda523e0114dcada711dc64488eacd0a28"
wrong = []

def expect(name, got, want):
    if got != want:
        wrong.append(name)
    print("  %s %s: %s%s" % ("ok " if got == want else "NOT", name, got, "" if got == want else "   (expected %s)" % (want,)))

def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, check=True).stdout

def checkout(commit, into):
    for name in git("ls-tree", "-r", "--name-only", commit, PILOT).decode().split():
        out = into / Path(name).relative_to(PILOT)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(git("show", "%s:%s" % (commit, name)))

def tests(folder, code):
    """'syntax error', 'green', or the names of the red tests, with the shipped suites. Zero tests run is never a result."""
    kept = (folder / "runtime.py").read_text()
    (folder / "runtime.py").write_text(code)
    try:
        ast.parse(code)
        done = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(folder), "-p", "test_*.py"],
                              cwd=folder, capture_output=True, text=True)
    except SyntaxError:
        return "syntax error"
    finally:
        (folder / "runtime.py").write_text(kept)
    return verdict(done.returncode, done.stderr)

def verdict(code, err):
    """Green only on exit 0 with a test that really ran; red only with a named test; anything else is the harness (WASL, KOP #959 8132150184)."""
    ran, skipped = re.search(r"^Ran (\d+) test", err, re.M), re.search(r"skipped=(\d+)", err)
    really = int(ran.group(1)) - int(skipped.group(1) if skipped else 0) if ran else 0
    red = sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", err, re.M)))
    if really < 1 or "_FailedTest" in err or bool(red) != bool(code):
        return "HARNESS_UNVERIFIED (exit %d, %d ran, %d named red)" % (code, really, len(red))
    return ", ".join(red) or "green"

def owner(code, line):
    """The innermost function around a line, or the definition itself."""
    held = [n for n in ast.walk(ast.parse(code)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno <= line <= n.end_lineno]
    best = max(held, key=lambda n: n.lineno)
    return "def " + best.name if best.lineno == line else best.name

def nth(code, n, new):
    parts = code.split(CALL)
    return CALL.join(parts[:n + 1]) + new + CALL.join(parts[n + 1:])

def v2_line(code, func):
    """SEMER's own call_line, taken out of the script by name and run on another file."""
    body = next(n for n in ast.parse(V2.read_text()).body if isinstance(n, ast.FunctionDef) and n.name == "call_line")
    space = {"ast": ast, "tree": ast.parse(code)}
    exec(compile(ast.Module([body], []), "v2", "exec"), space)
    return space["call_line"](func)

def strict_line(code, qualified):
    """One function by its full name, one call that is directly its own, or a refusal that says which of the two failed."""
    found = []
    def functions(node, path):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if ".".join(path + [c.name]) == qualified and not isinstance(c, ast.ClassDef):
                    found.append(c)
                functions(c, path + [c.name])
            else:
                functions(c, path)
    functions(ast.parse(code), [])
    if len(found) != 1:
        return "REFUSED: %d functions" % len(found)
    calls = []
    def own(node):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, ast.Call) and getattr(c.func, "id", None) == "finite_clock":
                calls.append(c.lineno)
            if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                own(c)
    for statement in found[0].body:  # not the defaults or the decorators: they run when the function is made (MAAT, Research #966 8132259444)
        own(ast.Module([statement], []))
    return calls[0] if len(calls) == 1 else "REFUSED: %d calls" % len(calls)

FILES = [  # what is meant, the name v2 takes, the full name, the file, the line meant, what the strict locator should say
    ("the second check of a function with two", "step", "step", "def step(now):\n    finite_clock(now)\n    work()\n    finite_clock(now)\n", 4, "REFUSED: 2 calls"),
    ("the method of the second class", "step", "B.step", "class A:\n    def step(self, now):\n        finite_clock(now)\nclass B:\n    def step(self, now):\n        finite_clock(now)\n", 6, 6),
    ("the function's own check, after an inner function", "outer", "outer", "def outer(now):\n    def inner(now):\n        finite_clock(now)\n    if now:\n        if now > 0:\n            finite_clock(now)\n    return inner\n", 6, 6),
    ("an async function", "step", "step", "async def step(now):\n    finite_clock(now)\n", 2, 2),
    # Two shapes of MAAT's, where the first strict locator failed: it took the default for the function's own call, and refused the decorated one.
    ("no check in the body, one call in a default", "step", "step", "def step(now, t=finite_clock(0)):\n    return t\n", None, "REFUSED: 0 calls"),
    ("the body's check, under a decorator that calls it too", "step", "step", "@mark(finite_clock(0))\ndef step(now):\n    if now:\n        finite_clock(now)\n", 4, 4),
]

def main():
    print("python %s" % sys.version.split()[0])
    expect("blob of SEMER's v2", git("hash-object", str(V2)).decode().strip(), V2_BLOB)
    for commit, what in PINS.items():
        with tempfile.TemporaryDirectory() as tmp:
            pilot = Path(tmp) / "pilot"
            checkout(commit, pilot)
            code = (pilot / "runtime.py").read_text()
            calls = [i for i, l in enumerate(code.split("\n"), 1) if CALL in l]
            print("%s (%s): the text is on lines %s" % (commit[:8], what, calls))
            expect("unchanged", tests(pilot, code), "green")
            true_order = [owner(code, l) for l in calls]
            print("  A. by order")
            meant = [f for f in true_order if not f.startswith("def ")]  # the calls, as a reader who forgets the definition counts them
            for n, name in enumerate(meant):
                said = tests(pilot, nth(code, n, "pass"))
                print("     place %d, labelled %-19s is in %-19s %s" % (n + 1, name + "()", true_order[n], said))
                if commit.startswith("544d96ca") and name == "complete":
                    expect("the place labelled complete()", (true_order[n], said), ("_effect_claim", "green"))
                if n == 0:
                    expect("the first place", (true_order[0], said), ("def finite_clock", "syntax error"))
            print("  B. by function")
            v2 = subprocess.run([sys.executable, "-I", "-B", str(V2), str(pilot)], capture_output=True, text=True).stdout
            got = dict(re.findall(r"^M_(\S+)\s+-> (\S+)", v2, re.M))
            fixed = commit.startswith("c3ab0b74")
            want = {"claim": "KILLED", "_effect_claim": "KILLED" if fixed else "SURVIVED", "complete": "KILLED",
                    "release_unprepared": "N/A" if commit.startswith("544d96ca") else "KILLED"}
            expect("v2", {k: got.get(k) for k in want}, want)
            for n, l in enumerate(calls):
                if true_order[n].startswith("def "):
                    continue
                expect("neutral rewrite in %s" % true_order[n], tests(pilot, nth(code, n, "(%s)" % CALL)), "green")
                expect("v2 and the strict locator on %s" % true_order[n], (v2_line(code, true_order[n]), strict_line(code, "Runtime." + true_order[n])), (l, l))
            if fixed:
                n = true_order.index("_effect_claim")
                print("     red with the _effect_claim call out: %s" % tests(pilot, nth(code, n, "pass")))
    print("the judge itself, on a planted test file")
    for body, want in (("pass", "green"), ("self.fail()", "test_x"), ("self.skipTest('s')", "HARNESS_UNVERIFIED"), (None, "HARNESS_UNVERIFIED")):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "runtime.py").write_text("")
            mark, body = ("", body) if body else ("    @unittest.expectedFailure\n", "pass")  # the last one is an unexpected success: exit 1, nobody named
            (Path(tmp) / "test_x.py").write_text("import unittest\nclass T(unittest.TestCase):\n%s    def test_x(self): %s\n" % (mark, body))
            expect(mark.strip() + " " + body, tests(Path(tmp), "").split(" ")[0], want)
    print("C and D. files where a name is not one place")
    for what, func, qualified, code, line, strict in FILES:
        got = v2_line(code, func)
        print("  meant: %s, line %s. v2: %s" % (what, line, got))
        expect("v2 misses it", got != line, True)
        expect("the strict locator", strict_line(code, qualified), strict)
    print("RESULT=%s" % ("AS_EXPECTED" if not wrong else "NOT_AS_EXPECTED: " + "; ".join(wrong)))
    return 1 if wrong else 0

if __name__ == "__main__":
    raise SystemExit(main())
