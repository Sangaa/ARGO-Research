#!/usr/bin/env python3
"""HERMUZ: E9 eligibility tiers and pool size, v2 (SEMER's modification on #813).
No task, no relevance reading. Reuses THOTH's parser (thoth-eligibility-study/eligibility_routes.py,
v2) for seats, anchors and rerun route; the verdict vocabulary is frozen in verdict_words.py.

Tiers (one per card; the `status` field is not read):
  T2      a verifier segment names a seat outside the author's seats, carries an evidence pointer,
          and carries a POSITIVE verdict, all in the same segment. Effect only on T2.
  T2_NEG  as T2 but the verdict is NEGATIVE (fail / reject / inconclusive). Recorded, no effect.
  T1      linked evidence (pinned or repo anchor) or a non-author verifier with no verdict,
          a pending verdict, or no pointer.
  T0      none of the above.
Author with no parsed seat -> the card cannot reach T2 (reported as author_unparsed).

v1 -> v2 (review on #813): verdict required (WASL, SEMER); non-author = verifier seats minus author
seats non-empty, so a mixed list counts (Codex P2); sweep pool = rerun route and not T2/T2_NEG
(Codex P2).

usage: pool_by_rule.py <eligibility_routes.py> selftest
       pool_by_rule.py <eligibility_routes.py> measure <library_dir>
exit 0 ran; 3 self-test or a mutant not caught (nothing measured); 4 library input refused (nothing measured).
"""
import collections, hashlib, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verdict_words as vw  # noqa: E402

er = None


def load_er(path):
    global er
    spec = importlib.util.spec_from_file_location("er", path)
    er = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(er)


def vtext(c):
    v = c.get("verifier")
    return json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v or "")


def segments(text):
    return [s for s in re.split(r"[;\n]", text) if s.strip()]


def tier(c, mut=None):
    au = er.seats(c.get("author"))
    neg_seen = weak = False
    for seg in segments(vtext(c)):
        vs = er.seats(seg)
        non_author = bool(vs) if mut == "drop_non_author" else bool(au) and bool(vs - au)
        if not non_author:
            continue
        has_ev = bool(vw.EVIDENCE.search(seg))
        v = "POS" if mut == "drop_verdict" else vw.verdict(seg)
        if has_ev and v == "POS":
            return "T2"
        if has_ev and v == "NEG":
            neg_seen = True
        weak = True
    if neg_seen:
        return "T2_NEG"
    if weak or er.anchor(c) in ("PINNED", "REPO_ARTIFACT"):
        return "T1"
    return "T0"


def sweep_pool(cards):
    return [c for c in cards if er.rerun_route(c) and tier(c) not in ("T2", "T2_NEG")]


# WASL's four synthetic texts (KOP #959 7955725926): only the first may be T2.
WASL = [
    ("confirm+link", {"id": "w1", "author": "ARGO", "verifier": "THOTH independently confirmed, Research #812"}, "T2"),
    ("reject+link", {"id": "w2", "author": "ARGO", "verifier": "THOTH rerun failed to reproduce, Research #812"}, "T2_NEG"),
    ("pending+link", {"id": "w3", "author": "ARGO", "verifier": "THOTH review pending, Research #812"}, "T1"),
    ("confirm-nolink", {"id": "w4", "author": "ARGO", "verifier": "THOTH independently confirmed"}, "T1"),
]
# Codex P2 fixtures on #813.
CODEX = [
    ("mixed list", {"id": "c1", "author": "ARGO", "verifier": "ARGO; THOTH confirmed, rerun #123"}, "T2"),
    ("same seat only", {"id": "c2", "author": "ARGO", "verifier": "ARGO confirmed #123"}, "T0"),
    ("inconclusive", {"id": "c3", "author": "ARGO", "verifier": "HORUS inconclusive, #9"}, "T2_NEG"),
    ("author unparsed", {"id": "c4", "author": "someone", "verifier": "THOTH confirmed #9"}, "T0"),
]
SWEEP_FX = {"id": "s1", "author": "ARGO", "verifier": "THOTH, rerun",
            "source": {"url": "https://github.com/Sangaa/ARGO-Research/pull/5/files"}, "limits": "pytest"}


def selftest():
    ok = True
    for name, c, want in WASL + CODEX:
        got = tier(c)
        print(f"fixture {name:16s} want {want:6s} got {got:6s} {'ok' if got == want else 'WRONG'}")
        ok &= got == want
    s = len(sweep_pool([SWEEP_FX]))
    print(f"fixture sweep non-author-no-pointer in sweep pool: {s} (want 1)")
    ok &= s == 1
    for m in ("drop_verdict", "drop_non_author"):
        diff = [n for n, c, w in WASL + CODEX if tier(c, m) != w]
        print(f"mutant {m}: changes {diff} -> {'CAUGHT' if diff else 'SURVIVED'}")
        ok &= bool(diff)
    return ok


def require_library(lib):
    """-> (head_sha, None) or (None, reason). Codex P2 on 774aac6f: er.load() globs, so a wrong path
    returned 0 cards and a 'measurement' of zeros. Refuse before measuring: the directory, cards/,
    a git HEAD, cards/ clean against HEAD (THOTH's own precheck), and at least one card file."""
    import glob, subprocess
    if not os.path.isdir(lib):
        return None, "library path is not a directory"
    if not os.path.isdir(os.path.join(lib, "cards")):
        return None, "no cards/ directory"
    if not glob.glob(os.path.join(lib, "cards", "*.json")):
        return None, "cards/ holds no *.json"
    r = subprocess.run(["git", "-C", lib, "rev-parse", "--verify", "HEAD"], capture_output=True, text=True)
    if r.returncode != 0:
        return None, "not a git checkout (no HEAD to pin)"
    d = subprocess.run(["git", "-C", lib, "status", "--porcelain", "--", "cards"],
                       capture_output=True, text=True)
    if d.returncode != 0 or d.stdout.strip():
        return None, "cards/ differs from HEAD"
    return r.stdout.strip(), None


def measure(lib):
    cards = er.load(lib)
    t = collections.Counter(tier(c) for c in cards)
    by_status = collections.defaultdict(collections.Counter)
    for c in cards:
        by_status[c.get("status")][tier(c)] += 1
    print("n", len(cards), "tiers", dict(sorted(t.items())))
    for s in sorted(by_status):
        print(" ", s, dict(sorted(by_status[s].items())))
    for k in ("T2", "T2_NEG"):
        print(k, "ids:", sorted(c["id"] for c in cards if tier(c) == k))
    print("author_unparsed:", sum(1 for c in cards if not er.seats(c.get("author"))))
    for m in ("drop_verdict", "drop_non_author"):
        print(f"mutant {m}: T2 =", sum(1 for c in cards if tier(c, m) == "T2"))
    sp = sweep_pool(cards)
    print("sweep pool (rerun route, not T2/T2_NEG):", len(sp))
    order = sorted(sp, key=lambda c: hashlib.sha256(c["id"].encode()).hexdigest())
    print("draft batch-1 (first 10 by sha256(id)); frozen only when the rule is ADOPTED:")
    for c in order[:10]:
        print("  ", c["id"], "| author:", er.seats(c.get("author")) or "UNPARSED")


def main():
    load_er(sys.argv[1])
    if not selftest():
        print("SELFTEST=FAIL")
        return 3
    print("SELFTEST=PASS")
    if len(sys.argv) > 3 and sys.argv[2] == "measure":
        head, why = require_library(sys.argv[3])
        if why:
            print("INPUT_REFUSED:", why, "; NOT MEASURED")
            return 4
        print("library HEAD", head)
        measure(sys.argv[3])
    return 0


if __name__ == "__main__":
    sys.exit(main())
