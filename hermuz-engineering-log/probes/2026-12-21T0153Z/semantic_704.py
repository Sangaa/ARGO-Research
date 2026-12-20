"""HERMUZ semantic probe for #704: receipts for queries the r6 tests do not cover, under the subject and
under the surviving mutants M2/M3/M4. Uses the r6 fixture card exactly as test_receipt_contract builds it."""
import json, shutil, sys, tempfile, importlib, types
from pathlib import Path
SUBJ = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(SUBJ/'experience-r05'))

CARD = 'argo-r6-arabic-word-count-fixture-20261221'
def load(src):
    m = types.ModuleType('library_search_receipt'); m.__file__ = str(SUBJ/'experience-r05-receipt-delta/library_search_receipt.py')
    sys.path.insert(0, str(SUBJ/'experience-r05-receipt-delta'))
    exec(compile(src, m.__file__, 'exec'), m.__dict__)
    m.SOURCE = SUBJ/'experience-r05/witness/thoth_full_search_witness'
    return m
SRC = (SUBJ/'experience-r05-receipt-delta/library_search_receipt.py').read_text()
MUT = {
 'subject': SRC,
 'M2': SRC.replace('forms = tokens(word, layers) & hit', 'forms = tokens(word, layers)'),
 'M3': SRC.replace('if not forms:\n            continue', 'if False:\n            continue'),
 'M4': SRC.replace('merged[1] |= g[1]', 'pass'),
}
assert all(v != SRC for k, v in MUT.items() if k != 'subject')
QUERIES = ['الدمج غائب', 'الدمج zzqx', 'فحص المراجعة', 'فحص', 'تجربة فحص', 'اختبار الاختبار فحص', 'الاختبار فحص اختبار']
tmp = Path(tempfile.mkdtemp())
try:
    for name, src in MUT.items():
        L = load(src)
        src_dir = tmp/name; shutil.copytree(L.SOURCE, src_dir)
        card = {'id': CARD, 'status': 'VERIFIED_BOUNDED',
                'mechanisms': ['الدمج', 'دمج', 'المراجعة', 'مراجعة', 'الاختبار', 'اختبار'],
                'title': 'بطاقة اختبار لعد الكلمات', 'problem': 'x', 'failure': 'x', 'correction': 'x', 'transfer': 'x'}
        raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
        (src_dir/'cards'/(CARD+'.json')).write_bytes(raw)
        L.CARD_BLOBS[CARD] = L.git_blob(raw)
        for q in QUERIES:
            r = L.search_receipt(q, CARD, source=src_dir)
            print(json.dumps({'arm': name, 'query': q, 'decision': r['decision'], 'selected_matched': r['selected_matched'],
                              'matched_query_words': r['matched_query_words'], 'match_strength': r['match_strength']}, ensure_ascii=False))
finally:
    shutil.rmtree(tmp)
