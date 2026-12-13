#!/usr/bin/env python3
"""Tadabbur branch checker and registry generator (stdlib only).

ADVISORY CHECK, NOT ENFORCEMENT. It reads files; it never writes, commits or pushes.
Candidate tool from the CLAUDE seat; see Repository/ARGO_TADABBUR_BRANCH_PROTOCOL_2026-10-01.md.

Usage (from anywhere inside the repository):
    python3 Repository/TadabburTools/tadabbur_branch_check.py check
    python3 Repository/TadabburTools/tadabbur_branch_check.py registry > Repository/ARGO_TADABBUR_CAPTURE_REGISTRY_2026-10-01.md

Exit code of `check`: 0 = no FAIL (WARN allowed), 1 = at least one FAIL.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / "Repository"
BASE = "41121c8eeae895ade7b374795c63faca45d9f871"  # documented base of the branch
INDEXES = [
    "ARGO_TADABBUR_CAPTURE_INDEX_2026-09-09.md",
    "ARGO_TADABBUR_CAPTURE_INDEX_2026-10-01.md",
]
META = [
    "ARGO_TADABBUR_BRANCH_PROTOCOL_2026-10-01.md",
    "ARGO_TADABBUR_CAPTURE_REGISTRY_2026-10-01.md",
]
REGISTRY = META[1]
NONCANON = re.compile(r"NON-CANONICAL|NOT CANONICAL|NOT PROMOTED")
VERIFY = re.compile(r"[Vv]erification status|UNVERIFIED|mushaf|from memory|not (?:been )?(?:verified|checked)")

TOPICS = [
    ("House / Bakkah / Makkah", r"بكة|مكة|Bakkah|Bakka|Makkah|البيت العتيق|البيت الحرام"),
    ("Naskh / abrogation", r"نسخ|naskh|abrogat"),
    ("Rasul vs Nabi", r"رسول\s*/\s*نبي|الرسول\s*/\s*النبي|النبي\s*/\s*الرسول|rasul.{0,12}nabi|nabi.{0,12}rasul|الرسول النبي"),
    ("Ummi / Ummiyyin", r"أمي|أميين|الأميين|ummi"),
    ("Hadith", r"hadith|حديث"),
    ("Hikma", r"حكمة|hikma"),
    ("Bashar / Insan / Ins", r"بشر|إنسان"),
    ("Noah / Fulk", r"نوح|فلك|Noah|Fulk"),
    ("Jinn", r"الجن|jinn|Jinn"),
    ("Qarin", r"قرين|qarin"),
    ("Ruh / Nafs", r"روح|ruh|Ruh|نفس"),
    ("Moses / servant", r"موسى|Musa|Moses|الخضر|Khidr"),
    ("Adam / Iblis", r"آدم|إبليس|Adam|Iblis"),
    ("Hypocrites / Companions", r"منافق|صحاب|Companion|Hudhayfa"),
    ("Shadow", r"الظل|ظلال|shadow|Shadow"),
    ("Umrah / Hajj", r"العمرة|اعتمر|الحج\b|Umrah|Hajj|pilgrimage"),
]


def read(path):
    return path.read_text(encoding="utf-8")


def capture_files():
    names = []
    for p in sorted(REPO.glob("*.md")):
        if re.search(r"TADABBUR|HADITH_EVIDENCE", p.name) and p.name not in META:
            names.append(p.name)
    return names


def kind(name):
    if "INDEX" in name:
        return "index"
    if "METHOD" in name or "TOPIC_LEARNINGS" in name:
        return "method"
    if "SESSION" in name or "LEDGER" in name:
        return "session"
    return "research"


def date_of(name):
    found = re.findall(r"\d{4}-\d{2}-\d{2}", name)
    return found[-1] if found else "?"


def indexed_in(name, texts):
    return [i.replace("ARGO_TADABBUR_CAPTURE_INDEX_", "").replace(".md", "") for i, t in texts.items() if name in t]


def check():
    fails, warns = [], []
    names = capture_files()
    texts = {n: read(REPO / n) for n in names}
    idx_texts = {i: texts[i] for i in INDEXES if i in texts}
    registry_text = read(REPO / REGISTRY) if (REPO / REGISTRY).exists() else ""
    for md in sorted(REPO.glob("*.md")):
        if re.search(r"^(<{7}|>{7})", read(md), re.M):
            fails.append(f"conflict marker in {md.name}")
    for n in names:
        t = texts[n]
        if kind(n) == "index":
            continue
        if not re.search(r"^Status:", t, re.M):
            fails.append(f"{n}: no 'Status:' line")
        if not NONCANON.search(t):
            fails.append(f"{n}: no NON-CANONICAL / NOT PROMOTED marker")
        if n not in registry_text:
            fails.append(f"{n}: missing from {REGISTRY}")
        if not indexed_in(n, idx_texts):
            fails.append(f"{n}: not mentioned by any index")
        if not re.search(r"^Branch:", t, re.M):
            warns.append(f"{n}: no 'Branch:' line")
        if not re.search(r"[Aa]uthority", t):
            warns.append(f"{n}: no authority wording")
        if not VERIFY.search(t):
            warns.append(f"{n}: no verification-status wording (treat verses as UNSPECIFIED until reviewed)")
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), "diff", "--name-only", BASE, "HEAD"],
            capture_output=True, text=True, timeout=60,
        )
        if out.returncode == 0:
            outside = [p for p in out.stdout.split() if not p.startswith("Repository/")]
            if outside:
                fails.append("paths outside Repository/ changed since base: " + ", ".join(outside[:5]))
        else:
            warns.append("could not diff against base (shallow clone or missing base commit); path-scope check skipped")
    except Exception as exc:  # advisory only
        warns.append(f"path-scope check skipped: {exc}")
    for f in fails:
        print("FAIL", f)
    for w in warns:
        print("WARN", w)
    print(f"captures checked: {len([n for n in names if kind(n) != 'index'])}; FAIL={len(fails)} WARN={len(warns)}")
    return 1 if fails else 0


def registry():
    names = capture_files()
    texts = {n: read(REPO / n) for n in names}
    idx_texts = {i: texts[i] for i in INDEXES if i in texts}
    print("# ARGO Tadabbur Capture Registry — 2026-10-01\n")
    print("Status: `USER-SCOPED / CANDIDATE REGISTRY / NOT CANONICAL / NOT PROMOTED`")
    print("Branch: `argo/tadabbur-capture-20260909`")
    print("Generated by: `Repository/TadabburTools/tadabbur_branch_check.py registry` (read-only generator; rerun after adding a capture)\n")
    print("Key = file name. Entry numbers in the indexes are historical and have collided before; do not rely on them.")
    print("`Seat` is the author label in the file name, not independent validation. Same-provider and same-Human origin applies to every row.\n")
    print("## 1. Files\n")
    print("| File | Kind | Seat label | Date | Lines | Mentioned by index | Branch line | States how verses were verified |")
    print("|---|---|---|---|---:|---|---|---|")
    for n in names:
        t = texts[n]
        ix = "(is an index)" if kind(n) == "index" else (", ".join(indexed_in(n, idx_texts)) or "NONE")
        br = "yes" if re.search(r"^Branch:", t, re.M) else "no"
        vf = "yes" if VERIFY.search(t) else "unspecified"
        print(f"| `{n}` | {kind(n)} | {n.split('_')[0]} | {date_of(n)} | {len(t.splitlines())} | {ix} | {br} | {vf} |")
    print("\nMeta files: `" + "`, `".join(META) + "`, `Repository/TadabburTools/tadabbur_branch_check.py`.\n")
    print("## 2. Topic map (keyword line counts)\n")
    print("Counts are lines matching a keyword pattern in each file (files with 3 or more). They are NOT semantic and NOT independent evidence:")
    print("a claim repeated across several files comes from the same Human conversations and same-provider assistants and counts as one line of evidence.\n")
    print("| Topic | Files (matching lines) |")
    print("|---|---|")
    for topic, pat in TOPICS:
        rx = re.compile(pat)
        rows = []
        for n in names:
            if kind(n) == "index":
                continue
            c = sum(1 for line in texts[n].splitlines() if rx.search(line))
            if c >= 3:
                rows.append((c, n))
        rows.sort(reverse=True)
        cell = "<br>".join(f"`{n.replace('.md', '')}` ({c})" for c, n in rows[:8]) or "—"
        print(f"| {topic} | {cell} |")
    print("\n## 3. How to update\n")
    print("1. Add your capture as a new uniquely named file (see the branch protocol).")
    print("2. Rerun `registry`, redirect into this file, and commit it separately.")
    print("3. Run `check`; fix every FAIL before pushing.")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        sys.exit(check())
    if cmd == "registry":
        registry()
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
