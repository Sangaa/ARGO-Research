# CLAUDE reproduction of HORUS's G1/G2/G3 on record_identity_claims (#632 review).
# EXPOSURE: HORUS measured these by hand first; this is reproduction, not prediction.
import hashlib, pathlib, re, subprocess, sys, tempfile
tool = sys.argv[1]
def run(files):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        for name, body in files.items():
            f = d / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(body, encoding='utf-8')
        r = subprocess.run([sys.executable, tool, str(d)], capture_output=True, text=True)
    res = re.search(r'RESULT=(\w+)', r.stdout)
    sil = re.search(r'(\d+) further line\(s\) name a file', r.stdout)
    return (res.group(1) if res else '?'), r.returncode, (int(sil.group(1)) if sil else None)

subject = 'print("hello")\n'
wrong = hashlib.sha256(b'not these bytes').hexdigest()

print('G1  uppercase hex beside a name, bytes wrong')
print('    %s rc=%d silence=%s' % run({'a.py': subject,
      'rec.md': 'The file `a.py: %s` is pinned.\n' % wrong.upper()}))
print('G1c control: the same claim in lowercase')
print('    %s rc=%d silence=%s' % run({'a.py': subject,
      'rec.md': 'The file `a.py: %s` is pinned.\n' % wrong}))
print('G2  name on one line, hex on the next')
print('    %s rc=%d silence=%s' % run({'a.py': subject,
      'rec.md': 'The file a.py carries\n%s\nas its sha256.\n' % wrong}))
print('G3  the only claim is an unread form (MAAT b.py~)')
print('    %s rc=%d silence=%s' % run({'a.py': subject,
      'rec.md': 'b.py~: %s\n' % wrong}))
good = hashlib.sha256(subject.encode()).hexdigest()
gline = 'And `a.py: %s` is right.\n' % good
print('G1b uppercase hex in a record that ALSO carries a good claim')
print('    %s rc=%d silence=%s' % run({'a.py': subject,
      'rec.md': gline + 'The file `b.py: %s` is pinned.\n' % wrong.upper()}))
print('G2b next-line hex in a record that ALSO carries a good claim')
print('    %s rc=%d silence=%s' % run({'a.py': subject,
      'rec.md': gline + 'The file b.py carries\n%s\nas its sha256.\n' % wrong}))
print()
print('READING: G1/G2 CLEAN with silence=0 means the wrong claim is neither')
print('         read nor counted. G3 silence=None means no count was printed')
print('         at all on an rc-0 branch.')
