"""Plumbing on the real locked Library: one trail on MAAT's published Q1 (Research #635, #666), run through the engine.
It is not a measure and not E9's task. The case is old and its useful card is known, so the looks here are ARGO's and prove nothing about relevance.
usage: python3 -I -B experience-r05-e9/ask-look/smoke_q1.py --library <ARGO-Library clone holding f197f809>
"""
import argparse, json, shutil, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experience-r05-e9"))
import run_e9 as E
USEFUL = "a-check-inside-a-pipeline-cannot-fail-the-thing-it-gates-20261201"  # SEMER's word on Q1, 18 December
NEED = "check script prints FAIL but the process still exits 0 so CI stays green"
# (route, question, code, why, the asker's word on the card that came back, reason)
ASKS = (
    ("words", "exit code lost fail green", None, "the mechanism in five words", "NOT_RELEVANT", "a probe that reads another checkout; nothing on exit codes"),
    ("code", "exit code lost", "#ci-exit-status", "the house's code for it", "PARTIAL", "one command stays green while the step goes red; it does not say how a script's own exit code should carry its FAIL"),
    ("words", "pipeline swallows exit status", None, "a pipe is the usual way to lose it", "PARTIAL", "names a gate whose failure branch exits with success, but its lesson is to measure each shape"),
    ("code", "pipeline status gate", "#guard-design", "a gate that cannot fail is a guard that fails open", "NOT_RELEVANT", "a guard inverted by coercing its input, not an exit code"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--library", required=True)
    lib = Path(ap.parse_args().library).resolve()
    texts = E.card_texts(lib)
    with tempfile.TemporaryDirectory() as tmp:
        eng = Path(tmp) / "e"
        for d in (*E.ENGINE_DIRS, "experience-r05-ask-look"):
            shutil.copytree(ROOT / d, eng, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "test_*"))
        corpus = eng / "witness/thoth_full_search_witness"
        for cid, raw in texts.items():
            (corpus / "cards" / (cid + ".json")).write_bytes(raw)
        sys.path.insert(0, str(eng))
        import library_search_receipt as L
        L.CARD_BLOBS = {c: E.git_blob(raw) for c, raw in texts.items()}
        L.ELIGIBLE_IDS = E.eligible_ids(texts)
        lines = E.git("show", E.LIB_SHA + ":index/card_codes.txt", cwd=lib).splitlines()
        L.CODES = {l.split()[0]: l.split()[1:] for l in lines if l.strip() and not l.startswith("#")}
        trail = L.open_trail(NEED, "it says how a failing check still leaves exit code 0, or how to make the exit code carry the verdict", "ARGO")
        print("opening sha256", L.opening_sha256(trail))
        for route, question, code, why, word, reason in ASKS:
            card = L.ask(trail, route, question, code, why)
            print("ASK %-5s %-32s %-16s -> %s" % (route, question, code or "", card))
            if card:
                L.look(trail, word, reason); print("     LOOK %s: %s" % (word, reason))
        L.TRAIL = trail
        from runtime import Runtime
        r = Runtime(str(Path(tmp) / "e.sqlite")); r.enqueue("smoke", "argo", "build", {"n": 1, "experience_query": NEED})
        print("ENGINE", r.run("argo", 1))
        receipt = json.loads(r.db.execute("SELECT data FROM events WHERE kind='EXPERIENCE_DECISION_V1'").fetchone()[0]); r.close()
    print("RECEIPT", receipt["decision"], receipt["reason"], "| rule", receipt["selection"]["rule"], "| asked", receipt["ask_look"]["asked"], "of", receipt["ask_look"]["max_asks"])
    for n, s in enumerate(receipt["ask_look"]["searched"], 1):
        ids = [c["id"] for c in s["considered"]]
        print("  question %d: %d in the window, %d eligible, the useful card %s" % (n, len(ids), sum(c["eligible"] for c in s["considered"]),
              "is named as NOT eligible" if USEFUL in ids or USEFUL in (s["coded_not_eligible"] or []) else "is not named"))


if __name__ == "__main__":
    main()
