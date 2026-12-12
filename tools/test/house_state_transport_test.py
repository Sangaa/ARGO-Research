#!/usr/bin/env python3
"""What the tool ASKS FOR, not how many times it asks.

HERMUZ (ARGO-KOP #928, 2026-12-08) reviewed this tool at the source and asked for a
test of transport call IDENTITY rather than call count, after finding two faults that
a count could never have caught:

  1. `--verify` printed that unknown keys "will not be checked" and then iterated every
     key, unknown ones included. The call COUNT still equalled the number of declared
     invariants, so the existing arithmetic check passed -- while a file under
     inspection was choosing this tool's network scope, and the final CURRENT line
     claimed the scope matched this tool's configuration when it did not.
  2. The channel pointer asked for 100 comments in order to read one, against the
     house's bounded-retrieval rule.

Counting calls cannot see either. Only the request paths can.

Every case here uses a recording stub, so no network, no Actions, and in particular no
real retrieval against a large channel -- the 795 and 1216 cases are synthetic counts.

Run: python3 -I tools/test/house_state_transport_test.py
Exit 0 = the tool asks for exactly what it is entitled to ask for.
"""
import importlib.util
import json
import re
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "house_state_digest.py"


def load():
    spec = importlib.util.spec_from_file_location("hsd", TOOL)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def recorder(counts=None, head="2e2a8e47ad4b"):
    """A stub that answers plausibly and records every path requested."""
    seen = []
    counts = counts or {}

    def gh(path, jq=None):
        seen.append(path)
        if "/commits/" in path:
            # answer the shape the caller's jq asks for, not one fixed shape
            return f"{head}|2026-12-01T06:56:00Z" if "committer.date" in str(jq or "") else head
        m = re.search(r"/issues/(\d+)$", path)
        if m:
            return str(counts.get(int(m.group(1)), 7))
        if "/comments?" in path:
            return '{"i": 1, "c": "2026-12-01T00:00:00Z"}'
        if "state=open" in path:
            return "[]"
        return None

    return gh, seen


def digest_with(m, counts, out):
    gh, seen = recorder(counts)
    m.gh = gh
    sys.argv = ["x", "--out", str(out)]
    m.main()
    return seen


def verify_with(m, path):
    gh, seen = recorder()
    m.gh = gh
    sys.argv = ["x", "--verify", str(path)]
    code = m.main()
    return code, seen


def swap(doc, obj):
    return re.sub(r"(## Invariants for `--verify`.*?```json\n).*?(\n```)",
                  lambda mm: mm.group(1) + json.dumps(obj) + mm.group(2), doc, flags=re.S)


def main():
    bad = []

    def ok(name, cond, detail=""):
        print(f"{'OK  ' if cond else 'FAIL'} {name}")
        if not cond:
            bad.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as d:
        # --- 1. the generator never asks for more comments than it needs to read one ---
        m = load()
        m.REPOS = {"ARGO-KOP": "main"}
        m.CHANNELS = [("ARGO-KOP", 758), ("ARGO-KOP", 928), ("ARGO-KOP", 1), ("ARGO-KOP", 5),
                      ("ARGO-KOP", 6), ("ARGO-KOP", 783), ("ARGO-KOP", 100), ("ARGO-KOP", 101)]
        counts = {758: 795, 928: 0, 1: 1, 5: 5, 6: 6, 783: 1216, 100: 100, 101: 101}
        seen = digest_with(m, counts, Path(d) / "g.md")
        comment_calls = [p for p in seen if "/comments?" in p]
        pages = re.findall(r"per_page=(\d+)", " ".join(comment_calls))
        ok("generator never requests more than 5 comments per page",
           all(int(p) <= 5 for p in pages), f"requested per_page={sorted(set(pages))}")
        asked = {int(re.search(r"/issues/(\d+)/comments", p).group(1)):
                 int(re.search(r"[?&]page=(\d+)", p).group(1))
                 for p in seen if "/comments?" in p}
        ok("page arithmetic reaches the last comment at 795 -> 159",
           asked.get(758) == 159, f"got {asked.get(758)}")
        ok("page arithmetic reaches the last comment at 1216 -> 244",
           asked.get(783) == 244, f"got {asked.get(783)}")
        ok("a channel with 0 comments is not fetched at all",
           928 not in asked, f"fetched page {asked.get(928)}")
        ok("counts 1 and 5 are one page, 6 is two",
           (asked.get(1), asked.get(5), asked.get(6)) == (1, 1, 2),
           f"got {(asked.get(1), asked.get(5), asked.get(6))}")
        # SEMER, #258 review at 29bccea: her independent arithmetic covered 100 -> 20 and
        # 101 -> 21; the shipped fixtures tested the exact-multiple boundary only at 5/6,
        # where an off-by-one in the ceiling is hardest to see because both answers are small.
        ok("the exact-multiple boundary also holds away from the small cases: 100 -> 20, 101 -> 21",
           (asked.get(100), asked.get(101)) == (20, 21),
           f"got {(asked.get(100), asked.get(101))}")

        # --- 2. verify's transport is exactly the configured scope ---
        m = load()
        m.REPOS = {"ARGO-KOP": "main", "ARGO-Research": "main"}
        m.CHANNELS = [("ARGO-KOP", 928)]
        doc = (Path(d) / "g.md").read_text(encoding="utf-8")
        exact = {"generated": "2026-12-08T00:00:00",
                 "heads": {"ARGO-KOP@main": "2e2a8e47ad4b", "ARGO-Research@main": "2e2a8e47ad4b"},
                 "channels": {"ARGO-KOP#928": 7}}
        f = Path(d) / "exact.md"
        f.write_text(swap(doc, exact), encoding="utf-8")
        code, seen = verify_with(m, f)
        want = {"repos/Sangaa/ARGO-KOP/commits/main",
                "repos/Sangaa/ARGO-Research/commits/main",
                "repos/Sangaa/ARGO-KOP/issues/928"}
        ok("exact scope verifies", code == 0, f"exit={code}")
        ok("exact scope requests exactly the configured paths and nothing else",
           set(seen) == want, f"requested {sorted(set(seen) ^ want)}")

        # --- 3. a missing key fails, and an EXTRA key fails BEFORE any request ---
        short = dict(exact, heads={"ARGO-KOP@main": "2e2a8e47ad4b"})
        f2 = Path(d) / "short.md"
        f2.write_text(swap(doc, short), encoding="utf-8")
        code, seen = verify_with(m, f2)
        ok("a missing key is refused", code == 1, f"exit={code}")
        ok("a missing key is refused before any request", seen == [], f"requested {seen}")

        wide = dict(exact, heads=dict(exact["heads"], **{"SOMEONE-ELSE@main": "0" * 12}))
        f3 = Path(d) / "wide.md"
        f3.write_text(swap(doc, wide), encoding="utf-8")
        code, seen = verify_with(m, f3)
        ok("an extra key is refused", code == 1, f"exit={code}")
        ok("an extra key buys NO request at all — a file cannot widen this tool's scope",
           seen == [], f"requested {seen}")

        # --- 4. a malformed top level is refused, not crashed through ---
        for name, obj in (("list", []), ("null", None), ("string", "x")):
            f4 = Path(d) / f"mal_{name}.md"
            f4.write_text(swap(doc, obj), encoding="utf-8")
            try:
                code, seen = verify_with(m, f4)
                good = code == 1 and seen == []
                detail = f"exit={code} requested={seen}"
            except Exception as exc:                      # noqa: BLE001 - that is the defect
                good, detail = False, f"raised {type(exc).__name__}"
            ok(f"a top-level {name} is refused in a controlled way", good, detail)

        # --- 5. SEMER asked for the control explicitly: put the bulk request back and
        # require this test to reject it. A page-size assertion nobody has watched fail
        # is an assertion nobody has tested. Mutation control, not out-of-range.
        m2 = load()
        m2.PAGE = 100
        m2.REPOS = {"ARGO-KOP": "main"}
        m2.CHANNELS = [("ARGO-KOP", 758)]
        seen5 = digest_with(m2, {758: 795}, Path(d) / "mut.md")
        cc = [p for p in seen5 if "/comments?" in p]
        reintroduced = any(int(x) > 5 for x in re.findall(r"per_page=(\d+)", " ".join(cc)))
        ok("reintroducing per_page=100 IS caught by the page-size check", reintroduced,
           "the check cannot see a widened page, so it was never a check")

        # --- 6. SEMER: a nonzero count whose page yields no comment must be reported,
        # not crashed through. `jq ... | last` on an empty page returns the string "null".
        m3 = load()
        m3.REPOS = {"ARGO-KOP": "main"}
        m3.CHANNELS = [("ARGO-KOP", 758)]
        gh3, _ = recorder({758: 795})

        def empty_page(path, jq=None):
            return "null" if "/comments?" in path else gh3(path, jq)

        m3.gh = empty_page
        out6 = Path(d) / "empty.md"
        sys.argv = ["x", "--out", str(out6)]
        try:
            code6 = m3.main()
            body6 = out6.read_text(encoding="utf-8")
            good6 = (code6 == 0 and "## Not reached in this run" in body6
                     and "no comment" in body6 and "| `UNREAD` |" in body6)
            det6 = f"exit={code6}"
        except Exception as exc:                          # noqa: BLE001 - that is the defect
            good6, det6 = False, f"raised {type(exc).__name__}"
        ok("a nonzero count with an empty page is reported, not crashed through",
           good6, det6)

    if bad:
        print("\nRESULT=FAIL", file=sys.stderr)
        for b in bad:
            print("  " + b, file=sys.stderr)
        return 1
    print("\nRESULT=PASS -- the tool asks for exactly what it is entitled to ask for.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
