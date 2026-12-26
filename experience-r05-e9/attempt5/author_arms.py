"""Single-edit arms on run_e9.py (attempt 5): each must turn test_gate.py red by a named check, and the control must stay green.
usage: python3 -I -B experience-r05-e9/attempt5/author_arms.py    exit 1 if the control fails or an edit survives
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
src = (REPO / "experience-r05-e9/run_e9.py").read_text("utf-8")
arms = {
    "control": ("", ""),
    "the rule name is not read": ('selection.get("rule") == RULE and ', ""),
    "the mode is not read": (' and selection.get("mode") == "ASK_LOOK"', ""),
    "the opening is not bound": ("and opened and coded)", "and coded)"),
    "the opening is bound by its fingerprint only": ('''opening_sha256()
                  == sha(json.dumps({k: trail[k] for k in ("need", "relevant_if", "by")}, sort_keys=True, separators=(",", ":")).encode()))''', "opening_sha256())"),
    "the asking seat is left out of the opening": ('"relevant_if": RELEVANT_IF, "by": ASKER}', '"relevant_if": RELEVANT_IF, "by": trail_by}'.replace("trail_by", '"ARGO"')),
    "the code map is not bound": ("and opened and coded)", "and opened)"),
    "the reason is not read": ('reason == "ASKED_LOOKED_RELEVANT" and ', ""),
    "the last look is not read": ('last.get("look") == "RELEVANT" and last.get("card")', 'last.get("card")'),
    "the last card is not read": (' and last.get("card") == sel_id\n', "\n"),
    "selected_id is not read": ('             and selection.get("selected_id") == sel_id and bool(rows)', "             and bool(rows)"),
    "a card outside the results passes": (" and bool(rows) and sel_id in letters", " and sel_id in letters"),
    "the engine outcome is not read": ('and outcome == "DONE" and decision == "FOUND"', 'and decision == "FOUND"'),
    "a card outside the set passes": ("and known and sel_id in ids)", "and known)"),
    "the set is not compared": ('and selection.get("eligible_ids_sha256") == ids_sha256(ids))\n    chose', ")\n    chose"),
    "fourteen are enough": ("known = isinstance(ids, frozenset) and len(ids) >= 15", "known = isinstance(ids, frozenset) and len(ids) >= 14"),
    "nothing found, after a RELEVANT look": (' and sel is None and last.get("look") != "RELEVANT"\n', " and sel is None\n"),
    "meta and packet are believed": ("if not (frozen and t2) or differs:", "if not (frozen and t2):"),
    "a named card passes": ("    elif not no_card:\n", "    elif False:\n"),
    "words need no link": ('elif words is None or not _url(adm.get("maat_ref")):', "elif words is None:"),
    "one word is enough": ('set(words) != set(letters.values()) or ', ""),
    "any word passes": (" or not all(w in VERDICTS for w in words.values()):", ":"),
    "the case itself passes": ("    elif sel_id in selfref:\n", "    elif False:\n"),
    "a near card passes": ('elif word != "RELEVANT":', 'elif word == "NOT_RELEVANT":'),
    "her word on any card is enough": ("word = words.get(letters.get(sel_id)) if isinstance(words, dict) else None", 'word = ("RELEVANT" if isinstance(words, dict) and "RELEVANT" in words.values() else "PARTIAL")'),
    "nothing found waits for a reading": ("    elif chose_none:\n        n = \"4\"\n", "    elif chose_none and words:\n        n = \"4\"\n"),
    "the packet shows review words": ('MASK.sub("[masked]", shown)', "shown"),
    "the packet shows ids": ('SHOWN = ("title",', 'SHOWN = ("id", "title",'),
    "the packet holds the chosen card first": ('sorted(ids, key=lambda c: sha((QUERY + "\\n" + c).encode("utf-8")))', 'sorted(ids, key=lambda c: c != (receipt.get("selected") or {}).get("id"))'),
    "the log of an earlier task is believed": ("            if again != m[1]:", "            if False:"),
    "an earlier retrieval is not run again": ("            differs = replay_differs(d, library)\n", '            differs = ""\n'),
    "any refusal opens the next task": ("if m is None or m[1] not in MOVE_ON:", "if m is None:"),
    "a second result is not seen": ("if len(results) == 1 else None", "if results else None"),
    "the earlier task's protocol is not read": ('if "harness: start; task %d; protocol blob %s;" % (n, pb) not in text:', "if False:"),
    "the task is left changed": ("    finally:\n        use_task(now)", "    finally:\n        pass"),
    "an ask needs no reason": ('"ask": ("library", "trail", "route", "question", "why")', '"ask": ("library", "trail", "route", "question")'),
    "the trail path stays relative": ('for name in ("work", "library", "trail", "retrieved", "admission"):', 'for name in ("work", "library", "retrieved", "admission"):'),
    "the new layer is not laid": (',\n               "experience-r05-ask-look")', ")"),
}
KEEP = ("experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select", "experience-r05-t2-select", "experience-r05-ask-look",
        "experience-r05-e9", "hermuz-e9-eligibility-rule", "thoth-eligibility-study", "reviews-cross-lane")
wrong = []
with tempfile.TemporaryDirectory() as tmp:
    for d in KEEP:
        shutil.copytree(REPO / d, Path(tmp) / d, ignore=shutil.ignore_patterns("__pycache__"))
    f = Path(tmp) / "experience-r05-e9/run_e9.py"
    for name, (a, b) in arms.items():
        assert name == "control" or src.count(a) == 1, (name, src.count(a))
        f.write_text(src.replace(a, b) if a else src, "utf-8")
        p = subprocess.run([sys.executable, "-I", "-B", str(f.parent / "test_gate.py")], capture_output=True, text=True)
        named = [l.split("  ")[0] for l in p.stdout.splitlines() if "BAD got=" in l]
        # an edit may also stop the test itself at its own assert on the task number; that is a named stop, shown as such
        stop = "the check must leave the task as it was" in p.stderr
        print(name, "| exit", p.returncode, "|", named[:2] or (["ASSERT the task was left changed"] if stop else p.stderr.strip().splitlines()[-1:]))
        if (p.returncode, bool(named) or stop) != ((0, False) if name == "control" else (1, True)):
            wrong.append(name)
print("UNEXPECTED %d: %s" % (len(wrong), wrong) if wrong else "AS EXPECTED: the control is green and %d edits each fail by a named check" % (len(arms) - 1))
sys.exit(1 if wrong else 0)
