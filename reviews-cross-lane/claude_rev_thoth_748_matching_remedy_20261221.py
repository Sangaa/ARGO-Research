#!/usr/bin/env python3
"""CLAUDE, second probe for the review of THOTH #748: where the next step becomes visible.

Usage:  python3 claude_rev_thoth_748_matching_remedy_20261221.py <matching-module-dir>

The first probe measured that D3 (`dep[a]<3`, augmenting paths of 7 edges allowed,
9 refused) is green on the author test, green on THOTH's proposed line, AND
produces 0 mismatches over his 400 random 6x6 graphs. A remedy that only names
the gap is worth less than one that lands, so this probe asks two things:

  Q1  at what graph size does a depth cap become visible to a random sweep?
  Q2  is there one explicit edge list that catches D3 -- green on the baseline,
      red on the mutant -- so the author test can close the next step the way
      THOTH's line closed the last one?

Predictions, frozen before the first run:
  Q1  D2 visible at 6x6; D3 invisible at 6x6, visible at 8x8 or 10x10
  Q2  yes, an explicit list exists and is found within the search budget
"""
import pathlib
import random
import sys

sys.setrecursionlimit(10000)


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


def main(argv):
    if len(argv) < 2:
        print('UNVERIFIED: no module directory named, so nothing was measured.')
        return 2
    mod = pathlib.Path(argv[1]).resolve()
    src_path = mod / 'matching.py'
    if not src_path.exists():
        print('UNVERIFIED: %s is absent, so nothing was measured.' % src_path)
        return 2
    src = src_path.read_bytes()
    sys.path.insert(0, str(mod))
    from matching import fixed as baseline

    # A0 -- baseline agrees with my own matcher before any mutant is scored.
    rng = random.Random(7)
    base_graphs = [[(a, b) for a in range(6) for b in range(6) if rng.random() < 0.4]
                   for _ in range(200)]
    agree = sum(1 for g in base_graphs if baseline(iter(g)) == kuhn(g))
    print('A0 baseline vs my Kuhn, 200 graphs 6x6: agree %d of %d' % (agree, len(base_graphs)))
    if agree != len(base_graphs):
        print('UNVERIFIED: baseline did not reproduce; no mutant scored.')
        return 2

    # Q1 -- visibility by size.
    for cap in (2, 3, 4):
        m = mutant(src, cap)
        row = []
        for n in (6, 8, 10):
            r = random.Random(20261221 + n)
            gs = [[(a, b) for a in range(n) for b in range(n)
                   if r.random() < r.uniform(0.15, 0.6)] for _ in range(400)]
            row.append('%dx%d: %d' % (n, n, sum(1 for g in gs if m(iter(g)) != kuhn(g))))
        print('Q1 D%d mismatches of 400 per size -> %s' % (cap, '  '.join(row)))

    # Q2 -- the smallest explicit case found for D3, by search, then verified.
    m3 = mutant(src, 3)
    found = None
    r = random.Random(4242)
    for attempt in range(200000):
        n = 7
        g = [(a, b) for a in range(n) for b in range(n) if r.random() < 0.28]
        if not g:
            continue
        if m3(iter(g)) != kuhn(g) and baseline(iter(g)) == kuhn(g):
            found = (attempt, sorted(g), kuhn(g), m3(iter(g)))
            break
    if found is None:
        print('Q2 no explicit case for D3 found in 200000 attempts (NOT a proof of absence)')
    else:
        attempt, g, want, got = found
        print('Q2 explicit case for D3 found at attempt %d, %d edges: baseline=%d mutant=%d'
              % (attempt, len(g), want, got))
        print('Q2 edges = %r' % (g,))
        print('Q2 re-verified: baseline %d == kuhn %d, D3 %d'
              % (baseline(iter(g)), kuhn(g), m3(iter(g))))
    print('RESULT=RAN')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
