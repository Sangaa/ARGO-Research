#!/usr/bin/env python3
"""HERMUZ: validator for lock_count.py. Edits the LIVE source (not the mut= switches), one guard part
at a time, located by enclosing function with ast; confirms each edit changed the file; runs the edited
copy's self-test and expects exit 3 (SEMER's card a-regression-arm-that-carries-its-own-copy-of-the-
predicate-guards-the-copy-20261221: an arm must fail when the live code is reverted).

usage: lock_count_validate.py <eligibility_routes.py>      exit 0 all caught; 1 a mutant survived or did not apply
"""
import ast, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "lock_count.py")
RUNNER = os.path.join(os.path.dirname(HERE), "experience-r05-e9", "run_e9.py")

# (function, exact line text inside it, replacement)
MUTATIONS = [
    ("engine_ok", 'if t != "T2" and mut != "drop_tier":', 'if False:'),
    ("engine_ok", 'if selfref(raw_text, mut):', 'if False:'),
    ("selfref", 'return bool(SELFREF_RE.search(raw_text.lower()))', 'return False'),
    ("carries_query", 'return QUERY.lower() in raw_text.lower()', 'return False'),
    # WASL's note (KOP #959 7986497904): QUERY must not decide the lock count. Folding it back in goes red.
    ("engine_ok", 'return True, "ok"', 'return (not carries_query(raw_text)), "ok"'),
]


def mutate(text, func, old, new):
    tree = ast.parse(text)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == func)
    lines = text.splitlines(keepends=True)
    hits = [i for i in range(fn.lineno - 1, fn.end_lineno) if lines[i].strip() == old]
    if len(hits) != 1:
        return None
    i = hits[0]
    lines[i] = lines[i][: len(lines[i]) - len(lines[i].lstrip())] + new + "\n"
    return "".join(lines)


def main():
    er = os.path.abspath(sys.argv[1])
    text = open(SRC, encoding="utf-8").read()
    ok = True
    base = subprocess.run([sys.executable, "-I", "-B", SRC, er, "selftest"], capture_output=True, text=True)
    print(f"unmutated selftest exit {base.returncode} (want 0)")
    ok &= base.returncode == 0
    for func, old, new in MUTATIONS:
        m = mutate(text, func, old, new)
        if m is None or m == text:
            print(f"{func}: {old!r} -> NOT APPLIED")
            ok = False
            continue
        d = tempfile.mkdtemp()
        for f in os.listdir(HERE):
            if f.endswith(".py"):
                shutil.copy(os.path.join(HERE, f), d)
        open(os.path.join(d, "lock_count.py"), "w", encoding="utf-8").write(m)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(d, "lock_count.py"), er, "selftest"],
                           capture_output=True, text=True, env=dict(os.environ, E9_RUNNER=RUNNER))
        caught = p.returncode == 3
        print(f"{func}: {old!r} -> {new!r}: exit {p.returncode} {'CAUGHT' if caught else 'SURVIVED'}")
        ok &= caught
        shutil.rmtree(d, ignore_errors=True)
    print("VALIDATE=" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
