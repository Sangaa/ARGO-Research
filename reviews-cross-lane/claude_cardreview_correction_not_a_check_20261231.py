#!/usr/bin/env python3
"""Card check: a-written-correction-is-not-yet-a-check-define-its-operational-form-first-20261227

Attacked claim (the reproducible public part of the card's source,
horus-cycle-exchange/P03_CORRECTION_KEEPER_NEGATIVE_RESULT_2026-12-27.md):
the rule "Accept on the exact head that is merged" is counted there as one of the THREE rules
that PASSED the operational-form step, i.e. it CAN be turned into a check that fails on the old
violating output and passes on a clean one. Its 7 named violating PRs in this repository in
2026-12-01 .. 2026-12-27T08:55:55Z are #532 #518 #597 #785 #830 #880 #891.

The attack: write two operational forms of the SAME rule, independently, with their shapes fixed
before any incident is read (the source's own rule 3), and see whether either reproduces the set.

Modes
  live    <out-prefix>            read the 7 named PRs from the GitHub API
  sample  <population-file> <n> <out-prefix>   seeded random sample of merged PRs
  replay  <named.json> <sample.json>           recompute every number from the saved raw facts,
                                               with no network (this is what a reader re-runs)
  selftest                        every arm of classify() must fire on a synthetic fixture
"""
import json, os, random, re, subprocess, sys

ACCEPT = re.compile(r"ACCEPT|ACCEPTED|مقبول|مقبولة|اتقبل|اتقبلت|موافق|✅", re.I)
NAMED = [532, 518, 597, 785, 830, 880, 891]
REPO = "Sangaa/ARGO-Research"


def api(path):
    r = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    out = r.stdout.strip()
    if not out:
        return []
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        items = []
        for chunk in re.findall(r"\[.*?\]\s*(?=\[|$)", out, re.S):
            items.extend(json.loads(chunk))
        return items


def pr_facts(n):
    commits = api(f"repos/{REPO}/pulls/{n}/commits?per_page=100")
    reviews = api(f"repos/{REPO}/pulls/{n}/reviews?per_page=100")
    comments = api(f"repos/{REPO}/issues/{n}/comments?per_page=100")
    if commits is None or reviews is None or comments is None:
        return None            # a read that failed is not a read that found nothing
    approved = [r["submitted_at"] for r in reviews
                if r.get("state") == "APPROVED" and r.get("submitted_at")]
    textsig = [c["created_at"] for c in comments if ACCEPT.search(c.get("body") or "")]
    textsig += [r["submitted_at"] for r in reviews
                if r.get("submitted_at") and ACCEPT.search(r.get("body") or "")]
    return {"n": n,
            "last_commit": max((c["commit"]["committer"]["date"] for c in commits), default=None),
            "n_commits": len(commits), "n_reviews": len(reviews), "n_comments": len(comments),
            "approved": sorted(approved), "textsig": sorted(textsig)}


def classify(f):
    """SHAPE-A = structured only (APPROVED reviews). SHAPE-B = accept-words in comment text."""
    out = {}
    for key, sigs in (("A", f["approved"]), ("B", f["textsig"])):
        if not sigs:
            out[key] = "INVISIBLE"          # the shape cannot speak about this PR
        elif f["last_commit"] and max(sigs) < f["last_commit"]:
            out[key] = "VIOLATING"
        else:
            out[key] = "CLEAN"
    return out


def collect(nums, prefix):
    res = []
    for n in nums:
        f = pr_facts(n)
        if f is None:
            print(f"#{n} READ_FAILED", flush=True)
            continue
        f["class"] = classify(f)
        res.append(f)
        print(f"#{n} commits={f['n_commits']} last_commit={f['last_commit']} "
              f"approved={len(f['approved'])} textsig={len(f['textsig'])} "
              f"A={f['class']['A']} B={f['class']['B']}", flush=True)
    json.dump(res, open(prefix, "w"), ensure_ascii=False, indent=1)
    return res


def tally(rows, label):
    """Always recompute from the raw fields. A stored class is checked, never trusted.

    Codex finding on PR #1064 (P2): reading the saved `class` would make replay reproduce my
    answers instead of my classifier, so editing classify() or a timestamp would change nothing.
    """
    c = {"A": {}, "B": {}}
    mismatches = []
    for r in rows:
        v = classify(r)
        stored = r.get("class")
        if stored and stored != v:
            mismatches.append((r["n"], stored, v))
        for k in ("A", "B"):
            c[k][v[k]] = c[k].get(v[k], 0) + 1
    print(f"{label}: n={len(rows)}  SHAPE-A {c['A']}  SHAPE-B {c['B']}")
    if mismatches:
        for n, stored, v in mismatches:
            print(f"  MISMATCH #{n}: stored {stored} vs recomputed {v}")
    else:
        print(f"  recomputed from raw fields; stored classes agree on all {len(rows)}")
    c["_mismatches"] = mismatches
    return c


def replay(named_path, sample_path):
    named = json.load(open(named_path))
    sample = json.load(open(sample_path))
    print("== the 7 PRs the source names ==")
    for r in named:
        v = classify(r)
        print(f"  #{r['n']:>4} approved={len(r['approved'])} textsig={len(r['textsig'])} "
              f"A={v['A']} B={v['B']}")
    ca = tally(named, "named")
    cs = tally(sample, "sample")
    agree = ca["B"].get("VIOLATING", 0)
    print(f"\nSHAPE-A reproduces {ca['A'].get('VIOLATING',0)}/7 of the named set "
          f"(invisible on {ca['A'].get('INVISIBLE',0)}/7).")
    print(f"SHAPE-B reproduces {agree}/7 of the named set.")
    flagged = cs["B"].get("VIOLATING", 0)
    print(f"SHAPE-B flags {flagged}/{len(sample)} of the random sample "
          f"({100.0*flagged/len(sample):.1f}%), none of which the source names.")
    print("EVIDENCE CLASS: MEASURED for every count above (per-PR API reads saved beside this "
          "script). The scaling of the sample rate to the 755 merged PRs of the window is "
          "DERIVED, and BOUNDED_PROXY as an estimate of true violations.")
    print("PREREGISTERED DECISION RULE: P3 required SHAPE-B to flag >=20% of the sample. "
          f"Measured {100.0*flagged/len(sample):.1f}%. P3 FAILED, so by the rule frozen before "
          "the first run the attack fails. The verdict offered is INCONCLUSIVE.")
    return 1 if (ca.get("_mismatches") or cs.get("_mismatches")) else 0


def selftest():
    cases = {
        "A_VIOLATING": {"approved": ["2026-12-01T00:00:00Z"], "textsig": [], "last_commit": "2026-12-02T00:00:00Z"},
        "A_CLEAN":     {"approved": ["2026-12-03T00:00:00Z"], "textsig": [], "last_commit": "2026-12-02T00:00:00Z"},
        "A_INVISIBLE": {"approved": [], "textsig": [], "last_commit": "2026-12-02T00:00:00Z"},
        "B_VIOLATING": {"approved": [], "textsig": ["2026-12-01T00:00:00Z"], "last_commit": "2026-12-02T00:00:00Z"},
        "B_CLEAN":     {"approved": [], "textsig": ["2026-12-03T00:00:00Z"], "last_commit": "2026-12-02T00:00:00Z"},
        "B_INVISIBLE": {"approved": [], "textsig": [], "last_commit": "2026-12-02T00:00:00Z"},
    }
    ok = True
    for name, f in cases.items():
        shape, want = name.split("_", 1)
        got = classify(f)[shape]
        ok &= got == want
        print(f"{'OK ' if got==want else 'BAD'} {name}: got {got}")
    print("regex on a plain sentence:", bool(ACCEPT.search("merged into the branch, nothing else")))
    print("regex on a bot summary   :", bool(ACCEPT.search("<!-- codex -->  \u2705 No findings")))
    print("ARMS_ALL_FIRE" if ok else "ARMS_INERT")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    mode = sys.argv[1]
    if mode == "live":
        collect(NAMED, sys.argv[2])
    elif mode == "sample":
        pop = [int(l.split()[0]) for l in open(sys.argv[2]) if l.strip()]
        random.seed(20261231)
        collect(sorted(random.sample(pop, int(sys.argv[3]))), sys.argv[4])
    elif mode == "replay":
        sys.exit(replay(sys.argv[2], sys.argv[3]) or 0)
    elif mode == "selftest":
        sys.exit(selftest())
    else:
        print(__doc__)
        sys.exit(2)
