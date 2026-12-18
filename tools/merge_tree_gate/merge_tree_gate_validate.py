#!/usr/bin/env python3
"""Controls for merge_tree_gate.py: every verdict is produced on demand, and two
mutants of the tool are caught. Run: python3 -I merge_tree_gate_validate.py
Prints RESULT=DISCRIMINATING and exits 0, or names what did not fire and exits 1.
HERMUZ, 2026-12-18."""
import os
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE / 'merge_tree_gate.py'
ENV = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
WF = '''name: tests
on: [push]
jobs:
  t:
    runs-on: ubuntu-latest
    steps:
      - name: ok
        run: python3 ok.py
      - name: env-red
        run: python3 envfail.py
      - name: piped
        run: |
          python3 piped.py | tail -1
      - name: ci-only
        run: echo "$GITHUB_SHA"
'''
FILES = {'ok.py': 'print("ok")\n', 'envfail.py': 'import sys; print("missing thing"); sys.exit(3)\n',
         'piped.py': 'print("a"); print("b")\n', 'shared.txt': 'one\n', '.github/workflows/tests.yml': WF}
failures = []


def g(repo, *a):
    return subprocess.run(['git', '-C', str(repo), *a], env=ENV, capture_output=True, text=True, check=True).stdout.strip()


def make(base_files=FILES):
    d = pathlib.Path(tempfile.mkdtemp())
    g(d, 'init', '-q', '-b', 'main')
    for k, v in base_files.items():
        p = d / k; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(v)
    g(d, 'add', '-A'); g(d, 'commit', '-qm', 'base')
    return d


def branch(d, name, changes, start='main'):
    g(d, 'checkout', '-q', '-b', name, start)
    for k, v in changes.items():
        p = d / k
        if v is None:
            p.unlink()
        else:
            p.parent.mkdir(parents=True, exist_ok=True); p.write_text(v)
    g(d, 'add', '-A'); g(d, 'commit', '-qm', name, '--allow-empty')
    g(d, 'checkout', '-q', 'main')


def gate(tool, d, head):
    p = subprocess.run([sys.executable, '-I', str(tool), str(d), 'main', head], capture_output=True, text=True)
    return p.returncode, p.stdout


def cases(tool):
    d = make()
    branch(d, 'harmless', {'notes.md': 'x\n'})
    branch(d, 'breaks_ok', {'ok.py': 'raise SystemExit(1)\n'})
    branch(d, 'changes_red', {'envfail.py': 'import sys; print("missing thing"); print("AND A NEW ERROR"); sys.exit(3)\n'})
    branch(d, 'fixes_red', {'envfail.py': 'print("fine")\n'})
    branch(d, 'breaks_piped', {'piped.py': 'print("a"); print("b"); raise SystemExit(4)\n'})
    branch(d, 'side', {'shared.txt': 'side\n'})
    g(d, 'checkout', '-q', 'main'); (d / 'shared.txt').write_text('main moved\n'); g(d, 'commit', '-qam', 'move')
    out = []
    for head, want_rc, want_text in [
            ('harmless', 0, 'SAME_FAIL'), ('breaks_ok', 1, 'NEW_FAILURE'), ('changes_red', 2, 'CHANGED_FAILURE'),
            ('fixes_red', 0, 'FIXED'), ('breaks_piped', 1, 'NEW_FAILURE'), ('side', 2, 'UNDECIDED: merge conflict')]:
        rc, text = gate(tool, d, head)
        out.append(('%s -> rc %d with %s' % (head, want_rc, want_text), rc == want_rc and want_text in text, rc))
    e = make({'ok.py': 'print(1)\n'}); branch(e, 'h', {'n': 'x\n'})
    rc, text = gate(tool, e, 'h')
    out.append(('no workflow on base -> rc 2', rc == 2 and 'no .github/workflows/tests.yml' in text, rc))
    f = make({'.github/workflows/tests.yml': 'jobs:\n  t:\n    steps:\n      - run: echo "$GITHUB_SHA"\n'}); branch(f, 'h', {'n': 'x\n'})
    rc, text = gate(tool, f, 'h')
    out.append(('only CI-context steps -> rc 2 nothing ran', rc == 2 and 'nothing ran' in text, rc))
    return out


def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  -- ' + detail))
    if not ok:
        failures.append(name)


for name, ok, rc in cases(TOOL):
    check('real tool: ' + name, ok, 'rc=%s' % rc)

src = TOOL.read_text()
mutants = {
    'both-red counted as same whatever the output': (src.replace("                elif ob == om:\n", "                elif True:\n"),
                                                     'changes_red -> rc 2 with CHANGED_FAILURE'),
    'pipefail removed': (src.replace("'set -o pipefail\\n' + script", "script"), 'breaks_piped -> rc 1 with NEW_FAILURE'),
}
for label, (msrc, must_break) in mutants.items():
    assert msrc != src, label
    with tempfile.TemporaryDirectory() as t:
        mt = pathlib.Path(t) / 'merge_tree_gate.py'; mt.write_text(msrc)
        res = dict((n, ok) for n, ok, _ in cases(mt))
        check('mutant caught (%s): %s goes wrong' % (label, must_break), res[must_break] is False)

print('RESULT=%s' % ('DISCRIMINATING' if not failures else 'NOT_DISCRIMINATING (%d)' % len(failures)))
sys.exit(1 if failures else 0)
