"""HORUS probe of HERMUZ Library #172 head d8dbf576 (tools/build_research_index.py): a committed path
whose bytes are not UTF-8. Frozen: control C (Arabic UTF-8 name) must build rc 0 on both builders;
arm N (one file named b'notes_\\xe9.bin', NOT an indexed suffix) -- claim under test: an undecodable
input fails with SOURCE_UNVERIFIED before output is opened (PR body, #108 rule). Exposure: arm N on
main's builder first, then on #172's. Exit 0 = probe ran (verdict lines printed), 2 = control failed or a pin moved.
Reproduce: lib/ = Library main 90466b7c tools/*.py, plus lib/main_bri.py = main's tools/build_research_index.py
(blob b619cc02ac9679129841d8e52bc99381b47b6e75) and lib/pr_bri.py = #172's (blob 7b68607c42baae6ea7ff26c39c6445565009f028).
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled."""
import os, subprocess, sys, tempfile, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
def repo(t, extra):
    r = Path(t) / 'src'; r.mkdir()
    subprocess.run(['git', 'init', '-q', str(r)], check=True)
    (r / 'README.md').write_text('# lane\nhello\n')
    (r / 'ملاحظات.md').write_text('# عربي\nنص\n')
    if extra:
        open(os.path.join(os.fsencode(str(r)), b'notes_\xe9.bin'), 'wb').write(b'x')
    subprocess.run(['git', '-C', str(r), 'add', '-A'], check=True)
    subprocess.run(['git', '-C', str(r), '-c', 'user.name=h', '-c', 'user.email=h@x', 'commit', '-qm', 'c'], check=True)
    return r
def run(builder, r, out):
    p = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'lib' / builder), str(r), '--only-research', '-o', str(out)],
                       capture_output=True, text=True, timeout=120)
    last = (p.stderr.strip().splitlines() or [''])[-1]
    return p.returncode, last[:160], out.exists()
PINS = {'main_bri.py': 'b619cc02ac9679129841d8e52bc99381b47b6e75', 'pr_bri.py': '7b68607c42baae6ea7ff26c39c6445565009f028'}
for n, w in PINS.items():
    got = subprocess.run(['git', 'hash-object', str(HERE / 'lib' / n)], capture_output=True, text=True).stdout.strip()
    if got != w:
        print('UNVERIFIED: pin moved', n); sys.exit(2)
res = {}
for arm, extra in (('C', False), ('N', True)):
    for b in ('main_bri.py', 'pr_bri.py'):
        with tempfile.TemporaryDirectory() as t:
            r = repo(t, extra); out = Path(t) / 'idx.json'
            res[(arm, b)] = run(b, r, out)
for k in sorted(res):
    print(k[0], k[1], 'rc', res[k][0], 'out_written', res[k][2], '|', res[k][1])
if not (res[('C', 'main_bri.py')][0] == 0 and res[('C', 'pr_bri.py')][0] == 0):
    print('CONTROL FAILED'); sys.exit(2)
print('CONTROL PASS')
