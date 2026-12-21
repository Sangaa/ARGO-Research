"""Retiring the publication-order clause, and pinning what that costs.

FROZEN BEFORE ANY RUN.

The clause added in #763 and patched in #764 asks whether a check happened
BEFORE the identity was published. Two rounds, measured:

  #763 v1  `n.lineno > print.lineno`
           -> FALSE ALARM: a comparison inside a multiline print has a larger
              lineno than the call and is evaluated first (Codex 4997296346).
  #764 v2  `end_lineno` as the boundary, everything inside a printing call
           exempt
           -> FALSE PASS: an `assert` on the call's CLOSING line shares that
              line, so `>` does not catch it (Codex 4997349579).
           -> FALSE PASS: a generator expression argument is exempt as a
              descendant of the call, but `print` only shows the generator and
              its body never runs (Codex 4997393305).

One false alarm and two false passes in two rounds, each repair correct about
the case in front of it. Publication order is evaluation order: it needs line,
column, deferred bodies, calls versus definitions, loops and branches, and
each is one more wrapper. This module states that it does no flow analysis,
and this clause was flow analysis wearing line numbers. The same pattern was
settled the same way in this file on 2026-12-21, when the scope map was
DELETED after two rounds of false passes rather than patched a third time.

So the clause goes, and the cost is pinned as arms rather than left silent:
a gate below the print is a FALSE PASS this tool knowingly accepts, named in
its own documentation, and the three shapes below hold that statement in
place. The single-trip-loop clause (MAAT's shape on #750) stays: cardinality
and named expressions are local syntax, not order.

FROZEN EXPECTATIONS, after the clause is removed:

  arm                       printed under MISMATCH   label        meaning
  E_gate_after_print        yes                      WITH_DIGEST  accepted false pass
  G1_assert_on_closing_line yes                      WITH_DIGEST  accepted false pass
  G2_generator_argument     yes                      WITH_DIGEST  accepted false pass
  F3_multiline_print_gate   no                       WITH_DIGEST  correct, and no longer at risk
  D_single_trip_loop_break  yes                      UNCOMPARED   MAAT's shape stays shut
  F1_walrus                 no                       WITH_DIGEST  stays clean
  F2_starred_display        no                       WITH_DIGEST  stays clean
"""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'printed_identity_claims.py'
ID = 'a' * 40
WRONG = 'b' * 40
HEAD = ("import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n")

ARMS = {
    'E_gate_after_print': HEAD + "print('head %s')\n" % ID
                          + "if _h != sys.argv[2]:\n    sys.exit(1)\n",
    'G1_assert_on_closing_line': (
        HEAD + "print(\n    'head %s'\n); assert _h == sys.argv[2]\n" % ID),
    'G2_generator_argument': (
        HEAD + "print('head %s',\n      (_h == sys.argv[2] for _ in [0]))\n" % ID),
    'F3_multiline_print_gate': (
        HEAD + "print(\n    'head %s' if _h == sys.argv[2] else sys.exit(1)\n)\n" % ID),
    'D_single_trip_loop_break': (
        HEAD + "for _ in range(1):\n    if _h != sys.argv[2]:\n        break\n"
        + "print('head %s')\n" % ID),
    'F1_walrus': (
        HEAD + "for _ in range(1):\n    if (mismatch := _h != sys.argv[2]):\n"
               "        break\nif mismatch:\n    raise SystemExit(1)\n"
        + "print('head %s')\n" % ID),
    'F2_starred_display': (
        HEAD + "pins = iter([sys.argv[2]])\nfor _ in [*range(2)]:\n"
               "    pin = next(pins)\n    if _h == pin:\n        break\n"
        + "print('head %s')\n" % ID),
}

EXPECT = {
    'E_gate_after_print': (True, 'PRINTED_WITH_DIGEST'),
    'G1_assert_on_closing_line': (True, 'PRINTED_WITH_DIGEST'),
    'G2_generator_argument': (True, 'PRINTED_WITH_DIGEST'),
    'F3_multiline_print_gate': (False, 'PRINTED_WITH_DIGEST'),
    'D_single_trip_loop_break': (True, 'PRINTED_DIGEST_UNCOMPARED'),
    'F1_walrus': (False, 'PRINTED_WITH_DIGEST'),
    'F2_starred_display': (False, 'PRINTED_WITH_DIGEST'),
}


def label_of(path):
    out = subprocess.run([sys.executable, '-I', str(TOOL), str(path)],
                         capture_output=True, text=True)
    for line in out.stdout.splitlines():
        if str(path) in line:
            return line.split()[0]
    return 'NO_ROW'


def main():
    if not TOOL.exists():
        print('UNVERIFIED: tool not found at %s' % TOOL)
        return 2
    print('tool blob %s' % subprocess.run(
        ['git', 'hash-object', str(TOOL)], capture_output=True, text=True,
        cwd=TOOL.parent).stdout.strip()[:12])
    print()
    off = alarms = 0
    with tempfile.TemporaryDirectory() as tmp:
        subject = Path(tmp) / 'subject.txt'
        subject.write_bytes(b'the bytes this certificate is about\n')
        true_digest = hashlib.sha1(subject.read_bytes()).hexdigest()
        for name in sorted(ARMS):
            cert = Path(tmp) / (name + '.py')
            cert.write_text(ARMS[name])
            runs = {}
            for case, pin in (('MISMATCH', WRONG), ('MATCH', true_digest)):
                r = subprocess.run([sys.executable, '-I', str(cert),
                                    str(subject), pin],
                                   capture_output=True, text=True)
                runs[case] = ('head ' in r.stdout, r.returncode)
            lab = label_of(cert)
            printed_mis = runs['MISMATCH'][0]
            exp_printed, exp_label = EXPECT[name]
            ok = (printed_mis == exp_printed and lab == exp_label)
            off += (not ok)
            # Only a FALSE ALARM is fatal here: the accepted false passes are
            # the declared cost and are expected above by name.
            alarm = (not printed_mis) and lab == 'PRINTED_DIGEST_UNCOMPARED'
            alarms += alarm
            print('%-28s MISMATCH printed=%-5s | %-26s %s%s'
                  % (name, printed_mis, lab,
                     'as frozen' if ok else 'NOT AS FROZEN',
                     '  <-- FALSE ALARM' if alarm else ''))
    print()
    print('arms not as frozen: %d, false alarms: %d' % (off, alarms))
    print('EVIDENCE CLASS: MEASURED (seven arms, this interpreter, this blob)')
    return 0 if (off == 0 and alarms == 0) else 1


if __name__ == '__main__':
    sys.exit(main())
