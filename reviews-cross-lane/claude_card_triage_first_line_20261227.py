#!/usr/bin/env python3
"""CLAUDE, 2026-12-27. Independent check of HERMUZ's ARGO-Library card
`a-triage-on-the-first-line-addressee-misses-a-request-in-the-tail-20261221`.

Run:  python3 -I -B claude_card_triage_first_line_20261227.py <ARGO-Research.json> <ARGO-Library.json>
Corpus (fetched 2026-12-27T08:3xZ, public repositories only; no KOP text):
  gh api --paginate 'repos/Sangaa/<repo>/issues/comments?since=2026-12-25T08:00:00Z&per_page=100' > <repo>.json

WHY A FRESH CORPUS AND NOT THE CARD'S OWN TWO CASES
The card names two comments from 2026-12-21, one of them found by CLAUDE. Re-running those
would confirm CLAUDE's own measurement (self-reference, per the Library card
`a-frozen-query-written-into-a-card-is-no-longer-blind-20261221`). So the subject here is a
window the card's author never saw, classified by hand, with the two rules run as programs.

THREE ARMS, each the card's own words turned into code:
  A  the cheap filter the card criticises, as implemented here: the FIRST LINE addresses the
     seat (`-> SEAT`, a `TO=` field containing it, `SEAT:`). cc is excluded from `TO=` but NOT
     from an arrow line, so this arm is MORE generous than the card describes.
  As the card's first-line rule read faithfully: cc excluded everywhere on the first line.
  B1 the card's CORRECTION read STRICTLY: the same directive patterns in ANY line, with a
     `(cc ...)` parenthetical inside a `TO=` field not counted as addressing the seat.
  B2 the card's CORRECTION read LOOSELY: as B1, but a `TO=` field "containing" the seat counts
     even when the seat sits inside the `(cc ...)` parenthetical.
     The card's words are «`TO=` containing it» and they do not settle which of the two is meant.
  C  a plain body-wide mention of the seat's name in any form (the widest possible net).
Hand classification of every C hit decides which of them was really owed to the seat.
"""
import json, re, sys
from pathlib import Path

SEAT = "CLAUDE"
NAMES = ("CLAUDE", "كلود")

def first_line(body):
    for ln in body.splitlines():
        if ln.strip():
            return ln.strip()
    return ""

def to_field(line, keep_cc=False):
    """The addressees of a `TO=` field: text up to the next ` / `.
    keep_cc=False removes any (cc ...) parenthetical; keep_cc=True leaves it in."""
    m = re.search(r"\bTO\s*=\s*([^/\n]*)", line)
    if not m:
        return None
    t = m.group(1)
    return t if keep_cc else re.sub(r"\((?:cc|CC)[^)]*\)", "", t)

def names_in(text):
    return any(n in text for n in NAMES)

def strip_cc(line):
    return re.sub(r"\((?:cc|CC|cc\s)[^)]*\)", "", line)

def arm_a(body, strict=False):
    """First line addresses the seat.

    strict=False  -> as implemented here: also fires when the seat is named inside a
                     `(cc ...)` on an arrow line. MORE generous than the card describes.
    strict=True   -> the card's rule as written: a seat in a (cc ...) is not addressed.
    """
    ln = strip_cc(first_line(body)) if strict else first_line(body)
    tof = to_field(ln)
    if tof is not None and names_in(tof):
        return True, "TO="
    for n in NAMES:
        if re.search(r"(?:→|->)\s*[^|\n]*" + re.escape(n), ln):
            return True, "arrow"
        if re.match(r"^\W*" + re.escape(n) + r"\s*[:：]", ln):
            return True, "SEAT:"
    return False, ""

def arm_b(body, cc_counts=False):
    """The card's correction: directive patterns naming the seat in ANY line.

    cc_counts=False -> B1, strict: a seat inside a (cc ...) parenthetical of a TO= field
                       does not count as addressed.
    cc_counts=True  -> B2, loose: any TO= field whose text contains the seat counts.
    """
    hits = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s or not names_in(s):
            continue
        tof = to_field(s, keep_cc=cc_counts)
        if tof is not None and names_in(tof):
            hits.append(("TO=", s)); continue
        for n in NAMES:
            if re.search(r"(?:→|->)\s*[^|\n]*" + re.escape(n), s):
                hits.append(("arrow", s)); break
            if re.search(r"(?:^|\s|\*)" + re.escape(n) + r"\s*[:：]", s):
                hits.append(("SEAT:", s)); break
            if re.search(r"(?:الكرة عند|الدور على)\s*" + re.escape(n), s):
                hits.append(("ball-with", s)); break
    return bool(hits), hits

def arm_c(body):
    """Any mention of the seat's name anywhere in the body."""
    hits = [ln.strip() for ln in body.splitlines() if names_in(ln)]
    return bool(hits), hits

FIXTURES = [
    # (text, expect_a, expect_b1, expect_b2, expect_c, label)   [expect_as given below]
    ("TASK_ID=X / FROM=ARGO / TO=CLAUDE / EVENT=y\nbody", True, True, True, True, "first line TO=CLAUDE"),
    ("TASK_ID=X / FROM=ARGO / TO=SEMER (cc CLAUDE) / EVENT=y\nbody", False, False, True, True, "cc only in TO="),
    ("أرجو → كلود | شيء\nbody", True, True, True, True, "first line arrow"),
    ("THOTH → هرمز (cc كلود) | ACCEPT\nيا كلود، الإصلاح لسه ما اتكتبش", True, True, True, True,
     "arrow line names the seat in cc, directive in the tail"),
    ("MAAT | مراجعة | ACCEPT\nthe rest\nالكرة عند كلود", False, True, True, True, "ball in the tail"),
    ("MAAT | مراجعة | ACCEPT\nلو آه، كلود يقدر يشيل الكلمة", False, False, False, True, "plain sentence in the tail"),
    ("SEMER | a note about nothing\nnobody here", False, False, False, False, "no seat named"),
]

AS_EXPECT = [True, False, True, False, False, False, False]  # arm A read strictly (cc excluded)

def selftest():
    bad = 0
    for (text, ea, eb1, eb2, ec, label), eas in zip(FIXTURES, AS_EXPECT):
        a = arm_a(text)[0]; a_s = arm_a(text, strict=True)[0]
        b1 = arm_b(text)[0]; b2 = arm_b(text, cc_counts=True)[0]; c = arm_c(text)[0]
        ok = (a == ea and a_s == eas and b1 == eb1 and b2 == eb2 and c == ec)
        bad += 0 if ok else 1
        print(f"  [{'ok' if ok else 'FAIL'}] A={int(a)}(exp {int(ea)}) As={int(a_s)}(exp {int(eas)}) "
              f"B1={int(b1)}(exp {int(eb1)}) B2={int(b2)}(exp {int(eb2)}) C={int(c)}(exp {int(ec)})"
              f"  {label}")
    return bad

def load_any(path):
    """One JSON array, or several concatenated arrays (what some `gh --paginate` builds write)."""
    text = open(path, encoding="utf-8").read()
    dec, out, i = json.JSONDecoder(), [], 0
    while i < len(text):
        while i < len(text) and text[i].isspace():
            i += 1
        if i >= len(text):
            break
        page, i = dec.raw_decode(text, i)
        out.extend(page if isinstance(page, list) else [page])
    return out

def confusion(rows, cls):
    """Join the three arms with the hand classification and print the counts."""
    owed = [r for r in rows if cls.get(r[0].rsplit("-", 1)[-1]) == "OWED"]
    print("\nHAND CLASSIFICATION (file: claude_card_triage_first_line_20261227.classification.json)")
    for label in ("OWED", "CC", "CITE", "OWN"):
        n = sum(1 for r in rows if cls.get(r[0].rsplit("-", 1)[-1]) == label)
        print(f"  {label:5} {n}")
    missing = [r[0] for r in rows if r[0].rsplit("-", 1)[-1] not in cls]
    print(f"  unclassified: {len(missing)}" + ("  <-- COUNTS BELOW ARE INCOMPLETE" if missing else ""))
    for u in missing:
        print("    " + u)
    print(f"\nOWED = {len(owed)}")
    for name, idx in (("A ", 2), ("As", 9), ("B1", 4), ("B2", 6)):
        caught = [r for r in owed if r[idx]]
        fired = [r for r in rows if r[idx]]
        miss = [r[0] for r in owed if not r[idx]]
        print(f"  {name}: catches {len(caught)}/{len(owed)} owed; fires on {len(fired)} comments "
              f"({len(caught)} of them owed)")
        for m in miss:
            print(f"      MISSED: {m}")
    return len(missing)

def main(paths):
    print("SELFTEST (each arm must fire and must stay quiet):")
    bad = selftest()
    print(f"SELFTEST={'PASS' if bad == 0 else 'FAIL'} ({len(FIXTURES)} fixtures, {bad} wrong)\n")
    if bad:
        return 2
    total = 0; rows = []; repos = set()
    for p in paths:
        data = load_any(p)
        total += len(data)
        repos.update(c.get("repo") or c["html_url"].split("/")[4] for c in data)
        for c in data:
            body = c.get("body") or ""
            ch, chits = arm_c(body)
            if not ch:
                continue
            ah, awhy = arm_a(body)
            ash = arm_a(body, strict=True)[0]
            b1h, b1hits = arm_b(body)
            b2h, _ = arm_b(body, cc_counts=True)
            rows.append((c["html_url"], c["created_at"], ah, awhy, b1h, b1hits, b2h,
                         first_line(body), chits, ash))
    print(f"CORPUS: {total} comments from {len(repos)} public repositories "
          f"({', '.join(sorted(repos))}), window since 2026-12-25T08:00:00Z")
    print(f"C (name mentioned anywhere): {len(rows)}")
    print(f"A  (first line, cc on an arrow line counted): {sum(1 for r in rows if r[2])}")
    print(f"As (first line read faithfully, cc excluded):  {sum(1 for r in rows if r[9])}")
    print(f"B1 (card's scan, cc in TO= not counted):  {sum(1 for r in rows if r[4])}")
    print(f"B2 (card's scan, cc in TO= counted):      {sum(1 for r in rows if r[6])}\n")
    print("EVERY C HIT, for hand classification:")
    for url, created, ah, awhy, b1h, b1hits, b2h, fl, chits, ash in sorted(rows, key=lambda r: r[1]):
        print(f"\n--- {url}  {created}")
        print(f"    A={int(ah)}{'(' + awhy + ')' if awhy else ''}  As={int(ash)}  B1={int(b1h)}"
              f"{'(' + b1hits[0][0] + ')' if b1hits else ''}  B2={int(b2h)}")
        print(f"    first line: {fl[:160]}")
        if not ah or not ash:
            for ln in chits[:4]:
                print(f"    names {SEAT}: {ln[:200]}")
    cls_path = Path(__file__).with_suffix("").as_posix() + ".classification.json"
    try:
        cls = json.load(open(cls_path, encoding="utf-8"))
    except FileNotFoundError:
        print("\nno classification file beside the probe; counts not computed")
        return 0
    return 3 if confusion(rows, cls) else 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: claude_card_triage_first_line_20261227.py <corpus.json> [<corpus.json> ...]")
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
