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
              Taken from the parsed AST on BOTH halves -- the call and the
              guard -- for the same reason (A) is: the WORD `returncode` in a
              `#` comment or a docstring is prose, and letting it stand for a
              guard HIDES a real instance.  Runner aliases are resolved from
              the import statements, so `import subprocess as sp; sp.run(...)`
              and `from subprocess import run; run(...)` are instances.

A file that does not parse cannot be decided by (B) at all.  It is NOT scored
clean: it is listed as UNDECIDED and the certificate may then report FAIL (one
instance found is still an instance) but may never report PASS -- exit 2,
UNVERIFIED.  A verdict needs something to have been read.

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
fails, path_hits, status_hits, unparsed, undecided_b = [], [], [], [], []

for f in files:
    text = (ROOT / f).read_text(encoding="utf-8", errors="replace")
    tree = None                 # per file; a stale AST would judge THIS file
    try:                        # by the PREVIOUS file's calls, which hides an
        tree = ast.parse(text)  # instance whenever the previous file had none.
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
    # (B) is about a CALL, not about the word.  Deciding it on `"subprocess"
    # in text` -- as this arm did until 2026-12-17 -- flags a file for the
    # VOCABULARY of the defect rather than an instance of it: an unused import,
    # the word inside another detector's own token list, and a
    # `patch("runtime.subprocess.run", ...)` target string asserting the
    # subprocess must NOT run were all reported.  Measured on the tree that
    # change landed against: reported 8, real 5.
    #
    # The guard half had the mirror of the same confusion and kept it: a `#`
    # comment or a docstring containing the word `returncode` scored the file
    # guarded, which HIDES a real instance.  SEMER raised that on
    # #130/7804354849 together with the alias gap, and both are executed in
    # claude_rev_portability_b_parse_state_arms.py.  Both halves are now AST.
    if tree is None:
        # Nothing was parsed, so (B) has read nothing about this file.  Say so
        # rather than scoring it clean -- a dropped member only ever shrinks
        # the risk population, and (A) says the same thing eleven lines up.
        undecided_b.append(f)
    else:
        RUNNERS = {"run", "Popen", "call", "check_call", "check_output"}
        CHECKED = {"check_call", "check_output"}   # non-zero raises by itself
        mod_names, direct = {"subprocess"}, {}
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for al in n.names:
                    if al.name == "subprocess" or al.name.startswith("subprocess."):
                        mod_names.add((al.asname or al.name).split(".")[0])
            elif isinstance(n, ast.ImportFrom) and n.module == "subprocess":
                for al in n.names:
                    if al.name in RUNNERS:
                        direct[al.asname or al.name] = al.name

        def runner_of(n):
            """The subprocess runner this Call invokes, or None."""
            if not isinstance(n, ast.Call):
                return None
            fn = n.func
            if isinstance(fn, ast.Attribute) and fn.attr in RUNNERS:
                base = fn.value
                if isinstance(base, ast.Name) and base.id in mod_names:
                    return fn.attr
                if isinstance(base, ast.Attribute) and base.attr == "subprocess":
                    return fn.attr
            if isinstance(fn, ast.Name) and fn.id in direct:
                return direct[fn.id]
            return None

        calls = [(n, r) for n in ast.walk(tree) if (r := runner_of(n))]
        if calls:
            # Guarded, decided on the AST: a runner that raises on non-zero by
            # itself, an explicit `check=True` keyword on some call, or a real
            # `.returncode` ATTRIBUTE ACCESS somewhere in the module.  The last
            # is still a bounded proxy -- it proves the status was READ, not
            # that it was acted on -- and that limitation is stated, not hidden.
            guarded = any(r in CHECKED for _, r in calls)
            if not guarded:
                for n, _ in calls:
                    for kw in n.keywords:
                        if (kw.arg == "check" and isinstance(kw.value, ast.Constant)
                                and kw.value.value is True):
                            guarded = True
            if not guarded:
                guarded = any(isinstance(n, ast.Attribute) and n.attr == "returncode"
                              for n in ast.walk(tree))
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
print(f"  (B) UNDECIDED, did not parse so no call could be read: {len(undecided_b)}")
for f in undecided_b:
    print(f"    {f}")

print()
union = sorted({f for f, _ in path_hits} | set(status_hits))
print(f"union of (A) and (B): {len(union)} of {len(files)} tracked .py")
for f in union:
    which = ("A" if f in {g for g, _ in path_hits} else "") + ("B" if f in status_hits else "")
    print(f"    [{which:<2}] {f}")

print()
for m in fails:
    print(f"[FAIL] {m}")

# A FAIL stands on one instance found, so an incomplete (B) population cannot
# take it away.  A PASS is a claim about EVERY file, so an undecided file takes
# it away entirely: UNVERIFIED exit 2, never PASS.
if fails:
    print(f"CERTIFICATE=FAIL ({len(fails)})")
    sys.exit(1)
if undecided_b:
    print(f"CERTIFICATE=UNVERIFIED ({len(undecided_b)} files unparsed, (B) incomplete)")
    sys.exit(2)
print("CERTIFICATE=PASS (0)")
sys.exit(0)
