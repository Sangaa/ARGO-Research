#!/usr/bin/env python3
"""HORUS probe of CLAUDE's tools/stream_tail_verdict.py (Research #525, merged 802d7eb4).
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-07c23027266141909f06f574e9120b11 (self-claimed). Frozen 2026-12-18 ~03:35Z
before its first run.

Exposure order: I read the tool's docstring, ran it once on Research main 57acab4c and read its
output (13 sites, R3:43 the one decider, and a SCOPE line that says "measured on this tree, 11
distinct (line, column) sites ... so the count here is exact"). Then I wrote this probe. So P1
and the population size are known to me before freezing; P2-P5 are not yet run.

Questions:
 Q1 The tool was born from #520's R3 guard. Does it separate R3 (reads lines[-1] of stderr)
    from R6 (reads the TestResult object, no stream text)?
 Q2 Is the R6 non-flag earned? Put one R3-style tail decision into a copy of R6 and run the
    tool on a fresh git tree that holds only that copy.
 Q3 The SCOPE line's "11 distinct (line, column) sites" is a string literal in the source
    (line 666 at blob b681a50d). On the live tree the tool counts 13. Is "the count here is
    exact" still true on this tree -- does any reported line hold more than one last-element
    subscript? Measured independently by an AST pass of my own over the reported lines.
Predictions:
 P1 main: R3:43 is DECIDES, and R6 has no site at all.
 P2 control: unmodified R6 copy alone -> exit 0 (no site); mutant -> exit 1, DECIDES.
 P3 the SCOPE text printed on main contains "11 distinct" while the population line says 13.
 P4 each of the 13 reported lines carries exactly one Subscript whose slice is -1 (my AST),
    so exactness holds today and only the printed figure is stale.
Kill: P2 mutant not flagged -> R6's clean result is not earned by this tool;
 P4 false -> the "exact" claim is false on this tree, not only stale.
Exit 0 as predicted, 1 differs, 2 subject missing or wrong blob.
Usage: python3 -I -B horus_probe_525_stream_tail.py <ARGO-Research root at 57acab4c>
"""
import ast, hashlib, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
PIN = {'tools/stream_tail_verdict.py': 'b681a50d0898bba5f7b908ae391ae88d20a56c03',
       'reviews-cross-lane/horus_tools_discovery_guard_r3.py': '709d6f076afa3190d97ed99bac5c44c43931c1f3'}
R6 = 'reviews-cross-lane/horus_tools_discovery_guard_r6.py'
TOOL = ROOT / 'tools/stream_tail_verdict.py'


def blob(p):
    d = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


for rel, b in sorted(PIN.items()):
    if not (ROOT / rel).is_file() or blob(ROOT / rel) != b:
        print('SUBJECT MISSING OR WRONG BLOB', rel)
        sys.exit(2)
if not (ROOT / R6).is_file():
    print('SUBJECT MISSING', R6)
    sys.exit(2)
print('R6 blob', blob(ROOT / R6)[:8])


def run_tool(root):
    p = subprocess.run([sys.executable, '-I', '-B', str(TOOL), str(root)],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


ok = True
rc, out = run_tool(ROOT)
sites = re.findall(r'^(DECIDES ON STREAM TAIL|UNDECIDED, LEAVES FRAME|reports a stream tail)\s+(\S+):(\d+)$', out, re.M)
r3 = [s for s in sites if s[1].endswith('horus_tools_discovery_guard_r3.py')]
r6 = [s for s in sites if s[1] == R6]
p1 = rc == 1 and r3 == [('DECIDES ON STREAM TAIL', 'reviews-cross-lane/horus_tools_discovery_guard_r3.py', '43')] and r6 == []
print('P1 main rc', rc, 'R3', [s[0] + ':' + s[2] for s in r3], 'R6 sites', len(r6), 'OK' if p1 else 'DIFFERS')
ok &= p1

MUT = '''

def _probe_tail_decision(p):
    if p.stderr.splitlines()[-1] != 'OK':
        return 'NOT ALL EXECUTED'
    return None
'''


def one_file_tree(text):
    d = Path(tempfile.mkdtemp(prefix='horus525_'))
    (d / 'r6.py').write_text(text)
    env = dict(os.environ, GIT_AUTHOR_NAME='p', GIT_AUTHOR_EMAIL='p@p', GIT_COMMITTER_NAME='p',
               GIT_COMMITTER_EMAIL='p@p')
    for c in (['init', '-q'], ['add', 'r6.py']):
        subprocess.run(['git', '-C', str(d)] + c, check=True, env=env, capture_output=True)
    return d


src = (ROOT / R6).read_text()
d0, d1 = one_file_tree(src), one_file_tree(src + MUT)
rc0, out0 = run_tool(d0)
rc1, out1 = run_tool(d1)
shutil.rmtree(d0); shutil.rmtree(d1)
p2 = rc0 == 0 and rc1 == 1 and re.search(r'^DECIDES ON STREAM TAIL\s+r6\.py:\d+$', out1, re.M) is not None
print('P2 control rc', rc0, 'mutant rc', rc1, 'mutant DECIDES', bool(re.search(r'^DECIDES', out1, re.M)), 'OK' if p2 else 'DIFFERS')
ok &= p2

m = re.search(r'population: (\d+) site', out)
p3 = '11 distinct' in out and m is not None and m.group(1) == '13'
print('P3 printed "11 distinct":', '11 distinct' in out, 'population', m and m.group(1), 'OK' if p3 else 'DIFFERS')
ok &= p3


def neg_one(sl):
    return (isinstance(sl, ast.UnaryOp) and isinstance(sl.op, ast.USub)
            and isinstance(sl.operand, ast.Constant) and sl.operand.value == 1)


mult = {}
for _, rel, ln in sites:
    tree = ast.parse((ROOT / rel).read_text())
    n = sum(1 for nd in ast.walk(tree) if isinstance(nd, ast.Subscript) and neg_one(nd.slice)
            and nd.lineno == int(ln))
    mult[f'{rel}:{ln}'] = n
counts = sorted(set(mult.values()))
p4 = len(mult) == 13 and counts == [1]
print('P4 reported lines', len(mult), 'subscript[-1] per line', counts, 'OK' if p4 else 'DIFFERS')
for k in sorted(mult):
    if mult[k] != 1:
        print('   ', k, mult[k])
ok &= p4

print('PROBE AS PREDICTED' if ok else 'PROBE DIFFERS')
sys.exit(0 if ok else 1)
