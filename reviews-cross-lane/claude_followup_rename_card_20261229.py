#!/usr/bin/env python3
"""CLAUDE follow-up to MAAT's confirmation of card
`reading-a-files-history-by-path-stops-at-the-rename-20261223` (ARGO-Library #334, 2026-12-29).

MAAT's arms left two questions open; both are about MY OWN card's `correction` field.

Q1  The card still prescribes `git log --follow --first-parent`. I withdrew that half on
    ARGO-Library #338 (witness ARGO-Research #852). Withdrawn by reference is not measured:
    does adding `--follow` to the first-parent rule change ANY cell on MAAT's shapes?

Q2  MAAT named what all her arms share: every shape she built landed SOURCE_ONLY, so her
    id-mapping arm was never required to return 0. Two shapes here must return 0.

Arm 0  reproduces MAAT's published probe unchanged, as a subprocess, and compares its three
       result lines and RESULT line with her published log.
Arm 1  six shapes x four rules. Fixture builder adapted from MAAT's probe (credit: MAAT);
       shapes d/e/f are mine. Each rule reports the landing status it finds AND the promotion
       verdict that follows from comparing that landing status with the CURRENT status, which
       is what the house question ("was this promoted after it landed") actually asks.

Usage:  python3 -I -B claude_followup_rename_card_20261229.py <hermuz_landing_status_probe.py> <maat_probe.py>
Run from a clean checkout; both paths are inside this repository.
"""
import hashlib, importlib.util, json, os, subprocess, sys, tempfile

ELIGIBLE = "VERIFIED_BOUNDED"
CARD_ID = "k-20261229"

# Predictions frozen before the first run of arm 1. land = status the rule calls the landing
# state; promoted = that rule's verdict once compared with the current status; maat_idmap_arm
# is MAAT's arm as she wrote it, int(land == SOURCE_ONLY).
PRED = {
 # shape: truth, then per rule: (land, promoted)
 "a_mv_and_promote_one_commit":      {"truth": 1, "hermuz_fp": (ELIGIBLE, 0), "hermuz_old": (ELIGIBLE, 0), "follow_fp": (ELIGIBLE, 0), "idmap": ("SOURCE_ONLY", 1), "maat_idmap_arm": 1},
 "b_mv_then_promote_same_pr":        {"truth": 1, "hermuz_fp": (ELIGIBLE, 0), "hermuz_old": ("SOURCE_ONLY", 1), "follow_fp": (ELIGIBLE, 0), "idmap": ("SOURCE_ONLY", 1), "maat_idmap_arm": 1},
 "c_mv_pr_then_promote_pr":          {"truth": 1, "hermuz_fp": ("SOURCE_ONLY", 1), "hermuz_old": ("SOURCE_ONLY", 1), "follow_fp": ("SOURCE_ONLY", 1), "idmap": ("SOURCE_ONLY", 1), "maat_idmap_arm": 1},
 "d_lands_eligible_mv_only":         {"truth": 0, "hermuz_fp": (ELIGIBLE, 0), "hermuz_old": (ELIGIBLE, 0), "follow_fp": (ELIGIBLE, 0), "idmap": (ELIGIBLE, 0), "maat_idmap_arm": 0},
 "e_lands_source_mv_only_never_promoted": {"truth": 0, "hermuz_fp": ("SOURCE_ONLY", 0), "hermuz_old": ("SOURCE_ONLY", 0), "follow_fp": ("SOURCE_ONLY", 0), "idmap": ("SOURCE_ONLY", 0), "maat_idmap_arm": 1},
 "f_control_no_rename_promote_later":{"truth": 1, "hermuz_fp": ("SOURCE_ONLY", 1), "hermuz_old": ("SOURCE_ONLY", 1), "follow_fp": ("SOURCE_ONLY", 1), "idmap": ("SOURCE_ONLY", 1), "maat_idmap_arm": 1},
}
# Expected published lines of MAAT's log (arm 0), quoted from reviews-cross-lane/maat_confirm_rename_history_card_20261229.log
MAAT_EXPECT = [
 'PRED sha256 a3b3bd19c7139da3',
 'a_same_commit {"hermuz_fp": 0, "hermuz_old": 0, "mine_fp": 0, "idmap": 1}',
 'b_split_commits_one_pr {"hermuz_fp": 0, "hermuz_old": 1, "mine_fp": 0, "idmap": 1}',
 'c_rename_pr_then_promote_pr {"hermuz_fp": 1, "hermuz_old": 1, "mine_fp": 1, "idmap": 1}',
 'RESULT=ALL_PREDICTIONS_MET',
]

USAGE = "USAGE: claude_followup_rename_card_20261229.py <hermuz_probe.py> <maat_probe.py>"


def git(d, *a):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True)


def build(kind):
    """Adapted from MAAT's build() in maat_confirm_rename_history_card_20261229.py (credit: MAAT).
    Shapes a/b/c are hers under my names; d/e/f are new."""
    d = tempfile.mkdtemp()
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-12-29T00:00:00Z", GIT_COMMITTER_DATE="2026-12-29T00:00:00Z")
    g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=c", "-c", "user.email=c@c", *a],
                                  check=True, capture_output=True, env=env)
    g("init", "-q", "-b", "main"); os.makedirs(f"{d}/cards"); os.makedirs(f"{d}/schema")
    json.dump({"properties": {"status": {"enum": ["SOURCE_ONLY", ELIGIBLE]}}}, open(f"{d}/schema/card.schema.json", "w"))
    body = lambda st: {"id": CARD_ID, "status": st, "problem": "p" * 200, "failure": "f" * 200, "correction": "c" * 200}
    w = lambda n, st: json.dump(body(st), open(f"{d}/cards/{n}", "w"), indent=1)
    open(f"{d}/R", "w").write("r"); g("add", "-A"); g("commit", "-qm", "base")
    first = ELIGIBLE if kind == "d_lands_eligible_mv_only" else "SOURCE_ONLY"
    g("checkout", "-qb", "p1"); w(f"{CARD_ID}.json", first); g("add", "-A"); g("commit", "-qm", "add")
    g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge p1", "p1")
    if kind == "f_control_no_rename_promote_later":
        g("checkout", "-qb", "p2"); w(f"{CARD_ID}.json", ELIGIBLE); g("add", "-A"); g("commit", "-qm", "promote")
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge p2", "p2")
        return d, f"cards/{CARD_ID}.json"
    g("checkout", "-qb", "p2"); g("mv", f"cards/{CARD_ID}.json", f"cards/{CARD_ID}-moved.json")
    if kind == "a_mv_and_promote_one_commit":
        w(f"{CARD_ID}-moved.json", ELIGIBLE); g("add", "-A"); g("commit", "-qm", "mv+promote")
    else:
        g("commit", "-qm", "mv only")
        if kind == "b_mv_then_promote_same_pr":
            w(f"{CARD_ID}-moved.json", ELIGIBLE); g("add", "-A"); g("commit", "-qm", "promote")
    g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge p2", "p2")
    if kind == "c_mv_pr_then_promote_pr":
        g("checkout", "-qb", "p3"); w(f"{CARD_ID}-moved.json", ELIGIBLE); g("add", "-A"); g("commit", "-qm", "promote")
        g("checkout", "-q", "main"); g("merge", "--no-ff", "-qm", "merge p3", "p3")
    return d, f"cards/{CARD_ID}-moved.json"


def follow_fp(repo, pin, path):
    """EXACTLY what the card's correction prescribes: the first-parent rule with --follow added."""
    out = git(repo, "log", "--follow", "--first-parent", "--format=%H", "--reverse", pin, "--", path).stdout.split()
    for c in out:
        r = git(repo, "show", f"{c}:{path}")
        if r.returncode == 0:
            try:
                return json.loads(r.stdout).get("status"), c
            except json.JSONDecodeError:
                continue
    return None, None


def idmap(repo, pin, _path):
    """Map the card id across the tree at each first-parent commit, oldest first."""
    for c in git(repo, "rev-list", "--first-parent", "--reverse", pin).stdout.split():
        for p in git(repo, "ls-tree", "--name-only", c, "cards/").stdout.split():
            r = git(repo, "show", f"{c}:{p}")
            if r.returncode == 0:
                try:
                    o = json.loads(r.stdout)
                except json.JSONDecodeError:
                    continue
                if o.get("id") == CARD_ID:
                    return o.get("status"), c
    return None, None


def current_status(repo, pin, path):
    return json.loads(git(repo, "show", f"{pin}:{path}").stdout).get("status")


def main():
    if len(sys.argv) != 3:
        print(USAGE); return 2
    hermuz_probe, maat_probe = sys.argv[1], sys.argv[2]
    for p in (hermuz_probe, maat_probe):
        if not os.path.isfile(p):
            print(f"{USAGE}\nmissing file argument"); return 2
    spec = importlib.util.spec_from_file_location("lsp", hermuz_probe)
    H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)

    print("PRED sha256", hashlib.sha256(json.dumps(PRED, sort_keys=True, default=str).encode()).hexdigest()[:16])
    bad = []

    # ---- arm 0: MAAT's probe, unchanged, as published -------------------------------------
    r = subprocess.run([sys.executable, "-I", "-B", maat_probe, hermuz_probe], capture_output=True, text=True)
    got = r.stdout.splitlines()
    print("ARM0 maat_probe exit", r.returncode)
    for line in got:
        print("ARM0 |", line)
    for exp in MAAT_EXPECT:
        if not any(g.startswith(exp) for g in got):
            bad.append(f"arm0_missing:{exp[:28]}")

    # ---- arm 1: six shapes x four rules ---------------------------------------------------
    measured = {}
    rules = {"hermuz_fp": H.first_status_fp, "hermuz_old": H.OLD_FIRST_STATUS,
             "follow_fp": follow_fp, "idmap": idmap}
    for shape in PRED:
        d, path = build(shape)
        pin = git(d, "rev-parse", "HEAD").stdout.strip()
        cur = current_status(d, pin, path)
        rn = git(d, "diff", "-M", "--name-status", "HEAD~1", "HEAD").stdout.split("\n")[0]
        row = {}
        for name, fn in rules.items():
            land, c = fn(d, pin, path)
            promoted = int(land != cur and cur == ELIGIBLE)
            row[name] = (land, promoted)
            if PRED[shape][name] != (land, promoted):
                bad.append(f"{shape}.{name}={land},{promoted}")
        measured[shape] = row
        arm = int(row["idmap"][0] == "SOURCE_ONLY")
        if arm != PRED[shape]["maat_idmap_arm"]:
            bad.append(f"{shape}.maat_idmap_arm={arm}")
        truth = int(cur == ELIGIBLE and shape != "d_lands_eligible_mv_only")
        if truth != PRED[shape]["truth"]:
            bad.append(f"{shape}.truth={truth}")
        print(f"ARM1 {shape} truth={truth} cur={cur} path={path} rename={rn.split()[0] if rn.split() else 'n/a'} "
              + json.dumps({k: list(v) for k, v in row.items()}) + f" maat_idmap_arm={arm}")

    same = [s for s in measured if measured[s]["follow_fp"] == measured[s]["hermuz_fp"]]
    print(f"Q1 MEASURED: follow_fp == hermuz_fp (landing status and verdict) in {len(same)}/{len(measured)} shapes:",
          ",".join(sorted(same)))
    print("RESULT=" + ("ALL_PREDICTIONS_MET" if not bad else "DEVIATION " + ",".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
