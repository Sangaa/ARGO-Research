#!/usr/bin/env python3
"""Verify a bounded local Git merge effect, and compare its tree with a test candidate.

Source: HORUS closure experience (#229 final-tree mismatch, #215/#216/#247
guarded integration). This is a read-only witness, not a CI attestation,
remote freshness check, review verdict, actor identity or merge authority.
"""
import argparse
import json
import os
import re
import subprocess
import sys

OID = re.compile(r"[0-9a-f]{40}")


def git(repo, *args):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1",
               GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(["git", "--no-replace-objects", "-C", repo, *args],
                          check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env=env).stdout.decode("utf-8").strip()


def commit(repo, oid):
    if not isinstance(oid, str) or not OID.fullmatch(oid):
        raise ValueError("full lowercase commit OID required")
    if git(repo, "cat-file", "-t", oid) != "commit":
        raise ValueError("object is not a commit: " + oid)
    return oid


def ancestor(repo, a, b):
    try:
        git(repo, "merge-base", "--is-ancestor", a, b)
    except subprocess.CalledProcessError as e:
        if e.returncode == 1:
            return False
        raise
    return True


def assess(repo, target_ref, before, head, merged, tested):
    if not isinstance(target_ref, str) or not target_ref.startswith(
            ("refs/heads/", "refs/remotes/")):
        raise ValueError("explicit local branch or remote-tracking ref required")
    git(repo, "check-ref-format", target_ref)
    if git(repo, "rev-parse", "--is-shallow-repository") != "false":
        raise ValueError("shallow history is not sufficient")
    tip = commit(repo, git(repo, "show-ref", "--verify", "--hash", target_ref))
    before, head, merged, tested = [commit(repo, x) for x in
                                    (before, head, merged, tested)]
    parents = git(repo, "show", "-s", "--format=%P", merged).split()
    # Require actual first-parent target history, not mere object existence
    # or reachability through a later unrelated side branch.
    first_parent = merged in git(repo, "rev-list", "--first-parent", tip).splitlines()
    already_present = ancestor(repo, head, before)
    merged_tree = git(repo, "rev-parse", merged + "^{tree}")
    tested_tree = git(repo, "rev-parse", tested + "^{tree}")
    problems = []
    if parents != [before, head]:
        problems.append("PARENT_BINDING_MISMATCH")
    if not first_parent:
        problems.append("MERGE_NOT_ON_LOCAL_TARGET_FIRST_PARENT")
    if already_present:
        problems.append("CANDIDATE_ALREADY_REACHABLE_BEFORE")
    if git(repo, "show-ref", "--verify", "--hash", target_ref) != tip:
        raise ValueError("local target ref moved during observation")
    effect = "LOCAL_MERGE_EFFECT_OBSERVED" if not problems else "MERGE_EFFECT_NOT_ESTABLISHED"
    matches = merged_tree == tested_tree
    return {
        "status": "MERGE_EFFECT_AND_TREE_MATCH" if not problems and matches else "MISMATCH",
        "effect": effect,
        "authority": "NONE",
        "target_ref": target_ref, "observed_local_tip": tip,
        "before": before, "candidate": head, "merge_commit": merged,
        "actual_parents": parents, "merge_on_target_first_parent": first_parent,
        "candidate_already_reachable_before": already_present,
        "tested_commit": tested, "tested_tree": tested_tree, "merged_tree": merged_tree,
        "tree_match": matches, "problems": problems + ([] if matches else ["TEST_TREE_MISMATCH"]),
        "ci_attestation": "NOT_VERIFIED",
        "limit": "Only local Git graph and tree identity; no assertion that tests ran, "
                 "which session performed the merge, that remote ref is fresh, or that "
                 "review/HOLD/permission conditions are satisfied. Merge commits only; "
                 "squash and rebase merges need separate witnesses."
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=".")
    for name in ("target-ref", "before", "head", "merged", "tested"):
        p.add_argument("--" + name, required=True)
    a = p.parse_args()
    try:
        out = assess(a.repo, a.target_ref, a.before, a.head, a.merged, a.tested)
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE",
                          "error": str(e)}))
        return 2
    print(json.dumps(out, indent=2))
    return 0 if out["status"] == "MERGE_EFFECT_AND_TREE_MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
