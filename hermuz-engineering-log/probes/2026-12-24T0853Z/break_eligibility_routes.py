"""HERMUZ: guard-part removal on THOTH's thoth-eligibility-study/eligibility_routes.py (pinned for E9's T2 set).
Each mutant replaces ONE line inside a named function (located with ast), is confirmed to change the file, and runs
the copy's own `selftest`. exit 3 = caught, exit 0 = survived. Then each surviving single is paired with each other
survivor (Library surviving-mutant-may-mark-a-redundant-guard-not-a-weak-test-20261218).
usage: python3 -I -B break_eligibility_routes.py <eligibility_routes.py>"""
import ast, itertools, os, subprocess, sys, tempfile
SRC = os.path.abspath(sys.argv[1]); TEXT = open(SRC, encoding="utf-8").read()
M = {
 "seats.paren":   ("seats", 't = re.sub(r"\\([^)]*\\)", " ", t)', "pass"),
 "seats.credit":  ("seats", 't = re.split(r"(?i)\\bcredit", t)[0]', "pass"),
 "seats.exec":    ("seats", 't = re.sub(r"(?i)\\bexec(utor)?\\b[^,;|]*", " ", t)', "pass"),
 "seats.product": ("seats", 't = re.sub(r"(?i)\\bclaude\\s+(opus|sonnet|haiku|code|fable)\\b[^,;|]*", " ", t)', "pass"),
 "vc.noverifier": ("verifier_class", 'return "NO_VERIFIER"', 'v = ""'),
 "vc.vs_unparsed":("verifier_class", 'return "VERIFIER_UNPARSED"', "pass"),
 "vc.au_unparsed":("verifier_class", 'return "AUTHOR_UNPARSED"', "pass"),
 "vc.same":       ("verifier_class", 'return "SAME_AS_AUTHOR" if vs & au else "NON_AUTHOR_VERIFIER"', 'return "NON_AUTHOR_VERIFIER"'),
 "anchor.pin":    ("anchor", 'if PIN.search(url) or HEXREV.search(rev):', "if False:"),
 "anchor.hexrev": ("anchor", 'if PIN.search(url) or HEXREV.search(rev):', "if PIN.search(url):"),
 "load.status_gate": ("main", 'if pc["status_outside_enum"]:', "if False:"),
 "main.dirty":    ("main", 'if dirty:  # v2 (Codex on #812): measure the commit we name, not a modified tree', "if False:"),
}
def apply(text, names):
    tree = ast.parse(text); lines = text.splitlines(keepends=True)
    for n in names:
        fn_name, old, new = M[n]
        fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == fn_name)
        hits = [i for i in range(fn.lineno - 1, fn.end_lineno) if lines[i].strip() == old]
        if len(hits) != 1: return None
        i = hits[0]; lines[i] = lines[i][:len(lines[i]) - len(lines[i].lstrip())] + new + "\n"
    out = "".join(lines)
    return out if out != text else None
def run(text):
    d = tempfile.mkdtemp(); p = os.path.join(d, "eligibility_routes.py"); open(p, "w", encoding="utf-8").write(text)
    return subprocess.run([sys.executable, "-I", "-B", p, "selftest"], capture_output=True, text=True).returncode
print("baseline exit", run(TEXT))
surv = []
for n in M:
    t = apply(TEXT, [n])
    if t is None: print("%-18s DID_NOT_APPLY" % n); continue
    rc = run(t); print("%-18s %s (exit %d)" % (n, "CAUGHT" if rc == 3 else "SURVIVED", rc))
    if rc != 3: surv.append(n)
for a, b in itertools.combinations([s for s in surv if s.startswith("seats.")], 2):
    rc = run(apply(TEXT, [a, b])); print("pair %-30s %s" % (a + "+" + b, "CAUGHT" if rc == 3 else "SURVIVED"))
