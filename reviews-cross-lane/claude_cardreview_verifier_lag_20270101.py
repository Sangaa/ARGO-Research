#!/usr/bin/env python3
"""CLAUDE: independent check of MAAT's card
a-cards-empty-verifier-field-does-not-mean-nobody-confirmed-it-20261227.

The card says: a card's empty `verifier` field does not mean nobody confirmed it, because the
field is written only by the card's author while a non-author's verdict first lands somewhere
else. Its own LIMITS say how many cards sit in that lag is UNAVAILABLE. This probe measures it
on the live corpus, and then attacks the card's CORRECTION, which prescribes reading three
channels and counting a card unconfirmed only if all three are empty.

PREDICTIONS, frozen before the first run (2027-01-01):
  P1 the frozen reader reproduces at the live Library HEAD: SELFTEST=PASS and the sweep pool is
     non-empty. (control: if this fails nothing below is measured)
  P2 ARM B finds at least one and at most ~8 pool cards whose confirmation text sits outside the
     card file. I expect few, because most verdicts are copied into the field within a day.
     (Written before the run. B1 returned 29, so the loose proxy is far above the prediction;
     B2 was added after that first run to separate a record from a passing mention, and its
     result is reported as the measurement. The prediction is kept as written and scored
     against B2, with the B1 overshoot named as a defect of my first operational definition.)
  P3 ARM D(i): an invented card id gives zero tree hits. ARM D(ii): a card already in tier T2 is
     not in the sweep pool. Without these two, a hit in ARM B proves nothing.
  P4 ARM C: for at least one ARM B card, the confirmation is a FILE merged into a repository tree
     and is reachable by none of the card's three channels as written. That would make the
     channel set incomplete, not wrong: the fourth channel is the repository tree itself.
     I am least sure of P4; the card's own failure case was found by a PR search, so the PR may
     carry the card's words and channel 2 may reach every case.
  P5 (added with ARM F, after P1-P4 were written and before ARM F was run) a real confirmation
     comment of 2026-12-31 holds the words CONFIRMED_BOUNDED but no line the frozen reader can
     read, so "ask the author to copy the line" has no line to copy; and a second, known-positive
     comment of the same day reads as exactly one valid record, so a zero is the comment and not
     the reader.

Exit: 0 ran, 2 input refused (nothing measured), 3 a control failed (nothing measured).

usage: python3 -I -B claude_cardreview_verifier_lag_20270101.py <library_dir> <research_dir>
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULE = os.path.join(os.path.dirname(HERE), "hermuz-e9-eligibility-rule")
STUDY = os.path.join(os.path.dirname(HERE), "thoth-eligibility-study")
CARD = "a-cards-empty-verifier-field-does-not-mean-nobody-confirmed-it-20261227"
INVENTED = "a-card-that-was-never-written-about-anything-at-all-20990101"


def head(d):
    return subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


SELF = "claude_cardreview_verifier_lag_20270101"


def tree_hits(root, needle, skip_dirs):
    """Every tracked-looking text file under root, outside skip_dirs, that holds needle.

    This probe and its own log are excluded: on the first run the invented-id control went red
    because the control string is written in this file, which sits inside the research tree
    (Library card a-corpus-count-taken-on-the-working-tree-counts-the-probe-you-just-wrote-20261223).
    """
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != ".git" and os.path.join(dp, d) not in skip_dirs]
        if any(dp == s or dp.startswith(s + os.sep) for s in skip_dirs):
            continue
        for fn in fns:
            if SELF in fn:
                continue
            p = os.path.join(dp, fn)
            try:
                t = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if needle in t:
                out.append((p, t))
    return out


def main():
    if len(sys.argv) != 3:
        print("REFUSED: need <library_dir> <research_dir>")
        return 2
    lib, res = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    for d in (lib, res):
        if not os.path.isdir(os.path.join(d, ".git")):
            print("REFUSED: %s is not a git checkout" % d)
            return 2
    if not os.path.isdir(os.path.join(lib, "cards")):
        print("REFUSED: no cards/ in library")
        return 2

    sys.path.insert(0, RULE)
    import pool_v3, verdict_record as vr  # noqa: E402
    import importlib.util as _iu  # noqa: E402
    _spec = _iu.spec_from_file_location("eligibility_routes",
                                       os.path.join(STUDY, "eligibility_routes.py"))
    _er = _iu.module_from_spec(_spec)
    _spec.loader.exec_module(_er)
    pool_v3.er = _er
    import pool_by_rule as _v2  # noqa: E402  (legacy triage, same module pool_v3 uses)
    _v2.er = _er

    lib_head, res_head = head(lib), head(res)
    print("library HEAD %s" % lib_head)
    print("research HEAD %s" % res_head)

    cards = {}
    for fn in sorted(os.listdir(os.path.join(lib, "cards"))):
        if not fn.endswith(".json"):
            continue
        c = json.load(open(os.path.join(lib, "cards", fn), encoding="utf-8"))
        cards[c.get("id") or fn[:-5]] = c
    print("cards %d" % len(cards))

    tiers = {i: pool_v3.tier(c) for i, c in cards.items()}
    pool = sorted(i for i, c in cards.items() if pool_v3.in_sweep(c))
    print("ARM A  tiers %s" % json.dumps(
        {t: sum(1 for v in tiers.values() if v == t) for t in sorted(set(tiers.values()))}))
    print("ARM A  sweep pool %d" % len(pool))
    if not pool:
        print("CONTROL FAILED: empty sweep pool, nothing to measure")
        return 3

    skip_lib = {os.path.join(lib, "cards")}
    skip_res = set()

    # ARM D(i): the grep must not match everything.
    neg = tree_hits(lib, INVENTED, skip_lib) + tree_hits(res, INVENTED, skip_res)
    print("ARM D1 invented id tree hits: %d (want 0)" % len(neg))
    if neg:
        print("CONTROL FAILED: the invented id is present; the grep matches too much")
        return 3

    # ARM D(ii): a card with a non-author CONFIRMED_BOUNDED in its own field is out of the pool.
    t2 = [i for i, t in tiers.items() if t == "T2"]
    leaked = [i for i in t2 if i in pool]
    print("ARM D2 T2 cards %d, of them in the sweep pool: %d (want 0)" % (len(t2), len(leaked)))
    if leaked:
        print("CONTROL FAILED: %s" % leaked[:3])
        return 3

    # ARM B: a confirmation-looking text outside the card file, for a pool card.
    print("ARM B  scanning %d pool cards over two trees" % len(pool))
    cand = []
    for i in pool:
        hits = []
        for root, skip in ((lib, skip_lib), (res, skip_res)):
            for p, t in tree_hits(root, i, skip):
                if "CONFIRMED_BOUNDED" not in t:
                    continue
                # the nearest CONFIRMED_BOUNDED line to a line naming the card
                lines = t.splitlines()
                idx = [n for n, ln in enumerate(lines) if i in ln]
                conf = [n for n, ln in enumerate(lines) if "CONFIRMED_BOUNDED" in ln]
                if not idx or not conf:
                    continue
                near = min(abs(a - b) for a in idx for b in conf)
                hits.append((os.path.relpath(p, os.path.dirname(root)), near,
                             lines[min(conf, key=lambda n: min(abs(n - a) for a in idx))][:220]))
        if hits:
            cand.append((i, sorted(hits, key=lambda h: h[1])))
    print("ARM B  pool cards with a CONFIRMED_BOUNDED in a file naming them: %d" % len(cand))
    for i, hits in cand:
        print("  %s | tier %s | author %s" % (i, tiers[i], str(cards[i].get("author"))[:40]))
        for p, near, line in hits[:3]:
            print("      %s  (%d lines away)  %s" % (p, near, line))

    # ARM B2: the tight definition. A review record is a file under a reviews/evaluation
    # directory that names the card AND holds a line matching the frozen verdict template
    # (verdict_record), CONFIRMED_BOUNDED, by a seat that is not one of the card's author seats.
    # B1 above is an upper bound only: "CONFIRMED_BOUNDED somewhere in a file that names the
    # card" also matches an engine-use record whose prose happens to use the word, and a
    # research index 88,000 lines away. B1 is BOUNDED_PROXY; B2 is MEASURED.
    REVDIR = ("evaluation", "reviews", "reviews-cross-lane")
    print("ARM B2 tight: a template record, CONFIRMED_BOUNDED, non-author seat, in a review file")
    tight = []
    for i, hits in cand:
        au = pool_v3.er.seats(cards[i].get("author"))
        rows = []
        for root, skip in ((lib, skip_lib), (res, skip_res)):
            for p, t in tree_hits(root, i, skip):
                rel = os.path.relpath(p, root)
                if rel.split(os.sep)[0] not in REVDIR:
                    continue
                valid, _bad = vr.records(t)
                for v, seat, w, sc in valid:
                    if v != "CONFIRMED_BOUNDED" or seat not in pool_v3.er.SEATS:
                        continue
                    if au and seat in au:
                        continue
                    rows.append((os.path.relpath(p, os.path.dirname(root)), seat, w))
        if rows:
            tight.append((i, rows))
    print("ARM B2 cards: %d of %d pool cards (%d were B1 candidates)"
          % (len(tight), len(pool), len(cand)))
    for i, rows in tight:
        print("  %s | author seats %s" % (i, sorted(pool_v3.er.seats(cards[i].get("author")) or [])))
        for rel, seat, w in rows:
            print("      %s | SEAT=%s | WITNESS=%s" % (rel, seat, w))

    # ARM E: the consumer. Every ARM B card is still in the pool, so the engine will not
    # surface it: the lag is not only a bookkeeping gap, it reaches the eligibility reader.
    print("ARM E  every ARM B1 card still in_sweep at this HEAD: %s"
          % all(pool_v3.in_sweep(cards[i]) for i, _ in cand))
    print("ARM E  every ARM B2 card still in_sweep at this HEAD: %s"
          % all(pool_v3.in_sweep(cards[i]) for i, _ in tight))

    # ARM C prep: the card's channel 1 for each candidate, read here. Channels 2 and 3 are
    # network reads and are run beside this probe; their results are recorded in the review.
    print("ARM C1 verifier field of each ARM B card (channel 1 of the card's three):")
    for i, _ in cand:
        v = cards[i].get("verifier")
        valid, bad = vr.records(pool_v3.rtext(cards[i]))
        print("  %s | verifier=%s | valid records %d | malformed %d"
              % (i, json.dumps(v, ensure_ascii=False)[:60], len(valid), len(bad)))
    # ARM F: the live case, in the channel the card's correction does reach (comments), and the
    # second lag stacked on the card's. MAAT's confirmation of
    # a-safeguard-keyed-to-the-error-channel-is-blind-to-the-silent-miss-20261223 sits on
    # ARGO-Library PR #337 (comment 8267122847, 2026-12-31) while the card's verifier is still
    # empty at this HEAD. The card says the useful move is to ask the author to copy the line.
    # This arm asks whether there is a line to copy: it runs the frozen reader over the comment.
    # Known-positive beside it: ARGO's verdict comment on Research #130 (8266915664), which the
    # reader must read as exactly one valid record, so a zero here is the comment and not the
    # reader.
    print("ARM F  the frozen reader over two real confirmation comments")
    okF = True
    for name, fn, want in (
            ("MAAT, ARGO-Library PR #337, 2026-12-31 (the case)",
             SELF + ".comment_library_337.txt", 0),
            ("ARGO, ARGO-Research #130, 2026-12-31 (known-positive)",
             SELF + ".comment_research_130.txt", 1)):
        fp = os.path.join(HERE, fn)
        if not os.path.exists(fp):
            print("  MISSING evidence file %s" % fn)
            okF = False
            continue
        t = open(fp, encoding="utf-8").read()
        valid, bad = vr.records(t)
        print("  %s | valid %d (want %d) | malformed %d | holds CONFIRMED_BOUNDED %s"
              % (name, len(valid), want, len(bad), "CONFIRMED_BOUNDED" in t))
        okF = okF and len(valid) == want and "CONFIRMED_BOUNDED" in t
    print("ARM F  as predicted: %s" % okF)
    if not okF:
        print("CONTROL FAILED: the known-positive comment did not read as one record")
        return 3
    card_row = cards.get(
        "a-safeguard-keyed-to-the-error-channel-is-blind-to-the-silent-miss-20261223")
    print("ARM F  that card's verifier at this library HEAD: %s | in sweep pool: %s"
          % (json.dumps(card_row.get("verifier"), ensure_ascii=False) if card_row else "ABSENT",
             pool_v3.in_sweep(card_row) if card_row else "ABSENT"))

    print("RESULT=RAN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
