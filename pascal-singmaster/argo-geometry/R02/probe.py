"""Independent exact certificate for the regular-octagon R06 cutoff."""
from collections import Counter, defaultdict
from math import comb

CUTOFF = 300
EXACT_LAYERS = 25
# The single-orbit tail requires all other nonvertex coefficients above cap.
# The interior bound is >= n*(n-1), which is stronger at this cutoff.
assert comb(EXACT_LAYERS + 1, 2) > CUTOFF, "tail cutoff no longer justified"
STEPS = tuple(
    tuple(sign if axis == coordinate else 0 for axis in range(4))
    for coordinate in range(4)
    for sign in (-1, 1)
)

# Direct walk DP in Z^4; this does not use the R06 orbit/composition formula.
layer = {(0, 0, 0, 0): 1}
histogram = Counter()
rows = defaultdict(list)
path_total = 0
for n in range(1, EXACT_LAYERS + 1):
    next_layer = defaultdict(int)
    for point, count in layer.items():
        for step in STEPS:
            next_layer[tuple(point[i] + step[i] for i in range(4))] += count
    layer = next_layer
    assert sum(layer.values()) == 8**n
    path_total += 8**n
    current = Counter(count for count in layer.values() if 1 < count <= CUTOFF)
    histogram.update(current)
    for value, multiplicity in current.items():
        rows[value].append((n, multiplicity))

# Exact tail theorem in the report: for 26 <= n <= 300, only the 48
# boundary points with coefficient n remain at or below the cutoff.
for n in range(EXACT_LAYERS + 1, CUTOFF + 1):
    histogram[n] += 48
    rows[n].append((n, 48))

assert path_total == sum(8**n for n in range(1, EXACT_LAYERS + 1))
assert histogram[210] == 400
assert histogram[120] == 208
assert histogram[300] == 128
expected_caps = {10: (104, [6]), 100: (304, [60]), 300: (400, [210])}
for cap, expected in expected_caps.items():
    maximum = max(histogram[t] for t in range(2, cap + 1))
    maximizers = [t for t in range(2, cap + 1) if histogram[t] == maximum]
    assert (maximum, maximizers) == expected

print(f"MODEL=Z4_SIGNED_UNIT_STEPS; CUTOFF={CUTOFF}")
print(f"DIRECT_EXACT_LAYERS={EXACT_LAYERS}; PATHS={path_total}")
print("TAIL_BOUNDARY_LAYERS=26..300; VALUES=n; MULTIPLICITY=48")
print("t TOTAL LAYER_BREAKDOWN")
for t in (2, 3, 4, 6, 8, 9, 12, 13, 19, 24, 36, 56, 63, 64, 65,
          120, 168, 210, 252, 300):
    print(t, histogram[t], rows[t])
for cap, (maximum, maximizers) in expected_caps.items():
    print(f"CAP={cap} MAX={maximum} AT={maximizers}")
print("RESULT=PASS")
