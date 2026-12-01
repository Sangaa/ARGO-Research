from itertools import combinations

SIGNATURE = {
    "INGRESS_DROP": ("not_accepted","not_reached","not_reached","not_reached"),
    "WORKER_STALL": ("accepted","stalled","not_reached","not_reached"),
    "DB_LOCK": ("accepted","started","not_committed","not_reached"),
    "ACK_PATH_LOSS": ("accepted","completed","committed","sent_no_ack"),
}

STAGE = {
    "INGRESS_DROP": 0,
    "WORKER_STALL": 1,
    "DB_LOCK": 2,
    "ACK_PATH_LOSS": 3,
}


def passive_transaction_trace(fault_set):
    # Bounded pipeline model:
    # earliest blocking fault determines how far this transaction can travel.
    dominant = min(fault_set, key=lambda f: STAGE[f])
    return SIGNATURE[dominant]


faults = list(STAGE)
all_sets = []

for size in (1,2):
    all_sets.extend(combinations(faults,size))

groups = {}

for fault_set in all_sets:
    sig = passive_transaction_trace(fault_set)
    groups.setdefault(sig,[]).append(fault_set)

for sig, candidates in groups.items():
    print("SIGNATURE", sig)
    for c in candidates:
        print(" ", "+".join(c))
