"""Independent check of #402, written from its own fixture shape but not its cases."""
import importlib.util, sys
from pathlib import Path
ROOT = Path('/home/claude/argo-research/tools')
sys.path.insert(0, str(ROOT))
import session_checkpoint_resume as resume
import session_recovery_route as routing

def ev(r): return {"origin": "claude_independent_review", "ref": r}
def task(tid, depends=(), state="READY", cycle="old"):
    row = {"id": tid, "state": state, "condition": "h1",
           "methods": ["api"] if state == "READY" else [],
           "resources": [tid], "depends_on": list(depends),
           "evidence": ev(cycle + "-" + tid)}
    if state == "WAITING":
        row.update(owner="owner", resume_when="changed observation")
    return row

def run(old_rows, new_rows):
    old = {"cycle_id": "old", "inventory_complete": True,
           "inventory_evidence": ev("old-inv"), "tasks": old_rows,
           "history_complete": True, "history_evidence": ev("old-hist"),
           "events": [{"seq": 0, "kind": "attempt", "id": "a1", "task": "A",
                       "method": "api", "condition": "h1"}],
           "prior_attempts": []}
    fresh = {"cycle_id": "new", "inventory_complete": True,
             "inventory_evidence": ev("new-inv"), "tasks": new_rows}
    req = {"checkpoint": old, "checkpoint_digest": resume.digest(old), "fresh": fresh}
    out = routing.route(req)
    return out

def cands(o): return [x["task"] for x in o.get("independent_candidates", [])]

print("CASE 1 — the reported defect: C disappears, B depends on C")
old = [task("A"), task("B", ["C"]), task("C"), task("D")]
new = [task("A", cycle="new"), task("B", ["C"], cycle="new"), task("D", cycle="new")]
o = run(old, new)
print("   status:", o.get("status"), " candidates:", cands(o),
      " quarantined:", sorted(o.get("quarantined_tasks", [])))

print("\nCASE 2 — the COST side nobody measured: a task disappears that NOTHING depends on")
old2 = [task("A"), task("B"), task("Z"), task("D")]
new2 = [task("A", cycle="new"), task("B", cycle="new"), task("D", cycle="new")]
o2 = run(old2, new2)
print("   status:", o2.get("status"), " candidates:", cands(o2),
      " quarantined:", sorted(o2.get("quarantined_tasks", [])))

print("\nCASE 3 — control: nothing disappears at all")
new3 = [task(t, cycle="new") for t in ("A", "B", "C", "D")]
o3 = run([task("A"), task("B"), task("C"), task("D")], new3)
print("   status:", o3.get("status"), " candidates:", cands(o3),
      " quarantined:", sorted(o3.get("quarantined_tasks", [])))

print("\nCASE 4 — his added protection: the disappeared task's own data is incomplete")
bad = task("C")
bad.pop("resources")                       # footprint cannot be established
old4 = [task("A"), task("B", ["C"]), bad, task("D")]
new4 = [task("A", cycle="new"), task("B", ["C"], cycle="new"), task("D", cycle="new")]
try:
    o4 = run(old4, new4)
    print("   status:", o4.get("status"), " excluded:", o4.get("excluded"),
          " candidates:", cands(o4))
except Exception as e:
    print("   raised:", type(e).__name__, e)
