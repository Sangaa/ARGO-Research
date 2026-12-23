#!/usr/bin/env python3
"""CLAUDE review of MAAT's verdict on Library #328 (rank 26,
retrieval-selfderived-query-20261127).

The card says: a recall figure computed from queries derived from the cards
themselves cannot come out badly, so it is not evidence of retrieval quality.
The decisive measurement is therefore not "the test passes" -- it is whether an
engine with a REAL recall defect still scores the same on self-derived queries.

  1. tests/retrieval_bilingual_R02.py on the live Library corpus: exit code and
     its own verdict line.
  2. Self-derived title recall@1 on the live corpus, on the sound engine.
  3. The same, on a mutant whose tokens() drops every token containing an
     Arabic letter -- an engine blind to half the corpus's language.
  4. A known-positive Arabic query, written here and not taken from any card's
     title, on both engines. This is the control that shows the mutant IS
     broken, so a matching recall figure in 2 and 3 cannot be read as the
     mutant being fine.

Layout note: tools/search.py resolves its corpus as parents[1]/cards, so each
copy is placed with a cards/ beside it. The first version of this probe put the
copies in a bare directory, both engines returned nothing, and the control --
not the mutant -- is what showed it.

Run: python3 -I claude_rev_maat328_selfderived_recall_20261223.py [library_root]
"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile

LIBRARY = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/argo-library")

EXPECT = {
    "search_py_blob": "6aa4603cfb5f",
    "r02_blob": "55c9060e20cb",
    "r02_exit": 0,
    "r02_prints_PASS": True,
    "sound_self_derived_title_recall_is_total": True,
    "mutant_self_derived_title_recall_is_total": True,
    "sound_arabic_known_positive_hits_gt_0": True,
    "mutant_arabic_known_positive_hits": 0,
}
FROZEN = hashlib.sha256(json.dumps(EXPECT, sort_keys=True).encode()).hexdigest()[:12]
print(f"FROZEN EXPECTATIONS {FROZEN}")
for k, v in EXPECT.items():
    print(f"  expect {k} = {v}")
print()

fails = []
def check(name, got, want):
    ok = got == want
    print(f"  {'ok  ' if ok else 'FAIL'} {name}: got {got!r}" + ("" if ok else f" want {want!r}"))
    if not ok:
        fails.append(f"{name}: got {got!r} want {want!r}")

def blob(p):
    return subprocess.run(["git", "hash-object", str(p)], capture_output=True,
                          text=True).stdout.strip()[:12]

check("search_py_blob", blob(LIBRARY / "tools/search.py"), EXPECT["search_py_blob"])
check("r02_blob", blob(LIBRARY / "tests/retrieval_bilingual_R02.py"), EXPECT["r02_blob"])

print("\n1. THE TEST THE CARD'S CERTIFICATE NAMES")
r = subprocess.run([sys.executable, "-I", "tests/retrieval_bilingual_R02.py"],
                   cwd=LIBRARY, capture_output=True, text=True)
check("r02_exit", r.returncode, 0)
check("r02_prints_PASS", any(l.strip() == "PASS" for l in r.stdout.splitlines()), True)
tail = [l for l in r.stdout.splitlines() if "RECALL is still not established" in l]
if tail:
    print("       the test says so itself:", tail[0].strip())

HARNESS = r'''
import json, pathlib, re, sys
repo = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(repo / "tools"))
import search as S
cards = []
for f in sorted((repo / "cards").glob("*.json")):
    try:
        cards.append(json.loads(f.read_text(encoding="utf-8")))
    except Exception:
        pass
hit = 0
for c in cards:
    rows = S.search(c["title"], root=repo, limit=1)
    if rows and rows[0][1]["title"] == c["title"]:
        hit += 1
probe_q = {}
for q in ("تطبيع التشكيل", "الجمال السبعة"):
    rows = S.search(q, root=repo, limit=5)
    probe_q[q] = len(rows)
print("RESULT", json.dumps({"cards": len(cards), "hit": hit, "queries": probe_q},
                           ensure_ascii=False))
'''

def measure(repo, work):
    f = work / "harness.py"
    f.write_text(HARNESS)
    out = subprocess.run([sys.executable, "-I", str(f), str(repo)],
                         capture_output=True, text=True)
    for line in out.stdout.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[7:])
    return {"error": out.stderr[-400:]}

with tempfile.TemporaryDirectory() as td:
    work = pathlib.Path(td)
    for d in ("ctl_repo", "mut_repo"):
        (work / d).mkdir()
        shutil.copytree(LIBRARY / "tools", work / d / "tools")
        os.symlink(LIBRARY / "cards", work / d / "cards")
    p = work / "mut_repo/tools/search.py"
    src = p.read_text()
    a = '    out = set(re.findall(r"\\w+", s.casefold()))'
    assert src.count(a) == 1, "mutation anchor not unique"
    p.write_text(src.replace(
        a, a + '\n    out = {t for t in out if not re.search(r"[\\u0600-\\u06ff]", t)}', 1))
    import ast; ast.parse(p.read_text())

    print("\n2. SOUND ENGINE -- unmutated copy, cards/ beside tools/ as the module expects")
    s = measure(work / "ctl_repo", work)
    print(f"       {s}")
    check("sound_self_derived_title_recall_is_total",
          s.get("hit") == s.get("cards") and s.get("cards", 0) > 200, True)
    check("sound_arabic_known_positive_hits_gt_0",
          all(v > 0 for v in s.get("queries", {"x": 0}).values()), True)
    if fails:
        print("\nBASELINE DID NOT REPRODUCE -- refusing to score the mutant.\nUNVERIFIED")
        raise SystemExit(2)

    print("\n3. MUTANT ENGINE -- tokens() drops every token containing an Arabic letter")
    m = measure(work / "mut_repo", work)
    print(f"       {m}")
    check("mutant_self_derived_title_recall_is_total",
          m.get("hit") == m.get("cards") and m.get("cards", 0) > 200, True)
    print("\n4. CONTROL -- the Arabic known-positive queries, written here, not card titles")
    check("mutant_arabic_known_positive_hits",
          max(m.get("queries", {"x": 1}).values()), 0)

print()
print(f"corpus size is part of the number: {s.get('cards')} cards at Library main "
      f"{subprocess.run(['git','-C',str(LIBRARY),'rev-parse','--short=12','HEAD'],capture_output=True,text=True).stdout.strip()}")
print(f"frozen {FROZEN}; {len(EXPECT)} expectations, {len(fails)} unmet")
print("VERDICT (derived from the checks above)")
print("  REVIEW=CONFIRMED -- an engine blind to Arabic scores the same perfect\n"
      "  self-derived recall as the sound one, while a query not taken from a\n"
      "  card title separates them. The card's claim is the measurement."
      if not fails else "  REVIEW=NOT_CONFIRMED\n    " + "\n    ".join(fails))
raise SystemExit(0 if not fails else 1)
