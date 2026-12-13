from dataclasses import dataclass
import hashlib
import json


def params_hash(params):
    return hashlib.sha256(
        json.dumps(params, sort_keys=True, separators=(",",":")).encode()
    ).hexdigest()


@dataclass
class Server:
    value: int = 0
    dedup: dict = None

    def __post_init__(self):
        if self.dedup is None:
            self.dedup = {}

    def apply_naive(self, delta):
        self.value += delta
        return {"value":self.value}

    def apply_idempotent(self, key, params):
        digest = params_hash(params)

        if key in self.dedup:
            previous_digest, previous_result = self.dedup[key]

            if previous_digest != digest:
                return {"error":"IDEMPOTENCY_KEY_PARAM_MISMATCH"}

            replay = dict(previous_result)
            replay["replay"] = True
            return replay

        self.value += params["delta"]
        result = {"value":self.value,"replay":False}
        self.dedup[key] = (digest,dict(result))
        return result

    def prune(self, key):
        self.dedup.pop(key,None)


class LocalState:
    def __init__(self):
        self.intents = {}
        self.outbox = {}
        self.acked = set()

    def commit_intent_and_outbox(self, mutation_id, params):
        self.intents[mutation_id] = dict(params)
        self.outbox[mutation_id] = {
            "params":dict(params),
            "state":"PENDING",
        }

    def mark_acked(self, mutation_id):
        self.outbox[mutation_id]["state"] = "ACKED"
        self.acked.add(mutation_id)


def ambiguous_success_baseline():
    naive = Server()
    first = naive.apply_naive(1)          # response lost
    second = naive.apply_naive(1)         # client retries

    print(
        "NAIVE_RESPONSE_LOST_RETRY",
        "server_value=",naive.value,
        "first=",first,
        "retry=",second,
    )

    protected = Server()
    first = protected.apply_idempotent("M-001",{"delta":1})  # response lost
    second = protected.apply_idempotent("M-001",{"delta":1})

    print(
        "IDEMPOTENT_RESPONSE_LOST_RETRY",
        "server_value=",protected.value,
        "first=",first,
        "retry=",second,
    )

    mismatch = protected.apply_idempotent("M-001",{"delta":2})
    print("PARAMETER_MISMATCH",mismatch)

    protected.prune("M-001")
    late = protected.apply_idempotent("M-001",{"delta":1})

    print(
        "AFTER_DEDUP_PRUNE_LATE_RETRY",
        "server_value=",protected.value,
        "result=",late,
    )


def simulate_outbox_crash_window(window):
    local = LocalState()
    server = Server()
    mutation_id = "M-001"
    params = {"delta":1}
    trace = []

    if window == "BEFORE_LOCAL_COMMIT":
        trace.append("crash")
        return local,server,trace

    local.commit_intent_and_outbox(mutation_id,params)
    trace.append("local_intent_plus_outbox_commit")

    if window == "AFTER_LOCAL_COMMIT_BEFORE_SEND":
        trace += ["crash","restart","retry_send"]
        server.apply_idempotent(mutation_id,params)
        trace.append("server_apply")
        local.mark_acked(mutation_id)
        trace.append("local_ack")
        return local,server,trace

    server.apply_idempotent(mutation_id,params)
    trace.append("server_apply")

    if window == "AFTER_SERVER_COMMIT_BEFORE_RESPONSE":
        trace += ["response_lost","crash","restart","retry_send"]
        server.apply_idempotent(mutation_id,params)
        trace.append("server_replay")
        local.mark_acked(mutation_id)
        trace.append("local_ack")
        return local,server,trace

    if window == "AFTER_RESPONSE_BEFORE_LOCAL_ACK":
        trace += ["response_received","crash","restart","retry_send"]
        server.apply_idempotent(mutation_id,params)
        trace.append("server_replay")
        local.mark_acked(mutation_id)
        trace.append("local_ack")
        return local,server,trace

    raise ValueError(window)


if __name__ == "__main__":
    ambiguous_success_baseline()

    for window in [
        "BEFORE_LOCAL_COMMIT",
        "AFTER_LOCAL_COMMIT_BEFORE_SEND",
        "AFTER_SERVER_COMMIT_BEFORE_RESPONSE",
        "AFTER_RESPONSE_BEFORE_LOCAL_ACK",
    ]:
        local,server,trace = simulate_outbox_crash_window(window)
        print(
            "WINDOW",window,
            "server_value=",server.value,
            "outbox=",local.outbox,
            "trace=",trace,
        )
