#!/usr/bin/env python3
"""Extract a pinned public source capsule without cloning a repository.

Expected bundle blob and source revision must come from a trusted independent
repository observation. Checks byte identity, not source safety or permission.
No Git, network, arbitrary paths, auto execution or Library corpus is needed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

NAMES = frozenset(("session_decision.py", "session_cycle_guard.py",
    "session_checkpoint_resume.py", "session_checkpoint_store.py",
    "session_recovery_route.py", "session_capability_probe.py",
    "session_experience_applicability.py", "merge_execution_witness.py",
    "review_scope_delta.py", "session-decision-example.json"))
R03_NAMES = NAMES | {"session_command_receipt.py", "session_receipt_review.py"}
LIBRARY_NAMES = frozenset(("tools/search.py", "tools/session_experience_review.py",
    "tools/portable_card_corpus.py", "portable/session-experience-selected-r01.json"))
OID = re.compile(r"[0-9a-f]{40}")
MAX_BYTES = 250000


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(raw, expected_blob, revision, kind="kernel"):
    require(isinstance(expected_blob, str) and OID.fullmatch(expected_blob),
            "full trusted bundle Git blob required")
    require(isinstance(revision, str) and OID.fullmatch(revision),
            "full trusted source revision required")
    require(len(raw) <= MAX_BYTES, "capsule exceeds size bound")
    require(blob(raw) == expected_blob, "bundle blob mismatch")
    doc = json.loads(raw)
    kinds = {
        "kernel": ("ARGO_SESSION_KERNEL_SOURCE_R01", "Sangaa/ARGO-Research", NAMES),
        "kernel-r03": ("ARGO_SESSION_KERNEL_SOURCE_R03", "Sangaa/ARGO-Research", R03_NAMES),
        "library": ("ARGO_LIBRARY_RUNTIME_SOURCE_R01", "Sangaa/ARGO-Library", LIBRARY_NAMES),
    }
    require(kind in kinds, "unsupported capsule kind")
    fmt, repository, names = kinds[kind]
    require(isinstance(doc, dict) and doc.get("format") == fmt, "unknown source capsule format")
    require(doc.get("repository") == repository and
            doc.get("revision") == revision, "source identity mismatch")
    require(isinstance(doc.get("files"), list), "files must be list")
    files = {}
    for row in doc["files"]:
        require(isinstance(row, dict), "invalid file")
        name = row.get("path")
        require(isinstance(name, str) and name in names and name not in files,
                "unexpected or duplicate filename")
        require(isinstance(row.get("source"), str), "source must be UTF-8 text")
        data = row["source"].encode("utf-8")
        require(row.get("blob") == blob(data), "source blob mismatch: " + name)
        files[name] = data
    require(set(files) == names, "incomplete capsule")
    return files


def install(raw, expected_blob, revision, dest, kind="kernel"):
    files = validate(raw, expected_blob, revision, kind)
    dest = Path(dest)
    # Exclusive creation: never overwrite an existing checkout or directory.
    dest.mkdir(parents=False, exist_ok=False)
    written = []
    dirs = []
    try:
        if kind == "library":
            for dirname in ("tools", "portable"):
                directory = dest / dirname
                directory.mkdir()
                dirs.append(directory)
        for name, data in sorted(files.items()):
            path = dest / name
            with path.open("xb") as f:
                written.append(path)
                f.write(data)
            require(path.read_bytes() == data, "source readback mismatch: " + name)
    except (ValueError, OSError):
        for path in written:
            path.unlink(missing_ok=True)
        for directory in reversed(dirs):
            directory.rmdir()
        dest.rmdir()
        raise
    return {"status": "SOURCE_CAPSULE_EXTRACTED", "authority": "NONE",
            "source_revision": revision, "bundle_blob": expected_blob, "kind": kind,
            "files": len(files), "destination": str(dest),
            "limit": "Exact source bytes only; not a Git checkout. Library kind includes only selected cards; "
                     "no live refs, actual permissions, or session execution verified. "
                     "Code has not been executed by this installer."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle")
    p.add_argument("--expected-blob", required=True)
    p.add_argument("--source-revision", required=True)
    p.add_argument("--dest", required=True)
    p.add_argument("--kind", choices=("kernel", "kernel-r03", "library"), default="kernel")
    a = p.parse_args()
    try:
        with open(a.bundle, "rb") as f:
            raw = f.read(MAX_BYTES + 1)
        out = install(raw, a.expected_blob, a.source_revision, a.dest, a.kind)
    except (ValueError, OSError, TypeError, UnicodeError) as e:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(e)}))
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
