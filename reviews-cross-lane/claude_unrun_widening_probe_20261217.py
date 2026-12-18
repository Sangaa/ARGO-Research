"""WITHDRAWN CONCLUSION (2026-12-17, after review on ARGO-Research #503).

This script runs, and its arms pass, but the figure it was written to support -- an
orphan population from a hand-widened unrun_checkers.py -- is WITHDRAWN. A depth-only
widening does not give a coherent checker: candidates are reduced to basenames and a
candidate's own file is excluded only as tools/<basename>, so a NESTED candidate that
names itself in code is counted as its own external invoker and never reported as an
orphan. Reproduced on a fixture holding only tools/nested/test_nested.py with the
single statement SELF = "test_nested.py": RESULT=CLEAN, referenced by itself.

Two accepted, unrepaired defects in the cross-check are recorded with it: ast column
offsets count UTF-8 BYTES while the span removal sliced characters, and the census
searches whole workflow files where the checker searches only `run:` scalars.

Kept per AGENTS.md E as the record of a route that did not establish its claim. DO
NOT cite its output for an orphan population. What survives is the direct, simple
measurement: 14 modules under tools/ matching test_*.py are named by no workflow step.
"""

#!/usr/bin/env python3
"""Deposited evidence for the two widening experiments on tools/unrun_checkers.py.

The record CLAUDE_ANSWER_UNRUN_CHECKERS_POPULATION_2026-12-17.md labelled those
experiments MEASURED while depositing only their counts. AGENTS.md D requires the
actual stdout, command, source SHA, environment and date to accompany a measured
claim; Codex review on #503 said so and it is right. This probe performs both
widenings itself, from the checker at the checkout it is given, so the experiment
is replayed rather than described.

Usage: python3 -I claude_unrun_widening_probe_20261217.py <ARGO-Research checkout>

  control      the checker unmodified          -> no test_*.py is a candidate at all
  name-only    CHECKER_NAME admits test_*.py   -> orphans are top-level tools/test_*.py only
  both halves  + candidates may sit deeper     -> orphans are exactly the modules that
                                                  neither a workflow step nor another
                                                  .py names, each reference exhibited
                                                  as file:line
The cross-check in step 4 applies the checker's OWN reference semantics -- prose
removed, name matched on a boundary -- in separate code. A raw substring search was
used first; Codex review on #503 showed that one tracked file carrying nothing but a
docstring naming an orphan then moved the cross-check to five while the checker still
found six, so documenting an orphan broke the experiment. Reproduced before the repair.
Counts are reported rather than pinned, because they are properties of the tree, and
so is the checker's blob -- it is printed for the reader, NOT asserted, because this
probe is meant to replay at any checkout. The guard is that each line it intends to
change must be present exactly once, and each substitution must be effective: a
checker whose pattern or depth test has moved exits 2 UNVERIFIED before any
experiment runs, rather than quietly measuring something else.
"""
import ast, hashlib, io, os, platform, re, subprocess, sys, tempfile, shutil, tokenize
from datetime import datetime, timezone
from pathlib import Path

NAME_FROM = 'CHECKER_NAME = re.compile(r"(_validate(_[a-z0-9_]+)?|_arms?)\\.py$")'
NAME_TO = ('CHECKER_NAME = re.compile(r"(_validate(_[a-z0-9_]+)?|_arms?)\\.py$'
           '|(^|/)test_[a-z0-9_]+\\.py$")')
DEPTH_FROM = '        if os.path.dirname(rel) == "tools" and CHECKER_NAME.search(rel))'
DEPTH_TO = '        if os.path.dirname(rel).startswith("tools") and CHECKER_NAME.search(rel))'

FAILS = []
def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)

def unverified(msg):
    print('UNVERIFIED: %s' % msg)
    sys.exit(2)

if len(sys.argv) < 2:
    unverified('give the path of an ARGO-Research checkout')
REPO = Path(sys.argv[1]).resolve()
CHECKER = REPO / 'tools' / 'unrun_checkers.py'
if not CHECKER.is_file():
    unverified('absent: %s' % CHECKER)
raw = CHECKER.read_bytes()
blob = hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()
text = raw.decode('utf-8')

def git(*a):
    r = subprocess.run(['git', '-C', str(REPO), *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else '(unavailable)'

print('== environment and identity, before any experiment ==')
print('  date (UTC)        %s' % datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
print('  python            %s on %s' % (platform.python_version(), platform.platform()))
print('  checkout          %s' % REPO)
print('  tree              %s' % git('rev-parse', 'HEAD'))
print('  checker blob      %s' % blob)
print('  checker path      tools/unrun_checkers.py')

for needle, what in ((NAME_FROM, 'the name pattern'), (DEPTH_FROM, 'the depth restriction')):
    if text.count(needle) != 1:
        unverified('%s is not present exactly once in the checker, so this probe cannot '
                   'state what it changed' % what)

def run(path, label):
    cmd = [sys.executable, '-I', str(path), '.']
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(REPO), timeout=900)
    print('\n  $ cd %s && python3 -I %s .' % (REPO, path))
    for line in r.stdout.split('\n'):
        if re.match(r'^(RESULT=|\s+\S+\.py is named by no workflow)', line) or 'candidate' in line:
            print('  | %s' % line.rstrip())
    if r.returncode not in (0, 1):
        unverified('%s: the checker exited %d, so nothing was measured: %s'
                   % (label, r.returncode, (r.stdout + r.stderr).strip()[:200]))
    res = re.search(r'RESULT=(\w+)(?: \((\d+) of (\d+)\))?', r.stdout)
    if not res:
        unverified('%s: the checker printed no RESULT line' % label)
    orphans = set(re.findall(r'^\s+(\S+\.py) is named by no workflow step', r.stdout, re.M))
    return res.group(1), res.group(2), res.group(3), orphans

def copy_with(subs, label):
    d = Path(tempfile.mkdtemp(prefix='unrun-%s-' % label))
    p = d / 'unrun_checkers.py'
    t = text
    for a, b in subs:
        t = t.replace(a, b)
    if t == text and subs:
        unverified('%s: the substitution is inert' % label)
    p.write_text(t, encoding='utf-8')
    return d, p

print('\n== 1. control: the checker as it stands ==')
d0, p0 = copy_with([], 'control')
v0, n0, tot0, orph0 = run(p0, 'control')
say(not any('test_' in os.path.basename(o) for o in orph0),
    'no test_*.py is reported at all, orphan or otherwise',
    'RESULT=%s over %s candidate(s)' % (v0, tot0 or n0 or '?'))

print('\n== 2. the name half widened to admit test_*.py ==')
d1, p1 = copy_with([(NAME_FROM, NAME_TO)], 'name')
v1, n1, tot1, orph1 = run(p1, 'name-only')
tops = {os.path.basename(x) for x in
        git('ls-files', 'tools/test_*.py').split('\n') if x.endswith('.py')}
say(bool(orph1) and {os.path.basename(o) for o in orph1} <= tops,
    'every orphan it finds is a TOP-LEVEL tools/test_*.py; the deeper modules are '
    'still not candidates', '%s of %s' % (n1, tot1))

print('\n== 3. both halves widened ==')
d2, p2 = copy_with([(NAME_FROM, NAME_TO), (DEPTH_FROM, DEPTH_TO)], 'both')
v2, n2, tot2, orph2 = run(p2, 'both')

print('\n== 4. the same question answered without the checker, as a cross-check ==')
mods = [m for m in git('ls-files', 'tools/**/test_*.py', 'tools/test_*.py').split('\n')
        if m.endswith('.py')]
if not mods:
    unverified('no tools test module was listed, so nothing was cross-checked')
def prose_removed(source):
    """`source` with comments and bare string expressions dropped.

    The checker defines a reference this way on purpose: a docstring or a `#`
    comment naming a module is DESCRIBING it, not running it, so a record that
    documents an orphan must not hide it. This is an independent implementation
    of that definition -- which is not the same thing as an independent
    definition, and the limitation is stated in the record.

    A file that will not parse is returned UNCHANGED, never emptied: emptying it
    would make every candidate look orphaned, a finding manufactured from a
    parse error.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source
    lines = source.split('\n')
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str) and node.end_lineno):
            continue
        # Blank the expression's EXACT span. Blanking whole lines also deleted any
        # statement sharing the line -- `"""runner"""; target = "x.py"` lost its
        # assignment, so a real reference read as prose. Codex review on #503, and
        # the checker removes only the byte span for the same reason.
        a, b = node.lineno - 1, node.end_lineno - 1
        if a == b:
            if a < len(lines):
                lines[a] = (lines[a][:node.col_offset]
                            + ' ' * (node.end_col_offset - node.col_offset)
                            + lines[a][node.end_col_offset:])
        else:
            if a < len(lines):
                lines[a] = lines[a][:node.col_offset]
            for i in range(a + 1, min(b, len(lines))):
                lines[i] = ''
            if b < len(lines):
                lines[b] = ' ' * node.end_col_offset + lines[b][node.end_col_offset:]
    out = []
    for line in lines:
        try:
            toks = list(tokenize.generate_tokens(io.StringIO(line + '\n').readline))
        except (tokenize.TokenError, IndentationError):
            out.append(line); continue
        if any(tk.type == tokenize.COMMENT for tk in toks):
            cut = min(tk.start[1] for tk in toks if tk.type == tokenize.COMMENT)
            line = line[:cut]
        out.append(line)
    return '\n'.join(out)

referenced, unreferenced = [], []
all_py = [f for f in git('ls-files', '*.py').split('\n') if f.endswith('.py')]
bodies, unparsed = {}, 0
for f in all_py:
    try:
        src = (REPO / f).read_text(encoding='utf-8', errors='replace')
    except OSError as e:
        unverified('could not read %s (%s); a reference census must read every file' % (f, e))
    try:
        ast.parse(src)
    except SyntaxError:
        unparsed += 1
    bodies[f] = prose_removed(src)
wf_files = [f for f in git('ls-files', '.github/workflows/*').split('\n') if f]
if not wf_files:
    unverified('no workflow file was listed, so a reference census cannot be complete')
for f in wf_files:
    try:
        bodies[f] = (REPO / f).read_text(encoding='utf-8', errors='replace')
    except OSError as e:
        unverified('could not read %s (%s)' % (f, e))
# The checker calls a candidate an orphan only when NEITHER a workflow step NOR
# another .py names it. Searching only the .py half called a module wired straight
# into CI unreferenced, which the checker never does -- Codex review on #503, with a
# planted `run: python3 tools/test_house_triage_delta.py` step as the reproduction.
searched = all_py + wf_files
witness = {}
for m in mods:
    base = os.path.basename(m)
    # The checker's own boundary, read at tools/unrun_checkers.py: a match must
    # begin AND end at a filename boundary. The first version of this probe
    # guarded only the left side; its own glue test then counted
    # `test_house_triage_delta.pyx` as a reference while the checker did not, so
    # the right-hand guard is here because half a boundary was measured as a
    # whole one.
    rx = re.compile(r"(?<![A-Za-z0-9_.\-])" + re.escape(base) + r"(?![A-Za-z0-9_])")
    hits = []
    for f in searched:
        if f == m:
            continue
        hit = rx.search(bodies[f])
        if hit:
            line = bodies[f][:hit.start()].count('\n') + 1
            hits.append('%s:%d' % (f, line))
    if hits:
        referenced.append(base)
        witness[base] = hits[0]
    else:
        unreferenced.append(base)
if unparsed:
    print('  note: %d tracked .py would not parse, so their prose was NOT stripped and '
          'they were searched whole -- this can only ADD references, never remove one'
          % unparsed)
print('  modules under tools/ matching test_*.py      %d' % len(mods))
print('  referenced by a workflow step or another .py  %d' % len(referenced))
for b in sorted(referenced):
    print('      %-46s first reference at %s' % (b, witness[b]))
print('  referenced by neither                         %d  %s'
      % (len(unreferenced), ', '.join(sorted(unreferenced))))
say({os.path.basename(o) for o in orph2} == set(unreferenced),
    "the doubly-widened checker's orphans are exactly the modules that neither a "
    "workflow step nor another .py names",
    '%s of %s, and %d unreferenced' % (n2, tot2, len(unreferenced)))
say(len(unreferenced) < len(mods),
    'so "named by no workflow step" and "orphan" are DIFFERENT populations, which is '
    'the correction this probe exists for',
    '%d vs %d' % (len(mods), len(unreferenced)))

for d in (d0, d1, d2):
    shutil.rmtree(d, ignore_errors=True)
print('\nFAILS %d' % len(FAILS))
sys.exit(1 if FAILS else 0)
