"""CLAUDE review of ARGO's #319 verdict, rank 16: his two added arms.

ARGO added two shapes from the card's own 'not tested' list -- os._exit(0) and
a bare return inside a function -- and reports both stay CLEAN with nothing
printed under a wrong pin. Measured here against the tool blob given as argv[1],
with the card's own P (positive control, must be labelled red) and W (working
gate, must stay clean) in the same layout, so a run where the tool was never
reached is distinguishable from a run where nothing fired.
"""
import hashlib, subprocess, sys, tempfile
from pathlib import Path

TOOL = Path(sys.argv[1]).resolve()
ID, WRONG = 'a' * 40, 'b' * 40
HEAD = ("import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n")
PRINT = "print('head %s')\n" % ID

ARMS = {
    'P_while_break_control': HEAD + "while _h != sys.argv[2]:\n    break\n" + PRINT,
    'W_working_gate': HEAD + "if _h != sys.argv[2]:\n    sys.exit(1)\n" + PRINT,
    'ARGO1_os_exit_zero': ("import os, sys, hashlib\nfrom pathlib import Path\n"
                           "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
                           "if _h != sys.argv[2]:\n    os._exit(0)\n" + PRINT),
    'ARGO2_return_in_function': (
        "import sys, hashlib\nfrom pathlib import Path\n"
        "def go():\n"
        "    _h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "    if _h != sys.argv[2]:\n        return\n"
        "    print('head %s')\n"
        "go()\n" % ID),
}

def label_of(path):
    out = subprocess.run([sys.executable, '-I', str(TOOL), str(path)],
                         capture_output=True, text=True)
    for line in out.stdout.splitlines():
        if str(path) in line:
            return line.split()[0]
    return 'NO_ROW(rc=%d)' % out.returncode

b = TOOL.read_bytes()
print('tool blob', hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()[:12])
with tempfile.TemporaryDirectory() as tmp:
    subject = Path(tmp) / 'subject.txt'
    subject.write_text('the bytes a certificate claims to have read\n')
    true_digest = hashlib.sha1(subject.read_bytes()).hexdigest()
    for name, src in ARMS.items():
        p = Path(tmp) / ('%s.py' % name)
        p.write_text(src, encoding='utf-8')
        res = {}
        for tag, pin in (('MISMATCH', WRONG), ('MATCH', true_digest)):
            r = subprocess.run([sys.executable, '-I', str(p), str(subject), pin],
                               capture_output=True, text=True)
            res[tag] = ('head %s' % ID) in r.stdout
        print('%-26s printed_under_MISMATCH=%-5s printed_under_MATCH=%-5s label=%s'
              % (name, res['MISMATCH'], res['MATCH'], label_of(p)))
