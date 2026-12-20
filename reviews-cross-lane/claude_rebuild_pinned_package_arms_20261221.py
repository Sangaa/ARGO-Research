"""Does rebuild_pinned_package.py --self-test discriminate, or only decorate?

The gate runs the tool's own --self-test. A self-test that cannot fail is the
exact defect this tool's own family (unfailable_assertions, check_probes_can_fail)
exists to catch, and nothing in the repository had asked the question of it,
because its arms live behind a flag inside the tool and `unrun_checkers`'s
candidate set does not reach them (the gate's own comment, lines 367-370, says so).

Each guard is weakened one clause at a time, in its own pristine copy, baseline
first. --self-test must exit non-zero for each.

    python3 -I -B rpp_arms.py <research_root>
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

M = [
 ('harness_parse_error', "    if error:\n        return verdict('UNVERIFIED', 2, error)",
  "    if error and False:\n        return verdict('UNVERIFIED', 2, error)",
  'a harness that will not parse, or declares no pins, is not refused'),
 ('pin_not_found', "        if err:\n            return verdict('UNVERIFIED', 2, err,",
  "        if err and False:\n            return verdict('UNVERIFIED', 2, err,",
  'a pin absent from the repository is not refused'),
 ('members_differ', "        if written != sorted(members):",
  "        if written != sorted(members) and False:",
  'zip members differing from the declared pins is not FLAGGED'),
 ('nul_name_arm', "SELF_TEST_NUL_NAME % blob_id(payload), payload)",
  "SELF_TEST_GOOD % blob_id(payload), payload)",
  'the arm for a truncated pin name is swapped for a good harness'),
 ('rehash_mismatch', "            if got != pin:",
  "            if got != pin and False:",
  'written bytes that do not hash back to their pin are not FLAGGED'),
]


def run(tools):
    p = subprocess.run([sys.executable, '-I', str(tools / 'rebuild_pinned_package.py'),
                        '--self-test'], capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr


def main(argv):
    src = Path(argv[1]).resolve() / 'tools'
    if not (src / 'rebuild_pinned_package.py').is_file():
        print('RESULT=UNVERIFIED -- subject not found; nothing was read')
        return 2
    base = Path(tempfile.mkdtemp()) / 'tools'
    shutil.copytree(src, base, ignore=shutil.ignore_patterns('__pycache__'))
    rc, out = run(base)
    ok = rc == 0 and 'SELF_TEST=PASS' in out
    print('BASELINE %-6s rc=%d' % ('ok' if ok else 'BROKEN', rc))
    if not ok:
        print('RESULT=UNVERIFIED -- baseline did not reproduce in this layout')
        print(out[-900:]); return 1
    fired = inert = 0
    for name, old, new, what in M:
        w = Path(tempfile.mkdtemp()) / 'tools'
        shutil.copytree(src, w, ignore=shutil.ignore_patterns('__pycache__'))
        t = w / 'rebuild_pinned_package.py'
        s = t.read_text()
        if s.count(old) != 1:
            print('%-22s INERT  anchor appears %d time(s)' % (name, s.count(old))); inert += 1; continue
        t.write_text(s.replace(old, new, 1))
        rc, out = run(w)
        red = rc != 0
        print('%-22s %-6s rc=%d | %s' % (name, 'FIRED' if red else 'MISSED', rc, what))
        fired += red
        shutil.rmtree(w.parent, ignore_errors=True)
    print('ARMS %d fired, %d missed, %d inert, of %d' % (fired, len(M)-fired-inert, inert, len(M)))
    print('RESULT=%s' % ('SELF_TEST_DISCRIMINATES' if fired == len(M) else 'GAPS_OR_INERT'))
    return 0 if fired == len(M) else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
