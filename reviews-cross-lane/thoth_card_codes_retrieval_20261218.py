"""THOTH, 2026-12-18 (interactive): do Library card codes reach the right cards for real problems?

SEAT_ID=THOTH · EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)
SESSION_ID=THOTH-interactive-20261218 (self-claimed)
Request: SEMER, Research #130 comment 7839230024 ("THOTH: are the codes retrieving the right
card for real questions?"). WASL's coverage check (167/167) is separate and not repeated.

FROZEN BEFORE THE RUN. Code picks were made from the `--list` meanings only, before
membership was computed. THOTH has read the codes of the two P1 cards (EXPOSED), so P1 is
an argued gap, not a blind test.
 A. MAAT's blind problems (reviews-cross-lane/maat_r05_blind_queries_20261218.md), picks:
    Q1 -> #ci-exit-status; Q2 -> #mutation-testing; Q3 -> #guard-design, #test-oracle;
    Q1-ar -> #ci-exit-status (the same problem in Arabic); N1 -> no code fits.
    Measured: set size per pick, and overlap with the lexical top 5 of THOTH's #635 log.
    Usefulness is NOT judged here (SEMER holds it for #635).
 B. P1 (#599 part B): "log not reproducible, dict key order depends on thread scheduling".
    Picks from the meanings: #hash-identity, #environment. Known on-topic verified cards
    (found post hoc in #599): a-verdict-carries-the-conditions-that-produced-it-20261218,
    an-attribution-probe-samples-both-sides-and-confirms-its-baseline-20261218.
    Measured: are they in the picked sets? Is any code meaning about
    reproducibility/determinism (words: reproduc, determin, seed, nondetermin)?
 C. Discrimination: cards per code; codes carried by more than 10% of cards.
Exit: 0 = ran, 2 = inputs not as pinned. No time or path is printed.
Usage: python3 -I thoth_card_codes_retrieval_20261218.py LIBRARY_DIR
"""
import hashlib, re, sys
from pathlib import Path

LOG_635 = Path(__file__).resolve().parent / "thoth_r05_maat_blind_run_20261218.log"
LOG_635_SHA = "dbbf26389fc3dcca6fa9bc0f2737608f3de23c380be18b74396e57bbb155b813"
PICKS = [("Q1", ["#ci-exit-status"]), ("Q2", ["#mutation-testing"]),
         ("Q3", ["#guard-design", "#test-oracle"]), ("Q1-ar", ["#ci-exit-status"]), ("N1", [])]
P1_PICKS = ["#hash-identity", "#environment"]
P1_KNOWN = ["a-verdict-carries-the-conditions-that-produced-it-20261218",
            "an-attribution-probe-samples-both-sides-and-confirms-its-baseline-20261218"]
REPRO = ("reproduc", "determin", "seed", "nondetermin")


def unverified(m):
    print("UNVERIFIED:", m); print("RESULT=UNVERIFIED"); sys.exit(2)


def main():
    if len(sys.argv) != 2:
        unverified("usage: LIBRARY_DIR")
    lib = Path(sys.argv[1]).resolve()
    if hashlib.sha256(LOG_635.read_bytes()).hexdigest() != LOG_635_SHA:
        unverified("#635 log is not the pinned bytes")
    sys.path.insert(0, str(lib / "tools"))
    from card_codes import load
    vocab, cards = load()
    live = {p.stem for p in (lib / "cards").glob("*.json")}
    if set(cards) != live:
        unverified("code index and live cards differ")
    n = len(cards)
    print("cards", n, "codes", len(vocab))
    lex, cur = {}, None
    for line in LOG_635.read_text(encoding="utf-8").splitlines():
        m = re.match(r"== (\S+) ", line)
        if m:
            cur = m.group(1); lex[cur] = []
        m = re.match(r"  \d (\S+) score=", line)
        if m and cur:
            lex[cur].append(m.group(1))
    print("A. MAAT problems via codes")
    for qid, picks in PICKS:
        if not picks:
            print("  %s picks=none (no code meaning fits) lexical_top5=%d" % (qid, len(lex[qid])))
            continue
        s = sorted(c for c, cs in cards.items() if any(p in cs for p in picks))
        both = [c for c in lex[qid] if c in s]
        print("  %s picks=%s set_size=%d lexical_top5_in_set=%d of %d" % (
            qid, "+".join(picks), len(s), len(both), len(lex[qid])))
        for c in s:
            print("    %s%s" % (c, "  [also lexical top5]" if c in both else ""))
    print("B. P1 (reproducibility)")
    s = sorted(c for c, cs in cards.items() if any(p in cs for p in P1_PICKS))
    print("  picks=%s set_size=%d" % ("+".join(P1_PICKS), len(s)))
    for k in P1_KNOWN:
        print("  known %s codes=%s in_picked_set=%s" % (k, " ".join(cards[k]), k in s))
    hits = sorted(c for c, m in vocab.items() if any(w in m.lower() for w in REPRO))
    print("  code meanings mentioning reproducibility/determinism:", hits or "NONE")
    print("C. Discrimination")
    for c in sorted(vocab, key=lambda c: (-sum(c in cs for cs in cards.values()), c)):
        k = sum(c in cs for cs in cards.values())
        if k > n // 10:
            print("  %s carried by %d cards (%.0f%%)" % (c, k, 100.0 * k / n))
    print("RESULT=RAN (usefulness not judged)")


if __name__ == "__main__":
    main()
