#!/usr/bin/env python3
"""
The README of tools/ci_parity lists every CI_PARITY= line the tool can print; this test fails when the two disagree.

WHY. Between 2026-12-18 and 2027-01-01 HERMUZ changed the tool's exits and its docstring three times and forgot the
README each time: it said "four cases" and listed five, and lacked the shallow refusal, the tool-error KIND and
--help (fixed by hand in Research #1109). HERMUZ-ChatGPT (KOP #1324 8288630128) proposed the shape: one source of
truth in the code, the README as its human face, a small agreement check in the tests, no doc generator. He pinned
the three codes; this pins the lines, because the codes never drifted and the list of reasons did.

WHAT. Every string literal in run_workflow_steps.py that starts with "CI_PARITY=" (plain, implicitly joined,
"%"-formatted or an f-string) is read with ast, cut at the first value filled in ("%s" or "{"), and compared as a
set with the backticked lines between the CI_PARITY-LINES markers of the README. Each README line also names an exit
code, which must match its verdict (PARITY 0, NEW_FAILURE 1, UNVERIFIED 2); the behaviour tests (controls.py,
tests/test_ci_parity_*.py) prove each path really exits so.

LIMIT (measured 2027-01-02, HERMUZ-ChatGPT's reading on KOP #1324 8290894154). The walk reads literals, not what the
program builds at run time. A line whose prefix is split across literals ("CI_" + "PARITY=...") is NOT seen, and the
test passes with it missing from the README; test_known_blind_spot pins that. A prefix kept in a variable or a
.format() template is seen, but as the bare or unfilled literal, so it fails loudly rather than silently. No emit in
the tool is split today. Keep every emit a single literal that starts with CI_PARITY=; do not build a data-flow reader.

Arms, each must change the verdict: a README line removed; a stale README line added; a new emit site added to the
source; an exit code in the README changed. The base must agree (PASS), so the arms are not red for another reason.
"""
import ast, pathlib, re, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "ci_parity" / "run_workflow_steps.py"
README = ROOT / "tools" / "ci_parity" / "README.md"
CODES = {"PARITY": 0, "NEW_FAILURE": 1, "UNVERIFIED": 2}
BLOCK = re.compile(r"<!-- CI_PARITY-LINES:BEGIN -->\n(.*?)<!-- CI_PARITY-LINES:END -->", re.S)
ITEM = re.compile(r"^- exit `(\d)` · `(CI_PARITY=[^`]*)`", re.M)


def source_lines(src):
    """Every CI_PARITY= literal the source can print, cut at the first filled-in value.

    ast.walk also visits the constant pieces of an f-string, and implicitly joined literals arrive as one constant,
    so a plain Constant walk sees every literal form; "%" formats are cut at "%s", f-strings at their first value.
    A prefix split by "+" across literals is not a literal form and is not seen (see LIMIT above).
    Docstrings that mention the line contain a newline or do not start with it, and are skipped."""
    found = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            text = node.value.split("%s")[0]
            if text.startswith("CI_PARITY=") and "\n" not in text:
                found.add(text)
    return found


def readme_lines(doc):
    """(line -> exit code) between the markers; None when the markers are missing."""
    m = BLOCK.search(doc)
    if not m:
        return None
    return {line: int(code) for code, line in ITEM.findall(m.group(1))}


def verdict(src, doc):
    """'PASS' or a reason the README and the source disagree."""
    have, said = source_lines(src), readme_lines(doc)
    if said is None:
        return "README has no CI_PARITY-LINES block"
    if not have:
        return "no CI_PARITY= literal found in the source"
    missing, stale = have - set(said), set(said) - have
    if missing:
        return "in the source, not in the README: %s" % sorted(missing)
    if stale:
        return "in the README, not in the source: %s" % sorted(stale)
    wrong = [l for l, c in said.items() if CODES.get(l[len("CI_PARITY="):].split(" ")[0]) != c]
    if wrong:
        return "exit code does not match the verdict: %s" % wrong
    return "PASS"


class ReadmeLines(unittest.TestCase):
    def setUp(self):
        self.src = TOOL.read_text(encoding="utf-8")
        self.doc = README.read_text(encoding="utf-8")

    def test_readme_and_source_agree(self):
        self.assertEqual(verdict(self.src, self.doc), "PASS")
        self.assertGreaterEqual(len(source_lines(self.src)), 10)

    def test_each_drift_is_caught(self):
        said = readme_lines(self.doc)
        first = next(iter(said))
        item = next(l for l in self.doc.splitlines() if l.startswith("- exit `") and first in l)
        arms = {
            "README line removed": (self.src, self.doc.replace(item + "\n", "")),
            "stale README line": (self.src, self.doc.replace(
                "<!-- CI_PARITY-LINES:END -->", "- exit `2` · `CI_PARITY=UNVERIFIED (gone)` — x\n<!-- CI_PARITY-LINES:END -->")),
            "new emit in the source": (self.src + '\nprint("CI_PARITY=UNVERIFIED (a new reason)")\n', self.doc),
            "wrong exit code": (self.src, self.doc.replace("- exit `1` · `CI_PARITY=NEW_FAILURE`",
                                                           "- exit `2` · `CI_PARITY=NEW_FAILURE`")),
        }
        for name, (src, doc) in arms.items():
            self.assertTrue(src != self.src or doc != self.doc, "arm %r did not apply" % name)
            self.assertNotEqual(verdict(src, doc), "PASS", "arm %r was not caught" % name)

    def test_known_blind_spot(self):
        """The LIMIT in the module docstring, as a receipt: a "+"-split prefix passes unseen, the plain literal of the
        same line is caught (control). If the walk ever learns to fold "+", this fails: update the LIMIT with it."""
        split = self.src + '\nprint("CI_" + "PARITY=UNVERIFIED (a new reason)")\n'
        plain = self.src + '\nprint("CI_PARITY=UNVERIFIED (a new reason)")\n'
        self.assertEqual(verdict(split, self.doc), "PASS")
        self.assertNotEqual(verdict(plain, self.doc), "PASS")
        self.assertIn('"CI_" + "PARITY=...") is NOT seen', __doc__)


if __name__ == "__main__":
    unittest.main()
