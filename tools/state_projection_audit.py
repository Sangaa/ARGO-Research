"""Find supplied finite rows that falsify a proposed decision-state projection."""
import argparse
from collections import defaultdict
from fractions import Fraction
import json
import re
import sys

# Fraction("1e999999999") builds 10**999999999 before anything checks its size, so one row
# would stop the tool (SEMER, Research #639). Bound the decimal exponent first. CPython's
# default int digit limit (4300) already bounds the digit strings themselves, and a value whose
# printed numerator or denominator passes that limit is refused with exit 2, not hung on.
MAX_DECIMAL_EXPONENT = 1000
EXPONENT = re.compile(r"[eE]([-+]?\d+(?:_\d+)*)\s*\Z")


def reject_float(token):
    raise ValueError(f"inexact JSON number is forbidden: {token}")


def reject_constant(token):
    raise ValueError(f"non-standard JSON constant is forbidden: {token}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def exact_value(value):
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, str):
        match = EXPONENT.search(value)
        if match:
            try:
                exponent = int(match.group(1))
            except ValueError as exc:
                raise ValueError(f"invalid exact rational value: {value[:40]!r}") from exc
            if abs(exponent) > MAX_DECIMAL_EXPONENT:
                raise ValueError(f"decimal exponent beyond {MAX_DECIMAL_EXPONENT} is refused: {value[:40]!r}")
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError(f"invalid exact rational value: {value!r}") from exc
    raise ValueError("value must be an integer or rational string")


def audit(document, keep):
    if not isinstance(document, dict) or type(document.get("schema")) is not int or document.get("schema") != 1:
        raise ValueError("root must be an object with schema=1")
    rows = document.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError("rows must be a nonempty list")
    if not isinstance(keep, list) or any(not isinstance(k, str) or not k for k in keep) or len(set(keep)) != len(keep):
        raise ValueError("keep fields must be unique nonempty strings")
    seen_ids = set()
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"row {index} must be an object")
        row_id = row.get("id")
        state = row.get("state")
        actions = row.get("optimal_actions")
        if not isinstance(row_id, str) or not row_id or row_id in seen_ids:
            raise ValueError(f"row {index} has missing or duplicate id")
        seen_ids.add(row_id)
        if not isinstance(state, dict):
            raise ValueError(f"row {row_id} state must be an object")
        missing = [key for key in keep if key not in state]
        if missing:
            raise ValueError(f"row {row_id} missing projection fields: {missing}")
        if not isinstance(actions, list) or not actions or any(not isinstance(a, str) or not a for a in actions) or len(set(actions)) != len(actions):
            raise ValueError(f"row {row_id} optimal_actions must be unique nonempty strings")
        value = exact_value(row.get("value"))
        projected = {key: state[key] for key in keep}
        key = json.dumps(projected, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        groups[key].append({"id": row_id, "value": str(value), "optimal_actions": sorted(actions), "state": projected})
    conflicts = []
    for projection, rows_in_group in sorted(groups.items()):
        signatures = {(row["value"], tuple(row["optimal_actions"])) for row in rows_in_group}
        if len(signatures) > 1:
            conflicts.append({"projection": json.loads(projection), "rows": rows_in_group})
    return {"sufficient_on_supplied_rows": not conflicts, "projection_fields": keep,
            "conflicts": conflicts, "scope": "finite supplied rows only; not a solver or coverage proof",
            "decision_effect": "NO_AUTHORIZATION"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("--keep", required=True, help="comma-separated state fields to retain")
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8") as stream:
            document = json.load(stream, parse_float=reject_float, parse_constant=reject_constant,
                                 object_pairs_hook=unique_object)
        keep = args.keep.split(",") if args.keep else []
        result = audit(document, keep)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "decision_effect": "NO_AUTHORIZATION"}, ensure_ascii=False, sort_keys=True))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))
    return 0 if result["sufficient_on_supplied_rows"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
