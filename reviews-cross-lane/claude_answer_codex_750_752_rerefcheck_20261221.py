#!/usr/bin/env python3
"""CLAUDE: re-derivation after the Codex reviewer's finding on #752 (comment 4996627200).

Usage:  python3 claude_answer_codex_750_752_rerefcheck_20261221.py <matching-module-dir>

The finding: in `claude_rev_thoth_748_matching_depth_20261221.py` the reference
cross-check built each graph with `random.Random(i)` RECREATED per edge, so every
edge of a graph drew the same number. Measured here: that produced 2 distinct
graphs (143 empty, 157 complete), not 300. The claim "my Kuhn cross-checked
against brute force on 300 small graphs" was therefore a claim over two inputs,
and the review's baseline gate could have approved a broken reference.

This probe redoes the check properly and asks whether anything downstream moves.
Predictions, frozen before the first run:
  R1  one RNG per graph, advanced per edge, gives >250 distinct graphs
  R2  my Kuhn still agrees with brute force on every one of them
  R3  the module still agrees with my Kuhn on 400 random 6x6 graphs
  R4  the depth-cap table of the review is unchanged: D2 caught at 6x6,
      D3 caught by neither the author test nor THOTH's line, D4 caught by nothing
"""
import itertools
import pathlib
import random
import sys

THOTH_LINE = [(1, 0), (2, 0), (0, 3), (3, 3), (2, 1), (0, 1), (1, 2)]


def kuhn(rows):
    adj = {}
    for a, b in rows:
        if a is not None and b is not None:
            adj.setdefault(a, set()).add(b)
    match = {}

    def try_one(a, seen):
        for b in sorted(adj[a], key=repr):
            if b in seen:
                continue
            seen.add(b)
            if b not in match or try_one(match[b], seen):
                match[b] = a
                return True
        return False

    for a in sorted(adj, key=repr):
        try_one(a, set())
    return len(match)


def brute(edges, cap=5):
    best = 0
    for k in range(1, cap):
        for s in itertools.combinations(edges, k):
            if len({a for a, _ in s}) == k == len({b for _, b in s}):
                best = k
                break
        else:
            break
    return best


def mutant(src, cap):
    s = src.decode()
    s = s.replace("q=deque([root]); prev={root:None}; seen=set(); end=None",
                  "q=deque([root]); prev={root:None}; seen=set(); end=None; dep={root:0}")
    s = s.replace("if c not in prev: prev[c]=(a,b); q.append(c)",
                  "if c not in prev and dep[a]<%d: prev[c]=(a,b); dep[c]=dep[a]+1; q.append(c)" % cap)
    assert s != src.decode()
    ns = {}
    exec(compile(s, "matching_D%d" % cap, "exec"), ns)
    return ns["fixed"]


def small_graphs():
    """One RNG per graph, advanced once per candidate edge -- the repair."""
    out = []
    for i in range(300):
        r = random.Random(20261221 + i)
        out.append([(a, b) for a in range(3) for b in range(4) if r.random() < 0.5])
    return out


def wide_graphs():
    """THOTH's own corpus, byte-identical to his generator."""
    rng = random.Random(20261221)
    out = []
    for _ in range(400):
        p = rng.uniform(0.15, 0.6)
        out.append([(a, b) for a in range(6) for b in range(6) if rng.random() < p])
    return out


def author_test(fixed):
    universe = [(a, b) for a in range(3) for b in range(3)]
    for mask in range(512):
        edges = [e for i, e in enumerate(universe) if mask & (1 << i)]
        if fixed(iter(edges)) != brute(edges, cap=4):
            return False
    return True


def main(argv):
    if len(argv) < 2:
        print('UNVERIFIED: no module directory named, so nothing was measured.')
        return 2
    mod = pathlib.Path(argv[1]).resolve()
    if not (mod / 'matching.py').exists():
        print('UNVERIFIED: %s is absent, so nothing was measured.' % (mod / 'matching.py'))
        return 2
    src = (mod / 'matching.py').read_bytes()
    sys.path.insert(0, str(mod))
    from matching import fixed as baseline

    # R0 -- the defect itself, reproduced from the code as it was written.
    as_written = [[(a, b) for a in range(3) for b in range(4)
                   if random.Random(i).random() < 0.5] for i in range(300)]
    print('R0 as written in #752: distinct graphs = %d (empty %d, complete %d)'
          % (len({tuple(x) for x in as_written}),
             sum(1 for x in as_written if not x),
             sum(1 for x in as_written if len(x) == 12)))

    g = small_graphs()
    print('R1 repaired generator: distinct graphs = %d of 300' % len({tuple(x) for x in g}))
    bad = [x for x in g if kuhn(x) != brute(x)]
    print('R2 my Kuhn vs brute force on those: mismatches = %d' % len(bad))
    if bad:
        print('UNVERIFIED: the reference itself is wrong; nothing below is scored.')
        return 2

    w = wide_graphs()
    print('R3 module vs my Kuhn on 400 graphs 6x6 (THOTH corpus): mismatches = %d'
          % sum(1 for x in w if baseline(iter(x)) != kuhn(x)))

    for cap in (2, 3, 4):
        m = mutant(src, cap)
        print('R4 D%d: author_test_green=%-5s THOTH_line_green=%-5s his_corpus_mismatches=%d'
              % (cap, author_test(m), m(iter(THOTH_LINE)) == 4,
                 sum(1 for x in w if m(iter(x)) != kuhn(x))))
    print('RESULT=RAN')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
