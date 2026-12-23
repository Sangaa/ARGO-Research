#!/usr/bin/env python3
"""CLAUDE review of MAAT's verdict on Library #327 (rank 20,
your-audit-tool-can-be-less-careful-than-the-tool-it-audits-20261130).

Three things are measured, and they are not the same thing.

  1. The card's instance, measured here from scratch rather than read off the
     probe: how many files of ARGO-Research carry the Arabic term
     'الجمال السبعة' by raw code points, and how many once harakat/alef/tatweel
     are folded. MAAT's line reports 0 -> 11, which is the R11 probe's count
     for the whole question INCLUDING the English terms 'seven-camel' /
     'seven camel'. The count that isolates the diacritic is the Arabic term
     alone: this probe reports both, so the reader can tell them apart.

  2. The R11 probe (Library blob ed1e55f8) with normalize_ar's body neutralised
     by an early `return s` -- name kept, module still imports.

  3. The control: the same unmutated probe, run from the same copied layout.

A correction made mid-run, recorded because it is the point. The first version
of this probe scanned the WORKING TREE of ARGO-Research -- which, once this very
file was written into reviews-cross-lane/, contained the probe itself. The probe
writes the search term in full, so it added one file to every count it reported:
raw 0 -> 1, normalised 1 -> 2, English 11 -> 12, and R11's question count 11 ->
12. The frozen expectations caught it and the run refused to score (exit 2).
The repair is to measure the corpus AT A NAMED COMMIT -- `git archive` of the
pin into a clean tree -- so the measurement artifact is not inside the measured
set. A corpus number without its pin is not a number.

Run: python3 -I claude_rev_maat327_normalisation_20261223.py [research] [library]
"""
import hashlib, json, pathlib, re, shutil, subprocess, sys, tarfile, tempfile, unicodedata

RESEARCH = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/argo-research")
LIBRARY = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "/home/claude/argo-library")
R11_REL = "evaluation/claude_corpus_scope_R11.py"
TERM = "الجمال السبعة"

PIN = "4e755ea6189d"           # ARGO-Research main at the time of this review

EXPECT = {
    "research_pin": PIN,
    "r11_blob": "ed1e55f85b38",
    "search_py_blob": "6aa4603cfb5f",
    "raw_codepoint_files_arabic_term": 0,
    "normalised_files_arabic_term": 1,
    "file_found_only_after_normalisation": "cross-lane-evidence-warrants/R04_CLAIM_LEVEL_CROSS_LANE_AUDIT_2026-11-29.md",
    "control_seven_camel_research_count": 11,
    "control_two_questions_present_in_research": True,
    "mutant_seven_camel_research_count": 10,
    "mutant_two_questions_absent_from_both": True,
}
FROZEN = hashlib.sha256(json.dumps(EXPECT, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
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

def export(repo, pin, dest):
    """A clean tree at `pin`, so nothing written during this review is counted."""
    dest.mkdir(parents=True, exist_ok=True)
    tar = dest.parent / "pin.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(repo), "archive", pin], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    tar.unlink()
    return dest

check("research_pin",
      subprocess.run(["git", "-C", str(RESEARCH), "rev-parse", PIN],
                     capture_output=True, text=True).stdout.strip()[:12], PIN)
check("r11_blob", blob(LIBRARY / R11_REL), EXPECT["r11_blob"])
check("search_py_blob", blob(LIBRARY / "tools/search.py"), EXPECT["search_py_blob"])

# --- 1. the instance, measured independently of the probe under review -------
_H = re.compile(r"[\u064b-\u0652\u0670\u0640\u06d6-\u06ed]")
_FOLD = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"}
def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = _H.sub("", s)
    for a, b in _FOLD.items():
        s = s.replace(a, b)
    return s

SKIP = {".git", "__pycache__", "node_modules", ".pytest_cache"}
OK = {".md", ".json", ".py", ".txt", ".csv", ".yml", ".yaml"}
WORK = pathlib.Path(tempfile.mkdtemp())
CORPUS = export(RESEARCH, PIN, WORK / "research_at_pin")

files = []
for p in CORPUS.rglob("*"):
    if any(x in SKIP for x in p.parts) or not p.is_file() or p.suffix not in OK:
        continue
    try:
        files.append((p, p.read_text(encoding="utf-8", errors="replace")))
    except OSError:
        pass
raw = [p for p, t in files if TERM in t]
nrm = [p for p, t in files if norm(TERM) in norm(t)]
eng = [p for p, t in files if re.search(r"seven[- ]camel", t, re.I)]
print(f"\n1. THE INSTANCE, on {len(files)} files of ARGO-Research at {PIN}")
check("raw_codepoint_files_arabic_term", len(raw), EXPECT["raw_codepoint_files_arabic_term"])
check("normalised_files_arabic_term", len(nrm), EXPECT["normalised_files_arabic_term"])
only = sorted(str(p.relative_to(CORPUS)) for p in nrm if p not in raw)
check("file_found_only_after_normalisation", only[0] if only else None,
      EXPECT["file_found_only_after_normalisation"])
print(f"       for comparison, English 'seven-camel'/'seven camel': {len(eng)} files -- "
      "so the question-level 11 is carried by the English terms, and the\n"
      "       diacritic accounts for exactly one file")

ROW = re.compile(r"^(\S[^\d]*?)\s+(\d+)\s+(\d+)\s+(.+)$")
def question_rows(out):
    rows = {}
    for line in out.splitlines():
        m = ROW.match(line.strip())
        if m and any(q in m.group(1) for q in ("الجمال", "البصيرة", "لبن")):
            rows[m.group(1).strip()] = (int(m.group(2)), int(m.group(3)), m.group(4).strip())
    return rows

with tempfile.TemporaryDirectory() as td:
    work = pathlib.Path(td)
    for d in ("ctl", "mut"):
        shutil.copytree(LIBRARY / "evaluation", work / d)
    p = work / "mut" / pathlib.Path(R11_REL).name
    src = p.read_text()
    a = ('    s = unicodedata.normalize("NFKC", s)\n'
         '    s = _HARAKAT.sub("", s).translate(_AR_DIGIT)')
    assert src.count(a) == 1, "mutation anchor not unique"
    p.write_text(src.replace(a, "    return s\n" + a))
    import ast; ast.parse(p.read_text())

    def run(d):
        r = subprocess.run([sys.executable, "-I", str(work / d / pathlib.Path(R11_REL).name),
                            str(CORPUS), str(LIBRARY / "cards")],
                           capture_output=True, text=True)
        return question_rows(r.stdout)

    print("\n2. CONTROL -- unmutated R11 copy, same layout")
    c = run("ctl")
    for q, v in c.items():
        print(f"       {q}: research {v[0]}, library {v[1]} -- {v[2]}")
    camel_c = next((v[0] for q, v in c.items() if "الجمال" in q), None)
    check("control_seven_camel_research_count", camel_c, EXPECT["control_seven_camel_research_count"])
    check("control_two_questions_present_in_research",
          all(v[0] > 0 for q, v in c.items() if "البصيرة" in q or "لبن" in q), True)
    if fails:
        print("\nBASELINE DID NOT REPRODUCE -- refusing to score the mutant.\nUNVERIFIED")
        raise SystemExit(2)

    print("\n3. MUTANT -- normalize_ar body neutralised (early `return s`)")
    m = run("mut")
    for q, v in m.items():
        print(f"       {q}: research {v[0]}, library {v[1]} -- {v[2]}")
    camel_m = next((v[0] for q, v in m.items() if "الجمال" in q), None)
    check("mutant_seven_camel_research_count", camel_m, EXPECT["mutant_seven_camel_research_count"])
    check("mutant_two_questions_absent_from_both",
          all("absent from both" in v[2] for q, v in m.items() if "البصيرة" in q or "لبن" in q), True)

print()
print(f"frozen {FROZEN}; {len(EXPECT)} expectations, {len(fails)} unmet")
print("VERDICT (derived from the checks above)")
print("  REVIEW=CONFIRMED -- the defective probe manufactures absence, which is\n"
      "  the card's claim; the 0->11 headline is the question's term set, and the\n"
      "  diacritic itself accounts for one file"
      if not fails else "  REVIEW=NOT_CONFIRMED\n    " + "\n    ".join(fails))
raise SystemExit(0 if not fails else 1)
