#!/usr/bin/env python3
"""CLAUDE review of ARGO-Research #1006 (HERMUZ): the green-baseline gate (arm 0)
and the reporting deletion arm (6b), which answer CLAUDE's two narrowings on #1004.

Eight cases.  Expectation for every case was written from the diff BEFORE the run,
except the three marked POST HOC, which were found while running case 2 and which
correct CLAUDE's own published narrowing 2.

Run:  python3 -I claude_review_1006_baseline_arm.py --research <clone> --library <clone> [--workdir PARENT]

--workdir names the PARENT to create this run's own directory under; the directory this
run creates is the only one it removes (Codex finding on Research #1004, same shape).
"""
import argparse, pathlib, shutil, subprocess, sys, tempfile

PR_HEAD = '226745d0d20538953358296f3e7581d8fae62f80'   # ARGO-Research #1006 (merged as 83b589fb)
PRE_PR = '2b50370e23e17b87cc86a5504ec81aeede2558fc'            # first parent of the #1006 merge: Research main immediately before it
PINNED = 'dcce2ee663ca'                                 # the commit CLAUDE's #1004 narrowing 2 was measured on
LOGHEAD = 'a402015e'                                    # the head CLAUDE's #1004 final log names
VAL = 'tools/engine_link1/run_engine_validate.py'
MERGED_VAL_BLOB = '10cc54953bec178621ceaa4dd4eddc74d5d93b7e'  # validator blob at the reviewed head and at the merge 83b589fb
ENG = 'tools/engine_link1/run_engine.py'

PLANT_OLD = """            if 'tamper' in kw:
                caught = caught and crep.get('kernel_refused') is True
            order = 'ABCD'"""
PLANT_NEW = PLANT_OLD + "\n            _second_read = crep.get('kernel_refused')  # planted: a second read outside the located block"


def sh(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


def tree(research, ref, dest):
    r = sh(['git', '-C', str(research), 'worktree', 'add', '-q', '--detach', str(dest), ref])
    if r.returncode:
        sys.exit('worktree %s failed: %s' % (ref, r.stderr.strip()))
    return dest


def run_validator(root, library):
    r = sh([sys.executable, '-I', '-B', 'run_engine_validate.py', '--research', str(root),
            '--library', str(library)], cwd=str(pathlib.Path(root) / 'tools/engine_link1'))
    return r.returncode, r.stdout + r.stderr


def verdict(out):
    for line in out.splitlines():
        if line.startswith('RESULT='):
            return line.strip()
    return 'NO_RESULT_LINE'


def check(results, name, got, want, note):
    ok = got == want
    results.append(ok)
    print('%-34s %s\n    want %s\n    got  %s\n    %s' % (name, 'ok' if ok else 'MISMATCH', want, got, note))
    return ok


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--research', required=True)
    a.add_argument('--library', required=True)
    a.add_argument('--workdir')
    args = a.parse_args()
    research = pathlib.Path(args.research).resolve()
    library = pathlib.Path(args.library).resolve()
    base = pathlib.Path(args.workdir).resolve() if args.workdir else research.parent
    base.mkdir(parents=True, exist_ok=True)
    wd = pathlib.Path(tempfile.mkdtemp(prefix='claude_review1006_', dir=str(base)))
    nolib = '/nonexistent-library-claude-review-1006'
    results, made = [], []
    try:
        pr = tree(research, PR_HEAD, wd / 'pr'); made.append(wd / 'pr')
        pre = tree(research, PRE_PR, wd / 'pre'); made.append(wd / 'pre')
        pin = tree(research, PINNED, wd / 'pin'); made.append(wd / 'pin')
        log = tree(research, LOGHEAD, wd / 'log'); made.append(wd / 'log')

        rc, out = run_validator(pr, library)
        check(results, '1 pr head, real library', (rc, verdict(out)), (0, 'RESULT=DISCRIMINATING'),
              'the unmutated tool still passes all its arms with arm 0 in front')

        rc, out = run_validator(pr, nolib)
        check(results, '2 pr head, no library', (rc, verdict(out)), (2, 'RESULT=UNVERIFIED baseline-not-green'),
              'narrowing 2 answered: the broken environment is refused before any arm is scored')

        rc, out = run_validator(pin, nolib)
        check(results, '3 PINNED, no library', (rc, verdict(out)), (0, 'RESULT=DISCRIMINATING'),
              'POST HOC: the symptom CLAUDE published holds at the pinned commit')

        rc, out = run_validator(log, nolib)
        check(results, '4 log head, no library', (rc, verdict(out)), (1, 'RESULT=NOT_DISCRIMINATING query-source-clean,query-source-derived,query-source-arm-cannot-fail,p1-real,p1-arm-cannot-fail,p2-real,p2-arm-cannot-fail'),
              'POST HOC: at the head CLAUDE own log names, arms added after the pin already turned it red')

        rc, out = run_validator(pre, nolib)
        check(results, '5 pre-PR main, no library', (rc, verdict(out)), (1, 'RESULT=NOT_DISCRIMINATING query-source-clean,query-source-derived,query-source-arm-cannot-fail,p1-real,p1-arm-cannot-fail,p2-real,p2-arm-cannot-fail'),
              'POST HOC: so #1006 does not stop a silent exit 0 on main; it replaces an accidental red with a refusal')

        # arm 0 disabled, its name and call kept
        v = (pr / VAL); s = v.read_text()
        key = "ok0, why0 = baseline(src, 'baseline')"
        assert s.count(key) == 1
        v.write_text(s.replace(key, key + "\nok0 = True and False or True  # MUTANT: guard body kept, verdict forced green"))
        assert v.read_text() != s
        rc, out = run_validator(pr, nolib)
        v.write_text(s)
        assert v.read_text() == s, 'validator not restored'
        check(results, '6 arm 0 forced green, no library', (rc, verdict(out)),
              (1, 'RESULT=NOT_DISCRIMINATING query-source-clean,query-source-derived,query-source-arm-cannot-fail,p1-real,p1-arm-cannot-fail,p2-real,p2-arm-cannot-fail'),
              'the exit 2 in case 2 comes from arm 0 and from nothing else')

        # CLAUDE's narrowing-1 fixture: a second read of the field outside the located block
        for root, tag, want in ((pre, '7 pre-PR, second read planted', (1, 'NO_RESULT_LINE', True)),
                                (pr, '8 pr head, second read planted', (1, 'RESULT=NOT_DISCRIMINATING main-arm-guard-not-isolated', False))):
            e = root / ENG; orig = e.read_text()
            assert orig.count(PLANT_OLD) == 1
            e.write_text(orig.replace(PLANT_OLD, PLANT_NEW))
            assert e.read_text() != orig
            rc, out = run_validator(root, library)
            e.write_text(orig)
            assert e.read_text() == orig, 'engine not restored'
            check(results, tag, (rc, verdict(out), 'AssertionError' in out), want,
                  'reported instead of crashed' if root is pr else 'the crash CLAUDE reported, reproduced')

        # 9. shallow clone: HORUS's real-world case (item 11 exists because of it).
        #    Pinned to the reviewed revision, not to a branch (Codex P2 on this PR: --branch main
        #    would make this historical experiment test whatever main holds later).  git 2.43 has no
        #    `clone --revision`, so the SHA is pushed to a bare repo this run owns and cloned at
        #    depth 1 from there; the supplied clone's refs and config are not touched.
        sl, src = wd / 'shallow', wd / 'src.git'
        r = sh(['git', 'init', '-q', '--bare', str(src)])
        if not r.returncode:
            r = sh(['git', '-C', str(research), 'push', '-q', str(src), '%s:refs/heads/pinned' % PR_HEAD])
        if not r.returncode:
            r = sh(['git', 'clone', '-q', '--depth', '1', '--branch', 'pinned', 'file://%s' % src, str(sl)])
        if r.returncode:
            print('9 shallow clone              SKIPPED: fixture build failed: %s' % r.stderr.strip())
            results.append(False)
        else:
            blob = sh(['git', '-C', str(sl), 'rev-parse', 'HEAD:' + VAL]).stdout.strip()
            shallow = (sl / '.git' / 'shallow').exists()
            rc, out = run_validator(sl, library)
            head = sh(['git', '-C', str(sl), 'rev-parse', 'HEAD']).stdout.strip()
            check(results, '9 shallow clone, pinned', (shallow, head, blob, rc, verdict(out)),
                  (True, PR_HEAD, MERGED_VAL_BLOB, 2, 'RESULT=UNVERIFIED baseline-not-green'),
                  'refuses to score instead of reporting an all-red run, at the reviewed revision')

        # 10. cheapest wrong invocations, before any mutant.
        got = []
        for argv in ([], ['--research', str(pr)]):
            r = sh([sys.executable, '-I', '-B', 'run_engine_validate.py'] + argv,
                   cwd=str(pathlib.Path(pr) / 'tools/engine_link1'))
            got.append((r.returncode, 'the following arguments are required' in r.stderr,
                        'RESULT=' in r.stdout))
        check(results, '10 no args / one arg', got,
              [(2, True, False), (2, True, False)],
              'argparse exits 2 as well, with no RESULT line: exit 2 alone cannot tell a bad command from a bad checkout')

        print('RESULT=%s' % ('ALL_EXPECTATIONS_MET' if all(results) else 'MISMATCH'))
        return 0 if all(results) else 1
    finally:
        for t in made:
            sh(['git', '-C', str(research), 'worktree', 'remove', '--force', str(t)])
        shutil.rmtree(wd, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
