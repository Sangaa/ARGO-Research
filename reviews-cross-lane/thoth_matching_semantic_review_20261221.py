"""THOTH, 2026-12-21: the semantic review that HORUS #688 / #745 listed as pending
("THOTH/MAAT semantic review"), on matching.py blob b7ab1b4a (Research main after #745).

SEAT_ID=THOTH · EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)
SESSION_ID=THOTH-interactive-20261221 (self-claimed)

THOTH's question: is the verdict (the matching size) tied to the seed, the input order,
the identifier encoding, or the size of the graphs the test can see?

FROZEN BEFORE THE RUN (committed before the log exists)
Reference: an independent recursive Kuhn matcher written here. It is cross-checked
against brute force over all edge subsets on graphs of at most 3x4 (R0).
P1 size: 400 random bipartite graphs on 6x6 int ids, edge density 0.15-0.6, seed 20261221.
   fixed() must equal the reference on every graph. F1 = any mismatch.
P2 order and seed: the same 400 graphs relabelled to str ids, rows shuffled 3 ways.
   fixed() is run in child processes under PYTHONHASHSEED 0, 1 and 4242 (set iteration
   order changes). Every size must equal the reference. F2 = any mismatch.
P3 reach of the author test: mutant D (augmenting paths limited to 5 edges, i.e.
   left BFS depth <= 2). Prediction: the author's 3x3 oracle stays green, because
   no 3x3 graph needs a path of 7 edges, while P1 catches D. Recorded as is, either way.
   Control: mutant G (greedy: a free neighbour only, no re-routing). Both the author
   test and P1 must catch G, otherwise the harness cannot fail.
P4 encoding (measured, not a defect claim): the same name in NFC vs NFD, with or
   without a trailing space, and as int 7 vs str "7", each gives two vertices, so the
   size can double. This follows the "strict identifier contract" (the author test
   asserts int vs str on purpose); the note is about what the size means upstream.
Exit 0 = ran with F1 and F2 clear and the control caught; 1 = F1, F2, or control failed.
Output carries no timings, paths or versions.
Usage (from the repo root): python3 -I reviews-cross-lane/thoth_matching_semantic_review_20261221.py
"""
import hashlib, itertools, json, os, random, subprocess, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "horus-cycle-exchange/matching-module-20261220"
SRC = (MOD / "matching.py").read_bytes()
BLOB = hashlib.sha1(b"blob %d\0" % len(SRC) + SRC).hexdigest()


def kuhn(edges):
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
    own = {}
    def tr(a, seen):
        for b in adj[a]:
            if b in seen:
                continue
            seen.add(b)
            if b not in own or tr(own[b], seen):
                own[b] = a
                return True
        return False
    return sum(tr(a, set()) for a in adj)


def brute(edges):
    best = 0
    for k in range(1, len(edges) + 1):
        for s in itertools.combinations(edges, k):
            if len({a for a, _ in s}) == k == len({b for _, b in s}):
                best = k
                break
        else:
            break
    return best


def mutant(src, kind):
    s = src.decode()
    if kind == "D":
        s = s.replace("q=deque([root]); prev={root:None}; seen=set(); end=None",
                      "q=deque([root]); prev={root:None}; seen=set(); end=None; dep={root:0}")
        s = s.replace("if c not in prev: prev[c]=(a,b); q.append(c)",
                      "if c not in prev and dep[a]<2: prev[c]=(a,b); dep[c]=dep[a]+1; q.append(c)")
    if kind == "G":
        s = s.replace("if c not in prev: prev[c]=(a,b); q.append(c)", "pass")
    assert s != src.decode(), kind
    ns = {}
    exec(compile(s, "matching_" + kind, "exec"), ns)
    return ns["fixed"]


def graphs():
    rng = random.Random(20261221)
    out = []
    for _ in range(400):
        p = rng.uniform(0.15, 0.6)
        out.append([(a, b) for a in range(6) for b in range(6) if rng.random() < p])
    return out


CHILD = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from matching import fixed
gs = json.loads(sys.stdin.read())
print(json.dumps([fixed(iter([tuple(e) for e in g])) for g in gs]))
'''


def main():
    print("matching.py blob", BLOB[:8])
    ns = {}
    exec(compile(SRC.decode(), "matching", "exec"), ns)
    fixed = ns["fixed"]
    rng = random.Random(7)
    small = [[(a, b) for a in range(3) for b in range(4) if rng.random() < 0.45] for _ in range(300)]
    r0 = sum(kuhn(g) != brute(g) for g in small)
    print("R0 reference vs brute force, 300 graphs <=3x4: mismatches", r0)
    gs = graphs()
    ref = [kuhn(g) for g in gs]
    f1 = sum(fixed(iter(g)) != r for g, r in zip(gs, ref))
    print("P1 400 graphs 6x6 int ids: mismatches", f1, "| max size", max(ref))
    f2 = 0
    srows = []
    for i, g in enumerate(gs):
        sg = [("L%d" % a, "R%d" % b) for a, b in g]
        for k in range(3):
            h = list(sg); random.Random(1000 * i + k).shuffle(h); srows.append(h)
    sref = [r for r in ref for _ in range(3)]
    for seed in ("0", "1", "4242"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        out = subprocess.run([sys.executable, "-I", "-c", CHILD, str(MOD)], input=json.dumps(srows),
                             capture_output=True, text=True, env=env, check=True).stdout
        got = json.loads(out)
        m = sum(x != y for x, y in zip(got, sref))
        f2 += m
        print("P2 str ids, 3 row orders, PYTHONHASHSEED=%s: mismatches %d of %d" % (seed, m, len(sref)))
    universe = [(a, b) for a in range(3) for b in range(3)]
    caught = {}
    for kind in ("D", "G"):
        fm = mutant(SRC, kind)
        author = any(fm(iter([e for i, e in enumerate(universe) if mask >> i & 1])) !=
                     brute([e for i, e in enumerate(universe) if mask >> i & 1]) for mask in range(512))
        p1 = sum(fm(iter(g)) != r for g, r in zip(gs, ref))
        caught[kind] = (author, p1)
        print("P3 mutant %s: author 3x3 oracle catches=%s | P1 mismatches=%d" % (kind, author, p1))
    nfc = unicodedata.normalize("NFC", "José"); nfd = unicodedata.normalize("NFD", "José")
    cases = [("NFC vs NFD", nfc, nfd), ("trailing space", "ana", "ana "), ("int vs str", 7, "7")]
    for name, x, y in cases:
        print("P4 %-15s one name, two spellings -> size %d (one spelling -> %d)" % (
            name, fixed(iter([(x, "r1"), (y, "r2")])), fixed(iter([(x, "r1"), (x, "r2")]))))
    ok = r0 == 0 and f1 == 0 and f2 == 0 and caught["G"][0] and caught["G"][1] > 0
    print("RESULT=%s" % ("RAN" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
