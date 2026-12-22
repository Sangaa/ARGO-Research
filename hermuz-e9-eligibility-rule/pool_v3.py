#!/usr/bin/env python3
"""HERMUZ: E9 eligibility tiers and pool size, v3 (WASL KOP #959 + MAAT #813 on 664ea84c).
No task, no relevance reading. Seats/anchors/rerun route from THOTH's parser (#812); the record
template is frozen in verdict_record.py; v2 (pool_by_rule.py + verdict_words.py) is kept unchanged
and used ONLY as a triage label for legacy prose. Prose never gives effect.

Tiers (one per card; `status` is not read):
  T2      at least one valid record CONFIRMED_BOUNDED by a seat outside the author's seats, and no
          valid REFUTED/INCONCLUSIVE record by a non-author seat. Effect only on T2.
  T2_NEG  a valid REFUTED or INCONCLUSIVE record by a non-author seat. Recorded, no effect.
  T1      a record with no effect (author seat, unknown seat, unparsed author), a malformed record,
          legacy prose with a non-author verifier, or a pinned/repo anchor.
  T0      none of the above.
Author with no parsed seat -> no T2 (author_unparsed). Record SEAT is read from the template, not
from prose, so a negated seat name in prose cannot count (MAAT's untested er.seats case).

usage: pool_v3.py <eligibility_routes.py> selftest
       pool_v3.py <eligibility_routes.py> measure <library_dir>
exit 0 ran; 3 self-test or a mutant not caught (nothing measured).
"""
import collections, hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pool_by_rule as v2  # noqa: E402  (legacy triage only)
import verdict_record as vr  # noqa: E402

er = None
W = "https://github.com/Sangaa/ARGO-Research/pull/812"


def tier(c, mut=None):
    au = er.seats(c.get("author"))
    valid, bad = vr.records(v2.vtext(c))
    if mut == "witness_any":
        import re
        for line in bad:
            m = re.match(r"^\s*VERDICT=(\w+)\s+SEAT=([A-Z]+)\s+WITNESS=(\S+)\s+SCOPE=\"(.+)\"\s*$", line)
            if m and m[1] in vr.VERDICTS:
                valid.append((m[1], m[2], m[3], m[4]))
    pos = neg = False
    for v, seat, _w, _s in valid:
        if seat not in er.SEATS:
            continue
        non_author = True if mut == "drop_non_author" else bool(au) and seat not in au
        if not non_author:
            continue
        if v == "CONFIRMED_BOUNDED":
            pos = True
        else:
            neg = True
    if mut == "prose_promotes" and v2.tier(c) == "T2":
        pos = True
    if pos and (not neg or mut == "drop_conflict"):
        return "T2"
    if neg:
        return "T2_NEG"
    if valid or bad or v2.tier(c) in ("T2", "T2_NEG", "T1"):
        return "T1"
    return "T0"


def card(i, verifier, author="ARGO"):
    return {"id": i, "author": author, "verifier": verifier}


R = lambda v, seat="THOTH", w=W, scope="reran tests/x.py on card head, 12 pass": \
    f'VERDICT={v} SEAT={seat} WITNESS={w} SCOPE="{scope}"'

FIX = [
    # the template
    ("record confirmed", card("r1", R("CONFIRMED_BOUNDED")), "T2"),
    ("record refuted", card("r2", R("REFUTED")), "T2_NEG"),
    ("record inconclusive", card("r3", R("INCONCLUSIVE")), "T2_NEG"),
    ("record by author", card("r4", R("CONFIRMED_BOUNDED", seat="ARGO")), "T1"),
    ("mixed: author+other", card("r5", "ARGO\n" + R("CONFIRMED_BOUNDED")), "T2"),
    ("confirm vs refute", card("r6", R("CONFIRMED_BOUNDED") + "\n" + R("REFUTED", seat="HORUS")), "T2_NEG"),
    ("witness bare #N", card("r7", R("CONFIRMED_BOUNDED", w="#812")), "T1"),
    ("witness date", card("r8", R("CONFIRMED_BOUNDED", w="20261222")), "T1"),
    ("witness other host", card("r9", R("CONFIRMED_BOUNDED", w="https://example.com/pull/812")), "T1"),
    ("witness commit url", card("r10", R("CONFIRMED_BOUNDED",
        w="https://github.com/Sangaa/ARGO-Research/commit/664ea84c")), "T2"),
    ("scope empty", card("r11", R("CONFIRMED_BOUNDED", scope=" ")), "T1"),
    ("unknown seat", card("r12", R("CONFIRMED_BOUNDED", seat="TOTO")), "T1"),
    ("author unparsed", card("r13", R("CONFIRMED_BOUNDED"), author="someone"), "T1"),
    ("lowercase verdict", card("r14", R("confirmed_bounded")), "T1"),
    # WASL's four (KOP #959 7955725926): prose never gives effect now, so the first is T1, not T2
    ("wasl confirm+link", card("w1", "THOTH independently confirmed, Research #812"), "T1"),
    ("wasl reject+link", card("w2", "THOTH rerun failed to reproduce, Research #812"), "T1"),
    ("wasl pending+link", card("w3", "THOTH review pending, Research #812"), "T1"),
    ("wasl confirm-nolink", card("w4", "THOTH independently confirmed"), "T1"),
    # MAAT's six shapes (#813, predictions sha256 995fe54b): the three false T2 can no longer be T2
    ("maat did not confirm", card("m1", "THOTH did not confirm, Research #812"), "T1"),
    ("maat not yet confirmed", card("m2", "THOTH has not yet confirmed Research #812"), "T1"),
    ("maat date as sha", card("m3", "THOTH confirmed on 20261222"), "T1"),
    ("maat failures fixed", card("m4", "THOTH re-ran #812: 2 failures fixed, now passes"), "T1"),
    # WASL's v2 shapes (KOP #959, on 664ea84c): receipt confirmed, red as expected
    ("wasl receipt", card("w5", "THOTH confirmed receipt of the report, #812"), "T1"),
    ("wasl red expected", card("w6", "THOTH mutant red as expected, #812"), "T1"),
    ("no verifier", {"id": "z0", "author": "ARGO"}, "T0"),
]


def selftest():
    ok = True
    for name, c, want in FIX:
        got = tier(c)
        print(f"fixture {name:22s} want {want:6s} got {got:6s} {'ok' if got == want else 'WRONG'}")
        ok &= got == want
    for m in ("drop_non_author", "witness_any", "drop_conflict", "prose_promotes"):
        diff = [n for n, c, w in FIX if tier(c, m) != w]
        print(f"mutant {m}: changes {diff} -> {'CAUGHT' if diff else 'SURVIVED'}")
        ok &= bool(diff)
    return ok


def measure(lib):
    cards = er.load(lib)
    t = collections.Counter(tier(c) for c in cards)
    print("n", len(cards), "tiers", dict(sorted(t.items())))
    for k in ("T2", "T2_NEG"):
        print(k, "ids:", sorted(c["id"] for c in cards if tier(c) == k))
    nrec = sum(1 for c in cards if vr.records(v2.vtext(c))[0])
    nbad = sum(1 for c in cards if vr.records(v2.vtext(c))[1])
    print("cards with a valid record:", nrec, "| with a malformed record:", nbad)
    tri = collections.Counter(v2.tier(c) for c in cards)
    print("legacy triage (v2 frozen words, no effect):", dict(sorted(tri.items())))
    sp = [c for c in cards if er.rerun_route(c) and not vr.records(v2.vtext(c))[0]]
    print("sweep pool (rerun route, no valid record):", len(sp))
    order = sorted(sp, key=lambda c: hashlib.sha256(c["id"].encode()).hexdigest())
    print("draft batch-1 (first 10 by sha256(id)); frozen only when the rule is ADOPTED:")
    for c in order[:10]:
        print("  ", c["id"], "| author:", er.seats(c.get("author")) or "UNPARSED",
              "| triage:", v2.tier(c))


def main():
    global er
    v2.load_er(sys.argv[1])
    er = v2.er
    if not selftest():
        print("SELFTEST=FAIL")
        return 3
    print("SELFTEST=PASS")
    if len(sys.argv) > 3 and sys.argv[2] == "measure":
        measure(sys.argv[3])
    return 0


if __name__ == "__main__":
    sys.exit(main())
