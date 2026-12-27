"""Reproduction for CLAUDE's reviews of HERMUZ #924 and #926 (the code-question window).

Answers Codex P1 twice over -- review comments 5064224317 on ARGO-Research #925 and 5064294264 on
#928 -- both correct and both the same defect of CLAUDE's: the two review files stated MEASURED
results (the zero-tail regression, and three guard mutations) with the method in prose and no
commands, no stdout and no environment, which AGENTS.md D requires. CLAUDE had accepted that exact
finding on #922 earlier in the same cycle and then repeated it twice; the repetition is the reason
this file exists rather than a third prose paragraph.

    python3 -I reviews-cross-lane/claude_hermuz_924_926_review_probe_20261227.py \
        --research . --library <ARGO-Library checkout WITH history, not depth 1>

Run it TWICE, from a clean checkout each time, and keep both logs:
    git checkout 8c476e46cdf9e493dde180041947113aa843062e   # #924 as merged: the regression is live
    git checkout 24b61f89ed2ba647122452546958dda8b7e05117   # #926: the repair (also current main)
The state is detected from trace.py's blob, not from an argument, so a log cannot claim the wrong one.

Expectations are frozen below, above the code, before any run. Exit 0 only if every one holds for the
detected state; 4 if trace.py is neither pinned blob.

Mutations are applied IN PLACE to trace.py and the original bytes restored and sha256-verified in a
finally block, because the suite binds TOOL to that exact path -- see Library card
a-mutant-the-harness-never-loads-is-inert-and-inertness-reads-as-green-20261227, which this cycle
produced by getting that wrong.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 04:13 Africa/Cairo),
SESSION_ID=CLAUDE-232cb7cc8b2147658f628b79b9b2b52e (self-claimed).
"""
import argparse, ast, copy, hashlib, json, pathlib, platform, subprocess, sys, tempfile, types

TOOL = "hermuz-retrieval-trace/trace.py"
SUITE = "tests/test_hermuz_retrieval_trace.py"
R5 = "experience-r05-e9/attempt5/retrieval/task1/receipt.json"
R4 = "experience-r05-e9/attempt4/retrieval/task1/receipt.json"
STATES = {"245e84e07c6c832c5fa1cea91258abcb4b8f79db": "924",
          "593ac4bdd7cf57ebf30b671521c83fa71a7d09bf": "926"}
PUBLISHED = ["attempt2", "attempt3", "attempt4_task1", "attempt4_task2", "attempt4_task3", "attempt5_task1"]
RECEIPTS = {"attempt2": "experience-r05-e9/attempt2/retrieval/receipt.json",
            "attempt3": "experience-r05-e9/attempt3/retrieval/receipt.json",
            "attempt4_task1": R4,
            "attempt4_task2": "experience-r05-e9/attempt4/retrieval/task2/receipt.json",
            "attempt4_task3": "experience-r05-e9/attempt4/retrieval/task3/receipt.json",
            "attempt5_task1": R5}

EXPECTED = {
 "924": {"Z1 clean receipt with a real score-0 coded tail": "exit 3 REFUSED CODE_WINDOW_RANK -- the regression",
         "F1 reordered code window": "exit 3 REFUSED CODE_WINDOW_RANK",
         "C1 same reorder on a receipt with no code": "exit 3 REFUSED ORDER_PARITY",
         "the six published traces": "exit 0 and zero diff on every one",
         "the suite, unmutated": "7 passed",
         "the subsequence check -> return True": "suite RED, and F1 traces exit 0"},
 "926": {"Z1 clean receipt with a real score-0 coded tail": "exit 0 TRACED -- the regression is gone",
         "F1 reordered code window": "exit 3 REFUSED CODE_WINDOW_RANK -- still closed",
         "C1 same reorder on a receipt with no code": "exit 3 REFUSED ORDER_PARITY",
         "the six published traces": "exit 0 and zero diff on every one",
         "the suite, unmutated": "8 passed",
         "ranked-rows-first condition disabled": "suite RED",
         "sorted-unique tail condition disabled": "suite RED",
         "the subsequence check -> return True": "suite RED"}}

results = {}


def run(argv, cwd):
    print("\n$ " + " ".join(str(a) for a in argv))
    p = subprocess.run([str(a) for a in argv], cwd=cwd, capture_output=True, text=True)
    body = (p.stdout or "") + (p.stderr or "")
    print(body.rstrip())
    print("exit=%d" % p.returncode)          # read from the object, never through a pipe or after a $( )
    return p.returncode, body


def score_zero_cards(research, library, n=2):
    """Cards the receipt's OWN search.py, over the receipt's OWN manifest, does not return at any score.
    Found by running it, not by assuming: these are what the engine's _coded() appends as the score-0 tail."""
    d = json.loads((research / R5).read_text())
    raw = subprocess.run(["git", "-C", str(library), "cat-file", "blob", d["source_blob"]],
                         capture_output=True, check=True).stdout
    m = types.ModuleType("traced_search"); m.__file__ = "tools/search.py@" + d["source_blob"]
    exec(compile(raw, m.__file__, "exec"), m.__dict__)
    with tempfile.TemporaryDirectory() as t:
        root = pathlib.Path(t); (root / "cards").mkdir()
        for rel, rec in d["corpus_manifest"].items():
            (root / rel).write_bytes(subprocess.run(["git", "-C", str(library), "cat-file", "blob", rec["git_blob"]],
                                                    capture_output=True, check=True).stdout)
        full = m.search(d["ask_look"]["trail"]["steps"][0]["question"], root=root,
                        limit=len(d["corpus_manifest"]), layers=frozenset(d["options"]["layers"]),
                        with_concepts=True)
    ranked = {c["id"] for _, c, _ in full}
    zero = sorted(pathlib.PurePosixPath(k).stem for k in d["corpus_manifest"]
                  if pathlib.PurePosixPath(k).stem not in ranked)
    print("search returned %d of %d manifest cards; %d are returned at no score"
          % (len(full), len(d["corpus_manifest"]), len(zero)))
    print("lowest score the search did return: %s" % full[-1][0])
    return zero[:n]


def forge(research, library, out):
    base = json.loads((research / R5).read_text())

    f1 = copy.deepcopy(base); w = f1["ask_look"]["searched"][0]["considered"]
    w.insert(0, w.pop(1)); f1["ask_look"]["trail"]["steps"][0]["card"] = w[0]["id"]
    (out / "F1.json").write_text(json.dumps(f1, ensure_ascii=False))
    print("F1: rows 0 and 1 of the code window swapped, selection renamed to the row now on top")

    c1 = json.loads((research / R4).read_text())
    assert c1.get("ask_look") is None, "the control receipt must carry no ask_look (no code on its step)"
    wc = (c1.get("selection") or {}).get("considered") or c1["results"]
    wc.insert(0, wc.pop(1)); c1["selection"]["selected_id"] = wc[0]["id"]
    (out / "C1.json").write_text(json.dumps(c1, ensure_ascii=False))
    print("C1: the same swap on a receipt whose step has no code")

    z = copy.deepcopy(base); wz = z["ask_look"]["searched"][0]["considered"]
    tail = [{"id": i, "score": 0, "eligible": True, "status": "VERIFIED_BOUNDED",
             "matched_query_words": [], "match_strength": "WEAK_MATCH"} for i in score_zero_cards(research, library)]
    wz.extend(tail)
    (out / "Z1.json").write_text(json.dumps(z, ensure_ascii=False))
    print("Z1: a CLEAN receipt -- the same window plus the engine's score-0 coded tail: %s" % [t["id"] for t in tail])


def mutants(src):
    """(label, mutated source) per guard part, each located by ast and asserted to change the file."""
    fn = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == "in_rank_order"]
    assert len(fn) == 1, "in_rank_order not found exactly once"
    out = []
    # ast.get_source_segment gives the EXACT source text, which ast.unparse does not (it
    # re-renders, so a generator expression comes back parenthesised differently and no
    # string replace matches). Found by this script failing its own assertion on first run.
    rets = [n for n in ast.walk(fn[0]) if isinstance(n, ast.Return) and isinstance(n.value, ast.Call)]
    assert len(rets) == 1, "the subsequence return not found exactly once"
    seg = ast.get_source_segment(src, rets[0])
    assert seg is not None and src.count(seg) == 1, seg
    out.append(("the subsequence check -> return True", src.replace(seg, "return True", 1)))
    for i in ast.walk(fn[0]):
        if not isinstance(i, ast.If) or not isinstance(i.test, ast.BoolOp):
            continue
        for v in i.test.values:
            cond = ast.get_source_segment(src, v)
            assert cond is not None and src.count(cond) == 1, cond
            label = ("ranked-rows-first condition disabled" if "len(matched)" in cond
                     else "sorted-unique tail condition disabled")
            # append ` and False`, never replace the test with `if False:`
            out.append((label, src.replace(cond, "(%s and False)" % cond, 1)))
    for label, mut in out:
        assert mut != src, label
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--research", default=".")
    ap.add_argument("--library", required=True)
    a = ap.parse_args()
    research, library = pathlib.Path(a.research).resolve(), pathlib.Path(a.library).resolve()
    tool = research / TOOL

    blob = subprocess.run(["git", "-C", str(research), "hash-object", TOOL],
                          capture_output=True, text=True, check=True).stdout.strip()
    state = STATES.get(blob)
    print("=" * 78)
    print("ENVIRONMENT")
    print("  python       : %s" % sys.version.replace("\n", " "))
    print("  platform     : %s" % platform.platform())
    print("  research HEAD: %s" % subprocess.run(["git", "-C", str(research), "rev-parse", "HEAD"],
                                                 capture_output=True, text=True, check=True).stdout.strip())
    print("  trace.py blob: %s  => state %s" % (blob, state or "UNKNOWN"))
    print("  library HEAD : %s" % subprocess.run(["git", "-C", str(library), "rev-parse", "HEAD"],
                                                 capture_output=True, text=True, check=True).stdout.strip())
    print("  library shallow: %s" % subprocess.run(["git", "-C", str(library), "rev-parse", "--is-shallow-repository"],
                                                   capture_output=True, text=True, check=True).stdout.strip())
    if state is None:
        print("\ntrace.py is neither pinned blob, so none of the frozen expectations apply here.")
        print("Check out 8c476e46 (#924 as merged) or 24b61f89 (#926) and run again.")
        print("\nPROBE=NOT_APPLICABLE")
        return 4
    print("\nFROZEN EXPECTATIONS for state %s (written before any run):" % state)
    for k, v in EXPECTED[state].items():
        print("  %-48s %s" % (k, v))

    dirty = subprocess.run(["git", "-C", str(research), "status", "--porcelain", "--", TOOL],
                           capture_output=True, text=True, check=True).stdout.strip()
    assert not dirty, "%s has uncommitted changes; refusing to touch it (%r)" % (TOOL, dirty)
    original = tool.read_bytes(); original_sha = hashlib.sha256(original).hexdigest()
    print("\ntrace.py sha256 before anything: %s" % original_sha)

    forged = research / "reviews-cross-lane" / "_probe_924_926_forged"
    assert not forged.exists(), "%s already exists; refusing to reuse another run's directory" % forged
    forged.mkdir(parents=True)
    applied = False
    try:
        print("\n" + "=" * 78 + "\nBUILDING THE RECEIPTS (ask_look only; no digest in the receipt covers it)")
        forge(research, library, forged)

        print("\n" + "=" * 78 + "\nTHE TOOL AS COMMITTED (state %s)" % state)
        c, o = run([sys.executable, "-I", "-B", TOOL, "--receipt", forged / "Z1.json", "--library", library], research)
        results["Z1 clean receipt with a real score-0 coded tail"] = (
            (c == 3 and "CODE_WINDOW_RANK" in o) if state == "924" else (c == 0 and "RESULT=TRACED" in o))
        c, o = run([sys.executable, "-I", "-B", TOOL, "--receipt", forged / "F1.json", "--library", library], research)
        results["F1 reordered code window"] = (c == 3 and "CODE_WINDOW_RANK" in o)
        c, o = run([sys.executable, "-I", "-B", TOOL, "--receipt", forged / "C1.json", "--library", library], research)
        results["C1 same reorder on a receipt with no code"] = (c == 3 and "ORDER_PARITY" in o)

        ok = True
        for name in PUBLISHED:
            c, o = run([sys.executable, "-I", "-B", TOOL, "--receipt", RECEIPTS[name], "--library", library], research)
            same = o == (research / ("hermuz-retrieval-trace/published/%s.txt" % name)).read_text()
            print("   vs published/%s.txt : %s" % (name, "ZERO DIFF" if same else "**DIFF**"))
            ok = ok and c == 0 and same
        results["the six published traces"] = ok

        c, o = run([sys.executable, "-I", "-m", "pytest", "-q", SUITE], research)
        want = "7 passed" if state == "924" else "8 passed"
        results["the suite, unmutated"] = (c == 0 and want in o)

        print("\n" + "=" * 78 + "\nMUTANTS, applied IN PLACE (the suite binds TOOL to this path)")
        for label, mut in mutants(original.decode()):
            if label not in EXPECTED[state]:
                print("\n-- %s: not a frozen expectation in state %s, skipped" % (label, state))
                continue
            print("\n-- %s" % label)
            tool.write_text(mut); applied = True
            print("   trace.py sha256 while mutated: %s" % hashlib.sha256(tool.read_bytes()).hexdigest())
            c, o = run([sys.executable, "-I", "-m", "pytest", "-q", SUITE], research)
            red = (c != 0)
            if label == "the subsequence check -> return True" and state == "924":
                # in state 924 this IS the whole guard, so also show the forgery traces again
                c2, o2 = run([sys.executable, "-I", "-B", TOOL, "--receipt", forged / "F1.json",
                              "--library", library], research)
                red = red and c2 == 0 and "RESULT=TRACED" in o2
            results[label] = red
            tool.write_bytes(original); applied = False
            back = hashlib.sha256(tool.read_bytes()).hexdigest()
            assert back == original_sha, "failed to restore %s" % TOOL
            print("   restored: %s" % back)
    finally:
        if applied:
            tool.write_bytes(original)
            print("\nrestored trace.py in the finally block: %s"
                  % hashlib.sha256(tool.read_bytes()).hexdigest())
        for f in forged.glob("*.json"):
            f.unlink()
        if forged.exists():
            forged.rmdir()
        print("removed the receipts this invocation created")

    print("\n" + "=" * 78 + "\nRESULT PER FROZEN EXPECTATION (state %s)" % state)
    bad = 0
    for k in EXPECTED[state]:
        got = results.get(k)
        print("  %-48s %s" % (k, "PASS" if got else ("FAIL" if got is False else "NOT RUN")))
        bad += 0 if got else 1
    print("\nPROBE=%s" % ("PASS" if bad == 0 else "FAIL(%d)" % bad))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
