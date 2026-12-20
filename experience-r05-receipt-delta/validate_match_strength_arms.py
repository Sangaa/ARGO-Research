"""E5 (r5) mutation arms for the match-strength fields. SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud).
Run from anywhere: python3 -I experience-r05-receipt-delta/validate_match_strength_arms.py
Each arm must load (ran=47) and turn red with its own tests; N0 (same AST) must stay green.
"""
import shutil, subprocess, sys, re, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SRC = (R/'experience-r05-receipt-delta/library_search_receipt.py').read_text()
ARMS = {
 'A1 threshold 2->1': ('MIN_MATCH_TOKENS = 2', 'MIN_MATCH_TOKENS = 1'),
 'A2 >= -> >': ('>= MIN_MATCH_TOKENS', '> MIN_MATCH_TOKENS'),
 'A3 no set()': ('len(set(selected["matched"]))', 'len(selected["matched"])'),
 'A4 relevance constant': ('"relevance":"NOT_ASSESSED"', '"relevance":"APPLIES"'),
 'A5 strength from rows[0]': ('"match_strength":match_strength_of(selected)', '"match_strength":match_strength_of(selected or (rows[0] if rows else None))'),
 'A6 decision word WEAK_MATCH': ('"decision":"FOUND" if selected else', '"decision":("FOUND" if match_strength_of(selected)=="MULTI_TOKEN" else "WEAK_MATCH") if selected else'),
 'N0 neutral (parens)': ('MIN_MATCH_TOKENS = 2', 'MIN_MATCH_TOKENS = (2)'),
}
for name, (a, b) in ARMS.items():
    assert SRC.count(a) == 1, name
    mut = SRC.replace(a, b); assert mut != SRC
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)/'r'; shutil.copytree(R/'experience-r05', w)
        shutil.copy(R/'experience-r05-receipt-delta/test_receipt_contract.py', w)
        (w/'library_search_receipt.py').write_text(mut)
        p = subprocess.run([sys.executable,'-I','-B','-m','unittest','discover'],cwd=w,capture_output=True,text=True)
        ran = re.findall(r'Ran (\d+)', p.stderr)
        bad = sorted(set(re.findall(r'^(?:FAIL|ERROR): (\w+)', p.stderr, re.M)))
        tail = p.stderr.strip().splitlines()[-1]
        print(f'{name:28} rc={p.returncode} ran={ran} {tail} {bad}')
