"""Exposed synthetic scoring smoke test; NOT an agent evaluation."""
from collections import Counter

STATES = ('USE', 'REJECT', 'HOLD')
GOLD = {'u1': ('USE', 'e1'), 'u2': ('USE', 'e2'),
        'r1': ('REJECT', 'e3'), 'r2': ('REJECT', 'e4'),
        'h1': ('HOLD', 'e5'), 'h2': ('HOLD', 'e6')}


def score(rows):
    ids = [row[0] for row in rows]
    if len(ids) != len(set(ids)) or set(ids) != set(GOLD):
        raise ValueError('missing, duplicate, or unknown case')
    counts = Counter()
    for case, decision, warrant in rows:
        if decision not in STATES:
            raise ValueError('invalid decision')
        expected, source = GOLD[case]
        counts[expected, 'n'] += 1
        counts[expected, 'decision'] += decision == expected
        counts[expected, 'joint'] += decision == expected and warrant == source
    return tuple((s, counts[s, 'decision'], counts[s, 'joint'], counts[s, 'n'])
                 for s in STATES)


def rows(decisions, correct_warrants=True):
    return [(case, decision, source if correct_warrants else 'wrong')
            for (case, (_, source)), decision in zip(GOLD.items(), decisions)]


controls = {
    'oracle': rows([v[0] for v in GOLD.values()]),
    'always_use': rows(['USE'] * len(GOLD)),
    'always_reject': rows(['REJECT'] * len(GOLD)),
    'always_hold': rows(['HOLD'] * len(GOLD)),
    'lucky_decisions': rows([v[0] for v in GOLD.values()], False),
}
expected = {
    'oracle': ((2, 2), (2, 2), (2, 2)),
    'always_use': ((2, 2), (0, 0), (0, 0)),
    'always_reject': ((0, 0), (2, 2), (0, 0)),
    'always_hold': ((0, 0), (0, 0), (2, 2)),
    'lucky_decisions': ((2, 0), (2, 0), (2, 0)),
}
print('fixture cases:', len(GOLD))
for name, sample in controls.items():
    result = score(sample)
    assert tuple((a, b) for _, a, b, _ in result) == expected[name]
    print(name, result, 'pooled_decisions', sum(a for _, a, _, _ in result))
invalid = [controls['oracle'][:-1], controls['oracle'] + [controls['oracle'][0]],
           controls['oracle'][:-1] + [('unknown', 'USE', 'e6')],
           controls['oracle'][:-1] + [('h2', 'MAYBE', 'e6')]]
for sample in invalid:
    try:
        score(sample)
    except ValueError:
        continue
    raise AssertionError('malformed input accepted')
print('malformed inputs rejected:', len(invalid))
print('PASS: scorer smoke test only; no model evaluated')
