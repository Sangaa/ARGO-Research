"""Single-edit arms on measure2.py: each must turn test_measure2.py red, and the control must stay green.
usage: python3 -I -B author_arms.py <throwaway copy of this repo> <ARGO-Library clone holding LIB_SHA>
"""
import subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]); f = root / "experience-r05-e9/relevance-measure-2/measure2.py"; src = f.read_text("utf-8")
arms = {
    "control": ("", ""),
    "a PR not on main counts": ("if merged(n)}", "}"),
    "a PR already cited counts": ("prs(new) - prs(old)", "prs(new)"),
    "append-only rows count": ("if not gone or not had", "if not had"),
    "links keep targets": ('r"\\1", s)', 'r"\\1 \\2", s) if 0 else s'),
    "dedupe needs all PRs, not one": ('if not set(c["main_had"]) & have:', 'if not set(c["main_had"]) <= have:'),
    "no dedupe": ('if not set(c["main_had"]) & have:', "if True:"),
    "own ignores PRs": ('for n in case["named_prs"]]', "for n in []]"),
    "own folder is a prefix": ('+ r"(?![\\w-])"', '+ r""'),
    "reader's name shown": ("or not named(c))]", "or True)]"),
    "engine's choice dropped too": ("(c == selected or not named(c))", "(not named(c))"),
    "control card may name the reader": ("if not wrote(c) and not named(c)]", "if not wrote(c)]"),
    "cards the reader wrote are read": ("and not wrote(c)\n", "\n"),
    "cards about E9 are read": ("not R.SELFREF_RE.search(text[c].lower())", "True"),
    "choice need not come first": ("if selected and selected not in owned and selected not in elig[:1]:", "if False:"),
    "accept check off": ('if a.mode == "build" and not', "if False and not"),
    "nearness counts NOT_RELEVANT": ('and "PARTIAL" in g', "and True"),
    "nearness of A ignores the choice": ('if name != "A" or q["engine_selected_e1"]', "if True"),
    "distinct counts places": ('len({c["id"] for', 'len({l for'),
    "s counts cards the engine did not choose": ('cards(("E1",), [q for q in key if q["engine_selected_e1"]])', 'cards(("E1",), key)'),
    "another repository's numbers count": (" - foreign\n", "\n"),
    "a later bare mention counts": ("return set(re.findall(num, text)) - foreign", 'return set(re.findall(num, FOREIGN_RE.sub(" ", text)))'),
    "a number no merge carries is named (HERMUZ)": ('if is_merged(n, landed)), key=int)', "if True), key=int)"),
    "seen cards still count": ('"NOT_RELEVANT" if l in old else w(l)', "w(l)"),
    "the first key is not pinned": ("if R.sha(raw) != FIRST_KEY_SHA256:", "if False:"),
    "the ceiling is the count again": ('count(lambda l: "RELEVANT")', "count(words.get)"),
    "main hands score() no seen cards (HERMUZ)": ("first_packet_ids()), indent=1", "set()), indent=1"),
    "the ceiling counts only PARTIAL and RELEVANT (HERMUZ)": ('count(lambda l: "RELEVANT")', 'count(lambda l: "NOT_RELEVANT" if words[l] == "NOT_RELEVANT" else "RELEVANT")'),
    "the early ceiling counts seen cards": ("any(c not in seen for c in cards)", "bool(cards)"),
    "the early ceiling of s counts the case's own card": ('if p["selected"] and not p["selected_is_own_tool"]),\n            sum(fresh', 'if p["selected"]),\n            sum(fresh'),
    "the packet leaves the scale out": ("*SCALE, ", ""),
    "the scale differs from the plan": ("Being about the line's subject is not enough.", "Being about the line's subject is enough."),
    "the sample is one short (HERMUZ)": ("dedupe(out)[:QUESTIONS]", "dedupe(out)[:QUESTIONS - 1]"),
    "a short sample is returned": ("if len(sample) != QUESTIONS:", "if False:"),
    "a shallow clone is read": ('if git("rev-parse", "--is-shallow-repository").strip() != "false":', "if False:"),
    "only the first foreign number is dropped": ('(?:(?:[\\s,/&`]|and\\b|\\b[0-9a-f]{7,40}\\b)*#\\d+)*", re.I)', '", re.I)'),
}
for n, (a, b) in arms.items():
    assert n == "control" or src.count(a) == 1, (n, src.count(a))
    f.write_text(src.replace(a, b) if a else src, "utf-8")
    p = subprocess.run([sys.executable, "-I", "-B", str(f.parent / "test_measure2.py"), "--library", sys.argv[2]], capture_output=True, text=True)
    print(n, "| exit", p.returncode, "|", [l[5:75] for l in p.stdout.splitlines() if l.startswith("FAIL")], p.stderr.strip().splitlines()[-1:])
f.write_text(src, "utf-8")
