#!/usr/bin/env python3
"""Validator for hermuz-retrieval-trace/trace.py (HERMUZ). Runs in CI with nothing outside this repository.

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle).

The search code is the real Library search.py the published receipts executed (blob 6aa4603c, kept in
experience-r05/witness). The cards are made up for this file. The receipt is written from that real search's
output, in the shape the engine writes. The published receipts themselves need the Library history, so their six
traces are kept as probes in hermuz-retrieval-trace/published/ and re-run by hand (README).

Arms: clean receipts TRACE (word, ask-look and code question); each tamper REFUSES with its own tag. Mutants: each guard is removed by ast, one at a
time, the mutation is confirmed to have changed the source, and the tamper that guard exists for must then TRACE
(exit 0) -- so no neighbouring guard catches it instead (Codex on #917 found SCORE_PARITY shadowed by the split guard).
"""
import ast, copy, contextlib, hashlib, io, json, shutil, tempfile, types, unittest, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "hermuz-retrieval-trace" / "trace.py"
SEARCH = ROOT / "experience-r05" / "witness" / "thoth_full_search_witness" / "tools" / "search.py"

CARDS = {
    "hz-a-20261226": (["guard", "test", "coverage"], "a guard needs a test"),
    "hz-b-20261226": (["guard", "mutant"], "a mutant survives"),
    "hz-c-20261226": (["coverage"], "coverage alone"),
    "hz-d-20261226": (["test"], "unrelated title"),
    # matches no query word, so it is never in a window: the path tamper moves THIS card, and nothing but the
    # path guard reads its path (ARGO's arm on #918 8102481318: "a card not in the window")
    "hz-e-20261226": (["nothing"], "outside every window"),
    # matches no word either: with hz-e it forms the code window's score-0 tail, which the engine orders by id
    "hz-f-20261226": (["nothing"], "outside every word window too"),
}
STATUS = {"hz-e-20261226": "VERIFIED_BOUNDED", "hz-a-20261226": "SOURCE_ONLY", "hz-b-20261226": "VERIFIED_BOUNDED",
          "hz-c-20261226": "VERIFIED_BOUNDED", "hz-d-20261226": "VERIFIED_BOUNDED", "hz-f-20261226": "VERIFIED_BOUNDED"}
QUERY = "guard test coverage mutant"


def load(source):
    m = types.ModuleType("trace_under_test")
    m.__file__ = str(TOOL)
    exec(compile(source, str(TOOL), "exec"), m.__dict__)
    return m


def run(module, receipt, library):
    p = Path(tempfile.mkdtemp()) / "r.json"
    p.write_text(json.dumps(receipt))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main(["--receipt", str(p), "--library", str(library)])
    shutil.rmtree(p.parent)
    return code, out.getvalue()


class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        lib = cls.tmp / "lib"
        (lib / "tools").mkdir(parents=True)
        (lib / "cards").mkdir()
        raw_search = SEARCH.read_bytes()
        (lib / "tools" / "search.py").write_bytes(raw_search)
        manifest = {}
        for cid, (mech, title) in CARDS.items():
            card = {"id": cid, "status": STATUS[cid], "mechanisms": mech, "title": title,
                    "problem": "x", "failure": "x", "correction": "x", "transfer": "x"}
            raw = json.dumps(card).encode()
            (lib / "cards" / (cid + ".json")).write_bytes(raw)
            manifest["cards/%s.json" % cid] = {"git_blob": hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(),
                                               "sha256": hashlib.sha256(raw).hexdigest()}
        cls.lib = lib
        # the escape target: read from lib/cards/../../<name> (= cls.tmp/<name>), written by an unguarded tool to
        # <temp root>/cards/../../<name> (= the system temp dir/<name>), outside its own temporary directory
        cls.escape = "hz-escape-%s.json" % uuid.uuid4().hex
        (cls.tmp / cls.escape).write_bytes((lib / "cards" / "hz-e-20261226.json").read_bytes())
        tool = load(TOOL.read_bytes())
        search = types.ModuleType("s"); search.__file__ = str(lib / "tools" / "search.py"); exec(compile(raw_search, "s", "exec"), search.__dict__)
        layers = sorted(search.DEFAULT_LAYERS)
        rows = search.search(QUERY, root=lib, limit=5, layers=layers, with_concepts=True)
        considered = []
        for score, card, matched in rows:
            # English fixture words, no article or alias forms: the folded words are the matched forms themselves
            considered.append({"id": card["id"], "score": score, "status": card["status"],
                               "matched_query_words": sorted(matched),
                               "match_strength": "MULTI_TOKEN" if len(matched) >= 2 else "WEAK_MATCH"})
        selected = next(c["id"] for c in considered if c["status"] == "VERIFIED_BOUNDED" and c["match_strength"] == "MULTI_TOKEN")
        cls.receipt = {"source_blob": tool.git_blob(raw_search), "executed_sha256": hashlib.sha256(raw_search).hexdigest(),
                       "corpus_manifest": manifest, "corpus_manifest_sha256": tool.manifest_digest(manifest), "query": QUERY,
                       "options": {"layers": layers}, "results": [], "selected": None, "requested_id": None,
                       "selection": {"mode": "AUTO", "selected_id": selected, "considered": considered}}
        # the same search as one ask-look step, for the trail/searched length guard
        cls.asklook = copy.deepcopy(cls.receipt)
        cls.asklook["ask_look"] = {"trail": {"steps": [{"route": "words", "question": QUERY, "code": None, "why": "w",
                                                        "card": selected, "look": "RELEVANT", "reason": "r"}]},
                                   "searched": [{"question": QUERY, "considered": copy.deepcopy(considered)}]}
        # a CODE question: its window is the search filtered to a code, so rows may be missing but none may move.
        # hz-b is left out (a non-member), so the window is not a prefix of the search -- a prefix-only check refuses
        # this clean receipt. No fixture had a code before (CLAUDE, Research #130 8109954573: the order guard sat
        # inside `if code is None`, and the only ask_look fixture had "code": None).
        by_id = {c["id"]: c for c in considered}
        code_window = [copy.deepcopy(by_id[i]) for i in ("hz-a-20261226", "hz-c-20261226", "hz-d-20261226")]
        # then the coded cards that matched no word, score 0, by id (the engine's _coded(); Codex on #924: a guard
        # checking only the search's ranking refused this valid tail)
        code_window += [{"id": i, "score": 0, "status": "VERIFIED_BOUNDED", "matched_query_words": [],
                         "match_strength": "WEAK_MATCH"} for i in ("hz-e-20261226", "hz-f-20261226")]
        cls.codeq = copy.deepcopy(cls.receipt)
        cls.codeq["ask_look"] = {"trail": {"steps": [{"route": "code", "question": QUERY, "code": "#hz-code", "why": "w",
                                                      "card": "hz-c-20261226", "look": "RELEVANT", "reason": "r"}]},
                                 "searched": [{"question": QUERY, "considered": code_window}]}
        cls.source = TOOL.read_text()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    # each tamper: (which receipt, the change, the one guard that must refuse it). A tamper that edits the manifest
    # re-seals its digest, so only the guard it is aimed at can see it (Codex on #917: no neighbour may catch it instead).
    def tampers(self):
        def reseal(x): x["corpus_manifest_sha256"] = load(self.source).manifest_digest(x["corpus_manifest"])
        def score(x): x["selection"]["considered"][0]["score"] += 1
        def order(x):
            c = x["selection"]["considered"]; c[0], c[1] = c[1], c[0]
        def select(x): x["selection"]["selected_id"] = x["selection"]["considered"][-1]["id"]
        def strength(x):
            c = x["selection"]["considered"][0]
            c["match_strength"] = "WEAK_MATCH" if c["match_strength"] == "MULTI_TOKEN" else "MULTI_TOKEN"
        def words(x):
            c = x["selection"]["considered"][0]
            c["matched_query_words"] = ["zzinvented%d" % i for i in range(len(c["matched_query_words"]))]
        def search_sha(x): x["executed_sha256"] = "0" * 64
        def card_sha(x):
            next(iter(x["corpus_manifest"].values()))["sha256"] = "0" * 64; reseal(x)
        def corpus_digest(x): x["corpus_manifest_sha256"] = "0" * 64
        def steps(x): x["ask_look"]["searched"] = []
        def code_rank(x):
            # CLAUDE's forgery, in small: swap two code-window rows and name the row now on top as the selected card
            w = x["ask_look"]["searched"][0]["considered"]; w[1], w[2] = w[2], w[1]
            x["ask_look"]["trail"]["steps"][0]["card"] = w[1]["id"]
        def card_path(x):
            m = x["corpus_manifest"]; m["cards/../../" + self.escape] = m.pop("cards/hz-e-20261226.json"); reseal(x)
        r, a, c = self.receipt, self.asklook, self.codeq
        return {"SCORE_PARITY": (r, score), "ORDER_PARITY": (r, order), "SELECTION_PARITY": (r, select),
                "STRENGTH_PARITY": (r, strength), "MATCHED_WORDS_PARITY": (r, words),
                "SEARCH_SHA256_MISMATCH": (r, search_sha), "CARD_SHA256_MISMATCH": (r, card_sha),
                "CORPUS_DIGEST_MISMATCH": (r, corpus_digest), "STEPS_LENGTH_MISMATCH": (a, steps),
                "CARD_PATH_OUTSIDE_CARDS": (r, card_path), "CODE_WINDOW_RANK": (c, code_rank)}

    def tampered(self, arm):
        base, fn = arm
        x = copy.deepcopy(base); fn(x); return x

    def test_fixture_is_not_degenerate(self):
        c = self.receipt["selection"]["considered"]
        self.assertGreaterEqual(len(c), 3)
        self.assertNotEqual(c[0]["score"], c[1]["score"], "the order tamper needs two different scores")
        self.assertNotEqual(c[0]["id"], self.receipt["selection"]["selected_id"], "a not-eligible card must sit above the selected one")
        w = [r["id"] for r in self.codeq["ask_look"]["searched"][0]["considered"]]
        self.assertNotEqual(w, [r["id"] for r in c[:len(w)]], "the code window must leave a row out, not be a prefix")
        self.assertEqual(self.codeq["ask_look"]["trail"]["steps"][0]["code"], "#hz-code", "the code fixture must carry a code")

    def test_clean_receipt_traces_and_splits_every_score(self):
        code, out = run(load(self.source), self.asklook, self.lib)
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT=TRACED", out)
        code, out = run(load(self.source), self.codeq, self.lib)
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT=TRACED", out)
        self.assertIn("code #hz-code", out)
        code, out = run(load(self.source), self.receipt, self.lib)
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT=TRACED", out)
        self.assertIn("NOT_ELIGIBLE", out)
        self.assertIn("SELECTED", out)
        t = load(self.source).trace(self.receipt, self.lib)
        for row in t["searches"][0]["rows"]:
            self.assertEqual(sum(p for _, p, _ in row["parts"]), row["score"], row["id"])

    def test_each_tamper_is_refused_with_its_own_tag(self):
        for tag, arm in self.tampers().items():
            code, out = run(load(self.source), self.tampered(arm), self.lib)
            self.assertEqual(code, 3, (tag, out))
            self.assertIn("RESULT=REFUSED " + tag, out)

    def test_every_bad_card_path_is_refused_and_nothing_is_written(self):
        outside = Path(tempfile.gettempdir()) / self.escape
        bad = [str(self.tmp / self.escape), "cards/../../" + self.escape, "cards/sub/hz-e-20261226.json",
               "cards/./hz-e-20261226.json", "cards//hz-e-20261226.json", "cards\\hz-e-20261226.json",
               "cards/..", "cards", "other/hz-e-20261226.json"]
        tool = load(self.source)
        for rel in bad:
            x = copy.deepcopy(self.receipt); m = x["corpus_manifest"]
            m[rel] = m.pop("cards/hz-e-20261226.json"); x["corpus_manifest_sha256"] = tool.manifest_digest(m)
            code, out = run(tool, x, self.lib)
            self.assertEqual(code, 3, (rel, out))
            self.assertIn("RESULT=REFUSED CARD_PATH_OUTSIDE_CARDS", out, rel)
            self.assertFalse(outside.exists(), rel)

    def test_every_published_receipt_path_is_accepted(self):
        # the rule must not refuse the house's real receipts: every manifest path in the repository passes it
        tool, seen = load(self.source), 0
        for p in sorted(ROOT.glob("experience-r05-e9/**/receipt.json")):
            for rel in json.loads(p.read_text())["corpus_manifest"]:
                self.assertTrue(tool.card_path_ok(rel), (p, rel)); seen += 1
        self.assertGreaterEqual(seen, 7, "the published receipts were not found")

    def test_code_window_tail_out_of_shape_is_refused(self):
        # the score-0 tail must stay after the matched rows, in id order, each id once; every break is CODE_WINDOW_RANK
        tool = load(self.source)
        for name, edit in (("tail out of id order", lambda w: w.__setitem__(slice(3, 5), [w[4], w[3]])),
                           ("score-0 row above a matched row", lambda w: w.insert(1, w.pop(3))),
                           # the engine builds the tail from a set of ids, so a repeated id is not its window (Codex on #926)
                           ("score-0 row repeated", lambda w: w.__setitem__(4, copy.deepcopy(w[3])))):
            x = copy.deepcopy(self.codeq); w = x["ask_look"]["searched"][0]["considered"]; edit(w)
            # the selected card follows the edit (w[0] is not eligible), so SELECTION_PARITY cannot catch it instead
            x["ask_look"]["trail"]["steps"][0]["card"] = w[1]["id"]
            code, out = run(tool, x, self.lib)
            self.assertEqual(code, 3, (name, out))
            self.assertIn("RESULT=REFUSED CODE_WINDOW_RANK", out, name)

    def test_broken_split_is_refused(self):
        bad = self.source.replace('points = 3 * ("mech" in where)', 'points = 2 * ("mech" in where)', 1)
        self.assertNotEqual(bad, self.source, "the weight mutation did not apply")
        code, out = run(load(bad), self.receipt, self.lib)
        self.assertEqual(code, 3, out)
        self.assertIn("DECOMPOSITION_PARITY", out)

    def test_each_guard_is_what_stops_its_tamper(self):
        arms = dict(self.tampers())
        arms["DECOMPOSITION_PARITY"] = None
        tree = ast.parse(self.source)
        found = set()
        for tag, arm in arms.items():
            class Drop(ast.NodeTransformer):
                hits = 0
                def visit_If(self, node):
                    self.generic_visit(node)
                    body = node.body[0] if len(node.body) == 1 else None
                    if isinstance(body, ast.Raise) and tag in ast.unparse(body):
                        Drop.hits += 1
                        return ast.Pass()
                    return node
            mutant = ast.unparse(ast.fix_missing_locations(Drop().visit(copy.deepcopy(tree))))
            self.assertEqual(Drop.hits, 1, "guard %s must be one if-raise, found %d" % (tag, Drop.hits))
            self.assertNotEqual(mutant, ast.unparse(tree), tag)
            found.add(tag)
            if arm is None:   # the split guard: break the split too, the mutant must now pass it
                mutant = mutant.replace("points = 3 * ('mech' in where)", "points = 2 * ('mech' in where)", 1)
                self.assertIn("points = 2 * ('mech' in where)", mutant)
                receipt = self.receipt
            else:
                receipt = self.tampered(arm)
            outside = Path(tempfile.gettempdir()) / self.escape
            code, out = run(load(mutant), receipt, self.lib)
            # the guard alone stopped it: without the guard the same input must TRACE, not be refused by a neighbour
            self.assertEqual(code, 0, (tag, out[:300]))
            self.assertIn("RESULT=TRACED", out, tag)
            if tag == "CARD_PATH_OUTSIDE_CARDS":   # the harm itself, looked for on disk: the exit code says 0
                self.assertTrue(outside.is_file(), "the unguarded tool should have written outside its temp dir")
                outside.unlink()
        self.assertEqual(found, set(arms))


if __name__ == "__main__":
    unittest.main()
