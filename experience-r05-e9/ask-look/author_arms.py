"""Single-edit arms on experience-r05-ask-look: each must turn test_ask_look.py red by a failing or erring test, and the control must stay green.
Exit 1 if the control fails, an edit survives, or the module no longer loads.
usage: python3 -I -B experience-r05-e9/ask-look/author_arms.py
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DIRS = ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select", "experience-r05-t2-select", "experience-r05-ask-look"]
src = (ROOT / DIRS[-1] / "library_search_receipt.py").read_text("utf-8")
arms = {
    "control": ("", ""),
    "a named card may ride on a trail": ("    if requested is not None:\n        raise ValueError(\"a trail", "    if False:\n        raise ValueError(\"a trail"),
    "a trail may answer another need": ('if query != TRAIL.get("need"):', "if False:"),
    "blank text passes": ("if type(value) is not str or not value.strip():", "if type(value) is not str:"),
    "the opening leaves relevant_if out": ('for k in ("need", "relevant_if", "by")}))', 'for k in ("need", "by")}))'),
    "codes of any shape": ("    if not ok:\n", "    if False:\n"),
    "a code needs no #": ('type(c) is str and c.startswith("#")', "type(c) is str"),
    "codes of cards outside the corpus": ("set(CODES) <= set(CARD_BLOBS) and ", ""),
    "any route": ("if route not in ROUTES:", "if False:"),
    "a question of any length": ('if len(carry(" ".join(words))) < QUESTION_WORDS[0] or len(words) > QUESTION_WORDS[1]:', "if False:"),
    "eight words": ("QUESTION_WORDS = (2, 7)", "QUESTION_WORDS = (2, 8)"),
    "six words at most": ("QUESTION_WORDS = (2, 7)", "QUESTION_WORDS = (2, 6)"),
    "one word is enough": ("QUESTION_WORDS = (2, 7)", "QUESTION_WORDS = (1, 7)"),
    "route and code need not agree": ('if (route == "code") != (code is not None):', "if False:"),
    "an unknown code": ("        if not carriers:\n", "        if False:\n"),
    "a code without its #": ('if type(code) is not str or not code.startswith("#"):', "if False:"),
    "a code with nothing eligible costs a question": ('if not (carriers & eligible_ids()) - {s["card"] for s in steps}:', "if False:"),
    "a code whose cards were turned down costs a question": ('if not (carriers & eligible_ids()) - {s["card"] for s in steps}:', "if not carriers & eligible_ids():"),
    "the last question may repeat the only route": ("if len(steps) == MAX_ASKS - 1 and", "if False and"),
    "the other route is asked for one question early": ("if len(steps) == MAX_ASKS - 1 and", "if len(steps) == MAX_ASKS - 2 and"),
    "saying that no code fits does not help": ('MAX_ASKS - 1 and trail["no_code"] is None and', "MAX_ASKS - 1 and"),
    "a code after saying that none fits": ('if route == "code" and trail["no_code"] is not None:', "if False:"),
    "no code fits, said after a code question": (' or any(s["route"] == "code" for s in trail["steps"]):', ":"),
    "no code fits, without a reason": ('trail["no_code"] = _text("reason", reason)', 'trail["no_code"] = reason'),
    "the replay forgets that no code fits": ('        no_code_fits(again, trail["no_code"])', "        pass"),
    "the map of codes is not bound": ('digest(encode({c: list(cs) for c, cs in CODES.items()})) if CODES is not None else None', "None"),
    "the same question again": ('in [(carry(s["question"]), s["code"]) for s in steps]:', "in []:"),
    "another order is another question": ("return frozenset(module.content(module.tokens(q, layers), layers))", "return tuple(q.casefold().split())"),
    "a comma makes another question": ("return frozenset(module.content(module.tokens(q, layers), layers))", "return frozenset(q.casefold().split())"),
    "a function word makes another question": ("return frozenset(module.content(module.tokens(q, layers), layers))", "return frozenset(module.tokens(q, layers))"),
    "a code does not make a new question": ('if (carry(" ".join(words)), code) in [(carry(s["question"]), s["code"]) for s in steps]:', 'if carry(" ".join(words)) in [carry(s["question"]) for s in steps]:'),
    "a card turned down is a rival in a tie": (' and c["id"] not in turned_down and c["score"]', ' and c["score"]'),
    "a card turned down comes back": ('frozenset(s["card"] for s in steps if s["card"])', "frozenset()"),
    "asking on after a relevant card": ('if steps and steps[-1]["look"] == "RELEVANT":\n        raise', 'if False:\n        raise'),
    "asking without looking": ('if steps and steps[-1]["card"] and steps[-1]["look"] is None:', "if False:"),
    "a fifth question": ("if len(steps) >= MAX_ASKS:", "if len(steps) > MAX_ASKS:"),
    "looking at nothing": ('if step is None or step["card"] is None or step["look"] is not None:', "if step is None:"),
    "any word": ("if word not in LOOKS:", "if False:"),
    "no reason why": ('"why": _text("why", why)', '"why": why'),
    "no reason for the look": ('step["reason"] = _text("reason", reason)', 'step["reason"] = reason'),
    "asking without an eligible set": ("    if eligible_ids() is None:\n", "    if False:\n"),
    "the trail is believed about the card": ('if got != s["card"]:', "if False:"),
    "a look at nothing is believed": ('elif s["look"] is not None or s["reason"] is not None:', "elif False:"),
    "something added passes": ("    if again != trail:", "    if False:"),
    "a near card is found": ('found = bool(steps) and steps[-1]["look"] == "RELEVANT"', 'found = bool(steps) and steps[-1]["look"] in ("RELEVANT", "PARTIAL")'),
    "an unfinished trail says nothing": ("        if len(steps) != MAX_ASKS:", "        if False:"),
    "the last near card is kept": ("source, frozenset(CARD_BLOBS), steps[-1]", "source, frozenset(), steps[-1]"),
    "the old reason stays": ('receipt["reason"] = "ASKED_LOOKED_RELEVANT" if found else "ASKED_LOOKED_NOTHING_RELEVANT"', "pass"),
    "the last question stands for the need": ('receipt["query"] = trail["need"]', "pass"),
    "the old rule name stays": ('receipt["selection"]["mode"], receipt["selection"]["rule"] = "ASK_LOOK", ASK_RULE', "pass"),
    "only the last search is kept": ("        searched.append({", "        searched[:] = [] ; searched.append({"),
    "the code is ignored": ("        if code is not None:\n            probe, barred = _coded(probe, cards, code, ids)", "        if code is not None:\n            barred = []"),
    "coded cards without a word are lost": (" + [(0, cards[c], []) for c in sorted(coded - {r[1][\"id\"] for r in hit})]", ""),
    "a coded card needs two words": ('(code is not None or strength == "MULTI_TOKEN"):', 'strength == "MULTI_TOKEN":'),
    "one word is enough without a code": ('(code is not None or strength == "MULTI_TOKEN"):', "True:"),
    "a tie between coded cards is not told": ('(code is not None or c["match_strength"] == "MULTI_TOKEN")),', 'c["match_strength"] == "MULTI_TOKEN"),'),
    "a code makes a card eligible": ("    return [r for r in rows if may(r)], [r[1][\"id\"] for r in rows if not may(r)]", "    return rows, []"),
    "every not-eligible coded card is listed": ('= barred[:LIMIT]', '= barred'),
    "the not-eligible coded cards are not told": ('"coded_not_eligible": receipt["selection"].get("coded_not_eligible"),', '"coded_not_eligible": None,'),
}
wrong = []
for name, (a, b) in arms.items():
    assert name == "control" or src.count(a) == 1, (name, src.count(a))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "e"
        for d in DIRS:
            shutil.copytree(ROOT / d, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        (work / "library_search_receipt.py").write_text(src.replace(a, b) if a else src, "utf-8")
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_ask_look"], cwd=work, capture_output=True, text=True)
    ran = re.findall(r"^Ran (\d+) tests", p.stderr, re.M)
    named = sorted(set(re.findall(r"^(?:FAIL|ERROR): (test_\w+)", p.stderr, re.M)))
    print(name, "| exit", p.returncode, "|", named[:3])
    if ran != ["29"] or (p.returncode, bool(named)) != ((0, False) if name == "control" else (1, True)):
        wrong.append(name)
print("UNEXPECTED %d: %s" % (len(wrong), wrong) if wrong else "AS EXPECTED: the control is green and %d edits each fail by a named test" % (len(arms) - 1))
sys.exit(1 if wrong else 0)
