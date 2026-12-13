#!/usr/bin/env python3
"""Enumerate equal-summary, different-history synthetic cases."""

import itertools
import importlib.util
import json
import pathlib

_MODULE = pathlib.Path(__file__).with_name("history_gate.py")
_SPEC = importlib.util.spec_from_file_location("need_sentinel_history", _MODULE)
_HISTORY_GATE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_HISTORY_GATE)
evaluate = _HISTORY_GATE.evaluate


def main() -> int:
    orders = list(itertools.permutations(("matrix", "review", "target")))
    results = []
    for order in orders:
        events = [
            {"kind": kind, "seq": i, "subject_digest": "tree-A", "attempt_id": "attempt-A", "checkpoint_id": "checkpoint-A"}
            for i, kind in enumerate(order, start=1)
        ]
        request = {
            "decision_sensitive": True,
            "tree_digest": "tree-A",
            "attempt_id": "attempt-A",
            "latest_checkpoint": "checkpoint-A",
            "history_complete": True,
            "events": events,
        }
        results.append({"order": order, "status": evaluate(request)["status"]})

    statuses = [row["status"] for row in results]
    control = evaluate({"decision_sensitive": False})
    summary = {
        "model": "synthetic_change_control_v1",
        "cases": len(results),
        "distinct_tree_summaries": 1,
        "distinct_latest_checkpoints": 1,
        "adaptive_trace_queries": len(results),
        "ready": statuses.count("READY"),
        "hold": statuses.count("HOLD"),
        "unknown": statuses.count("UNKNOWN"),
        "decision_insensitive_control": control["status"],
        "decision_insensitive_trace_queries": 0,
        "cases_by_order": results,
        "limits": [
            "The six event orders are an enumerated toy model, not observed house data.",
            "Uniform weighting over permutations is not an operational frequency model.",
            "The rule is a synthetic change-control rule, not GOV-014A or a production policy.",
            "No retrieval quality, decision accuracy, or cost reduction is established outside these fixtures.",
        ],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["ready"] == 1 and summary["hold"] == 5 and summary["unknown"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
