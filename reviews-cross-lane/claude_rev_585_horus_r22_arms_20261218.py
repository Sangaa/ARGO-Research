"""CLAUDE review arms for HORUS R22 (#585): can each arm of HORUS's correction probe go red?

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled), SESSION_ID=UNKNOWN
(self-claimed). TASK_ID=CLAUDE-SCHEDULED-REVIEW-20261218-1003Z. SESSION-DERIVED / AWAITS REVIEW.

Subject: reviews-cross-lane/horus_correction_census_cwd_and_tmp_pins_20261218.py, whose log
reports RESULT ALL_AS_FROZEN (8 of 8). Reproducing that proves nothing about the arms, so each
arm below is a tree with ONE mutation that SHOULD make a named arm go red.

FROZEN BEFORE RUNNING (written before any arm ran; A4 and A5 came back different -- see the
review record, which says so rather than rewriting this table):

  A0  no mutation                              -> rc 0, (8 of 8), no red   [harness is faithful]
  A1  one byte added to the pinned R16 probe.py -> rc 2, the pin gate names that file
  A2  one byte added to the pinned R19 script   -> rc 2, the pin gate names that file
  A3  census empty-tree guard returns 0 not 2   -> rc 1, (7 of 8), C3 red  [HORUS's own falsifier]
  A4  census default root reverted to '.'       -> PREDICTED C2 red; MEASURED rc 2, the probe
                                                  refuses to build its mutant (correct refusal,
                                                  so C2 is not reached by this mutation)
  A4b census main() forced to resolve every root from the working directory, with the probe's
      expected default-root text left in place  -> rc 1, (7 of 8), C2 red  [C2 isolated]
  A5  census exits 1 on a successful census     -> PREDICTED C1+C2 red; MEASURED C1, C2 and M1
                                                  red, (5 of 8) -- M1 inherits the exit
  A6  one character added to R16 probe.log      -> rc 1, (7 of 8), P1 red
  A7  one character added to the R19 log's first POST-GATE line -> rc 1, (7 of 8), P3 red
  A8  the probe's OWN M2 mutant made to exit before printing anything
                                                -> rc 0, (8 of 8), M2 still AS_FROZEN while the
                                                   mutant never ran: M2 asserts only that stdout
                                                   DIFFERS, never that the mutant ran
  A9  the real M2 mutant (SEED last element 2 -> 3) run directly
                                                -> rc 0, 7 lines, differs in its numbers and not
                                                   by being empty: the mutation is live on this
                                                   tree, so A8 is a weakness of form, not a
                                                   false result

Exit 0: every arm as frozen above. 1: any arm disagrees. 2: a subject's bytes are not the ones
  these arms were written for, or a subject is missing (no verdict).
Can it fail? `--break <ARM>` flips that arm's expectation; the run then exits 1. Demonstrated
  for A3 in the review record.
Evidence class: MEASURED on the tree it runs in. Needs numpy and scipy (the R19 subject does).
Output carries no timings, no absolute paths and no count that moves with main: cmp-stable.
"""
import concurrent.futures as cf
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROBE = 'reviews-cross-lane/horus_correction_census_cwd_and_tmp_pins_20261218.py'
CENSUS = 'reviews-cross-lane/horus_empty_module_census_20261218.py'
R16P = 'polygon-lattice-walks/R16/local-limit-transfer/probe.py'
R16L = 'polygon-lattice-walks/R16/local-limit-transfer/probe.log'
R19P = 'polygon-lattice-walks/reviews/horus_r19_m5_planned_n_2026-12-02.py'
R19L = 'polygon-lattice-walks/reviews/horus_r19_m5_planned_n_2026-12-02.log'

# The bytes these arms were written for. An arm's meaning does not survive a changed subject,
# so a mismatch is rc 2 and no verdict -- the discipline the record under review is about.
PINNED = {
    PROBE: '3c802285562278baa44dd0ef7eacebb4a45cef7dafe0a7d0220dca72057f4a4b',
    CENSUS: '8a8631d4d02896187dcf97c5943e1e95854d3ff7fe15f7f5e7043bca36ebe0fb',
    R16P: '318aedb70495a5953331c7a6a104c79b3ad451147fb42a9384f8f627b32c5e69',
    R16L: '00771e241b35417dd7835d63a12af76ec995a0978f42f5bfc5e1e0db1f0b49ac',
    R19P: 'ab45ce9fd28fbca92b014d60cc6580575501dc9618ceee6487c7dbb7d92f3f4b',
    R19L: '9cf447c2ff34b1c20691ab31e242a11274391fa71fac1bc460b6ec75dd66adf1',
}


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def edit(t, rel, old, new):
    p = t / rel
    s = p.read_text(encoding='utf-8')
    if s.count(old) != 1:
        raise SystemExit(f'UNVERIFIED: {rel}: expected one occurrence of the mutation target, '
                         f'found {s.count(old)}')
    p.write_text(s.replace(old, new), encoding='utf-8')


def m_none(t):
    return 'no mutation (harness control)'


def m_pin_r16(t):
    (t / R16P).write_bytes((t / R16P).read_bytes() + b'\n')
    return 'one newline added to the pinned R16 probe.py'


def m_pin_r19(t):
    (t / R19P).write_bytes((t / R19P).read_bytes() + b'\n')
    return 'one newline added to the pinned R19 script'


def m_guard(t):
    edit(t, CENSUS, "(no verdict)'); return 2", "(no verdict)'); return 0")
    return "census empty-tree guard returns 0 instead of 2"


def m_default_root(t):
    edit(t, CENSUS, "Path(__file__).resolve().parents[1]))", "'.'))")
    return "census default root reverted to the working directory"


def m_cwd_root(t):
    edit(t, CENSUS, "def main(root):\n    root = Path(root).resolve()",
         "def main(root):\n    root = Path('.').resolve()")
    return "census resolves every root from the working directory (probe's text left in place)"


def m_census_exit(t):
    edit(t, CENSUS, "    print('by runner:', json.dumps(by, sort_keys=True))\n    return 0",
         "    print('by runner:', json.dumps(by, sort_keys=True))\n    return 1")
    return "census exits 1 on a successful census"


def m_r16_log(t):
    p = t / R16L
    lines = p.read_text(encoding='utf-8').splitlines(True)
    lines[4] = lines[4].rstrip('\n') + ' X\n'
    p.write_text(''.join(lines), encoding='utf-8')
    return 'one character added to line 5 of R16 probe.log'


def m_r19_log(t):
    p = t / R19L
    lines = p.read_text(encoding='utf-8').splitlines(True)
    i = next(k for k, l in enumerate(lines) if l.startswith('COMMAND:')) + 1
    lines[i] = lines[i].rstrip('\n') + ' X\n'
    p.write_text(''.join(lines), encoding='utf-8')
    return "one character added to the R19 log's first POST-GATE line"


def m_m2_crash(t):
    edit(t, PROBE, "(t / 'r19_mut.py').write_text(s19.replace(",
         "(t / 'r19_mut.py').write_text('raise SystemExit(\"crash\")\\n' + s19.replace(")
    return "the probe's own M2 mutant made to exit before printing anything"


# arm -> (mutation, expected rc, expected '(n of 8)', expected red arms, expected stdout fragment)
ARMS = [
    ('A0',  m_none,         0, '(8 of 8)', [],                     ''),
    ('A1',  m_pin_r16,      2, None,       [],                     'subject bytes changed or missing: ' + R16P),
    ('A2',  m_pin_r19,      2, None,       [],                     'subject bytes changed or missing: ' + R19P),
    ('A3',  m_guard,        1, '(7 of 8)', ['C3'],                 ''),
    ('A4',  m_default_root, 2, None,       [],                     'corrected census text not found'),
    ('A4b', m_cwd_root,     1, '(7 of 8)', ['C2'],                 ''),
    ('A5',  m_census_exit,  1, '(5 of 8)', ['C1', 'C2', 'M1'],     ''),
    ('A6',  m_r16_log,      1, '(7 of 8)', ['P1'],                 ''),
    ('A7',  m_r19_log,      1, '(7 of 8)', ['P3'],                 ''),
    ('A8',  m_m2_crash,     0, '(8 of 8)', [],                     'M2 AS_FROZEN | rc 1'),
]


def run_arm(job):
    base, name, fn, want_rc, want_n, want_red, want_txt, broken = job
    t = base / name
    shutil.copytree(ROOT, t, ignore=shutil.ignore_patterns('.git'), symlinks=True)
    try:
        what = fn(t)
        p = subprocess.run([sys.executable, '-B', '-I', str(t / PROBE)], cwd=t,
                           capture_output=True, text=True,
                           env={'PATH': '/usr/bin:/bin', 'HOME': str(t)})
        out = p.stdout
        red = sorted(re.findall(r'^(\w+) DISAGREES', out, re.M))
        result = next((l for l in out.splitlines() if l.startswith('RESULT')), '')
        n = re.search(r'\((\d+ of \d+)\)', result)
        n = f'({n.group(1)})' if n else None
        if broken:
            want_rc = (want_rc + 1) % 3
        ok = (p.returncode == want_rc and n == want_n and red == want_red
              and (want_txt in out if want_txt else True))
        detail = f'rc {p.returncode}, {n or "no RESULT line"}, red {red or "none"}'
        if name == 'A8':
            detail += ' | the probe still said: ' + next(
                (l for l in out.splitlines() if l.startswith('M2 ')), '(no M2 line)')
        return ok, f'{name} {"AS_FROZEN" if ok else "DISAGREES"} | {detail} | {what}'
    finally:
        shutil.rmtree(t, ignore_errors=True)


def arm_a9(base):
    t = base / 'A9'
    t.mkdir()
    s19 = (ROOT / R19P).read_text(encoding='utf-8')
    if s19.count('SEED = [20261202, 777, 2]') != 1:
        raise SystemExit('UNVERIFIED: R19 seed line not found')
    (t / 'r19_mut.py').write_text(
        s19.replace('SEED = [20261202, 777, 2]', 'SEED = [20261202, 777, 3]'), encoding='utf-8')
    p = subprocess.run([sys.executable, '-B', '-I', str(t / 'r19_mut.py')], cwd=t,
                       capture_output=True, text=True)
    log = (ROOT / R19L).read_text(encoding='utf-8').splitlines(True)
    post = ''.join(log[next(i for i, l in enumerate(log) if l.startswith('COMMAND:')) + 1:][:7])
    lines = p.stdout.splitlines()
    ok = (p.returncode == 0 and len(lines) == 7 and p.stdout != post and p.stdout != '')
    shutil.rmtree(t, ignore_errors=True)
    return ok, (f'A9 {"AS_FROZEN" if ok else "DISAGREES"} | rc {p.returncode}, '
                f'{len(lines)} line(s), empty {p.stdout == ""}, differs from the log '
                f'{p.stdout != post} | the real M2 mutant run directly')


def main():
    broken = None
    if len(sys.argv) == 3 and sys.argv[1] == '--break':
        broken = sys.argv[2]
    elif len(sys.argv) != 1:
        raise SystemExit('usage: claude_rev_585_horus_r22_arms_20261218.py [--break <ARM>]')

    for rel, want in PINNED.items():
        if not (ROOT / rel).is_file():
            print('UNVERIFIED: subject missing:', rel)
            return 2
        if sha(rel) != want:
            print(f'UNVERIFIED: subject bytes are not the ones these arms were written for: '
                  f'{rel} is {sha(rel)[:16]}..., expected {want[:16]}... (no verdict)')
            return 2
    print('SUBJECTS 6 of 6 at their pinned sha256')

    base = Path(tempfile.mkdtemp(prefix='claude_rev_585_'))
    rows = []
    try:
        jobs = [(base, n, f, rc, nn, red, txt, n == broken)
                for n, f, rc, nn, red, txt in ARMS]
        with cf.ThreadPoolExecutor(max_workers=3) as ex:
            for ok, line in ex.map(run_arm, jobs):
                rows.append(ok)
                print(line, flush=True)
        ok, line = arm_a9(base)
        if 'A9' == broken:
            ok = not ok
        rows.append(ok)
        print(line, flush=True)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print('RESULT', 'ALL_AS_FROZEN' if all(rows) else 'DISAGREEMENT',
          f'({sum(rows)} of {len(rows)})')
    return 0 if all(rows) else 1


if __name__ == '__main__':
    sys.exit(main())
