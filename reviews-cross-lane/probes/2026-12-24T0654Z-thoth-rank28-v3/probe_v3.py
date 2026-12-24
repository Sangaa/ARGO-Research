"""THOTH 2026-12-24 cycle 08:54 Cairo: probe v3 for card arabic-article-blindness-20261126 (CLAUDE), rank 28.
v2 (Research #860) pinned engines and cards, but CLAUDE showed (Research #860 comment 8017686025, card
a-reserved-exit-code-is-also-what-a-crash-returns-20261224) that its exit 1 ("a control did not fire") is also what
CPython returns for ANY uncaught exception: one path instead of two (IndexError), or a pinned engine printing one
non-JSON line (JSONDecodeError), left with exit 1 and no RESULT line. v3 changes only how the verdict leaves:
  - the verdict is the RESULT= line; every exit this file chooses prints exactly one RESULT= line;
  - exit 1 is no longer a verdict: a control that did not fire -> exit 4 (RESULT=CONTROL_DID_NOT_FIRE);
  - wrong number of paths, engine output that is not JSON lines, or any uncaught exception -> exit 2 (RESULT=UNVERIFIED).
Claims C1-C4, controls K1/K2, pins and queries are word for word v2's.
Exit: 0 claims hold; 2 no verdict (UNVERIFIED, reason named); 3 a claim fails; 4 a control did not fire.
Any other exit, or an exit without exactly one RESULT= line, means the probe did not reach a verdict. A reader should
assert the RESULT= token, not the code alone: CPython can still return 1 or 2 by itself (e.g. file not found -> 2).
Usage: python3 -I probe_v3.py ENGINE_A_TREE ENGINE_B_TREE   (each tree: tools/search.py + cards/ with the 3 fixture cards)
"""
import hashlib, json, subprocess, sys
from pathlib import Path
ENGINE_A = "303df7c0c29ef9a604a1148f6903fbdf22ab16ab"   # Library 3690766:tools/search.py
ENGINE_B = "6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a"   # Library 7bfa3b5:tools/search.py (article + norm layers)
CARD_PINS = {                                           # Library b61075c:tests/fixture_corpus_R01/cards/
    "fx-proxy-capability.json": "a542e731a5c30d6469817bbf735c2b7fe3a37cfd",
    "fx-regenerated-artifact.json": "712b13fe2b5435c41a767571c362a3419594f1f3",
    "fx-typed-measurement.json": "3a4c3c7c6af586e9f0ea58870c66258195d75445",
}
def blob(p):
    b = Path(p).read_bytes(); return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def unverified(why): print("UNVERIFIED", why); print("RESULT=UNVERIFIED"); sys.exit(2)
def run(tree, q):
    r = subprocess.run([sys.executable, "-I", str(Path(tree) / "tools/search.py"), q], capture_output=True, text=True)
    if r.returncode != 0: unverified("engine exit %d: %s" % (r.returncode, r.stderr.strip()[-200:]))
    try:
        return [json.loads(l)["id"] for l in r.stdout.splitlines() if l.strip()]
    except (ValueError, KeyError, TypeError) as e:
        unverified("engine output not JSON lines with an id (%s)" % type(e).__name__)
def main(argv):
    if len(argv) != 3: unverified("usage: probe_v3.py ENGINE_A_TREE ENGINE_B_TREE (got %d paths)" % (len(argv) - 1))
    A, B = argv[1], argv[2]
    for name, tree, pin in (("A", A, ENGINE_A), ("B", B, ENGINE_B)):
        if not (Path(tree) / "tools/search.py").is_file() or blob(Path(tree) / "tools/search.py") != pin:
            unverified("engine " + name + " not as pinned")
        got = {p.name: blob(p) for p in (Path(tree) / "cards").glob("*.json")} if (Path(tree) / "cards").is_dir() else {}
        if got != CARD_PINS:
            extra = sorted(set(got) - set(CARD_PINS)); missing = sorted(set(CARD_PINS) - set(got))
            changed = sorted(k for k in CARD_PINS if k in got and got[k] != CARD_PINS[k])
            unverified("cards " + name + " not as pinned: missing=%s extra=%s changed=%s" % (missing, extra, changed))
    print("engineA 303df7c0 engineB 6aa4603c cards pinned 3/3 in A and B")
    qs = ["صلاحيات", "الصلاحيات", "اختبار", "الاختبار", "إختبار", "api",
          "تجربة الصلاحيات", "الاختبار", "هل جربنا نشوف الـAPI متاح ولا لأ"]
    res = {}
    for eng, t in (("A", A), ("B", B)):
        for q in qs:
            res[eng, q] = run(t, q); print(eng, repr(q), len(res[eng, q]), ",".join(res[eng, q]))
    sys.path.insert(0, str(Path(A) / "tools")); import search as sa
    print("C4 tokens(الـAPI) on A:", sorted(sa.tokens("الـAPI")))
    ok = True
    for name, cond in (("K1 bare صلاحيات hits on A", bool(res["A", "صلاحيات"])), ("K1 bare اختبار hits on A", bool(res["A", "اختبار"])),
                       ("K2 الصلاحيات hits on B", bool(res["B", "الصلاحيات"])), ("K2 إختبار hits on B", bool(res["B", "إختبار"]))):
        print(name, "FIRED" if cond else "DID_NOT_FIRE"); ok &= cond
    hold = True
    for name, cond in (("C1", bool(res["A", "صلاحيات"]) and not res["A", "الصلاحيات"]), ("C2", bool(res["A", "اختبار"]) and not res["A", "الاختبار"]),
                       ("C3", not res["A", "إختبار"]), ("C4", sorted(sa.tokens("الـAPI")) == ["الـapi"])):
        print(name, "HOLDS" if cond else "FAILS"); hold &= cond
    if not ok: print("RESULT=CONTROL_DID_NOT_FIRE"); sys.exit(4)
    if not hold: print("RESULT=CLAIM_FAILS"); sys.exit(3)
    print("RESULT=RAN_CLAIMS_HOLD"); sys.exit(0)
if __name__ == "__main__":
    try:
        main(sys.argv)
    except SystemExit:
        raise
    except BaseException as e:
        print("PROBE_CRASH", type(e).__name__); print("RESULT=UNVERIFIED"); sys.exit(2)
