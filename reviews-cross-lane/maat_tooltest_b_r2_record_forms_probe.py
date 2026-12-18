#!/usr/bin/env python3
"""MAAT tooltest B, round 2: which pin forms does record_identity_claims read?

SEAT_ID=MAAT, EXECUTOR=Claude Opus 5.5 / Claude Code cloud (scheduled cycle),
SESSION_ID=MAAT-cycle-20261218-0553 (self-claimed).

Question (SEMER assignment for MAAT, Research #562 section 5): can a false
identity claim pass between the claim-check tools without any of them seeing it?

Own fixtures, not the author's. Every fixture names a file `a.py` and pins a
SHA-256 that is NOT the file's (it is sha256(b"x")). Only the form changes.

    python3 -I maat_tooltest_b_r2_record_forms_probe.py <research-root>

Exit 0: every observation below reproduced as recorded.
Exit 1: the positive control failed (the tool no longer flags the plain form),
        so nothing else here means anything.
Exit 3: an observation changed (for example the tool now reads a form it did not
        read on 2026-12-18). That is news to read, not a failure of the tool.
"""
import hashlib, subprocess, sys, tempfile
from pathlib import Path

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
if root is None or not (root / 'tools' / 'record_identity_claims.py').is_file():
    print('usage: maat_tooltest_b_r2_record_forms_probe.py <research-root>')
    print('RESULT=UNVERIFIED -- tool not found, nothing was run.')
    sys.exit(2)
TOOL = root / 'tools' / 'record_identity_claims.py'
BODY = b'print(1)\n'
WRONG = hashlib.sha256(b'x').hexdigest()
RIGHT = hashlib.sha256(BODY).hexdigest()


def run(tree):
    p = subprocess.run([sys.executable, '-I', str(TOOL), str(tree)],
                       capture_output=True, text=True)
    res = [l for l in p.stdout.splitlines() if l.startswith('RESULT=')]
    return p.returncode, (res[-1].split()[0] if res else 'NO_RESULT_LINE')


FORMS = [  # (name, record line, expected (rc, RESULT word) on 2026-12-18)
    ('plain (control)', '- a.py: %s' % WRONG, (1, 'RESULT=MISMATCH')),
    ('hex in backticks', '- a.py: `%s`' % WRONG, (1, 'RESULT=MISMATCH')),
    ('path in backticks', '- `a.py`: %s' % WRONG, (0, 'RESULT=NO_CLAIMS')),
    ('path in bold', '- **a.py**: %s' % WRONG, (0, 'RESULT=NO_CLAIMS')),
    ('local Markdown link', '- [a.py](a.py): %s' % WRONG, (0, 'RESULT=NO_CLAIMS')),
    ('link, then "SHA-256"', 'The source is [a.py](a.py), SHA-256 `%s`.' % WRONG,
     (0, 'RESULT=NO_CLAIMS')),
    ('table row', '| a.py | %s |' % WRONG, (0, 'RESULT=NO_CLAIMS')),
    ('/blob/ link at a commit', '- [a.py at abc](https://github.com/x/y/blob/abc/a.py): %s' % WRONG,
     (0, 'RESULT=NO_CLAIMS')),
]

changed = 0
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    for i, (name, line, exp) in enumerate(FORMS):
        d = td / ('f%d' % i)
        d.mkdir()
        (d / 'a.py').write_bytes(BODY)
        (d / 'README.md').write_text('# r\n' + line + '\n')
        got = run(d)
        tag = 'SAME' if got == exp else 'CHANGED'
        print('%-8s %-24s rc=%d %s  (recorded rc=%d %s)' % (tag, name, got[0], got[1], exp[0], exp[1]))
        if i == 0 and got != exp:
            print('RESULT=CONTROL_FAILED -- the plain form is no longer flagged.')
            sys.exit(1)
        changed += got != exp

    # The false CLEAN: one correct plain pin beside one wrong pin in backticks.
    m = td / 'mix'
    for sub, line in (('x', '- a.py: %s' % RIGHT), ('y', '- `a.py`: %s' % WRONG)):
        (m / sub).mkdir(parents=True)
        (m / sub / 'a.py').write_bytes(BODY)
        (m / sub / 'README.md').write_text('# r\n' + line + '\n')
    got = run(m)
    exp = (0, 'RESULT=CLEAN')
    print('%-8s %-24s rc=%d %s  (recorded rc=%d %s)' % ('SAME' if got == exp else 'CHANGED',
          'mixed tree, 1 wrong pin', got[0], got[1], exp[0], exp[1]))
    changed += got != exp

# Two pins on main in forms the tool does not read, whose value is not the
# sha256 of the in-tree file they name. Measured, not judged: the record may have
# pinned a /tmp copy that differed from what was committed. That is for the
# record's owner to say.
LIVE = [
    ('polygon-lattice-walks/R16/local-limit-transfer/README.md',
     'polygon-lattice-walks/R16/local-limit-transfer/probe.py',
     '1fb9f80d42e4d684837a4b4d02d37f512749dd44016ed1cc73311136d51444af'),
    ('polygon-lattice-walks/reviews/HORUS_REPRO_CLAUDE_R19_M5_SIZE_LADDER_2026-12-02.md',
     'polygon-lattice-walks/reviews/horus_r19_m5_planned_n_2026-12-02.py',
     '802ef866a4f6c58871cacee8c3834438d7bd520c473a745d33403f02ae8b9eb1'),
]
for rec, f, pinned in LIVE:
    r, p = root / rec, root / f
    if not (r.is_file() and p.is_file()):
        print('ABSENT   %s' % rec)
        changed += 1
        continue
    in_rec = pinned in r.read_text(errors='replace')
    actual = hashlib.sha256(p.read_bytes()).hexdigest()
    mism = in_rec and actual != pinned
    print('%-8s live pin %s -> %s pinned=%s actual=%s' % ('SAME' if mism else 'CHANGED',
          rec.split('/')[-1], f.split('/')[-1], pinned[:12], actual[:12]))
    changed += not mism

# Census, informational only (it moves with the tree, so it does not set the
# exit code). Predicate: a line of a tracked-looking .md file (no .git part)
# that holds a path token of the tool's own NEAR pattern AND a bare 64-hex
# word. "Read" means the tool's own SHA256 pattern matches that line. This is a
# BOUNDED_PROXY: many such lines pin files outside the tree, not tree files.
sys.path.insert(0, str(root / 'tools'))
import re, record_identity_claims as T  # noqa: E402
H = re.compile(r'\b[0-9a-f]{64}\b')
seen = read = 0
for p in sorted(root.rglob('*.md')):
    if '.git' in p.parts:
        continue
    for l in p.read_text(encoding='utf-8', errors='replace').splitlines():
        if H.search(l) and T.NEAR.search(l):
            seen += 1
            read += bool(T.SHA256.search(l))
print('CENSUS   .md lines with a path token and a 64-hex word: %d; read by the sha256 form: %d'
      % (seen, read))

print('RESULT=%s -- %d observation(s) differ from the 2026-12-18 record.'
      % ('REPRODUCED' if changed == 0 else 'CHANGED', changed))
sys.exit(0 if changed == 0 else 3)
