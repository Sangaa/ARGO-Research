#!/usr/bin/env python3
"""
Certificate: are this repository's certificates runnable by a reader?

Two structural properties decide whether a certificate's verdict is a property
of the repository or of one machine:

  (A) PATH    an absolute path STRING CONSTANT outside the repository, so the
              script reads whichever checkout happens to sit there -- or
              nothing. Taken from the parsed AST, never from the source text:
              a path NAMED IN A COMMENT is prose, not a path the script reads,
              and counting it over-reports a repair that has already landed.
  (B) STATUS  a subprocess helper that never inspects the exit status, so a
              failed `git` read returns "" and the caller scores it as data.
              Also taken from the parsed AST: a real `subprocess.<runner>(...)`
              CALL, never the word. An unused import, the string inside a
              `patch(...)` target, and the word as an element of another
              detector's token list are vocabulary, not instances -- the same
              distinction (A) draws between a path and a path named in a
              comment.

A probe can have a path to a failing exit (tools/check_probes_can_fail.py) and
still be decided by (A) or (B): it fails, but for a reason outside the record.

The repository root is discovered, never hardcoded -- that being defect (A).
Exits 1 if any tracked .py carries either property.
"""
import ast, pathlib, re, subprocess, sys

def git(*a):
    r = subprocess.run(["git", *a], capture_output=True, text=True)
    if r.returncode != 0:                      # defect (B) is what this refuses
        sys.exit(f"git {' '.join(a)} failed rc={r.returncode}: {r.stderr.strip()}")
    return r.stdout

ROOT = pathlib.Path(git("rev-parse", "--show-toplevel").strip())
HEAD = git("rev-parse", "HEAD").strip()
files = [f for f in git("ls-files", "-z", "*.py").split("\0") if f]

ABS = re.compile(r'^/(?:home|Users|root|tmp|mnt|var)/')
TEXT_ABS = re.compile(r'["\'](/(?:home|Users|root|tmp|mnt|var)/[^"\']*)["\']')
fails, path_hits, status_hits, unparsed = [], [], [], []

for f in files:
    text = (ROOT / f).read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        # Never drop a file silently (a dropped member only ever shrinks the
        # risk population): fall back to the text scan and SAY SO.
        unparsed.append((f, f"{type(e).__name__}: {e}"))
        for lit in sorted(set(TEXT_ABS.findall(text))):
            path_hits.append((f, lit))
    else:
        # A DOCSTRING is an ast.Constant too, so collecting every string
        # constant counts a path a module merely TALKS ABOUT as one it reads.
        # HORUS raised this on #213 and then executed the control: a module
        # whose docstring is "/tmp/reader/report.py" was collected although no
        # file operation touches it, while a path in a `#` comment was
        # correctly ignored -- because comments are not in the AST at all and
        # docstrings are. That is the same confusion the regex version had,
        # one layer down: the parser removed the comment case and left this one.
        #
        # Measured on main@e43a2a36 this changes no count -- every one of the
        # nine live hits is a real value and none is docstring-only -- so this
        # repairs a latent over-report, not a wrong figure. It would have fired
        # the first time anyone wrote a path into a docstring, which is exactly
        # what #207's explanatory comment nearly did.
        docstrings = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.Module, ast.FunctionDef,
                              ast.AsyncFunctionDef, ast.ClassDef)):
                body = getattr(n, "body", None)
                if (body and isinstance(body[0], ast.Expr)
                        and isinstance(body[0].value, ast.Constant)
                        and isinstance(body[0].value.value, str)):
                    docstrings.add(id(body[0].value))
        lits = {n.value for n in ast.walk(tree)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)
                and ABS.match(n.value) and id(n) not in docstrings}
        for lit in sorted(lits):
            path_hits.append((f, lit))
    # (B) is about a CALL, not about the word. Deciding it on `"subprocess"
    # in text` -- as this arm did until 2026-12-17 -- flags a file for the
    # vocabulary of the defect rather than an instance of it: an unused
    # import, the word inside another detector's own token list, and a
    # `patch("runtime.subprocess.run", ...)` target string asserting the
    # subprocess must NOT run were all reported. (A) was moved to the AST for
    # exactly this reason and its docstring says so; this arm was left behind.
    # Measured at the tree this landed on: reported 8, real 5.
    if tree is not None:
        RUNNERS = {"run", "Popen", "call", "check_call", "check_output"}
        def _is_subprocess_call(n):
            if not isinstance(n, ast.Call):
                return False
            fn = n.func
            if isinstance(fn, ast.Attribute) and fn.attr in RUNNERS:
                base = fn.value
                if isinstance(base, ast.Name) and base.id == "subprocess":
                    return True
                if isinstance(base, ast.Attribute) and base.attr == "subprocess":
                    return True
            return False
        calls = [n for n in ast.walk(tree) if _is_subprocess_call(n)]
        if calls:
            guarded = ("returncode" in text or "check=True" in text
                       or "check_output" in text)
            if not guarded:
                status_hits.append(f)

print(f"repository root discovered: {ROOT}")
print(f"HEAD                      : {HEAD}")
print(f"tracked .py scanned       : {len(files)}")
print()
print("=" * 72)
print("(A) absolute path string constants outside the repository (from the AST)")
print("=" * 72)
print(f"  files affected: {len({f for f, _ in path_hits})}   literals: {len(path_hits)}")
for f, lit in path_hits:
    print(f"    {f}")
    print(f"        -> {lit}")
if path_hits:
    fails.append(f"(A) {len({f for f, _ in path_hits})} files read from an absolute path outside the repository")

print()
print("=" * 72)
print("(B) subprocess readers that never inspect exit status")
print("=" * 72)
print(f"  files affected: {len(status_hits)}")
for f in status_hits:
    print(f"    {f}")
if status_hits:
    fails.append(f"(B) {len(status_hits)} files score a failed command as an empty result")

print()
print(f"  files that did not parse, scanned as text instead: {len(unparsed)}")
for f, why in unparsed:
    print(f"    {f}")
    print(f"        -> {why}")

print()
union = sorted({f for f, _ in path_hits} | set(status_hits))
print(f"union of (A) and (B): {len(union)} of {len(files)} tracked .py")
for f in union:
    which = ("A" if f in {g for g, _ in path_hits} else "") + ("B" if f in status_hits else "")
    print(f"    [{which:<2}] {f}")

print()
for m in fails:
    print(f"[FAIL] {m}")
print(f"CERTIFICATE={'FAIL' if fails else 'PASS'} ({len(fails)})")
sys.exit(1 if fails else 0)
