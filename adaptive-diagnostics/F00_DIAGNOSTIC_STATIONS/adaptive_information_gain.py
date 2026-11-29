from math import log2

FAULTS = {
    "INGRESS_DROP": {
        "prior": 0.25,
        "D1": "not_accepted",
        "D2": "not_reached",
        "D3": "not_reached",
        "D4": "not_reached",
        "E1": "peer_unknown",
    },
    "WORKER_STALL": {
        "prior": 0.30,
        "D1": "accepted",
        "D2": "stalled",
        "D3": "not_reached",
        "D4": "not_reached",
        "E1": "peer_unknown",
    },
    "DB_LOCK": {
        "prior": 0.30,
        "D1": "accepted",
        "D2": "started",
        "D3": "not_committed",
        "D4": "not_reached",
        "E1": "peer_unknown",
    },
    "ACK_PATH_LOSS": {
        "prior": 0.10,
        "D1": "accepted",
        "D2": "completed",
        "D3": "committed",
        "D4": "sent_no_ack",
        "E1": "peer_alive_committed",
    },
    "REMOTE_PEER_CRASH_AFTER_COMMIT": {
        "prior": 0.05,
        "D1": "accepted",
        "D2": "completed",
        "D3": "committed",
        "D4": "sent_no_ack",
        "E1": "peer_crashed_after_commit",
    },
}

COST = {"D1": 1, "D2": 1, "D3": 2, "D4": 2, "E1": 5}


def entropy(candidates):
    total = sum(FAULTS[f]["prior"] for f in candidates)
    probs = [FAULTS[f]["prior"] / total for f in candidates]
    return -sum(p * log2(p) for p in probs if p)


def groups(candidates, test):
    out = {}
    for fault in candidates:
        out.setdefault(FAULTS[fault][test], []).append(fault)
    return out


def expected_entropy(candidates, test):
    total = sum(FAULTS[f]["prior"] for f in candidates)
    result = 0.0
    for members in groups(candidates, test).values():
        mass = sum(FAULTS[f]["prior"] for f in members) / total
        result += mass * entropy(members)
    return result


def score(candidates, test):
    gain = entropy(candidates) - expected_entropy(candidates, test)
    return gain / COST[test], gain


def choose_next(candidates, used):
    choices = []
    for test in COST:
        if test in used:
            continue
        per_cost, gain = score(candidates, test)
        if gain > 1e-12:
            choices.append((per_cost, gain, -COST[test], test))
    return max(choices)[3] if choices else None


def diagnose(actual):
    candidates = list(FAULTS)
    used = []
    trace = []
    total_cost = 0

    while len(candidates) > 1:
        test = choose_next(candidates, used)
        if test is None:
            break

        observed = FAULTS[actual][test]
        trace.append((test, observed, tuple(candidates)))
        used.append(test)
        total_cost += COST[test]
        candidates = [
            f for f in candidates
            if FAULTS[f][test] == observed
        ]

    return candidates, total_cost, trace


if __name__ == "__main__":
    expected_cost = 0.0

    for actual, spec in FAULTS.items():
        remaining, cost, trace = diagnose(actual)
        expected_cost += spec["prior"] * cost
        print(
            actual,
            "=>",
            remaining,
            "cost=",
            cost,
            "trace=",
            [(t, value) for t, value, _ in trace],
        )

    print("EXPECTED_ADAPTIVE_COST", round(expected_cost, 4))
    print("ALWAYS_ON_ALL_TESTS_COST", sum(COST.values()))
