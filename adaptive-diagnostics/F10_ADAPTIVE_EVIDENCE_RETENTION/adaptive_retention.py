from collections import deque

TOTAL_EVENTS = 1000
ANOMALY_START = 700
REQUIRED_PREHISTORY = 25
REQUIRED_POSTHISTORY = 10
DETECTOR_DELAY = 8

TRIGGER_AT = ANOMALY_START + DETECTOR_DELAY

REQUIRED_CAUSAL_WINDOW = set(
    range(
        ANOMALY_START - REQUIRED_PREHISTORY,
        ANOMALY_START + REQUIRED_POSTHISTORY + 1,
    )
)


def simulate(ring_size):
    ring = deque(maxlen=ring_size)
    frozen = []
    collecting = False
    remaining_post_trigger = 10

    for seq in range(TOTAL_EVENTS):
        if not collecting:
            ring.append(seq)

        if seq == TRIGGER_AT:
            frozen = list(ring)
            collecting = True
            continue

        if collecting and remaining_post_trigger > 0:
            frozen.append(seq)
            remaining_post_trigger -= 1

    kept = set(frozen)
    missing = sorted(REQUIRED_CAUSAL_WINDOW - kept)
    coverage = len(REQUIRED_CAUSAL_WINDOW & kept) / len(REQUIRED_CAUSAL_WINDOW)

    return {
        "ring_size":ring_size,
        "retained_events":len(frozen),
        "missing_required_events":missing,
        "coverage":coverage,
    }


for size in [20,30,34,40]:
    print(simulate(size))

print(
    "BOUND_FORMULA",
    "minimum_ring_for_declared_prehistory_and_trigger_delay=",
    REQUIRED_PREHISTORY + DETECTOR_DELAY + 1,
)
