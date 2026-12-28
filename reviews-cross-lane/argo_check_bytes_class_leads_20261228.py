"""ARGO check of HERMUZ's verdict (Research #984) on keeping-a-bytes-class-is-not-keeping-the-sequence-valid-20261222.
usage: python3 -I -B <this> <dir with tool_before.py tool_after.py tool_main.py>
Adds what #984 did not run: the 2-byte and 4-byte lead families, the current main tool, and two mutants of it
(control body disabled; comment-only neutral). Every arm is printed with its exit code and the byte the tool says it changed."""
import subprocess, sys, tempfile
from pathlib import Path
T = Path(sys.argv[1])
ID = 'a' * 40
CERTS = {'text_read': "import sys\nopen(sys.argv[1], encoding='utf-8').read()\nprint('MEASURED at head %s')\n" % ID,
         'guarded': "import sys\ntry:\n    open(sys.argv[1], encoding='utf-8').read()\nexcept Exception:\n    sys.exit(2)\nprint('MEASURED at head %s')\n" % ID}
SUBJ = {'ec_a0_seed': 'eca09c', 'ed_9f': 'ed9fbf', 'e1_80': 'e18480', 'f1_80': 'f1808080', 'f4_8f': 'f48fbfbf', 'f0_90': 'f0908080',
        'c2_80': 'c280', 'c3_a9': 'c3a9', 'ee_80': 'ee8080'}
main = (T / 'tool_main.py').read_text()
OLD = "    try:\n        data.decode('utf-8')\n    except UnicodeDecodeError:\n        return False\n    return True\n"
assert main.count(OLD) == 1
tools = {'before': (T / 'tool_before.py').read_text(), 'after': (T / 'tool_after.py').read_text(), 'main': main,
         'main_body_off': main.replace(OLD, "    return True\n"), 'main_neutral': main.replace(OLD, "    # neutral\n" + OLD)}
print('python', sys.version.split()[0])
wrong = {}
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    for t, src in tools.items():
        (d / (t + '.py')).write_text(src); compile(src, t, 'exec'); wrong[t] = []
        for s, hx in SUBJ.items():
            b = bytes.fromhex(hx) + b' report body\n'; b.decode('utf-8')
            p = d / ('s_%s.txt' % s)
            try: (bytes([b[0] ^ 1]) + b[1:]).decode('utf-8'); flip = 'valid'
            except UnicodeDecodeError: flip = 'BROKEN'
            for c, code in CERTS.items():
                p.write_bytes(b); (d / (c + '.py')).write_text(code)
                r = subprocess.run([sys.executable, '-I', '-B', str(d / (t + '.py')), str(d / (c + '.py')), '--subject', str(p), '--timeout', '60', '--', str(p)], capture_output=True, text=True, cwd=d, timeout=200)
                res = next((l for l in r.stdout.splitlines() if l.startswith('RESULT=')), '<no RESULT> ' + r.stderr[-80:])
                if r.returncode != 1: wrong[t].append((s, c, r.returncode))
                print('%-14s %-11s low-bit flip %-6s %-9s exit=%d %s' % (t, s, flip, c, r.returncode, res[:60]))
for t, w in wrong.items(): print('NOT_DEFECT %-14s %d of %d %s' % (t, len(w), len(SUBJ) * 2, w))
