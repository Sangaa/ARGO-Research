"""E5 (r5, r6, r7) mutation arms for the match-strength fields. SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud).
Run from anywhere: python3 -I experience-r05-receipt-delta/validate_match_strength_arms.py
Each arm must load (ran=EXPECTED_RAN) and turn red with exactly its expected tests; N0 (same AST) must stay
green, and the unmutated baseline must be green first. Exit 0 = RESULT=ARMS_FIRE; exit 1 = any
mismatch (Codex on #691: r5 printed outcomes and always exited 0). Exit 2 = setup error.
"""
import shutil, subprocess, sys, re, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SRC = (R/'experience-r05-receipt-delta/library_search_receipt.py').read_text()
EXPECTED_RAN = 61  # r7: 52 + 1 absent-word test + 4 TieAtPick; r8: + 2 TieAtPick + 2 TieAtPickMixedScores
ONE = 'test_one_token_found_is_weak_and_relevance_unassessed'
AR1 = 'test_one_word_with_article_is_weak'
AR2 = 'test_two_words_with_article_are_multi'
AR3 = 'test_concept_marker_never_counts_on_its_own'
AR4 = 'test_article_pair_inside_the_query_folds_to_one_word'
AR5 = 'test_two_words_of_one_alias_concept_fold_to_one'
ABS = 'test_absent_query_word_does_not_count'
# r7: ABS is also a one-word WEAK_MATCH receipt through the same helper, so every arm that breaks
# the one-word case (A1, A4, A6, A7) turns it red too. Added after the first r7 run showed it.
AR_WEAK = {AR1, AR3, AR4, AR5, ABS}
T_CUT = 'test_window_keeps_five_and_names_the_cut_row'
T_EDGE = 'test_pick_at_the_edge_entered_on_a_tie'
T_REQ = 'test_requested_card_cut_by_the_tie_is_named'
# r8 (THOTH #724, HERMUZ 7898127504)
T_REQ7 = 'test_requested_seventh_card_cut_by_the_same_tie_is_named'
T_IN = 'test_requested_card_inside_the_window_is_not_cut'
M_TOP = 'test_clear_top_pick_above_a_tied_edge'
M_SC = 'test_requested_card_cut_without_a_tie_is_not_a_tie_cut'
EXPECT = {  # arm -> exact set of red tests
 'B0 baseline (unmutated)': set(),
 'A1 threshold 2->1': {ONE, 'test_repeated_token_counts_once'} | AR_WEAK,
 'A2 >= -> >': {'test_repeated_token_counts_once', 'test_two_tokens_is_the_boundary', AR2},
 'A3 no set()': {'test_repeated_token_counts_once'},
 'A4 relevance constant': {ONE, 'test_multi_token_is_still_not_relevance',
                           'test_no_selection_has_no_strength_even_when_other_rows_matched'} | AR_WEAK | {AR2},
 'A5 strength from rows[0]': {'test_no_selection_has_no_strength_even_when_other_rows_matched'},
 'A6 decision word WEAK_MATCH': {ONE, T_EDGE} | AR_WEAK,  # T_EDGE asserts FOUND on a one-word pick
 'A7 count expanded tokens (r5 rule)': {'test_repeated_token_counts_once', AR1, AR3, AR4, AR5, ABS},
 'A8 no folding of words': {AR4, AR5},
 'A9 absent word kept (no & hit)': {ABS},
 'A10 absent-word skip disabled': {ABS},
 'A11 no probe row (limit=LIMIT)': {T_CUT, T_EDGE, T_REQ, T_REQ7, M_TOP, M_SC},
 'A12 cut rows left out of the ties': {T_EDGE},
 'A13 probe back to k+1 (r7 depth)': {T_EDGE, T_REQ7},
 'A14 edge tie read on rows[0]': {M_TOP},
 'A15 next_score = own score': {M_TOP},
 'A16 entered-on-tie without score clause': {M_TOP},
 'A17 requested-cut without id clause': {T_IN, M_TOP},
 'A18 tied_with without score equality': {M_TOP},
 'N0 neutral (parens)': set(),
}
ARMS = {
 'B0 baseline (unmutated)': None,
 'A1 threshold 2->1': ('MIN_MATCH_TOKENS = 2', 'MIN_MATCH_TOKENS = 1'),
 'A2 >= -> >': ('>= MIN_MATCH_TOKENS', '> MIN_MATCH_TOKENS'),
 'A3 no set()': ('len(set(words))', 'len(words)'),
 'A4 relevance constant': ('"relevance":"NOT_ASSESSED"', '"relevance":"APPLIES"'),
 'A5 strength from rows[0]': ('"match_strength":match_strength_of(selected, words)', '"match_strength":match_strength_of(selected or (rows[0] if rows else None), words)'),
 'A6 decision word WEAK_MATCH': ('"decision":"FOUND" if selected else', '"decision":("FOUND" if match_strength_of(selected, words)=="MULTI_TOKEN" else "WEAK_MATCH") if selected else'),
 'A7 count expanded tokens (r5 rule)': ('len(set(words))', 'len(set(selected["matched"]))'),
 'A8 no folding of words': ('joined = [g for g in groups if g[1] & forms]', 'joined = []'),
 'A9 absent word kept (no & hit)': ('forms = tokens(word, layers) & hit', 'forms = tokens(word, layers)'),
 'A10 absent-word skip disabled': ('if not forms:', 'if False:'),
 'A11 no probe row (limit=LIMIT)': ('limit=max(LIMIT + 1, len(CARD_BLOBS))', 'limit=LIMIT'),
 'A12 cut rows left out of the ties': ('for r in rows + cut_rows', 'for r in rows'),
 'A13 probe back to k+1 (r7 depth)': ('limit=max(LIMIT + 1, len(CARD_BLOBS))', 'limit=LIMIT + 1'),
 'A14 edge tie read on rows[0]': ('rows[-1]["score"] == beyond["score"]', 'rows[0]["score"] == beyond["score"]'),
 'A15 next_score = own score': ('r["next_score"] = rows[i+1]["score"]', 'r["next_score"] = r["score"]'),
 'A16 entered-on-tie without score clause': ('edge_tie and selected["score"] == beyond["score"]', 'edge_tie'),
 'A17 requested-cut without id clause': ('"requested_cut_on_tie":requested in cut_on_tie', '"requested_cut_on_tie":bool(cut_on_tie)'),
 'A18 tied_with without score equality': ('r["id"] != selected["id"] and r["score"] == selected["score"])', 'r["id"] != selected["id"])'),
 'N0 neutral (parens)': ('MIN_MATCH_TOKENS = 2', 'MIN_MATCH_TOKENS = (2)'),
}
def main():
    bad_arms = []
    for name, pair in ARMS.items():
        if pair is None:
            mut = SRC
        else:
            a, b = pair
            if SRC.count(a) != 1:
                print('RESULT=UNVERIFIED -- arm target not found once: %s' % name); return 2
            mut = SRC.replace(a, b)
            if mut == SRC:
                print('RESULT=UNVERIFIED -- arm did not change the file: %s' % name); return 2
        with tempfile.TemporaryDirectory() as t:
            w = Path(t)/'r'; shutil.copytree(R/'experience-r05', w)
            shutil.copy(R/'experience-r05-receipt-delta/test_receipt_contract.py', w)
            (w/'library_search_receipt.py').write_text(mut)
            p = subprocess.run([sys.executable,'-I','-B','-m','unittest','discover'],cwd=w,capture_output=True,text=True)
        ran = re.findall(r'^Ran (\d+) tests? in ', p.stderr, re.M)
        ran = int(ran[-1]) if ran else 0
        red = set(re.findall(r'^(?:FAIL|ERROR): (\w+)', p.stderr, re.M))
        want = EXPECT[name]
        ok = ran == EXPECTED_RAN and red == want and (p.returncode == 0) == (not want)
        print('%-28s rc=%d ran=%d red=%s %s' % (name, p.returncode, ran, sorted(red), 'OK' if ok else 'MISMATCH'))
        if not ok:
            bad_arms.append(name)
            if name.startswith('B0'):
                print('RESULT=UNVERIFIED -- unmutated baseline is not green with %d tests' % EXPECTED_RAN); return 2
    print('RESULT=%s' % ('ARMS_FIRE' if not bad_arms else 'ARMS_MISMATCH:' + ','.join(bad_arms)))
    return 1 if bad_arms else 0

if __name__ == '__main__':
    sys.exit(main())
