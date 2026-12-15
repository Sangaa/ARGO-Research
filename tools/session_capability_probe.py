#!/usr/bin/env python3
"""Read-only capability probes for session method selection.

Source: Library cards bind-scheduled-execution-to-work-capable-session and
bind-protection-evidence-to-target-repository. Probe an actual operation,
not the name of a session. No remote network, write test, or authorization.
"""
import os
from pathlib import Path
import re
import subprocess

OID = re.compile(r"[0-9a-f]{40}")


def git(repo, *args):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1",
               GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args],
                          env=env, check=True, capture_output=True,
                          text=True, timeout=15).stdout.strip()


def probe(repo, spec):
    """Positive result is a local observation, not permission for a later act."""
    if not isinstance(spec, dict):
        return {"status": "UNVERIFIED", "reason": "missing requirement"}
    kind = spec.get("kind")
    if kind != "LOCAL_GIT_READ":
        return {"status": "UNVERIFIED", "reason": "no supported probe for this capability"}
    ref, expected, origin = (spec.get(k) for k in ("ref", "head", "origin"))
    if not isinstance(ref, str) or not ref.startswith(("refs/heads/", "refs/remotes/")) \
            or not isinstance(expected, str) or not OID.fullmatch(expected) \
            or not isinstance(origin, str) or not origin.strip():
        return {"status": "UNVERIFIED", "reason": "exact ref, commit and origin required"}
    try:
        root = git(repo, "rev-parse", "--show-toplevel")
        if Path(root).resolve() != Path(repo).resolve():
            return {"status": "TARGET_MISMATCH", "reason": "checkout root differs"}
        git(repo, "check-ref-format", ref)
        # Compare origin exactly. Do not echo URL contents (may contain secrets).
        actual_origin = git(repo, "config", "--local", "--get-all", "remote.origin.url")
        if actual_origin != origin:
            return {"status": "TARGET_MISMATCH", "reason": "configured origin differs"}
        head = git(repo, "show-ref", "--verify", "--hash", ref)
        if head != expected:
            return {"status": "TARGET_MISMATCH", "reason": "local ref differs", "observed_head": head}
        if git(repo, "cat-file", "-t", head) != "commit":
            return {"status": "UNVERIFIED", "reason": "ref is not a commit"}
        # Read actual commit tree object, not simply executable presence.
        tree = git(repo, "rev-parse", head + "^{tree}")
        if git(repo, "cat-file", "-t", tree) != "tree":
            return {"status": "UNVERIFIED", "reason": "tree unavailable"}
        if git(repo, "show-ref", "--verify", "--hash", ref) != head:
            return {"status": "TARGET_MISMATCH", "reason": "ref moved during probe"}
        return {"status": "LOCAL_READ_OBSERVED", "head": head, "tree": tree,
                "ref": ref, "authority": "NONE",
                "limit": "Local read only; configured origin is a label, not remote identity, "
                         "freshness, write access or repository protection evidence."}
    except (OSError, ValueError, subprocess.SubprocessError):
        # Do not relay subprocess stderr or configured origin; may expose credentials.
        return {"status": "UNVERIFIED", "reason": "local Git read probe failed"}


def select(options, tasks, repo):
    """Only opt-in declared requirements are checked. Stable caller order."""
    evaluated = []
    for option in options:
        task = tasks[option["task"]]
        reqs = task.get("method_requirements")
        if reqs is None:
            result = {"status": "NOT_REQUESTED", "reason": "legacy advisory method"}
        elif not isinstance(reqs, dict) or option["method"] not in reqs:
            result = {"status": "UNVERIFIED", "reason": "method requirement missing"}
        else:
            spec = reqs[option["method"]]
            if isinstance(spec, dict) and spec.get("kind") == "LOCAL_GIT_READ" \
                    and spec.get("head") != option["condition"]:
                result = {"status": "TARGET_MISMATCH", "reason": "probe head not bound to task condition"}
            else:
                result = probe(repo, spec)
        evaluated.append({"option": option, "probe": result})
        if result["status"] in ("LOCAL_READ_OBSERVED", "NOT_REQUESTED"):
            return option, evaluated
    return None, evaluated
