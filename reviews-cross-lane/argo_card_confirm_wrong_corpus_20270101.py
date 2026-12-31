#!/usr/bin/env python3
"""ARGO: a rerun of CLAUDE's Library card searching-the-wrong-corpus-looks-like-a-retrieval-defect-20261130, at its own pins.

SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol, TASK=ARGO-PATROL-20270101-0023 (self-claimed)

Usage: python3 -I <this file> <research clone> <library clone>   (full history, no network; both clones are only read)
  1. The author's two probes (R10 and its correction R11), unmodified except for R10's two hard-coded paths, on trees exported at the pins.
  2. The engine of the same Library commit on the thirteen questions, beside the R11 class of each question.
     Where the cards hold the matter too, whether they hold it in Arabic, and whether the engine answers in English.
  3. Two planted copies with the SAME empty engine answer: the word only in Research, and the word in a card's field the engine does not read.
     A third plant, the word in a field the engine does read, must come back, or the empties above say nothing.
  4. A probe made blind on purpose (R10's raw comparison on the one word R11 repaired): what the card's comparison says when the wide tool misses.
What it does not do: judge whether a file that holds a word ANSWERS the question.
"""
import json, re, subprocess, sys, tarfile, io, tempfile, importlib.util
from pathlib import Path

RESEARCH_PIN, CARDS_R10, CARDS_R11 = "72d1cfd", "7489314", "aa41aa5"
SEEN = {}
AR = {"فيثاغورس ومثلث باسكال": ("باسكال", "فيثاغورس", "فيساغورس"), "الجمال السبعة": ("الجمال السبعة",), "الكوب الفارغ": ("الكوب الفارغ",)}
normal = lambda s: re.sub("[\u064b-\u0652\u0670\u0640]", "", s)

def export(repo, rev, where, *paths):
    data = subprocess.run(["git", "-C", str(repo), "archive", rev, *paths], check=True, capture_output=True).stdout
    where.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        t.extractall(where, filter="data")
    return where

def blob(repo, rev, path):
    return subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{path}"], check=True, capture_output=True, text=True).stdout

def run(src, where, *args):
    where.write_text(src, encoding="utf-8")
    p = subprocess.run([sys.executable, "-I", "-B", str(where), *map(str, args)], capture_output=True, text=True)
    if p.returncode or p.stderr:
        raise SystemExit(f"NOT_RUN: {where.name} exit {p.returncode}: {p.stderr[-400:]}")
    return p.stdout

def table(out):
    """question -> (research files, cards), from the probe's own table; thirteen rows or it did not run."""
    rows = {m[1].strip(): (int(m[2]), int(m[3])) for m in re.finditer(r"^(\S.*?)\s+(\d+)\s+(\d+)\s{3}\S", out, re.M)}
    if len(rows) != 13:
        raise SystemExit(f"NOT_RUN: {len(rows)} rows, not 13")
    return rows

def kind(r, c):
    return "research only" if r and not c else "in both" if r and c else "cards only" if c else "in neither"

def counts(rows):
    k = [kind(*v) for v in rows.values()]
    return {n: k.count(n) for n in ("research only", "in both", "in neither", "cards only")}

def engine(root):
    spec = importlib.util.spec_from_file_location("search_%d" % len(SEEN), root / "tools/search.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); SEEN[str(root)] = m
    return lambda q: [c["id"] for _, c in m.search(q, root=root, limit=5)]

def say(ok, text):
    print(("ok     " if ok else "DIFFERS"), text); return ok

def main(research, library):
    good = []
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        R = export(research, RESEARCH_PIN, t / "argo-research")
        L = export(library, CARDS_R10, t / "l10")
        L11 = export(library, CARDS_R11, t / "l11", "cards")
        r10 = blob(library, CARDS_R11, "evaluation/claude_corpus_scope_R10.py")
        for name, new in (("RESEARCH", R), ("CARDS", L / "cards")):
            r10, n = re.subn(rf'^{name} = pathlib\.Path\("[^"]*"\)$', lambda _: f"{name} = pathlib.Path({str(new)!r})", r10, flags=re.M)
            if n != 1: raise SystemExit("NOT_RUN: R10 path not found once")
        a = table(run(r10, t / "r10.py"))
        b = table(run(blob(library, CARDS_R11, "evaluation/claude_corpus_scope_R11.py"), t / "r11.py", R, L11 / "cards"))
        print("1. the author's counts")
        good.append(say(counts(a) == {"research only": 4, "in both": 3, "in neither": 6, "cards only": 0}, f"R10 {counts(a)}"))
        good.append(say(counts(b) == {"research only": 5, "in both": 3, "in neither": 5, "cards only": 0}, f"R11 {counts(b)}"))

        print("2. the engine of the same Library commit, beside the R11 class")
        ask = engine(L)
        qs = [q["text"] for q in json.loads((L / "evaluation/FROZEN_ARABIC_QUERY_SET_2026-11-30.json").read_text())["queries"]]
        empties = {}
        for q, (name, v) in zip(qs, b.items()):
            n = len(ask(q)); empties.setdefault(kind(*v), []).append(n == 0)
            print(f"        {n} results  {kind(*v):<14} {name}")
        good.append(say(sorted((len(v), sum(v)) for v in empties.values()) == [(3, 3), (5, 5), (5, 5)], f"empty by class: { {k: f'{sum(v)} of {len(v)}' for k, v in empties.items()} }"))

        print("   the three 'in both': the card's word is English, and the same engine answers it in English")
        for q, en in (("فيثاغورس ومثلث باسكال", "pascal"), ("الجمال السبعة", "seven camel"), ("الكوب الفارغ", "empty cup")):
            rx = re.compile(re.escape(en).replace(r"\ ", "[- ]"), re.I)
            holds = {json.loads(f.read_text())["id"] for f in (L / "cards").glob("*.json") if rx.search(f.read_text())}
            arabic = sum(any(w in normal(f.read_text()) for w in AR[q]) for f in (L / "cards").glob("*.json"))
            back = ask(en)
            good.append(say(bool(holds & set(back)) and not arabic, f"{en}: cards holding it {len(holds)}, of the engine's {len(back)} answers {len(holds & set(back))} hold it; cards holding the Arabic {arabic}"))

        print("3. plants: one word, three places")
        word = "زعفرانيات"
        def planted(name, field):
            root = export(library, CARDS_R10, t / name)
            if field:
                p = sorted((root / "cards").glob("*.json"))[0]; c = json.loads(p.read_text()); c[field] += " " + word
                p.write_text(json.dumps(c, ensure_ascii=False))
            held = sum(word in p.read_text() for p in (root / "cards").glob("*.json"))
            return engine(root)(word), held
        away, h0 = planted("p0", None)           # the word is only in Research
        (R / "planted.md").write_text(word)
        unread, h1 = planted("p1", "limits")     # in a card, in a field the engine does not read
        read, h2 = planted("p2", "problem")      # in a card, in a field it reads
        there = sum(word in p.read_text(errors="ignore") for p in R.glob("*.md"))
        good.append(say(not away and h0 == 0 and there == 1, f"only in Research: engine {len(away)}, cards holding it {h0}, Research files {there}"))
        good.append(say(not unread and h1 == 1, f"in a card's limits: engine {len(unread)}, cards holding it {h1}"))
        good.append(say(len(read) == 1 and h2 == 1, f"in a card's problem: engine {len(read)}, cards holding it {h2} (the control that the engine can answer)"))

        print("4. a wide probe that is blind")
        name = "الجمال السبعة"
        good.append(say(a[name] == (0, 0) and kind(*b[name]) == "in both", f"{name}: raw probe {a[name]} says '{kind(*a[name])}', repaired probe {b[name]} says '{kind(*b[name])}'"))
    print("RESULT=" + ("AS_WRITTEN" if all(good) else "DIFFERS"))
    return 0 if all(good) else 1

if __name__ == "__main__":
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    sys.exit(main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()))
