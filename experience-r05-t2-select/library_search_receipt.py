"""Bounded local candidate; use unchanged R02 Runtime and original Library module.
Cooperative caller only. Not a shared-runtime patch or a provider contract.

E9 attempt 3 (ARGO): experience-r05-receipt-delta/library_search_receipt.py plus automatic selection when
requested is None. With a named card the receipt is the delta's receipt, byte for byte. See AUTO_SELECT.md.

E9 T2 selection (HERMUZ, ARGO's direction on Research #130 7978940857 item 3): the same engine with one change,
WHO is eligible. With ELIGIBLE_IDS left None it is the attempt-3 engine (status == VERIFIED_BOUNDED), and
experience-r05-auto-select/test_auto_select.py runs unchanged on it. With ELIGIBLE_IDS a frozenset of card ids
(the T2 tier of hermuz-e9-eligibility-rule/pool_v3.py, computed by the caller on the pinned Library), a card is
eligible only when its id is in that set; `status` is not read. See T2_SELECT.md.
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
    """Execute verified bytes, not a caller label or import cache. Private corpus."""
    ids = eligible_ids()  # refused before any search: a bad set must not produce a receipt
    raw = (source / "tools/search.py").read_bytes()
    if git_blob(raw) != BLOB:
        raise ValueError("search source blob mismatch")
    module = types.ModuleType("exact_library_search")
    module.__file__ = str(source / "tools/search.py")
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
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
            if selected is None and is_eligible(r, ids) and strength == "MULTI_TOKEN":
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
                                   if selected and c["id"] != selected["id"] and c["score"] == selected["score"]
                                   and is_eligible(c, ids) and c["match_strength"] == "MULTI_TOKEN"),
        }
        if ids is not None:
            # Only in T2 mode, so the attempt-3 receipt keeps its exact keys.
            out["selection"]["eligible_ids_sha256"] = ids_sha256(ids)
            out["selection"]["eligible_count"] = len(ids)
            for c in out["selection"]["considered"]:
                c["eligible"] = c["id"] in ids
    return out

