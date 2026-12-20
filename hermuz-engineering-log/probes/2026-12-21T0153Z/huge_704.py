"""SEMER's card (Library #223) applied to #704: one valid-but-huge input to matched_query_words().
W distinct query words, all matched (worst case: every word forms its own group, so each new word scans all groups)."""
import sys, time, types, json
from pathlib import Path
SUBJ = Path(sys.argv[1]).resolve()
s = types.ModuleType('s'); s.__file__ = str(SUBJ/'experience-r05/witness/thoth_full_search_witness/tools/search.py'); raw = (SUBJ/'experience-r05/witness/thoth_full_search_witness/tools/search.py').read_text()
exec(compile(raw, 'search.py', 'exec'), s.__dict__)
src = (SUBJ/'experience-r05-receipt-delta/library_search_receipt.py').read_text()
start = src.index('def matched_query_words'); end = src.index('def match_strength_of')
ns = {}; exec(src[start:end], ns)
layers = sorted(s.DEFAULT_LAYERS)
for W in (1000, 4000, 16000):
    words = ['w%dx' % i for i in range(W)]
    q = ' '.join(words); matched = list(words)
    t = time.time(); out = ns['matched_query_words'](q, matched, s.tokens, layers); dt = time.time() - t
    print(json.dumps({'W': W, 'count': len(out), 'sec': round(dt, 2)}))
