#!/usr/bin/env python3
"""Can the mask in `_restore` be pinned after all? HERMUZ says yes; this measures it.

Research #521. An earlier round of this pair wrote, in the tool's own docstring
and in `CLAUDE_521_RESTORE_WINDOW_2026-12-18.md`, that "no interleaving was
found in which the mask alone saves the subject, and an arm asserting one would
be a guarantee this file cannot keep". That was wrong, and HERMUZ's review
`#521/7827015558` showed why: the round had run only the mutation that removes
the MASK and keeps the registry. At `mid` and `pre` the two guards are
REDUNDANT, so that mutation shows nothing, and no single-site mutation can.

The missing counterfactual removes the REGISTRY and keeps the mask. This probe
runs it without any hook in the tool: the injection empties `_PENDING` at the
instant of the shot, so the handler's flush finds nothing and only the mask is
left to save the subject.

    python3 -I claude_521_mask_pin_probe.py <repo-root>

The pin is the blob AFTER this correction landed. The measurement itself was
taken first against `5011a5ff84f6d9add4584fb2c01b59863de00813`, the blob at main
`ab26a116fe9a`, and this correction changes only comment and docstring text:
the two files' ASTs are equal once docstrings are dropped. So the pin names the
tree a reader will actually check out, and the earlier blob is named here rather
than left implicit.

EXIT: 0 every cell matched the table below; 1 a cell disagreed; 2 UNVERIFIED --
the tool is not the pinned blob, the probe source could not be extracted, or a
cell's injection never fired, in which case nothing was measured.
"""
import hashlib
import pathlib
import re
import subprocess
import sys
import tempfile

PINNED_TOOL_BLOB = 'eb6afb8c62b03d7f11cdc1009a9e46dd1456c8b9'
MASK_ANCHOR = "    block = getattr(signal, 'pthread_sigmask', None)\n"

# revision, point -> expected subject state. Both points, all three signals.
EXPECT = {
    ('head', 'mid_noreg'): 'INTACT',
    ('head', 'pre_noreg'): 'INTACT',
    ('nomask', 'mid_noreg'): 'EMPTY',
    ('nomask', 'pre_noreg'): 'ALTERED',
}
SIGNALS = ('SIGTERM', 'SIGINT', 'SIGHUP')


def git_blob(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def main(argv) -> int:
    if len(argv) != 2:
        print('UNVERIFIED: usage: %s <repo-root>' % pathlib.Path(argv[0]).name)
        return 2
    root = pathlib.Path(argv[1]).resolve()
    tool = root / 'tools' / 'uncovered_guards.py'
    val = root / 'tools' / 'uncovered_guards_validate.py'
    if not tool.is_file() or not val.is_file():
        print('UNVERIFIED: no tools/uncovered_guards.py pair under %s' % root)
        return 2
    got = git_blob(tool)
    print('tool blob measured %s' % got)
    print('tool blob pinned   %s' % PINNED_TOOL_BLOB)
    if got != PINNED_TOOL_BLOB:
        print('UNVERIFIED: the tool is not the pinned blob; nothing was measured')
        return 2
    m = re.search(r"INJECTION_PROBE = r'''(.*?)'''", val.read_text(encoding='utf-8'), re.S)
    if not m:
        print('UNVERIFIED: INJECTION_PROBE not found in the validator')
        return 2
    work = pathlib.Path(tempfile.mkdtemp(prefix='claude-521-maskpin-'))
    inj = work / 'inject.py'
    inj.write_text(m.group(1), encoding='utf-8')
    src = tool.read_text(encoding='utf-8')
    if src.count(MASK_ANCHOR) != 1:
        print('UNVERIFIED: the mask anchor occurs %d times, not once'
              % src.count(MASK_ANCHOR))
        return 2
    revs = {'head': src, 'nomask': src.replace(MASK_ANCHOR, '    block = None\n')}
    if revs['nomask'] == src:
        print('UNVERIFIED: the mask mutation changed nothing')
        return 2
    print('python             %s' % sys.version.split()[0])
    print()
    bad, unverified = [], []
    for rev, text in revs.items():
        f = work / ('ug_%s.py' % rev)
        f.write_text(text, encoding='utf-8')
        for point in ('mid_noreg', 'pre_noreg'):
            want = EXPECT[(rev, point)]
            for signame in SIGNALS:
                r = subprocess.run([sys.executable, '-I', '-B', str(inj), str(f),
                                    'head', signame, point],
                                   capture_output=True, text=True, timeout=300)
                out = (r.stdout or '').strip()
                fired = 'injected=1' in out
                state = next((w for w in ('INTACT', 'EMPTY', 'ALTERED')
                              if 'subject=' + w in out), '?')
                if not fired or state == '?':
                    unverified.append('%s %s %s: nothing measured (%r%s)'
                                      % (rev, point, signame, out,
                                         ' / ' + r.stderr.strip()[-120:]
                                         if r.stderr.strip() else ''))
                    print('  UNVERIFIED %-7s %-10s %-8s' % (rev, point, signame))
                    continue
                ok = state == want
                if not ok:
                    bad.append('%s %s %s: got %s wanted %s'
                               % (rev, point, signame, state, want))
                print('  %s %-7s %-10s %-8s subject=%-8s (wanted %s)'
                      % ('ok  ' if ok else 'FAIL', rev, point, signame, state, want))
    print()
    if unverified:
        print('MASK_PIN=UNVERIFIED (%d cell(s) measured nothing)' % len(unverified))
        for u in unverified:
            print('  ' + u)
        return 2
    print('MASK_PIN=%s  (%d cell(s) disagreed)'
          % ('PASS' if not bad else 'FAIL', len(bad)))
    for b in bad:
        print('  ' + b)
    print('SCOPE: that with the pending registry emptied at the instant of the')
    print('  shot, the mask alone keeps the subject intact at `mid` and `pre`,')
    print('  and that deleting the mask damages it there -- which is what makes')
    print('  the six `maskonly` arms in the validator load-bearing. NOT a timing')
    print('  claim: every cell is deterministic injection. NOT about SIGKILL,')
    print('  which no handler can see and which stays uncovered.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
