"""Exposed synthetic controls, not a model evaluation or semantic grader."""
from fractions import Fraction
from itertools import product

STATES = ('USE', 'REJECT', 'HOLD')

def report(rows):
    n = tuple(sum(g == s for g, p in rows) for s in STATES)
    k = tuple(sum(g == p == s for g, p in rows) for s in STATES)
    assert all(n), 'missing class: pooled score cannot stand alone'
    per_class = tuple((s, a, b) for s, a, b in zip(STATES, k, n))
    matrix = tuple(tuple(sum(g == s and p == t for g, p in rows)
                         for t in STATES) for s in STATES)
    assert len(per_class) == 3 and sum(map(sum, matrix)) == len(rows)
    assert tuple(map(sum, matrix)) == n
    assert tuple(matrix[i][i] for i in range(3)) == k
    return per_class, matrix, Fraction(sum(k), sum(n))

for counts in ((2, 2, 2), (32, 4, 4), (4, 32, 4), (4, 4, 32)):
    gold = [s for s, n in zip(STATES, counts) for _ in range(n)]
    print('counts', counts)
    for guess in STATES:
        r, _, p = report([(g, guess) for g in gold])
        print('constant', guess, 'per_class', r, 'pooled', p)
        assert p == Fraction(counts[STATES.index(guess)], sum(counts))
    if counts != (2, 2, 2):
        rows = [(s, s if i < 3*n//4 else STATES[(j+1)%3])
                for j, (s,n) in enumerate(zip(STATES, counts)) for i in range(n)]
        r, matrix, p = report(rows)
        assert all(Fraction(k,n)==Fraction(3,4) for _,k,n in r)
        assert p == Fraction(3,4) < Fraction(max(counts),sum(counts))
        print('discriminating', r, 'pooled', p, 'matrix', matrix)

try:
    report([('USE','USE')])
except AssertionError:
    print('missing class rejected')
else:
    raise AssertionError('missing class accepted')

# One bounded target with sufficient warrant sets {a,b} OR {c}.
# A contradiction d blocks sufficiency in this toy adjudication rule.
def support(ids):
    if 'd' in ids:
        return 'CONFLICT'
    return 'SUFFICIENT' if {'a','b'} <= ids or {'c'} <= ids else 'INSUFFICIENT'

print('warrant cases:')
for ids in (set(), {'a'}, {'a','b'}, {'c'}, {'a','b','d'}, {'irrelevant'}):
    print(sorted(ids), 'fixed_ID_a', int('a' in ids), 'toy_warrant', support(ids))
assert support({'a'}) == 'INSUFFICIENT' and support({'c'}) == 'SUFFICIENT'
assert support({'a','b','d'}) == 'CONFLICT'
# Exhaust every subset of four known tokens, looking for both directions of error.
false_positive = false_negative = 0
for bits in product((0,1), repeat=4):
    ids = {s for s,b in zip('abcd',bits) if b}
    match = 'a' in ids
    sufficient = support(ids) == 'SUFFICIENT'
    false_positive += match and not sufficient
    false_negative += sufficient and not match
print('fixed-ID false positives', false_positive, 'false negatives', false_negative)
assert false_positive > 0 and false_negative > 0
print('PASS: constructed scoring controls only')
