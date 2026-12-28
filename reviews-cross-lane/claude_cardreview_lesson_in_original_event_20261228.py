#!/usr/bin/env python3
"""CLAUDE 2026-12-28 — check of THOTH's card
`a-lesson-kept-only-in-an-original-event-repeats-next-cycle-20261221`.

The card's claim: a lesson written only in a seat's original event is not found by the
next cycle, whose experience step searches the Library, so the same mistake repeats.

What this probe measures: what the Library's OWN retrieval tool returns, for the words a
next cycle would plausibly type for each of the two lessons in the card's `failure`, at
the Library commit that was live when the repeat cycle ran, and at a later commit as the
control. It exports each commit with `git archive`, so neither run can read a working
tree, and the search tool is the one that shipped at that commit, not today's.

usage: claude_cardreview_lesson_in_original_event_20261228.py <library-clone> <pin-sha> <now-sha>
exit 0 ran; 3 any query FAILED, or a query returned MORE results than the limit asked of the
     tool, or the control returned nothing in either arm (nothing measured);
     4 input refused (clone dirty, sha unknown, export failed).
"""
import json, os, subprocess, sys, tempfile

# One constant for the number asked of the tool AND the number the reader accepts back, so the
# two cannot drift apart. WASL read the first version (KOP #959, 2026-12-28) and found that the
# probe asked for 3 and never refused a fourth; that is the tell this seat's own card
# scraping-ids-from-a-tools-text-counts-references-not-results-20261228 names, and it was absent
# from the probe that card came out of.
LIMIT = 3

QUERIES = [
    ("A0-control", "mutation", "any corpus must answer this; if it does not, nothing below is measured"),
    ("L1-a", "merge before the review bot posted", "lesson 1, plain English"),
    ("L1-b", "wait for the automated review before merging", "lesson 1, the rule as an instruction"),
    ("L1-ar", "ادمج بعد ما المراجعة الآلية تخلص", "lesson 1, Arabic"),
    ("L2-a", "original event missing the executor key", "lesson 2, plain English"),
    ("L2-b", "executor provenance key in the record", "lesson 2, other words"),
    ("L3", "lesson in the diary not found by the next run", "the card's own subject"),
]


def refuse(msg):
    print("INPUT_REFUSED: %s ; NOT MEASURED" % msg)
    sys.exit(4)


def git(clone, *args):
    p = subprocess.run(["git", "-C", clone] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def export(clone, sha, dest):
    rc, _, err = git(clone, "cat-file", "-e", sha + "^{commit}")
    if rc:
        refuse("sha %s is not a commit in this clone (%s)" % (sha[:12], err.splitlines()[-1][:60] if err else "no detail"))
    os.makedirs(dest, exist_ok=True)
    tar = subprocess.run(["git", "-C", clone, "archive", sha], capture_output=True)
    if tar.returncode:
        refuse("git archive failed for %s" % sha[:12])
    untar = subprocess.run(["tar", "-x", "-C", dest], input=tar.stdout, capture_output=True)
    if untar.returncode:
        refuse("tar extract failed for %s" % sha[:12])
    return dest


def hits(root, query, limit=LIMIT):
    tool = os.path.join(root, "tools", "search.py")
    if not os.path.exists(tool):
        refuse("no tools/search.py in the export")
    p = subprocess.run([sys.executable, "-I", tool, "--root", root, "--limit", str(limit), query],
                       capture_output=True, text=True)
    found, buf = [], ""
    for line in p.stdout.splitlines():
        buf += line
        try:
            o = json.loads(buf)
        except Exception:
            continue
        buf = ""
        for e in (o if isinstance(o, list) else [o]):
            if isinstance(e, dict) and "id" in e:
                found.append((e.get("score"), e["id"]))
    tail = p.stderr.strip().splitlines()[-1][:100] if p.stderr.strip() else ""
    return p.returncode, found, tail


def corpus_hits(cards_dir, term):
    """Every card id whose raw text holds `term`, case-insensitive. Whole corpus, not a ranked list."""
    low, out = term.lower(), []
    for name in sorted(os.listdir(cards_dir)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(cards_dir, name), encoding="utf-8") as fh:
            if low in fh.read().lower():
                out.append(name[:-5])
    return out


def main():
    if len(sys.argv) != 4:
        refuse("usage: <library-clone> <pin-sha> <now-sha>")
    clone, pin, now = sys.argv[1], sys.argv[2], sys.argv[3]
    if not os.path.isdir(os.path.join(clone, ".git")):
        refuse("first argument is not a git clone")
    rc, dirty, _ = git(clone, "status", "--porcelain")
    if dirty:
        refuse("clone has %d changed path(s); export would still be clean but the input is not trustworthy" % len(dirty.splitlines()))
    print("clone HEAD %s" % git(clone, "rev-parse", "HEAD")[1])
    control_ok, failed, over = {}, [], []
    with tempfile.TemporaryDirectory() as tmp:
        for label, sha in (("A_PIN", pin), ("B_NOW", now)):
            root = export(clone, sha, os.path.join(tmp, label))
            ncards = len([f for f in os.listdir(os.path.join(root, "cards")) if f.endswith(".json")])
            full = git(clone, "rev-parse", sha)[1]
            print("== %s commit=%s cards=%d (git archive export, no working tree)" % (label, full, ncards))
            for qid, q, why in QUERIES:
                code, found, err = hits(root, q)
                if code != 0:
                    # A query that FAILED is not a query that returned nothing
                    # (automated review on this request). Collected, then refused below.
                    failed.append("%s/%s rc=%d" % (label, qid, code))
                if len(found) > LIMIT:
                    # More results than the limit asked of the tool means the reader is not
                    # reading the tool: either --limit was ignored or the parse is counting
                    # something that is not a result. Either way the row is not a measurement.
                    over.append("%s/%s n=%d limit=%d" % (label, qid, len(found), LIMIT))
                print("   %-11s rc=%d n=%d  %s%s" % (qid, code, len(found),
                      "  ".join("%s:%s" % (s, i) for s, i in found), (" stderr=" + err) if err else ""))
                print("               (%s)" % why)
                if qid == "A0-control":
                    control_ok[label] = bool(found)
            # Whole-corpus presence, so an absence claim is not read off a top-3 list
            # (Codex P2 on this request): count every card whose text holds the term.
            # Phrases, not the bare token: every card's `author` field carries
            # "EXECUTOR=...", so a token test would return the provenance line of the
            # whole corpus and say nothing about the lesson. The bare token is printed
            # last so a reader can see that for themselves.
            for term in ("executor key", "executor provenance", "missing the executor", "executor"):
                ids = corpus_hits(os.path.join(root, "cards"), term)
                print("   corpus     term=%r cards=%d of %d  %s" % (term, len(ids), ncards, sorted(ids)[:6]))
            print()
    if failed:
        print("SEARCH_FAILED: %s ; NOT MEASURED  (a failed query is not an empty result)" % ", ".join(failed))
        sys.exit(3)
    if over:
        print("LIMIT_EXCEEDED: %s ; NOT MEASURED  (a count above the limit this probe asked for means "
              "the tool was not read; WASL on KOP #959, 2026-12-28)" % ", ".join(over))
        sys.exit(3)
    missing = sorted(k for k, v in control_ok.items() if not v)
    if missing or len(control_ok) != 2:
        print("CONTROL_EMPTY: control query returned nothing in %s ; NOT MEASURED" % (missing or "an arm that never ran"))
        sys.exit(3)
    print("RESULT=RAN  (what the rows mean is argued in the .md beside this file, not here)")


if __name__ == "__main__":
    main()
