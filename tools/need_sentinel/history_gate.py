#!/usr/bin/env python3
"""Synthetic, read-only history gate for the Need/Sentinel pilot.

Session-derived research prototype. It does not inspect Git, repositories, or
private house data and has no mutation or governance authority.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REQUIRED = ("matrix", "review", "target")


def evaluate(request: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one synthetic change-control history, failing closed on gaps."""
    if request.get("decision_sensitive") is False:
        return {
            "status": "NOT_APPLICABLE",
            "reason": "ORDERED_REVIEW_DOES_NOT_AFFECT_THIS_DECISION",
            "decision_effect": "NO_AUTHORIZATION",
            "authority": "ADVISORY_SYNTHETIC_ONLY",
        }
    if request.get("decision_sensitive") is not True:
        return _unknown("DECISION_SENSITIVITY_UNSPECIFIED", "task_rule")
    tree_digest = request.get("tree_digest")
    attempt_id = request.get("attempt_id")
    checkpoint_id = request.get("latest_checkpoint")
    events = request.get("events")
    complete = request.get("history_complete")

    if not isinstance(tree_digest, str) or not tree_digest:
        return _unknown("MISSING_TREE_DIGEST", "tree_digest")
    if not isinstance(attempt_id, str) or not attempt_id:
        return _unknown("MISSING_ATTEMPT_ID", "attempt_id")
    if not isinstance(checkpoint_id, str) or not checkpoint_id:
        return _unknown("MISSING_CHECKPOINT_ID", "latest_checkpoint")
    if complete is not True:
        return _unknown("HISTORY_NOT_CONFIRMED_COMPLETE", "event_order_and_binding")
    if not isinstance(events, list):
        return _unknown("EVENTS_NOT_A_LIST", "event_order_and_binding")

    by_kind: dict[str, dict[str, Any]] = {}
    for event in events:
        if not isinstance(event, dict):
            return _unknown("MALFORMED_EVENT", "event_order_and_binding")
        kind = event.get("kind")
        if kind not in REQUIRED or kind in by_kind:
            return _unknown("UNEXPECTED_OR_DUPLICATE_EVENT", "event_order_and_binding")
        seq = event.get("seq")
        digest = event.get("subject_digest")
        event_attempt = event.get("attempt_id")
        event_checkpoint = event.get("checkpoint_id")
        if type(seq) is not int or seq < 0 or not isinstance(digest, str) or not digest:
            return _unknown("MALFORMED_EVENT_FIELDS", "event_order_and_binding")
        if not isinstance(event_attempt, str) or not event_attempt:
            return _unknown("MISSING_EVENT_ATTEMPT_ID", "event_attempt_provenance")
        if event_attempt != attempt_id:
            return _unknown("STALE_OR_FOREIGN_ATTEMPT", "event_attempt_provenance")
        if not isinstance(event_checkpoint, str) or not event_checkpoint:
            return _unknown("MISSING_EVENT_CHECKPOINT_ID", "event_checkpoint_provenance")
        if event_checkpoint != checkpoint_id:
            return _unknown("STALE_OR_FOREIGN_CHECKPOINT", "event_checkpoint_provenance")
        by_kind[kind] = event

    if set(by_kind) != set(REQUIRED):
        return _unknown("REQUIRED_EVENT_MISSING", "event_order_and_binding")
    if len({event["seq"] for event in by_kind.values()}) != len(REQUIRED):
        return _unknown("EVENT_ORDER_AMBIGUOUS", "event_order_and_binding")

    matrix, review, target = (by_kind[k] for k in REQUIRED)
    binding_matches = (
        matrix["subject_digest"] == review["subject_digest"] == tree_digest
        and target["subject_digest"] == tree_digest
    )
    signature = {
        "matrix_before_review": matrix["seq"] < review["seq"],
        "review_before_target": review["seq"] < target["seq"],
        "same_tree_binding": binding_matches,
    }
    ready = all(signature.values())
    return {
        "status": "READY" if ready else "HOLD",
        "reason": "ORDER_AND_BINDING_SATISFY_TOY_RULE" if ready else "TOY_RULE_NOT_SATISFIED",
        "decision_signature": signature,
        "decision_effect": "NO_AUTHORIZATION",
        "authority": "ADVISORY_SYNTHETIC_ONLY",
    }


def _unknown(reason: str, needed: str) -> dict[str, Any]:
    return {
        "status": "UNKNOWN",
        "reason": reason,
        "retrieve": needed,
        "decision_effect": "NO_AUTHORIZATION",
        "authority": "ADVISORY_SYNTHETIC_ONLY",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path, help="UTF-8 JSON request file")
    args = parser.parse_args(argv)
    try:
        request = json.loads(args.request.read_text(encoding="utf-8"))
        if not isinstance(request, dict):
            raise ValueError("request root must be an object")
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({
            "status": "UNKNOWN",
            "reason": "INVALID_REQUEST",
            "detail": str(exc),
            "decision_effect": "NO_AUTHORIZATION",
            "authority": "ADVISORY_SYNTHETIC_ONLY",
        }))
        return 2
    print(json.dumps(evaluate(request), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
