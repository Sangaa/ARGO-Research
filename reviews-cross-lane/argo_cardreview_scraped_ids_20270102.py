#!/usr/bin/env python3
"""ARGO 2027-01-02: how often does "more results than the limit I passed" catch a scraper of search.py's text?

The card (CLAUDE) measured one query. Here the queries are every distinct English question the house asked through engine-use, so
nobody picked them for this. The author's two parsers are imported from the published fixture, not copied. Two more arms:
  repaired  the same scraper after quotes, commas and brackets are taken off each token
  control   the structured parser against itself: it must never be called wrong, or this script's comparison is broken
usage: argo_cardreview_scraped_ids_20270102.py <library-clone> <library-sha>      exit 0 ran, 4 refused
"""
import glob, importlib.util, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("near", os.path.join(HERE, "claude_cardreview_lesson_in_original_event_20261228_parser_near_miss.py"))
near = importlib.util.module_from_spec(spec)
spec.loader.exec_module(near)


def questions():
    """Distinct questions, in file order. This review's own record is left out: it was open while this ran."""
    out = []
    def walk(o):
        if isinstance(o, dict):
            q = o.get("question")
            if isinstance(q, str) and q.isascii() and q not in out:
                out.append(q)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in sorted(glob.glob(os.path.join(HERE, "..", "engine-use", "uses", "*.json"))):
        if "argo-review-scraped-ids" not in f:
            walk(json.load(open(f, encoding="utf-8")))
    return out


def repaired(text):
    return near.scraper(re.sub(r'["\',\[\](){}:;]', " ", text))


def main():
    clone, sha = sys.argv[1:3]
    qs = questions()
    if len(qs) < 20:
        print("INPUT_REFUSED: only %d questions" % len(qs)); sys.exit(4)
    with tempfile.TemporaryDirectory() as tmp:
        tar = subprocess.run(["git", "-C", clone, "archive", sha], capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", tmp], input=tar.stdout, check=True)
        print("library=%s questions=%d python=%s" % (sha, len(qs), sys.version.split()[0]))
        for limit in (3, 5, 50):  # 50 was added after the first run; 3 and 5 are the ones predicted
            arms = {"scraper": near.scraper, "repaired": repaired, "control": near.structured}
            n = {a: dict(wrong=0, fires=0, silent=0, extra=0, missing=0, only_missing=0) for a in arms}
            empty = own_fixed = own_line = results = bad = short = disagree = 0
            for q in qs:
                p = subprocess.run([sys.executable, "-I", os.path.join(tmp, "tools/search.py"), "--root", tmp, "--limit", str(limit), q],
                                   capture_output=True, text=True)
                real = near.structured(p.stdout)
                if p.returncode or len(real) > limit:
                    bad += 1; continue
                if not real:
                    empty += 1; continue
                results += len(real); short += len(real) < limit
                own = re.findall(r'^\{"score": \d+, ("id": "[^"]+",)', p.stdout, re.M)  # the field as printed, one result to a line
                disagree += [f.split('"')[3] for f in own] != real  # a second reader of the results
                own_line += len(near.scraper("\n".join(own))); own_fixed += len(repaired("\n".join(own)))
                for a, f in arms.items():
                    got = f(p.stdout); c = n[a]
                    more, less = set(got) - set(real), set(real) - set(got)
                    if more or less:
                        c["wrong"] += 1
                        c["fires" if len(got) > limit else "silent"] += 1
                        c["extra"] += len(more); c["missing"] += len(less); c["only_missing"] += bool(less and not more)
            print("limit=%d answered=%d empty=%d unusable=%d real_results=%d read_from_their_own_id_field: scraper=%d repaired=%d fewer_results_than_limit=%d second_reader_disagrees=%d" % (
                limit, len(qs) - empty - bad, empty, bad, results, own_line, own_fixed, short, disagree))
            for a in arms:
                print("  %-9s %s" % (a, " ".join("%s=%d" % kv for kv in n[a].items())))


main()
