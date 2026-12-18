#!/usr/bin/env python3
"""Local append-only checkpoint files for the session decision/resume tools.

Source: SESSION_OPERATION_ARCHITECTURE_R01.md, checkpoint resume R01.
Explicit digest retrieval; never infer the latest checkpoint from timestamps.
Local storage only. A hash is not authenticity, authority, or a verified result.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import session_cycle_guard as guard
import session_checkpoint_resume as resume

HEX = re.compile(r"[0-9a-f]{64}")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def path_for(store, key):
    require(isinstance(key, str) and HEX.fullmatch(key), "full checkpoint SHA-256 required")
    return Path(store) / (key + ".json")


def read(store, key):
    path = path_for(store, key)
    require(not path.is_symlink() and path.is_file(), "checkpoint missing or not regular")
    record = json.loads(path.read_bytes())
    require(isinstance(record, dict) and set(record) == {"version", "parent", "ledger"},
            "invalid checkpoint record")
    require(record["version"] == 1 and digest(record) == key, "checkpoint digest mismatch")
    parent = record["parent"]
    require(parent is None or isinstance(parent, str) and HEX.fullmatch(parent),
            "invalid parent checkpoint")
    checked = guard.assess(record["ledger"])
    require(checked["status"] != "VIOLATION", "checkpoint contains ledger violations")
    return record


def transition(previous, ledger):
    old = previous["ledger"]
    if old["cycle_id"] == ledger["cycle_id"]:
        # Same cycle: freeze initial inventory/history and append events only.
        require({k: v for k, v in old.items() if k != "events"} ==
                {k: v for k, v in ledger.items() if k != "events"},
                "same cycle snapshot changed")
        require(ledger["events"][:len(old["events"])] == old["events"],
                "same cycle history rewritten")
        return
    # New cycle must use the actual resume interface, not reset prior attempts.
    fresh = {k: v for k, v in ledger.items()
             if k not in ("events", "prior_attempts", "history_complete", "history_evidence")}
    prepared = resume.resume({"checkpoint": old, "checkpoint_digest": resume.digest(old),
                             "fresh": fresh})
    require(prepared["status"] == "RESUME_LEDGER_PREPARED",
            "prior checkpoint requires reconciliation: " + prepared["status"])
    require({k: v for k, v in ledger.items() if k != "events"} ==
            {k: v for k, v in prepared["ledger"].items() if k != "events"},
            "new cycle did not preserve prepared history")


def save(store, ledger, parent=None):
    checked = guard.assess(ledger)
    require(checked["status"] != "VIOLATION", "refuse invalid cycle ledger")
    if parent is not None:
        transition(read(store, parent), ledger)
    record = {"version": 1, "parent": parent, "ledger": ledger}
    key = digest(record)
    dest = path_for(store, key)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Local trusted directory only. Write/fsync first, then publish without
    # replacing existing records. An interruption before link leaves no record.
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=dest.parent, prefix=".pending-", delete=False) as f:
            temp = Path(f.name)
            f.write(canonical(record) + b"\n")
            f.flush()
            os.fsync(f.fileno())
        try:
            os.link(temp, dest)
        except FileExistsError:
            require(read(store, key) == record, "existing record mismatch")
        if hasattr(os, "O_DIRECTORY"):
            fd = os.open(dest.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
    require(read(store, key) == record, "checkpoint readback mismatch")
    return {"status": "LOCAL_CHECKPOINT_STORED", "checkpoint": key,
            "parent": parent, "guard_status": checked["status"], "authority": "NONE"}


def load(store, key):
    record = read(store, key)
    # Verify immediate parent and its transition. Older ancestry is not
    # scanned automatically: this is a bounded read, not chain authentication.
    if record["parent"] is not None:
        transition(read(store, record["parent"]), record["ledger"])
    return {"status": "LOCAL_CHECKPOINT_READ", "checkpoint": key,
            "parent": record["parent"], "ledger": record["ledger"],
            "checkpoint_digest": resume.digest(record["ledger"]), "authority": "NONE"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--store", required=True, help="trusted local directory, not a shared untrusted path")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("save")
    s.add_argument("ledger")
    s.add_argument("--parent")
    l = sub.add_parser("load")
    l.add_argument("checkpoint")
    a = p.parse_args()
    try:
        if a.command == "save":
            out = save(a.store, json.loads(Path(a.ledger).read_text(encoding="utf-8")), a.parent)
        else:
            out = load(a.store, a.checkpoint)
    except (ValueError, TypeError, KeyError, OSError) as e:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(e)}))
        return 2
    out["limit"] = ("Local content identity and immediate transition only; no latest-head selection, "
                    "full-chain audit, remote durability, trusted origin or verified effects.")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
