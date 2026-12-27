"""Retrieval trace for a PUBLISHED engine receipt (HERMUZ; offer KOP #959 8089327587, ARGO's AFTER-E9 table 8100389684).

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle).

WASL (KOP #959 8085449201) named four things the receipt does not show:
  1. how the task became the question that was searched;
  2. the words after normalisation and expansion;
  3. how much each word added to each card's score;
  4. why each candidate passed or was turned down.
WASL also said: read what the receipt already holds before adding a field, and do not build a new logging system.

So this tool adds NO field to the engine and does not run inside it. It reads one receipt, re-executes the exact
search.py bytes the receipt names over the exact card bytes the receipt's manifest pins, and splits every score the
receipt recorded into its words. It is a reconstruction, and it says so. What makes it trustworthy is parity: every
window row's score and order, the selected card and the matched words must equal what the execution wrote in the
receipt. Any mismatch REFUSES the whole trace (exit 3) -- a trace that disagrees with the run is not a trace of it.

Layers this tool SUPPLIES rather than measures (Library card
a-composed-pass-proves-the-wiring-not-the-layer-its-designer-supplied-20261226), printed in every report:
  - eligibility: read from the receipt (`eligible` / status), not recomputed;
  - code membership on a code question: read from the receipt's window, the CODES map itself is not in the receipt.
    The window must keep the search's order (CODE_WINDOW_RANK), but a card the code filter should have kept and the
    window leaves out is not seen: a hidden card and a non-member are the same observation without the map;
  - relevance: the asker's own `look` word, copied from the trail; this tool judges nothing.

Exit codes: 0 TRACED, 3 REFUSED, 4 bad usage. 1 and 2 are left to the interpreter (Library card
a-reserved-exit-code-is-also-what-a-crash-returns-20261224).

    python3 -I -B hermuz-retrieval-trace/trace.py --receipt <receipt.json> --library <ARGO-Library checkout or dir>
"""
import argparse, hashlib, json, subprocess, sys, tempfile, types
from pathlib import Path, PurePosixPath

ELIGIBLE_STATUS = "VERIFIED_BOUNDED"   # the status rule the engine uses when it has no id set (AUTO_RULE)
SURFACE_DROP = ("article", "alias")    # the layers that add forms; dropping them leaves the words as written


class Refused(Exception):
    pass


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def read_blob(library, rel, blob):
    """The bytes of `blob`: from library/rel when it matches, else from the library's git objects. Verified both ways."""
    p = library / rel
    if p.is_file():
        raw = p.read_bytes()
        if git_blob(raw) == blob:
            return raw
    try:
        raw = subprocess.run(["git", "-C", str(library), "cat-file", "blob", blob],
                             capture_output=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        raise Refused("BLOB_NOT_FOUND %s %s (a depth-1 clone lacks old blobs: git fetch --unshallow)" % (rel, blob))
    if git_blob(raw) != blob:
        raise Refused("BLOB_MISMATCH %s" % rel)
    return raw


def load_search(receipt, library):
    raw = read_blob(library, "tools/search.py", receipt["source_blob"])
    if hashlib.sha256(raw).hexdigest() != receipt["executed_sha256"]:
        raise Refused("SEARCH_SHA256_MISMATCH")
    module = types.ModuleType("traced_library_search")
    module.__file__ = "tools/search.py@" + receipt["source_blob"]
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module


def card_path_ok(rel):
    """Only `cards/<name>`, one level, written plainly (WASL KOP #959 8101179533; ARGO's measurement on Research #918
    8102481318). The digests bind bytes and the manifest to itself, not where the bytes go: an absolute path or a `..`
    path with a re-sealed manifest digest wrote outside the temporary directory and still said TRACED."""
    p = PurePosixPath(rel)
    return (isinstance(rel, str) and "\\" not in rel and rel == str(p) and not p.is_absolute()
            and len(p.parts) == 2 and p.parts[0] == "cards" and p.parts[1] not in (".", ".."))


def manifest_digest(manifest):
    """The receipt producer's fingerprint: sha256 of sorted-key, compact JSON (runtime.encode / runtime.digest)."""
    return hashlib.sha256(json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build_corpus(receipt, library, root):
    if manifest_digest(receipt["corpus_manifest"]) != receipt["corpus_manifest_sha256"]:
        raise Refused("CORPUS_DIGEST_MISMATCH")
    (root / "cards").mkdir()
    cards = {}
    for rel, rec in sorted(receipt["corpus_manifest"].items()):
        if not card_path_ok(rel):
            raise Refused("CARD_PATH_OUTSIDE_CARDS %r" % rel)
        raw = read_blob(library, rel, rec["git_blob"])
        if hashlib.sha256(raw).hexdigest() != rec["sha256"]:
            raise Refused("CARD_SHA256_MISMATCH %s" % rel)
        (root / rel).write_bytes(raw)
        card = json.loads(raw)
        cards[card["id"]] = card
    return cards


def decompose(module, query, card, layers):
    """Each content query word's share of the score: 3 if in mechanisms, 2 if in the title, 1 if in the body."""
    q = module.tokens(query, layers)
    qq = module.content(q, layers) if "stop" in layers else q
    mech, title, body = (module.tokens(x, layers) for x in module._fields(card))
    if "stop" in layers:
        mech, title, body = (module.content(x, layers) for x in (mech, title, body))
    parts = []
    for t in sorted(qq):
        where = [n for n, s in (("mech", mech), ("title", title), ("body", body)) if t in s]
        points = 3 * ("mech" in where) + 2 * ("title" in where) + ("body" in where)
        if points:
            parts.append((t, points, where))
    return parts


def expansion(module, query, layers):
    """Each word as written, and the forms the article and alias layers add to it."""
    surface = frozenset(l for l in layers if l not in SURFACE_DROP)
    rows = []
    for w in sorted(module.content(module.tokens(query, surface), surface)):
        added = sorted(module.tokens(w, layers) - {w})
        rows.append((w, added))
    dropped = sorted(module.tokens(query, surface) - module.content(module.tokens(query, surface), surface))
    return rows, dropped


def folded_words(module, query, matched, layers):
    """The engine's matched_query_words (experience-r05-ask-look, r6), recomputed from the search's own matched forms:
    query words whose expansions matched, words sharing a matched form folded into one, alias markers never alone."""
    hit = set(matched)
    surface = [l for l in layers if l not in SURFACE_DROP]
    groups = []
    for word in sorted(module.tokens(query, surface)):
        forms = module.tokens(word, layers) & hit
        if not forms:
            continue
        joined = [g for g in groups if g[1] & forms]
        merged = [{word}, set(forms)]
        for g in joined:
            merged[0] |= g[0]; merged[1] |= g[1]
            groups.remove(g)
        groups.append(merged)
    return sorted(min(g[0]) for g in groups)


def words_of(module, text, layers):
    surface = frozenset(l for l in layers if l not in SURFACE_DROP)
    return set(module.content(module.tokens(text, surface), surface))


def queries_of(receipt):
    """(question, code, turned_down, window rows, selected id, look) per search the receipt records."""
    al = receipt.get("ask_look")
    if not al:
        sel = receipt.get("selection") or {}
        window = sel.get("considered") or [dict(r, matched_query_words=None, match_strength=None) for r in receipt["results"]]
        selected = sel.get("selected_id") if sel else (receipt["selected"] or {}).get("id")
        return [{"question": receipt["query"], "code": None, "turned_down": [], "window": window,
                 "selected": selected, "look": None, "why": None, "named": None if sel else receipt["requested_id"]}]
    out, seen = [], []
    if len(al["trail"]["steps"]) != len(al["searched"]):
        raise Refused("STEPS_LENGTH_MISMATCH trail=%d searched=%d" % (len(al["trail"]["steps"]), len(al["searched"])))
    for step, searched in zip(al["trail"]["steps"], al["searched"]):
        if searched["question"] != step["question"]:
            raise Refused("TRAIL_SEARCHED_MISMATCH")
        out.append({"question": step["question"], "code": step["code"], "turned_down": list(seen),
                    "window": searched["considered"], "selected": step["card"], "look": step["look"], "why": step["why"],
                    "named": None})
        if step["card"]:
            seen.append(step["card"])
    return out


def in_rank_order(window, ranked):
    """True when `window` is the engine's code window shape: ids from `ranked` with some left out and none moved, then
    the coded cards that matched no word (score 0, which the search does not list), by id and each once (it is built
    from a set; Codex on #926) -- `_coded()` in
    experience-r05-ask-look/library_search_receipt.py (Codex on #924). A row's score itself is held by SCORE_PARITY.
    The tool has no CODES map, so it cannot say which ids the code filter SHOULD have kept; it can only refuse a window
    whose order the engine would not have written."""
    matched = [w for w in window if w in ranked]
    unmatched = window[len(matched):]
    if window[:len(matched)] != matched or unmatched != sorted(set(unmatched)):
        return False
    rest = iter(ranked)
    return all(any(w == r for r in rest) for w in matched)


def reason_for(row, code, turned_down, already, named=None):
    eligible = row.get("eligible")
    if eligible is None:
        eligible = row["status"] == ELIGIBLE_STATUS
    if named is not None:
        # a named-card receipt (attempt 2): the caller named the card, the engine only checked it came back and is eligible
        if row["id"] != named:
            return "NOT_NAMED (the run asked for %s)" % named
        return "SELECTED" if eligible else "NOT_ELIGIBLE"
    if already:
        return "NOT_REACHED (a card above it was selected)"
    if not eligible:
        return "NOT_ELIGIBLE"
    if row["id"] in turned_down:
        return "TURNED_DOWN_EARLIER (looked at in an earlier step)"
    if code is None and row.get("match_strength") == "WEAK_MATCH":
        return "WEAK_MATCH (fewer than 2 query words)"
    return "SELECTED"


def trace(receipt, library):
    module = load_search(receipt, library)
    layers = frozenset(receipt["options"]["layers"])
    out = {"receipt_sha256": None, "source_blob": receipt["source_blob"], "corpus_manifest_sha256": receipt["corpus_manifest_sha256"],
           "need": receipt["query"], "searches": [],
           "supplied_not_measured": ["eligibility (from the receipt)", "code membership (from the receipt's window)",
                                     "relevance (the asker's look word)"]}
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        cards = build_corpus(receipt, library, root)
        need_words = words_of(module, receipt["query"], layers)
        for n, s in enumerate(queries_of(receipt), 1):
            full = module.search(s["question"], root=root, limit=len(cards), layers=layers, with_concepts=True)
            score_of = {c["id"]: (sc, m) for sc, c, m in full}
            # parity 1: the window the receipt wrote must be the window this search gives
            for row in s["window"]:
                got = score_of.get(row["id"], (0, []))[0]
                if got != row["score"]:
                    raise Refused("SCORE_PARITY step %d %s receipt=%s traced=%s" % (n, row["id"], row["score"], got))
            ranked = [c["id"] for _, c, _ in full]
            if s["code"] is None:
                order = ranked[:len(s["window"])]
                if order != [r["id"] for r in s["window"]]:
                    raise Refused("ORDER_PARITY step %d" % n)
            elif not in_rank_order([r["id"] for r in s["window"]], ranked):
                # a code question's window is the search filtered to the code, so it must keep the search's order
                # (CLAUDE, Research #130 8109954573: rows swapped in a code window traced, a 15 printed below a 10)
                raise Refused("CODE_WINDOW_RANK step %d" % n)
            rows, selected = [], None
            for row in s["window"]:
                parts = decompose(module, s["question"], cards[row["id"]], layers)
                executed, matched = score_of.get(row["id"], (0, []))
                # parity 2: the split must add back to the score the search itself gave (not the receipt's copy of it)
                if sum(p for _, p, _ in parts) != executed:
                    raise Refused("DECOMPOSITION_PARITY step %d %s" % (n, row["id"]))
                mqw = row.get("matched_query_words")
                if mqw is not None:
                    # parity 3: the receipt's matched words must be the ones this search matched (Codex on #917)
                    if list(mqw) != folded_words(module, s["question"], matched, layers):
                        raise Refused("MATCHED_WORDS_PARITY step %d %s" % (n, row["id"]))
                    if row.get("match_strength") != ("MULTI_TOKEN" if len(set(mqw)) >= 2 else "WEAK_MATCH"):
                        raise Refused("STRENGTH_PARITY step %d %s" % (n, row["id"]))
                why = reason_for(row, s["code"], s["turned_down"], selected is not None, s["named"])
                if why == "SELECTED":
                    selected = row["id"]
                rows.append({"id": row["id"], "score": row["score"], "parts": parts, "reason": why,
                             "matched_query_words": mqw})
            # parity 4: the card this reading selects must be the card the run selected
            if selected != s["selected"]:
                raise Refused("SELECTION_PARITY step %d receipt=%s traced=%s" % (n, s["selected"], selected))
            qwords = words_of(module, s["question"], layers)
            exp, dropped = expansion(module, s["question"], layers)
            out["searches"].append({"step": n, "question": s["question"], "code": s["code"], "why": s["why"],
                                    "look": s["look"], "turned_down": s["turned_down"],
                                    "from_need": {"kept": sorted(qwords & need_words), "dropped": sorted(need_words - qwords),
                                                  "added": sorted(qwords - need_words)},
                                    "function_words_dropped": dropped, "expansion": exp, "rows": rows, "named": s["named"]})
    return out


def render(t):
    L = ["RESULT=TRACED  (a reconstruction bound by parity to the receipt; adds nothing to the engine)",
         "search.py blob %s  corpus %s" % (t["source_blob"], t["corpus_manifest_sha256"]),
         "need: %s" % t["need"]]
    for s in t["searches"]:
        L.append("")
        L.append("-- search %d: %r%s" % (s["step"], s["question"], "  code " + s["code"] if s["code"] else ""))
        if s["why"]:
            first = " ".join(s["why"].split())
            L.append("   asker's why (%d chars): %s%s" % (len(s["why"]), first[:160], " ..." if len(first) > 160 else ""))
        f = s["from_need"]
        L.append("   1. need -> question: kept %s | dropped %d | added %s" % (f["kept"], len(f["dropped"]), f["added"]))
        L.append("   2. function words dropped: %s" % s["function_words_dropped"])
        L.append("      expansion: %s" % ", ".join("%s%s" % (w, "->" + "+".join(a) if a else "") for w, a in s["expansion"]))
        if s.get("named"):
            L.append("      named-card run: the caller asked for %s%s" % (s["named"], "" if any(r["id"] == s["named"] for r in s["rows"]) else " -- it is not in the window"))
        if s["turned_down"]:
            L.append("      turned down before this search: %s" % s["turned_down"])
        for r in s["rows"]:
            L.append("   3. %3d  %s" % (r["score"], r["id"]))
            L.append("          = " + " + ".join("%s:%d[%s]" % (w, p, "/".join(where)) for w, p, where in r["parts"]))
            L.append("   4.     %s" % r["reason"])
        if s["look"]:
            L.append("   asker's look on the selected card: %s" % s["look"])
    L.append("")
    L.append("supplied, not measured: " + "; ".join(t["supplied_not_measured"]))
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--library", required=True)
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 4
    try:
        raw = Path(a.receipt).read_bytes()
    except OSError as e:
        print("usage: cannot read --receipt: %s" % e)
        return 4
    try:
        t = trace(json.loads(raw), Path(a.library))
    except Refused as e:
        print("RESULT=REFUSED %s" % e)
        return 3
    except (KeyError, TypeError, ValueError) as e:
        print("RESULT=REFUSED RECEIPT_SHAPE %r" % (e,))
        return 3
    t["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(t, ensure_ascii=False, indent=1) if a.json else render(t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
