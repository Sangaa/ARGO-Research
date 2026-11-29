KNOWN = {
    "INGRESS_DROP": {
        "D1":"not_accepted","D2":"not_reached","D3":"not_reached","D4":"not_reached","E1":"peer_unknown"
    },
    "WORKER_STALL": {
        "D1":"accepted","D2":"stalled","D3":"not_reached","D4":"not_reached","E1":"peer_unknown"
    },
    "DB_LOCK": {
        "D1":"accepted","D2":"started","D3":"not_committed","D4":"not_reached","E1":"peer_unknown"
    },
    "ACK_PATH_LOSS": {
        "D1":"accepted","D2":"completed","D3":"committed","D4":"sent_no_ack","E1":"peer_alive_committed"
    },
    "REMOTE_PEER_CRASH_AFTER_COMMIT": {
        "D1":"accepted","D2":"completed","D3":"committed","D4":"sent_no_ack","E1":"peer_crashed_after_commit"
    },
}

NOVEL_DETECTABLE = {
    "D1":"accepted",
    "D2":"completed",
    "D3":"not_committed",
    "D4":"sent_no_ack",
    "E1":"peer_unknown",
}

NOVEL_MIMIC = {
    "D1":"accepted",
    "D2":"completed",
    "D3":"committed",
    "D4":"sent_no_ack",
    "E1":"peer_alive_committed",
}


def eliminate(observations):
    candidates = list(KNOWN)
    trace = []

    for test, observed in observations:
        before = tuple(candidates)
        candidates = [
            fault for fault in candidates
            if KNOWN[fault][test] == observed
        ]
        trace.append((test, observed, before, tuple(candidates)))
        if not candidates:
            break

    return candidates, trace


for label, unknown in [
    ("NOVEL_DETECTABLE", NOVEL_DETECTABLE),
    ("NOVEL_MIMIC", NOVEL_MIMIC),
]:
    observations = [(t, unknown[t]) for t in ("D2", "D3", "E1")]
    remaining, trace = eliminate(observations)

    print(label, "=>", remaining or "NO_KNOWN_CLASS_FITS")
    for test, observed, _, after in trace:
        print(" ", test, observed, "=>", list(after))
