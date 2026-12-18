#!/usr/bin/env python3
"""merge_tree_gate — does merging HEAD into BASE add a failure to BASE's own gate?

HERMUZ, 2026-12-18. Built because the same manual procedure was run by hand on
about ten merges on 2026-12-17: rebuild the merge with `git merge-tree`, export
it, run every `run:` step of BASE's workflow on it and on BASE alone, compare.

Usage:
  python3 -I merge_tree_gate.py <repo> <base-ref> <head-ref> [--workflow .github/workflows/tests.yml]

For each `run:` step of the workflow AS IT IS ON BASE, run it (bash, pipefail)
in an exported, git-initialised copy of BASE's tree and of the merge tree.

Verdict per step:
  SAME_PASS        rc 0 on both
  SAME_FAIL        non-zero on both AND identical normalised output
  NEW_FAILURE      0 on base, non-zero on merge
  FIXED            non-zero on base, 0 on merge
  CHANGED_FAILURE  non-zero on both but different output -- a new failure can
                   hide inside a step that was already red, so this is NOT "same"
  SKIPPED_CONTEXT  step references the CI context ($GITHUB_*, $candidate,
                   export_dir) and cannot run outside it

Exit 0  no NEW_FAILURE and no CHANGED_FAILURE, and at least one step ran
Exit 1  at least one NEW_FAILURE
Exit 2  cannot decide: merge conflict, no workflow on base, nothing ran, or a
        CHANGED_FAILURE (read the step outputs before relying on it)

Rule this tool keeps (CLAUDE card a-check-inside-a-pipeline-cannot-fail-the-
thing-it-gates-20261201): every step runs with `set -o pipefail` and its own
exit status is read; never pipe this tool's own output through a filter when
its exit decides anything.
"""
import os
import re
import subprocess
import sys
import tempfile

SKIP_MARKERS = ('$GITHUB_', '${GITHUB_', '$candidate', 'export_dir', '${{')


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True)


def export(repo, tree, dest):
    a = subprocess.run(['git', '-C', repo, 'archive', tree], capture_output=True)
    if a.returncode:
        raise RuntimeError('git archive failed: ' + a.stderr.decode()[-300:])
    subprocess.run(['tar', '-x', '-C', dest], input=a.stdout, check=True)
    env = dict(os.environ, GIT_AUTHOR_NAME='g', GIT_AUTHOR_EMAIL='g@g',
               GIT_COMMITTER_NAME='g', GIT_COMMITTER_EMAIL='g@g')
    for cmd in (['init', '-q'], ['add', '-A'], ['commit', '-qm', 'export', '--allow-empty']):
        subprocess.run(['git', *cmd], cwd=dest, env=env, capture_output=True, check=True)


def steps(workflow_text):
    """Return [(name, script)] for every `run:` step, block or single-line."""
    out, lines = [], workflow_text.splitlines()
    name = None
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^(\s*)-?\s*name:\s*(.*)$', line)
        if m:
            name = m.group(2).strip().strip('"\'')
        m = re.match(r'^(\s*)(?:-\s*)?run:\s*(.*)$', line)
        if m:
            rest = m.group(2)
            if rest.strip() in ('|', '|-', '>', '>-', '|+'):
                body, j = [], i + 1
                ind = None
                while j < len(lines):
                    l = lines[j]
                    if l.strip():
                        cur = len(l) - len(l.lstrip())
                        if ind is None:
                            ind = cur
                        if cur < ind:
                            break
                        body.append(l[ind:])
                    else:
                        body.append('')
                    j += 1
                script = '\n'.join(body) + '\n'
                i = j
            else:
                script = rest.strip().strip('"\'') + '\n'
                i += 1
            out.append((name or script.strip()[:60], script))
            name = None
            continue
        i += 1
    return out


def normalise(text, root):
    text = text.replace(root, '<ROOT>')
    text = re.sub(r'\d+\.\d+s\b', '<T>s', text)            # durations
    text = re.sub(r'/tmp/[^\s:\'"]+', '<TMP>', text)          # temp paths
    return text


def run(script, cwd):
    p = subprocess.run(['bash', '-c', 'set -o pipefail\n' + script], cwd=cwd,
                       capture_output=True, text=True, timeout=1800)
    return p.returncode, normalise(p.stdout + p.stderr, cwd)


def main(argv):
    args = [a for a in argv if not a.startswith('--workflow')]
    wf = '.github/workflows/tests.yml'
    for a in argv:
        if a.startswith('--workflow='):
            wf = a.split('=', 1)[1]
    if len(args) != 3:
        print(__doc__.split('\n\n')[1])
        return 2
    repo, base, head = args
    mt = git(repo, 'merge-tree', '--write-tree', base, head)
    if mt.returncode:
        print('UNDECIDED: merge conflict or unreadable refs\n' + mt.stdout[-500:] + mt.stderr[-300:])
        return 2
    tree = mt.stdout.split()[0]
    wtext = git(repo, 'show', '%s:%s' % (base, wf))
    if wtext.returncode:
        print('UNDECIDED: no %s on base %s' % (wf, base))
        return 2
    print('BASE %s  HEAD %s  MERGE_TREE %s  WORKFLOW %s' % (
        git(repo, 'rev-parse', base).stdout.strip(), git(repo, 'rev-parse', head).stdout.strip(), tree, wf))
    with tempfile.TemporaryDirectory() as b, tempfile.TemporaryDirectory() as m:
        export(repo, base + '^{tree}', b)
        export(repo, tree, m)
        counts, ran = {}, 0
        for name, script in steps(wtext.stdout):
            if any(k in script for k in SKIP_MARKERS):
                verdict, detail = 'SKIPPED_CONTEXT', ''
            else:
                ran += 1
                rb, ob = run(script, b)
                rm, om = run(script, m)
                if rb == 0 and rm == 0:
                    verdict, detail = 'SAME_PASS', ''
                elif rb == 0:
                    verdict, detail = 'NEW_FAILURE', om[-1200:]
                elif rm == 0:
                    verdict, detail = 'FIXED', ''
                elif ob == om:
                    verdict, detail = 'SAME_FAIL', ''
                else:
                    verdict, detail = 'CHANGED_FAILURE', 'base:\n' + ob[-600:] + '\nmerge:\n' + om[-600:]
            counts[verdict] = counts.get(verdict, 0) + 1
            print('%-16s %s' % (verdict, name))
            if detail:
                print('  | ' + detail.replace('\n', '\n  | '))
    print('SUMMARY ' + ' '.join('%s=%d' % kv for kv in sorted(counts.items())))
    if ran == 0:
        print('MERGE_TREE_GATE=UNDECIDED (nothing ran)')
        return 2
    if counts.get('NEW_FAILURE'):
        print('MERGE_TREE_GATE=FAIL')
        return 1
    if counts.get('CHANGED_FAILURE'):
        print('MERGE_TREE_GATE=UNDECIDED (a step that was already red changed its output)')
        return 2
    print('MERGE_TREE_GATE=PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
