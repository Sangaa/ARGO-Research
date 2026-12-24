"""How often does ANY question bring an eligible card into the window? Aggregate only (ARGO, E9 attempt 4).

Questions: the English titles of the Library cards that are NOT eligible, at the lock commit. It never runs a frozen
attempt-4 query and prints no card id. A title's own card usually ranks first and is never eligible here, so the other
four places decide; that makes the rate a proxy, not a forecast.
usage: python3 -I -B experience-r05-e9/attempt4/base_rate.py <ARGO-Library clone holding LIB_SHA>
"""
import json, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_e9 as R

texts = R.card_texts(Path(sys.argv[1]).resolve())
ids = R.eligible_ids(texts)
with tempfile.TemporaryDirectory() as tmp:
    eng = Path(tmp)
    corpus = eng / "witness/thoth_full_search_witness"
    (corpus / "tools").mkdir(parents=True)
    (corpus / "cards").mkdir()
    shutil.copyfile(R.WITNESS, corpus / "tools/search.py")
    for cid, raw in texts.items():
        (corpus / "cards" / (cid + ".json")).write_bytes(raw)
    for name, (src, _) in R.engine_files().items():
        shutil.copyfile(src, eng / name)
    sys.path.insert(0, str(eng))
    import library_search_receipt as L
    L.CARD_BLOBS = {c: R.git_blob(raw) for c, raw in texts.items()}
    L.ELIGIBLE_IDS = ids
    questions = [json.loads(texts[c]).get("title", "").split("|")[0].strip() for c in sorted(texts) if c not in ids]
    questions = [q for q in questions if q]
    frozen = {t["query"] for t in R.TASKS.values()}
    if frozen & set(questions):
        raise SystemExit("a frozen query is among the questions")
    hits = sum(L.search_receipt(q, None)["reason"] == "AUTO_SELECTED" for q in questions)
print("library %s | cards %d | eligible %d | questions %d | AUTO_SELECTED %d (%.0f%%)" % (
    R.LIB_SHA[:8], len(texts), len(ids), len(questions), hits, 100 * hits / len(questions)))
