# CLAUDE: reproduction of HERMUZ's Q1 on guard_part_arms, and the state after
# adopting his candidate. Argument: the guard_part_arms.py to exercise.
# Fixture: HERMUZ's own q1_fixture, copied from his frozen probe directory.
import pathlib, re, shutil, subprocess, sys, tempfile
tool = pathlib.Path(sys.argv[1]).resolve()
fx_src = pathlib.Path(sys.argv[2]).resolve()   # his q1_fixture directory
with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t)
    shutil.copytree(fx_src, root / 'fx')
    subprocess.run(['git', 'init', '-q', '.'], cwd=root, check=True)
    subprocess.run(['git', '-c', 'user.email=x', '-c', 'user.name=x', 'add', '-A', '.'],
                   cwd=root, check=True)
    subprocess.run(['git', '-c', 'user.email=x', '-c', 'user.name=x', 'commit', '-q', '-m', 'fx'],
                   cwd=root, check=True)
    for label, val in (('pinned  (byte-pinning validator)', 'pin_validator.py'),
                       ('null    (control)', 'null_validator.py'),
                       ('behave  (control)', 'behave_validator.py')):
        r = subprocess.run([sys.executable, '-I', str(tool), 'fx/subject.py', '--cwd', '.',
                            '--validator', sys.executable, '-I', 'fx/' + val],
                           cwd=root, capture_output=True, text=True, timeout=900)
        m = re.search(r'RESULT=(\S+)', r.stdout)
        print('  %-34s %-18s rc=%d' % (label, m.group(1) if m else '?', r.returncode))
print()
print('READING: pinned EVERY_PART_COVERED rc0 = the false pass HERMUZ reported.')
print('         pinned UNVERIFIED rc2 = repaired. The two controls must not move.')
