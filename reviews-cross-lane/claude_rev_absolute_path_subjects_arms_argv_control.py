"""Control for the argv guard added to claude_rev_absolute_path_subjects_arms.py.

The arms file requires its SUBJECT to refuse a missing input with rc=2 (its arm 1). It
enforced that and broke it: with no argument of its own it raised IndexError and exited 1.
A guard is only a guard if removing it turns this red, so that is what arm B does.

  A  guard present, no argument      -> rc 2, empty stdout, UNVERIFIED on stderr
  B  guard REMOVED (revert, in a disposable copy), no argument
                                     -> rc not 2, 'IndexError' on stderr
                                        (the revert is asserted effective before it is read)
  C  guard present, valid subject    -> rc 0 and stdout byte-identical to the deposited
                                        log, i.e. the guard changed no measurement

Exit 0 = all three as predicted. Exit 1 = one was not. Exit 2 = UNVERIFIED, nothing measured.

Usage: python3 -I -B claude_rev_absolute_path_subjects_arms_argv_control.py <repo-root>
"""
import hashlib, subprocess, sys, tempfile
from pathlib import Path

D = 'reviews-cross-lane'
ARMS = 'claude_rev_absolute_path_subjects_arms.py'
SUBJECT = 'claude_rev_absolute_path_subjects.py'
LOG = 'claude_rev_absolute_path_subjects_arms.log'
GUARD = """    if len(sys.argv) != 2:
        print("UNVERIFIED: usage: %s <path-to-subject>" % pathlib.Path(sys.argv[0]).name,
              file=sys.stderr)
        return 2
"""


def unverified(msg):
    print('UNVERIFIED: ' + msg, file=sys.stderr)
    raise SystemExit(2)


def run(script, *args, cwd=None):
    p = subprocess.run([sys.executable, '-I', '-B', str(script), *args],
                       capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout, p.stderr


def main():
    if len(sys.argv) != 2:
        unverified('usage: %s <repo-root>' % Path(sys.argv[0]).name)
    root = Path(sys.argv[1]).resolve()
    arms, subject, log = root / D / ARMS, root / D / SUBJECT, root / D / LOG
    for p in (arms, subject, log):
        if not p.is_file():
            unverified('%s is missing' % p)
    text = arms.read_text()
    if text.count(GUARD) != 1:
        unverified('the guard block is not present exactly once in %s' % ARMS)

    results = []

    rc, out, err = run(arms)
    results.append(('A guard_present_no_argument', rc == 2 and out == '' and 'UNVERIFIED' in err,
                    'rc=%d stdout=%dB stderr=%r' % (rc, len(out), err.strip()[:60])))

    d = Path(tempfile.mkdtemp(prefix='argv-control-'))
    reverted = d / ARMS
    reverted.write_text(text.replace(GUARD, ''))
    if reverted.read_text() == text:
        unverified('the revert is inert: the guard block was not removed')
    rc, out, err = run(reverted)
    results.append(('B guard_removed_no_argument', rc != 2 and 'IndexError' in err,
                    'rc=%d last_stderr_line=%r' % (rc, err.strip().splitlines()[-1] if err.strip() else '')))

    rc, out, _ = run(arms, str(subject), cwd=root)
    same = out == log.read_text()
    results.append(('C guard_present_valid_subject', rc == 0 and same,
                    'rc=%d stdout_equals_deposited_log=%s sha256=%s'
                    % (rc, same, hashlib.sha256(out.encode()).hexdigest()[:16])))

    for name, ok, note in results:
        print('%-32s %s  %s' % (name, 'as predicted' if ok else 'NOT AS PREDICTED', note))
    good = all(ok for _, ok, _ in results)
    print('ARGV_GUARD_CONTROL %s %d/%d'
          % ('PASS' if good else 'FAIL', sum(ok for _, ok, _ in results), len(results)))
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
