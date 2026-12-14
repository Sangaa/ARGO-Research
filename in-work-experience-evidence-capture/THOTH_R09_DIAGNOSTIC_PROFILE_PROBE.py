"""Exposed finite diagnostic design control; no agent or operational data."""
from itertools import product, combinations

points = ((0, 0), (1, 0), (0, 1), (1, 1))
profiles = [v for v in product((0, 1), repeat=4)
            if v[0] == 0 and v[3] == 1
            and all(v[i] <= v[j] for i, p in enumerate(points)
                    for j, q in enumerate(points)
                    if all(a <= b for a, b in zip(p, q)))]
print('profiles consistent with baseline failure and joint rescue:', len(profiles))
for v in profiles:
    print(v)
for size in (0, 1, 2):
    for probes in combinations((1, 2), size):
        groups = {tuple(v[i] for i in probes) for v in profiles}
        print('additional probes', probes, 'distinct signatures', len(groups))
        assert len(groups) == 2**size
# Different latent explanations have exactly the same response to offered aids.
# Aid A may supply information or simply draw attention to information already present.
worlds = {'missing_source': (0, (0, 1, 0, 1)),
          'available_but_unnoticed': (1, (0, 1, 0, 1))}
assert len({v for _, v in worlds.values()}) == 1
assert len(set(worlds.values())) == 2
print('different baseline access states, identical intervention signatures:', len(worlds))
print('PASS: response profile is not a unique causal diagnosis')
