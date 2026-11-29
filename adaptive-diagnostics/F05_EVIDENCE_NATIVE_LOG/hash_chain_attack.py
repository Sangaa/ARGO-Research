import copy
import hashlib
import json

EVENTS = [
    {"kind":"INPUT","op":"M-001","value":10},
    {"kind":"DECISION","op":"M-001","allow":True},
    {"kind":"ACTION","op":"M-001","effect":"counter+1"},
    {"kind":"RESULT","op":"M-001","status":"applied"},
    {"kind":"ACK","op":"M-001","status":"delivered"},
]


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",",":"))


def build(events):
    previous = "0" * 64
    chain = []

    for seq,event in enumerate(events):
        body = {"seq":seq,"prev":previous,"event":event}
        digest = hashlib.sha256(canonical(body).encode()).hexdigest()
        row = {**body,"hash":digest}
        chain.append(row)
        previous = digest

    return chain


def verify(chain, trusted_head=None, expected_length=None):
    previous = "0" * 64

    for index,row in enumerate(chain):
        body = {"seq":row["seq"],"prev":row["prev"],"event":row["event"]}

        if row["seq"] != index or row["prev"] != previous:
            return False,"link_or_seq"

        digest = hashlib.sha256(canonical(body).encode()).hexdigest()

        if digest != row["hash"]:
            return False,"hash"

        previous = digest

    if expected_length is not None and len(chain) != expected_length:
        return False,"length"

    if trusted_head is not None:
        if not chain or chain[-1]["hash"] != trusted_head:
            return False,"head"

    return True,"ok"


baseline = build(EVENTS)
trusted_head = baseline[-1]["hash"]

mutated = copy.deepcopy(baseline)
mutated[2]["event"]["effect"] = "counter+999"

reordered = copy.deepcopy(baseline)
reordered[1],reordered[2] = reordered[2],reordered[1]

middle_deleted = copy.deepcopy(baseline)
del middle_deleted[2]

truncated = copy.deepcopy(baseline[:-1])

rewritten_events = copy.deepcopy(EVENTS)
rewritten_events[2]["effect"] = "counter+999"
rewritten_and_rehashed = build(rewritten_events)

for name,chain in [
    ("pristine",baseline),
    ("mutate",mutated),
    ("reorder",reordered),
    ("delete_middle",middle_deleted),
    ("truncate",truncated),
    ("rewrite_all",rewritten_and_rehashed),
]:
    print(
        name,
        "local",
        verify(chain),
        "anchored",
        verify(chain,trusted_head,len(baseline)),
    )
