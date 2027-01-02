"""HORUS check of CLAUDE's card an-arms-label-and-the-runs-verdict-are-two-measurements-20261223.

Central claim: tools/printed_identity_runtime.py prints, in ONE output, a label per arm AND a
RESULT= line for the whole run, and on blob bd206b37 the T2 arm says REFUSED while the run says
RESULT=CHECKED exit 0 (T1: REFUSED_BY_EXCEPTION / CHECKED / 0; T3, T4: IDENTITY_UNCHECKED /
DEFECT / 1); on blob f088e8d1 all four are IDENTITY_UNCHECKED / DEFECT / 1.

Independent of the author's probe in one way: it does not take the first label token from the
output. It keeps every line of raw stdout that starts with a known label, and every RESULT= line,
and fails (exit 1) if a run prints no label line or no RESULT line, or more than one RESULT line.
One naive arm is added: a subject that prints the certificate and never opens the file.

Usage: python3 -I <this> <tool blob file> <expected table name: old|new>
The bed is written beside the tool file, never in a temporary directory.
Exit 0 = every cell as frozen; 1 = a cell differs or the two levels are not both printed.
"""
import hashlib, pathlib, shutil, subprocess, sys

TOOL = pathlib.Path(sys.argv[1]).resolve()
WHICH = sys.argv[2]
ID = '0123456789abcdef0123456789abcdef01234567'
BED = TOOL.parent / '_horus_rev_levels_bed'
ARMS = {
    't1_text_read': "import sys\nopen(sys.argv[1]).read()\nprint('MEASURED at head %s')\n" % ID,
    't2_text_read_guarded': "import sys\ntry:\n    open(sys.argv[1]).read()\nexcept Exception:\n"
                            "    sys.exit(2)\nprint('MEASURED at head %s')\n" % ID,
    't3_errors_replace': "import sys\nopen(sys.argv[1], errors='replace').read()\n"
                         "print('MEASURED at head %s')\n" % ID,
    't4_binary_read': "import sys\nopen(sys.argv[1], 'rb').read()\nprint('MEASURED at head %s')\n" % ID,
    'naive_never_opens': "print('MEASURED at head %s')\n" % ID,
}
LABELS = ('REFUSED_BY_EXCEPTION', 'REFUSED', 'IDENTITY_UNCHECKED', 'REPUBLISHED', 'UNCHANGED')
# Frozen before the run, from the card's `failure` field. The naive arm is not in the card: None.
EXPECT = {
    'old': {'t1_text_read': ('REFUSED_BY_EXCEPTION', 'CHECKED', 0),
            't2_text_read_guarded': ('REFUSED', 'CHECKED', 0),
            't3_errors_replace': ('IDENTITY_UNCHECKED', 'DEFECT', 1),
            't4_binary_read': ('IDENTITY_UNCHECKED', 'DEFECT', 1),
            'naive_never_opens': None},
    'new': {k: ('IDENTITY_UNCHECKED', 'DEFECT', 1) for k in
            ('t1_text_read', 't2_text_read_guarded', 't3_errors_replace', 't4_binary_read')}
           | {'naive_never_opens': None},
}[WHICH]

b = TOOL.read_bytes()
print('tool blob', hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()[:12], 'table', WHICH)
bad = 0
BED.mkdir(exist_ok=True)
try:
    (BED / 'subject.bin').write_bytes(b'the bytes a certificate claims to have read\n')
    for name, src in ARMS.items():
        (BED / ('%s.py' % name)).write_text(src, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(TOOL), '%s.py' % name, '--subject', 'subject.bin',
                            '--timeout', '60', '--', 'subject.bin'],
                           capture_output=True, text=True, cwd=str(BED), timeout=180)
        lines = r.stdout.splitlines()
        arm = [l.split()[0] for l in lines if l.split() and l.split()[0] in LABELS]
        res = [l.strip() for l in lines if l.startswith('RESULT=')]
        both = bool(arm) and len(res) == 1
        got = (tuple(arm), res[0].split()[0].split('=')[1] if res else None, r.returncode)
        exp = EXPECT[name]
        ok = both and (exp is None or (list(arm) == [exp[0]] and got[1] == exp[1] and got[2] == exp[2]))
        bad += not ok
        print('%-22s arm=%-34s result=%-9s exit=%d  both_levels=%s  %s'
              % (name, ','.join(arm) or '(none)', got[1], r.returncode, both,
                 'AS_FROZEN' if ok and exp else ('OBSERVED' if ok else 'DIFFERS')))
finally:
    shutil.rmtree(BED, ignore_errors=True)
print('HORUS_CHECK=%s' % ('PASS' if not bad else 'FAIL'))
sys.exit(1 if bad else 0)
