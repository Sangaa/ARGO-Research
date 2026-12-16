#!/usr/bin/env python3
"""Route independent work around a checkpoint reconciliation problem.

Source: AGENTS.md §3H, session checkpoint resume R01. This is a read-only
diagnostic, not a replacement ledger. It cannot settle an interrupted write,
prove task independence, or authorize execution.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import session_cycle_guard as guard
import session_checkpoint_resume as resume


def route(data):
    guard.require(isinstance(data, dict), "request must be object")
    result = resume.resume(data)
    status = result["status"]
    out = {"status": status, "authority": "NONE", "reconciliation": result,
           "independent_candidates": [], "excluded": [],
           "limit": "Declared dependency/resource footprints only; no executable "
                    "ledger, live independence proof or permission. Resolve affected "
                    "checkpoint before resuming that task."}
    if status not in ("RECONCILE_UNRESOLVED_ATTEMPTS", "RECONCILE_CHECKPOINT_DISPOSITIONS"):
        return out
    old, fresh = data["checkpoint"], data["fresh"]
    attempts = {e["id"]: e for e in old["events"] if e["kind"] == "attempt"}
    if status == "RECONCILE_UNRESOLVED_ATTEMPTS":
        affected = {attempts[x]["task"] for x in result["unresolved"]}
    else:
        affected = {x["task"] for x in result["issues"]}
    old_tasks = {t["id"]: t for t in old["tasks"]}
    new_tasks = {t["id"]: t for t in fresh["tasks"]}
    # Compare BOTH snapshots: a changed footprint is itself uncertain. Missing
    # declarations never silently establish independence.
    all_ids = old_tasks.keys() | new_tasks.keys()
    footprint = {}
    for tid in sorted(all_ids):
        rows = [m[tid] for m in (old_tasks, new_tasks) if tid in m]
        values = []
        for row in rows:
            resources, deps = row.get("resources"), row.get("depends_on")
            if not guard.unique_words(resources) or not resources or \
                    not guard.unique_words(deps) or tid in deps or \
                    not set(deps) <= all_ids:
                values = []
                break
            values.append((set(resources), set(deps)))
        if values and all(x == values[0] for x in values):
            footprint[tid] = values[0]
    # A missing old task has an unresolved disposition even when strict
    # resume returned early for a different unresolved attempt. An unknown
    # footprint in either quarantine seed must fail closed BEFORE traversal;
    # the closure reads footprint[q] for every quarantined task.
    missing_old = old_tasks.keys() - new_tasks.keys()
    quarantined_seed = set(affected) | set(missing_old)
    if any(t not in footprint for t in quarantined_seed):
        out["status"] = "INDEPENDENCE_UNESTABLISHED"
        out["excluded"] = sorted(all_ids - footprint.keys())
        return out
    quarantine = quarantined_seed
    # Compute transitive closure of resource overlap and declared dependencies
    # in BOTH directions. This conservative model may over-quarantine.
    changed = True
    while changed:
        changed = False
        for tid, (resources, deps) in footprint.items():
            if tid in quarantine:
                continue
            if any(resources & footprint[q][0] or q in deps or
                   tid in footprint[q][1] for q in quarantine):
                quarantine.add(tid)
                changed = True
    used = {(a["task"], a["condition"], a["method"]) for a in old["prior_attempts"]}
    used |= {(a["task"], a["condition"], a["method"]) for a in attempts.values()}
    # Unknown footprints in the dependency graph may hide an indirect edge.
    # Refuse routing if any member of the bounded inventory is unknown.
    if set(footprint) != all_ids:
        out["status"] = "INDEPENDENCE_UNESTABLISHED"
        out["excluded"] = sorted(all_ids - footprint.keys())
        return out
    out["quarantined_tasks"] = sorted(quarantine)
    for row in fresh["tasks"]:
        tid = row["id"]
        if tid in quarantine or row["state"] != "READY":
            continue
        # The strict resume result can omit other disposition changes when
        # unresolved writes are present. Do not reopen prior DONE or WAITING
        # work or PROGRESS at the same condition in this diagnostic.
        prior = old_tasks.get(tid)
        if prior is not None and prior["state"] in ("DONE", "WAITING"):
            continue
        prior_results = [e["result"] for e in old["events"] if e["kind"] == "outcome"
                         and attempts[e["attempt"]]["task"] == tid]
        if "DONE" in prior_results or ("PROGRESS" in prior_results and prior is not None
                                     and prior["condition"] == row["condition"]):
            continue
        for method in row["methods"]:
            if (tid, row["condition"], method) not in used:
                out["independent_candidates"].append({
                    "task": tid, "condition": row["condition"], "method": method,
                    "status": "DECLARED_DISJOINT_REQUIRES_LIVE_CHECK"})
    out["status"] = ("INDEPENDENT_CANDIDATES_IDENTIFIED" if out["independent_candidates"]
                     else "NO_DECLARED_INDEPENDENT_CANDIDATE")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    a = p.parse_args()
    try:
        out = route(json.loads(Path(a.input).read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(exc)}))
        return 2
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out["status"] in ("INDEPENDENT_CANDIDATES_IDENTIFIED",
        "RESUME_LEDGER_PREPARED", "STOP_RECORDED") else 1


if __name__ == "__main__":
    sys.exit(main())
