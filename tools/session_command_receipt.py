#!/usr/bin/env python3
"""Explicit, bounded local command capture; never automatic task dispatch.

Use only trusted commands, in an authorized environment and private directory.
Not a sandbox: the command inherits the process's capabilities. Do not pass
secrets in arguments or publish raw receipts without inspection.
A zero exit or matching receipt does NOT establish the intended task effect.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

KEYS = ("cycle", "attempt", "task", "method", "condition")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def write_once(path, data):
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def valid_binding(binding):
    return isinstance(binding, dict) and set(binding) == set(KEYS) and all(
        isinstance(binding[k], str) and bool(binding[k].strip()) for k in KEYS)


def run(dest, cwd, binding, command, timeout):
    require(valid_binding(binding), "exact attempt binding required")
    require(isinstance(command, list) and command and
            all(isinstance(x, str) and "\0" not in x for x in command), "invalid argv")
    require(Path(command[0]).is_absolute(), "explicit absolute executable path required")
    require(isinstance(timeout, int) and 1 <= timeout <= 120, "timeout must be 1..120 seconds")
    cwd = Path(cwd).resolve(strict=True)
    require(cwd.is_dir(), "working directory required")
    dest = Path(dest).absolute()
    # Refuse to reuse a directory even when an earlier attempt has no outcome.
    # The caller must inspect an interrupted attempt, not overwrite its record.
    dest.mkdir(mode=0o700)
    intent = {"schema": "ARGO_COMMAND_INTENT_R01", "binding": binding,
              "argv": command, "cwd": str(cwd), "timeout_seconds": timeout,
              "created_unix_ns": time.time_ns()}
    raw = encode(intent)
    write_once(dest / "intent.json", raw)
    started = time.monotonic()
    # Stream directly to files rather than keeping arbitrary output in memory.
    # This is intended for bounded trusted commands, not a disk/resource sandbox.
    with (dest / "stdout.bin").open("xb") as out, (dest / "stderr.bin").open("xb") as err:
        try:
            proc = subprocess.run(command, cwd=cwd, stdin=subprocess.DEVNULL,
                                  stdout=out, stderr=err, timeout=timeout, shell=False)
            status, exit_code = "EXIT_OBSERVED", proc.returncode
        except subprocess.TimeoutExpired:
            status, exit_code = "TIMEOUT_EFFECT_UNRESOLVED", None
        except OSError:
            status, exit_code = "LAUNCH_ERROR", None
        for f in (out, err):
            f.flush()
            os.fsync(f.fileno())
    evidence = {}
    for name in ("stdout.bin", "stderr.bin"):
        evidence[name] = file_identity(dest / name)
    result = {"schema": "ARGO_COMMAND_RECEIPT_R01", "binding": binding,
              "intent_sha256": digest(raw), "status": status, "exit": exit_code,
              "elapsed_ms": round((time.monotonic() - started) * 1000),
              "recorded_unix_ns": time.time_ns(), "artifacts": evidence,
              "authority": "NONE", "task_effect": "NOT_VERIFIED"}
    receipt = encode(result)
    write_once(dest / "receipt.json", receipt)
    return verify(dest, binding, digest(receipt))


def file_identity(path):
    h = hashlib.sha256()
    total = 0
    require(path.is_file() and not path.is_symlink(), "regular artifact required")
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
            total += len(block)
    return {"sha256": h.hexdigest(), "bytes": total}


def verify(dest, binding, expected=None):
    require(valid_binding(binding), "exact attempt binding required")
    dest = Path(dest)
    ip = dest / "intent.json"
    require(ip.is_file() and not ip.is_symlink(), "intent missing")
    raw = ip.read_bytes()
    intent = json.loads(raw)
    require(intent.get("schema") == "ARGO_COMMAND_INTENT_R01" and
            intent.get("binding") == binding, "intent binding mismatch")
    rp = dest / "receipt.json"
    if not rp.exists() and not rp.is_symlink():
        return {"status": "ATTEMPT_EFFECT_UNRESOLVED", "authority": "NONE",
                "binding": binding, "task_effect": "NOT_VERIFIED"}
    require(rp.is_file() and not rp.is_symlink(), "regular receipt required")
    rr = rp.read_bytes()
    actual = digest(rr)
    require(expected is not None and actual == expected, "expected receipt digest mismatch")
    receipt = json.loads(rr)
    require(receipt.get("schema") == "ARGO_COMMAND_RECEIPT_R01" and
            receipt.get("binding") == binding and receipt.get("intent_sha256") == digest(raw),
            "receipt/intent binding mismatch")
    require(receipt.get("status") in ("EXIT_OBSERVED", "TIMEOUT_EFFECT_UNRESOLVED", "LAUNCH_ERROR"),
            "unknown command status")
    require(receipt.get("authority") == "NONE" and receipt.get("task_effect") == "NOT_VERIFIED",
            "invalid authority or task effect claim")
    code = receipt.get("exit")
    require((type(code) is int) if receipt["status"] == "EXIT_OBSERVED" else code is None,
            "invalid exit/status combination")
    artifacts = receipt.get("artifacts")
    require(isinstance(artifacts, dict) and set(artifacts) == {"stdout.bin", "stderr.bin"},
            "missing output identity")
    for name, identity in artifacts.items():
        require(file_identity(dest / name) == identity, "output artifact changed: " + name)
    return {"status": "LOCAL_RECEIPT_BYTES_MATCH", "receipt_sha256": actual,
            "receipt": receipt, "authority": "NONE", "task_effect": "NOT_VERIFIED",
            "limit": "Content and binding checks only; no actor authenticity, trusted "
                     "timestamp, external effect, authorization or proof of learning."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    for name in ("run", "verify"):
        q = sub.add_parser(name)
        q.add_argument("--dest", required=True)
        for key in KEYS:
            q.add_argument("--" + key, required=True)
        if name == "run":
            q.add_argument("--cwd", required=True)
            q.add_argument("--timeout", type=int, default=30)
            q.add_argument("argv", nargs=argparse.REMAINDER)
        else:
            q.add_argument("--expected-receipt-sha256", required=True)
    a = p.parse_args()
    binding = {k: getattr(a, k) for k in KEYS}
    try:
        if a.action == "run":
            command = a.argv[1:] if a.argv[:1] == ["--"] else a.argv
            result = run(a.dest, a.cwd, binding, command, a.timeout)
        else:
            result = verify(a.dest, binding, a.expected_receipt_sha256)
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as e:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE",
                          "task_effect": "NOT_VERIFIED", "error": str(e)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] != "LOCAL_RECEIPT_BYTES_MATCH":
        return 1
    record = result["receipt"]
    return 0 if record["status"] == "EXIT_OBSERVED" and record["exit"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
