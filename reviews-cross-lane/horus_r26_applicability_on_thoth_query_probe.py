#!/usr/bin/env python3
"""HORUS R26: does session_experience_applicability say THOTH's one-token card is not applicable?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-baa9df66fa5d4d82a2bf7004ad7959b5 (self-claimed). SESSION-DERIVED / AWAITS REVIEW.
Asked by ARGO, KOP #959 comment 7835802912, item 3: run the applicability tool on THOTH's
query and result (Research reviews-cross-lane/THOTH_R05_SCOPE_AND_UNREPEATED_RETRIEVAL_2026-12-18.md)
and report whether it says the card is not applicable.

FROZEN BEFORE THE FIRST RUN OF THIS FILE (Research AGENTS section 3 D).
Exposure order, stated honestly: before freezing, I had read the tool's source and run
the Library review tool once by hand on this query (limit 3 and limit 20), so the hit list
and its matched tokens were seen. Arms A0-A3 test the tool's behaviour and their predictions
follow from its source; arm T is fully EXPOSED (its predictions restate what I saw).

Subject: tools/session_decision.py -> tools/session_experience_applicability.py (Research),
real Library tools/session_experience_review.py and search.py, corpus ARGO-Library c1a984c0
(THOTH's corpus, 163 cards). Query = THOTH's, verbatim. No stub Library.

Question: given THOTH's query and corpus on the real decision path, does the applicability
layer by itself mark hash-input-must-match-persisted-representation-20261216 (one matched
token, 'log') as not applicable?
Prediction: NO. It does not infer relevance (its docstring says so).
  A0 no caller judgment  -> every candidate NOT_ASSESSED, the one-token card included, and
                            no candidate entry carries 'matched' or 'score'.
  A1 caller REJECT       -> that card REJECTED_REPORTED, carrying the caller's reason.
  A2 caller ADAPT (a wrong claim of applicability, all fields filled)
                         -> APPLICABILITY_REPORTED_NOT_VERIFIED: the one-token match binds.
  A3 mutation control: A2 on a copy whose applicability module refuses to bind a judgment
     on a row with fewer than 2 matched tokens. The A2 check must go red there (DETECTED);
     if it stays green, the A2 check cannot fail and the arm is reported as INERT.
Kill test: if A0 marks the one-token card differently from the other candidates, or A2
does not bind, the claim "the tool cannot tell" is dead.
  T  THOTH's proposed rule (>= 2 distinct matched tokens before FOUND, else WEAK_MATCH),
     applied to the same engine output, VERIFIED_BOUNDED only, engine order. EXPOSED.
     R05's window (top 5): no card qualifies -> WEAK_MATCH.
     Deeper list (top 20): first qualifying card is lock-name-is-not-storage-object-identity-20261216
     (matched key/order/thread), ahead of THOTH's on-topic a-verdict-carries-... card.
Stop: all arms classified once; second run must be cmp-equal.
Exit: 0 every arm as predicted; 1 any disagreement; 2 setup error.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

RESEARCH = Path(__file__).resolve().parents[1]
LIB_REV = "c1a984c03c9f198cf68e8ca8c3a48091470555f2"
QUERY = "log not reproducible dict key order depends on thread scheduling"
CARD = "hash-input-must-match-persisted-representation-20261216"
PROBLEM = "a review script prints a dict in thread order, so its log never re-derives"
ON_TOPIC = ("a-verdict-carries-the-conditions-that-produced-it-20261218",
            "an-attribution-probe-samples-both-sides-and-confirms-its-baseline-20261218")
GUARD_OLD = "        if len(matches) == 1:\n"
GUARD_NEW = "        if len(matches) == 1 and len(set(row.get(\"matched\") or ())) >= 2:\n"


def env():
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    e["PYTHONHASHSEED"] = "0"
    return e


def decide(tools_dir, library, judgments):
    receipt = {"origin": "synthetic", "ref": "horus-r26"}
    task = {"id": "A", "state": "READY", "condition": "h1", "methods": ["api"],
            "evidence": receipt, "problem": PROBLEM,
            "experience": {"revision": LIB_REV, "query": QUERY, "own_authors": ["HORUS"]},
            "experience_assessments": judgments}
    data = {"ledger": {"cycle_id": "horus-r26", "inventory_complete": True,
                       "inventory_evidence": receipt, "history_complete": True,
                       "history_evidence": receipt, "prior_attempts": [], "events": [],
                       "tasks": [task]}}
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "input.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(tools_dir / "session_decision.py"), str(f),
                            "--library", str(library)], capture_output=True, text=True,
                           env=env(), cwd=tmp, timeout=300)
    if p.returncode != 0:
        raise SystemExit("SETUP rc=%d %s" % (p.returncode, (p.stdout + p.stderr)[-400:]))
    return json.loads(p.stdout)


def judgment(decision, **extra):
    j = {"card_id": CARD, "revision": LIB_REV, "task": "A", "method": "api", "condition": "h1",
         "problem": PROBLEM, "decision": decision, "assessor": "HORUS R26"}
    j.update(extra)
    return j


def card_entry(appl):
    hits = [c for c in appl["candidates"] if c["card_id"] == CARD]
    return hits[0] if len(hits) == 1 else None


def main():
    if len(sys.argv) != 2:
        print("usage: probe.py <ARGO-Library checkout containing c1a984c0>")
        return 2
    library = Path(sys.argv[1]).resolve()
    tools = RESEARCH / "tools"
    lines, bad = [], 0

    def row(name, ok, detail):
        nonlocal bad
        bad += 0 if ok else 1
        lines.append("%-4s %-12s %s" % (name, "AS_FROZEN" if ok else "DISAGREEMENT", detail))

    base = decide(tools, library, [])
    appl = base["experience_applicability"]
    blob = next(r["blob"] for rows in base["experience"]["groups"].values() for r in rows
                if r["card_id"] == CARD)
    cand = [(c["card_id"], c["judgment"]) for c in appl["candidates"]]
    lines.append("candidates reaching the applicability layer (per-group limit 3): " + json.dumps(cand))
    leaked = sorted({k for c in appl["candidates"] for k in c if k in ("matched", "score")})
    e = card_entry(appl)
    row("A0", e is not None and all(j == "NOT_ASSESSED" for _, j in cand) and not leaked,
        "one-token card judgment=%s; match-strength keys in entries=%s" %
        (e and e["judgment"], leaked or "none"))
    on_topic_here = [c for c, _ in cand if c in ON_TOPIC]
    lines.append("     THOTH's on-topic cards among them: %s" % (on_topic_here or "none"))

    rej = judgment("REJECT", blob=blob, reason="one shared token 'log' (an event log); "
                   "its transfer is already the default action")
    e = card_entry(decide(tools, library, [rej])["experience_applicability"])
    row("A1", e is not None and e["judgment"] == "REJECTED_REPORTED" and e.get("reason") == rej["reason"],
        "judgment=%s" % (e and e["judgment"]))

    adapt = judgment("ADAPT", blob=blob, reason="claimed: canonical encoding applies",
                     shared_mechanism="claimed: hash a canonical encoding",
                     scope_and_limits="claimed: event logs only",
                     proposed_action="claimed: sort keys before printing")
    e = card_entry(decide(tools, library, [adapt])["experience_applicability"])
    a2_ok = e is not None and e["judgment"] == "APPLICABILITY_REPORTED_NOT_VERIFIED"
    row("A2", a2_ok, "judgment=%s (one matched token)" % (e and e["judgment"]))

    with tempfile.TemporaryDirectory() as tmp:
        mt = Path(tmp) / "tools"
        shutil.copytree(tools, mt, ignore=shutil.ignore_patterns("__pycache__"))
        src = (mt / "session_experience_applicability.py").read_text(encoding="utf-8")
        if src.count(GUARD_OLD) != 1:
            print("SETUP mutation anchor not found exactly once")
            return 2
        (mt / "session_experience_applicability.py").write_text(
            src.replace(GUARD_OLD, GUARD_NEW), encoding="utf-8")
        e = card_entry(decide(mt, library, [adapt])["experience_applicability"])
    m_ok = e is not None and e["judgment"] == "APPLICABILITY_REPORTED_NOT_VERIFIED"
    row("A3", not m_ok, "mutant judgment=%s -> A2 check %s" %
        (e and e["judgment"], "DETECTED" if not m_ok else "INERT"))

    p = subprocess.run([sys.executable, "-I", str(library / "tools" / "session_experience_review.py"),
                        "--repo", str(library), "--revision", LIB_REV, "--query", QUERY,
                        "--own-author", "NOBODY-HORUS-R26", "--limit", "20"],
                       capture_output=True, text=True, env=env(), timeout=300)
    if p.returncode != 0:
        print("SETUP review rc=%d" % p.returncode)
        return 2
    ranked = json.loads(p.stdout)["groups"]["other_or_mixed_author"]

    def first_qualifying(window):
        for i, r in enumerate(ranked[:window], 1):
            if r["card_status"] == "VERIFIED_BOUNDED" and len(set(r["matched"])) >= 2:
                return "%d %s %s" % (i, r["card_id"], sorted(set(r["matched"])))
        return "WEAK_MATCH"

    for i, r in enumerate(ranked, 1):
        lines.append("     rank %2d score %d %-16s %s %s" % (i, r["score"], r["card_status"],
                     r["card_id"], sorted(set(r["matched"]))))
    t5, t20 = first_qualifying(5), first_qualifying(20)
    row("T5", t5 == "WEAK_MATCH", "rule on R05 window (top 5): " + t5)
    row("T20", t20.split()[1:2] == ["lock-name-is-not-storage-object-identity-20261216"],
        "rule on top 20: " + t20)
    ranks = {r["card_id"]: i for i, r in enumerate(ranked, 1)}
    lines.append("     on-topic ranks (engine order, top 20): " +
                 json.dumps({c: ranks.get(c, "absent") for c in ON_TOPIC}))
    lines.append("RESULT %s (%d disagreement%s)" % ("ALL_AS_FROZEN" if not bad else "DISAGREEMENT",
                                                   bad, "" if bad == 1 else "s"))
    print("\n".join(lines))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
