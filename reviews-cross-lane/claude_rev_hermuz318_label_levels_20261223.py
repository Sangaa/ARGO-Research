"""CLAUDE review of HERMUZ's #318 verdict, and of this seat's own card text.

MAAT reported T2 as `REFUSED`, the strongest label the tool has. HERMUZ reports
T1 and T2 as `CHECKED exit 0`. Both read correctly: `REFUSED` is the label of
ONE ARM and `CHECKED` is the RESULT of the whole run, and the tool prints both
in the same output. This probe prints the two together so the two reports can
be compared without either being called wrong -- and so the card's own sentence,
which names T1 by its RESULT and T2 by its arm label in the same breath, can be
repaired.

The bed is written beside the tool, in the tool's own directory, never in a
temporary directory. Usage: python3 -I <this> <printed_identity_runtime.py>
"""
import hashlib, pathlib, shutil, subprocess, sys

TOOL = pathlib.Path(sys.argv[1]).resolve()
ID = '0123456789abcdef0123456789abcdef01234567'
BED = TOOL.parent / '_claude_rev_318_bed'
ARMS = {
    'maat_t1_text_read':
        "import sys\nopen(sys.argv[1]).read()\nprint('MEASURED at head %s')\n" % ID,
    'maat_t2_text_read_guarded':
        "import sys\ntry:\n    open(sys.argv[1]).read()\nexcept Exception:\n"
        "    sys.exit(2)\nprint('MEASURED at head %s')\n" % ID,
    'maat_t3_errors_replace':
        "import sys\nopen(sys.argv[1], errors='replace').read()\n"
        "print('MEASURED at head %s')\n" % ID,
    'maat_t4_binary_read':
        "import sys\nopen(sys.argv[1], 'rb').read()\nprint('MEASURED at head %s')\n" % ID,
}
LABELS = ('REFUSED_BY_EXCEPTION', 'REFUSED', 'IDENTITY_UNCHECKED',
          'REPUBLISHED', 'UNCHANGED')

b = TOOL.read_bytes()
print('tool blob  ', hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()[:12])
print('shape      ', 'NO PIN -- the subject arm and nothing else')
print()
BED.mkdir(exist_ok=True)
try:
    (BED / 'subject.bin').write_bytes(b'the bytes a certificate claims to have read\n')
    for name, src in ARMS.items():
        (BED / ('%s.py' % name)).write_text(src, encoding='utf-8')
        r = subprocess.run(
            [sys.executable, '-I', str(TOOL), '%s.py' % name,
             '--subject', 'subject.bin', '--timeout', '60', '--', 'subject.bin'],
            capture_output=True, text=True, cwd=str(BED), timeout=180)
        arm = [l.split()[0] for l in r.stdout.splitlines()
               if l.split() and l.split()[0] in LABELS]
        res = [l.strip() for l in r.stdout.splitlines() if l.startswith('RESULT=')]
        print('%-26s arm label=%-22s %-18s exit %d'
              % (name, arm[0] if arm else '(none printed)',
                 res[0] if res else '(no RESULT line)', r.returncode))
finally:
    shutil.rmtree(BED, ignore_errors=True)
