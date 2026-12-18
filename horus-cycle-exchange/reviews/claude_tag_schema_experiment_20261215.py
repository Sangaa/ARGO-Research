#!/usr/bin/env python3
"""Does adding retrieval tags to an experience card help, and what does it cost?

    python3 -I -B tag_experiment.py PACKAGE CARD      exit 0 on a clean run

The Owner's proposal (2026-12-15): an experience card is written as conversational
documentation, so its words are not the words anyone searches with. Add tags the
way a video is tagged -- problem tags, mechanism tags, and the natural phrases a
seat would actually type, Egyptian Arabic included.

His own warning in the same message is the part this measures: tags that are too
general reproduce "thousands of results, most of them wrong". So RECALL alone
cannot settle it. This measures recall and precision together, on the real pinned
engine, over the same frozen corpus and queries as R11.

Three conditions over the identical nine-card corpus:

  BASE      the card exactly as it is on main
  TAGGED    the card plus the Owner's proposed fields, written specifically
  GENERIC   the card plus deliberately vague tags -- error, test, file, result,
            check, run -- the failure mode he predicted
  INLINE    the same specific tags, but written INTO an indexed field instead of
            into new ones. This separates the idea from its plumbing.

A tag scheme that raises the target's rank while also dragging the card into
unrelated queries has not improved retrieval; it has moved the cost.
"""
import hashlib
import importlib.util
import json
import pathlib
import sys
import tempfile
import zipfile

TARGET = 'equivalent-projection-is-not-consumed-byte-identity-20261215'
OTHER = 'scheduled-chat-session-without-work-evidence-20261201'

QUERIES = [
    ('natural_ar', 'النتيجة طلعت صح بس ممكن يكون البرنامج اشتغل على نسخة تانية', TARGET),
    ('natural_ar_2', 'البرنامج اشتغل بس مش عارف على أنهي نسخة', TARGET),
    ('natural_ar_3', 'إزاي أتأكد من الكود اللي اتنفذ', TARGET),
    ('natural_en', 'The output looks right but did we really use the original file?', TARGET),
    ('mechanism_en', 'snapshot identity semantic equivalence consumed bytes', TARGET),
    # the precision probes: the target must NOT win these
    ('other_task', 'scheduled conversation task runs without demonstrated work', OTHER),
    ('unrelated_en', 'orchid pollination hummingbirds', None),
    ('unrelated_ar', 'تلوين الزهور في الحدائق', None),
    ('adjacent_ar', 'الاختبار فشل في بيئة تانية', None),
]

PROBLEM_TAGS = ["تشغيل نسخة خاطئة", "نتيجة صحيحة من ملف مختلف", "اختلاف البصمة",
                "wrong version executed", "correct result from a different file"]
MECHANISM_TAGS = ["هوية الملف", "سلامة التنفيذ", "Artifact identity", "Hash verification"]
NATURAL_PHRASES = ["البرنامج اشتغل بس مش عارف على أنهي نسخة",
                   "النتيجة صح لكن الملف اتغير",
                   "إزاي أتأكد من الكود اللي اتنفذ"]
GENERIC_TAGS = ["خطأ", "اختبار", "ملف", "نتيجة", "فحص", "تشغيل",
                "error", "test", "file", "result", "check", "run"]

FAILS = []


def say(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + (f"   [{detail}]" if detail else ""))
    if not ok:
        FAILS.append(label)


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def load(package, card_path):
    with zipfile.ZipFile(package) as z:
        raw = z.read('portable/library-runtime-r01.json')
    if blob(raw) != '15362a18da2c425d3e92cda83ca51d16c5aea8d9':
        raise SystemExit('UNVERIFIED: runtime pin mismatch')
    files = {x['path']: x for x in json.loads(raw)['files']}
    eng = files['tools/search.py']
    sel = files['portable/session-experience-selected-r01.json']
    for x in (eng, sel):
        if blob(x['source'].encode()) != x['blob']:
            raise SystemExit('UNVERIFIED: member pin mismatch')
    if eng['blob'] != '6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a':
        raise SystemExit('UNVERIFIED: engine pin mismatch')
    d = pathlib.Path(tempfile.mkdtemp())
    (d / 'search.py').write_text(eng['source'], encoding='utf-8')
    spec = importlib.util.spec_from_file_location('eng', d / 'search.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    corpus = json.loads(sel['source'])
    card_raw = pathlib.Path(card_path).read_bytes()
    if blob(card_raw) != '89229d257b53135d606a94ce9cac7cf7d454cf20':
        raise SystemExit('UNVERIFIED: card pin mismatch')
    return mod, corpus, json.loads(card_raw)


def cards_of(corpus):
    """Entries are {path, blob, source}; the card JSON is the source string, and
    each is verified against its own blob before use."""
    out = []
    for e in corpus['cards']:
        if blob(e['source'].encode()) != e['blob']:
            raise SystemExit(f"UNVERIFIED: corpus member pin mismatch: {e['path']}")
        c = json.loads(e['source'])
        c.setdefault('id', pathlib.Path(e['path']).stem)
        out.append(c)
    return out


def variants(card):
    base = dict(card)
    tagged = dict(card)
    tagged['problem_tags'] = PROBLEM_TAGS
    tagged['mechanism_tags'] = MECHANISM_TAGS
    tagged['natural_phrases'] = NATURAL_PHRASES
    generic = dict(card)
    generic['problem_tags'] = GENERIC_TAGS
    generic['natural_phrases'] = GENERIC_TAGS
    # The engine's _fields() reads six named fields only, so a new key is never
    # read. INLINE puts the same strings where the engine already looks.
    inline = dict(card)
    inline['mechanisms'] = list(card['mechanisms']) + PROBLEM_TAGS + \
        MECHANISM_TAGS + NATURAL_PHRASES
    generic_inline = dict(card)
    generic_inline['mechanisms'] = list(card['mechanisms']) + GENERIC_TAGS
    return {'BASE': base, 'TAGGED': tagged, 'GENERIC': generic,
            'INLINE': inline, 'GEN_INLINE': generic_inline}


def search(mod, cards, query):
    """The pinned engine reads cards from a directory, so each condition gets a
    fresh one. Nothing in the repository or the frozen package is touched."""
    d = pathlib.Path(tempfile.mkdtemp()) / 'cards'
    d.mkdir(parents=True)
    for c in cards:
        (d / f"{c['id']}.json").write_text(
            json.dumps(c, ensure_ascii=False), encoding='utf-8')
    return mod.search(query, root=d.parent, limit=9, with_concepts=True)


def hit_id(h):
    """With with_concepts=True the engine yields (score, card, matched)."""
    if isinstance(h, (tuple, list)) and len(h) >= 2 and isinstance(h[1], dict):
        return h[1].get('id')
    if isinstance(h, dict):
        return h.get('id')
    return getattr(h, 'id', None)


def rank_of(hits, card_id):
    for i, h in enumerate(hits, 1):
        if hit_id(h) == card_id:
            return i
    return None


def main(package, card_path):
    print(__doc__.split('    python3')[0].strip())
    mod, corpus, card = load(package, card_path)
    base_cards = [c for c in cards_of(corpus) if c.get('id') != card['id']]
    print(f"\npinned engine and corpus verified; {len(base_cards)} other cards + 1 target")

    results = {}
    for cond, variant in variants(card).items():
        cards = base_cards + [variant]
        rows = []
        for label, q, want in QUERIES:
            hits = search(mod, cards, q)
            rows.append({
                'query': label, 'want': want,
                'target_rank': rank_of(hits, card['id']),
                'hits': len(hits),
                'top': (hit_id(hits[0]) if hits else None),
            })
        results[cond] = rows

    print("\n" + "=" * 74)
    print("RECALL — where the target ranks on queries that SHOULD find it")
    print("=" * 74)
    conds = list(results)
    print("  " + f"{'query':<16}" + "".join(f"{c:>12}" for c in conds))
    want_target = [q for q in QUERIES if q[2] == TARGET]
    gained = 0
    inline_gained = [0]
    for label, _, _ in want_target:
        r = {c: next(x['target_rank'] for x in results[c] if x['query'] == label)
             for c in results}
        fmt = lambda v: ('-' if v is None else str(v))
        print("  " + f"{label:<16}" + "".join(f"{fmt(r[c]):>12}" for c in conds))
        if r['BASE'] is None and r['TAGGED'] is not None:
            gained += 1
        if r['BASE'] is None and r['INLINE'] is not None:
            inline_gained[0] += 1
    say(gained == 0,
        "tags in NEW fields change nothing -- the engine reads six named fields only",
        "so the proposal needs an engine change, not only a schema change")
    say(inline_gained[0] > 0,
        f"the same tags, written into an INDEXED field, retrieve the target on "
        f"{inline_gained[0]} query/queries that found nothing before",
        "the idea is sound; only the plumbing was missing")

    print("\n" + "=" * 74)
    print("PRECISION — does the card now intrude where it does not belong?")
    print("=" * 74)
    print("  " + f"{'query':<16}" + "".join(f"{c:>12}" for c in conds)
          + "   (target rank; '-' is correct)")
    must_not = [q for q in QUERIES if q[2] != TARGET]
    intrusions = {c: 0 for c in results}
    for label, _, _ in must_not:
        r = {c: next(x['target_rank'] for x in results[c] if x['query'] == label)
             for c in results}
        for c in results:
            if r[c] is not None:
                intrusions[c] += 1
        fmt = lambda v: ('-' if v is None else str(v))
        print("  " + f"{label:<16}" + "".join(f"{fmt(r[c]):>12}" for c in conds))
    print("\n  intrusions: " + "  ".join(f"{c} {intrusions[c]}" for c in conds)
          + f"   of {len(must_not)} queries")
    say(intrusions['INLINE'] <= intrusions['BASE'],
        "specific tags in an indexed field do not cost precision",
        f"BASE {intrusions['BASE']} -> INLINE {intrusions['INLINE']}")
    say(intrusions['GEN_INLINE'] > intrusions['INLINE'],
        "generic tags in an indexed field DO cost precision -- the Owner's warning, measured",
        f"GEN_INLINE {intrusions['GEN_INLINE']} vs INLINE {intrusions['INLINE']}")

    print("\n" + "=" * 74)
    print("  the other card must still win its own query in every condition")
    print("=" * 74)
    ok = True
    for cond in results:
        row = next(x for x in results[cond] if x['query'] == 'other_task')
        good = row['top'] == OTHER
        ok &= good
        print(f"  {cond:<8} top hit for other_task: {row['top']}")
    say(ok, "adding tags to one card does not displace another card's own query")

    print("\n" + "=" * 74)
    if FAILS:
        for f in FAILS:
            print("  FAILED: " + f)
        print("  RESULT=FAIL")
        return 1
    print("  RESULT=PASS")
    print("""
  SCOPE. Nine cards, nine queries, one card tagged, one engine. The tags and the
  Arabic phrases were written by the same seat that read the card, so recall here
  is a favourable control and not a blind evaluation -- the same caveat R11 states
  about itself. What is NOT favourable is the precision half: the intrusion
  queries were chosen to be plausible neighbours, and GENERIC was written to fail.
  No percentage of corpus-wide recall or precision is inferred, and no change to
  the engine or to any card is proposed by this file.""")
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("UNVERIFIED: needs PACKAGE and CARD paths; nothing was measured.")
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
