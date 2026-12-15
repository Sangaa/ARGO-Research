#!/usr/bin/env python3
"""Does tag matching know what the asker WANTS, or only what the words are about?

    python3 -I -B intent.py PACKAGE R12_HARNESS

HORUS reported (2026-12-15) that R12's compound matcher returns the same card at
the same score when the request is to translate, format or count the letters of a
phrase rather than to retrieve experience about it, and that it returns a card a
query explicitly excludes. Verified here at source, with his matcher and
thresholds, plus two probes he did not run: a query asking for the OPPOSITE, and
one asking whether the experience applies.
"""
import importlib.util, json, pathlib, re, sys, tempfile, zipfile

FAILS = []
def say(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + (f"   [{detail}]" if detail else ""))
    if not ok: FAILS.append(label)

def main(package, r12):
    raw = zipfile.ZipFile(package).read('portable/library-runtime-r01.json')
    eng = {x['path']: x for x in json.loads(raw)['files']}['tools/search.py']
    if eng['blob'] != '6aa4603cfb5fa3bc56ff1f222b97882fa0a3ab3a':
        print('UNVERIFIED: engine pin'); return 2
    d = pathlib.Path(tempfile.mkdtemp()); (d/'search.py').write_text(eng['source'], encoding='utf-8')
    sp = importlib.util.spec_from_file_location('s', d/'search.py')
    s = importlib.util.module_from_spec(sp); sp.loader.exec_module(s)
    L = ('norm','article','stop')
    toks = lambda q: list(s.content(s.tokens(q, L), L))

    src = pathlib.Path(r12).read_text(encoding='utf-8')
    TAGS = eval(re.search(r'TAGS=(\{.*?\n\})', src, re.S).group(1))

    def phrase(q):
        qt = set(toks(q)); scored = []
        for k, ts in TAGS.items():
            best = 0
            for t in ts:
                tt = set(toks(t)); n = len(qt & tt)
                if n >= 2 and n/len(tt) >= 0.6: best = max(best, n/len(tt) + n/100)
            if best: scored.append((round(best, 4), k))
        return sorted(scored, key=lambda x: (-x[0], x[1]))[:3]

    CARD = 'scheduled-chat-session-without-work-evidence-20261201'
    BASE = 'المهمة المجدولة ردت كلام من غير شغل'     # a tag of that card, verbatim
    PROBES = [
        ('retrieval (the intended use)',      BASE,                                   True),
        ('translate it',                      'ترجم الجملة دي للإنجليزي: ' + BASE,      False),
        ('format it',                         'نسّق العبارة دي من غير ما تدور عليها: ' + BASE, False),
        ('count its letters',                 'عد حروف الجملة: ' + BASE,                False),
        ('explicitly exclude the card',       BASE + ' — بلاش الخبرة دي بالذات',        False),
        ('ask for the opposite',              'عايز العكس: ' + BASE,                    False),
        ('ask whether it applies',            'هل ' + BASE + ' تنطبق على حالتي',        None),
    ]
    print("  " + f"{'probe':<34}{'score':>9}  top card")
    print("  " + "-"*72)
    base_score = None
    same = 0; returned_when_unwanted = 0
    for label, q, wanted in PROBES:
        hits = phrase(q)
        sc = hits[0][0] if hits else None
        top = hits[0][1] if hits else None
        if label.startswith('retrieval'): base_score = sc
        elif sc == base_score and top == CARD: same += 1
        if wanted is False and top == CARD: returned_when_unwanted += 1
        print("  " + f"{label:<34}{('-' if sc is None else format(sc,'.4f')):>9}  "
              + (top[:44] if top else '-'))
    print()
    say(same > 0,
        f"{same} request(s) that are not retrieval return the same card at the SAME score",
        "the matcher reads subject, not intent -- HORUS's finding, reproduced")
    say(returned_when_unwanted > 0,
        f"the card is returned on {returned_when_unwanted} of 5 requests that do not want it",
        "including one that excludes it in words")
    print("\n" + "="*78)
    if FAILS:
        for f in FAILS: print("  FAILED: " + f)
        print("  RESULT=FAIL"); return 1
    print("  RESULT=PASS")
    print("""
  Exit 0 means the probes behaved as designed to expose the limit, NOT that
  retrieval was correct. SCOPE: one card, one matcher, seven hand-written probes
  chosen to be adversarial. This bounds nothing about the Library and is not a
  neutral evaluation; it shows that a lexical tag match cannot distinguish a
  request to USE experience from a request to translate, reformat, count or
  exclude the same words.""")
    return 0

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("UNVERIFIED: needs PACKAGE and the R12 harness path; nothing measured.")
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
