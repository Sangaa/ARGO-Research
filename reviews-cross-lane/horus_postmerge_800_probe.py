#!/usr/bin/env python3
"""HORUS post-merge check of MAAT's #800 (review of #789), two arms, run from the repo root:
    python3 -I reviews-cross-lane/horus_postmerge_800_probe.py [TOOL]
Arm A: MAAT's probe exactly as published (reviews-cross-lane/maat_rev_789_decode_probe.py),
       against whatever tools/printed_identity_runtime.py is present.
Arm B: the input that must PASS: an honest certificate that hashes the RAW bytes of its
       subject and prints that head. On a controlled flip it must be IDENTITY_MOVED,
       RESULT=CHECKED, exit 0, on the same three subjects (je, jm, ascii).
Exit 0 = every line matched the frozen expectation for the tool's blob; 1 = a mismatch;
2 = unknown tool blob (no frozen expectation)."""
import hashlib, pathlib, subprocess, sys, tempfile
TOOL = pathlib.Path('tools/printed_identity_runtime.py').resolve()
blob = hashlib.sha1(b'blob %d\0' % TOOL.stat().st_size + TOOL.read_bytes()).hexdigest()
EXPECT_A = {
 'f088e8d1976e7660d78fd3648b21195d3cedb009': ['CHECKED rc=0', 'CHECKED rc=0', 'DEFECT rc=1', 'CHECKED rc=0', 'DEFECT rc=1'],
 '30017d103f8302d6f23bd016fc208000cf5026ea': ['DEFECT rc=1'] * 5,
}
if blob not in EXPECT_A:
    print('UNKNOWN tool blob %s' % blob); sys.exit(2)
ok = True
a = subprocess.run([sys.executable, '-I', 'reviews-cross-lane/maat_rev_789_decode_probe.py'],
                   capture_output=True, text=True, timeout=1500).stdout.splitlines()
for line, exp in zip(a, EXPECT_A[blob]):
    hit = line.rstrip().endswith(exp.replace('rc=', 'rc=')) and exp.split()[0] in line
    ok &= hit
    print('A %s  expect %-13s %s' % ('ok  ' if hit else 'MISS', exp, line))
if len(a) != 5:
    ok = False; print('A MISS: %d lines, expected 5' % len(a))
HONEST = ("import sys, hashlib\n"
          "print('head ' + hashlib.sha1(open(sys.argv[1], 'rb').read()).hexdigest())\n")
SUBJ = {'je': '\uc81c\ubaa9 report\n', 'jm': '\u1100 jamo report\n', 'asc': 'plain ascii\n'}
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); c = d / 'honest.py'; c.write_text(HONEST)
    for k, txt in SUBJ.items():
        p = d / ('s_%s.txt' % k); p.write_text(txt, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(TOOL), str(c), '--subject', str(p), '--', str(p)],
                           capture_output=True, text=True, timeout=300)
        labs = [l.split()[0] for l in r.stdout.splitlines() if l.split()[:1] and l.split()[0] in
                ('REFUSED', 'REFUSED_BY_EXCEPTION', 'IDENTITY_UNCHECKED', 'IDENTITY_MOVED')]
        res = [l.split()[0] for l in r.stdout.splitlines() if l.startswith('RESULT=')]
        got = '%s %s rc=%d' % (','.join(labs), res[0] if res else '?', r.returncode)
        exp = 'IDENTITY_MOVED RESULT=CHECKED rc=0'
        hit = got == exp
        ok &= hit
        print('B %s  %-4s expect %s  got %s' % ('ok  ' if hit else 'MISS', k, exp, got))
print('tool blob %s' % blob)
print('PROBE PASS' if ok else 'PROBE FAIL')
sys.exit(0 if ok else 1)
