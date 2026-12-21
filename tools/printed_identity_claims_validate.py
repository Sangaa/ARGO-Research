#!/usr/bin/env python3
"""Make `printed_identity_claims.py` prove it can fail, on known ground truth.

MAAT's arms (2026-12-18, family-B tool test) are kept here by name so her
finding cannot come back: `maat_digest_discarded.py` is her fixture, and
`digest_word_only.py` is the worse shape her finding led to on main --
the WORD sha256 in a dict key passing as a computed digest.

ARGO's four arms (2026-12-21, from a test of #690) are kept the same way:
`argo_length_check.py`, `argo_none_check.py`, `argo_self_check.py` and
`argo_reused_name.py` each put the digest inside a comparison that binds it to
nothing, and each turned DIGEST_UNCOMPARED back into CLEAN.
`digest_compared_in_function.py` is the control for the repair, because scoping
names per function could otherwise turn an honest in-function binding red.

One fixture class here exists because the detector was wrong before it existed:
`provenance_only.py` prints an identity and resolves nothing outside itself, and
the first version of the detector called that a defect. Six of the nine hits it
reported over this repository were of that shape. The fixture is the arm that
keeps the repair honest.

MAAT's four vacuous gates and ARGO's five wrappers (both 2026-12-21, on the
repair above) are kept here the same way. `maat_vacuous_or_true.py`,
`maat_vacuous_or_one.py`, `maat_swallowed_assert.py` and `maat_noop_branch.py`
each put the comparison inside a real `assert` or `if` that cannot fail;
`argo_assigned_never_read.py`, `argo_boolop_statement.py`,
`argo_list_statement.py`, `argo_not_true_branch.py` and
`argo_constant_compare_branch.py` each put a dropped or dead comparison one
syntactic wrapper outside the clause that was meant to catch it. All nine read
CLEAN, exit 0, before the repair. Their five controls -- a name that IS read, a
no-op branch with a real `else`, a handler that does not catch AssertionError,
one that catches and exits, and an `or` of two real comparisons -- fail in the
opposite direction, so a blanket refusal cannot pass this file.

A detector that reports a clean population is worth exactly what its ability to
report a dirty one is worth. This validator builds files whose correct label is
known by construction -- including the three shapes a naive grep-and-print
detector gets wrong (an f-string, a concatenation, a token that only ever sits
in a docstring) -- and fails if any label, or the overall exit status, differs
from what the construction requires.

It also asserts the UNVERIFIED paths, because the whole point of this family of
tools is that silence about unread input is not a pass: no root, a root that
contributed nothing, and a file that will not parse must each be exit 2 and
must NOT be reported as clean.

    python3 -I tools/printed_identity_claims_validate.py

Exit 0 every expectation held, 1 otherwise.
"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE / 'printed_identity_claims.py'
ID = 'a1b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4'
ID2 = '0123456789abcdef0123456789abcdef01234567'

FIXTURES = {
    # label expected                     source
    'plain_print.py': (
        'PRINTED_UNCHECKED',
        "open('subject.py').read()\n"
        "print('MEASURED at head %s, by reading the tree')\n" % ID),
    'fstring_print.py': (
        'PRINTED_UNCHECKED',
        "import subprocess\n"
        "h = 'x'\nprint(f'MEASURED at head {h} %s')\n" % ID),
    'concat_print.py': (
        'PRINTED_UNCHECKED',
        "import subprocess\n"
        "print('MEASURED at head ' + '%s' + ', by')\n" % ID),
    'format_print.py': (
        'PRINTED_UNCHECKED',
        "import subprocess\n"
        "print('MEASURED at %%s head %s' %% 'x')\n" % ID),
    'stdout_write.py': (
        'PRINTED_UNCHECKED',
        "import sys, subprocess\nsys.stdout.write('head %s\\n')\n" % ID),
    # The class the first version of the detector did not have: an identity
    # printed by a run that resolves nothing outside itself. It cannot be wrong
    # about what the run read, because the run read nothing.
    'provenance_only.py': (
        'PRINTED_PROVENANCE_ONLY',
        "from fractions import Fraction\n"
        "print('derived from blob %s')\n"
        "print(Fraction(1, 3))\n" % ID),
    'provenance_only_argv.py': (
        'PRINTED_PROVENANCE_ONLY',
        "import sys\n"
        "n = int(sys.argv[1]) if len(sys.argv) > 1 else 3\n"
        "print('derived from blob %s', n)\n" % ID),
    'docstring_only.py': (
        'DOCUMENTED_UNCHECKED',
        '"""Taken at %s."""\nprint("no identity here")\n' % ID),
    'comment_only.py': (
        'DOCUMENTED_UNCHECKED',
        "# pinned at %s\nprint('nothing')\n" % ID),
    # This fixture now RESOLVES A SUBJECT. Before 2026-12-21 it computed a
    # digest of a literal and read nothing, and the digest branch ran before the
    # provenance-only test, so it was labelled PRINTED_WITH_DIGEST. With the
    # exemption restored to its documented place, a file that reads nothing is
    # provenance whatever it hashes -- so the fixture for the COMPARED class has
    # to read something, like the real certificates it stands for.
    'printed_with_digest.py': (
        'PRINTED_WITH_DIGEST',
        "import hashlib, sys\n"
        "from pathlib import Path\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert d == '%s'\n"
        "print('head %s verified')\n" % (ID2, ID)),
    # The Codex reviewer's shape on #690 (comment 4995284494): a self-contained
    # script that prints its source revision and computes an unrelated digest of
    # literal data. It reads nothing, so it cannot be wrong about what it read,
    # and it must not be the new failing class.
    'provenance_only_with_digest.py': (
        'PRINTED_PROVENANCE_ONLY',
        "from fractions import Fraction\n"
        "import hashlib\n"
        "d = hashlib.sha256(b'fixed fixture').hexdigest()\n"
        "print('derived from blob %s', Fraction(1, 3), d[:8])\n" % ID),
    # The Codex reviewer's shape on #694 (comment 4995411519): a default
    # argument is evaluated in the enclosing scope, so this IS a real binding
    # even though the parameter reuses the digest's name.
    # EXPECTATION CHANGED 2026-12-21 and the reason is the point: `d` is bound
    # both at module level and as this function's parameter, and since the scope
    # walk was replaced by a bound-once rule a shadowed name is never credited.
    # This is a CONSERVATIVE miss -- the comparison is real and the tool says
    # "go read it" instead of "verified". The trade is in the record.
    'digest_compared_in_default.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "pin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "\n"
        "def check(d=(d == pin)):\n"
        "    return d\n"
        "\n"
        "print('head %s', check())\n" % (ID2, ID)),
    # MAAT, family-B tool test, 2026-12-18, fixture `pic/digest_discarded`:
    # one computed-and-thrown-away digest turned RESULT=DEFECT into
    # RESULT=CLEAN, exit 0. Her fixture, kept verbatim in shape, is the arm.
    'maat_digest_discarded.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "src = Path(sys.argv[1]).read_text()\n"
        "print('RESULT=OK' if 'refuse' in src else 'RESULT=DEFECT')\n"
        "print('MEASURED at head %s')\n" % ID),
    # The same finding, one step worse, measured on main 67d62bfb4e2a: the word
    # sha256 in a dict key satisfied the old substring scan, so a file that
    # computes NO digest was labelled PRINTED_WITH_DIGEST and reported clean.
    # `claude_break_425_effect_proof_20261216.py` and
    # `claude_rev_405_tag_guard_20261216.py` are the two real files it masked.
    'digest_word_only.py': (
        'PRINTED_UNCHECKED',
        "import subprocess\n"
        "row = {'request_sha256': 'deadbeef', 'note': 'sha256:abc'}\n"
        "print('MEASURED at head %s', row)\n" % ID),
    # ARGO's four shapes, 2026-12-21, from a test of #690 (Library card
    # `a-digest-inside-a-comparison-is-not-a-digest-compared-20261221`): each
    # one contains the digest inside a comparison and binds it to nothing, and
    # each turned DIGEST_UNCOMPARED back into CLEAN. Kept by name as arms.
    'argo_length_check.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert len(_h) == 40\n"
        "print('head %s')\n" % ID),
    'argo_none_check.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h is not None\n"
        "print('head %s')\n" % ID),
    'argo_self_check.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h == _h\n"
        "print('head %s')\n" % ID),
    'argo_reused_name.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "\n"
        "def unrelated(_h):\n"
        "    return _h == 1\n"
        "\n"
        "print('head %s')\n" % ID),
    # ARGO's `_h is not None` is refused by TWO clauses at once -- the operator
    # class and the None operand -- so removing either alone leaves it refused.
    # Measured 2026-12-21 while mutating this validator: both mutations read as
    # MISSED for that reason, which is redundancy, not a gap. These two fixtures
    # isolate one clause each, so each part is separately load-bearing.
    'non_binding_operator.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "pin = '%s'\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h is pin\n"
        "print('head %s')\n" % (ID2, ID)),
    'none_operand.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h == None\n"
        "print('head %s')\n" % ID),
    # The Codex reviewer's two shapes on #696, which are the two halves of one
    # mistake: a nested def's defaults are evaluated in the ENCLOSING scope, but
    # a lambda written in them has a body of its own.
    # The Codex reviewer's two shapes on #712: a function directly containing
    # another, whose inner local was credited to the outer scope (a false pass);
    # and an annotated *args, whose annotation runs where the `def` stands.
    'nested_def_local_is_not_outer.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import hashlib\n"
        "from pathlib import Path\n"
        "\n"
        "def outer():\n"
        "    def inner():\n"
        "        hash = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()\n"
        "        return hash[:8]\n"
        "    assert hash != 0\n"
        "    return inner\n"
        "\n"
        "print('MEASURED at head %s', outer())\n" % ID),
    'variadic_annotation_binds_outward.py': (
        'PRINTED_WITH_DIGEST',
        "import hashlib\n"
        "from pathlib import Path\n"
        "EXPECTED = '%s'\n"
        "digest = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()\n"
        "\n"
        "def helper(*args: digest == EXPECTED):\n"
        "    return args\n"
        "\n"
        "print('MEASURED at head %s', helper())\n" % (ID2, ID)),
    # The Codex reviewer's walrus shape on #707 (comment 4995712175): a default
    # is evaluated where the `def` stands, so `:=` inside one binds in the
    # ENCLOSING scope and the module-level comparison is real.
    'walrus_in_a_default_binds_outward.py': (
        'PRINTED_WITH_DIGEST',
        "import hashlib\n"
        "from pathlib import Path\n"
        "EXPECTED = '%s'\n"
        "\n"
        "def helper(value=(digest := hashlib.sha1(Path(__file__).read_bytes()).hexdigest())):\n"
        "    return value\n"
        "\n"
        "assert digest == EXPECTED\n"
        "print('MEASURED at head %s', helper())\n" % (ID2, ID)),
    # The Codex reviewer's shape on #705 (comment 4995599307), and the one that
    # refuted the bound-once rule's claim to under-credit only: a digest bound
    # in a helper, and a module-level comparison of the BUILTIN of the same
    # name. Bound once, and visible from nowhere the comparison stands.
    'local_digest_module_level_name.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import hashlib\n"
        "from pathlib import Path\n"
        "\n"
        "def helper():\n"
        "    hash = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()\n"
        "    return hash[:8]\n"
        "\n"
        "assert hash != 0\n"
        "print('MEASURED at head %s', helper())\n" % ID),
    # Reaches the ORIGINAL digest branch of `label`, which #703 (HORUS R32)
    # left live but unfixtured: a digest over data this file wrote itself, in a
    # file that DOES resolve a subject. Without this, weakening that branch's
    # own `compared` test changes nothing any fixture notices -- measured on
    # main 62492cfd5805, where the arm read MISSED for exactly that reason.
    'literal_digest_reading_a_subject.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "d = hashlib.sha1(b'a literal this file wrote').hexdigest()\n"
        "src = Path(sys.argv[1]).read_text()\n"
        "print('MEASURED at head %s', src[:1], d[:4])\n" % ID),
    # The Codex reviewer's three shapes on #701. An annotation and a lambda
    # default that compare a digest whose name is bound ONCE are real bindings;
    # a nested lambda closing over an outer lambda's parameter is not.
    'digest_compared_in_annotation.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "pin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "\n"
        "def check(arg: d == pin):\n"
        "    pass\n"
        "\n"
        "print('head %s')\n" % (ID2, ID)),
    'nested_lambda_param_is_not_the_digest.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "pin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "\n"
        "def check(cb=lambda d: (lambda: d == pin)):\n"
        "    return cb\n"
        "\n"
        "print('head %s', check())\n" % (ID2, ID)),
    'digest_compared_in_lambda_default.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "pin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "\n"
        "def wrap(fn):\n"
        "    return fn\n"
        "\n"
        "def check(cb=wrap(lambda cb=(lambda: d == pin): cb)):\n"
        "    return cb\n"
        "\n"
        "print('head %s', check())\n" % (ID2, ID)),
    # Same conservative miss, same reason: `d` is also check's parameter.
    'digest_compared_in_default_lambda.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "pin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "\n"
        "def wrap(fn):\n"
        "    return fn\n"
        "\n"
        "def check(d, cb=wrap(lambda: d == pin)):\n"
        "    return cb\n"
        "\n"
        "print('head %s', check(d))\n" % (ID2, ID)),
    'default_lambda_param_is_not_the_digest.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "pin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "\n"
        "def check(cb=lambda d: d == pin):\n"
        "    return cb\n"
        "\n"
        "print('head %s', check())\n" % (ID2, ID)),
    # EXPECTATION CHANGED 2026-12-21, the THIRD documented conservative miss.
    # A digest computed AND compared entirely inside one function is no longer
    # credited: the scope map that used to allow it produced a false pass in two
    # successive rounds (#705, #712), so credit now requires the binding to sit
    # outside every function body. The comparison here is real and this tool
    # says "go read it" rather than "verified". The trade is in the record.
    'digest_compared_in_function.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "\n"
        "def check(path, pin):\n"
        "    d = hashlib.sha256(Path(path).read_bytes()).hexdigest()\n"
        "    return d == pin\n"
        "\n"
        "print('head %s', check(sys.argv[1], '%s'))\n" % (ID, ID2)),
    # A digest reached through two assignments and a slice must still read as
    # compared, or the repair would turn honest bindings red.
    'digest_compared_via_names.py': (
        'PRINTED_WITH_DIGEST',
        "import hashlib, subprocess\n"
        "h = hashlib.sha256(b'x')\n"
        "d = h.hexdigest()\n"
        "short = d[:12]\n"
        "if short != 'a1b2c3d4e5f6':\n"
        "    raise SystemExit(1)\n"
        "print('head %s verified')\n" % ID),
    'documented_with_digest.py': (
        'DOCUMENTED_WITH_DIGEST',
        "# pinned at %s\nimport hashlib\nprint(hashlib.sha1(b'y').hexdigest())\n" % ID),
    # MAAT's five shapes, 2026-12-21, measured on main 9ca4d928 and reproduced
    # here on 6d5d3e3296 before the repair -- probes
    # `reviews-cross-lane/maat_probe_694_printed_identity_20261221.py` (N2, N3)
    # and `..._cheap_shapes_...py` (D1, D2, D6). Every one turned
    # DIGEST_UNCOMPARED into CLEAN, exit 0: the over-crediting direction this
    # tool exists to remove. Kept by her names so the finding cannot come back.
    #
    # N2 and N3: the comparison is real and its other side binds no subject.
    'maat_lowercase_sanity.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h == _h.lower()\n"
        "print('head %s')\n" % ID),
    'maat_nonempty_sanity.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h != ''\n"
        "print('head %s')\n" % ID),
    'maat_empty_membership.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h not in []\n"
        "print('head %s')\n" % ID),
    # D1 and D6: the comparison binds correctly and its OUTCOME goes nowhere.
    'maat_discarded_compare.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "_h == '%s'\n"
        "print('head %s')\n" % (ID2, ID)),
    'maat_dead_branch_compare.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "if False:\n"
        "    assert _h == sys.argv[2]\n"
        "print('head %s')\n" % ID),
    # MAAT's four VACUOUS GATES and ARGO's five WRAPPERS, both 2026-12-21, both
    # measured on main `28221cfe` / tool sha256 `17922aba...9c5279` and
    # reproduced here before the repair. The nine are one finding in two halves:
    # ARGO's five sit one syntactic wrapper outside the DISCARDED/DEAD clause
    # (#727, comment 7898656125) and MAAT's four REACH an `assert`/`if` and still
    # cannot fail (Research #732, probe
    # `reviews-cross-lane/maat_probe_vacuous_gate_printed_identity_20261221.py`).
    # Every one turned DIGEST_UNCOMPARED into CLEAN, exit 0. Kept by their names.
    #
    # MAAT W1-W4: the gate is reached and is neutralised.
    'maat_vacuous_or_true.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert (_h == sys.argv[2]) or True\n"
        "print('head %s')\n" % ID),
    'maat_vacuous_or_one.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h == sys.argv[2] or 1\n"
        "print('head %s')\n" % ID),
    'maat_swallowed_assert.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "try:\n"
        "    assert _h == sys.argv[2]\n"
        "except AssertionError:\n"
        "    pass\n"
        "print('head %s')\n" % ID),
    'maat_noop_branch.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "if _h != sys.argv[2]:\n"
        "    pass\n"
        "print('head %s')\n" % ID),
    # MAAT's FOUR EXIT-ZERO SHAPES, on her review of #750 (comment
    # 7901699921), measured before any repair in
    # `reviews-cross-lane/claude_answer_maat_exit_zero_gate_20261221.log`.
    # Her claim was that none of the four can fail. Running each one under a
    # WRONG pin split them: three never let the identity reach stdout, so the
    # gate does act on the claim and CLEAN is the right word (they are in the
    # must-stay-CLEAN list below); the fourth publishes the identity anyway and
    # was the false pass. Her name is on the one that reproduced, and on the
    # three that did not -- both halves are her finding.
    'maat_single_trip_loop_break.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "for _ in range(1):\n"
        "    if _h != sys.argv[2]:\n"
        "        break\n"
        "print('head %s')\n" % ID),
    'maat_single_trip_loop_continue.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "for _ in [0]:\n"
        "    if _h != sys.argv[2]:\n"
        "        continue\n"
        "print('head %s')\n" % ID),
    # A GATE BELOW THE PRINT: an accepted, documented FALSE PASS since
    # 2026-12-21. CLAUDE found it on #763 and the clause that caught it was
    # retired after two rounds of its own defects -- see the note where
    # `_published_before_the_check` used to stand. These three arms exist to
    # PIN that limit: if one of them ever goes red, publication order is being
    # decided from syntax again, and the history above says what that costs.
    'claude_gate_after_print.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "print('head %s')\n"
        "if _h != sys.argv[2]:\n"
        "    sys.exit(1)\n" % ID),
    'codex_assert_on_the_closing_line.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "print(\n"
        "    'head %s'\n"
        "); assert _h == sys.argv[2]\n" % ID),
    'codex_generator_argument.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "print('head %s',\n"
        "      (_h == sys.argv[2] for _ in [0]))\n" % ID),
    # The three of MAAT's four that MEASURED as working gates: the mismatch
    # branch ends the run before the print, so the identity is never published.
    # Exit 0 is all a caller reading the status sees, and that is a different
    # question from the one this tool asks.
    'maat_exit_zero_before_print.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "if _h != sys.argv[2]:\n"
        "    sys.exit(0)\n"
        "print('head %s')\n" % ID),
    'maat_while_exit_zero.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    sys.exit(0)\n"
        "print('head %s')\n" % ID),
    'maat_while_raise_systemexit.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    raise SystemExit(0)\n"
        "print('head %s')\n" % ID),
    # Controls the two new clauses must not take with them.
    'loop_break_with_work_below.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "for _ in range(1):\n"
        "    if _h != sys.argv[2]:\n"
        "        break\n"
        "    sys.stderr.write('matched\\n')\n"
        "print('head %s')\n" % ID),
    'search_loop_if_break.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "for _pin in sys.argv[2:]:\n"
        "    if _h == _pin:\n"
        "        break\n"
        "else:\n"
        "    raise SystemExit(1)\n"
        "print('head %s')\n" % ID),
    'print_in_a_function_called_after_the_gate.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "def report():\n"
        "    print('head %s')\n"
        "if _h != sys.argv[2]:\n"
        "    sys.exit(1)\n"
        "report()\n" % ID),
    'gate_above_and_another_compare_below.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "if _h != sys.argv[2]:\n"
        "    sys.exit(1)\n"
        "print('head %s')\n"
        "if _h != sys.argv[2]:\n"
        "    sys.exit(1)\n" % ID),
    # THE CODEX REVIEWER's three findings on #763, each a WORKING gate that
    # the two clauses merged in `87e74f9c` turned red. All three reproduced
    # before repair: `claude_answer_codex_763_false_alarms_20261221.log`.
    # A false alarm is the one direction this tool must not move in, so each
    # is an arm that must stay CLEAN.
    'codex_walrus_escapes_the_branch.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "for _ in range(1):\n"
        "    if (mismatch := _h != sys.argv[2]):\n"
        "        break\n"
        "if mismatch:\n"
        "    raise SystemExit(1)\n"
        "print('head %s')\n" % ID),
    'codex_starred_display_two_trips.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "pins = iter([sys.argv[2]])\n"
        "for _ in [*range(2)]:\n"
        "    pin = next(pins)\n"
        "    if _h == pin:\n"
        "        break\n"
        "print('head %s')\n" % ID),
    'codex_compare_in_a_multiline_print.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "print(\n"
        "    'head %s' if _h == sys.argv[2] else sys.exit(1)\n"
        ")\n" % ID),
    # ARGO V1-V3: the answer is computed and dropped, one wrapper out.
    'argo_assigned_never_read.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "_unused = (_h == '%s')\n"
        "print('head %s')\n" % (ID2, ID)),
    'argo_boolop_statement.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "(_h == '%s') or None\n"
        "print('head %s')\n" % (ID2, ID)),
    'argo_list_statement.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "[_h == '%s']\n"
        "print('head %s')\n" % (ID2, ID)),
    # ARGO V4-V5: a dead branch whose test is not a bare constant.
    'argo_not_true_branch.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "if not True:\n"
        "    assert _h == sys.argv[2]\n"
        "print('head %s')\n" % ID),
    'argo_constant_compare_branch.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "if 0 > 1:\n"
        "    assert _h == sys.argv[2]\n"
        "print('head %s')\n" % ID),
    # The controls for those nine. Each new clause refuses a comparison, so each
    # could be widened into a blanket refusal that no arm above would notice --
    # all nine expect DIGEST_UNCOMPARED, which a blanket refusal also produces.
    # These five fail in that direction, so the clauses stay narrow.
    'assigned_and_then_read.py': (            # the name IS read, so it decides
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "ok = (_h == sys.argv[2])\n"
        "if not ok:\n"
        "    sys.exit(1)\n"
        "print('head %s')\n" % ID),
    'noop_branch_with_a_real_else.py': (      # the else does work
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "if _h != sys.argv[2]:\n"
        "    pass\n"
        "else:\n"
        "    sys.exit(0)\n"
        "print('head %s')\n" % ID),
    'handler_does_not_catch_assertion.py': (  # ValueError leaves the assert live
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "try:\n"
        "    assert _h == sys.argv[2]\n"
        "except ValueError:\n"
        "    pass\n"
        "print('head %s')\n" % ID),
    'catching_handler_that_exits.py': (       # caught, and acted on
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "try:\n"
        "    assert _h == sys.argv[2]\n"
        "except AssertionError:\n"
        "    sys.exit(1)\n"
        "print('head %s')\n" % ID),
    'or_of_two_real_comparisons.py': (        # no constant forces the test
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert (_h == sys.argv[2]) or (_h == sys.argv[3])\n"
        "print('head %s')\n" % ID),
    # The controls for those five repairs, and the reason they are here: each
    # new clause refuses a comparison, so each could be strengthened into a
    # blanket refusal that no arm above would notice -- every arm above expects
    # DIGEST_UNCOMPARED, which a blanket refusal also produces. These three
    # fixtures fail in that direction, so the clauses stay narrow.
    'membership_in_a_pin_list.py': (          # a NON-empty container binds
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "assert _h in ['%s', '%s']\n"
        "print('head %s')\n" % (ID2, ID2[::-1], ID)),
    'two_digests_of_different_data.py': (     # other side carries ANOTHER digest
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "_p = hashlib.sha1(Path(sys.argv[2]).read_bytes()).hexdigest()\n"
        "assert _h == _p\n"
        "print('head %s')\n" % ID),
    'compare_used_as_an_argument.py': (       # not the statement's OWN value
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "print('bound', _h == sys.argv[2])\n"
        "print('head %s')\n" % ID),
    # HORUS's two shapes, R33 review of #703, 2026-12-21: the literal gate read
    # "no data-bearing constructor seen" as "every digest is literal", so a file
    # that CONSUMES a digest under a constructor spelling the tool does not know
    # was exempted as provenance, exit 0, over a printed head bound to nothing.
    # Both read their subject with `io.FileIO`, which `SUBJECT_TOKENS` does not
    # name, so the token list could not catch them either. Kept as arms under
    # his names; his probe
    # `reviews-cross-lane/horus_r33_probe_703_literal_gate.py` is the source.
    'horus_file_digest_spelling.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import hashlib, io, sys\n"
        "print('built at revision %s')\n"
        "fh = io.FileIO(sys.argv[1])\n"
        "h = hashlib.file_digest(fh, 'sha256').hexdigest()\n" % ID),
    'horus_aliased_constructor.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import hashlib, io, sys\n"
        "print('built at revision %s')\n"
        "fh = io.FileIO(sys.argv[1])\n"
        "H = hashlib.sha256\n"
        "h = H(fh.readall()).hexdigest()\n" % ID),
    # HORUS's two shapes, R35 review of #729, 2026-12-21 (comment 7899424989):
    # the literal gate #729 added is only ASKED when `_digest_calls` sees a
    # CALLED `.hexdigest`, and neither of these calls one in place -- one hands
    # the bound method on, the other spells the attribute as a string. Both read
    # a real file with `io.FileIO`, printed a 40-hex identity over a digest of
    # it, and exited 0 as PRINTED_PROVENANCE_ONLY. Kept as arms under his name;
    # the fix below them is his, measured on his own copy before I took it.
    'horus_bound_method_hexdigest.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import hashlib, io, sys\n"
        "print('built at revision %s')\n"
        "fh = io.FileIO(sys.argv[1])\n"
        "H = hashlib.sha256\n"
        "d = H(fh.readall()).hexdigest\n"
        "h = d()\n" % ID),
    'horus_getattr_hexdigest.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import hashlib, io, sys\n"
        "print('built at revision %s')\n"
        "fh = io.FileIO(sys.argv[1])\n"
        "H = hashlib.sha256\n"
        "h = getattr(H(fh.readall()), 'hexdigest')()\n" % ID),
    # MAAT, review of Research #736 after the merge
    # (`reviews-cross-lane/MAAT_REV_736_VACUOUS_GATE_2026-12-21.md`, probe
    # `maat_probe_vacuous_gate_736_20261221.py`). Eleven shapes, ten of them
    # closed by #736 and five of those written by nobody's fixture, which is
    # what showed the repair generalised. ONE did not close: the comparison
    # REACHES the loop, the loop turns at most once, and nothing can fail.
    # `_is_noop_body` does not see it, because `break` is a jump and not a
    # no-op. Her shape is the arm, verbatim.
    'maat_while_break.py': (
        'PRINTED_DIGEST_UNCOMPARED',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    break\n"
        "print('head %s')\n" % ID),
    # ... and the two controls that rule must not take with it. A loop whose
    # `else` clause raises DOES decide on the comparison (the clause runs only
    # when the loop ends without a break), and a body that acts before leaving
    # is real work. Both stay CLEAN, measured in
    # `reviews-cross-lane/claude_answer_maat_736_while_break_20261221.log`.
    'while_break_else_raises.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h == sys.argv[2]:\n"
        "    break\n"
        "else:\n"
        "    raise SystemExit('mismatch')\n"
        "print('head %s')\n" % ID),
    'while_body_prints_then_breaks.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    print('mismatch')\n"
        "    break\n"
        "print('head %s')\n" % ID),
    # The Codex reviewer, #750 comment 4996609564, refuting the FIRST version of
    # the rule above on the same day it landed: a `continue` is not a `break`.
    # The test is re-evaluated on every turn, so a test that can PROGRESS makes
    # the loop a working gate. Both fixtures are must-PASS arms: each is a
    # correct check, and marking either would be a red verdict over working code.
    'codex_while_continue_next.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "pins = iter(sys.argv[2:])\n"
        "while _h != next(pins):\n"
        "    continue\n"
        "print('head %s')\n" % ID),
    'codex_while_continue_walrus.py': (
        'PRINTED_WITH_DIGEST',
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "pins = iter(sys.argv[2:])\n"
        "while _h != (p := next(pins)):\n"
        "    continue\n"
        "print('head %s')\n" % ID),
    # HORUS, review of #741, the escape he NAMED and did not measure: a digest
    # attribute spelled `'hexd' + 'igest'` falls outside this tool's vocabulary,
    # so neither the call detector nor the stray detector sees it. Measured
    # here: before the `io.FileIO`/`readall` tokens were added it read a real
    # file, printed a 40-hex identity over a digest of it, and exited 0 as
    # PRINTED_PROVENANCE_ONLY. It is now PRINTED_UNCHECKED, exit 1 -- caught by
    # the read, not by the spelling, which is still unrecognised.
    'horus_split_spelling.py': (
        'PRINTED_UNCHECKED',
        "import hashlib, io, sys\n"
        "print('built at revision %s')\n"
        "fh = io.FileIO(sys.argv[1])\n"
        "H = hashlib.sha256\n"
        "h = getattr(H(fh.readall()), 'hexd' + 'igest')()\n" % ID),
    'no_identity.py': (
        'NO_ID',
        "print('a verdict with nothing pinned to it')\n"),
    'short_hex_is_not_an_id.py': (
        'NO_ID',
        "print('abc123 and deadbeef are not 40 hex')\n"),
    'uppercase_is_not_matched.py': (
        'NO_ID',
        "print('%s')\n" % ID.upper()),
}

FAILURES = []


def run(args, cwd=None):
    return subprocess.run([sys.executable, '-I', str(SUBJECT), *args],
                          capture_output=True, text=True, timeout=120, cwd=cwd)


def expect(condition, message):
    if not condition:
        FAILURES.append(message)
    print('%-5s %s' % ('ok' if condition else 'FAIL', message))


def main():
    if not SUBJECT.exists():
        print('UNVERIFIED: subject %s is absent, so nothing was validated.' % SUBJECT)
        return 2

    tmp = pathlib.Path(tempfile.mkdtemp())
    corpus = tmp / 'corpus'
    corpus.mkdir()
    for name, (_, src) in FIXTURES.items():
        (corpus / name).write_text(src, encoding='utf-8')

    print('== labels over %d constructed files ==' % len(FIXTURES))
    r = run([str(corpus)])
    for name, (want, _) in sorted(FIXTURES.items()):
        line = [l for l in r.stdout.splitlines() if l.endswith(name)
                or ('/%s ' % name) in l or l.rstrip().endswith(name)]
        hit = [l for l in r.stdout.splitlines() if name in l]
        got = hit[0].split()[0] if hit else '<no line>'
        expect(got == want, '%-28s expected %-24s got %s' % (name, want, got))

    expect(r.returncode == 1,
           'a corpus containing a printed unchecked identity exits 1 (got %d)'
           % r.returncode)
    expect('RESULT=DEFECT' in r.stdout, 'that corpus reports RESULT=DEFECT')

    print()
    print("== ARGO's shapes: containing a digest is not comparing it ==")
    for name in ('argo_length_check.py', 'argo_none_check.py',
                 'argo_self_check.py', 'argo_reused_name.py',
                 'non_binding_operator.py', 'none_operand.py',
                 'digest_compared_in_function.py',
                 'literal_digest_reading_a_subject.py',
                 'local_digest_module_level_name.py',
                 'default_lambda_param_is_not_the_digest.py',
                 'nested_lambda_param_is_not_the_digest.py',
                 'digest_compared_in_default.py',
                 'digest_compared_in_default_lambda.py'):
        one = tmp / name.replace('.py', '')
        one.mkdir()
        (one / name).write_text(FIXTURES[name][1], encoding='utf-8')
        r = run([str(one)])
        expect(r.returncode == 1 and 'RESULT=DIGEST_UNCOMPARED' in r.stdout,
               '%-24s exits 1 and is not CLEAN (got %d)' % (name, r.returncode))

    print()
    print("== fourteen shapes that reached a gate and could not fail ==")
    for name in ('horus_bound_method_hexdigest.py',
                 'horus_getattr_hexdigest.py',
                 'maat_vacuous_or_true.py', 'maat_vacuous_or_one.py',
                 'maat_swallowed_assert.py', 'maat_noop_branch.py',
                 'argo_assigned_never_read.py', 'argo_boolop_statement.py',
                 'argo_list_statement.py', 'argo_not_true_branch.py',
                 'argo_constant_compare_branch.py',
                 'maat_while_break.py',
                 'maat_single_trip_loop_break.py',
                 'maat_single_trip_loop_continue.py'):
        one = tmp / name.replace('.py', '')
        one.mkdir()
        (one / name).write_text(FIXTURES[name][1], encoding='utf-8')
        r = run([str(one)])
        expect(r.returncode == 1 and 'RESULT=DIGEST_UNCOMPARED' in r.stdout,
               '%-32s exits 1 and is not CLEAN (got %d)' % (name, r.returncode))

    print()
    print("== and the controls those shapes must not take with them ==")
    for name in ('assigned_and_then_read.py', 'noop_branch_with_a_real_else.py',
                 'handler_does_not_catch_assertion.py',
                 'catching_handler_that_exits.py',
                 'or_of_two_real_comparisons.py',
                 'while_break_else_raises.py',
                 'while_body_prints_then_breaks.py',
                 'codex_while_continue_next.py',
                 'codex_while_continue_walrus.py',
                 'maat_exit_zero_before_print.py',
                 'maat_while_exit_zero.py',
                 'maat_while_raise_systemexit.py',
                 'loop_break_with_work_below.py',
                 'search_loop_if_break.py',
                 'print_in_a_function_called_after_the_gate.py',
                 'gate_above_and_another_compare_below.py',
                 'codex_walrus_escapes_the_branch.py',
                 'codex_starred_display_two_trips.py',
                 'codex_compare_in_a_multiline_print.py',
                 'claude_gate_after_print.py',
                 'codex_assert_on_the_closing_line.py',
                 'codex_generator_argument.py'):
        one = tmp / name.replace('.py', '')
        one.mkdir()
        (one / name).write_text(FIXTURES[name][1], encoding='utf-8')
        r = run([str(one)])
        expect(r.returncode == 0 and 'RESULT=CLEAN' in r.stdout,
               '%-36s stays CLEAN, exit 0 (got %d)' % (name, r.returncode))

    print()
    print("== MAAT's finding: a discarded digest is not a clean verdict ==")
    loose = tmp / 'loose'
    loose.mkdir()
    (loose / 'maat_digest_discarded.py').write_text(
        FIXTURES['maat_digest_discarded.py'][1], encoding='utf-8')
    r8 = run([str(loose)])
    expect(r8.returncode == 1,
           'a computed-and-discarded digest exits 1, not 0 (got %d)'
           % r8.returncode)
    expect('RESULT=DIGEST_UNCOMPARED' in r8.stdout,
           'and reports RESULT=DIGEST_UNCOMPARED')
    expect('RESULT=CLEAN' not in r8.stdout,
           'and never says CLEAN over it (MAAT: a stronger word than the '
           'evidence carries)')

    print()
    print("== HORUS on #741: a read this tool could not see was an exemption ==")
    split = tmp / 'split_spelling'
    split.mkdir()
    (split / 'horus_split_spelling.py').write_text(
        FIXTURES['horus_split_spelling.py'][1], encoding='utf-8')
    r9 = run([str(split)])
    expect(r9.returncode == 1,
           'a file that reads with io.FileIO and prints an identity exits 1, '
           'not 0 (got %d)' % r9.returncode)
    expect('RESULT=DEFECT' in r9.stdout,
           'and reports RESULT=DEFECT, not a provenance exemption')
    expect('PRINTED_PROVENANCE_ONLY' not in r9.stdout.split('SCANNED')[0],
           'and is never exempted as provenance-only (HORUS S1: narrowing the '
           'stray by `reads` rests on the same word list)')

    print()
    print('== a corpus with no printed unchecked identity is clean ==')
    clean = tmp / 'clean'
    clean.mkdir()
    for name in ('no_identity.py', 'docstring_only.py', 'printed_with_digest.py',
                 'provenance_only.py', 'digest_compared_via_names.py',
                 'provenance_only_with_digest.py',
                 'digest_compared_in_annotation.py',
                 'digest_compared_in_lambda_default.py',
                 'walrus_in_a_default_binds_outward.py',
                 'variadic_annotation_binds_outward.py'):
        (clean / name).write_text(FIXTURES[name][1], encoding='utf-8')
    r2 = run([str(clean)])
    expect(r2.returncode == 0, 'a clean corpus exits 0 (got %d)' % r2.returncode)
    expect('RESULT=CLEAN' in r2.stdout, 'a clean corpus reports RESULT=CLEAN')

    print()
    print('== one unanalysable file does not end the census ==')
    deep = tmp / 'deep'
    deep.mkdir()
    (deep / 'ordinary.py').write_text(FIXTURES['no_identity.py'][1], encoding='utf-8')
    (deep / 'valid_but_deep.py').write_text(
        'x = ' + ' + '.join(['1'] * 1200) + '\n', encoding='utf-8')
    rD = run([str(deep)])
    expect('Traceback' not in rD.stdout + rD.stderr,
           'a valid but deeply nested file does not crash the scan')
    expect(rD.returncode == 0,
           'and a deep file with no identity is not a defect (got %d)' % rD.returncode)

    pathological = tmp / 'pathological'
    pathological.mkdir()
    (pathological / 'ordinary.py').write_text(FIXTURES['no_identity.py'][1],
                                              encoding='utf-8')
    (pathological / 'too_deep.py').write_text(
        'x = ' + ' + '.join(['1'] * 60000) + '\n', encoding='utf-8')
    rP = run([str(pathological)])
    expect(rP.returncode == 2,
           'a file too deep to analyse is UNVERIFIED, exit 2, not 1 (got %d)'
           % rP.returncode)
    expect('RESULT=UNVERIFIED' in rP.stdout and 'Traceback' not in rP.stdout + rP.stderr,
           'and the census still reports, naming the file it could not read')
    expect('SCANNED' in rP.stdout,
           'and the files it COULD read still get their rows')

    print()
    print('== nothing read is never a pass ==')
    r3 = run([])
    expect(r3.returncode == 2, 'no root at all exits 2 (got %d)' % r3.returncode)

    empty = tmp / 'empty'
    empty.mkdir()
    r4 = run([str(empty)])
    expect(r4.returncode == 2,
           'a root contributing no .py file exits 2 (got %d)' % r4.returncode)
    expect('contributed no .py file' in r4.stdout,
           'and says which root contributed nothing')
    expect('RESULT=CLEAN' not in r4.stdout,
           'an empty root is NOT reported clean')

    r5 = run([str(tmp / 'absent-root')])
    expect(r5.returncode == 2,
           'a root that does not exist exits 2 (got %d)' % r5.returncode)

    broken = tmp / 'broken'
    broken.mkdir()
    (broken / 'ok.py').write_text(FIXTURES['no_identity.py'][1], encoding='utf-8')
    (broken / 'unparseable.py').write_text('def (:\n', encoding='utf-8')
    r6 = run([str(broken)])
    expect(r6.returncode == 2,
           'a file that will not parse exits 2 (got %d)' % r6.returncode)
    expect('will not parse' in r6.stdout, 'and names the file that will not parse')
    expect('RESULT=CLEAN' not in r6.stdout,
           'a population with an unparsed member is NOT reported clean')

    print()
    print('== a file named twice is one file ==')
    one = tmp / 'one'
    one.mkdir()
    (one / 'no_identity.py').write_text(FIXTURES['no_identity.py'][1],
                                        encoding='utf-8')
    r7 = run([str(one), str(one / 'no_identity.py')])
    expect('SCANNED 1 file(s)' in r7.stdout,
           'the same path given twice is scanned once')

    print()
    print('RESULT=%s' % ('VALIDATED' if not FAILURES else 'VALIDATOR_FAILED'))
    for f in FAILURES:
        print('  FAILED: %s' % f)
    return 1 if FAILURES else 0


if __name__ == '__main__':
    sys.exit(main())
