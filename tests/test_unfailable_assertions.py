"""Controls for tools/unfailable_assertions.py.

The first round of this detector passed its own controls and then produced 152
flags on real repository code, of which the sampled ones were all false
positives: it treated a label string in args[0] as a constant-true condition,
and flagged the `assert False, "..."` unreachable fail-marker idiom. The
controls below include those real-code shapes, so the suite tests the detector
against code it did not write.
"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.unfailable_assertions import scan_file, _cannot_equal  # noqa: E402
import ast  # noqa: E402
import itertools  # noqa: E402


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


class MembershipFixedWhereBuilt(unittest.TestCase):
    """U7. The shape was found in use, not invented: horus_transfer_scope_r10.py:78
    asserts a key is absent from a one-key dict literal built two lines above, and
    labels it 'scoped cache aliases contracts' -- a claim the run never tests."""

    def test_tuple_key_differing_in_a_constant_position(self):
        src = ("def f(key):\n    scoped = {(key, 'stock-v1'): True}\n"
               "    assert (key, 'release-v1') not in scoped\n")
        self.assertEqual([c for c, _ in scan(src)], ["U7"])

    def test_constant_absent_from_a_set_literal(self):
        self.assertEqual([c for c, _ in scan("allowed = {'a', 'b'}\n"
                                            "assert 'c' not in allowed\n")], ["U7"])

    def test_empty_literal_container(self):
        self.assertEqual([c for c, _ in scan("seen = []\nassert 3 not in seen\n")], ["U7"])

    def test_through_an_assert_helper(self):
        src = REAL + "allowed = ('a', 'b')\ncheck('c' not in allowed, 'x')\n"
        self.assertEqual([c for c, _ in scan(src)], ["U7"])


class MembershipThatMustStaySilent(unittest.TestCase):
    def test_subject_is_program_state(self):
        self.assertEqual(scan("def f(x):\n    allowed = {'a', 'b'}\n"
                              "    assert x not in allowed\n"), [])

    def test_subject_may_equal_an_element(self):
        self.assertEqual(scan("def f(k):\n    d = {(k, 'a'): 1}\n"
                              "    assert (k, 'a') not in d\n"), [])

    def test_container_filled_by_a_method(self):
        self.assertEqual(scan("seen = []\nfor i in range(3):\n    seen.append(i)\n"
                              "assert 5 not in seen\n"), [])

    def test_container_filled_by_subscript(self):
        self.assertEqual(scan("d = {}\nd['a'] = 1\nassert 'b' not in d\n"), [])

    def test_container_handed_to_a_call(self):
        self.assertEqual(scan("def fill(c):\n    c['x'] = 1\nerrs = {}\nfill(errs)\n"
                              "assert 'x' not in errs\n"), [])

    def test_container_rebound(self):
        self.assertEqual(scan("allowed = {'a'}\nallowed = {'a', 'c'}\n"
                              "assert 'c' not in allowed\n"), [])

    def test_contents_unknown_through_a_spread(self):
        self.assertEqual(scan("def f(other):\n    d = {**other, 'a': 1}\n"
                              "    assert 'b' not in d\n"), [])

    def test_not_a_literal_container(self):
        self.assertEqual(scan("def f(src):\n    d = dict(src)\n"
                              "    assert 'b' not in d\n"), [])

    def test_the_in_direction_fails_loudly_and_is_not_reported(self):
        # U1/U3's asymmetry: a decidably false `in` assertion fails on every run,
        # and only an assertion that passes in silence can hide anything.
        self.assertEqual(scan("allowed = {'a', 'b'}\nassert 'c' in allowed\n"), [])

    def test_gap_membership_over_the_result_of_a_filtering_call(self):
        # horus_tag_retrieval_r12.py's removed-target control: phrase() drops the
        # subject before scoring, so `check(subject not in phrase(q, subject))`
        # cannot fail -- but deciding that needs the callee's body. U7 is
        # intraprocedural by design and does not claim this shape.
        src = ("def phrase(q, excluded=None):\n"
               "    return [k for k in ('a', 'b', 'c') if k != excluded]\n"
               "hits = phrase('q', 'a')\nassert 'a' not in hits\n")
        self.assertEqual(scan(src), [], "NOT DETECTED -- known gap, interprocedural")



class CannotEqualIsSound(unittest.TestCase):
    """U7 rests entirely on `_cannot_equal` never claiming a false proof. Its first
    version also answered True for differing constant TYPES, so `True`/`1`, `1`/`1.0`,
    `0`/`False` and `(1,'x')`/`(True,'x')` were called provably unequal although Python
    equality holds for all four -- which made the detector report `cannot fail` on an
    assertion that actually raises. Found at head 0526789c by HORUS's independent
    runtime check. The property below is the control that generalises past those four."""

    POOL = ["True", "False", "0", "1", "1.0", "0.0", "2", "-0.0", "'x'", "'1'",
            "b'x'", "None", "()", "(1,)", "(1, 'x')", "(True, 'x')", "(1.0, 'x')"]

    def test_a_claimed_proof_is_never_contradicted_by_python_equality(self):
        bad = []
        for left, right in itertools.product(self.POOL, repeat=2):
            claimed = _cannot_equal(ast.parse(left, mode="eval").body,
                                    ast.parse(right, mode="eval").body)
            if claimed and ast.literal_eval(left) == ast.literal_eval(right):
                bad.append((left, right))
        self.assertEqual(bad, [], "false proofs of inequality: %r" % (bad,))

    def test_the_four_cross_type_pairs_reported_by_horus(self):
        for left, right in (("True", "1"), ("1", "1.0"), ("0", "False"),
                            ("(1, 'x')", "(True, 'x')")):
            self.assertFalse(_cannot_equal(ast.parse(left, mode="eval").body,
                                           ast.parse(right, mode="eval").body),
                             "%s vs %s claimed as provably unequal" % (left, right))

    def test_genuinely_unequal_pairs_are_still_proved(self):
        for left, right in (("1", "2"), ("'a'", "'b'"), ("(1, 'x')", "(1, 'y')"),
                            ("None", "0"), ("b'x'", "'x'"), ("()", "(1,)")):
            self.assertTrue(_cannot_equal(ast.parse(left, mode="eval").body,
                                          ast.parse(right, mode="eval").body),
                            "%s vs %s not proved unequal" % (left, right))


    STARRED = [
        ("(*(1, 2),)", "(1, 2)"),          # starred subject, runtime arity 2
        ("(1, 2)", "(*(1, 2),)"),          # the same, sides reversed
        ("((*(1, 2),),)", "((1, 2),)"),    # nested: the unpacking is one level down
        ("(*(1,), 2)", "(1, 2)"),          # pins NOTHING: a one-item star shifts
                                           # nothing, so this answers False before
                                           # and after the repair. Kept under its
                                           # honest name rather than deleted
                                           # (ARGO-Library #150).
        ("(*(1, 2), 3, 4)", "(1, 2, *(3, 4))"),
                                           # equal AST arity on BOTH sides, runtime
                                           # tuples equal, and zip pairs 3 against 2
                                           # -- the only fixture here that pins the
                                           # POSITIONAL half of the guard. Supplied
                                           # by ARGO-Library #150 after the row
                                           # above was shown to pin nothing.
    ]

    def test_unpacking_forfeits_tuple_arity_and_position_reasoning(self):
        # AST arity is not runtime arity. SEMER, head 07f75f8c: reproduced as 3
        # false proofs of 7 here before repair, the nested one included -- which is
        # why the forfeit sits inside the recursive branch and not only at the top.
        for left, right in self.STARRED:
            self.assertFalse(
                _cannot_equal(ast.parse(left, mode="eval").body,
                              ast.parse(right, mode="eval").body),
                "%s vs %s claimed as provably unequal" % (left, right))
            # the fixture only has force if the two really are equal at run time
            self.assertEqual(eval(left), eval(right),  # noqa: S307 - fixed literals
                             "fixture does not actually compare equal")

    def test_the_end_to_end_starred_snippets_are_not_flagged(self):
        for left, right in self.STARRED:
            src = "seen = {%s}\nassert %s not in seen\n" % (right, left)
            self.assertEqual(scan(src), [], "starred shape called unfailable: %r" % src)
            self.assertFalse(_runs_clean(src), "fixture does not actually fail: %r" % src)

    def test_coverage_given_up_on_purpose_a_truly_unequal_starred_pair(self):
        # `(*(1, 2),)` really is unequal to `(9, 9)`, and the forfeit loses that
        # proof. Recorded as traded coverage, the same trade as every repair in
        # this class: a lost flag costs a finding, an inverted verdict costs trust.
        src = "seen = {(9, 9)}\nassert (*(1, 2),) not in seen\n"
        self.assertEqual(scan(src), [], "NOT DETECTED -- coverage traded for soundness")
        self.assertTrue(_runs_clean(src))

    def test_plain_tuple_reasoning_still_works(self):
        for left, right in (("(1, 'x')", "(1, 'y')"), ("(1,)", "(1, 2)")):
            self.assertTrue(_cannot_equal(ast.parse(left, mode="eval").body,
                                          ast.parse(right, mode="eval").body),
                            "%s vs %s no longer proved unequal" % (left, right))

    def test_the_end_to_end_false_positive_is_gone(self):
        # This assertion raises AssertionError when run; calling it unfailable
        # inverts the verdict, which is worse than missing it.
        self.assertEqual(scan("s = {(True, 'x')}\nassert (1, 'x') not in s\n"), [])



class AliasAndEscapeForfeitTheAnswer(unittest.TestCase):
    """U7's second inverted verdict. `_fixed_container` checked mutation of the
    asserted NAME, so `alias = seen; alias.append(3)` slipped past it -- nothing in
    that snippet touches `seen` after it is built, yet its contents change. Found at
    head 34a23b1c by SEMER's independent runtime check (FALSE_PROOFS 3 OF 6). The
    repair forfeits the answer on ANY read of the name other than the membership test
    itself, because a read is all an alias needs."""

    ALIASED = [
        "seen = []\nalias = seen\nalias.append(3)\nassert 3 not in seen\n",
        "d = {}\nalias = d\nalias['a'] = 1\nassert 'a' not in d\n",
        "s = {'b'}\nalias = s\nalias.add('a')\nassert 'a' not in s\n",
    ]

    def test_the_three_alias_snippets_reported_by_semer(self):
        for src in self.ALIASED:
            self.assertEqual(scan(src), [], "alias mutation called unfailable: %r" % src)

    def test_each_alias_snippet_really_does_raise(self):
        # The control that gives the three cases their force: if they passed at run
        # time, flagging them would merely be useless rather than wrong.
        for src in self.ALIASED:
            path = os.path.join(tempfile.mkdtemp(), "m.py")
            with open(path, "w") as fh:
                fh.write(src)
            rc = subprocess.run([sys.executable, "-I", "-B", path],
                                capture_output=True).returncode
            self.assertNotEqual(rc, 0, "snippet does not actually fail: %r" % src)

    def test_any_other_read_forfeits_the_answer(self):
        for tail in ("alias = s\n", "g(s)\n", "x = list(s)\n", "print(s)\n",
                     "y = [s]\n", "z = s or {}\n"):
            src = "s = {'b'}\n" + tail + "assert 'a' not in s\n"
            self.assertEqual(scan(src), [], "read did not forfeit: %r" % tail)

    def test_the_membership_test_itself_is_still_allowed_to_read_it(self):
        self.assertEqual([c for c, _ in scan("s = {'b'}\nassert 'a' not in s\n")], ["U7"])



def _runs_clean(src):
    """Execute a snippet and say whether it completes. A flag on a snippet that
    PASSES is merely useless; a flag on one that RAISES is an inverted verdict,
    and only execution tells the two apart."""
    path = os.path.join(tempfile.mkdtemp(), "m.py")
    with open(path, "w") as fh:
        fh.write(src)
    return subprocess.run([sys.executable, "-I", "-B", path],
                          capture_output=True).returncode == 0


class ContainerFixityMustSurviveReview(unittest.TestCase):
    """Three inverted verdicts were found in U7 by independent review before merge,
    each through a door the previous repair left open. Every fixture here is both
    scanned and executed, and the two controls at the end exist so that the
    inventory cannot pass by refusing everything.

      closure capture ....... CLAUDE #367, head f69a5df0
      same-scope rebinding .. HERMUZ, head f69a5df0
      aliasing .............. SEMER, head 34a23b1c (class above)
    """

    CLOSURE = [
        "seen = []\ndef add(x):\n    seen.append(x)\nadd(4)\nassert 4 not in seen\n",
        "scoped = {'a': 1}\ndef fill():\n    scoped['b'] = 2\nfill()\n"
        "assert 'b' not in scoped\n",
        "seen = []\npush = lambda x: seen.append(x)\npush(4)\nassert 4 not in seen\n",
    ]
    REBOUND = [
        "seen = []\nseen, extra = [4], None\nassert 4 not in seen\n",
        "seen = []\nif (seen := [4]):\n    pass\nassert 4 not in seen\n",
        "seen = []\nmatch [4]:\n    case seen:\n        pass\nassert 4 not in seen\n",
        "seen = []\nfor seen, extra in [([4], None)]:\n    pass\nassert 4 not in seen\n",
    ]

    def test_a_closure_that_fills_the_container_forfeits_the_answer(self):
        for src in self.CLOSURE:
            self.assertEqual(scan(src), [], "closure fill called unfailable: %r" % src)
            self.assertFalse(_runs_clean(src), "fixture does not actually fail: %r" % src)

    def test_rebinding_that_loads_nothing_forfeits_the_answer(self):
        for src in self.REBOUND:
            self.assertEqual(scan(src), [], "rebinding called unfailable: %r" % src)
            self.assertFalse(_runs_clean(src), "fixture does not actually fail: %r" % src)


    SHADOWED = [
        "seen = [4]\ndef f():\n    def g():\n        seen = []\n"
        "    assert 4 not in seen\nf()\n",
        "def outer():\n    seen = [4]\n    def f():\n        def g():\n"
        "            seen = []\n        assert 4 not in seen\n    f()\nouter()\n",
    ]

    def test_a_child_scopes_local_is_not_evidence_for_the_parents_free_variable(self):
        # HERMUZ, head 9fbbca27. Invalidation may read the whole subtree; origin
        # selection may not. The scope of observation is not the scope of authority
        # over state, and conflating them inverted the verdict twice.
        for src in self.SHADOWED:
            self.assertEqual(scan(src), [], "shadowed origin called unfailable: %r" % src)
            self.assertFalse(_runs_clean(src), "fixture does not actually fail: %r" % src)

    def test_coverage_given_up_on_purpose_a_free_variable_that_really_is_empty(self):
        # The same shape with the OUTER binding genuinely empty was correctly
        # flagged at 9fbbca27 and is no longer flagged: a free variable read from
        # an enclosing scope can no longer be resolved at all. Traded coverage.
        src = ("seen = []\ndef f():\n    def g():\n        seen = []\n"
               "    assert 4 not in seen\nf()\n")
        self.assertEqual(scan(src), [], "NOT DETECTED -- coverage traded for soundness")
        self.assertTrue(_runs_clean(src))

    def test_an_origin_in_the_assertions_own_scope_is_still_found(self):
        # The repair must not empty the class: a literal bound beside the assertion
        # is still resolved, inside a function as well as at module level.
        src = "def f():\n    scoped = {'a': 1}\n    assert 'b' not in scoped\nf()\n"
        self.assertEqual([c for c, _ in scan(src)], ["U7"])
        self.assertTrue(_runs_clean(src))

    def test_an_unrelated_destructured_target_is_still_flagged(self):
        # Soundness bought by refusing everything is not soundness. This snippet
        # passes when run, and the class must still find it.
        src = "seen = []\nother, extra = [4], None\nassert 4 not in seen\n"
        self.assertEqual([c for c, _ in scan(src)], ["U7"])
        self.assertTrue(_runs_clean(src))

    def test_the_plain_shapes_are_still_flagged(self):
        for src in ("seen = []\nassert 4 not in seen\n",
                    "scoped = {'a': 1}\nassert 'b' not in scoped\n"):
            self.assertEqual([c for c, _ in scan(src)], ["U7"])
            self.assertTrue(_runs_clean(src))

    DYNAMIC = [
        "seen = []\nglobals()['seen'] = [4]\nassert 4 not in seen\n",
        "seen = []\nexec('seen = [4]')\nassert 4 not in seen\n",
    ]

    def test_a_dynamic_namespace_rewrite_forfeits_the_answer(self):
        # SEMER, head 5db59cce. The AST holds one Store and one Load in both, so no
        # lexical inventory can see these; they are forfeited on the spelling.
        for src in self.DYNAMIC:
            self.assertEqual(scan(src), [], "dynamic rewrite called unfailable: %r" % src)
            self.assertFalse(_runs_clean(src), "fixture does not actually fail: %r" % src)

    def test_gap_the_dynamic_forfeit_is_a_floor_not_a_proof(self):
        # Indirection defeats a name-based forfeit, and nothing in a lexical pass can
        # close it. Recorded so the bound is a test rather than a sentence: U7 is
        # sound only for code that does not rewrite its own namespace at run time.
        src = ("seen = []\ng = __builtins__.__dict__['ex' + 'ec'] "
               "if hasattr(__builtins__, '__dict__') else exec\n"
               "assert 4 not in seen\n")
        self.assertEqual(scan(src), [], "NOT DETECTED -- bound, not covered")

    def test_coverage_given_up_on_purpose_a_read_only_closure(self):
        # #367 records this one as correctly flagged at head f69a5df0. The repair
        # forfeits on ANY read, so a closure that only READS now loses the flag.
        # Recorded as a deliberate loss, not a passing case: over-forfeiting costs
        # flags, under-forfeiting inverts verdicts, and only one of those is safe.
        src = ("seen = []\ndef peek():\n    return len(seen)\npeek()\n"
               "assert 4 not in seen\n")
        self.assertEqual(scan(src), [], "NOT DETECTED -- coverage traded for soundness")
        self.assertTrue(_runs_clean(src))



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
