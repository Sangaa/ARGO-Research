"""Real module-level recovery controls for disappearing checkpoint task IDs.

Synthetic inputs only; route() remains an advisory candidate classifier.
Original #311's strict resume and authority semantics remain unchanged.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import session_checkpoint_resume as resume
import session_recovery_route as routing


def evidence(ref):
    return {"origin": "synthetic_case", "ref": ref}


def task(tid, depends=(), state="READY", condition="h1", cycle="old"):
    row = {
        "id": tid, "state": state, "condition": condition,
        "methods": ["api"] if state == "READY" else [],
        "resources": [tid], "depends_on": list(depends),
        "evidence": evidence(cycle + "-" + tid),
    }
    if state == "WAITING":
        row.update(owner="owner", resume_when="changed observation")
    return row


def trial(old_rows, new_rows):
    old = {
        "cycle_id": "old", "inventory_complete": True,
        "inventory_evidence": evidence("old-inventory"),
        "tasks": old_rows, "history_complete": True,
        "history_evidence": evidence("old-history"),
        "events": [
            {"seq": 0, "kind": "attempt", "id": "a1", "task": "A",
             "method": "api", "condition": "h1"}
        ],
        "prior_attempts": [],
    }
    fresh = {
        "cycle_id": "new", "inventory_complete": True,
        "inventory_evidence": evidence("new-inventory"),
        "tasks": new_rows,
    }
    request = {"checkpoint": old, "checkpoint_digest": resume.digest(old),
               "fresh": fresh}
    strict = resume.resume(request)
    assert strict["status"] == "RECONCILE_UNRESOLVED_ATTEMPTS", strict
    assert strict["authority"] == "NONE", strict
    routed = routing.route(request)
    assert routed["authority"] == "NONE", routed
    assert routed["reconciliation"] == strict, routed
    return routed


def candidates(out):
    return [x["task"] for x in out["independent_candidates"]]


def run_controls():
    old = [task("A"), task("B", ["C"]), task("C"), task("D")]
    missing = [task("A", cycle="new"), task("B", ["C"], cycle="new"),
               task("D", cycle="new")]
    out = trial(old, missing)
    assert candidates(out) == ["D"], out
    assert {"A", "B", "C"} <= set(out["quarantined_tasks"]), out

    present = [task("A", cycle="new"), task("B", ["C"], cycle="new"),
               task("C", cycle="new"), task("D", cycle="new")]
    out = trial(old, present)
    assert candidates(out) == ["B", "C", "D"], out

    old_chain = old + [task("E", ["B"])]
    fresh_chain = missing + [task("E", ["B"], cycle="new")]
    out = trial(old_chain, fresh_chain)
    assert candidates(out) == ["D"], out
    assert {"A", "B", "C", "E"} <= set(out["quarantined_tasks"]), out

    old_waiting = [task("A"), task("B", state="WAITING"), task("D")]
    new_waiting = [task("A", cycle="new"),
                   task("B", condition="h2", cycle="new"),
                   task("D", cycle="new")]
    out = trial(old_waiting, new_waiting)
    assert candidates(out) == ["D"], out

    # Unknown old footprint cannot silently establish independence.
    old_bad = [task("A"), task("B", ["C"]), task("C"), task("D")]
    old_bad[2]["resources"] = []
    out = trial(old_bad, missing)
    assert out["status"] == "INDEPENDENCE_UNESTABLISHED", out
    assert not out["independent_candidates"], out

    # An unrelated disappeared task must not hide the truly independent D.
    out = trial(old + [task("X")], missing)
    assert candidates(out) == ["D"], out
    assert "X" in out["quarantined_tasks"], out

    print("RECOVERY_MISSING_TASK_R01 PASS 6/6; authority NONE")


if __name__ == "__main__":
    run_controls()
