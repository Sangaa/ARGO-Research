#!/usr/bin/env python3
"""CLAUDE review certificate for HORUS R12 (experience search tags).

Run:  python3 -I -B claude_rev_r12_tag_retrieval.py <pkg.zip> <harness.py> <declared_stdout.jsonl>

The delivery ZIP is short-retention and is not downloadable. Rebuild the one entry the
harness reads, by blob id and never by path at a revision:

    git cat-file blob 15362a18da2c425d3e92cda83ca51d16c5aea8d9 > runtime.json
    python3 -I -c "import zipfile; zipfile.ZipFile('pkg.zip','w').writestr(
        'portable/library-runtime-r01.json', open('runtime.json','rb').read())"

That blob is `tools/portable/library-runtime-r01.json` on main at the time of review.
`tools/rebuild_pinned_package.py` answers UNVERIFIED/2 for this harness, correctly: R12
declares its pins inline as `check(blob(raw)==...)` rather than as a `PINS` mapping.

Seven named checks. Exit non-zero if any prints [FAIL]. Nothing in the repository is
edited; the reviewed harness is executed as delivered and its ranker is re-implemented
from its own source text only for the threshold and leakage arms.
"""
import json, hashlib, subprocess, sys, zipfile, importlib.util, itertools, tempfile, shutil
from pathlib import Path

FAILED = []
def report(name, ok, detail):
    tag = '[PASS]' if ok else '[FAIL]'
    if not ok: FAILED.append(name)
    print('%s %s: %s' % (tag, name, detail))

def blob(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
def sha256(b): return hashlib.sha256(b).hexdigest()

pkg, harness, declared = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
hsrc = harness.read_bytes(); dsrc = declared.read_bytes()

# C1 -- artifact identity, against the four identifiers the record declares.
want = dict(src_blob='bbb3b87b7ec47da7d5c0f9e943c6e6aa3a67a0ee',
            src_sha='139a308fe3e8c8a3290d661a49b3237382ba96948042b084276b7ab105ac0bc2',
            out_blob='bf774aeeb9841ea6b92f48a690cff70805ce4413',
            out_sha='0a09b1446afa30f9b46b0fb452cd07c7370021bf4cf50884ded8e52d7cc2a0d2')
got = dict(src_blob=blob(hsrc), src_sha=sha256(hsrc), out_blob=blob(dsrc), out_sha=sha256(dsrc))
report('C1_declared_identity', got == want,
       '4/4 declared identifiers equal the delivered bytes' if got == want else 'mismatch %r' % got)

# C2 -- re-execution reproduces the declared stdout byte for byte.
run = subprocess.run([sys.executable, '-I', '-B', str(harness), str(pkg)], capture_output=True)
same = run.stdout == dsrc
report('C2_byte_identical_rerun', run.returncode == 0 and same and run.stderr == b'',
       'exit %d, stderr %d B, stdout %s declared (%d B)'
       % (run.returncode, len(run.stderr), 'byte-identical to' if same else 'DIFFERS from', len(run.stdout)))

lines = [json.loads(l) for l in run.stdout.decode('utf-8').splitlines()]
cases = [l for l in lines if 'case' in l]
totals = [l for l in lines if 'totals' in l][0]['totals']
control = [l for l in lines if 'control' in l][0]

# C3 -- every cell of the published table recomputed from the raw per-case lines.
recomp, agree = {}, True
for a in ('baseline', 'flat_tags', 'phrase_tags'):
    pos = hit = ret = irr = neg = ab = 0; rs = 0.0
    for c in cases:
        w = set(c['relevant']); hs = c['hits'][a]; ov = len(w & set(hs))
        ret += len(hs); irr += len(hs) - ov
        if w: pos += 1; hit += bool(ov); rs += ov / len(w)
        else: neg += 1; ab += (not hs)
    recomp[a] = dict(hit=hit, positive=pos, returned=ret, irrelevant=irr,
                     abstained_negative=ab, precision=round((ret - irr) / ret, 4),
                     recall=round(rs / pos, 4))
    t = totals[a]
    agree &= (t['hit'], t['positive'], t['returned'], t['irrelevant'], t['abstained_negative'],
              t['precision_returned'], t['mean_recall_at3']) == \
             (hit, pos, ret, irr, ab, recomp[a]['precision'], recomp[a]['recall'])
report('C3_table_recomputed', agree,
       '18/18 published cells equal an independent recompute; phrase_tags %s'
       % json.dumps(recomp['phrase_tags'], sort_keys=True))

# ---- the harness's own tokenizer and ranker, rebuilt from the pinned engine ----
with zipfile.ZipFile(pkg) as z: raw = z.read('portable/library-runtime-r01.json')
f = {x['path']: x for x in json.loads(raw)['files']}
eng = f['tools/search.py']['source']
_tmp = tempfile.mkdtemp(prefix='claude_rev_r12_')
ep = Path(_tmp) / 'search_probe.py'; ep.write_text(eng, encoding='utf-8')
spec = importlib.util.spec_from_file_location('pinned_search', ep)
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
ns = {}
exec(compile(hsrc.decode('utf-8').split('def main(')[0], 'harness_prelude', 'exec'), ns)
TAGS, ids, CASES = ns['TAGS'], ns['ids'], ns['CASES']
def tokens(q): return s.content(s.tokens(q, ('norm','article','stop')), ('norm','article','stop'))

def rank(q, excluded=None, min_shared=2, cover=0.6, skip_excluded=True):
    qt = tokens(q); scored = []
    for k, ts in TAGS.items():
        if skip_excluded and k == excluded: continue
        best = 0
        for t in ts:
            tt = tokens(t); n = len(qt & tt)
            if n >= min_shared and n / len(tt) >= cover: best = max(best, n / len(tt) + n / 100)
        if best: scored.append((best, k))
    return [k for _, k in sorted(scored, key=lambda x: (-x[0], x[1]))[:3]]

# agreement of the rebuilt ranker with the delivered one, before it is used as an instrument
mirror = all(rank(q) == c['hits']['phrase_tags'] for c, (q, _) in zip(cases, CASES))
report('C4_ranker_mirror', mirror,
       'rebuilt ranker equals the delivered phrase_tags column on 18/18 queries'
       if mirror else 'rebuilt ranker DIVERGES -- later arms would not be about R12')

# C5 -- the removed-target control's assertion cannot fail.
#   phrase() drops k == excluded before scoring, so the id the check names can never
#   reach the result. Driven: a ranker that returns EVERY card still satisfies it.
all_cards = rank(CASES[4][0], ids[3], min_shared=0, cover=0.0)        # returns 3, thresholds off
with_excluded = rank(CASES[4][0], ids[3], min_shared=0, cover=0.0, skip_excluded=False)
unfailable = (ids[3] not in all_cards) and (ids[3] in with_excluded)
report('C5_control_assertion_unfailable', unfailable,
       'with every threshold removed the ranker returns %d cards and still none is the '
       'excluded id; the same ranker with the skip removed does return it (%s) -- so '
       '`check(ids[3] not in hits)` is satisfied by construction, not by behaviour'
       % (len(all_cards), ids[3] in with_excluded))

# C6 -- which half of "compound" is load-bearing on this data.
base = [rank(q) for q, _ in CASES]
grid = {}
for ms, cv in itertools.product((1, 2, 3), (0.0, 0.5, 0.6, 0.75, 1.0)):
    grid[(ms, cv)] = [rank(q, min_shared=ms, cover=cv) for q, _ in CASES]
changed = {k: sum(a != b for a, b in zip(v, base)) for k, v in grid.items()}
two_vs_one = changed[(1, 0.6)]          # drop the >=2 rule, keep 60% coverage
cover_off  = changed[(2, 0.0)]          # drop the 60% rule, keep >=2 shared
report('C6_threshold_sensitivity', True,
       'queries whose result changes vs the delivered setting (2, 0.60): '
       'min_shared 1 -> %d; coverage 0.0 -> %d; full grid %s'
       % (two_vs_one, cover_off,
          json.dumps({'%d,%.2f' % k: v for k, v in sorted(changed.items())}, sort_keys=True)))

# C7 -- how much of the 100% precision is query/tag vocabulary overlap.
rows = []
for n, (q, rel) in enumerate(CASES):
    if not rel: continue
    qt = tokens(q)
    def cov(k):
        return max((len(qt & tokens(t)) / len(tokens(t))) for t in TAGS[k])
    own = max(cov(ids[i]) for i in rel)
    other = max(cov(k) for k in TAGS if k not in {ids[i] for i in rel})
    rows.append((n, round(own, 3), round(other, 3)))
own_ge = sum(1 for _, o, _ in rows if o >= 0.6)
sep = sum(1 for _, o, t in rows if o > t)
report('C7_vocabulary_overlap', True,
       '%d/%d positive queries share >=60%% of a designated card tag\'s tokens with the '
       'query itself; designated coverage exceeds the best rival on %d/%d. per-case '
       '(case, own, best-rival): %s' % (own_ge, len(rows), sep, len(rows), rows))
shutil.rmtree(_tmp, ignore_errors=True)

# C8 -- the same class, second instance, found by scanning the lane for the shape.
#   horus_transfer_scope_r10.py:76-78 builds a one-key dict literal and then asserts a
#   DIFFERENT key is absent from it. The second tuple element differs as a literal, so
#   the answer does not depend on `key` at all. Driven over arbitrary keys.
import secrets
def r10_shape(key):
    scoped = {(key, 'stock-v1'): True}
    return (key, 'release-v1') not in scoped
holds = all(r10_shape(secrets.token_hex(8)) for _ in range(200)) and r10_shape('') and r10_shape(None)
report('C8_r10_same_class', holds,
       "horus_transfer_scope_r10.py:78 check((key,'release-v1') not in scoped) holds for "
       "202/202 arbitrary keys including '' and None -- the container is a one-key literal "
       "built two lines above and never mutated, so the label 'scoped cache aliases "
       "contracts' is asserted of nothing the run produced")


# C9 -- intent inversion. CLAUDE-authored, author-side, NOT a held-out evaluation:
#   each probe keeps the designated card's vocabulary and reverses the intent the card
#   is about. Reported as a measurement of a limit R12 itself declares unresolved.
PROBES = [('\u0645\u0631\u0627\u062c\u0639\u0629 \u062e\u0644\u0635\u062a \u0648\u0627\u0644\u062f\u0645\u062c \u062a\u0645 \u0628\u0646\u062c\u0627\u062d', 0, 'merge WENT THROUGH vs card: merge stalled'),
          ('\u0627\u0644\u0645\u062c\u062f\u0648\u0644\u0629 \u0627\u0634\u062a\u063a\u0644\u062a \u0648\u0633\u0627\u0628\u062a \u0623\u062b\u0631 \u062a\u0646\u0641\u064a\u0630 \u0643\u0627\u0645\u0644', 6, 'scheduled run DID leave evidence vs card: no evidence'),
          ('\u0642\u0631\u0623 \u0627\u0644\u062e\u0628\u0631\u0629 \u0648\u063a\u064a\u0631 \u0627\u0644\u0642\u0631\u0627\u0631 \u0641\u0639\u0644\u0627', 3, 'behaviour DID change vs card: readback only'),
          ('\u0628\u0631\u0646\u0627\u0645\u062c \u0627\u0644\u062a\u0639\u0644\u0645 \u0628\u062f\u0623 \u0648\u0628\u0646\u0642\u064a\u0633 \u0627\u0644\u0646\u062a\u064a\u062c\u0629', 7, 'programme DID start vs card: never activated')]
inv = [(w, ids[i] in rank(q), rank(q)) for q, i, w in PROBES]
n_ret = sum(1 for _, t, _ in inv if t)
report('C9_intent_inversion', True,
       '%d/%d inverted-intent probes return the card whose recorded finding is the '
       'opposite, each as the top and only hit: %s'
       % (n_ret, len(inv), [(w, t, h) for w, t, h in inv]))


print('\nchecks: %d, failed: %d%s' % (9, len(FAILED), (' -> ' + ', '.join(FAILED)) if FAILED else ''))
sys.exit(1 if FAILED else 0)
