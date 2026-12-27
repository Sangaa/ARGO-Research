#!/usr/bin/env python3
"""
Pins tools/hardcoded_clone_path.py (gap S4, SEMER KOP #959 8116897242), then runs it on this change.

Arms on text: what must fail (a literal, an argv default, an f-string, a shell assignment) and what must
pass (a comment, a docstring, a marked line, a root from __file__). Arms on a throwaway git repository:
an added literal fails, a frozen old literal left alone passes, moving an old literal passes, an
unresolvable base fails. The last test runs the gate itself on this repository's change range, so a
change that adds a literal path fails this module and the `tests` step.
"""
import os, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import hardcoded_clone_path as h  # noqa: E402

CLONE = "/home/claude/" + "argo-research"   # clone-path: not a path (test input)


class Text(unittest.TestCase):

    def py(self, src):
        return [n for n, _ in h.flagged("x.py", src)]

    def sh(self, src):
        return [n for n, _ in h.flagged("x.sh", src)]

    def test_a_literal_fails(self):
        self.assertEqual(self.py('R = "%s"\n' % CLONE), [1])

    def test_an_argv_default_fails(self):
        self.assertEqual(self.py('import sys\nR = sys.argv[1] if len(sys.argv) > 1 else "%s"\n' % CLONE), [2])

    def test_root_home_fails(self):
        self.assertEqual(self.py('P = "/root/.cache/x"\n'), [1])  # clone-path: not a path (test input)

    def test_an_fstring_fails(self):
        self.assertEqual(self.py('n = "a"\nP = f"%s/{n}"\n' % CLONE), [2])

    def test_a_comment_passes(self):
        self.assertEqual(self.py('# was %s\nR = 1\n' % CLONE), [])

    def test_a_docstring_passes(self):
        self.assertEqual(self.py('"""The old root was %s."""\ndef f():\n    """Not %s."""\n    return 1\n' % (CLONE, CLONE)), [])

    def test_a_string_statement_after_code_is_a_docstring_only_when_alone(self):
        self.assertEqual(self.py('x = 1\nR = ("%s")\n' % CLONE), [2])

    def test_the_marker_passes(self):
        self.assertEqual(self.py('ABS = r"(/home/claude/|/root/)"  # %s\n' % h.MARKER), [])  # clone-path: not a path (test input)

    def test_a_root_from_file_passes(self):
        self.assertEqual(self.py('import pathlib\nR = pathlib.Path(__file__).resolve().parent\n'), [])

    def test_the_marker_inside_a_python_string_does_not_exempt(self):
        # WASL, KOP #959 8117776761: the marker is a comment a reviewer sees, not any text on the line.
        self.assertEqual(self.py('R = "%s"; print("%s")\n' % (CLONE, h.MARKER)), [1])

    def test_the_marker_inside_a_shell_string_does_not_exempt(self):
        self.assertEqual(self.sh('R="%s"; echo "%s"\n' % (CLONE, h.MARKER)), [1])

    def test_the_marker_in_a_shell_comment_exempts(self):
        self.assertEqual(self.sh('R="%s"  # %s\n' % (CLONE, h.MARKER)), [])

    def test_a_hash_inside_shell_quotes_is_not_a_comment(self):
        self.assertEqual(self.sh("echo \"a #b\" %s\necho 'a #b' %s\necho a\\ \\#b %s\n" % (CLONE, CLONE, CLONE)), [1, 2, 3])

    def test_an_escaped_quote_opens_no_quote(self):
        # echo \" # old root ...: the quote is literal, so the # starts a real comment
        self.assertEqual(self.sh('echo \\" # %s\n' % CLONE), [])

    def test_a_hash_after_an_escaped_separator_is_not_a_comment(self):
        # Codex P2 on 2de07d3b: foo\\;# /root/x passes /root/x as an argument
        self.assertEqual(self.sh("printf x foo\\;# %s\nprintf x foo\\ # %s\n" % (CLONE, CLONE)), [1, 2])

    def test_a_hash_after_an_unescaped_separator_is_a_comment(self):
        self.assertEqual(self.sh("true;# %s\ntrue&&# %s\n" % (CLONE, CLONE)), [])

    def test_an_escaped_apostrophe_inside_ansi_c_quotes_does_not_close_them(self):
        # Codex P2 on 441c9843: $'it\\'s;#' /root/x passes /root/x as an argument
        self.assertEqual(self.sh("printf x $'it\\'s;#' %s\n" % CLONE), [1])

    def test_ansi_c_quotes_close_and_a_later_comment_counts(self):
        self.assertEqual(self.sh("printf x $'a\\tb' # %s\n" % CLONE), [])

    def test_a_nested_expansion_before_a_hash_fails_closed(self):
        # Codex P2 on 9b292609: "$(printf "%s;#" x)" /root/x passes /root/x as an argument
        self.assertEqual(self.sh('printf x "$(printf "%%s;#" x)" %s\necho `echo #` %s\necho ${A:-#} %s\n' % (CLONE, CLONE, CLONE)), [1, 2, 3])
        self.assertEqual(self.sh('X="$(date)" # %s %s\n' % (CLONE, h.MARKER)), [1])

    def test_a_plain_line_still_has_its_comment(self):
        self.assertEqual(self.sh('X="$Y" # %s\n' % CLONE), [])

    def test_a_hash_inside_a_word_is_not_a_comment(self):
        self.assertEqual(self.sh('echo a#b %s\n' % CLONE), [1])

    def test_an_unparseable_python_file_needs_the_marker_after_a_hash(self):
        bad = 'def f(:\n'
        self.assertEqual(self.py(bad + 'R = "%s"; x = "%s"\n' % (CLONE, h.MARKER)), [2])
        self.assertEqual(self.py(bad + 'R = "%s"  # %s\n' % (CLONE, h.MARKER)), [])

    def test_shell(self):
        self.assertEqual(self.sh('#!/bin/sh\n# R=%s\nR=%s\nX=1 # %s\n' % (CLONE, CLONE, CLONE)), [3])


class Range(unittest.TestCase):

    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.r = self.d.name
        for c in (["init", "-q", "-b", "main"], ["config", "user.email", "t@t"], ["config", "user.name", "t"]):
            subprocess.run(["git", *c], cwd=self.r, check=True)
        self.commit("old.py", 'R = "%s"\n' % CLONE)
        subprocess.run(["git", "branch", "base"], cwd=self.r, check=True)

    def tearDown(self):
        self.d.cleanup()

    def commit(self, name, text):
        pathlib.Path(self.r, name).write_text(text)
        subprocess.run(["git", "add", "-A"], cwd=self.r, check=True)
        subprocess.run(["git", "commit", "-q", "-m", name], cwd=self.r, check=True)

    def run_gate(self, base="base"):
        return h.main(["--repo", self.r, "--base", base])

    def test_an_added_literal_fails(self):
        self.commit("new.py", 'R = "%s"\n' % CLONE)
        self.assertEqual(self.run_gate(), 1)

    def test_an_added_literal_in_a_file_that_had_one_fails(self):
        self.commit("old.py", 'R = "%s"\nS = "/root/x"\n' % CLONE)  # clone-path: not a path (test input)
        self.assertEqual(self.run_gate(), 1)

    def test_an_old_literal_left_alone_passes(self):
        self.commit("other.py", "x = 1\n")
        self.assertEqual(self.run_gate(), 0)

    def test_an_edit_beside_an_old_literal_passes(self):
        self.commit("old.py", 'import sys\nR = "%s"\n' % CLONE)
        self.assertEqual(self.run_gate(), 0)

    def test_an_unresolvable_base_fails(self):
        self.assertEqual(self.run_gate("no-such-ref"), 1)


class ThisChange(unittest.TestCase):

    def test_this_change_adds_no_literal_clone_path(self):
        env = os.environ.get("GITHUB_BASE_REF")
        if env:
            subprocess.run(["git", "fetch", "-q", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (env, env)], cwd=ROOT)
        self.assertEqual(h.main(["--repo", str(ROOT)]), 0)


if __name__ == "__main__":
    unittest.main()
