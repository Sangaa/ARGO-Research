"""Bounded local candidate; use unchanged R02 Runtime and original Library module.
Cooperative caller only. Not a shared-runtime patch or a provider contract.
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

def match_strength_of(selected):
    """None when nothing was selected; else WEAK_MATCH / MULTI_TOKEN by distinct matched tokens."""
    if selected is None:
        return None
    return "MULTI_TOKEN" if len(set(selected["matched"])) >= MIN_MATCH_TOKENS else "WEAK_MATCH"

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
        result = module.search(query, root=root, limit=5, layers=layers, with_concepts=True)
        for rel, record in manifest.items():
            if sha((root / rel).read_bytes()) != record["sha256"]:
                raise ValueError("corpus changed during search")
        if set(p.relative_to(root).as_posix() for p in (root/"cards").glob("*.json")) != set(manifest):
            raise ValueError("corpus files changed during search")
        rows = []
        for score, card, matched in result:
            cid = card["id"]
            if cid not in cards or encode(card) != encode(cards[cid]):
                raise ValueError("search result not bound to corpus")
            rows.append({"id":cid,"score":score,"matched":matched,"status":card["status"],
                         "card_sha256":manifest["cards/"+cid+".json"]["sha256"]})
    selected = next((r for r in rows if r["id"]==requested), None)
    rejected = selected if selected and selected["status"] != ELIGIBLE_STATUS else None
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
    eligible_returned = sum(1 for r in rows if r["status"] == ELIGIBLE_STATUS)
    return {
        "version":4,"mode":"FULL_LIBRARY_MODULE","full_library_module_executed":True,
        "source_blob":BLOB,"executed_sha256":sha(raw),"library_revision":library_revision,
        "library_revision_verified":pinned,
        "corpus_scope":scope,"corpus_manifest":manifest,
        "corpus_manifest_sha256":digest(encode(manifest)),
        "query":query,"options":{"limit":5,"layers":layers,"with_concepts":True,"research_index":False},
        "results": rows,"requested_id":requested,"selected":selected,"rejected_candidate":rejected,
        "decision":"FOUND" if selected else "NO_EXPERIENCE","reason":reason,
        "returned_count":len(rows),"eligible_returned":eligible_returned,
        "selected_matched":sorted(set(selected["matched"])) if selected else [],
        "match_strength":match_strength_of(selected),"min_match_tokens":MIN_MATCH_TOKENS,
        "relevance":"NOT_ASSESSED",
        "worker_dispatched_at_decision":False,
    }

