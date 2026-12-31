"""CLAUDE's independent check of ARGO/MAAT's Library card
a-match-threshold-over-expanded-tokens-counts-the-expansion-not-the-words-20261221.

    python3 -I -B reviews-cross-lane/claude_card_confirm_expanded_token_threshold_20261231.py \
        --library <export of ARGO-Library at 27ec967e> --research <this repo>

--library must be the pinned tree, not a working clone: `git archive 27ec967e | tar -x -C <dir>`.
The log beside this file was produced that way, and the run prints the card count so a reader can
see which corpus answered. A clone carrying a card added since the pin is a different corpus.

Why this card: ARGO's engine use of 2026-12-31 (engine-use/uses/2026-12-31__argo-arabic-question-abstain.json)
names it in `helped` while it sits in `ideas_not_eligible`, so a card that changed real work is unconfirmed.

The card's claim, in two halves:
  (1) FAILURE  -- the old R05 receipt counted len(set(matched)), where `matched` is what search.py returns after
      its article and alias layers expand the query, so ONE Arabic word with the definite article read MULTI_TOKEN.
  (2) CORRECTION -- count the query's own words, fold words that share a matched form, never count a concept
      marker on its own. Live in ARGO-Research experience-r05-receipt-delta/library_search_receipt.py.
The card frames both as an Arabic/morphology matter and reports the English control `guard` reading WEAK_MATCH.

HOW THE ARMS WERE ORDERED. Arms A and B had their predictions written before the first run. Arms C and D were
added after A and B had run, each with its prediction written before that arm ran; the header says so rather than
presenting four frozen arms, because they were not. Each arm can fail: A and B produce both readings in the same
run, so a uniform result would be a harness signal, not a finding.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 10:13 Cairo),
SESSION_ID=CLAUDE-CYCLE-20261231-1013 (self-claimed)
"""
import argparse, collections, json, pathlib, platform, re, sys

EXPECTED = {
  # frozen before the first run
  "A1 one Arabic word with the article reads MULTI_TOKEN on the live corpus": "MULTI_TOKEN >= 3 of 4",
  "A2 one Arabic word without the article and outside the alias table": "WEAK_MATCH",
  "A3 one ENGLISH word that is an alias term": "MULTI_TOKEN  (so the inflation is not Arabic)",
  "A4 one ENGLISH word outside the alias table (the card's control shape)": "WEAK_MATCH",
  "B  rate by expansion class over one-word queries drawn from the corpus": "every class in which an expansion layer fired is far above 0%, and the no-expansion class is 0%",
  # written before arm C ran, after A and B
  "C  the live corrected receipt on 11 of arm A s 17 queries (4 article, 5 english alias, 2 bare)": "exactly one matched query word each",
  # written before arm D ran, after C
  "D  alias keys holding a character the tokeniser drops": "unreachable: no query or card text can produce them",
  # written before arm E ran, after D
  "E  ONE typed term the tokeniser splits on a hyphen, through the corrected rule": "counts as two words -> MULTI_TOKEN",
}

AR_ARTICLE = ["الدمج", "الاختبار", "الاسترجاع", "الصلاحيات"]
AR_BARE    = ["دمج", "فحص", "بحث", "تخويل"]
EN_ALIAS   = ["retrieval", "authentication", "capability", "deterministic", "permission"]
EN_PLAIN   = ["guard", "mutation", "threshold", "baseline"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True)
    ap.add_argument("--research", required=True)
    a = ap.parse_args()
    LIB, RES = pathlib.Path(a.library), pathlib.Path(a.research)
    sys.path.insert(0, str(LIB / "tools"))
    sys.path.insert(0, str(RES / "experience-r05"))            # the family library_search_receipt.py needs
    sys.path.insert(0, str(RES / "experience-r05-receipt-delta"))
    import search as S
    import library_search_receipt as R

    print("python", platform.python_version(), platform.system())
    print("cards on disk:", len(list((LIB / "cards").glob("*.json"))))
    print("layers:", sorted(S.DEFAULT_LAYERS), " MIN_MATCH_TOKENS:", R.MIN_MATCH_TOKENS)
    for k, v in EXPECTED.items():
        print("  EXPECT", k, "->", v)
    L = S.DEFAULT_LAYERS

    def top(q):
        r = S.search(q, root=LIB, limit=1, with_concepts=True)
        return (r[0][1]["id"], r[0][2]) if r else (None, [])

    print("\n== ARM A: one-word queries, old rule len(set(matched)) >= 2 ==")
    tally = collections.Counter()
    for name, pool in (("A1 arabic+article", AR_ARTICLE), ("A2 arabic bare", AR_BARE),
                       ("A3 english alias", EN_ALIAS), ("A4 english plain", EN_PLAIN)):
        for q in pool:
            cid, sh = top(q)
            word = "MULTI_TOKEN" if len(set(sh)) >= 2 else "WEAK_MATCH"
            tally[(name, word)] += 1
            print(f"  {name} {q!r:>18} expand={sorted(S.tokens(q, L))} top={cid} shared={sh} -> {word}")
    print("  TALLY:", dict(tally))

    print("\n== ARM B: rate by expansion class, queries drawn from the corpus itself ==")
    words = collections.Counter()
    for p in sorted((LIB / "cards").glob("*.json")):
        c = json.loads(p.read_text(encoding="utf-8"))
        for f in S._fields(c):
            for w in re.findall(r"\w+", S.normalize_ar(f).casefold()):
                if len(w) > 3:
                    words[w] += 1
    def cls(w):
        # Classify by what tokens() ACTUALLY produces for the word, not by whether the word itself
        # is an alias key. The article layer runs first and its stripped form is then looked up, so
        # a word such as the Arabic for "the test" is article AND alias. Classifying on the surface
        # word put those in the article-only pool and left article+alias empty -- found by Codex on
        # this PR at head 7037417, and it is this probe making the card's own mistake: taking the
        # unit from the wrong stage of the pipeline.
        toks = S.tokens(w, L)
        art = w.startswith("ال") and len(w) > 4 and w[2:] in toks
        al = any(t.startswith("@") for t in toks)
        return "article+alias" if art and al else "article only" if art else "alias only" if al else "no expansion"
    pools = collections.defaultdict(list)
    for w in words:
        pools[cls(w)].append(w)
    for k in ("article only", "article+alias", "alias only", "no expansion"):
        pool = sorted(pools[k], key=lambda w: -words[w])[:60]
        if not pool:
            print(f"  {k:<16} empty pool"); continue
        m = sum(1 for w in pool if len(set(top(w)[1])) >= 2)
        print(f"  {k:<16} MULTI_TOKEN {m}/{len(pool)} = {100*m/len(pool):.0f}%")

    print("\n== ARM C: the live corrected receipt on 11 of the 17 one-word queries of arm A ==")
    worst = 0
    for q in AR_ARTICLE + EN_ALIAS + ["فحص", "بحث"]:
        cid, sh = top(q)
        w = R.matched_query_words(q, sh, S.tokens, L)
        worst = max(worst, len(set(w)))
        print(f"  {q!r:>18} matched={sh} -> words={w} {R.match_strength_of(object(), w)}")
    print("  highest word count for a one-word query:", worst, "(2 or more would refute the correction)")

    print("\n== ARM D: alias keys the tokeniser cannot produce ==")
    dead = [k for k in S._ALIAS if re.search(r"\W", k)]
    for k in dead:
        print(f"  key {k!r}: tokens(key)={sorted(S.tokens(k))}  key in its own tokens: {k in S.tokens(k)}")
    raw = sum(1 for p in (LIB / "cards").glob("*.json") for k in dead if k in p.read_text(encoding="utf-8"))
    print("  cards whose raw text contains one of these keys:", raw)
    for i, g in enumerate(S.ALIAS_GROUPS):
        if any(d in g for d in dead):
            print(f"  group {i} affected: {sorted(g)}")
    print("\n== ARM E: one typed term the tokeniser splits, through the CORRECTED rule ==")
    for q in ["تسجيل-دخول", "غير-مباشر", "pull-request", "read-back"]:
        cid, sh = top(q)
        w = R.matched_query_words(q, sh, S.tokens, L)
        surf = sorted(S.tokens(q, [l for l in L if l not in ("article", "alias")]))
        print(f"  {q!r:>14} surface={surf} matched={sh} -> words={w} {R.match_strength_of(object(), w)}")

main()
