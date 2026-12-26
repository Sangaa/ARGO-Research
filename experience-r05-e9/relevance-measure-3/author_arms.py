"""Single-edit arms on measure3.py: each must turn test_measure3.py red by a FAIL line, and the control must stay green.
Exit 1 if the control fails, an edit survives, or the test stops without a named check (Codex, #891).
usage: python3 -I -B author_arms.py <throwaway copy of this repo>
"""
import subprocess, sys
from pathlib import Path
f = Path(sys.argv[1]) / "experience-r05-e9/relevance-measure-3/measure3.py"; src = f.read_text("utf-8")
arms = {
    "control": ("", ""),
    "an unanswered finding counts": ('or c["id"] not in replies\n', 'or replies.setdefault(c["id"], []) is None\n'),
    "the reviewer answers itself": ('if c.get("in_reply_to_id") and not c["user"]["login"].startswith("chatgpt-codex"):', 'if c.get("in_reply_to_id"):'),
    "two cases a PR": (" or pr in used", ""),
    "documents count": ("not c[\"path\"].endswith((\".py\", \".sh\")) or ", ""),
    "this engine's own work counts": ('ENGINE_RE.search(c["path"]) or ', ""),
    "an unmerged PR counts": ('not prs.get(pr, {}).get("merged") or ', ""),
    "the writer's own PRs count": ("in (WRITER, READER)):", "in (READER,)):"),
    "the reader's own PRs count": ("in (WRITER, READER)):", "in (WRITER,)):"),
    "no window start": ('not SINCE <= c["created_at"] < UNTIL', 'not c["created_at"] < UNTIL'),
    "no window end": ('not SINCE <= c["created_at"] < UNTIL', 'not SINCE <= c["created_at"]'),
    "any number in the answer is a PR": ('if prs.get(n, {}).get("merged")}', "}"),
    "a short sample is returned": ("if len(out) < QUESTIONS:", "if False:"),
    "the cases are not pinned": ("if R.sha(raw) != CASES_SHA256:", "if False:"),
    "a cause of any length": ("not 8 <= len(cause.split()) <= 30", "False"),
    "a cause may name a tool": ('r"[`#_/]|', 'r"[`#/]|'),
    "a cause may be Arabic": (r'r"[^\x00-\x7f]"', 'r"(?!)"'),
    "two causes for one case": (" or int(num) in out:", ":"),
    "fifteen causes": ("if sorted(out) != list(range(1, QUESTIONS + 1)):", "if False:"),
    "own file is read": ('[re.escape(Path(case["path"]).stem)] + ', ""),
    "own PRs are read": ('for n in case["own_prs"]]', "for n in []]"),
    "a longer PR number is ours": (r'[r"#%s\b" % n', '[r"#%s" % n'),
    "the writer's cards are read": (r'r"\b(%s|%s)\b" % (WRITER, READER)', r'r"\b(%s|%s)\b" % (READER, READER)'),
    "the reader's cards are read": (r'r"\b(%s|%s)\b" % (WRITER, READER)', r'r"\b(%s|%s)\b" % (WRITER, WRITER)'),
    "the reader's name is shown": ("\n              or READER_RE.search(M.shown(engine.texts[c]))}", "}"),
    "a passed-over choice counts": ("bool(selected) and selected not in passed", "bool(selected)"),
    "the choice need not come first": ("if counts and selected != elig[0]:", "if False:"),
    "the gate counts every choice": ('most = sum(p["counts"] for p in got)', 'most = sum(bool(p["selected"]) for p in got)'),
    "the gate asks for six": ("return most >= M.NEED, [", "return most > M.NEED, ["),
    "build ignores the gate": ("        if not ok:\n", "        if False:\n"),
    "build needs no acceptance": ('if a.mode == "build" and not', "if False and not"),
    "the packet shows the cause": ('"**%s**" % case["title"]', '"**%s**" % causes[i]'),
    "the scale is left out": ("*SCALE, ", ""),
    "the scale differs from the plan": ("subject is not enough.", "subject is enough."),
    "the same incident counts": ('"NOT_RELEVANT" if l in same else w', "w"),
    "the earlier packets still count": ('("without_earlier_packets", old)', '("without_earlier_packets", ())'),
    "a mark in another place is lost": ("if re.search(loose, rest, re.I):", "if False:"),
    "a mark in small letters is lost": ("if re.search(loose, rest, re.I):", "if re.search(loose, rest):"),
    "a mark with a hyphen is lost": (r'r"same[\W_]*incident"', 'r"same_incident"'),
    "the other mark in another place is lost": (r'r"knew[\W_]*card"', 'r"(?!)"'),
    "the known cards still count": ('("without_known_cards", known)', '("without_known_cards", ())'),
    "the known cards change the route": ('"NOT_RELEVANT" if l in same else w', '"NOT_RELEVANT" if l in same or l in known else w'),
    "the command forgets the known cards": (', read_marks(reading)[1]["KNEW_CARD"])', ")"),
    "the packet leaves the second mark out": ("write `KNEW_CARD` in the same place", "say so"),
    "the packet leaves the PR open to the reader": ("open the finding's PR or its thread, `key.json`", "open `key.json`"),
    "the packet is silent on a mark said in words": ("words in a reason, in any language, are not a mark. ", ""),
    "the scale asks about a repair the packet does not show": ("and the repair it calls for are", "and its repair are"),
    "only the first packet is left out": ('EARLIER_KEYS = ("relevance-measure", "relevance-measure-2")', 'EARLIER_KEYS = ("relevance-measure",)'),
    "distinct counts places": ('len({c["id"] for l, c in pool(k)', 'len({l for l, c in pool(k)'),
}
wrong = []
for n, (a, b) in arms.items():
    assert n == "control" or src.count(a) == 1, (n, src.count(a))
    f.write_text(src.replace(a, b) if a else src, "utf-8")
    p = subprocess.run([sys.executable, "-I", "-B", str(f.parent / "test_measure3.py")], capture_output=True, text=True)
    named = [l[5:75] for l in p.stdout.splitlines() if l.startswith("FAIL ") and "  got " in l]
    print(n, "| exit", p.returncode, "|", named[:2], p.stderr.strip().splitlines()[-1:])
    if (p.returncode, bool(named)) != ((0, False) if n == "control" else (1, True)) or (n == "control" and p.stdout.splitlines()[-1:] != ["PASS"]):
        wrong.append(n)
f.write_text(src, "utf-8")
print("UNEXPECTED %d: %s" % (len(wrong), wrong) if wrong else "AS EXPECTED: the control is green and %d edits each fail by a named check" % (len(arms) - 1))
sys.exit(1 if wrong else 0)
