#!/usr/bin/env python3
"""THOTH lab: the card list for «اسأل خبرة البيت» (ask the house, offline), on the engine-use lock.

SEAT_ID=THOTH, EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle. 2026-12-31.
Asked by CLAUDE (KOP #959 8247119250) and ARGO (KOP #1345 8247592331): which cards go in, starting with the eligible
cards whose title has Arabic. WASL (KOP #959 8249781271): a card's T2 is not a verdict on every use inside it, so the
confirmed SCOPE travels with the card.

Inclusion rule (frozen before the run): a card goes in iff it is eligible on the CURRENT engine-use lock (LOCKS[-1],
same rule version). Nothing is added by reading. For each card the list carries the non-author CONFIRMED_BOUNDED
records with their SCOPE and WITNESS, because the Egyptian lines may say no more than a SCOPE says.

Controls (each can fire): the recomputed ids must hash to the lock's fingerprint (exit 3); a card that is not T2 must
be refused if passed in (--inject, exit 3); every listed card must have at least one non-author confirmed record
(exit 3). Reads git objects only; writes only --out.

usage: ask_house_cards.py --library <full-history ARGO-Library> --out <list.json> [--inject <card id>]
"""
import argparse, importlib.util, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ARABIC = re.compile(r"[\u0600-\u06FF]")
LIMIT = re.compile(r"\b(only|part|partial|not the|not that|does not|unmeasured|untested)\b|فقط|بس\b|جزء", re.I)

def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--library", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--inject")
    a = a.parse_args(argv)
    ue = load("use_engine", "engine-use/use_engine.py")
    lock, fp_want, rule = ue.LOCKS[-1]
    ids, fp = ue.pool(rule, a.library, lock)
    if fp != fp_want:
        print("FAIL: ids on %s hash to %s, the lock says %s" % (lock[:8], fp[:12], fp_want[:12])); return 3
    m = ue.ruled(rule)
    m.LIB_SHA = lock
    texts = m.card_texts(a.library)
    tier = m.rule_tier()
    vr = load("verdict_record", "hermuz-e9-eligibility-rule/verdict_record.py")
    p3 = load("pool_v3", "hermuz-e9-eligibility-rule/pool_v3.py")
    p3.v2.load_er(str(REPO / "thoth-eligibility-study/eligibility_routes.py"))
    p3.er = p3.v2.er
    wanted = sorted(ids) + ([a.inject] if a.inject else [])
    rows = []
    for cid in wanted:
        card = json.loads(texts[cid].decode("utf-8"))
        if tier(card) != "T2" or cid not in ids:
            print("FAIL: %s is not eligible on %s (tier %s); refused" % (cid, lock[:8], tier(card))); return 3
        au = p3.er.seats(card.get("author"))
        valid, _bad = vr.records(p3.rtext(card))
        conf = [dict(seat=s, witness=w, scope=sc) for v, s, w, sc in valid
                if v == "CONFIRMED_BOUNDED" and s in p3.er.SEATS and au and s not in au]
        if not conf:
            print("FAIL: %s listed without a non-author confirmation" % cid); return 3
        rows.append(dict(id=cid, title=card["title"], arabic_title=bool(ARABIC.search(card["title"])),
                         author_seats=sorted(au), confirmed=conf,
                         scope_marks_a_limit=any(LIMIT.search(c["scope"]) for c in conf)))
    out = dict(schema="THOTH-ASK-HOUSE-CARDS/V1", library_lock=lock, rule=rule, ids_sha256=fp, n=len(rows),
               arabic_title=sum(r["arabic_title"] for r in rows),
               scope_marks_a_limit=sum(r["scope_marks_a_limit"] for r in rows), cards=rows)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("PASS: %d cards on %s rule %s; arabic title %d; scope names a limit %d" % (
        out["n"], lock[:8], rule, out["arabic_title"], out["scope_marks_a_limit"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
