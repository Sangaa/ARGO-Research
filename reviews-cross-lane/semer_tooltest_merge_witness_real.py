"""SEMER: run tools/merge_execution_witness.py against six real Research merges of 2026-12-21.

Usage: python3 -I -B semer_tooltest_merge_witness_real.py <full (non-shallow) Research clone> <witness tool path>
Identities below were read from the GitHub pulls API (merge_commit_sha, head.sha, base.sha).
`before` is tried two ways: the merge commit's first parent, and the PR's API base.sha.
"""
import json, subprocess, sys
REPO, TOOL = sys.argv[1], sys.argv[2]
PRS = [  # number, merge_commit_sha, head.sha, API base.sha
 (725, "813396c4bddbaf1c97c9949fdc131530e529bf9a", "674599345f9efd0f568289691f1bb0c9cb0a9e08", "6d5d3e329ee9cebf8abc9bfbc2839a3346f2eb61"),
 (727, "418ae085633e920bcb3b9e066100ead3077eed76", "883652ce06692005ac60bdc2fe821044de1745b9", "84104306aaad95a93038fe36e5bf3bfd22ebe293"),
 (730, "6a8a90d7367d91a1f9eecbfc4ee037ad655e0064", "b9ed832e23b3ec2f2c47023d2933db3adc32006e", "418ae085633e920bcb3b9e066100ead3077eed76"),
 (721, "6d5d3e329ee9cebf8abc9bfbc2839a3346f2eb61", "ec7203d1d1cb88b3729f30e4707d802062a039ab", "9ca4d928aaeab94582bc93de5d9264784e409986"),
 (717, "e2d2db0c634f1fbf0d52982648bfd364ffdc6024", "826a38c23570ff88937daf8c7a196fd2c088f6d7", "ff4d45329b2587127015f9beeabf55d2a2c16f2c"),
 (713, "74ca4268f1fcf31715304b7f4c545f72eb4b8ab2", "c2506348ece97e4161999cee5d77bd054b9dcb0a", "c0c120ce7df807498b2ee268a1216b8ba099a96b"),
]
def first_parent(m):
    return subprocess.check_output(["git", "-C", REPO, "show", "-s", "--format=%P", m], text=True).split()[0]
for n, m, h, b in PRS:
    fp = first_parent(m)
    for label, before, tested in (("first_parent", fp, m), ("first_parent", fp, h), ("api_base", b, m)):
        p = subprocess.run([sys.executable, "-I", "-B", TOOL, "--repo", REPO, "--target-ref", "refs/remotes/origin/main",
                            "--before", before, "--head", h, "--merged", m, "--tested", tested], capture_output=True, text=True)
        d = json.loads(p.stdout)
        print(f"#{n} before={label} tested={'merge' if tested == m else 'head'} rc={p.returncode} {d['status']} {d.get('problems')}"
              f" api_base_is_first_parent={b == fp}")
