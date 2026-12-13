from itertools import combinations

stations = ["D1","D2","D3","D4"]

baseline_faults = {
    "ACK_PATH_LOSS": {"D1":"accepted","D2":"completed","D3":"committed","D4":"sent_no_ack"},
    "WORKER_STALL": {"D1":"accepted","D2":"started_not_completed","D3":"not_reached","D4":"not_reached"},
    "DB_LOCK": {"D1":"accepted","D2":"started_not_completed","D3":"began_not_committed","D4":"not_reached"},
    "INGRESS_DROP": {"D1":"not_accepted","D2":"not_reached","D3":"not_reached","D4":"not_reached"},
}

ambiguous_faults = dict(baseline_faults)
ambiguous_faults["REMOTE_PEER_CRASH_AFTER_COMMIT"] = {
    "D1":"accepted","D2":"completed","D3":"committed","D4":"sent_no_ack"
}

def collisions(faults, subset):
    seen = {}
    out = []
    for cause, obs in faults.items():
        sig = tuple(obs[s] for s in subset)
        if sig in seen:
            out.append((seen[sig], cause, sig))
        else:
            seen[sig] = cause
    return out

def minimal_distinguishing_sets(faults):
    for size in range(1, len(stations)+1):
        good = []
        for subset in combinations(stations, size):
            if not collisions(faults, subset):
                good.append(subset)
        if good:
            return good
    return []

print("BASELINE_MINIMAL", minimal_distinguishing_sets(baseline_faults))
print("AMBIGUOUS_MINIMAL", minimal_distinguishing_sets(ambiguous_faults))
print("AMBIGUOUS_ALL_STATIONS_COLLISIONS", collisions(ambiguous_faults, stations))
