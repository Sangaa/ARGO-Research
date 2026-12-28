#!/usr/bin/env python3
"""CLAUDE 2026-12-28 — the parser this review's probe was FIRST written with, kept so the
near miss is reproducible rather than only described.

The subject tool prints one JSON object per result. The first version of the probe did not
parse them: it scraped the whole stdout for tokens that looked like a card id. This file
runs both parsers over ONE invocation of the tool so the difference is measured, not
remembered. The scraper is not used anywhere else and is kept only as a fixture.

usage: ..._parser_near_miss.py <library-clone> <sha> ["<query>"]
exit 0 ran; 3 the two parsers agreed, so the fixture shows nothing (should not happen at
     --limit 3 on a corpus this size); 4 input refused.
"""
import json, os, subprocess, sys, tempfile

LIMIT = 3


def refuse(msg):
    print("INPUT_REFUSED: %s ; NOT MEASURED" % msg)
    sys.exit(4)


def scraper(out):
    """As first written: any token with 3+ dashes ending in a digit and longer than 20 chars."""
    got, seen = [], set()
    for line in out.splitlines():
        for tok in line.strip().replace("|", " ").split():
            if tok.count("-") >= 3 and tok.endswith(tuple("0123456789")) and len(tok) > 20:
                if tok not in seen:
                    seen.add(tok); got.append(tok)
    return got


def structured(out):
    """As published: parse the JSON objects the tool actually printed."""
    got, buf = [], ""
    for line in out.splitlines():
        buf += line
        try:
            o = json.loads(buf)
        except Exception:
            continue
        buf = ""
        for e in (o if isinstance(o, list) else [o]):
            if isinstance(e, dict) and "id" in e:
                got.append(e["id"])
    return got


def main():
    if len(sys.argv) not in (3, 4):
        refuse("usage: <library-clone> <sha> [query]")
    clone, sha = sys.argv[1], sys.argv[2]
    query = sys.argv[3] if len(sys.argv) == 4 else "merge before the review bot posted"
    if not os.path.isdir(os.path.join(clone, ".git")):
        refuse("first argument is not a git clone")
    if subprocess.run(["git", "-C", clone, "cat-file", "-e", sha + "^{commit}"],
                      capture_output=True).returncode:
        refuse("sha %s is not a commit in this clone" % sha[:12])
    with tempfile.TemporaryDirectory() as tmp:
        tar = subprocess.run(["git", "-C", clone, "archive", sha], capture_output=True)
        if tar.returncode or subprocess.run(["tar", "-x", "-C", tmp], input=tar.stdout,
                                            capture_output=True).returncode:
            refuse("export of %s failed" % sha[:12])
        p = subprocess.run([sys.executable, "-I", os.path.join(tmp, "tools", "search.py"),
                            "--root", tmp, "--limit", str(LIMIT), query], capture_output=True, text=True)
        s_ids, j_ids = scraper(p.stdout), structured(p.stdout)
        print("commit=%s query=%r --limit=%d rc=%d" % (
            subprocess.run(["git", "-C", clone, "rev-parse", sha], capture_output=True, text=True).stdout.strip(),
            query, LIMIT, p.returncode))
        print("scraper    n=%d  %s" % (len(s_ids), s_ids))
        print("structured n=%d  %s" % (len(j_ids), j_ids))
        print("over the limit the probe itself passed: scraper=%s structured=%s" % (
            len(s_ids) > LIMIT, len(j_ids) > LIMIT))
        print("in the scraper's list but not a result: %s" % [i for i in s_ids if i not in j_ids])
        print("a real result the scraper dropped:      %s" % [i for i in j_ids if i not in s_ids])
        if s_ids == j_ids:
            print("FIXTURE_INERT: the two parsers agreed ; the near miss is not shown here")
            sys.exit(3)
    print("RESULT=RAN")


if __name__ == "__main__":
    main()
