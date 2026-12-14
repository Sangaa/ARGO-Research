"""Controls for tools/unfailable_assertions.py.

The first round of this detector passed its own controls and then produced 152
flags on real repository code, of which the sampled ones were all false
positives: it treated a label string in args[0] as a constant-true condition,
and flagged the `assert False, "..."` unreachable fail-marker idiom. The
controls below include those real-code shapes, so the suite tests the detector
against code it did not write.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.unfailable_assertions import scan_file  # noqa: E402


def scan(src):
    fd, path = tempfile.mkstemp(suffix=".py")
    try:
        with os.fdopen(fd, "w") as fh:
            fh.write(src)
        return [(cls, why) for _, cls, why in
                [(ln, c, w) for ln, c, w in scan_file(path)]]
    finally:
        os.unlink(path)


class MustFlag(unittest.TestCase):
    def test_constant_true_argument(self):
        self.assertEqual([c for c, _ in scan("check(True)\n")], ["U1"])

    def test_or_constant_true(self):
        self.assertEqual([c for c, _ in scan("x=1\nassert x == 2 or True\n")], ["U2"])

    def test_and_constant_false(self):
        self.assertEqual([c for c, _ in scan("x=1\nassert x == 1 and False\n")], ["U3"])

    def test_literal_comparison(self):
        self.assertEqual([c for c, _ in scan("assert 1 == 1\n")], ["U4"])

    def test_the_two_defects_an_external_reviewer_found(self):
        src = ("def check(c, l='', d=''): pass\n"
               "def f(v): return v\n"
               "check(f((1,0)) == (0,0) or True, 'reduction')\n"
               "check(True, 'the envelope holds', 'EVIDENCE ONLY')\n")
        self.assertEqual(sorted(c for c, _ in scan(src)), ["U1", "U2"])


class MustNotFlag(unittest.TestCase):
    def test_label_first_api_with_a_real_condition(self):
        # the first round's main false positive
        self.assertEqual(scan("def check(l,c): pass\nx=1\ny=1\ncheck('label', x == y)\n"), [])

    def test_label_first_api_with_a_compound_condition(self):
        self.assertEqual(
            scan("def check(l,c): pass\nx=1\ny=1\ncheck('l', x == y and y > 0)\n"), [])

    def test_unreachable_fail_marker_idiom(self):
        src = ("def g(): pass\n"
               "try:\n    g()\nexcept ValueError:\n    pass\n"
               "else:\n    assert False, 'must have been rejected'\n")
        self.assertEqual(scan(src), [])

    def test_test_data_fed_to_a_checker(self):
        # c.check("a", True) is a fixture, not an assertion
        self.assertEqual(scan("class C:\n    def check(self,a,b): pass\n"
                              "C().check('a', True)\n"), [])

    def test_real_conditions_are_silent(self):
        self.assertEqual(scan("x=2\ny=2\nassert x == y\nassert x > 0 or y > 0\n"), [])

    def test_numerically_labelled_api_with_a_real_condition(self):
        # check(1, cond) -- args[0] is a numeric label, not the condition. Found
        # by mutation testing: without the "no argument carries state" guard this
        # shape is flagged, and no earlier control exercised it.
        self.assertEqual(scan("def check(n,c): pass\nx=1\ny=1\ncheck(1, x == y)\n"), [])

    def test_a_variable_is_not_a_literal(self):
        self.assertEqual(scan("def check(c): pass\nflag = bool(2)\ncheck(flag)\n"), [])


class Reporting(unittest.TestCase):
    def test_one_report_per_line_and_class(self):
        # ast.walk reaches an assert-of-a-call twice; the first round double-counted
        self.assertEqual(len(scan("def check(c): pass\nassert check(True)\n")), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
