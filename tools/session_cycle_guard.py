#!/usr/bin/env python3
"""Session cycle guard, offline advisory prototype based on AGENTS.md §3H
and the HORUS closure experience. No platform control or merge authorization.

A trusted caller must collect live task/attempt observations and verify receipts
before supplying them. This tool checks consistency, not authenticity.
"""
import argparse
import json
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def word(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def unique_words(value):
    return isinstance(value, list) and all(word(x) for x in value) and len(set(value)) == len(value)


def receipt(value):
    # Structural reference, not verification of the referenced event.
    return isinstance(value, dict) and all(word(value.get(k)) for k in ("ref", "origin"))


def assess(data):
    require(isinstance(data, dict), "request must be an object")
    require(word(data.get("cycle_id")), "cycle identity missing")
    require(data.get("inventory_complete") is True and receipt(data.get("inventory_evidence")),
            "bounded inventory and observation reference required")
    rows = data.get("tasks")
    require(isinstance(rows, list), "tasks must be a list")
    tasks = {}
    for row in rows:
        require(isinstance(row, dict), "invalid task")
        tid, state = row.get("id"), row.get("state")
        require(word(tid) and tid not in tasks and word(row.get("condition")), "invalid task identity")
        require(state in ("READY", "WAITING", "DONE"), "unknown task state")
        require(unique_words(row.get("methods")), "methods must be unique names")
        require(receipt(row.get("evidence")), "task observation reference required")
        if state == "READY":
            require(bool(row["methods"]), "ready task has no methods")
        else:
            require(not row["methods"], "non-ready task lists executable methods")
        if state == "WAITING":
            require(word(row.get("resume_when")) and word(row.get("owner")),
                    "waiting task needs owner and resumption condition")
        tasks[tid] = dict(row)
    history = data.get("prior_attempts")
    require(isinstance(history, list), "prior attempts must be a list, even if empty")
    require(data.get("history_complete") is True and receipt(data.get("history_evidence")),
            "bounded prior attempt history required")
    used, ids, effects = set(), set(), set()
    for row in history:
        require(isinstance(row, dict) and all(word(row.get(k)) for k in
                ("id", "task", "method", "condition")) and receipt(row.get("evidence")),
                "malformed prior attempt")
        key = (row["task"], row["condition"], row["method"])
        require(key not in used and row["id"] not in ids, "duplicate prior attempt")
        used.add(key)
        ids.add(row["id"])
        ref = row["evidence"]["ref"]
        require(ref not in effects, "duplicate prior outcome reference")
        effects.add(ref)
    events = data.get("events")
    require(isinstance(events, list), "events must be a list")
    pending = None
    violations = []
    outcomes = {}
    ended = False
    stopped = False

    def choices():
        return [{"task": t["id"], "method": m, "condition": t["condition"]}
                for t in tasks.values() if t["state"] == "READY"
                for m in t["methods"] if (t["id"], t["condition"], m) not in used]

    for seq, event in enumerate(events):
        require(isinstance(event, dict) and type(event.get("seq")) is int
                and event["seq"] == seq, "events require consecutive sequence starting at 0")
        kind = event.get("kind")
        require(kind in ("attempt", "outcome", "report", "end", "stop"), "unknown event kind")
        if ended or stopped:
            violations.append("EVENT_AFTER_TERMINATION")
            break
        if kind == "stop":
            require(event.get("reason") in ("OWNER_STOP", "SAFETY", "PLATFORM_LIMIT", "COST_LIMIT")
                    and receipt(event.get("evidence")), "stop requires a bounded reason and reference")
            stopped = True
            continue
        if kind == "attempt":
            require(all(word(event.get(k)) for k in ("id", "task", "method", "condition")),
                    "invalid attempt identity")
            key = (event["task"], event["condition"], event["method"])
            if pending is not None:
                violations.append("ATTEMPT_WITH_UNRESOLVED_OUTCOME")
                continue
            if key in used or event["id"] in ids:
                violations.append("REPEAT_WITHOUT_CONDITION_OR_METHOD_CHANGE")
                continue
            if not any(key == (x["task"], x["condition"], x["method"]) for x in choices()):
                violations.append("ATTEMPT_NOT_IN_ELIGIBLE_SNAPSHOT")
                continue
            used.add(key)
            ids.add(event["id"])
            pending = event
        elif kind == "outcome":
            require(word(event.get("attempt")) and receipt(event.get("evidence")),
                    "outcome requires attempt binding and reference")
            result = event.get("result")
            require(result in ("DONE", "PROGRESS", "BLOCKED"), "unknown outcome")
            if pending is None or event["attempt"] != pending["id"]:
                violations.append("OUTCOME_WITHOUT_MATCHING_ATTEMPT")
                continue
            task = tasks[pending["task"]]
            ref = event["evidence"]["ref"]
            if ref in effects:
                violations.append("REUSED_OUTCOME_REFERENCE")
                continue
            if result == "BLOCKED":
                require(word(event.get("resume_when")) and word(event.get("owner")),
                        "blocker needs owner and resumption condition")
                task.update(resume_when=event["resume_when"], owner=event["owner"])
                # Try remaining distinct eligible alternatives before waiting.
                if not any(x["task"] == task["id"] for x in choices()):
                    task["state"] = "WAITING"
            elif result == "DONE":
                task["state"] = "DONE"
            else:
                # A progress receipt is not completion. A fresh observation is
                # needed before another attempt on this task.
                task["state"] = "REOBSERVE"
            effects.add(ref)
            outcomes[pending["id"]] = result
            pending = None
        elif kind == "report":
            require(unique_words(event.get("completed_attempts")), "report must name completed attempts")
            if any(outcomes.get(x) != "DONE" for x in event["completed_attempts"]):
                violations.append("COMPLETION_CLAIM_WITHOUT_DONE_OUTCOME")
            # Checkpoint reports never close a cycle. A no-work report can be
            # honest, but cannot substitute for executing an eligible task.
        else:
            if pending is not None:
                violations.append("END_WITH_UNRESOLVED_OUTCOME")
            if choices():
                violations.append("END_WITH_ELIGIBLE_WORK")
            if any(t["state"] == "REOBSERVE" or t["state"] == "READY" for t in tasks.values()):
                violations.append("END_WITH_UNRESOLVED_TASK_STATE")
            ended = True

    next_actions = choices()
    reobserve = sorted(t["id"] for t in tasks.values()
                       if t["state"] == "REOBSERVE" or
                       (t["state"] == "READY" and not any(x["task"] == t["id"] for x in next_actions)))
    if violations:
        status = "VIOLATION"
    elif stopped:
        status = "STOP_RECORDED"
    elif ended:
        status = "CYCLE_END_CONSISTENT"
    elif pending:
        status = "RESOLVE_OUTCOME"
    elif next_actions:
        status = "CONTINUE_ELIGIBLE_WORK"
    elif reobserve:
        status = "REFRESH_TASK_OBSERVATION"
    else:
        status = "END_OR_WAIT_CONSISTENT"
    return {"status": status, "authority": "NONE", "violations": violations,
            "next_actions": next_actions if status == "CONTINUE_ELIGIBLE_WORK" else [],
            "reobserve": reobserve, "recorded_outcomes": outcomes,
            "waiting": [{"task": t["id"], "owner": t["owner"], "resume_when": t["resume_when"]}
                        for t in tasks.values() if t["state"] == "WAITING"],
            "limit": "Checks supplied bounded ledger only; receipts, task eligibility, "
                     "coverage and STOP are not independently verified. No platform enforcement."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="JSON task snapshot and cycle ledger")
    a = p.parse_args()
    try:
        with open(a.input, encoding="utf-8") as f:
            result = assess(json.load(f))
    except (ValueError, OSError, TypeError) as exc:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result["status"] == "VIOLATION" else 0


if __name__ == "__main__":
    sys.exit(main())
