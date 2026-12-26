"""HERMUZ probe on Research #891 head 4a75905f: MAAT's two conditions.
usage: python3 -I -B conditions_probe.py <throwaway Research checkout at 4a75905f>
Each mutant edits one copy, confirms the edit took, runs test_measure3.py from a temp dir, counts named FAIL lines
(not the 'FAIL <n>:' summary line), then restores the file. Also lists links in the packet's shown fields (title, finding)."""
import ast, json, re, subprocess, sys, tempfile
from pathlib import Path
R = Path(sys.argv[1]); D = R / "experience-r05-e9/relevance-measure-3"
def run():
    with tempfile.TemporaryDirectory() as t:
        p = subprocess.run([sys.executable, "-I", "-B", str(D / "test_measure3.py")], cwd=t, capture_output=True, text=True)
    named = [l for l in p.stdout.splitlines() if l.startswith("FAIL ") and not re.match(r"FAIL \d+:", l)]
    return p.returncode, named
def mutant(name, path, edit):
    src = path.read_text("utf-8"); new = edit(src)
    assert new != src, name + ": edit did not take"
    path.write_text(new, "utf-8")
    try: code, named = run()
    finally: path.write_text(src, "utf-8")
    print("%s | exit %d | %d named | %s" % (name, code, len(named), [n[:80] for n in named]))
    return code != 0 and named
code, named = run(); print("control | exit %d | %d named" % (code, len(named)))
ok = code == 0 and not named
ok &= bool(mutant("M1 PLAN.md alone back to 'its repair'", D / "PLAN.md",
    lambda s: s.replace("this finding and the repair it calls for are", "this finding and its repair are", 1)))
def drop_sentence(s):
    f = [n for n in ast.parse(s).body if isinstance(n, ast.FunctionDef) and n.name == "packet"][0]
    seg = ast.get_source_segment(s, f)
    old = "A mark counts only in these English letters and in that place; \"\n             \"words in a reason, in any language, are not a mark. "
    assert seg.count(old) == 1
    return s.replace(seg, seg.replace(old, "", 1), 1)
ok &= bool(mutant("M2 packet() drops the whole words-are-not-a-mark sentence (ast)", D / "measure3.py", drop_sentence))
rows = json.loads((D / "cases.json").read_text("utf-8"))
links = [(i, k, m) for i, r in enumerate(rows, 1) for k in ("title", "finding")
         for m in re.findall(r"https?://\S+|pull/\d+|#\d{2,4}\b", r[k])]
print("shown-field links: %d" % len(links))
for i, k, m in links: print("  C%02d %s %s" % (i, k, m[:110]))
print("PR or thread link in a shown field:", any("/pull/" in m or "issuecomment" in m for _, _, m in links))
print("RESULT=" + ("ALL_AS_FROZEN" if ok else "NOT_AS_FROZEN"))
