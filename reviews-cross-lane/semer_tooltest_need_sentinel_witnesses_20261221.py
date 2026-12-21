import importlib.util, sys, copy, json
def load(p):
    s = importlib.util.spec_from_file_location("g", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
g = load(sys.argv[1])
def base():
    ev = [{"kind": k, "seq": n, "subject_digest": "tree-A", "attempt_id": "attempt-A", "checkpoint_id": "checkpoint-A"} for n, k in enumerate(["matrix","review","target"], 1)]
    return {"decision_sensitive": True, "tree_digest": "tree-A", "attempt_id": "attempt-A", "latest_checkpoint": "checkpoint-A", "history_complete": True, "events": ev}
W = {}
r = base(); r["events"] = [dict(e, seq=s) for e, s in zip(r["events"], [False, True, 2])]; W["bool_seq"] = r
r = base(); r["events"][0]["seq"] = -5; W["neg_seq"] = r
r = base(); r["events"].append(dict(r["events"][1], seq=9)); W["dup_review_after_target"] = r
r = base(); r["events"].insert(0, dict(r["events"][1], seq=0)); W["dup_review_before_matrix"] = r
r = base(); r["events"][0]["subject_digest"] = "tree-OLD"; r["events"][1]["subject_digest"] = "tree-OLD"; W["matrix_review_on_old_tree"] = r
r = base(); r["history_complete"] = "yes"; W["complete_is_string"] = r
r = base(); r["decision_sensitive"] = 1; W["sensitive_is_1"] = r
r = base(); r["events"].append("junk"); W["non_dict_event"] = r
for k, v in W.items():
    try: out = g.evaluate(v); print(k, out["status"], out.get("reason"))
    except Exception as e: print(k, "CRASH", type(e).__name__)
