#!/usr/bin/env python3
"""The unfailable-assertion detector must itself be able to report FLAGGED.

WHY THIS EXISTS, and why it is not optional. `tools/unfailable_assertions.py`
is a gate step. A gate step that cannot fail is the exact defect it was written
to find, so running it proves nothing unless something proves it still bites.
This mirrors `check_probes_can_fail_validate.py`, which exists for the same
reason one layer down.

It writes known-defective and known-clean sources to a temporary directory and
requires the detector to separate them, including the shapes that defeated
version 2 of the detector while it reported zero flags over 1,034 files.

    python3 -I tools/check_unfailable_validate.py
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DETECTOR = os.path.join(HERE, "unfailable_assertions.py")

NUMBER_WORD = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
    7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve",
}


def detector_class_count():
    """How many classes the detector CAN EMIT, and how many its own RESULT line
    claims -- both read out of the detector, neither typed here.

    This exists because the scope sentence below used to carry a literal word.
    It said "seven classes" while the detector documented, reported and emitted
    eight: `U8` was added after the sentence was written, and nothing anywhere
    could go red about it. A derived count and a lucky one read identically
    until a class is added -- so derive it, and let the arms add one.

    Returns (emitted, claimed); either may be None, which is UNVERIFIED and
    never a pass.
    """
    try:
        with open(DETECTOR, encoding="utf-8") as fh:
            src = fh.read()
    except OSError:
        return (None, None)
    # Codes the detector actually appends to its findings, not the ones its
    # docstring lists: a documented class that is never emitted is not a class.
    emitted = {m for m in re.findall(r'out\.append\(\(\s*[^,]+,\s*"(U\d+)"', src)}
    m = re.search(r"unfailable assertions of the\s*\"?\s*([a-z]+) classes above", src)
    if m is None:
        m = re.search(r'"\s*([a-z]+) classes above', src)
    claimed = None
    if m:
        word = m.group(1)
        for num, wd in NUMBER_WORD.items():
            if wd == word:
                claimed = num
                break
    return (len(emitted) or None, claimed)


MUST_FLAG = {
    "u1_constant_true.py": "def check(c, l=''):\n    assert c, l\ncheck(True, 'x')\n",
    "u2_or_true.py": "x = 1\nassert x == 2 or True\n",
    "u3_and_false.py": "x = 1\nassert x == 1 and False\n",
    "u4_literals.py": "assert 1 == 1\n",
    "u5_swallowing_helper.py": "def check(cond, label=''):\n    pass\nx = 1\ncheck(x == 2, 'y')\n",
    "u6_not_false.py": "assert not False\n",
    "u6_truthy_string.py": "assert 'a message'\n",
    "u6_foldable_call.py": "assert bool(True)\n",
    "u6_conditional.py": "x = 1\nassert x == 2 if False else True\n",
    "u6_via_helper.py": "def check(c, l=''):\n    assert c, l\ncheck(not False, 'x')\n",
    # U8: the shape this seat shipped on 2026-12-15 -- a project's own verdict
    # helper, a constant first argument, and a detail argument that carries state,
    # which is exactly what made U1 excuse it.
    "u8_own_verdict_helper.py": (
        "F = []\n"
        "def say(ok, label, detail=''):\n"
        "    print(('PASS ' if ok else 'FAIL ') + label + detail)\n"
        "    if not ok:\n        F.append(label)\n"
        "n = 3\n"
        "say(True, 'measured', '%d of 3' % n)\n"),
    "u8_folded_true_to_helper.py": (
        "F = []\n"
        "def record(cond, label):\n"
        "    if not cond:\n        F.append(label)\n"
        "    print(label)\n"
        "x = 1\n"
        "record(not False, 'x is %d' % x)\n"),
    "u8_exiting_helper.py": (
        "import sys\n"
        "def require(cond, why):\n"
        "    if not cond:\n        print(why)\n        sys.exit(2)\n"
        "n = 1\n"
        "require(bool(True), 'n is %d' % n)\n"),
    # U7 -- the shape found in use at horus_transfer_scope_r10.py:78: a one-key
    # dict literal, then an assertion that a key differing only in a constant
    # position is absent from it. True for every runtime value of `key`.
    "u7_tuple_key_differs.py": ("def f(key):\n    scoped = {(key, 'stock-v1'): True}\n"
                                "    assert (key, 'release-v1') not in scoped\n"),
    "u7_constant_set.py": "allowed = {'a', 'b'}\nassert 'c' not in allowed\n",
    "u7_empty_literal.py": "seen = []\nassert 3 not in seen\n",
    "u7_via_helper.py": ("def check(c, l=''):\n    assert c, l\n"
                         "allowed = ('a', 'b')\ncheck('c' not in allowed, 'x')\n"),
    # The control that keeps the inventory honest: it must not buy soundness by
    # refusing everything. An unrelated destructured target leaves the container
    # fixed, this assertion passes when run, and it must STILL be flagged.
    "u7_unrelated_target_still_flagged.py": ("seen = []\nother, extra = [4], None\n"
                                             "assert 4 not in seen\n"),
}

MUST_NOT_FLAG = {
    "real_assert.py": "x = 2\ny = 2\nassert x == y\n",
    # U7 must stay silent wherever the container's contents are not knowable at
    # the assertion, and wherever the subject might equal an element.
    "u7_runtime_subject.py": ("def f(x):\n    allowed = {'a', 'b'}\n"
                              "    assert x not in allowed\n"),
    "u7_mutated_by_method.py": ("seen = []\nfor i in range(3):\n    seen.append(i)\n"
                                "assert 5 not in seen\n"),
    "u7_mutated_by_subscript.py": ("d = {}\nd['a'] = 1\nassert 'b' not in d\n"),
    "u7_handed_to_a_call.py": ("def fill(c):\n    c['x'] = 1\nerrs = {}\nfill(errs)\n"
                               "assert 'x' not in errs\n"),
    "u7_rebound.py": ("allowed = {'a'}\nallowed = {'a', 'c'}\n"
                      "assert 'c' not in allowed\n"),
    "u7_subject_may_equal.py": ("def f(k):\n    d = {(k, 'a'): 1}\n"
                                "    assert (k, 'a') not in d\n"),
    "u7_in_direction_fails_loudly.py": "allowed = {'a', 'b'}\nassert 'c' in allowed\n",
    "u7_spread_unknown.py": ("def f(other):\n    d = {**other, 'a': 1}\n"
                             "    assert 'b' not in d\n"),
    "u7_not_a_literal.py": ("def f(src):\n    d = dict(src)\n"
                            "    assert 'b' not in d\n"),
    # Cross-type numeric equality: these assertions actually FAIL when run, so
    # reporting them as unfailable inverts the verdict. Four false proofs at head
    # 0526789c, found by HORUS's independent runtime check of `_cannot_equal`.
    "u7_bool_equals_int.py": "s = {(True, 'x')}\nassert (1, 'x') not in s\n",
    "u7_int_equals_float.py": "s = {1.0}\nassert 1 not in s\n",
    "u7_zero_equals_false.py": "s = {False}\nassert 0 not in s\n",
    # Aliasing: nothing touches the asserted name at all, so checking mutation of
    # that NAME misses it. Three false proofs at head 34a23b1c, found by SEMER's
    # independent runtime check. All three raise AssertionError when run.
    "u7_alias_list_append.py": ("seen = []\nalias = seen\nalias.append(3)\n"
                                "assert 3 not in seen\n"),
    "u7_alias_dict_subscript.py": ("d = {}\nalias = d\nalias['a'] = 1\n"
                                   "assert 'a' not in d\n"),
    "u7_alias_set_add.py": ("s = {'b'}\nalias = s\nalias.add('a')\n"
                            "assert 'a' not in s\n"),
    "u7_escapes_by_return.py": ("def f():\n    s = {'b'}\n    g(s)\n"
                                "    assert 'a' not in s\n"),
    # Closure capture: _scope_nodes stops at nested functions, so a closure that
    # FILLS the container was invisible. Three inverted verdicts at head f69a5df0
    # (CLAUDE #367). All three raise when run.
    "u7_closure_fills.py": ("seen = []\ndef add(x):\n    seen.append(x)\nadd(4)\n"
                            "assert 4 not in seen\n"),
    "u7_closure_subscript.py": ("scoped = {'a': 1}\ndef fill():\n    scoped['b'] = 2\n"
                                "fill()\nassert 'b' not in scoped\n"),
    "u7_lambda_fills.py": ("seen = []\npush = lambda x: seen.append(x)\npush(4)\n"
                           "assert 4 not in seen\n"),
    # Same-scope rebinding that Loads nothing: destructuring, walrus and match
    # capture. Four inverted verdicts at head f69a5df0 (HERMUZ). All raise.
    "u7_destructured_rebind.py": ("seen = []\nseen, extra = [4], None\n"
                                  "assert 4 not in seen\n"),
    "u7_walrus_rebind.py": ("seen = []\nif (seen := [4]):\n    pass\n"
                            "assert 4 not in seen\n"),
    "u7_match_capture_rebind.py": ("seen = []\nmatch [4]:\n    case seen:\n        pass\n"
                                   "assert 4 not in seen\n"),
    "u7_for_tuple_target_rebind.py": ("seen = []\nfor seen, extra in [([4], None)]:\n"
                                      "    pass\nassert 4 not in seen\n"),
    # Dynamic namespace rewrite: the AST never mentions the container again, so a
    # lexical inventory cannot see it. Two inverted verdicts at head 5db59cce
    # (SEMER). Both raise when run.
    "u7_globals_rebind.py": ("seen = []\nglobals()['seen'] = [4]\n"
                             "assert 4 not in seen\n"),
    "u7_exec_rebind.py": ("seen = []\nexec('seen = [4]')\nassert 4 not in seen\n"),
    # AST arity is not runtime arity: `(*(1, 2),)` is one element in the tree and
    # two at run time. Three false proofs at head 07f75f8c (SEMER), both sides and
    # nested. All of these raise when run.
    "u7_starred_subject.py": "seen = {(1, 2)}\nassert (*(1, 2),) not in seen\n",
    "u7_starred_key.py": "seen = {(*(1, 2),)}\nassert (1, 2) not in seen\n",
    "u7_starred_nested.py": "seen = {((1, 2),)}\nassert ((*(1, 2),),) not in seen\n",
    # The one case that pins the POSITIONAL half of the starred guard: equal AST
    # arity on both sides, runtime tuples equal, zip pairs 3 against 2. Without it
    # a detector that forfeits only on the length path keeps reasoning positionally,
    # produces a real false proof, and passes both gates green (ARGO-Library #150).
    "u7_starred_positional.py": ("seen = {(1, 2, *(3, 4))}\n"
                                 "assert (*(1, 2), 3, 4) not in seen\n"),
    # Scope origin: a CHILD function's unrelated local must not become evidence
    # for a free variable the parent only reads. Two false proofs at head
    # 9fbbca27 (HERMUZ). Both raise when run.
    "u7_child_local_shadows_global.py": ("seen = [4]\ndef f():\n    def g():\n"
                                         "        seen = []\n    assert 4 not in seen\n"
                                         "f()\n"),
    "u7_child_local_shadows_outer.py": ("def outer():\n    seen = [4]\n    def f():\n"
                                        "        def g():\n            seen = []\n"
                                        "        assert 4 not in seen\n    f()\nouter()\n"),
    "label_first.py": "def check(l, c):\n    assert c, l\nx = 1\ny = 1\ncheck('label', x == y)\n",
    "numeric_label.py": "def check(n, c):\n    assert c, n\nx = 1\ncheck(1, x == 1)\n",
    "fail_marker_idiom.py": ("def g():\n    pass\ntry:\n    g()\nexcept ValueError:\n"
                             "    pass\nelse:\n    assert False, 'must be rejected'\n"),
    "variable_negation.py": "flag = False\nassert not flag\n",
    "len_of_a_variable.py": "items = []\nassert len(items) > 0\n",
    "reporting_helper.py": ("def check(cond, label=''):\n"
                            "    print(('PASS ' if cond else 'FAIL ') + label)\n"
                            "    if not cond:\n        raise AssertionError(label)\n"),
    "unfoldable_call.py": "def g():\n    return True\nassert g()\n",
    "fail_marker_via_helper.py": ("def check(c, l=''):\n    assert c, l\n"
                                  "def g():\n    pass\ntry:\n    g()\n"
                                  "except ValueError:\n    pass\nelse:\n"
                                  "    check(False, 'should have refused')\n"),
    "fixture_given_test_input.py": ("class C:\n    def check(self, data):\n"
                                    "        return len(data)\n"
                                    "C().check([{'seq': 0}])\n"),
    # U8 must not swallow a verbosity flag: it branches on its first parameter
    # and prints, but it has no failure path, so True is configuration, not a
    # verdict. This is the false positive the failure-path requirement prevents.
    "u8_verbosity_flag.py": ("def emit(verbose, msg):\n    if verbose:\n"
                             "        print(msg)\nemit(True, 'hello')\n"),
    # a verdict helper that is never handed a constant is clean, and so is the
    # fail-marker idiom through one.
    "u8_verdict_helper_with_real_condition.py": (
        "F = []\n"
        "def say(ok, label):\n    print(label)\n    if not ok:\n        F.append(label)\n"
        "x = 1\ny = 2\nsay(x == y, 'x equals y')\nsay(False, 'unreachable')\n"),
    # a formatter that takes a boolean as DATA, not as a verdict: no branch on it.
    "u8_boolean_as_data.py": ("def fmt(flag, name):\n    return name + str(flag)\n"
                              "print(fmt(True, 'n'))\n"),
    # the deliberate U8 gap, pinned as a control so it cannot drift silently: a
    # truthy STRING or INT handed to a function that does branch and does raise is
    # NOT a verdict -- it is the key/width/name argument of ordinary code, and
    # accepting it produced 112 of 116 flags here, all of them false.
    "u8_truthy_string_is_not_a_verdict.py": (
        "T = {}\n"
        "def feature_score(name, value):\n"
        "    if name not in T:\n        raise KeyError(name)\n    return value\n"
        "feature_score('fx_basis', 1.0)\n"),
    "u8_truthy_int_is_not_a_verdict.py": (
        "F = []\n"
        "def solutions(D, limit):\n"
        "    if D < 0:\n        F.append(D)\n    return limit\n"
        "solutions(1, 10)\n"),
}


def run(path):
    p = subprocess.run([sys.executable, "-I", DETECTOR, path],
                       capture_output=True, text=True)
    return p.returncode, p.stdout


MUST_BE_UNVERIFIED = {
    # TOTO, 2026-12-15 (#325): a verdict over nothing read is this tool's own
    # defect wearing the shape it finds. Guarded here so the repair cannot
    # silently regress.
    "__missing__": None,                       # a path that does not exist
    "broken_syntax.py": "def f(:\n",           # a file that will not parse
}


def main():
    bad = []
    with tempfile.TemporaryDirectory() as d:
        for name, src in MUST_FLAG.items():
            path = os.path.join(d, name)
            with open(path, "w") as fh:
                fh.write(src)
            rc, out = run(path)
            ok = rc == 1 and "FLAGGED" in out
            print(("  flagged    " if ok else "  MISSED    ") + name)
            if not ok:
                bad.append(f"{name}: expected FLAGGED, got rc={rc}")
            os.unlink(path)

        for name, src in MUST_NOT_FLAG.items():
            path = os.path.join(d, name)
            with open(path, "w") as fh:
                fh.write(src)
            rc, out = run(path)
            ok = rc == 0 and "CLEAN" in out
            print(("  clean      " if ok else "  FALSE POSITIVE on ") + name)
            if not ok:
                bad.append(f"{name}: expected CLEAN, got rc={rc}\n{out}")
            os.unlink(path)

        # A MIXED root -- one file that parses next to one that does not -- is
        # the only case that reaches the unreadable branch, because a lone bad
        # file leaves nothing scanned and is caught by the empty-scan branch
        # instead. Without this case the unreadable guard is not load-bearing:
        # reverting it left this validator green. TOTO named mixed input as the
        # outstanding gap in #325 before it was tested; he was right.
        mixed = os.path.join(d, "mixed")
        os.makedirs(mixed, exist_ok=True)
        with open(os.path.join(mixed, "fine.py"), "w") as fh:
            fh.write("x = 2\ny = 2\nassert x == y\n")
        with open(os.path.join(mixed, "broken.py"), "w") as fh:
            fh.write("def f(:\n")
        rc, out = run(mixed)
        ok = rc == 2 and "UNVERIFIED" in out
        print(("  unverified " if ok else "  WRONG VERDICT on ")
              + "a mixed root: one parsable file beside one that is not")
        if not ok:
            bad.append(f"mixed root: expected UNVERIFIED rc=2, got rc={rc}\n{out}")

        # HORUS's three, same round: a root that contributes nothing must be
        # reported rather than absorbed. The detector printed "1 file(s) in
        # 2 root(s)" and declared CLEAN anyway.
        hroot = os.path.join(d, "horus")
        os.makedirs(os.path.join(hroot, "empty"), exist_ok=True)
        with open(os.path.join(hroot, "clean.py"), "w") as fh:
            fh.write("x = 2\ny = 2\nassert x == y\n")
        with open(os.path.join(hroot, "badenc.py"), "wb") as fh:
            fh.write(b"x = 1\n\xff\xfe\x00bad bytes\n")
        for label, args in {
            "a clean file + a missing root": [os.path.join(hroot, "clean.py"),
                                              os.path.join(hroot, "nope.py")],
            "a clean file + an empty dir":   [os.path.join(hroot, "clean.py"),
                                              os.path.join(hroot, "empty")],
            "an undecodable file":           [os.path.join(hroot, "badenc.py")],
        }.items():
            p2 = subprocess.run([sys.executable, "-I", DETECTOR, *args],
                                capture_output=True, text=True)
            ok = p2.returncode == 2 and "UNVERIFIED" in p2.stdout
            print(("  unverified " if ok else "  WRONG VERDICT on ") + label)
            if not ok:
                bad.append(f"{label}: expected UNVERIFIED rc=2, got rc={p2.returncode}")

        for name, src in MUST_BE_UNVERIFIED.items():
            if src is None:
                path = os.path.join(d, "no_such_file_at_all.py")
            else:
                path = os.path.join(d, name)
                with open(path, "w") as fh:
                    fh.write(src)
            rc, out = run(path)
            ok = rc == 2 and "UNVERIFIED" in out
            label = "a path that does not exist" if src is None else name
            print(("  unverified " if ok else "  WRONG VERDICT on ") + label)
            if not ok:
                bad.append(f"{label}: expected UNVERIFIED rc=2, got rc={rc}")
            if src is not None and os.path.exists(path):
                os.unlink(path)

    total = len(MUST_FLAG) + len(MUST_NOT_FLAG) + len(MUST_BE_UNVERIFIED) + 4
    if bad:
        for b in bad:
            print("  " + b)
        print(f"UNFAILABLE_DETECTOR_DISCRIMINATES=FAIL  {len(bad)} of {total}")
        return 1
    print(f"UNFAILABLE_DETECTOR_DISCRIMINATES=PASS  {len(MUST_FLAG)} defective "
          f"separated from {len(MUST_NOT_FLAG)} clean, and "
          f"{len(MUST_BE_UNVERIFIED) + 4} uncovered or unreadable inputs refused "
          "rather than passed")
    emitted, claimed = detector_class_count()
    if emitted is None or claimed is None:
        print("SCOPE_CLASS_COUNT=UNVERIFIED  the detector's emitted class codes or "
              "its printed claim could not be read; no count is asserted here.")
        return 1
    if emitted != claimed:
        print(f"[FAIL] SCOPE_CLASS_COUNT  the detector emits {emitted} class codes "
              f"but its RESULT line claims {claimed}. One of the two is stale.")
        return 1
    print(f"SCOPE: that the detector still separates these shapes. Not that its "
          f"{NUMBER_WORD[emitted]} classes cover every unfailable assertion -- the "
          "known gaps are recorded as tests in tests/test_unfailable_assertions.py.")
    print(f"SCOPE_CLASS_COUNT=OK  {emitted} emitted class codes, and the detector's "
          f"own RESULT line claims {claimed}. Derived from the detector, not typed "
          "here, so this sentence cannot go stale when a class is added.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
