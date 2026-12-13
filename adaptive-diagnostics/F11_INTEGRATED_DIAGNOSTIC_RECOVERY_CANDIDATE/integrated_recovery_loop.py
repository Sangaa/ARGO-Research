from dataclasses import dataclass


@dataclass
class Action:
    name: str
    safe_for: set
    authorized: bool = True
    reversible: bool = True
    reconstructible: bool = True
    idempotency_required: bool = False
    verify_success: bool = True


ACTIONS = {
    "REOPEN_CONNECTION": Action(
        "REOPEN_CONNECTION",
        {"DNS_STALE","SOCKET_STALE"},
    ),
    "RETRY_MUTATION": Action(
        "RETRY_MUTATION",
        {"REQUEST_NOT_SENT"},
        authorized=True,
        reversible=False,
        reconstructible=False,
        idempotency_required=True,
    ),
    "REBUILD_CACHE_INDEX": Action(
        "REBUILD_CACHE_INDEX",
        {"CACHE_INDEX_CORRUPT"},
    ),
    "RESTART_WORKER": Action(
        "RESTART_WORKER",
        {"WORKER_STALL"},
        verify_success=False,
    ),
}


def recovery_loop(candidates, action_name=None, idempotency_safe=False):
    trace = [("CANDIDATES",sorted(candidates))]

    if not candidates:
        trace.append(("DIAGNOSIS","MODEL_CONTRADICTED"))
        return trace

    if action_name is None:
        trace.append(("DIAGNOSIS","NO_ACTION_SELECTED"))
        return trace

    action = ACTIONS[action_name]
    reasons = []

    if not action.authorized:
        reasons.append("NO_AUTHORITY")

    if not candidates.issubset(action.safe_for):
        reasons.append("NOT_SAFE_FOR_ALL_CANDIDATES")

    if action.idempotency_required and not idempotency_safe:
        reasons.append("IDEMPOTENCY_NOT_ESTABLISHED")

    if not action.reversible and not action.reconstructible:
        reasons.append("IRREVERSIBLE_NONRECONSTRUCTIBLE")

    if reasons:
        trace.append(("ACTION","BLOCK",reasons))
        return trace

    trace.append(("ACTION","APPLY",action.name))

    if action.verify_success:
        trace.append(("VERIFY","PASS"))
        trace.append(("OUTCOME","MITIGATION_VERIFIED"))
        return trace

    trace.append(("VERIFY","FAIL"))

    if action.reversible:
        trace.append(("ROLLBACK","APPLY"))
        trace.append(("OUTCOME","REPAIR_FAILED_ROLLED_BACK"))
    else:
        trace.append(("OUTCOME","REPAIR_FAILED_ESCALATE"))

    return trace


SCENARIOS = [
    (
        "AMBIGUOUS_SAFE",
        {"DNS_STALE","SOCKET_STALE"},
        "REOPEN_CONNECTION",
        False,
    ),
    (
        "AMBIGUOUS_REMOTE_EFFECT",
        {"REQUEST_NOT_SENT","REMOTE_EFFECT_APPLIED"},
        "RETRY_MUTATION",
        False,
    ),
    (
        "KNOWN_CACHE",
        {"CACHE_INDEX_CORRUPT"},
        "REBUILD_CACHE_INDEX",
        False,
    ),
    (
        "UNKNOWN",
        set(),
        None,
        False,
    ),
    (
        "VERIFY_FAIL",
        {"WORKER_STALL"},
        "RESTART_WORKER",
        False,
    ),
]


for name,candidates,action,idem in SCENARIOS:
    print(name,recovery_loop(candidates,action,idem))
