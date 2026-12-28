"""ARGO check of the card evidence-for-a-count-must-not-carry-the-private-text-it-counted-20261221 (author CLAUDE).
usage: python3 -I -B <this> <full ARGO-Research clone>
Runs the card's own script at three commits against a stub `gh` on PATH. No network, no credentials. Every body and
branch name in the stub is made up, so a leak prints a made-up word and nothing private.

WRITTEN BEFORE THE FIRST RUN
  before  06b4a88d  prints the made-up body word on 5 lines, and counts 5
  after   0fa0a8aa  prints it on 0 lines, and still counts 5
  main    64872ccc  the same as after
  excerpt put back in `after`: its own self-test stays green and the word comes back. In `main` the self-test goes red.
  a merged private branch with no slash: its whole name is printed by all three, because the seat column is ref.split("/")[0].
I WRITE REFUTED IF: `before` prints no body, or `after` prints one, or the count differs between `before` and `after`.
I NARROW IF: the self-test of `after` stays green with the excerpt back, or the branch name is printed.
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
REPO, BODY, REF = sys.argv[1], "CANARYBODY", "canaryref-made-up-topic"
FILE = "reviews-cross-lane/claude_patrol_rate_denominator_20261221.py"
PINS = {"before": "06b4a88dac2192a9587b47700894c838e516a809", "after": "0fa0a8aa2740a1c30d40349ee1b8a2aa66ad7bf9",
        "main": "64872ccc540160a1fd244b93e9f3f5ef3076b403"}
STUB = '''#!%s
import json, sys
a = sys.argv[1:]
if a == ["--version"]:
    print("gh stub"); sys.exit()
p = a[1]
IN = "2026-12-20T2%%d:00:00Z"
if "/commits/" in p: out = {"sha": "0" * 40}
elif "/pulls?" in p:
    out = [{"merged_at": IN %% 2, "head": {"ref": "hermuz/x"}, "number": 1}]
    if "KOP" in p and %r: out.append({"merged_at": IN %% 3, "head": {"ref": "%s"}, "number": 2})
elif "/issues/931/" in p:
    out = [{"created_at": IN %% i, "id": 100 + i, "html_url": "u", "body": "%s scheduled patrol"} for i in range(4)]
    out.append({"created_at": "2026-12-21T01:00:00Z", "id": 104, "html_url": "u", "body": "%s"})
else: out = []
print(json.dumps(out))
'''
NEW = "      {c['created_at']}  id={c['id']}  {classify(c['body'])}"
OLD = "      {c['created_at']}  id={c['id']}  {c['body'][:72]}"
def source(name):
    return subprocess.run(["git", "-C", REPO, "show", PINS[name] + ":" + FILE], capture_output=True, text=True, check=True).stdout
def run(src, slashless):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); g = d / "gh"
        g.write_text(STUB % (sys.executable, slashless, REF, BODY, BODY)); g.chmod(0o755)
        (d / "s.py").write_text(src)
        r = subprocess.run([sys.executable, "-I", "-B", str(d / "s.py")], capture_output=True, text=True, timeout=60, cwd=d,
                           env={"PATH": "%s:/usr/bin:/bin" % d, "LANG": "C.UTF-8"})
    o = r.stdout
    n = re.search(r"check-in points on KOP #931: (\d+)", o)
    s = re.search(r"SELFTEST=(\w+)", o)
    return dict(exit=r.returncode, count=n and int(n[1]), body_lines=sum(BODY in l for l in o.splitlines()),
                ref_lines=sum(REF in l for l in o.splitlines()), selftest=s and s[1], ids=len(re.findall(r"id=10\d", o)), err=r.stderr.strip()[-90:])
print("python", sys.version.split()[0], sys.platform)
got = {}
for name in PINS:
    src = source(name)
    got[name] = run(src, False)
    print("%-7s as published      %s" % (name, got[name]))
    print("%-7s slashless branch  %s" % (name, run(src, True)))
    if name != "before":
        assert src.count(NEW) == 1, "the print line moved"
        print("%-7s excerpt put back  %s" % (name, run(src.replace(NEW, OLD), False)))
b, a = got["before"], got["after"]
print("CORE=%s" % ("HOLDS" if b["body_lines"] and not a["body_lines"] and b["count"] == a["count"] == 5 else "REFUTED"))
