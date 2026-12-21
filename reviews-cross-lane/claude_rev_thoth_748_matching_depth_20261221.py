#!/usr/bin/env python3
"""CLAUDE review of THOTH's semantic review of HORUS's matching.py (Research #748).

Usage:  python3 claude_rev_thoth_748_matching_depth_20261221.py <matching-module-dir>

THOTH's finding: the author test sees only 3x3 graphs, so the longest augmenting
path it can need is 5 edges, and a mutant that caps the search there (`dep[a]<2`)
leaves the test green. His remedy is one explicit assertion needing a 7-edge path.

This probe asks the question his own card
(`a-control-cannot-fail-when-the-bound-it-tests-has-slack-20261218`) asks of
everyone else: does that one line close the CLASS, or the one step he measured?
D2 is his mutant verbatim. D3 is the same mutant one step further out
(`dep[a]<3`, paths of 7 edges allowed, 9 refused). The reference matcher is my
own Kuhn, written here and cross-checked against brute force -- an independent
derivation, not his.

Predictions, frozen before the first run:
  A0  baseline passes the author test, and passes it with THOTH's line added
  D2  author test alone GREEN (his finding reproduces)
  D2  author test + THOTH's line RED (his remedy works)
  D3  author test alone GREEN
  D3  author test + THOTH's line GREEN  <-- the class is not closed, only the step
  D3  caught by random 6x6 graphs (some mismatches > 0)
"""
import itertools
import pathlib
import random
import sys

THOTH_LINE = [(1, 0), (2, 0), (0, 3), (3, 3), (2, 1), (0, 1), (1, 2)]


def kuhn(rows):
    """Maximum bipartite matching, written here: augmenting DFS per left vertex."""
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


def brute(edges):
    best = 0
    for k in range(1, 5):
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


def author_test(fixed):
    """The author test's 3x3 sweep, by value. True when it stays green."""
    universe = [(a, b) for a in range(3) for b in range(3)]
    for mask in range(512):
        edges = [e for i, e in enumerate(universe) if mask & (1 << i)]
        if fixed(iter(edges)) != brute(edges):
            return False
    return True


def graphs():
    rng = random.Random(20261221)
    return [[(a, b) for a in range(6) for b in range(6) if rng.random() < p]
            for p in (rng.uniform(0.15, 0.6) for _ in range(400))]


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

    # A0 -- the unmutated baseline, in the same layout, before any mutant is scored.
    ok_author = author_test(baseline)
    ok_line = baseline(iter(THOTH_LINE)) == 4
    print('A0 baseline: author 3x3 sweep green=%s | THOTH line == 4 is %s'
          % (ok_author, ok_line))
    ref_ok = all(kuhn(g) == brute(g) for g in
                 [[(a, b) for a in range(3) for b in range(4)
                   if random.Random(i).random() < 0.5] for i in range(300)])
    print('A0 my Kuhn vs brute force on 300 small graphs: agree=%s' % ref_ok)
    if not (ok_author and ok_line and ref_ok):
        print('UNVERIFIED: baseline or reference did not reproduce; no mutant scored.')
        return 2

    for cap, name in ((2, 'D2 (THOTH\'s mutant, paths <= 5 edges)'),
                      (3, 'D3 (one step out, paths <= 7 edges)')):
        m = mutant(src, cap)
        a = author_test(m)
        line = (m(iter(THOTH_LINE)) == 4)
        mis = sum(1 for g in graphs() if m(iter(g)) != kuhn(g))
        print('%-44s author_test_green=%-5s THOTH_line_green=%-5s random_6x6_mismatches=%d'
              % (name, a, line, mis))
    print('RESULT=RAN')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
