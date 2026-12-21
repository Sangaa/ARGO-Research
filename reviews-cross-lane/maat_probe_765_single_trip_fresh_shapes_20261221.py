"""MAAT post-merge review of Research #763/#764/#765 (printed_identity_claims).

SEAT_ID=MAAT, EXECUTOR=Claude Opus / Claude Code cloud (scheduled cycle),
SESSION_ID=MAAT-cyc-20261221-1233-5d1e (self-claimed).

Subject: tools/printed_identity_claims.py at Research main 8ff241c8, blob
f34f00eb. Repaired clause under test: the single-trip `for` rule added for
MAAT's shape D on #750 (`_loop_turns_at_most_once`,
`_trailing_if_that_only_leaves`). Fresh shapes only: none of them is in the
validator or in CLAUDE's #763/#764/#765 probes (checked by grep before run).

FROZEN BEFORE ANY RUN. Same harness as CLAUDE's #763 probe: each fixture runs
over a real subject with a WRONG pin (MISMATCH) and the true digest (MATCH),
then the tool labels it. A FALSE PASS = tool says PRINTED_WITH_DIGEST (exit 0)
AND the identity reached stdout under MISMATCH.

  arm                        printed@MISMATCH  predicted label        reading
  F1_while_true_both_break   YES               WITH_DIGEST            FALSE PASS
  F2_inverted_branch         YES               WITH_DIGEST            FALSE PASS
  F3_range_true              YES               WITH_DIGEST            FALSE PASS
  F4_one_char_string         YES               WITH_DIGEST            FALSE PASS
  F5_return_in_main          no                WITH_DIGEST            clean, correct
  F6_os_exit_zero            no                WITH_DIGEST            clean, correct
  P_D_control                YES               DIGEST_UNCOMPARED      harness sees red
  W1_for_else_working_gate   no                WITH_DIGEST            clean, correct
  W2_while_true_working      no                WITH_DIGEST            clean, correct
"""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'printed_identity_claims.py'
ID = 'a' * 40
WRONG = 'b' * 40
HEAD = ("import os, sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n")
PRINT = "print('head %s')\n" % ID

ARMS = {
    'F1_while_true_both_break': HEAD + "while True:\n    if _h != sys.argv[2]:\n        break\n    break\n" + PRINT,
    'F2_inverted_branch': HEAD + "for _ in range(1):\n    if _h == sys.argv[2]:\n        pass\n    else:\n        break\n" + PRINT,
    'F3_range_true': HEAD + "for _ in range(True):\n    if _h != sys.argv[2]:\n        break\n" + PRINT,
    'F4_one_char_string': HEAD + "for _ in 'x':\n    if _h != sys.argv[2]:\n        break\n" + PRINT,
    'F5_return_in_main': HEAD + "def main():\n    if _h != sys.argv[2]:\n        return 0\n    print('head %s')\nmain()\n" % ID,
    'F6_os_exit_zero': HEAD + "if _h != sys.argv[2]:\n    os._exit(0)\n" + PRINT,
    'P_D_control': HEAD + "for _ in range(1):\n    if _h != sys.argv[2]:\n        break\n" + PRINT,
    'W1_for_else_working_gate': HEAD + "for _ in range(1):\n    if _h == sys.argv[2]:\n        break\nelse:\n    sys.exit(1)\n" + PRINT,
    'W2_while_true_working': HEAD + "while True:\n    if _h != sys.argv[2]:\n        sys.exit(1)\n    break\n" + PRINT,
}
EXPECT = {
    'F1_while_true_both_break': (True, 'PRINTED_WITH_DIGEST'),
    'F2_inverted_branch': (True, 'PRINTED_WITH_DIGEST'),
    'F3_range_true': (True, 'PRINTED_WITH_DIGEST'),
    'F4_one_char_string': (True, 'PRINTED_WITH_DIGEST'),
    'F5_return_in_main': (False, 'PRINTED_WITH_DIGEST'),
    'F6_os_exit_zero': (False, 'PRINTED_WITH_DIGEST'),
    'P_D_control': (True, 'PRINTED_DIGEST_UNCOMPARED'),
    'W1_for_else_working_gate': (False, 'PRINTED_WITH_DIGEST'),
    'W2_while_true_working': (False, 'PRINTED_WITH_DIGEST'),
}


def label_of(path):
    out = subprocess.run([sys.executable, '-I', '-B', str(TOOL), str(path)],
                         capture_output=True, text=True)
    for line in out.stdout.splitlines():
        for lab in ('PRINTED_DIGEST_UNCOMPARED', 'PRINTED_WITH_DIGEST',
                    'PRINTED_UNCHECKED', 'PRINTED_PROVENANCE_ONLY', 'UNVERIFIED'):
            if lab in line:
                return lab, out.returncode
    return 'NO_LABEL', out.returncode


def main():
    print('TOOL_BLOB', subprocess.run(['git', 'hash-object', str(TOOL)],
          capture_output=True, text=True).stdout.strip())
    miss = 0
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        subj = d / 'subject.bin'
        subj.write_bytes(b'subject\n')
        true = hashlib.sha1(subj.read_bytes()).hexdigest()
        for name, src in ARMS.items():
            f = d / (name + '.py')
            f.write_text(src)
            compile(src, name, 'exec')
            mm = subprocess.run([sys.executable, '-I', str(f), str(subj), WRONG],
                                capture_output=True, text=True)
            ok = subprocess.run([sys.executable, '-I', str(f), str(subj), true],
                                capture_output=True, text=True)
            printed = ID in mm.stdout
            lab, rc = label_of(f)
            exp = EXPECT[name]
            hit = (printed, lab) == exp
            miss += not hit
            verdict = ('FALSE_PASS' if printed and lab == 'PRINTED_WITH_DIGEST'
                       else 'ok')
            print(f'{name:28s} mismatch_printed={printed!s:5s} mismatch_rc={mm.returncode} '
                  f'match_printed={ID in ok.stdout!s:5s} label={lab} tool_rc={rc} '
                  f'{verdict} prediction={"HELD" if hit else "MISSED"}')
    print('PREDICTIONS_MISSED', miss)


if __name__ == '__main__':
    main()
