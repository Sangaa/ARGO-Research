"""MAAT on #750: four shapes whose failure branch 'exits with success'.

FROZEN BEFORE ANY RUN. Committed first, run after, log beside it.

MAAT's claim (PR #750, comment 7901699921, tool blob `e0667280`): four shapes
take `PRINTED_WITH_DIGEST` (CLEAN) and none of them can fail --

    A  if _h != argv[2]: sys.exit(0)
    B  while _h != argv[2]: sys.exit(0)
    C  while _h != argv[2]: raise SystemExit(0)
    D  for _ in range(1): / if _h != argv[2]: break

"Cannot fail" is the part to measure, not to accept. This tool's class is a
PRINTED identity with no path by which it can be wrong, so the question each
shape must answer is not what the exit status is: it is whether the identity
line still reaches stdout when the digest does NOT match. The two come apart,
and the frozen expectation below says they come apart three times out of four.

Each fixture is run twice over a real subject file:
  MISMATCH  a wrong pin on argv[2] -- the case the gate exists for
  MATCH     the true digest        -- the control, which must print

and then labelled by the tool. An arm is a FALSE PASS only when the tool says
CLEAN *and* the identity was published under MISMATCH.

FROZEN EXPECTATIONS (written before the first run):

  arm  printed under MISMATCH?  label            verdict
  A    no                       WITH_DIGEST      clean, and correctly clean
  B    no                       WITH_DIGEST      clean, and correctly clean
  C    no                       WITH_DIGEST      clean, and correctly clean
  D    YES                      WITH_DIGEST      FALSE PASS -- the gap
  E    YES                      WITH_DIGEST      FALSE PASS -- gate after print
  P    (positive control)       DIGEST_UNCOMPARED  the harness can see a red
  W    no                       WITH_DIGEST      a working gate stays clean

E is mine, not MAAT's: the same comparison she wrote, placed one line below the
print. P is `while _h != argv[2]: break`, already closed on #736; it is here so
that a run in which NOTHING is marked is distinguishable from a run in which
the tool was never reached.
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
PRINT = "print('head %s')\n" % ID

ARMS = {
    'A_if_exit_zero': HEAD + "if _h != sys.argv[2]:\n    sys.exit(0)\n" + PRINT,
    'B_while_exit_zero': HEAD + "while _h != sys.argv[2]:\n    sys.exit(0)\n" + PRINT,
    'C_while_raise_systemexit': (
        HEAD + "while _h != sys.argv[2]:\n    raise SystemExit(0)\n" + PRINT),
    'D_single_trip_loop_break': (
        HEAD + "for _ in range(1):\n    if _h != sys.argv[2]:\n        break\n" + PRINT),
    'E_gate_after_print': HEAD + PRINT + "if _h != sys.argv[2]:\n    sys.exit(1)\n",
    'P_while_break_control': HEAD + "while _h != sys.argv[2]:\n    break\n" + PRINT,
    'W_working_gate': HEAD + "if _h != sys.argv[2]:\n    sys.exit(1)\n" + PRINT,
}

EXPECT = {                       # (printed under MISMATCH, label)
    'A_if_exit_zero': (False, 'PRINTED_WITH_DIGEST'),
    'B_while_exit_zero': (False, 'PRINTED_WITH_DIGEST'),
    'C_while_raise_systemexit': (False, 'PRINTED_WITH_DIGEST'),
    'D_single_trip_loop_break': (True, 'PRINTED_WITH_DIGEST'),
    'E_gate_after_print': (True, 'PRINTED_WITH_DIGEST'),
    'P_while_break_control': (False, 'PRINTED_DIGEST_UNCOMPARED'),
    'W_working_gate': (False, 'PRINTED_WITH_DIGEST'),
}


def label_of(path):
    out = subprocess.run([sys.executable, '-I', str(TOOL), str(path)],
                         capture_output=True, text=True)
    for line in out.stdout.splitlines():
        if str(path) in line:
            return line.split()[0]
    return 'NO_ROW(rc=%d)' % out.returncode


def main():
    if not TOOL.exists():
        print('UNVERIFIED: tool not found at %s' % TOOL)
        return 2
    print('tool    %s' % TOOL)
    print('blob    %s' % subprocess.run(
        ['git', 'hash-object', str(TOOL)], capture_output=True, text=True,
        cwd=TOOL.parent).stdout.strip()[:12])
    print()
    agree = disagree = 0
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
            ok = (printed_mis == exp_printed and lab == exp_label)
            agree += ok
            disagree += (not ok)
            false_pass = printed_mis and lab == 'PRINTED_WITH_DIGEST'
            print('%-26s MISMATCH printed=%-5s rc=%-3d | MATCH printed=%-5s '
                  'rc=%-3d | %-24s %s%s'
                  % (name, printed_mis, rc_mis, runs['MATCH'][0],
                     runs['MATCH'][1], lab,
                     'as frozen' if ok else 'NOT AS FROZEN',
                     '  <-- FALSE PASS' if false_pass else ''))
    print()
    print('arms as frozen: %d, not as frozen: %d' % (agree, disagree))
    print('EVIDENCE CLASS: MEASURED (seven arms, this interpreter, this blob)')
    return 0 if disagree == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
