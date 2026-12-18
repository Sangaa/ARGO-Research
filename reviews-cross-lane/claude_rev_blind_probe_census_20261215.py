#!/usr/bin/env python3
"""Census: how many files in this repository have no path to a failing exit, and which.

    python3 -I -B claude_rev_blind_probe_census_20261215.py REPO_ROOT
        exit 0  the published counts reproduce and every arm behaved as predicted
        exit 1  one did not
        exit 2  UNVERIFIED -- the predicate is absent, or an input would not parse

CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md found three blind files in one lane and closed
by naming what it had not run: "The same scan over the rest of ARGO-Research would plausibly
find more, and was not run here." This runs it, and adds the distinction that scan did not
need and a repository-wide scan does: an executable certificate that cannot report failure
is the defect; an importable module that returns a status to its caller instead of exiting
is not one, and the predicate cannot tell them apart.

The predicate is IMPORTED from tools/check_probes_can_fail.py, never re-derived here: a
checker rewritten beside the checker is how two guards drift until one is decorative.
"""
import ast
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

FAILS = []


def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)
    return ok


def unverified(reason):
    print('\n  %s' % reason)
    print('BLIND_PROBE_CENSUS=UNVERIFIED')
    print('SCOPE: no count was published. A census over an input that was not read is not a census.')
    sys.exit(2)


def load_predicate(repo):
    src = repo / 'tools' / 'check_probes_can_fail.py'
    if not src.is_file():
        unverified('tools/check_probes_can_fail.py absent at %s' % src)
    spec = importlib.util.spec_from_file_location('house_probe_guard', src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, 'can_fail'):
        unverified('tools/check_probes_can_fail.py exposes no can_fail predicate')
    return mod.can_fail


def tracked_py(repo):
    out = subprocess.run(['git', '-C', str(repo), 'ls-files', '-z', '*.py'],
                         capture_output=True)
    if out.returncode != 0:
        unverified('git ls-files failed: %s' % out.stderr.decode('utf-8', 'replace')[:200])
    # -z, because git escapes non-ASCII paths without it and the scan then names a root
    # that does not exist. That happened on this repository's Arabic-named lane.
    return [repo / p.decode('utf-8') for p in out.stdout.split(b'\0') if p]


def classify(path, tree):
    """executable (the defect class) vs importable module (not one)."""
    dumped = ast.dump(tree)
    if "'__main__'" in dumped or '"__main__"' in dumped or 'argv' in dumped:
        return 'entrypoint'
    for n in tree.body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue                                            # docstring
        if isinstance(n, (ast.Expr, ast.For, ast.While, ast.With, ast.Try,
                          ast.Raise, ast.Assert)):
            return 'toplevel'
        if isinstance(n, ast.If):
            s = ast.dump(n.test)
            if "'__main__'" not in s and '"__main__"' not in s:
                return 'toplevel'
    return 'module'


def census(can_fail, files):
    blind = {'entrypoint': [], 'toplevel': [], 'module': []}
    scanned = 0
    for f in files:
        try:
            tree = ast.parse(Path(f).read_text(encoding='utf-8'))
        except (SyntaxError, UnicodeDecodeError, OSError) as e:
            unverified('%s would not parse (%s); a partition over an input that '
                       'contributed nothing is not a partition' % (f, type(e).__name__))
        scanned += 1
        if not can_fail(tree):
            blind[classify(f, tree)].append(str(f))
    return scanned, blind


def total(blind):
    return sum(len(v) for v in blind.values())


def main(argv):
    if len(argv) < 2:
        unverified('usage: %s REPO_ROOT' % Path(argv[0]).name)
    repo = Path(argv[1]).resolve()
    can_fail = load_predicate(repo)
    files = tracked_py(repo)
    scanned, blind = census(can_fail, files)

    print('== 1. the census, at the tree it was taken from ==')
    head = subprocess.run(['git', '-C', str(repo), 'rev-parse', 'HEAD'],
                          capture_output=True, text=True).stdout.strip()
    print('   repository head %s' % head)
    say(scanned == len(files), 'every tracked .py file parsed and was scanned',
        '%d of %d' % (scanned, len(files)))
    print('   tracked .py files            : %d' % scanned)
    print('   with NO path to a failing exit: %d' % total(blind))
    print('     executable, __main__ or argv: %d' % len(blind['entrypoint']))
    print('     executable, top-level code  : %d' % len(blind['toplevel']))
    print('     importable module only      : %d' % len(blind['module']))
    say(total(blind) > 0, 'the scan found blind files at all (else nothing below means anything)')
    say(len(blind['module']) < total(blind),
        'the blind set is not entirely modules, so the defect class is real here',
        '%d executable of %d' % (total(blind) - len(blind['module']), total(blind)))

    print('== 2. concentration by lane ==')
    from collections import Counter
    lanes = Counter(Path(f).relative_to(repo).parts[0]
                    for v in blind.values() for f in v)
    for lane, n in lanes.most_common():
        print('   %-36s %3d' % (lane, n))
    own = [f for v in blind.values() for f in v if 'claude_' in Path(f).name]
    # This was say(True, ...) -- a verdict row asserting a PASS over what is
    # only a count, flagged U8 by unfailable_assertions on 2026-12-18 and the
    # single flag over 308 files. Nothing here is being tested, so the repair
    # is not to invent a condition for the verdict: it is to stop calling a
    # datum a verdict. Printed as the number it is.
    print("   of the blind files, this seat's own review scripts: %d" % len(own))

    print('== 3. driven arms ==')
    tmp = Path(tempfile.mkdtemp())

    blind_script = tmp / 'arm_blind.py'
    blind_script.write_text('def go():\n    print("checked:", 1 == 2)\n\n'
                            'if __name__ == "__main__":\n    go()\n', encoding='utf-8')
    _, b2 = census(can_fail, files + [blind_script])
    say(total(b2) == total(blind) + 1 and len(b2['entrypoint']) == len(blind['entrypoint']) + 1,
        'arm A: an injected blind executable raises the count by exactly one',
        '%d -> %d' % (total(blind), total(b2)))

    ok_script = tmp / 'arm_can_fail.py'
    ok_script.write_text('import sys\n\ndef go():\n    if 1 == 2:\n        sys.exit(1)\n\n'
                         'if __name__ == "__main__":\n    go()\n', encoding='utf-8')
    _, b3 = census(can_fail, files + [ok_script])
    say(total(b3) == total(blind),
        'arm B: an injected script that CAN fail does not raise the count',
        '%d -> %d' % (total(blind), total(b3)))

    inert = tmp / 'arm_inert.py'
    inert.write_text(blind_script.read_text(encoding='utf-8') + '# inert trailing comment\n',
                     encoding='utf-8')
    _, b4 = census(can_fail, files + [inert])
    say(total(b4) == total(blind) + 1,
        'arm C: inert control, a comment changes nothing about the verdict',
        '%d -> %d' % (total(blind), total(b4)))

    bad = tmp / 'arm_unparseable.py'
    bad.write_text('def (\n', encoding='utf-8')
    code = None
    try:
        census(can_fail, [bad])
    except SystemExit as e:
        code = e.code
    say(code == 2, 'arm D: an unparseable input exits 2 UNVERIFIED, never a count',
        'exit %s' % code)

    print()
    print('failed: %d' % len(FAILS))
    for f in FAILS:
        print('  - ' + f)
    print('BLIND_PROBE_CENSUS=' + ('PASS' if not FAILS else 'FLAGGED'))
    print('SCOPE: whether a failing path EXISTS in each file, and whether the file is an')
    print('  entrypoint or an importable module. NOT whether any existing failing path is')
    print('  reached, and NOT whether any blind file\'s published figures are wrong.')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
