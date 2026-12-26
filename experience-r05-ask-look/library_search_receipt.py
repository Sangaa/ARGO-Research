"""Bounded local candidate; use unchanged R02 Runtime and original Library module.
Cooperative caller only. Not a shared-runtime patch or a provider contract.

E9 attempt 3 (ARGO): experience-r05-receipt-delta/library_search_receipt.py plus automatic selection when
requested is None. With a named card the receipt is the delta's receipt, byte for byte. See AUTO_SELECT.md.

E9 T2 selection (HERMUZ, ARGO's direction on Research #130 7978940857 item 3): the same engine with one change,
WHO is eligible. With ELIGIBLE_IDS left None it is the attempt-3 engine (status == VERIFIED_BOUNDED), and
experience-r05-auto-select/test_auto_select.py runs unchanged on it. With ELIGIBLE_IDS a frozenset of card ids
(the T2 tier of hermuz-e9-eligibility-rule/pool_v3.py, computed by the caller on the pinned Library), a card is
eligible only when its id is in that set; `status` is not read. See T2_SELECT.md.

Ask, look, ask again (ARGO; SEMER's decision on Research #130 8089869292): the same engine with one step more. The
engine used to take the first card that shares two words with the question. With TRAIL set, a seat asks with a few
words or with a problem code, looks at the card the engine chose, and asks again if it is off the subject, at most
MAX_ASKS times; then the engine says it found nothing. WHO is eligible does not change. With TRAIL left None the
receipt is the T2 engine's, byte for byte. See ASK_LOOK.md.
"""
import hashlib, json, tempfile, types
from pathlib import Path
from runtime import Runtime, encode, digest

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "witness/thoth_full_search_witness"
REV = "c4af1f49a60d0865b8e796f236adbd12b87e1959"
BLOB = "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"
CARD_BLOBS = {
    "a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201": "71469bcefa90d681eb64993e837eb5211d9c004b",
    "handoff-readback-is-not-behavioral-transfer-20261128": "fe80819456f3613cb285e7e835cfe507e4d25f1c",
}
# Frozen copy of the original pinned pair. CARD_BLOBS may be swapped by a caller
# (THOTH's 160-card probe did exactly that); the scope label is judged against
# this frozen set, never against CARD_BLOBS itself.
PINNED_PAIR = tuple(sorted(CARD_BLOBS.items()))
ELIGIBLE_STATUS = "VERIFIED_BOUNDED"
# E5 (r5): THOTH's rule from Library card a-found-decision-on-an-unnamed-query-is-not-relevance-20261218.
# A selected card that shares fewer than MIN_MATCH_TOKENS distinct tokens with the query is
# recorded as match_strength WEAK_MATCH. The decision word is NOT changed, because runtime.py
# keys its policy on FOUND / NO_EXPERIENCE (HERMUZ, #532). HORUS R26 measured that a token count
# is still lexical, so relevance stays NOT_ASSESSED here whatever the strength: a reader judges it.
MIN_MATCH_TOKENS = 2
# r7 (THOTH #695 obs. 1; SEMER's E9 field 5; Library card a-top-k-hit-won-on-an-id-tie-break-is-not-a-
# retrieval-success-20261218): search.py breaks score ties by card id, so a card can enter the top-5 window
# only because its name sorts first. The receipt asks for one row more than the window (LIMIT + 1), keeps
# the window as before, and records the cut row and every tie that touches the pick.
# r8 (THOTH #724 F1/F2, review 7898177554; HERMUZ 7898127504; Library card
# a-tie-flag-computed-from-a-k-plus-one-probe-goes-silent-past-the-probe-20261221): a tie can run past
# row LIMIT+1, so a k+1 probe said "not cut on a tie" for a 7th card cut by the same tie. The corpus is
# local and pinned, so the probe now fetches all of it for tie accounting; the window is unchanged.
LIMIT = 5
# E9 attempt 3, route (a) (SEMER #742 7916370637; HERMUZ's six items 7916227360): with no named card the
# receipt chooses. It walks the decision window in rank order and takes the first row whose status is
# ELIGIBLE_STATUS and whose own matched query words make it MULTI_TOKEN (THOTH's card
# a-found-decision-on-an-unnamed-query-is-not-relevance-20261218: a one-word hit on an unnamed query is not
# admitted). Rows past the window are never chosen. Relevance stays NOT_ASSESSED: a reader judges it.
AUTO_RULE = "FIRST_IN_WINDOW_%s_MULTI_TOKEN" % ELIGIBLE_STATUS
# T2 selection. None = attempt-3 behaviour. A caller that wants T2 sets a frozenset of str ids before calling
# search_receipt. Anything else (a list, a set, a str, ids that are not str) is refused: a str would make `in` a
# substring test, and a mutable set could change between the decision and the record.
ELIGIBLE_IDS = None
T2_RULE = "FIRST_IN_WINDOW_T2_MULTI_TOKEN"
# Ask, look, ask again. TRAIL is what one seat asked and what it saw (open_trail, ask, look below); the engine does not
# believe it, it searches every question again. CODES is {card id: its problem codes}, read by the caller from the
# pinned Library's index/card_codes.txt.
TRAIL = None
CODES = None
MAX_ASKS = 4            # fixed here, before any run (SEMER's limit 1)
QUESTION_WORDS = (2, 7)  # how the seats really search: THOTH 2-3 focused words, HORUS 3-6, MAAT 5-7 (KOP #959, 26 December)
ROUTES = ("words", "code")
LOOKS = ("RELEVANT", "PARTIAL", "NOT_RELEVANT")
ASK_RULE = "ASK_LOOK_ASK_AGAIN_T2"

def eligible_ids():
    """None (status rule) or the caller's frozenset; refuse every other shape."""
    ids = ELIGIBLE_IDS
    if ids is None:
        return None
    if type(ids) is not frozenset or not all(type(i) is str for i in ids):
        raise ValueError("ELIGIBLE_IDS must be None or a frozenset of str card ids")
    return ids

def is_eligible(row, ids):
    """The one eligibility predicate: every place that used to compare status calls this."""
    return row["status"] == ELIGIBLE_STATUS if ids is None else row["id"] in ids

def ids_sha256(ids):
    """Fingerprint of the eligible set, so a gate can bind the receipt to the set it recomputes."""
    return sha("\n".join(sorted(ids)).encode("utf-8"))

# r6 (MAAT, #691 review 7896237247): search() expands each query word before matching -- the
# article layer adds the word without "al", the alias layer adds a concept marker @cN -- so one
# Arabic word such as "aldamj" came back as ['aldamj','damj'] and counted as two "distinct tokens".
# The rule is about query WORDS, so the receipt now counts the query's own words that matched:
# a word counts when any of its expanded forms is in `matched`, and words that share a matched
# form are folded into one (the "alX"/"X" pair, or two words of one alias concept). Concept
# markers never count on their own. Folding can only lower the count, never raise it.
def matched_query_words(query, matched, tokens, layers):
    """Sorted query words (one representative per folded group) whose expansions matched."""
    hit = set(matched)
    surface = [l for l in layers if l not in ("article", "alias")]
    groups = []
    for word in sorted(tokens(query, surface)):
        forms = tokens(word, layers) & hit
        if not forms:
            continue
        joined = [g for g in groups if g[1] & forms]
        merged = [{word}, set(forms)]
        for g in joined:
            merged[0] |= g[0]; merged[1] |= g[1]
            groups.remove(g)
        groups.append(merged)
    return sorted(min(g[0]) for g in groups)

def match_strength_of(selected, words):
    """None when nothing was selected; else WEAK_MATCH / MULTI_TOKEN by distinct matched query words."""
    if selected is None:
        return None
    return "MULTI_TOKEN" if len(set(words)) >= MIN_MATCH_TOKENS else "WEAK_MATCH"

def corpus_scope_of(manifest):
    """Derive the label from what was actually loaded (THOTH finding 1)."""
    pinned = {"cards/"+cid+".json": blob for cid, blob in PINNED_PAIR}
    if {k: v["git_blob"] for k, v in manifest.items()} == pinned:
        return "TWO_PINNED_PUBLIC_CARDS"
    # MAAT's #597 review: any other corpus is whatever the caller put in CARD_BLOBS. Nothing
    # here checks those cards against a Library tree, so the label names the caller, not the Library.
    return "CALLER_CARDS:%d" % len(manifest)
def git_blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def search_receipt(query, requested, source=SOURCE):
    """One search, or the whole trail when TRAIL is set. The runtime calls this and knows nothing of the trail."""
    if TRAIL is None:
        return _search(query, requested, source)
    if requested is not None:
        raise ValueError("a trail chooses its own card: no card may be named with it")
    if query != TRAIL.get("need"):
        raise ValueError("the trail answers another need")
    return trail_receipt(TRAIL, source)

def _text(name, value):
    if type(value) is not str or not value.strip():
        raise ValueError("%s must be a non-blank string" % name)
    return value.strip()

def open_trail(need, relevant_if, by):
    """Written before the first question: what is needed and why, and what a card must say to be relevant."""
    return {"need": _text("need", need), "relevant_if": _text("relevant_if", relevant_if), "by": _text("by", by), "no_code": None, "steps": []}

def opening_sha256(trail):
    """Fingerprint of the opening alone, so it can be published before the first question and compared after the last."""
    return digest(encode({k: trail[k] for k in ("need", "relevant_if", "by")}))

def no_code_fits(trail, reason):
    """The asker looked at the codes and none describes the need. Written down, so nobody must spend a question on a code that
    does not fit just to be allowed to say that nothing was found (WASL, KOP #959 8090774970)."""
    if trail["no_code"] is not None or any(s["route"] == "code" for s in trail["steps"]):
        raise ValueError("a code question was asked, or this was already said")
    trail["no_code"] = _text("reason", reason)

def _codes():
    ok = type(CODES) is dict and set(CODES) <= set(CARD_BLOBS) and all(
        type(cs) in (list, tuple) and all(type(c) is str and c.startswith("#") for c in cs) for cs in CODES.values())
    if not ok:
        raise ValueError("CODES must map cards of the corpus to lists of #codes")
    return CODES

def _module(source):
    """The Library's search module, executed from verified bytes."""
    raw = (source / "tools/search.py").read_bytes()
    if git_blob(raw) != BLOB:
        raise ValueError("search source blob mismatch")
    module = types.ModuleType("exact_library_search")
    module.__file__ = str(source / "tools/search.py")
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module, raw

def _question(steps, route, question, code, source):
    """The checked question. Refuses a long sentence, an unknown code, and a question already asked.

    Words are read as the search reads them (Codex on #904): a comma, a function word or another order is not another
    question, and a function word is not one of the two words a question needs."""
    module, _ = _module(source)
    def carry(q):
        layers = [l for l in module.DEFAULT_LAYERS if l not in ("article", "alias")]
        return frozenset(module.content(module.tokens(q, layers), layers))
    if route not in ROUTES:
        raise ValueError("route must be one of " + "/".join(ROUTES))
    words = _text("question", question).split()
    if len(carry(" ".join(words))) < QUESTION_WORDS[0] or len(words) > QUESTION_WORDS[1]:
        raise ValueError("a question has %d to %d words, function words not counted in the %d" % (*QUESTION_WORDS, QUESTION_WORDS[0]))
    if (route == "code") != (code is not None):
        raise ValueError("a code question names its code, a words question names none")
    if route == "code":
        if type(code) is not str or not code.startswith("#"):
            raise ValueError("a code starts with #, like #retrieval")
        carriers = {c for c, cs in _codes().items() if code in cs}
        if not carriers:
            raise ValueError("no card carries the code %r" % (code,))
        # Known before it is asked, so it must not cost one of the few questions (ARGO's patrol, Research #130 8090764481).
        if not (carriers & eligible_ids()) - {s["card"] for s in steps}:
            raise ValueError("no eligible card is left under %s; not eligible, as an idea only: %s" % (
                code, ", ".join(sorted(carriers - eligible_ids())[:LIMIT]) or "none"))
    if (carry(" ".join(words)), code) in [(carry(s["question"]), s["code"]) for s in steps]:
        raise ValueError("this question was already asked: change the words or the code")
    return " ".join(words)

def _one(steps, step, source):
    """The receipt of one question. A card already looked at and turned down is not offered again."""
    return _search(step["question"], None, source, frozenset(s["card"] for s in steps if s["card"]), step["code"])

def ask(trail, route, question, code=None, why="", source=SOURCE):
    """Ask once. Appends the question, as asked, and the id of the card to look at (None: nothing came back)."""
    steps = trail["steps"]
    if steps and steps[-1]["look"] == "RELEVANT":
        raise ValueError("a relevant card was found: the trail is closed")
    if steps and steps[-1]["card"] and steps[-1]["look"] is None:
        raise ValueError("look at the last card before asking again")
    if len(steps) >= MAX_ASKS:
        raise ValueError("%d questions were asked, that is the most" % MAX_ASKS)
    if eligible_ids() is None:
        raise ValueError("a trail needs ELIGIBLE_IDS: who is eligible is not the seat's to say")
    if route == "code" and trail["no_code"] is not None:
        raise ValueError("it was said that no code fits")
    if len(steps) == MAX_ASKS - 1 and trail["no_code"] is None and {s["route"] for s in steps} == {route}:
        # Said while it can still be mended: after the last question the trail could neither go on nor end (HERMUZ, #904 8090525949).
        raise ValueError("the last question must take the other route (%s)%s" % (
            " or ".join(r for r in ROUTES if r != route), "; if no code fits the need, say why with no_code_fits" if route == "words" else ""))
    step = {"route": route, "question": _question(steps, route, question, code, source), "code": code,
            "why": _text("why", why), "card": None, "look": None, "reason": None}
    step["card"] = _one(steps, step, source)["selection"]["selected_id"]
    steps.append(step)
    return step["card"]

def look(trail, word, reason):
    """The asker's word on the last card, against relevant_if. It chooses; it does not accredit."""
    step = trail["steps"][-1] if trail["steps"] else None
    if step is None or step["card"] is None or step["look"] is not None:
        raise ValueError("there is no card waiting to be looked at")
    if word not in LOOKS:
        raise ValueError("the word must be one of " + "/".join(LOOKS))
    step["reason"] = _text("reason", reason)
    step["look"] = word

def trail_receipt(trail, source=SOURCE):
    """Ask every question again and read the seat's looks. FOUND only on a card it found relevant; otherwise NO_EXPERIENCE."""
    again, steps, searched = open_trail(trail["need"], trail["relevant_if"], trail["by"]), trail["steps"], []
    if trail["no_code"] is not None:
        no_code_fits(again, trail["no_code"])
    for n, s in enumerate(steps, 1):
        got = ask(again, s["route"], s["question"], s["code"], s["why"], source)
        if got != s["card"]:
            raise ValueError("question %d now returns %r, the trail says %r" % (n, got, s["card"]))
        if got is not None:
            look(again, s["look"], s["reason"])
        elif s["look"] is not None or s["reason"] is not None:
            raise ValueError("question %d returned nothing, there was nothing to look at" % n)
        receipt = _one(again["steps"][:-1], again["steps"][-1], source)
        searched.append({"question": receipt["query"], "code": s["code"], "considered": receipt["selection"]["considered"],
                         "coded_not_eligible": receipt["selection"].get("coded_not_eligible"),
                         "entered_on_tie": receipt["selected_entered_on_tie"], "matched_query_words": receipt["matched_query_words"]})
    if again != trail:
        raise ValueError("the trail holds something the engine did not write")
    found = bool(steps) and steps[-1]["look"] == "RELEVANT"
    if not found:
        if len(steps) != MAX_ASKS:
            raise ValueError("the trail is not finished: %d of %d questions and no relevant card" % (len(steps), MAX_ASKS))
        # Nothing is chosen, not even a near card: the last question again, with every card turned down.
        receipt = _search(steps[-1]["question"], None, source, frozenset(CARD_BLOBS), steps[-1]["code"])
    receipt["reason"] = "ASKED_LOOKED_RELEVANT" if found else "ASKED_LOOKED_NOTHING_RELEVANT"
    receipt["query"] = trail["need"]
    receipt["selection"]["mode"], receipt["selection"]["rule"] = "ASK_LOOK", ASK_RULE
    receipt["ask_look"] = {"trail": json.loads(json.dumps(trail)), "opening_sha256": opening_sha256(trail), "asked": len(steps),
                           "max_asks": MAX_ASKS, "searched": searched,
                           # Which card carries which code decides a code question, so the map is bound like the cards (WASL, KOP #959 8090116327).
                           "codes_sha256": digest(encode({c: list(cs) for c, cs in CODES.items()})) if CODES is not None else None}
    return receipt

def _coded(probe, cards, code, ids):
    """(eligible, not eligible) cards that carry `code`: those that match words first and in their order, then the rest by id.

    The code already narrows the search, so the window is filled with eligible cards only. On the locked Library the
    not-eligible ones took all five places for #ci-exit-status and the two eligible cards were never seen (smoke_q1.py,
    first run). They are still named in the receipt, as experience that exists and is not accredited."""
    coded = {c for c, cs in _codes().items() if code in cs}
    hit = [r for r in probe if r[1]["id"] in coded]
    rows = hit + [(0, cards[c], []) for c in sorted(coded - {r[1]["id"] for r in hit})]
    may = lambda r: is_eligible({"id": r[1]["id"], "status": r[1]["status"]}, ids)
    return [r for r in rows if may(r)], [r[1]["id"] for r in rows if not may(r)]

def _search(query, requested, source, turned_down=frozenset(), code=None):
    """Execute verified bytes, not a caller label or import cache. Private corpus."""
    ids = eligible_ids()  # refused before any search: a bad set must not produce a receipt
    module, raw = _module(source)
    manifest, cards = {}, {}
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / "cards").mkdir()
        for card_id, expected in sorted(CARD_BLOBS.items()):
            rel = "cards/" + card_id + ".json"
            card_raw = (source / rel).read_bytes()
            card = json.loads(card_raw)
            if git_blob(card_raw) != expected or card["id"] != card_id:
                raise ValueError("corpus identity mismatch")
            (root / rel).write_bytes(card_raw)
            cards[card_id] = card
            manifest[rel] = {"git_blob": expected, "sha256": sha(card_raw)}
        layers = sorted(module.DEFAULT_LAYERS)
        probe = module.search(query, root=root, limit=max(LIMIT + 1, len(CARD_BLOBS)), layers=layers, with_concepts=True)
        if code is not None:
            probe, barred = _coded(probe, cards, code, ids)
        result, cut = probe[:LIMIT], probe[LIMIT:]
        for rel, record in manifest.items():
            if sha((root / rel).read_bytes()) != record["sha256"]:
                raise ValueError("corpus changed during search")
        if set(p.relative_to(root).as_posix() for p in (root/"cards").glob("*.json")) != set(manifest):
            raise ValueError("corpus files changed during search")
        rows = []
        for score, card, matched in result + cut:
            cid = card["id"]
            if cid not in cards or encode(card) != encode(cards[cid]):
                raise ValueError("search result not bound to corpus")
            rows.append({"id":cid,"score":score,"matched":matched,"status":card["status"],
                         "card_sha256":manifest["cards/"+cid+".json"]["sha256"]})
        # r7: each row carries the score of the rank after it; the row past the window is kept apart.
        for i, r in enumerate(rows):
            r["next_score"] = rows[i+1]["score"] if i + 1 < len(rows) else None
        cut_rows = [{"id":r["id"],"score":r["score"]} for r in rows[LIMIT:]]
        beyond = cut_rows[0] if cut_rows else None
        rows = rows[:LIMIT]
    auto = requested is None
    if auto:
        selected, rejected, considered = None, None, []
        for r in rows:
            row_words = matched_query_words(query, r["matched"], module.tokens, layers)
            strength = match_strength_of(r, row_words)
            considered.append({"id":r["id"],"score":r["score"],"status":r["status"],
                               "matched_query_words":row_words,"match_strength":strength})
            # A code is a seat's own label on the card, so a coded card needs no second matching word.
            if selected is None and is_eligible(r, ids) and r["id"] not in turned_down and (code is not None or strength == "MULTI_TOKEN"):
                selected = r
        reason = "AUTO_SELECTED" if selected else ("NO_CANDIDATES" if not rows else "NO_ELIGIBLE_CANDIDATE")
    else:
        selected = next((r for r in rows if r["id"]==requested), None)
        rejected = selected if selected and not is_eligible(selected, ids) else None
        if rejected:
            selected = None
        reason = "SELECTED_CARD_NOT_ELIGIBLE" if rejected else ("SELECTED" if selected else ("NO_CANDIDATES" if not rows else "SELECTED_CARD_NOT_RETRIEVED"))
    scope = corpus_scope_of(manifest)
    # MAAT / WASL on #597: REV is only true of the frozen pair. For a caller corpus the
    # revision is not verified; its real identity is corpus_manifest_sha256 (the fingerprint).
    pinned = scope == "TWO_PINNED_PUBLIC_CARDS"
    library_revision = REV if pinned else "UNVERIFIED"
    # THOTH finding 2: the engine still keys on decision FOUND/NO_EXPERIENCE (unchanged
    # policy semantics); these two fields say how many eligible cards actually came back,
    # so NO_EXPERIENCE with eligible_returned > 0 reads as "named card absent", not "nothing found".
    eligible_returned = sum(1 for r in rows if is_eligible(r, ids))
    # r7: a tie is reported, never resolved. selected_tied_with lists every other card (inside the window
    # or cut) with the selected card's score, i.e. whose order against it the id decided.
    # r8: "cut" means every row past the window, not only the first one.
    edge_tie = beyond is not None and rows[-1]["score"] == beyond["score"]
    cut_on_tie = [r["id"] for r in cut_rows if edge_tie and r["score"] == rows[-1]["score"]]
    tied_with = sorted(r["id"] for r in rows + cut_rows
                       if selected and r["id"] != selected["id"] and r["score"] == selected["score"])
    words = matched_query_words(query, selected["matched"], module.tokens, layers) if selected else []
    out = {
        "version":7,"mode":"FULL_LIBRARY_MODULE","full_library_module_executed":True,
        "source_blob":BLOB,"executed_sha256":sha(raw),"library_revision":library_revision,
        "library_revision_verified":pinned,
        "corpus_scope":scope,"corpus_manifest":manifest,
        "corpus_manifest_sha256":digest(encode(manifest)),
        "query":query,"options":{"limit":5,"layers":layers,"with_concepts":True,"research_index":False},
        "results": rows,"requested_id":requested,"selected":selected,"rejected_candidate":rejected,
        "decision":"FOUND" if selected else "NO_EXPERIENCE","reason":reason,
        "returned_count":len(rows),"eligible_returned":eligible_returned,
        "selected_matched":sorted(set(selected["matched"])) if selected else [],
        "matched_query_words":words,
        "match_strength":match_strength_of(selected, words),"min_match_tokens":MIN_MATCH_TOKENS,
        "relevance":"NOT_ASSESSED",
        "beyond_window":beyond,"window_edge_tie":edge_tie,"selected_tied_with":tied_with,
        "selected_entered_on_tie":bool(selected) and edge_tie and selected["score"] == beyond["score"],
        "requested_cut_on_tie":requested in cut_on_tie,
        "worker_dispatched_at_decision":False,
    }
    if auto:
        # Only in automatic mode, so a named-card receipt stays the delta's receipt. requested_id stays None:
        # the chosen card is recorded here, never as if it had been named (HERMUZ item 3). A tie with another
        # row that meets the rule is reported, never resolved, and does not change the decision (item 5).
        out["selection"] = {
            "mode":"AUTO","rule":AUTO_RULE if ids is None else T2_RULE,"selected_id":selected["id"] if selected else None,
            "considered":considered,
            "tied_eligible":sorted(c["id"] for c in considered
                                   if selected and c["id"] != selected["id"] and c["id"] not in turned_down and c["score"] == selected["score"]
                                   and is_eligible(c, ids) and (code is not None or c["match_strength"] == "MULTI_TOKEN")),
        }
        if ids is not None:
            # Only in T2 mode, so the attempt-3 receipt keeps its exact keys.
            out["selection"]["eligible_ids_sha256"] = ids_sha256(ids)
            out["selection"]["eligible_count"] = len(ids)
            for c in out["selection"]["considered"]:
                c["eligible"] = c["id"] in ids
        if code is not None:
            out["selection"]["coded_not_eligible"] = barred[:LIMIT]
    return out

