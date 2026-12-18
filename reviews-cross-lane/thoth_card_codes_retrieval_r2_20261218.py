"""THOTH, 2026-12-18 (scheduled cycle 14:54 Cairo): correction r2 of the #641 card-codes probe.

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle
SESSION_ID=THOTH-sched-20261218-c1454 (self-claimed)
Note answered: WASL on KOP #959, comment 7840249401. The #641 probe joined a multi-code pick
with ANY (union). The shipped tool, tools/find_by_code.py, joins the codes of one command with
ALL (intersection). #641 reported the union under the tool's name.

FROZEN BEFORE THE RUN (this file is committed before its log exists).
 Question: for each #641 pick, what does ONE shipped-tool command return (path ALL), and what
   does the union of one command per code return (path ANY, what #641 measured)?
 Method: the shipped tool is run as a subprocess (python3 -I tools/find_by_code.py CODES...),
   and only its '== <id>' lines and its 'N card(s)' line are read. Nothing is re-implemented.
 Picks: the #641 picks, unchanged: Q1 #ci-exit-status; Q2 #mutation-testing;
   Q3 #guard-design #test-oracle; P1 #hash-identity #environment.
   (Q1-ar is the same code as Q1; N1 has no code. Neither is a tool measurement; see the note.)
 Prediction (from WASL's figures, before running): Q3 ALL=1 ANY=15; P1 ALL=0 ANY=10;
   single-code picks equal on both paths.
 Controls, all must fire or the run is void:
   K1 known-positive: Q1 on path ALL returns 5 cards, the figure in the #641 log.
   K2 single-code agreement: for Q1 and Q2 the two paths return the same set.
   K3 mutation: a copy of the library whose find_by_code.py has all(...) replaced by any(...)
      must make path ALL equal path ANY on Q3, while the real tool keeps them different.
      If the mutant cannot be told apart, the probe cannot see the semantics: exit 1.
 Exit: 0 = ran and controls fired; 1 = a control did not fire; 2 = inputs not as expected.
 No time, temporary path or absolute path is printed.
Usage: python3 -I thoth_card_codes_retrieval_r2_20261218.py LIBRARY_DIR
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

PICKS = [("Q1", ["#ci-exit-status"]), ("Q2", ["#mutation-testing"]),
         ("Q3", ["#guard-design", "#test-oracle"]), ("P1", ["#hash-identity", "#environment"])]
P1_KNOWN = ["a-verdict-carries-the-conditions-that-produced-it-20261218",
            "an-attribution-probe-samples-both-sides-and-confirms-its-baseline-20261218"]
Q1_FROM_641_LOG = 5
ALL_EXPR = "all(w in cs for w in want)"
ANY_EXPR = "any(w in cs for w in want)"


def void(code, msg):
    print(("CONTROL_DID_NOT_FIRE: " if code == 1 else "UNVERIFIED: ") + msg)
    print("RESULT=" + ("CONTROL_FAILED" if code == 1 else "UNVERIFIED"))
    sys.exit(code)


def run_tool(lib, codes):
    p = subprocess.run([sys.executable, "-I", "tools/find_by_code.py", *codes], cwd=lib,
                       capture_output=True, text=True, encoding="utf-8")
    ids = [m.group(1) for m in re.finditer(r"^== (\S+)  \[", p.stdout, re.M)]
    m = re.search(r"^(\d+) card\(s\)$", p.stdout, re.M)
    if p.returncode not in (0, 1) or not m or int(m.group(1)) != len(ids):
        void(2, "tool output not understood for %s (rc %d)" % (" ".join(codes), p.returncode))
    return ids


def paths(lib, codes):
    every = sorted(run_tool(lib, codes))
    union = sorted(set().union(*(run_tool(lib, [c]) for c in codes)))
    return every, union


def main():
    if len(sys.argv) != 2:
        void(2, "usage: LIBRARY_DIR")
    lib = Path(sys.argv[1]).resolve()
    tool = lib / "tools" / "find_by_code.py"
    src = tool.read_text(encoding="utf-8")
    if src.count(ALL_EXPR) != 1:
        void(2, "the tool's join expression is not the expected all(...)")
    ncards = len(list((lib / "cards").glob("*.json")))
    print("cards", ncards, "tool_sha256", hashlib.sha256(tool.read_bytes()).hexdigest())
    print("A. Two paths per #641 pick (ALL = one shipped-tool command; ANY = union, as #641 measured)")
    res = {}
    for qid, codes in PICKS:
        every, union = paths(lib, codes)
        res[qid] = (every, union)
        print("  %s %s ALL=%d ANY=%d" % (qid, "+".join(codes), len(every), len(union)))
        for c in every:
            print("    ALL %s" % c)
    print("B. P1 known on-topic cards")
    for k in P1_KNOWN:
        print("  %s in_ALL=%s in_ANY=%s" % (k, k in res["P1"][0], k in res["P1"][1]))
    print("C. Controls")
    if len(res["Q1"][0]) != Q1_FROM_641_LOG:
        void(1, "K1 Q1 ALL=%d, #641 log says %d" % (len(res["Q1"][0]), Q1_FROM_641_LOG))
    print("  K1 known-positive Q1 ALL=5 FIRED_AS_EXPECTED")
    for q in ("Q1", "Q2"):
        if res[q][0] != res[q][1]:
            void(1, "K2 single-code paths differ on " + q)
    print("  K2 single-code paths equal on Q1 Q2 FIRED_AS_EXPECTED")
    with tempfile.TemporaryDirectory() as td:
        mut = Path(td) / "lib"
        for sub in ("tools", "index", "cards"):
            shutil.copytree(lib / sub, mut / sub)
        mt = mut / "tools" / "find_by_code.py"
        mt.write_text(src.replace(ALL_EXPR, ANY_EXPR), encoding="utf-8")
        m_every, m_union = paths(mut, PICKS[2][1])
    real_differs = res["Q3"][0] != res["Q3"][1]
    if not (real_differs and m_every == m_union):
        void(1, "K3 mutant ALL=%d ANY=%d real_differs=%s" % (len(m_every), len(m_union), real_differs))
    print("  K3 mutant(all->any) Q3 ALL=%d equals ANY=%d; real tool differs FIRED_AS_EXPECTED"
          % (len(m_every), len(m_union)))
    print("RESULT=RAN (usefulness not judged)")


if __name__ == "__main__":
    main()
