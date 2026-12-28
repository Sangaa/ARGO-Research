#!/usr/bin/env python3
"""CLAUDE 2026-12-28 — eligible, chosen, judged: three different things in the use records.

The ChatGPT seat on CLAUDE's chair asked one question (KOP #1325, 2026-12-28): for a card X on
a lock a real use ran against, did X ever come OUT to the asking seat as the card the engine
chose, and did that seat record a judgement on it? Or did X only ever count as an eligible
member? Its point: a card can be read by the engine's own verification and corpus steps without
ever entering the candidate window, so `read` is not the line anyone cares about, and the 49/50
eligibility numbers measure membership, not selection.

This probe answers it from the records that already exist. It calls no engine and adds no field.
For every record under `engine-use/uses/*.json` it separates:

  CHOSEN   a card id at `trail.steps[n].card` -- the engine picked it and printed it to the seat
  JUDGED   that same step carries a non-empty `look` (the seat's own verdict on what it read)
  NAMED_INELIGIBLE  an id the use surfaced and could not have. TWO sources, unioned per record:
                    `ideas_not_eligible`, and `refused[].ideas` for a question the engine refused
                    (`use_engine.py` unions both when it validates `--helped`, so a nomination
                    list built on the first alone understates the ask -- Codex review on #995).

The candidate window (`ask_look.searched[n].considered`) is NOT read here: the ordinary use
record does not keep it, so for these records that part of the question is UNKNOWN and is
reported as such rather than reconstructed by re-running anything.

With a Library clone it also reports, for each chosen card, its `author` and whether it carries
a `verifier` line today, so the list of cards a real use put in front of a seat who did not
write them, and that nobody has confirmed, can be read off instead of guessed.

usage: claude_chosen_vs_eligible_20261228.py <research-root> [<library-root>]
A card's `verifier` may be a string OR a list of records: `pool_v3.rtext` reads both, so this
probe normalises the same way instead of calling a string method on a list.

exit 0 ran; 2 nothing was scanned -- no record files, or none that could be read (UNVERIFIED, not
     an answer); 4 input refused.
"""
import json, os, sys
from collections import OrderedDict


def refuse(msg):
    print("INPUT_REFUSED: %s ; NOT MEASURED" % msg)
    sys.exit(4)


def verdict_text(card):
    """The verifier as the frozen reader sees it: a list gives one record per item (pool_v3.rtext)."""
    v = card.get("verifier")
    if isinstance(v, list):
        return "\n".join(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in v).strip()
    return (v or "").strip() if isinstance(v, str) else ("" if v is None else json.dumps(v, ensure_ascii=False).strip())


def has_verdict(card):
    return bool(verdict_text(card))


def main():
    if len(sys.argv) not in (2, 3):
        refuse("usage: <research-root> [library-root]")
    root = sys.argv[1]
    uses = os.path.join(root, "engine-use", "uses")
    if not os.path.isdir(uses):
        refuse("no engine-use/uses under %s" % root)
    lib = sys.argv[2] if len(sys.argv) == 3 else None
    cards_dir = os.path.join(lib, "cards") if lib else None
    if cards_dir and not os.path.isdir(cards_dir):
        refuse("no cards/ under %s" % lib)

    names = sorted(f for f in os.listdir(uses) if f.endswith(".json"))
    if not names:
        print("NOTHING_SCANNED: no *.json under engine-use/uses ; UNVERIFIED")
        sys.exit(2)

    chosen = OrderedDict()      # card id -> list of (record, seat, look)
    ineligible = OrderedDict()  # card id -> list of records
    per_record = []
    bad = []
    for name in names:
        try:
            d = json.load(open(os.path.join(uses, name), encoding="utf-8"))
        except Exception as exc:
            bad.append("%s (%s)" % (name, type(exc).__name__))
            continue
        seat = (d.get("trail") or {}).get("by") or "?"
        steps = (d.get("trail") or {}).get("steps") or []
        rec_chosen, rec_judged = [], 0
        for st in steps:
            cid = st.get("card")
            if not cid:
                continue
            rec_chosen.append(cid)
            look = (st.get("look") or "").strip()
            if look:
                rec_judged += 1
            chosen.setdefault(cid, []).append((name, seat, look or "-"))
        named = list(d.get("ideas_not_eligible") or [])
        from_refused = [c for q in (d.get("refused") or []) for c in (q.get("ideas") or [])]
        union, seen_here = [], set()
        for cid in named + from_refused:
            if cid not in seen_here:
                seen_here.add(cid); union.append(cid)
        for cid in union:
            ineligible.setdefault(cid, []).append(name)
        per_record.append((name, seat, len(steps), len(rec_chosen), rec_judged,
                           len(named), len(from_refused), len(union), d.get("outcome")))

    print("records scanned: %d of %d *.json in engine-use/uses%s"
          % (len(per_record), len(names), ("  (unreadable: %s)" % ", ".join(bad)) if bad else ""))
    if not per_record:
        # Files existed and none could be read: nothing was measured, and the empty report that
        # would follow reads exactly like an empty backlog (Codex review on #995).
        print("NOTHING_SCANNED: %d record file(s) present, none readable ; UNVERIFIED" % len(names))
        sys.exit(2)
    print()
    print("%-52s %-7s %5s %6s %6s %6s %7s %6s  %s"
          % ("record", "seat", "steps", "chosen", "judged", "inelig", "refused", "union", "outcome"))
    for name, seat, nst, nch, nj, nie, nref, nun, out in per_record:
        print("%-52s %-7s %5d %6d %6d %6d %7d %6d  %s"
              % (name[:52], seat, nst, nch, nj, nie, nref, nun, out))
    print()
    print("distinct cards CHOSEN by the engine and printed to a seat: %d" % len(chosen))
    print("distinct cards JUDGED (the choosing step carries a look):  %d"
          % len({c for c, rows in chosen.items() if any(l != "-" for _, _, l in rows)}))
    print("distinct ids NAMED_INELIGIBLE by a use (both sources):      %d" % len(ineligible))
    both = [c for c in chosen if c in ineligible]
    print("ids in both lists (chosen somewhere, ineligible elsewhere): %d  %s" % (len(both), both))
    print("candidate window (ask_look considered): UNKNOWN for every record -- the ordinary use")
    print("   record does not keep it; nothing here re-ran a search to reconstruct one.")
    print()

    if not cards_dir:
        print("no library given: author and verifier columns skipped")
        return
    print("%-72s %-28s %-10s %s" % ("chosen card", "author seat (library today)", "verifier?", "chosen by"))
    for cid, rows in chosen.items():
        p = os.path.join(cards_dir, cid + ".json")
        if os.path.exists(p):
            c = json.load(open(p, encoding="utf-8"))
            author = (c.get("author") or "?").split("(")[0].strip()[:28]
            ver = "yes" if has_verdict(c) else "NO"
        else:
            author, ver = "<not in this library>", "?"
        seats = sorted({s for _, s, _ in rows})
        looks = sorted({l for _, _, l in rows})
        print("%-72s %-28s %-10s %s  looks=%s" % (cid[:72], author, ver, ",".join(seats), ",".join(looks)))
    print()
    print("CHOSEN AND STILL UNCONFIRMED TODAY: expected to be 0 BY CONSTRUCTION, and printed only")
    print("   so the zero is not read as a finding. Selection happens inside the lock, and the lock")
    print("   is exactly the cards another seat has confirmed (engine-use/use_engine.py, ideas():")
    print("   'Cards that came up and are not eligible: experience that exists and no other seat")
    print("   has confirmed'). So a chosen card cannot lack a verdict line, and this measure can")
    print("   never nominate a card to confirm, however many uses there are.")
    n = 0
    for cid, rows in chosen.items():
        p = os.path.join(cards_dir, cid + ".json")
        if not os.path.exists(p):
            continue
        c = json.load(open(p, encoding="utf-8"))
        if not has_verdict(c):
            n += 1
            print("   UNEXPECTED, no verdict line: %s  chosen by %s"
                  % (cid, ", ".join(sorted({s for _, s, _ in rows}))))
    print("   count: %d  (anything above 0 means the lock and the library disagree; look at it)" % n)
    print()
    print("THE LIST THAT CAN NOMINATE: ids a use NAMED INELIGIBLE, most-surfaced first.")
    print("   Both sources: ideas_not_eligible and refused[].ideas, unioned once per record.")
    print("   These are the cards real work wanted and could not have. Author and verdict read from")
    print("   today's library; a card confirmed since the use was recorded shows a verdict here.")
    print("%-72s %4s %-10s %-22s %s" % ("card named ineligible", "uses", "verifier?", "author seat", "seats who wanted it"))
    order = sorted(ineligible.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    seat_of = {r[0]: r[1] for r in [(x[0], x[1]) for x in per_record]}
    for cid, recs in order:
        p = os.path.join(cards_dir, cid + ".json")
        if os.path.exists(p):
            c = json.load(open(p, encoding="utf-8"))
            author = (c.get("author") or "?").split("(")[0].strip()[:22]
            ver = "yes" if has_verdict(c) else "NO"
        else:
            author, ver = "<not in this library>", "?"
        seats = sorted({seat_of.get(r, "?") for r in recs})
        print("%-72s %4d %-10s %-22s %s" % (cid[:72], len(recs), ver, author, ",".join(seats)))
    waiting = [cid for cid, _ in order
               if os.path.exists(os.path.join(cards_dir, cid + ".json"))
               and not has_verdict(json.load(open(os.path.join(cards_dir, cid + ".json"), encoding="utf-8")))]
    print()
    print("named ineligible and STILL carrying no verdict line today: %d of %d"
          % (len(waiting), len(ineligible)))
    print("RESULT=RAN  (scope: these records only; one read of today's library for author/verifier)")


if __name__ == "__main__":
    main()
