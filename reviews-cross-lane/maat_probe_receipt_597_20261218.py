#!/usr/bin/env python3
"""MAAT probe, cycle 0953Z 2026-12-18: review of Research #597 (ARGO, head 9f20d91a),
R05 receipt-contract delta. SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud.

Usage (from a Research checkout of the PR head):
  python3 -I maat_probe_receipt_597_20261218.py experience-r05 experience-r05-receipt-delta
Lays the delta over a temp copy of the archive, as DELTA.md says, then:
  A. four mutants of my own on library_search_receipt.py; prints which ones the 5
     contract tests kill (a precondition miss aborts, so no mutant is silently a no-op);
  B. a synthetic card that was never in any Library revision: does the receipt still
     claim library_revision with decision FOUND?
Exit 0 = ran to the end (findings are in the output, not the exit code); 2 = could not run.
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
MUTANTS = {
  'M1 scope by paths only': ('if {k: v["git_blob"] for k, v in manifest.items()} == pinned:', 'if set(manifest) == set(pinned):'),
  'M3 eligible excludes selected': ('eligible_returned = sum(1 for r in rows if r["status"] == ELIGIBLE_STATUS)',
                                    'eligible_returned = sum(1 for r in rows if r["status"] == ELIGIBLE_STATUS and r is not selected)'),
  'M5 drop cardinality raise': ('if scope == "TWO_PINNED_PUBLIC_CARDS" and len(manifest) != len(PINNED_PAIR):', 'if False:'),
  'M6 returned_count = manifest size': ('"returned_count":len(rows)', '"returned_count":len(manifest)'),
}
SYN = r'''
import json, shutil, tempfile
from pathlib import Path
import library_search_receipt as L
HIT = 'a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201'
tmp = Path(tempfile.mkdtemp()); shutil.copytree(L.SOURCE, tmp / 'src')
c = json.loads((tmp / 'src/cards' / (HIT + '.json')).read_bytes())
c['id'] = 'maat-synthetic-never-in-library-20261218'
raw = json.dumps(c).encode(); (tmp / 'src/cards' / (c['id'] + '.json')).write_bytes(raw)
L.CARD_BLOBS[c['id']] = L.git_blob(raw)
r = L.search_receipt('truthiness coercion guard', c['id'], source=tmp / 'src')
print('SYNTHETIC scope=%s library_revision=%s decision=%s selected=%s' % (
    r['corpus_scope'], r['library_revision'][:12], r['decision'], (r['selected'] or {}).get('id')))
'''
def run(d, *a):
    return subprocess.run([sys.executable, '-B', *a], cwd=d, capture_output=True, text=True)
def main():
    arch, delta = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / 'r'; shutil.copytree(arch, d)
        for f in ('library_search_receipt.py', 'test_receipt_contract.py'):
            shutil.copy(delta / f, d / f)
        full = run(d, '-m', 'unittest', 'discover')
        print('BASE full suite:', full.stderr.strip().splitlines()[-3], '|', full.stderr.strip().splitlines()[-1])
        orig = (d / 'library_search_receipt.py').read_text()
        for name, (a, b) in MUTANTS.items():
            if orig.count(a) != 1:
                print('PRECONDITION_MISS', name); return 2
            (d / 'library_search_receipt.py').write_text(orig.replace(a, b))
            r = run(d, '-m', 'unittest', 'test_receipt_contract')
            print('%-36s %s' % (name, 'KILLED' if r.returncode else 'SURVIVED'), '|', r.stderr.strip().splitlines()[-1])
        (d / 'library_search_receipt.py').write_text(orig)
        s = run(d, '-c', SYN); print(s.stdout.strip() or s.stderr.strip()[-400:])
    return 0
sys.exit(main())
