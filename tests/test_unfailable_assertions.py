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


REAL = "def check(c, l='', d=''):\n    assert c, l\n"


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
        self.assertEqual([c for c, _ in scan("%scheck(True)\n" % REAL)], ["U1"])

    def test_or_constant_true(self):
        self.assertEqual([c for c, _ in scan("x=1\nassert x == 2 or True\n")], ["U2"])

    def test_and_constant_false(self):
        self.assertEqual([c for c, _ in scan("x=1\nassert x == 1 and False\n")], ["U3"])

    def test_literal_comparison(self):
        self.assertEqual([c for c, _ in scan("assert 1 == 1\n")], ["U4"])

    def test_the_two_defects_an_external_reviewer_found(self):
        src = (REAL +
               "def f(v): return v\n"
               "check(f((1,0)) == (0,0) or True, 'reduction')\n"
               "check(True, 'the envelope holds', 'EVIDENCE ONLY')\n")
        self.assertEqual(sorted(c for c, _ in scan(src)), ["U1", "U2"])


    def test_helper_that_swallows_its_condition(self):
        # requested by the external reviewer: a test that hides its failure
        # inside a helper function
        src = ("def check(cond, label=''):\n    pass\n"
               "x = 1\ncheck(x == 2, 'swallowed')\n")
        self.assertEqual([c for c, _ in scan(src)], ["U5"])

    def test_helper_that_ignores_its_condition_under_self(self):
        src = ("class C:\n    def check(self, cond, label=''):\n        return\n")
        self.assertEqual([c for c, _ in scan(src)], ["U5"])


class MustNotFlag(unittest.TestCase):
    def test_helper_that_actually_reports(self):
        src = ("def check(cond, label=''):\n"
               "    print(('PASS ' if cond else 'FAIL ') + label)\n"
               "    if not cond:\n        raise AssertionError(label)\n")
        self.assertEqual(scan(src), [])

    def test_label_first_api_with_a_real_condition(self):
        # the first round's main false positive
        self.assertEqual(scan("def check(l,c):\n    assert c, l\nx=1\ny=1\ncheck('label', x == y)\n"), [])

    def test_label_first_api_with_a_compound_condition(self):
        self.assertEqual(
            scan("def check(l,c):\n    assert c, l\nx=1\ny=1\ncheck('l', x == y and y > 0)\n"), [])

    def test_unreachable_fail_marker_idiom(self):
        src = ("def g(): pass\n"
               "try:\n    g()\nexcept ValueError:\n    pass\n"
               "else:\n    assert False, 'must have been rejected'\n")
        self.assertEqual(scan(src), [])

    def test_test_data_fed_to_a_checker(self):
        # c.check("a", True) is a fixture, not an assertion
        self.assertEqual(scan("class C:\n    def check(self,a,b):\n        assert b, a\n"
                              "C().check('a', True)\n"), [])

    def test_real_conditions_are_silent(self):
        self.assertEqual(scan("x=2\ny=2\nassert x == y\nassert x > 0 or y > 0\n"), [])

    def test_numerically_labelled_api_with_a_real_condition(self):
        # check(1, cond) -- args[0] is a numeric label, not the condition. Found
        # by mutation testing: without the "no argument carries state" guard this
        # shape is flagged, and no earlier control exercised it.
        self.assertEqual(scan("def check(n,c):\n    assert c, n\nx=1\ny=1\ncheck(1, x == y)\n"), [])

    def test_a_variable_is_not_a_literal(self):
        self.assertEqual(scan("def check(c):\n    assert c\nflag = bool(2)\ncheck(flag)\n"), [])


class FoldsToAConstant(unittest.TestCase):
    """U6. Every case here passed version 2 of the detector untouched, while it
    reported zero flags over 1,034 files. They were found by attacking the
    detector, not by scanning code with it -- which is the reviewer's point about
    counting flags instead of measuring detection power, demonstrated on myself.
    """

    def test_negation_of_a_literal(self):
        self.assertEqual([c for c, _ in scan("assert not False\n")], ["U6"])

    def test_truthy_string_asserted(self):
        self.assertEqual([c for c, _ in scan("assert 'a message'\n")], ["U6"])

    def test_truthy_list_literal(self):
        self.assertEqual([c for c, _ in scan("assert [1]\n")], ["U6"])

    def test_truthy_tuple_literal(self):
        self.assertEqual([c for c, _ in scan("assert (1, 2)\n")], ["U6"])

    def test_wrapped_in_a_foldable_call(self):
        self.assertEqual([c for c, _ in scan("assert bool(True)\n")], ["U6"])

    def test_conditional_expression_with_a_constant_test(self):
        self.assertEqual(
            [c for c, _ in scan("x=1\nassert x == 2 if False else True\n")], ["U6"])

    def test_negation_through_a_helper(self):
        self.assertEqual(
            [c for c, _ in scan(REAL + "check(not False, 'label')\n")], ["U6"])

    def test_a_folded_falsehood_is_reported_as_always_failing(self):
        cs = scan("assert not True\n")
        self.assertEqual([c for c, _ in cs], ["U6"])
        self.assertIn("always fails", cs[0][1])


class FoldingMustNotOverreach(unittest.TestCase):
    def test_length_of_a_variable(self):
        self.assertEqual(scan("items = []\nassert len(items) > 0\n"), [])

    def test_negation_of_a_variable(self):
        self.assertEqual(scan("flag = False\nassert not flag\n"), [])

    def test_conditional_expression_on_program_state(self):
        self.assertEqual(scan("x=1\ny=2\nassert x if y else x == y\n"), [])

    def test_label_first_call_is_not_folded(self):
        self.assertEqual(scan(REAL + "x=1\ny=1\ncheck('label', x == y)\n"), [])

    def test_numeric_label_is_not_folded(self):
        self.assertEqual(
            scan("def check(n,c):\n    assert c, n\nx=1\ncheck(1, x == 1)\n"), [])

    def test_fail_marker_idiom_through_a_helper(self):
        # Measured false positive, 2026-12-15, caught by the gate step before
        # it merged: this seat's own test_sufficiency.py:250 calls
        # check(False, "the API should have refused") after a call expected to
        # raise. A constant-false condition fails loudly; only silence hides.
        self.assertEqual(
            scan(REAL + "def f(): pass\ntry:\n    f()\nexcept ValueError:\n"
                        "    pass\nelse:\n    check(False, 'should have refused')\n"), [])

    def test_container_literal_passed_to_a_fixture_is_test_input(self):
        # Measured false positive, 2026-12-15: the gate step caught this shape
        # in tests/test_session_cycle_guard.py before it merged, where
        # self.check([{...}]) runs the tool under test and the list is its
        # input, not a condition. A container literal in a call is data.
        src = ("class C:\n"
               "    def check(self, data):\n"
               "        return len(data)\n"
               "C().check([{'seq': 0, 'kind': 'report'}])\n")
        self.assertEqual(scan(src), [])

    def test_container_literal_in_a_bare_assert_is_still_flagged(self):
        # the exclusion above is for calls only; `assert [1]` has no label slot
        self.assertEqual([c for c, _ in scan("assert [1]\n")], ["U6"])

    def test_unfoldable_call_is_left_alone(self):
        self.assertEqual(scan("def g(): return True\nassert g()\n"), [])


class KnownGaps(unittest.TestCase):
    """What this detector cannot see, bound by a test instead of by prose.

    The external reviewer's point: counting flags measures output, not detection
    power. These assert ZERO flags on genuinely defective code, so the gap is a
    recorded fact rather than a claim, and the day it closes a test turns red.
    """

    def test_gap_helper_reads_the_condition_but_discards_the_verdict(self):
        src = ("def check(cond, label=''):\n"
               "    verdict = 'PASS' if cond else 'FAIL'\n"   # computed, never used
               "x = 1\ncheck(x == 2, 'lost')\n")
        self.assertEqual(scan(src), [], "NOT DETECTED -- known gap")

    def test_gap_a_test_that_runs_and_asserts_the_wrong_thing(self):
        # the larger problem, and the one the reviewer actually exposed by hand
        src = ("def check(c, l=''):\n    assert c, l\n"
               "def f():\n    return (-1, 0, 1, 0)\n"
               "check(len(f()) == 4, 'wrong property asserted')\n")
        self.assertEqual(scan(src), [], "NOT DETECTED -- known gap")

    def test_gap_failure_swallowed_by_a_bare_except(self):
        src = ("def check(c, l=''):\n"
               "    try:\n        assert c, l\n    except Exception:\n        pass\n"
               "a = 1\nb = 2\ncheck(a == b, 'swallowed by except')\n")
        self.assertEqual(scan(src), [], "NOT DETECTED -- known gap")


class Reporting(unittest.TestCase):
    def test_one_report_per_line_and_class(self):
        # ast.walk reaches an assert-of-a-call twice; the first round double-counted
        self.assertEqual(len(scan("def check(c):\n    return bool(c)\nassert check(True)\n")), 1)


SAY = ("F = []\n"
       "def say(ok, label, detail=''):\n"
       "    print(('PASS ' if ok else 'FAIL ') + label + detail)\n"
       "    if not ok:\n        F.append(label)\n")


class U8VerdictHelpers(unittest.TestCase):
    """A project's OWN verdict helper, recognised structurally rather than by name.

    This class exists because this seat shipped the shape it describes, in a review
    certificate, on 2026-12-15, and the detector scanned that file and flagged zero:
    `say` is not in ASSERT_NAMES, and U1 excuses a constant first argument whenever
    any other argument carries state -- which is every `say(True, label, detail)`.
    """

    def test_flags_a_constant_true_verdict_to_an_own_helper(self):
        got = scan(SAY + "n = 3\nsay(True, 'measured', '%d of 3' % n)\n")
        self.assertEqual([c for c, _m in got], ["U8"])

    def test_flags_a_folded_true_verdict(self):
        got = scan(SAY + "say(not False, 'folded', '')\n")
        self.assertEqual([c for c, _m in got], ["U8"])

    def test_flags_the_guard_then_record_idiom(self):
        """The guard checks it; the printed row still claims a PASS it does not test."""
        src = SAY + ("x = 1\nif x != 1:\n    raise SystemExit(2)\n"
                     "say(True, 'x is 1', 'x=%d' % x)\n")
        self.assertEqual([c for c, _m in scan(src)], ["U8"])

    def test_does_not_flag_a_real_condition(self):
        self.assertEqual(scan(SAY + "x = 1\ny = 2\nsay(x == y, 'equal', '')\n"), [])

    def test_does_not_flag_the_fail_marker_idiom(self):
        self.assertEqual(scan(SAY + "say(False, 'unreachable', '')\n"), [])

    def test_does_not_flag_a_verbosity_flag(self):
        """It branches on its first parameter and prints, but has no failure path."""
        src = "def emit(verbose, msg):\n    if verbose:\n        print(msg)\nemit(True, 'hi')\n"
        self.assertEqual(scan(src), [])

    def test_does_not_treat_a_truthy_string_as_a_verdict(self):
        """The measured reason U8 tests identity against True: the loose version
        produced 116 flags over this repository and only 4 were real."""
        src = ("T = {}\n"
               "def feature_score(name, value):\n"
               "    if name not in T:\n        raise KeyError(name)\n    return value\n"
               "feature_score('fx_basis', 1.0)\n")
        self.assertEqual(scan(src), [])

    def test_does_not_treat_a_truthy_int_as_a_verdict(self):
        src = ("F = []\n"
               "def solutions(D, limit):\n"
               "    if D < 0:\n        F.append(D)\n    return limit\n"
               "solutions(1, 10)\n")
        self.assertEqual(scan(src), [])

    def test_does_not_double_report_a_line_U1_already_named(self):
        """`check` is in ASSERT_NAMES and is also a verdict helper by shape."""
        src = ("def check(c, l=''):\n    assert c, l\ncheck(True, 'x')\n")
        self.assertEqual(len(scan(src)), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
