from math import log2

FAULTS = {
    "INGRESS_DROP": {
        "prior": 0.25,
        "D1":"not_accepted","D2":"not_reached","D3":"not_reached","D4":"not_reached","E1":"peer_unknown",
    },
    "WORKER_STALL": {
        "prior": 0.30,
        "D1":"accepted","D2":"stalled","D3":"not_reached","D4":"not_reached","E1":"peer_unknown",
    },
    "DB_LOCK": {
        "prior": 0.30,
        "D1":"accepted","D2":"started","D3":"not_committed","D4":"not_reached","E1":"peer_unknown",
    },
    "ACK_PATH_LOSS": {
        "prior": 0.10,
        "D1":"accepted","D2":"completed","D3":"committed","D4":"sent_no_ack","E1":"peer_alive_committed",
    },
    "REMOTE_PEER_CRASH_AFTER_COMMIT": {
        "prior": 0.05,
        "D1":"accepted","D2":"completed","D3":"committed","D4":"sent_no_ack","E1":"peer_crashed_after_commit",
    },
}

TESTS = ["D1","D2","D3","D4","E1"]
OUTCOMES = {
    t: sorted({spec[t] for spec in FAULTS.values()})
    for t in TESTS
}
RELIABILITY = {"D1":0.95,"D2":0.90,"D3":0.90,"D4":0.90,"E1":0.95}
COST = {"D1":1,"D2":1,"D3":2,"D4":2,"E1":5}


def likelihood(fault, test, observation):
    expected = FAULTS[fault][test]
    r = RELIABILITY[test]
    if observation == expected:
        return r
    return (1-r) / (len(OUTCOMES[test])-1)


def normalize(weights):
    total = sum(weights.values())
    return {k:v/total for k,v in weights.items()}


def update(prior, test, observation):
    return normalize({
        f: p * likelihood(f, test, observation)
        for f,p in prior.items()
    })


def entropy(dist):
    return -sum(p*log2(p) for p in dist.values() if p)


def expected_information_gain(dist, test):
    predicted = {o:0.0 for o in OUTCOMES[test]}
    for f,p in dist.items():
        for o in OUTCOMES[test]:
            predicted[o] += p * likelihood(f,test,o)

    expected_after = 0.0
    for o,p_obs in predicted.items():
        if p_obs:
            expected_after += p_obs * entropy(update(dist,test,o))

    return entropy(dist) - expected_after


belief = {f: spec["prior"] for f,spec in FAULTS.items()}

# Actual toy fault: DB_LOCK.
# D3 is deliberately corrupted once to mimic a noisy/misread sensor.
observations = [
    ("D1","accepted"),
    ("D2","started"),
    ("D3","committed"),
]

for test, obs in observations:
    belief = update(belief,test,obs)

print("POSTERIOR_AFTER_ONE_BAD_SENSOR")
for f,p in sorted(belief.items(), key=lambda kv:-kv[1]):
    print(f, round(p,6))

remaining_tests = [t for t in TESTS if t not in {x[0] for x in observations}]
print("NEXT_TEST_SCORES")
for t in remaining_tests:
    gain = expected_information_gain(belief,t)
    print(t, "gain=", round(gain,6), "gain_per_cost=", round(gain/COST[t],6))

belief = update(belief,"D4","not_reached")
print("POSTERIOR_AFTER_D4")
for f,p in sorted(belief.items(), key=lambda kv:-kv[1]):
    print(f, round(p,6))
