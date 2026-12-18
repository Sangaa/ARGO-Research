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
    rejected = selected if selected and selected["status"] != "VERIFIED_BOUNDED" else None
    if rejected:
        selected = None
    reason = "SELECTED_CARD_NOT_ELIGIBLE" if rejected else ("SELECTED" if selected else ("NO_CANDIDATES" if not rows else "SELECTED_CARD_NOT_RETRIEVED"))
    return {
        "version":1,"mode":"FULL_LIBRARY_MODULE","full_library_module_executed":True,
        "source_blob":BLOB,"executed_sha256":sha(raw),"library_revision":REV,
        "corpus_scope":"TWO_PINNED_PUBLIC_CARDS","corpus_manifest":manifest,
        "corpus_manifest_sha256":digest(encode(manifest)),
        "query":query,"options":{"limit":5,"layers":layers,"with_concepts":True,"research_index":False},
        "results": rows,"requested_id":requested,"selected":selected,"rejected_candidate":rejected,
        "decision":"FOUND" if selected else "NO_EXPERIENCE","reason":reason,
        "worker_dispatched_at_decision":False,
    }

