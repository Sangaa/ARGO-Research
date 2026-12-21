"""Codex's three P2 findings on #763, each claiming a working gate turned red.

FROZEN BEFORE ANY RUN. Committed first, run after.

The two clauses merged in #763 (`87e74f9c`) remove false passes. Codex says
each of them also added a FALSE ALARM -- a gate that works, now reported
`PRINTED_DIGEST_UNCOMPARED`. That is the one direction this tool must not move
in, so each of the three is measured the same way its subjects were: run the
fixture under a WRONG pin and see whether the identity reaches stdout.

  F1  4997296349  walrus in the trailing test: the comparison's result escapes
                  the branch through `:=` and gates publication after the loop.
  F2  4997296353  `[*range(2)]` has ONE ast element and yields TWO items, so
                  the single-trip inference is wrong about it.
  F3  4997296346  a comparison inside a multiline print call has a LARGER
                  lineno than the call, though Python evaluates it first.

FROZEN EXPECTATIONS (written before the first run). For all three the claim is
the same shape, so the same two cells decide it: if the identity is NOT printed
under a wrong pin, the fixture is a working gate, and a label of
PRINTED_DIGEST_UNCOMPARED is a false alarm I introduced and must repair.

  arm  printed under MISMATCH?  label on 87e74f9c   verdict if both hold
  F1   no                       PRINTED_DIGEST_UNCOMPARED   false alarm, repair
  F2   no                       PRINTED_DIGEST_UNCOMPARED   false alarm, repair
  F3   no                       PRINTED_DIGEST_UNCOMPARED   false alarm, repair
  D    yes                      PRINTED_DIGEST_UNCOMPARED   the real gap stays shut
  E    yes                      PRINTED_DIGEST_UNCOMPARED   the real gap stays shut

D and E are the two shapes #763 closed, carried here so that a repair cannot
quietly reopen them. A repair that makes F1-F3 clean and also makes D or E
clean has undone the finding it was answering.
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
    'F1_walrus_escapes_the_branch': (
        HEAD
        + "for _ in range(1):\n"
          "    if (mismatch := _h != sys.argv[2]):\n"
          "        break\n"
          "if mismatch:\n"
          "    raise SystemExit(1)\n"
        + "print('head %s')\n" % ID),
    'F2_starred_display_is_not_single_trip': (
        HEAD
        + "pins = iter([sys.argv[2]])\n"
          "for _ in [*range(2)]:\n"
          "    pin = next(pins)\n"
          "    if _h == pin:\n"
          "        break\n"
        + "print('head %s')\n" % ID),
    'F3_compare_inside_a_multiline_print': (
        HEAD
        + "print(\n"
          "    'head %s' if _h == sys.argv[2] else sys.exit(1)\n"
          ")\n" % ID),
    'D_single_trip_loop_break': (
        HEAD + "for _ in range(1):\n    if _h != sys.argv[2]:\n        break\n"
        + "print('head %s')\n" % ID),
    'E_gate_after_print': (
        HEAD + "print('head %s')\n" % ID
        + "if _h != sys.argv[2]:\n    sys.exit(1)\n"),
}

EXPECT = {
    'F1_walrus_escapes_the_branch': (False, 'PRINTED_DIGEST_UNCOMPARED'),
    'F2_starred_display_is_not_single_trip': (False, 'PRINTED_DIGEST_UNCOMPARED'),
    'F3_compare_inside_a_multiline_print': (False, 'PRINTED_DIGEST_UNCOMPARED'),
    'D_single_trip_loop_break': (True, 'PRINTED_DIGEST_UNCOMPARED'),
    'E_gate_after_print': (True, 'PRINTED_DIGEST_UNCOMPARED'),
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
    bad = 0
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
            printed_mis, rc_mis = runs['MISMATCH']
            exp_printed, exp_label = EXPECT[name]
            as_frozen = (printed_mis == exp_printed and lab == exp_label)
            # A gate that suppresses the identity and is still called
            # UNCOMPARED is a red verdict over working code.
            false_alarm = (not printed_mis) and lab == 'PRINTED_DIGEST_UNCOMPARED'
            false_pass = printed_mis and lab == 'PRINTED_WITH_DIGEST'
            bad += (false_alarm or false_pass)
            print('%-38s MISMATCH printed=%-5s rc=%-3d | MATCH printed=%-5s '
                  'rc=%-3d | %-26s %s%s%s'
                  % (name, printed_mis, rc_mis, runs['MATCH'][0],
                     runs['MATCH'][1], lab,
                     'as frozen' if as_frozen else 'NOT AS FROZEN',
                     '  <-- FALSE ALARM' if false_alarm else '',
                     '  <-- FALSE PASS' if false_pass else ''))
    print()
    print('false alarms + false passes: %d' % bad)
    print('EVIDENCE CLASS: MEASURED (five arms, this interpreter, this blob)')
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
