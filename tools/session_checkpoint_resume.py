#!/usr/bin/env python3
"""Resume a bounded session ledger from a checkpoint and fresh task observation.

Source: SESSION_OPERATION_ARCHITECTURE_R01.md and Session Cycle Guard.
Preserves attempted method identities across cycles. No remote state, receipt,
session identity, authorization or checkpoint authenticity is certified here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import session_cycle_guard as guard


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def resume(data):
    guard.require(isinstance(data, dict), "request must be object")
    stop = data.get("stop")
    if stop is not None:
        guard.require(isinstance(stop, dict) and stop.get("reason") in
                      ("OWNER_STOP", "SAFETY", "PLATFORM_LIMIT", "COST_LIMIT")
                      and guard.receipt(stop.get("evidence")), "invalid stop")
        return {"status": "STOP_RECORDED", "authority": "NONE", "ledger": None}
    old, fresh = data["checkpoint"], data["fresh"]
    guard.require(isinstance(old, dict) and isinstance(fresh, dict), "invalid snapshots")
    guard.require(data.get("checkpoint_digest") == digest(old), "checkpoint digest mismatch")
    checked = guard.assess(old)
    guard.require(checked["status"] != "VIOLATION", "checkpoint ledger contains violations")
    guard.require(not fresh.get("events") and not fresh.get("prior_attempts"),
                  "fresh input must not supply attempts or events")
    guard.require(guard.word(fresh.get("cycle_id")) and fresh["cycle_id"] != old["cycle_id"],
                  "new cycle identity required")
    guard.require(fresh.get("inventory_complete") is True and
                  guard.receipt(fresh.get("inventory_evidence")), "fresh inventory required")
    rows = fresh.get("tasks")
    guard.require(isinstance(rows, list), "fresh tasks required")
    # Validate the snapshot with the existing guard before any reconciliation.
    new = dict(fresh, events=[], prior_attempts=[], history_complete=True,
               history_evidence={"origin": "checkpoint_reference",
                                 "ref": data["checkpoint_digest"]})
    guard.assess(new)
    if checked["status"] == "STOP_RECORDED":
        return {"status": "PRIOR_STOP_REQUIRES_AUTHORIZED_RESOLUTION",
                "authority": "NONE", "ledger": None}
    # A stopped or interrupted operation may have had a side effect. Never
    # manufacture a BLOCKED result or replay the write because it is absent.
    attempts = {e["id"]: e for e in old["events"] if e["kind"] == "attempt"}
    results = {e["attempt"]: e for e in old["events"] if e["kind"] == "outcome"}
    unresolved = sorted(set(attempts) - results.keys())
    if unresolved:
        return {"status": "RECONCILE_UNRESOLVED_ATTEMPTS", "authority": "NONE",
                "unresolved": unresolved, "ledger": None}
    prior = [dict(x) for x in old["prior_attempts"]]
    for aid, a in attempts.items():
        prior.append({k: a[k] for k in ("id", "task", "method", "condition")} |
                     {"evidence": results[aid]["evidence"]})
    new["prior_attempts"] = prior
    current = {t["id"]: t for t in rows}
    old_tasks = {t["id"]: t for t in old["tasks"]}
    prior_done = {t["id"] for t in old_tasks.values() if t["state"] == "DONE"}
    prior_done |= {attempts[aid]["task"] for aid, e in results.items() if e["result"] == "DONE"}
    issues = []
    for tid, t in old_tasks.items():
        if tid not in current:
            issues.append({"task": tid, "reason": "NOT_OBSERVED_VERIFY_DISPOSITION"})
            continue
        now = current[tid]
        if tid in prior_done and now["state"] != "DONE":
            issues.append({"task": tid, "reason": "PRIOR_DONE_DISPOSITION_CHANGED"})
        if now["state"] == "READY" and now["condition"] == t["condition"]:
            if t["state"] == "WAITING":
                issues.append({"task": tid, "reason": "WAITING_CONDITION_UNCHANGED"})
            if any(e["result"] == "PROGRESS" and attempts[aid]["task"] == tid
                   for aid, e in results.items()):
                issues.append({"task": tid, "reason": "PROGRESS_NEEDS_CHANGED_OBSERVATION"})
    if issues:
        return {"status": "RECONCILE_CHECKPOINT_DISPOSITIONS", "authority": "NONE",
                "issues": issues, "ledger": None}
    next_state = guard.assess(new)
    return {"status": "RESUME_LEDGER_PREPARED", "authority": "NONE",
            "checkpoint_digest": data["checkpoint_digest"],
            "new_ledger_digest": digest(new), "ledger": new,
            "guard": next_state,
            "limit": "Caller verifies checkpoint origin, fresh observation, receipts, "
                     "task identity, conditions and actual permissions. Hash is not a signature."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--digest-only", action="store_true",
                   help="print canonical JSON digest of checkpoint input")
    a = p.parse_args()
    try:
        data = json.loads(Path(a.input).read_text(encoding="utf-8"))
        if a.digest_only:
            print(digest(data))
            return 0
        result = resume(data)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] in ("RESUME_LEDGER_PREPARED", "STOP_RECORDED") else 1


if __name__ == "__main__":
    sys.exit(main())
