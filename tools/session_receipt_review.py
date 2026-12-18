"""Bind optional command receipts to current-cycle ledger attempts.

Do not expose command arguments or raw output. A receipt is a local content
check, not a trusted attestation or an effect witness. No action is launched.
"""
from pathlib import Path
import re

import session_command_receipt as receipt

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
SHA = re.compile(r"[0-9a-f]{64}")


def review(ledger, checked, claims, root):
    if not isinstance(claims, dict):
        raise ValueError("command_receipts must be an object")
    attempts = {e["id"]: e for e in ledger["events"] if e["kind"] == "attempt"}
    if not set(claims) <= attempts.keys():
        raise ValueError("command receipt must name a current-cycle attempt")
    results = []
    for aid, expected in sorted(claims.items()):
        a = attempts[aid]
        row = {"attempt": aid, "task": a["task"],
               "reported_outcome": checked["recorded_outcomes"].get(aid),
               "authority": "NONE", "task_effect": "NOT_VERIFIED"}
        binding = {"cycle": ledger["cycle_id"], "attempt": aid, "task": a["task"],
                   "method": a["method"], "condition": a["condition"]}
        try:
            if root is None or not ID.fullmatch(aid) or not isinstance(expected, str) \
                    or not SHA.fullmatch(expected):
                raise ValueError("missing trusted root or invalid attempt/digest")
            path = Path(root) / aid
            if path.is_symlink():
                raise ValueError("symlinked attempt directory")
            observed = receipt.verify(path, binding, expected)
            row["status"] = observed["status"]
            if observed["status"] == "LOCAL_RECEIPT_BYTES_MATCH":
                rec = observed["receipt"]
                row.update(receipt_sha256=observed["receipt_sha256"],
                           command_status=rec["status"], exit=rec["exit"],
                           artifacts=rec["artifacts"])
        except (ValueError, OSError, TypeError, KeyError, AttributeError):
            row["status"] = "UNVERIFIED"
        row["needs_reconciliation"] = (
            row["status"] != "LOCAL_RECEIPT_BYTES_MATCH"
            or row.get("command_status") != "EXIT_OBSERVED"
            or row["reported_outcome"] is None
            or (row["reported_outcome"] == "DONE" and row.get("exit") != 0))
        results.append(row)
    return results
