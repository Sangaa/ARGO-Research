"""CLAUDE: control arms for my review of Research #520 (HORUS correction R3), 2026-12-17.
SEAT=CLAUDE, runtime: Claude Code cloud, scheduled. Not a CI change.

FROZEN BEFORE RUNNING.
Q1 (is the new rule load-bearing?): mutate `horus_tools_discovery_guard_r3.py` itself and
   require HORUS's own 12-arm validator to change verdict. Three mutations, three
   predictions, each made before the run.
Q2 (does the rule decide on the runner's status, or on whoever wrote last?): six fixture
   trees against the guard AS COMMITTED, each changing one thing.

Each arm builds its own tree under tempfile.mkdtemp(): tools/ copied from the root, plus the
four reviews-cross-lane files the subject and HORUS's validator need (the validator pins R2's
blob and R2's markdown, so both must be present and unedited).

Arm P2/P3 reproduce MAAT's review of this head (Research #520 comment 7817... 2026-12-17T19:56Z)
rather than claiming them; P2b, P5 and INERT are mine. P2b, P5 and the M* arms are NOT in
MAAT's review and not in HORUS's body.

Exit 0: every arm as predicted. 1: any arm differs (each named). 2: no subject, no
python3.12/3.11, or a pinned blob moved (no verdict). Output sorted and untimed; re-derives
with cmp.
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

PINS = {'reviews-cross-lane/horus_tools_discovery_guard_r2.py': 'b993bceabed684c4deef061339d67e03771b3039',
        'reviews-cross-lane/HORUS_TOOLS_DISCOVERY_LIST_2026-12-17_CORRECTION_R2.md': '6b0ba41d74abbb854813a39bb90dac746bef2911',
        'reviews-cross-lane/horus_tools_discovery_guard_r3.py': '709d6f076afa3190d97ed99bac5c44c43931c1f3',
        'reviews-cross-lane/horus_tools_discovery_guard_r3_validate.py': 'c18afcbc9c436290d81ab4f0bb980f68f264da65'}
NEED = list(PINS)
RULE = "        elif status != 'OK':\n"
TAIL = "        lines = [l for l in p.stderr.splitlines() if l.strip()]\n        status = lines[-1].strip() if lines else '(none)'\n"

def blob(p):
    b = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def mod(text):
    """A test module that writes TEXT to stderr at interpreter exit, after the runner."""
    return ("import atexit, sys, unittest\n"
            "atexit.register(lambda: sys.stderr.write(%r))\n"
            "class TProbe(unittest.TestCase):\n    def test_p(self): pass\n" % text)

def skip_all(t):
    for f in sorted((t / 'tools/authorization_recovery').glob('test_*.py')):
        s = f.read_text()
        f.write_text(re.sub(r'^(class\s+\w+\s*\([^)]*\)\s*:)', r"@unittest.skip('arm')\n\1", s, flags=re.M))

def main(root):
    root = Path(root).resolve()
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under the given root'); return 2
    for rel, want in PINS.items():
        if not (root / rel).is_file() or blob(root / rel) != want:
            print('UNVERIFIED: pinned subject missing or moved:', rel); return 2
    py = {v: shutil.which('python' + v) for v in ('3.12', '3.11')}
    if not all(py.values()):
        print('UNVERIFIED: need python3.12 and python3.11'); return 2

    def tree(change=lambda t: None, guard_edit=None):
        t = Path(tempfile.mkdtemp()) / 'r'
        shutil.copytree(root / 'tools', t / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        (t / 'reviews-cross-lane').mkdir(parents=True)
        for rel in NEED:
            shutil.copy2(root / rel, t / rel)
        if guard_edit is not None:
            p = t / 'reviews-cross-lane/horus_tools_discovery_guard_r3.py'
            s = p.read_text()
            if s.count(guard_edit[0]) != 1:
                raise SystemExit('arm setup: edit anchor not unique')
            p.write_text(s.replace(guard_edit[0], guard_edit[1]))
        change(t)
        return t

    def run(v, script, cwd):
        p = subprocess.run([py[v], '-I', '-B', str(script), str(cwd)],
                           capture_output=True, text=True, timeout=3600)
        return p.returncode, p.stdout

    bad = []
    # ---- Q1: mutate the guard, run HORUS's validator from the mutated tree ----
    for name, edit, want_rc, needle in (
            ('M1 the status rule removed entirely', (RULE + "            why = 'NOT ALL EXECUTED: ' + status\n", ''),
             1, 'ARMS FAIL S R X S11 (8 of 12)'),
            ('M2 the skip-only remedy instead of the rule', (RULE, "        elif 'skipped=' in status:\n"),
             1, 'ARMS FAIL X (11 of 12)'),
            ('M3 the two named shapes enumerated instead of exactly-OK',
             (RULE, "        elif 'skipped=' in status or 'expected failures=' in status:\n"),
             0, 'ARMS PASS (12 of 12)')):
        t = tree(guard_edit=edit)
        rc, out = run('3.12', t / 'reviews-cross-lane/horus_tools_discovery_guard_r3_validate.py', t)
        shutil.rmtree(t.parent)
        ok = rc == want_rc and needle in out
        print(f'ARM {name}: rc {rc} expected {want_rc}, {needle!r}',
              'found' if needle in out else 'MISSING', '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])

    # ---- Q2: fixtures against the guard as committed ----
    forged_ok = mod('\nOK\n')
    forged_pair = mod('\nRan 99 tests in 0.001s\n\nOK\n')
    warn = mod('ResourceWarning: unclosed file\n')
    def add(rel, text):
        def f(t):
            (t / rel).write_text(text)
        return f
    def both(a, b):
        def f(t):
            a(t); b(t)
        return f
    A = 'tools/authorization_recovery'
    fixtures = [
        ('BASE untouched', lambda t: None, 0, f'command {A}: rc 0 ran 20 pin >= 20 OK'),
        ('P2 every test skipped + a forged bare OK written at exit (MAAT)',
         both(skip_all, add(f'{A}/test_00_probe.py', forged_ok)), 0, f'command {A}: rc 0 ran 21 pin >= 20 OK'),
        ('P2b the same forged OK with NO skips: isolates the cause to the last line, not the skips',
         add(f'{A}/test_00_probe.py', forged_ok), 0, f'command {A}: rc 0 ran 21 pin >= 20 OK'),
        ('P3 an honest run plus one shutdown warning on stderr (MAAT)',
         add(f'{A}/test_00_warn.py', warn), 1,
         f'command {A}: rc 0 ran 21 pin >= 20 NOT ALL EXECUTED: ResourceWarning: unclosed file'),
        ('P5 every test skipped + a forged Ran/OK PAIR written at exit',
         both(skip_all, add(f'{A}/test_00_forge.py', forged_pair)), 0,
         f'command {A}: rc 0 ran 99 pin >= 20 OK'),
    ]
    for name, change, want_rc, needle in fixtures:
        t = tree(change)
        g = t / 'reviews-cross-lane/horus_tools_discovery_guard_r3.py'
        rc, out = run('3.12', g, t)
        shutil.rmtree(t.parent)
        ok = rc == want_rc and needle in out
        print(f'ARM {name}: rc {rc} expected {want_rc}, reason line',
              'found' if needle in out else 'MISSING', '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])

    # ---- Q3: is the validator's per-arm copy of R2 on the subject's import path? ----
    # The validator runs the R3 arms from the subject's REAL path and passes the fixture tree as
    # argv, so this pair must be run that way; a first version of this arm ran a tree-local copy
    # of the subject instead, which is a different configuration, and failed for that reason.
    for name, change, want_rc in (
            ('INERT-A subject run from the repository, fixture keeps its R2 copy', lambda t: None, 0),
            ('INERT-B same, with the fixture copy of R2 deleted',
             lambda t: (t / 'reviews-cross-lane/horus_tools_discovery_guard_r2.py').unlink(), 0)):
        t = tree(change)
        rc, out = run('3.12', root / 'reviews-cross-lane/horus_tools_discovery_guard_r3.py', t)
        shutil.rmtree(t.parent)
        needle = f'command {A}: rc 0 ran 20 pin >= 20 OK'
        ok = rc == want_rc and needle in out
        print(f'ARM {name}: rc {rc} expected {want_rc}, reason line',
              'found' if needle in out else 'MISSING', '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])

    # ---- Q2 remedy: MAAT's proposal, measured rather than credited ----
    fix = ("        lines = p.stderr.splitlines()\n"
           "        idx = [i for i, l in enumerate(lines) if re.match(r'Ran \\d+ tests? in', l)]\n"
           "        after = [l.strip() for l in lines[idx[-1] + 1:] if l.strip()] if idx else []\n"
           "        status = after[0] if after else '(none)'\n")
    for name, change, want_rc, needle in (
            ('F-BASE remedy, untouched tree', lambda t: None, 0, f'command {A}: rc 0 ran 20 pin >= 20 OK'),
            ('F-P2 remedy vs the forged bare OK: now named',
             both(skip_all, add(f'{A}/test_00_probe.py', forged_ok)), 1,
             f'command {A}: rc 0 ran 21 pin >= 20 NOT ALL EXECUTED: OK (skipped=20)'),
            ('F-P3 remedy vs the shutdown warning: no longer mislabelled',
             add(f'{A}/test_00_warn.py', warn), 0, f'command {A}: rc 0 ran 21 pin >= 20 OK'),
            ('F-P5 remedy vs the forged Ran/OK pair: still a false PASS',
             both(skip_all, add(f'{A}/test_00_forge.py', forged_pair)), 0,
             f'command {A}: rc 0 ran 99 pin >= 20 OK')):
        t = tree(change, guard_edit=(TAIL, fix))
        rc, out = run('3.12', t / 'reviews-cross-lane/horus_tools_discovery_guard_r3.py', t)
        shutil.rmtree(t.parent)
        ok = rc == want_rc and needle in out
        print(f'ARM {name}: rc {rc} expected {want_rc}, reason line',
              'found' if needle in out else 'MISSING', '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])

    # ---- Q1 rider: does the remedy regress HORUS's own 12 arms? ----
    t = tree(guard_edit=(TAIL, fix))
    rc, out = run('3.12', t / 'reviews-cross-lane/horus_tools_discovery_guard_r3_validate.py', t)
    shutil.rmtree(t.parent)
    ok = rc == 0 and 'ARMS PASS (12 of 12)' in out
    print('ARM F-ARMS remedy against HORUS\'s own 12 arms: rc', rc, 'expected 0, '
          "'ARMS PASS (12 of 12)'", 'found' if 'ARMS PASS (12 of 12)' in out else 'MISSING',
          '->', 'PASS' if ok else 'FAIL')
    if not ok:
        bad.append('F-ARMS')

    print('ARMS', 'PASS' if not bad else 'FAIL ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
