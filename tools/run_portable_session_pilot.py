#!/usr/bin/env python3
"""Bounded portable pilot: exact capsule extraction, actual decision, no dispatch.

Use the independently observed source bundle blob identities and trusted installer
from the published pilot release. No network, repository cloning, writes to house
repositories, live permission claim, or automatic execution of selected actions.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import install_session_kernel as installer

KERNEL_REV = "ab7358cf558dc3b634d297ddb8e6fdd72a1c8d69"
LIBRARY_REV = "06dfbe38f4bebfa498e8179bbea8928ca57b3ef1"
LIBRARY_BLOB = "15362a18da2c425d3e92cda83ca51d16c5aea8d9"
CARD_REV = "2333cacc09164b8bc37a9be9e8fc2950c3d0a40d"
CARD_BLOB = "e7514c4617d4494039af87cd8a0d1c19228dfe77"


def bounded(path):
    with open(path, "rb") as f:
        return f.read(installer.MAX_BYTES + 1)


def run(kernel, kernel_blob, library, dest):
    start = time.monotonic()
    k, l = bounded(kernel), bounded(library)
    # Validate both packages before making a working directory.
    installer.validate(k, kernel_blob, KERNEL_REV, "kernel")
    installer.validate(l, LIBRARY_BLOB, LIBRARY_REV, "library")
    dest = Path(dest).resolve()
    dest.mkdir()
    kd, ld = dest / "kernel", dest / "library"
    installer.install(k, kernel_blob, KERNEL_REV, kd)
    installer.install(l, LIBRARY_BLOB, LIBRARY_REV, ld, "library")
    request = json.loads((kd / "session-decision-example.json").read_bytes())
    for task in request["ledger"]["tasks"]:
        task["experience"]["revision"] = CARD_REV
    inp = dest / "pilot-input.json"
    inp.write_text(json.dumps(request, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    command = [sys.executable, "-I", str(kd / "session_decision.py"), str(inp),
               "--repo", str(dest / "absent-checkout"), "--library", str(ld),
               "--library-capsule", str(ld / "portable/session-experience-selected-r01.json"),
               "--expected-library-capsule-blob", CARD_BLOB]
    p = subprocess.run(command, cwd=dest, capture_output=True, text=True, timeout=120)
    # Keep direct command evidence even if the decision does not pass.
    (dest / "stdout.txt").write_text(p.stdout, encoding="utf-8")
    (dest / "stderr.txt").write_text(p.stderr, encoding="utf-8")
    try:
        decision = json.loads(p.stdout)
    except ValueError:
        decision = {}
    exp = decision.get("experience") or {}
    groups = exp.get("groups") or {}
    checks = {
        "cli_exit_zero": p.returncode == 0,
        "alternate_method": decision.get("status") == "CONTINUE_ELIGIBLE_WORK"
            and decision.get("next") == {"task": "A", "method": "api", "condition": "head-1"},
        "selected_corpus": exp.get("status") == "LEXICAL_CANDIDATES"
            and exp.get("corpus_scope") == "SELECTED_CARDS_ONLY"
            and exp.get("cards_read") == 8 and exp.get("library_revision") == CARD_REV
            and exp.get("capsule_blob") == CARD_BLOB,
        "own_and_other": bool(groups.get("own_card_declared"))
            and bool(groups.get("other_or_mixed_author")),
        "not_applied": bool(groups) and all(
            row.get("outcome") == "NOT_APPLIED" and row.get("relevance") == "NOT_ASSESSED"
            for rows in groups.values() for row in rows),
        "no_checkout": not (kd / ".git").exists() and not (ld / ".git").exists(),
    }
    report = {
        "status": "BOUNDED_PORTABLE_PILOT_PASSED" if all(checks.values()) else "PILOT_NOT_PASSED",
        "authority": "NONE", "checks": checks, "kernel_revision": KERNEL_REV,
        "kernel_blob": kernel_blob, "library_revision": LIBRARY_REV,
        "library_blob": LIBRARY_BLOB, "card_revision": CARD_REV, "card_blob": CARD_BLOB,
        "python": sys.version, "command": command, "exit": p.returncode,
        "elapsed_ms": round((time.monotonic() - start) * 1000),
        "stdout_sha256": __import__("hashlib").sha256(p.stdout.encode()).hexdigest(),
        "stderr_sha256": __import__("hashlib").sha256(p.stderr.encode()).hexdigest(),
        "limit": "Synthetic ledger; actual local code and eight selected cards. "
                 "Does not test live Git, actual selected task execution, "
                 "semantic relevance, cross-session storage or source delivery."
    }
    (dest / "pilot-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--kernel", required=True)
    a.add_argument("--expected-kernel-blob", required=True)
    a.add_argument("--library", required=True)
    a.add_argument("--dest", required=True)
    args = a.parse_args()
    try:
        report = run(args.kernel, args.expected_kernel_blob, args.library, args.dest)
    except (ValueError, OSError, TypeError, KeyError, subprocess.SubprocessError) as e:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(e)}))
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "BOUNDED_PORTABLE_PILOT_PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
