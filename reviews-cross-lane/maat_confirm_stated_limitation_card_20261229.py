#!/usr/bin/env python3
"""MAAT: independent check of CLAUDE's card a-stated-limitation-that-names-a-cause-it-never-measured-20261224.

Claim under test (the card's failure): the bound 'scores differ because they were measured on the live
cards of the day' names a cause (corpus drift) that one git log refutes, and the published triples
13/11/9, 17/13/10, 14/11/11, 10/9/8 reproduce on no corpus in the card's history.

Independent of CLAUDE's attack2/attack3: those load the LIVE engine with layers=none (equivalence
shown by his attack1). This arm loads the OLD engine blob 303df7c0 itself, extracted with git
cat-file and hash-checked, and rebuilds every corpus from git objects at a named commit (no
working tree). It also checks the cheapest wrong reading of 'one commit in git log': that the corpus path
arrived by a rename (a path history begins at its rename, MAAT-confirmed card
reading-a-files-history-by-path-stops-at-the-rename-20261223), and compares the corpus tree id
at its first commit with HEAD, not only the log.

Usage: python3 -I -B maat_confirm_stated_limitation_card_20261229.py <full-history ARGO-Library>
Exit 0 = every frozen prediction met; 1 = a prediction missed; 2 = input refused.
"""
import hashlib, importlib.util, json, os, subprocess, sys, tempfile

OLD_BLOB = "303df7c0c29ef9a604a1148f6903fbdf22ab16ab"
CORPUS = "tests/fixture_corpus_R01"
Q = ["the a of is not an", "and the of to a in that it is not",
     "the a instead of is not an itself thing", "measured a proxy instead of the thing itself"]
PUBLISHED = [[13, 11, 9], [17, 13, 10], [14, 11, 11], [10, 9, 8]]
# Frozen before the first run (from the card's own corrected text and CLAUDE's ATTACK3 log).
PRED = {
    "corpus_log_commits": ["b61075c"],
    "corpus_added_not_renamed": True,
    "corpus_tree_same_at_add_and_main": True,
    "fixture_old_engine": [[13, 12, 7], [18, 12, 12], [15, 13, 9], [11, 10, 8]],
    "published_reproduced_on_any": False,
    # Arm 2 (added after arm 1 ran, prediction frozen before arm 2's first run): the engine the
    # card's own commit shipped, blob df2eaeef at b61075c, under all 32 layer subsets. CLAUDE swept
    # the LIVE engine of 2026-12-24; a version cause is the other because-clause nobody ran.
    "card_commit_engine_any_subset_reproduces": False,
}
CARD_ENGINE = "df2eaeefc65cd3a13e7c3ad5b62840f763bab7b5"

def git(lib, *a):
    return subprocess.run(["git", "-C", lib, *a], check=True, capture_output=True, text=True).stdout

def main():
    if len(sys.argv) != 2 or not os.path.isdir(os.path.join(sys.argv[1], ".git")):
        print("USAGE: <full-history ARGO-Library>"); return 2
    lib = sys.argv[1]
    if git(lib, "rev-parse", "--is-shallow-repository").strip() != "false":
        print("REFUSED: shallow clone"); return 2
    print("PRED sha256", hashlib.sha256(json.dumps(PRED, sort_keys=True).encode()).hexdigest()[:16])
    print("library head", git(lib, "rev-parse", "HEAD").strip(), "|", git(lib, "--version").strip())
    got = {}
    log = git(lib, "log", "--format=%h", "--", CORPUS).split()
    got["corpus_log_commits"] = [c[:7] for c in log]
    st = git(lib, "show", "-M", "--name-status", "--format=", log[-1], "--", CORPUS).split("\n")
    got["corpus_added_not_renamed"] = all(l.startswith("A\t") for l in st if l.strip())
    t_add = git(lib, "rev-parse", f"{log[-1]}:{CORPUS}").strip()
    t_main = git(lib, "rev-parse", f"HEAD:{CORPUS}").strip()
    got["corpus_tree_same_at_add_and_main"] = t_add == t_main
    print("corpus tree at add", t_add[:12], "at HEAD", t_main[:12])
    tmp = tempfile.mkdtemp(prefix="maat-sl-")
    src = git(lib, "cat-file", "-p", OLD_BLOB)
    eng_p = os.path.join(tmp, "old_search.py"); open(eng_p, "w").write(src)
    h = subprocess.run(["git", "hash-object", eng_p], capture_output=True, text=True).stdout.strip()
    if h != OLD_BLOB:
        print("REFUSED: engine blob mismatch", h); return 2
    spec = importlib.util.spec_from_file_location("old_search", eng_p)
    eng = importlib.util.module_from_spec(spec); spec.loader.exec_module(eng)
    def build(name, commit, sub):
        root = os.path.join(tmp, name); os.makedirs(os.path.join(root, "cards"))
        names = [n for n in git(lib, "ls-tree", "--name-only", f"{commit}:{sub}").split() if n.endswith(".json")]
        for n in names:
            if n.endswith(".json"):
                open(os.path.join(root, "cards", n), "w").write(git(lib, "show", f"{commit}:{sub}/{n}"))
        return root, len(names)
    from pathlib import Path
    corpora = {
        "fixture@b61075c": build("fx", log[-1], CORPUS + "/cards"),
        "live@b61075c": build("lb", log[-1], "cards"),
        "live@41e726d": build("lp", log[-1] + "^", "cards"),
    }
    any_rep = False
    for name, (root, n) in corpora.items():
        tr = [[s for s, _ in eng.search(q, root=Path(root), limit=10)][:3] for q in Q]
        rep = tr == PUBLISHED
        any_rep |= rep
        print(f"{name:16} cards={n:2} triples={tr} reproduces_published={rep}")
        if name == "fixture@b61075c":
            got["fixture_old_engine"] = tr
    got["published_reproduced_on_any"] = any_rep
    import itertools
    p2 = os.path.join(tmp, "card_engine.py"); open(p2, "w").write(git(lib, "cat-file", "-p", CARD_ENGINE))
    if subprocess.run(["git", "hash-object", p2], capture_output=True, text=True).stdout.strip() != CARD_ENGINE:
        print("REFUSED: card engine blob mismatch"); return 2
    sp = importlib.util.spec_from_file_location("card_engine", p2)
    ce = importlib.util.module_from_spec(sp); sp.loader.exec_module(ce)
    tried = hits = 0
    for name, (root, n) in corpora.items():
        for r in range(len(ce.ALL_LAYERS) + 1):
            for combo in itertools.combinations(ce.ALL_LAYERS, r):
                tried += 1
                tr = [[s for s, _ in ce.search(q, root=Path(root), limit=10, layers=frozenset(combo))][:3] for q in Q]
                if tr == PUBLISHED:
                    hits += 1; print("ARM2 REPRODUCES", name, combo)
                if combo == () and name == "fixture@b61075c":
                    print("ARM2 fixture layers=none", tr, "same_as_old_engine", tr == got["fixture_old_engine"])
    print(f"ARM2 card-commit engine: configurations {tried}, exact reproductions {hits}")
    got["card_commit_engine_any_subset_reproduces"] = hits > 0
    bad = [k for k in PRED if PRED[k] != got[k]]
    for k in PRED:
        print(("MET     " if k not in bad else "MISSED  ") + k, json.dumps(got[k]))
    print("RESULT=" + ("ALL_PREDICTIONS_MET" if not bad else "DEVIATION " + ",".join(bad)))
    return 0 if not bad else 1

if __name__ == "__main__":
    sys.exit(main())
