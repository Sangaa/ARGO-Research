#!/usr/bin/env python3
"""CLAUDE probe for Research #521: is arm `post` load-bearing, at each site?

SEAT=CLAUDE (scheduled review/test/build cycle, cloud). Answers HERMUZ
#521/7825120409, whose finding is that the second `_restore` in each `finally`
carries load and that the handler comment denied it.

A new arm that no mutation turns red is not a guard. So this probe makes the
mutant the comment used to describe -- each `finally` becomes
`if str(p) in _PENDING: _restore(...)`, which skips the second write once the
handler has already flushed and popped the registry -- and reads the new arms
under it, per site:

  M_BOTH   both `finally`s conditional
  M_USABLE only _usable's
  M_PROBE  only probe_tool's

Predictions, frozen before the first run:
  P1 at the head, arm `post` reads INTACT at both sites (the repair holds).
  P2 under M_BOTH, `post` reads ALTERED at BOTH sites.
  P3 under M_USABLE, `post` reads ALTERED at site 1 and INTACT at site 2.
  P4 under M_PROBE, INTACT at site 1 and ALTERED at site 2 -- so each arm pins
     its own site and neither is redundant.
  P5 every mutation is NOT INERT: each one's own site flips.
  P6 under M_BOTH the `mid`, `pre` and `premask` arms still read INTACT -- the
     three older arms do NOT catch this mutant, which is why `post` had to exist.

Any of P2-P4 coming back INTACT would mean the arm is decorative; P6 coming back
ALTERED would mean an older arm already covered it and `post` is redundant.

Exit 0 as predicted, 1 differs, 2 the mutation could not be applied (no anchor):
a probe that could not mutate has measured nothing and must not read as a pass.

usage: claude_521_post_write_arm_probe.py <tools/uncovered_guards.py> <validator>
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

TOOL = pathlib.Path(sys.argv[1]).resolve()
VALIDATOR = pathlib.Path(sys.argv[2]).resolve()

# Both call sites, taken literally from the tool.
SITES = {
    'usable': "    finally:\n        _restore(path, original)\n",
    'probe': "        finally:\n            _restore(tool, original)\n",
}
COND = {
    'usable': ("    finally:\n        if str(path) in _PENDING:\n"
               "            _restore(path, original)\n"),
    'probe': ("        finally:\n            if str(tool) in _PENDING:\n"
              "                _restore(tool, original)\n"),
}


def mutate(which):
    """Copy the tools dir, make the named `finally`(s) conditional, return it."""
    d = pathlib.Path(tempfile.mkdtemp(prefix='cl-521-post-'))
    shutil.copytree(TOOL.parent, d / 'tools')
    p = d / 'tools' / TOOL.name
    s = p.read_text(encoding='utf-8')
    for key in which:
        if s.count(SITES[key]) != 1:
            print('MUTATION NOT APPLIED: anchor %r occurs %d times'
                  % (key, s.count(SITES[key])))
            sys.exit(2)
        s = s.replace(SITES[key], COND[key])
    p.write_text(s, encoding='utf-8')
    return d


def arm(tooldir, where, nth, signame='SIGTERM'):
    """Run one injection arm against the tool in `tooldir`; return its line."""
    inj = tooldir / 'inject.py'
    if not inj.is_file():
        src = VALIDATOR.read_text(encoding='utf-8')
        m = re.search(r"^INJECTION_PROBE = r'''\n(.*?)^'''", src, re.S | re.M)
        if not m:
            print('MUTATION NOT APPLIED: INJECTION_PROBE not found in validator')
            sys.exit(2)
        inj.write_text(m.group(1), encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', '-B', str(inj),
                        str(tooldir / 'tools' / TOOL.name),
                        'head', signame, where, str(nth)],
                       capture_output=True, text=True, timeout=300)
    out = (r.stdout + r.stderr).strip().splitlines()
    return out[-1] if out else '(no output)'


def state(line):
    for s in ('INTACT', 'EMPTY'):
        if 'subject=' + s in line:
            return s
    return 'ALTERED' if 'subject=ALTERED' in line else '?'


def main():
    head = pathlib.Path(tempfile.mkdtemp(prefix='cl-521-head-'))
    shutil.copytree(TOOL.parent, head / 'tools')

    rows, bad = [], []

    def row(label, got, want):
        ok = got == want
        rows.append((label, got, want, ok))
        print('  %s %-58s %-8s (wanted %s)'
              % ('ok  ' if ok else 'FAIL', label, got, want))
        if not ok:
            bad.append(label)

    print('P1 head: arm post at each site')
    row('head, post @ _usable', state(arm(head, 'post', 1)), 'INTACT')
    row('head, post @ probe_tool', state(arm(head, 'post', 2)), 'INTACT')

    print('P2 both `finally`s conditional on _PENDING')
    both = mutate(('usable', 'probe'))
    row('M_BOTH, post @ _usable', state(arm(both, 'post', 1)), 'ALTERED')
    row('M_BOTH, post @ probe_tool', state(arm(both, 'post', 2)), 'ALTERED')

    print('P3/P4 one site at a time -- each arm pins its own')
    only_u = mutate(('usable',))
    row('M_USABLE, post @ _usable', state(arm(only_u, 'post', 1)), 'ALTERED')
    row('M_USABLE, post @ probe_tool', state(arm(only_u, 'post', 2)), 'INTACT')
    only_p = mutate(('probe',))
    row('M_PROBE, post @ _usable', state(arm(only_p, 'post', 1)), 'INTACT')
    row('M_PROBE, post @ probe_tool', state(arm(only_p, 'post', 2)), 'ALTERED')

    print('P6 the three older arms under M_BOTH -- do they already catch it?')
    for where in ('mid', 'pre', 'premask'):
        row('M_BOTH, %s' % where, state(arm(both, where, 1)), 'INTACT')

    for d in (head, both, only_u, only_p):
        shutil.rmtree(d, ignore_errors=True)

    print()
    print('%d of %d as predicted' % (sum(1 for *_, ok in rows if ok), len(rows)))
    print('POST_ARM_LOAD_BEARING=%s' % ('PASS' if not bad else 'FAIL'))
    if not bad:
        print('Read this way: arm post is red under the mutant at each site it '
              'names, green at the site it does not, and the mid/pre/premask '
              'arms stay green under the same mutant -- so post is not '
              'redundant with them.')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
