#!/usr/bin/env python3
"""HERMUZ: E9 lock count -- how many Library cards pass SEMER's engine predicate (Research #813
7981555589, "قاعدة القفل"), measured on one pinned Library checkout.

Predicate ("ينفع للمحرك"), one function, `engine_ok()`, used by measure() and by the self-test, and it is
SEMER's rule clause 2 as written, nothing more:
  pool_v3.tier(card) == "T2"   (tier already gives no T2 when the author has no parsed seat)
  and the card's raw file text, lowercased, does not match the runner's SELFREF_RE.

The runner's QUERY is NOT part of the lock count (WASL, KOP #959 7986497904; ARGO, Research #130
7989016269): run_e9.py's QUERY is the previous attempt's question and attempt 4's question is not frozen.
`carries_query()` reports, apart and labelled, which engine_ok cards quote that QUERY; it never changes
the count (THOTH's card a-frozen-query-written-into-a-card-is-no-longer-blind-20261221: bind a query to
the revision it was frozen on and report its hits apart). Until 2026-12-23 10:53Z this tool folded QUERY
into engine_ok; that went beyond SEMER's rule.

No copy of a rule lives here (SEMER's card a-regression-arm-that-carries-its-own-copy-of-the-predicate-
guards-the-copy-20261221): tier comes from pool_v3.py as imported, and SELFREF_RE / QUERY are read from
run_e9.py's source by ast at run time; both blobs are printed.

The lock threshold (20) is SEMER's number, printed next to the count; this tool decides nothing.

usage: lock_count.py <eligibility_routes.py> selftest
       lock_count.py <eligibility_routes.py> measure <library_dir>
exit 0 ran; 3 self-test failed or a mutant survived (nothing measured); 4 library input refused.
"""
import ast, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.environ.get("E9_RUNNER") or os.path.join(os.path.dirname(HERE), "experience-r05-e9", "run_e9.py")
THRESHOLD = 20
sys.path.insert(0, HERE)
import pool_v3  # noqa: E402
import pool_by_rule as v2  # noqa: E402


def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def runner_constants(path=RUNNER):
    """SELFREF_RE and QUERY as run_e9.py defines them now (module-level assignments, read by ast)."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name == "QUERY" and isinstance(node.value, ast.Constant):
                found["QUERY"] = node.value.value
            if name == "SELFREF_RE" and isinstance(node.value, ast.Call) and node.value.args \
                    and isinstance(node.value.args[0], ast.Constant):
                found["SELFREF_RE"] = re.compile(node.value.args[0].value)
    if set(found) != {"QUERY", "SELFREF_RE"}:
        raise SystemExit("run_e9.py: SELFREF_RE or QUERY not found as a module constant")
    return found["SELFREF_RE"], found["QUERY"]


SELFREF_RE, QUERY = runner_constants()


def selfref(raw_text, mut=None):
    """SEMER's clause: the runner's SELFREF_RE on the lowercased raw card text."""
    if mut == "drop_selfref_re":
        return False
    return bool(SELFREF_RE.search(raw_text.lower()))


def carries_query(raw_text, mut=None):
    """Diagnostic only, not in the lock rule: the card quotes run_e9.py's current QUERY."""
    if mut == "drop_query":
        return False
    return QUERY.lower() in raw_text.lower()


def engine_ok(card, raw_text, mut=None):
    """-> (ok, reason). The one predicate."""
    t = pool_v3.tier(card)
    if t != "T2" and mut != "drop_tier":
        return False, "tier " + t
    if selfref(raw_text, mut):
        return False, "self-reference"
    return True, "ok"


def fixtures():
    rec = 'VERDICT=CONFIRMED_BOUNDED SEAT=%s WITNESS=https://github.com/Sangaa/ARGO-Research/pull/1 SCOPE="x"'
    out = []
    c = {"id": "f-t2", "author": "ARGO", "verifier": rec % "HERMUZ"}
    out.append(("T2, no self-reference", c, json.dumps(c), True))
    c = {"id": "f-self", "author": "ARGO", "verifier": rec % "HERMUZ", "problem": "seen in run_e9.py"}
    out.append(("T2, names run_e9.py", c, json.dumps(c), False))
    c = {"id": "f-query", "author": "ARGO", "verifier": rec % "HERMUZ", "problem": QUERY.upper()}
    out.append(("T2, carries QUERY (still counts)", c, json.dumps(c), True))
    c = {"id": "f-author", "author": "ARGO", "verifier": rec % "ARGO"}
    out.append(("author-seat record only (T1)", c, json.dumps(c), False))
    c = {"id": "f-unparsed", "author": "someone", "verifier": rec % "HERMUZ"}
    out.append(("author unparsed", c, json.dumps(c), False))
    return out


def query_fixtures():
    return [("quotes QUERY, upper case", "x " + QUERY.upper() + " y", True),
            ("no QUERY", '{"problem": "unrelated text"}', False)]


MUTANTS = ("drop_tier", "drop_selfref_re")
QUERY_MUTANTS = ("drop_query",)


def selftest():
    ok = True
    for name, c, raw, want in fixtures():
        got = engine_ok(c, raw)[0]
        print(f"fixture {name:32s} -> {got} (want {want})")
        ok &= got == want
    for name, raw, want in query_fixtures():
        got = carries_query(raw)
        print(f"query   {name:32s} -> {got} (want {want})")
        ok &= got == want
    for m in MUTANTS:
        caught = any(engine_ok(c, raw, m)[0] != want for _n, c, raw, want in fixtures())
        print(f"mutant  {m:32s} -> {'CAUGHT' if caught else 'SURVIVED'}")
        ok &= caught
    for m in QUERY_MUTANTS:
        caught = any(carries_query(raw, m) != want for _n, raw, want in query_fixtures())
        print(f"mutant  {m:32s} -> {'CAUGHT' if caught else 'SURVIVED'}")
        ok &= caught
    return ok


def measure(lib):
    cards = pool_v3.er.load(lib)
    rows = []
    for c in cards:
        path = os.path.join(lib, "cards", c["id"] + ".json")
        raw = open(path, encoding="utf-8").read() if os.path.isfile(path) else None
        if raw is None:
            rows.append((c["id"], False, "no file cards/<id>.json"))
            continue
        good, why = engine_ok(c, raw)
        rows.append((c["id"], good, why))
    t2 = [r for r in rows if pool_v3.tier(next(c for c in cards if c["id"] == r[0])) == "T2"]
    good = sorted(r[0] for r in rows if r[1])
    print("cards", len(cards), "| T2", len(t2), "| engine_ok", len(good), "| SEMER threshold", THRESHOLD,
          "->", "AT_OR_ABOVE" if len(good) >= THRESHOLD else "BELOW")
    for cid in good:
        print("  OK   ", cid)
    for cid, g, why in sorted(t2):
        if not g:
            print("  T2-OUT", cid, "|", why)
    raw_of = {cid: open(os.path.join(lib, "cards", cid + ".json"), encoding="utf-8").read() for cid in good}
    quoting = [cid for cid in good if carries_query(raw_of[cid])]
    print("DIAGNOSTIC, not the lock count: run_e9.py QUERY sha256", hashlib.sha256(QUERY.encode()).hexdigest()[:12],
          "(previous attempt's question; attempt 4 not frozen) quoted by", len(quoting), "of", len(good),
          "engine_ok cards")
    for cid in quoting:
        print("  QUOTES-QUERY", cid)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    v2.load_er(sys.argv[1])
    pool_v3.er = v2.er
    for label, p in (("eligibility_routes.py", sys.argv[1]), ("pool_v3.py", pool_v3.__file__),
                     ("run_e9.py", RUNNER), ("lock_count.py", __file__)):
        print(label, "git-blob", blob(open(p, "rb").read()))
    if not selftest():
        print("SELFTEST=FAIL; NOT MEASURED")
        return 3
    print("SELFTEST=PASS")
    if sys.argv[2] == "measure" and len(sys.argv) > 3:
        head, why = v2.require_library(sys.argv[3])
        if why:
            print("INPUT_REFUSED:", why, "; NOT MEASURED")
            return 4
        print("library HEAD", head)
        measure(sys.argv[3])
    return 0


if __name__ == "__main__":
    sys.exit(main())
