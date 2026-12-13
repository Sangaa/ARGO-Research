FIELDS = {
    "event_type": {
        "cost":1,
        "covers":{"transition"},
    },
    "sequence_id": {
        "cost":1,
        "covers":{"order"},
    },
    "session_id": {
        "cost":1,
        "covers":{"session"},
    },
    "mutation_id": {
        "cost":2,
        "covers":{"mutation"},
    },
    "error_code": {
        "cost":1,
        "covers":{"error_class"},
    },
    "payload_digest": {
        "cost":3,
        "covers":{"parameter_identity"},
    },
    "timestamp_ms": {
        "cost":3,
        "covers":{"order","timing"},
    },
    "user_email": {
        "cost":10,
        "covers":{"user_identity"},
    },
    "auth_token": {
        "cost":100,
        "covers":{"auth_identity"},
    },
    "request_payload": {
        "cost":8,
        "covers":{"parameter_identity","payload_debug"},
    },
}

REQUIRED = {
    "transition",
    "order",
    "session",
    "mutation",
    "error_class",
    "parameter_identity",
}


def greedy_minimize():
    selected = []
    covered = set()

    while not REQUIRED.issubset(covered):
        best_name = None
        best_score = -1

        for name,spec in FIELDS.items():
            if name in selected:
                continue

            gain = len((spec["covers"] & REQUIRED) - covered)

            if gain <= 0:
                continue

            score = gain / spec["cost"]

            if score > best_score:
                best_name = name
                best_score = score

        if best_name is None:
            raise RuntimeError("requirements not coverable")

        selected.append(best_name)
        covered |= FIELDS[best_name]["covers"]

    return selected,covered


selected,covered = greedy_minimize()

print("SELECTED",selected)
print("SELECTED_COST",sum(FIELDS[x]["cost"] for x in selected))
print("COVERED",sorted(covered))
print("FULL_FIELD_COST",sum(v["cost"] for v in FIELDS.values()))
