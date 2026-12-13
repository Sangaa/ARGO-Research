from dataclasses import dataclass


@dataclass
class Repair:
    name: str
    authorized: bool
    reversible: bool
    reconstructible: bool
    safe_for: set
    requires_idempotency: bool = False


def decide(candidates, repair, idempotency_safe=False):
    reasons = []

    if not repair.authorized:
        reasons.append("NO_AUTHORITY")

    if not candidates.issubset(repair.safe_for):
        reasons.append("NOT_SAFE_FOR_ALL_CANDIDATES")

    if repair.requires_idempotency and not idempotency_safe:
        reasons.append("IDEMPOTENCY_NOT_ESTABLISHED")

    if not repair.reversible and not repair.reconstructible:
        reasons.append("IRREVERSIBLE_NONRECONSTRUCTIBLE")

    if reasons:
        return "BLOCK",reasons

    return "ALLOW_BOUNDED",[]


REPAIRS = {
    "REOPEN_CONNECTION": Repair(
        "REOPEN_CONNECTION",
        authorized=True,
        reversible=True,
        reconstructible=True,
        safe_for={"DNS_STALE","SOCKET_STALE"},
    ),
    "RETRY_NONIDEMPOTENT": Repair(
        "RETRY_NONIDEMPOTENT",
        authorized=True,
        reversible=False,
        reconstructible=False,
        safe_for={"REQUEST_NOT_SENT"},
        requires_idempotency=True,
    ),
    "REBUILD_CACHE_INDEX": Repair(
        "REBUILD_CACHE_INDEX",
        authorized=True,
        reversible=True,
        reconstructible=True,
        safe_for={"CACHE_INDEX_CORRUPT"},
    ),
    "DESTRUCTIVE_DB_RESET": Repair(
        "DESTRUCTIVE_DB_RESET",
        authorized=True,
        reversible=False,
        reconstructible=False,
        safe_for={"CACHE_ONLY_CORRUPT"},
    ),
    "ROTATE_SIGNING_KEY": Repair(
        "ROTATE_SIGNING_KEY",
        authorized=False,
        reversible=False,
        reconstructible=False,
        safe_for={"KEY_COMPROMISED"},
    ),
}

SCENARIOS = [
    (
        "AMBIGUOUS_COMMON_SAFE",
        {"DNS_STALE","SOCKET_STALE"},
        "REOPEN_CONNECTION",
        False,
    ),
    (
        "AMBIGUOUS_UNSAFE_RETRY",
        {"REQUEST_NOT_SENT","REMOTE_EFFECT_APPLIED"},
        "RETRY_NONIDEMPOTENT",
        False,
    ),
    (
        "IDENTIFIED_RECONSTRUCTIBLE",
        {"CACHE_INDEX_CORRUPT"},
        "REBUILD_CACHE_INDEX",
        False,
    ),
    (
        "IDENTIFIED_BUT_DESTRUCTIVE",
        {"CACHE_ONLY_CORRUPT"},
        "DESTRUCTIVE_DB_RESET",
        False,
    ),
    (
        "IDENTIFIED_NO_AUTHORITY",
        {"KEY_COMPROMISED"},
        "ROTATE_SIGNING_KEY",
        False,
    ),
]

for name,candidates,repair_name,idem_safe in SCENARIOS:
    print(
        name,
        decide(
            candidates,
            REPAIRS[repair_name],
            idempotency_safe=idem_safe,
        ),
    )
