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
  population <out-file>           the ordered population: every PR of this repository merged in
                                  the window, newest API read, written as "<number> <merged_at>
                                  <head sha>" sorted by number (this is the input to `sample`)
  live    <out-file>              read the 7 named PRs from the GitHub API
  sample  <population-file> <n> <out-file>     seeded random sample of that population
  replay  <named.json> <sample.json>           recompute every number from the saved raw facts,
                                               with no network (this is what a reader re-runs).
                                               Exits 1 on evidence that is incomplete or whose
                                               stored class disagrees with the classifier.
  selftest                        every arm of classify() must fire on a synthetic fixture

A read that failed is not a read that found nothing: a PR whose API read fails is recorded in
`read_failed`, `collect` exits 1, and `replay` refuses the file.
"""
import json, os, random, re, subprocess, sys

ACCEPT = re.compile(r"ACCEPT|ACCEPTED|مقبول|مقبولة|اتقبل|اتقبلت|موافق|✅", re.I)
NAMED = [532, 518, 597, 785, 830, 880, 891]
REPO = "Sangaa/ARGO-Research"
WINDOW = ("2026-12-01", "2026-12-27T08:55:55Z")   # the window the attacked source measured in
P3_THRESHOLD_PCT = 20.0   # frozen in ..._predictions.txt before the first run; never edit
P2_THRESHOLD_PCT = 90.0   # same file: SHAPE-A invisible on >=90% of the sample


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


def population(out):
    """Every merged PR of this repository inside the window, ordered by number."""
    prs = api(f"repos/{REPO}/pulls?state=closed&per_page=100&sort=created&direction=asc")
    if prs is None:
        print("POPULATION_READ_FAILED")
        return 1
    rows = sorted((p["number"], p["merged_at"], p["head"]["sha"]) for p in prs
                  if p["merged_at"] and WINDOW[0] <= p["merged_at"] <= WINDOW[1])
    with open(out, "w") as fh:
        for n, m, h in rows:
            fh.write(f"{n} {m} {h}\n")
    print(f"population: {len(rows)} merged PRs in {WINDOW[0]} .. {WINDOW[1]} -> {out}")
    return 0


def collect(nums, out):
    res, failed = [], []
    for n in nums:
        f = pr_facts(n)
        if f is None:
            failed.append(n)
            print(f"#{n} READ_FAILED", flush=True)   # not the same as a PR with nothing in it
            continue
        f["class"] = classify(f)
        res.append(f)
        print(f"#{n} commits={f['n_commits']} last_commit={f['last_commit']} "
              f"approved={len(f['approved'])} textsig={len(f['textsig'])} "
              f"A={f['class']['A']} B={f['class']['B']}", flush=True)
    json.dump({"schema": "CLAUDE-CARDREVIEW-PR-FACTS/V1", "repo": REPO, "window": list(WINDOW),
               "requested": list(nums), "read_failed": failed, "rows": res},
              open(out, "w"), ensure_ascii=False, indent=1)
    if failed:
        print(f"COLLECTION_INCOMPLETE: {len(failed)} of {len(nums)} reads failed: {failed}")
        return 1
    return 0


def load(path, label):
    """Refuse evidence that does not cover everything it was asked for."""
    d = json.load(open(path))
    if isinstance(d, list):                      # the first version of these files
        raise SystemExit(f"{label}: old list format, no requested/read_failed provenance")
    rows, req, failed = d["rows"], d["requested"], d["read_failed"]
    got = [r["n"] for r in rows]
    missing = [n for n in req if n not in got]
    if failed or missing:
        print(f"{label}: EVIDENCE INCOMPLETE — read_failed={failed} missing={missing}")
        return rows, False
    print(f"{label}: {len(rows)} of {len(req)} requested PRs present, no failed read")
    return rows, True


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
    named, ok_n = load(named_path, "named")
    sample, ok_s = load(sample_path, "sample")
    complete = ok_n and ok_s
    if set(r["n"] for r in named) != set(NAMED):
        print(f"named: NOT the 7 PRs the source names: {sorted(r['n'] for r in named)}")
        complete = False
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
    # The frozen rule is a conjunction: "If P2 AND P3 both hold ...". Both are computed here from
    # the evidence being replayed; neither outcome is written into the print.
    rate3 = 100.0 * flagged / len(sample)
    p3_held = rate3 >= P3_THRESHOLD_PCT
    rate2 = 100.0 * cs["A"].get("INVISIBLE", 0) / len(sample)
    p2_held = rate2 >= P2_THRESHOLD_PCT
    print(f"PREREGISTERED DECISION RULE (conjunction, frozen before the first run):")
    print(f"  P2 needed SHAPE-A invisible on >={P2_THRESHOLD_PCT:.0f}% of the sample. "
          f"Measured {rate2:.1f}%. P2 {'HELD' if p2_held else 'FAILED'}.")
    print(f"  P3 needed SHAPE-B to flag >={P3_THRESHOLD_PCT:.0f}% of the sample. "
          f"Measured {rate3:.1f}%. P3 {'HELD' if p3_held else 'FAILED'}.")
    print("  => " + ("both held, so the attack stands on its frozen terms and the verdict it "
                     "supports is CONFIRMED_BOUNDED for the scope in the record."
                     if (p2_held and p3_held) else
                     "the conjunction fails, so by the rule frozen before the first run the "
                     "attack fails and the verdict offered is INCONCLUSIVE."))
    print(f"  (The run this record reports measured P2 100.0% and P3 5.0% on {len(sample)} PRs; "
          "a different number here means you are replaying different evidence.)")
    if not complete:
        print("REFUSED: the numbers above rest on incomplete evidence, so they are not a result.")
    return 0 if (complete and not ca.get("_mismatches") and not cs.get("_mismatches")) else 1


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
    if mode == "population":
        sys.exit(population(sys.argv[2]))
    elif mode == "live":
        sys.exit(collect(NAMED, sys.argv[2]))
    elif mode == "sample":
        pop = [int(l.split()[0]) for l in open(sys.argv[2]) if l.strip()]
        random.seed(20261231)
        sys.exit(collect(sorted(random.sample(pop, int(sys.argv[3]))), sys.argv[4]))
    elif mode == "replay":
        sys.exit(replay(sys.argv[2], sys.argv[3]) or 0)
    elif mode == "selftest":
        sys.exit(selftest())
    else:
        print(__doc__)
        sys.exit(2)
