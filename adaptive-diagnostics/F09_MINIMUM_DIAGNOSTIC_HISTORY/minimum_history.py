FAULT_HISTORY = {
    # All histories terminate in the same visible symptom.
    # The last pre-symptom event is deliberately identical.
    "MEMORY_PRESSURE_PATH": ["OPEN_REPEAT","ALLOC_GROW","WAIT","SLOW"],
    "AUTH_REFRESH_LOOP": ["AUTH_401","REFRESH_REPEAT","WAIT","SLOW"],
    "RETRY_STORM": ["TIMEOUT_REPEAT","RETRY_BURST","WAIT","SLOW"],
    "DB_CONTENTION": ["WRITE_BURST","LOCK_QUEUE","WAIT","SLOW"],
}


def signature(history, context_length):
    # Exclude the shared terminal symptom and retain only the requested
    # number of immediately preceding context events.
    context = history[:-1]
    return tuple(context[-context_length:])


for length in range(1,4):
    groups = {}

    for fault,history in FAULT_HISTORY.items():
        sig = signature(history,length)
        groups.setdefault(sig,[]).append(fault)

    print("CONTEXT_LENGTH",length)

    for sig,faults in groups.items():
        print(" ",sig,"=>",faults)

    unique = all(len(faults) == 1 for faults in groups.values())
    print(" UNIQUE",unique)
