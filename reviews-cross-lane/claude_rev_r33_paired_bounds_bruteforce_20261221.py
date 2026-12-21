#!/usr/bin/env python3
"""CLAUDE's independent derivation of HORUS's paired-binary bounds, by enumeration.

HORUS R33 (Research #711) computes the attainable (gains, losses) set in CLOSED
FORM from the two margins: overlap t ranges over [max(0, a+b-n), min(a,b)], and
gains = a - t, losses = b - t. Reproducing that formula would prove nothing about
it, so this probe does not use it. It enumerates every actual pair of subsets
A, B of a universe of n items with |A| = a and |B| = b, counts gains and losses
on the real sets, and compares the TRUE attainable set against what the tool's
CLI prints.

Three questions, each separately reported:

  Q1 SOUND     - is every pair the tool lists actually attainable?
  Q2 COMPLETE  - is every attainable pair listed, and are the bounds exactly the
                 extremes of the true set (sharp, not merely valid)?
  Q3 RULE      - does `attainable_pairs_rule` regenerate the listed pairs, which
                 is what a reader above the cap is told to rely on?

A bound that is merely VALID (contains the truth) passes a careless check; a
bound claimed SHARP must be ATTAINED at both ends, so Q2 tests attainment rather
than containment.

    python3 -I claude_rev_r33_paired_bounds_bruteforce_20261221.py <Research root>

Exit 0 all three hold over the whole enumerated grid, 1 otherwise.
"""
import itertools
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(sys.argv[1]).resolve()
TOOL = ROOT / 'tools/paired_binary_bounds.py'
N_MAX = 7                      # 2**7 subsets squared, filtered by size


def run(payload):
    p = subprocess.run([sys.executable, '-I', str(TOOL)], input=json.dumps(payload),
                       capture_output=True, text=True, timeout=120)
    return p


def truth(n, a, b):
    """Every (gains, losses) and every overlap reachable by REAL subsets."""
    items = range(n)
    pairs, overlaps = set(), set()
    for A in itertools.combinations(items, a):
        sa = set(A)
        for B in itertools.combinations(items, b):
            sb = set(B)
            gains = len(sa - sb)
            losses = len(sb - sa)
            pairs.add((gains, losses))
            overlaps.add(len(sa & sb))
    return pairs, overlaps


def main():
    if not TOOL.exists():
        print('UNVERIFIED: subject %s is absent, so nothing was derived.' % TOOL)
        return 2

    bad = {'Q1': [], 'Q2': [], 'Q3': []}
    cells = 0
    for n in range(1, N_MAX + 1):
        for a in range(0, n + 1):
            for b in range(0, n + 1):
                cells += 1
                p = run({'mode': 'marginal',
                         'a': {'population_size': n, 'successes': a, 'population_id': 'P'},
                         'b': {'population_size': n, 'successes': b, 'population_id': 'P'}})
                if p.returncode != 0:
                    bad['Q1'].append('n=%d a=%d b=%d: exit %d %s'
                                     % (n, a, b, p.returncode, p.stderr.strip()[:80]))
                    continue
                out = json.loads(p.stdout)
                true_pairs, true_overlaps = truth(n, a, b)
                listed = {tuple(x) for x in (out['attainable_gain_loss_pairs'] or [])}

                # Q1 soundness: nothing listed that cannot happen.
                for extra in sorted(listed - true_pairs):
                    bad['Q1'].append('n=%d a=%d b=%d lists unattainable %s'
                                     % (n, a, b, extra))
                # Q2 completeness and SHARPNESS at both ends.
                for missing in sorted(true_pairs - listed):
                    bad['Q2'].append('n=%d a=%d b=%d omits attainable %s'
                                     % (n, a, b, missing))
                want = [min(g for g, _ in true_pairs), max(g for g, _ in true_pairs)]
                if out['gain_count_bounds'] != want:
                    bad['Q2'].append('n=%d a=%d b=%d gain bounds %s, true extremes %s'
                                     % (n, a, b, out['gain_count_bounds'], want))
                want = [min(l for _, l in true_pairs), max(l for _, l in true_pairs)]
                if out['loss_count_bounds'] != want:
                    bad['Q2'].append('n=%d a=%d b=%d loss bounds %s, true extremes %s'
                                     % (n, a, b, out['loss_count_bounds'], want))
                want = [min(true_overlaps), max(true_overlaps)]
                if out['overlap_count_bounds'] != want:
                    bad['Q2'].append('n=%d a=%d b=%d overlap bounds %s, true %s'
                                     % (n, a, b, out['overlap_count_bounds'], want))
                want = [min(g + l for g, l in true_pairs), max(g + l for g, l in true_pairs)]
                if out['discordant_count_bounds'] != want:
                    bad['Q2'].append('n=%d a=%d b=%d discordant bounds %s, true %s'
                                     % (n, a, b, out['discordant_count_bounds'], want))
                if out['attainable_pair_count'] != len(true_pairs):
                    bad['Q2'].append('n=%d a=%d b=%d count %d, true %d'
                                     % (n, a, b, out['attainable_pair_count'], len(true_pairs)))
                # Q3: the rule a reader above the cap must rely on.
                lo, hi = out['overlap_count_bounds']
                regenerated = {(a - t, b - t) for t in range(lo, hi + 1)}
                if regenerated != listed:
                    bad['Q3'].append('n=%d a=%d b=%d rule gives %s, listed %s'
                                     % (n, a, b, sorted(regenerated)[:4], sorted(listed)[:4]))

    for q, label in (('Q1', 'SOUND    every listed pair is attainable'),
                     ('Q2', 'COMPLETE every attainable pair listed, bounds attained'),
                     ('Q3', 'RULE     the stated rule regenerates the listed pairs')):
        print('%-4s %-58s %s' % (q, label, 'HOLDS' if not bad[q] else 'BREAKS'))
        for line in bad[q][:6]:
            print('       %s' % line)
    print('enumerated %d (n,a,b) cells, n up to %d, by real subsets' % (cells, N_MAX))
    print('RESULT=%s' % ('CONFIRMED' if not any(bad.values()) else 'DEFECT'))
    return 1 if any(bad.values()) else 0


if __name__ == '__main__':
    sys.exit(main())
