#!/usr/bin/env python3
"""Read-only review-scope delta, derived from HORUS closure experience (#215/216/247).

Separate unchanged reviewed blobs from the actual new candidate delta. A scoped
identity result is NOT a review, proof, CI receipt or permission to merge.
Requires real full commit objects and explicit reviewer-supplied scope.
"""
import argparse
import json
import os
import re
import subprocess
import sys

OID = re.compile(r"[0-9a-f]{40}")
REGULAR = {"100644", "100755"}


def git(repo, *args):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1")
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", repo, *args],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env
    ).stdout


def commit_tree(repo, oid):
    if not isinstance(oid, str) or not OID.fullmatch(oid):
        raise ValueError("expected a full lowercase commit OID, not a ref or prefix")
    if git(repo, "cat-file", "-t", oid).strip() != b"commit":
        raise ValueError("object is not a commit: " + oid)
    result = {}
    for entry in git(repo, "ls-tree", "-rz", "--full-tree", oid).split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        mode, kind, blob = meta.decode("ascii").split()
        name = path.decode("utf-8")
        if name in result:
            raise ValueError("duplicate path: " + name)
        result[name] = (mode, kind, blob)
    return result


def delta(a, b):
    return sorted(p for p in a.keys() | b.keys() if a.get(p) != b.get(p))


def compare(repo, reviewed_head, reviewed_base, candidate_head, candidate_base,
            reviewed_paths, dependencies):
    if not reviewed_paths or len(set(reviewed_paths)) != len(reviewed_paths):
        raise ValueError("review scope must be nonempty and contain unique exact paths")
    if len(set(dependencies)) != len(dependencies) or set(reviewed_paths) & set(dependencies):
        raise ValueError("dependency paths must be unique and distinct from reviewed paths")
    old, oldbase, new, newbase = [
        commit_tree(repo, oid) for oid in
        (reviewed_head, reviewed_base, candidate_head, candidate_base)
    ]
    for base, head in ((reviewed_base, reviewed_head), (candidate_base, candidate_head)):
        git(repo, "merge-base", "--is-ancestor", base, head)
    scope = set(reviewed_paths)
    for p in list(reviewed_paths) + list(dependencies):
        entry = old.get(p)
        if not entry or entry[0] not in REGULAR or entry[1] != "blob":
            raise ValueError("scope is not an existing regular file at reviewed head: " + p)
    changed_scope = sorted(p for p in scope if old[p] != new.get(p))
    changed_dependencies = sorted(p for p in dependencies if old[p] != new.get(p))
    candidate_delta = delta(newbase, new)
    outside = sorted(set(candidate_delta) - scope)
    # Base and full-tree movement are shown separately from the scoped evidence.
    return {
        "status": "DELTA_REVIEW_NEEDED" if changed_scope or changed_dependencies or outside
                  else "SCOPED_IDENTITY_ONLY",
        "authority": "NONE",
        "reviewed_head": reviewed_head, "reviewed_base": reviewed_base,
        "candidate_head": candidate_head, "candidate_base": candidate_base,
        "unchanged_reviewed_paths": sorted(scope - set(changed_scope)),
        "changed_reviewed_paths": changed_scope,
        "changed_dependencies": changed_dependencies,
        "declared_dependencies": sorted(dependencies),
        "candidate_delta_paths": candidate_delta,
        "candidate_delta_outside_review_scope": outside,
        "base_delta_paths": delta(oldbase, newbase),
        "full_tree_changed_paths": delta(old, new),
        "limit": "Content and mode identity only; scope/dependencies supplied by caller. "
                 "No independent review, completeness of dependencies, live freshness, "
                 "test validity, HOLD disposition or merge permission established."
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=".")
    for name in ("reviewed-head", "reviewed-base", "candidate-head", "candidate-base"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--reviewed-path", action="append", required=True)
    d = p.add_mutually_exclusive_group(required=True)
    d.add_argument("--dependency", action="append")
    d.add_argument("--no-known-dependencies", action="store_true")
    a = p.parse_args()
    try:
        result = compare(a.repo, a.reviewed_head, a.reviewed_base,
                         a.candidate_head, a.candidate_base, a.reviewed_path,
                         a.dependency or [])
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE",
                          "error": str(e)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result["status"] == "DELTA_REVIEW_NEEDED" else 0


if __name__ == "__main__":
    sys.exit(main())
