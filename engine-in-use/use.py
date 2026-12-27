"""Ask the house's engine about a real problem, in four commands, and write down whether it helped. See README.md.

    use.py open  --library LIB --record R --by SEAT --need ... --relevant-if ... --plan ...
    use.py ask   --library LIB --record R --words "..." [--code "#code"] --why ... [--no-code-fits "why no code fits"]
    use.py look  --library LIB --record R --word RELEVANT|PARTIAL|NOT_RELEVANT --reason ...
    use.py close --library LIB --record R --effect CHANGED_PLAN|CONFIRMED_PLAN|NO_HELP --because ... [--idea CARD ...]

The search is experience-r05-ask-look, unchanged. Every command asks the whole trail again from the record.
"""
import argparse, contextlib, hashlib, importlib, json, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experience-r05-e9"))
import run_e9 as E
EFFECTS = ("CHANGED_PLAN", "CONFIRMED_PLAN", "NO_HELP")
SCHEMA = "ENGINE_IN_USE_V1"


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def text(name, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("%s must say something" % name)
    return value.strip()


def opening_sha256(rec):
    """Everything written before the first question, the plan included. It catches an edit, not a seat that rewrites both."""
    t = rec["trail"]
    seen = [rec["library_sha"], rec["opened"], rec["plan_before"], t["need"], t["relevant_if"], t["by"]]
    return hashlib.sha256(json.dumps(seen, ensure_ascii=False).encode("utf-8")).hexdigest()


def commit_of(library, ref):
    return subprocess.run(["git", "rev-parse", "--verify", ref + "^{commit}"], cwd=library, capture_output=True, text=True, check=True).stdout.strip()


@contextlib.contextmanager
def engine(library, library_sha):
    """The ask-look module over the cards of the Library at `library_sha`; eligible is HERMUZ's tier T2 on those cards."""
    E.LIB_SHA = library_sha  # card_texts and card_codes read this name; E9's own locked set is not used here
    texts, tier = E.card_texts(library), E.rule_tier()
    with tempfile.TemporaryDirectory() as tmp:
        for d in E.ENGINE_DIRS:
            shutil.copytree(ROOT / d, tmp, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "test_*"))
        for cid, raw in texts.items():
            (Path(tmp) / "witness/thoth_full_search_witness/cards" / (cid + ".json")).write_bytes(raw)
        sys.path.insert(0, tmp)
        for name in ("library_search_receipt", "runtime"):
            sys.modules.pop(name, None)
        importlib.invalidate_caches()
        try:
            L = importlib.import_module("library_search_receipt")
            L.CARD_BLOBS = {c: E.git_blob(raw) for c, raw in texts.items()}
            L.ELIGIBLE_IDS = frozenset(c for c, raw in texts.items() if tier(json.loads(raw)) == "T2")
            L.CODES = E.card_codes(library, texts)
            yield L, texts
        finally:
            sys.path.remove(tmp)


def replay(L, rec):
    """The trail built again by the engine; a record edited by hand is refused."""
    t = rec["trail"]
    if rec["opening_sha256"] != opening_sha256(rec):
        raise ValueError("the opening was changed after it was written")
    again = L.open_trail(t["need"], t["relevant_if"], t["by"])
    if t["no_code"] is not None:  # said before the questions it frees, as the engine's own receipt does
        L.no_code_fits(again, t["no_code"])
    for n, s in enumerate(t["steps"], 1):
        got = L.ask(again, s["route"], s["question"], s["code"], s["why"])
        if got != s["card"]:
            raise ValueError("question %d returns %r, the record says %r" % (n, got, s["card"]))
        if s["look"] is not None:
            L.look(again, s["look"], s["reason"])
    if again != t:
        raise ValueError("the record holds something the engine did not write")
    return again


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    def cmd(name, *needed, **choices):
        p = sub.add_parser(name)
        for a in ("library", "record", *needed):
            p.add_argument("--" + a, required=True, choices=choices.get(a))
        return p
    cmd("open", "by", "need", "relevant-if", "plan").add_argument("--library-ref", default="origin/main")
    cmd("ask", "words", "why").add_argument("--code")
    sub.choices["ask"].add_argument("--no-code-fits", help="why no problem code fits the need; frees all four questions for words")
    cmd("look", "word", "reason", word=("RELEVANT", "PARTIAL", "NOT_RELEVANT"))
    cmd("close", "effect", "because", effect=EFFECTS)
    sub.choices["close"].add_argument("--idea", action="append", default=[], help="a card that is not eligible and was of use, as an idea only")
    a = ap.parse_args(argv)
    lib, path = Path(a.library).resolve(), Path(a.record)
    if a.cmd == "open":
        if path.exists():
            raise ValueError("%s is already there: one record, one need" % path)
        rec = {"schema": SCHEMA, "library_sha": commit_of(lib, a.library_ref), "opened": now(), "plan_before": text("plan", a.plan)}
    else:
        rec = json.loads(path.read_text(encoding="utf-8"))
        if "closed" in rec:
            raise ValueError("this record is closed")
    with engine(lib, rec["library_sha"]) as (L, texts):
        if a.cmd == "open":
            rec["trail"] = L.open_trail(a.need, a.relevant_if, a.by)
            rec["opening_sha256"] = opening_sha256(rec)
            print("open: %d cards, %d eligible" % (len(texts), len(L.ELIGIBLE_IDS)))
        else:
            rec["trail"] = trail = replay(L, rec)
        if a.cmd == "ask":
            if a.no_code_fits:
                L.no_code_fits(trail, a.no_code_fits)
            card = L.ask(trail, "code" if a.code else "words", a.words, a.code, a.why)
            left = L.MAX_ASKS - len(trail["steps"])
            print("card: %s (questions left: %d)" % (card, left))
            if card:
                print(json.dumps(json.loads(texts[card]), ensure_ascii=False, indent=1))
        elif a.cmd == "look":
            L.look(trail, a.word, a.reason)
        elif a.cmd == "close":
            receipt = L.trail_receipt(trail)  # refuses a trail that is neither relevant nor finished
            found = receipt["decision"] == "FOUND"
            if a.effect != "NO_HELP" and not any(s["look"] in ("RELEVANT", "PARTIAL") for s in trail["steps"]):
                raise ValueError("no card was RELEVANT or PARTIAL, so none can have changed or confirmed the plan")
            for c in a.idea:
                if c not in texts or c in L.ELIGIBLE_IDS:
                    raise ValueError("--idea names a card that is in the Library and not eligible; %s is not one" % c)
            rec.update(decision=receipt["decision"], card=receipt["selection"]["selected_id"] if found else None,
                       effect=a.effect, because=text("because", a.because),
                       ideas_not_eligible=sorted(set(a.idea)), closed=now())
            print("closed: %s, %s" % (rec["decision"], a.effect))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        raise SystemExit("REFUSED: %s" % e)
