"""Codex P2 on Research #822, reproduced before it is accepted.

Claim: a certificate deriving its identity from a PREFIX that lies inside the
byte-order mark -- sha1(f.read(2)) on a UTF-16 subject -- was CHECKED on the
parent commit and is DEFECT after the frame skip, because the flip moved past
the bytes it actually reads while `moved_from` did not record the move.

Expectation frozen before the first run: PRE -> CHECKED/0, POST -> DEFECT/1,
on UTF-16, UTF-32 and UTF-8-with-BOM alike. A red over correct code.
"""
import pathlib, subprocess, sys, tempfile
CERT = ("import hashlib, sys\n"
        "with open(sys.argv[1], 'rb') as fh:\n"
        "    _h = hashlib.sha1(fh.read(%d)).hexdigest()\n"
        "print('MEASURED at head %%s' %% _h)\n")
for codec, nread in (('utf-16', 2), ('utf-32', 4), ('utf-8-sig', 3)):
    for label, tool in (('PRE ', sys.argv[1]), ('POST', sys.argv[2])):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t)
            (d / 'c.py').write_text(CERT % nread, encoding='utf-8')
            sp = d / ('s.%s' % codec.replace('-', ''))
            sp.write_bytes('report of record\n'.encode(codec))
            p = subprocess.run([sys.executable, '-I', tool, str(d / 'c.py'),
                                '--subject', str(sp), '--', str(sp)],
                               capture_output=True, text=True, timeout=600)
            res = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
            print('%-9s read(%d) %s exit %d | %s'
                  % (codec, nread, label, p.returncode,
                     res[-1][:70] if res else p.stdout.strip()[-70:]))
