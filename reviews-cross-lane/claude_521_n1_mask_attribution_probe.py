#!/usr/bin/env python3
"""CLAUDE probe, Research #521 N1 (HERMUZ 7826353371), head 8c903c88c020.

The question is attribution, not integrity: when `_restore`'s sigmask is removed,
is the tracked subject DAMAGED, or do the `premask` arms merely stop firing?
Reuses the validator's own INJECTION_PROBE verbatim (extracted from the validator
source, so the probe cannot drift from the arms it is about) and runs it against
two revisions of the subject tool:

    head      -- as committed
    M_NOMASK  -- `block = getattr(signal, 'pthread_sigmask', None)` -> `block = None`,
                 i.e. the Windows degrade path taken everywhere

The mutation is asserted to occur exactly once and to change the text, so an inert
mutation cannot be read as agreement. Each revision gets its own copy of tools/.

Read `injected=`: it is the discriminator. `injected=1 subject=INTACT` under M_NOMASK
means the signal really landed in the gap and the registry repaired it without the
mask. `injected=0` means the injection hook is gone with the mask and the run
measures nothing about integrity.

usage: claude_521_n1_mask_attribution_probe.py <repo-root>
exit 0 if every row was produced, 2 if the anchor or the probe cannot be found.
"""
import pathlib, re, shutil, subprocess, sys, tempfile

if len(sys.argv) < 2:
    print('UNVERIFIED: usage: %s <repo-root>' % sys.argv[0]); raise SystemExit(2)
ROOT = pathlib.Path(sys.argv[1]).resolve()
SUBJ = ROOT / 'tools/uncovered_guards.py'
VAL = ROOT / 'tools/uncovered_guards_validate.py'
for f in (SUBJ, VAL):
    if not f.is_file():
        print('UNVERIFIED: missing', f); raise SystemExit(2)

src = SUBJ.read_text(encoding='utf-8')
m = re.search(r"INJECTION_PROBE = r'''(.*?)'''", VAL.read_text(encoding='utf-8'), re.S)
if m is None:
    print('UNVERIFIED: INJECTION_PROBE not found in', VAL); raise SystemExit(2)
ANCHOR = "    block = getattr(signal, 'pthread_sigmask', None)\n"
if src.count(ANCHOR) != 1:
    print('UNVERIFIED: mask anchor occurs %d times, not 1' % src.count(ANCHOR)); raise SystemExit(2)

inj = pathlib.Path(tempfile.mkdtemp()) / 'inject.py'
inj.write_text(m.group(1), encoding='utf-8')
REV = [('head', src), ('M_NOMASK', src.replace(ANCHOR, '    block = None\n'))]
print('%-10s %-8s %-8s %s' % ('revision', 'signal', 'where', 'probe output'))
for name, text in REV:
    if name != 'head':
        assert text != src, 'inert mutation'
    d = pathlib.Path(tempfile.mkdtemp(prefix='c521n1_'))
    shutil.copytree(ROOT / 'tools', d / 'tools')
    (d / 'tools/uncovered_guards.py').write_text(text, encoding='utf-8')
    for where in ('mid', 'pre', 'premask'):
        for sig in ('SIGTERM', 'SIGINT'):
            r = subprocess.run([sys.executable, '-I', '-B', str(inj),
                                str(d / 'tools/uncovered_guards.py'), 'head', sig, where, '1'],
                               capture_output=True, text=True, timeout=300)
            print('%-10s %-8s %-8s %s' % (name, sig, where, (r.stdout + r.stderr).strip()))
    shutil.rmtree(d, ignore_errors=True)
