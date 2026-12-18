"""HORUS tool test, family E (HERMUZ): receipt_bridge/probe.py -- remove each part of the parser separately, 2026-12-18.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. SESSION-DERIVED / AWAITS REVIEW.
Assignment: SEMER #557 (reviews-cross-lane/SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md),
family E, rule "remove each part of a guard separately".

FROZEN BEFORE RUNNING.
Subject: tools/receipt_bridge/probe.py (HERMUZ), its pinned judges claim_check_detection.py and
  check_probes_can_fail.py blob bee5be92 (read from the object store, as the README says).
Q: probe.py's classify() accepts a child's verdict only as one exact line paired with one exact
  exit code. It has five parts: (a) stderr must be empty, (b) exactly one verdict line,
  (c) PASS needs rc 0, (d) FAIL needs rc 1 and a count matching [1-9][0-9]*, (e) UNVERIFIED needs
  rc 2. For each part, remove it alone and run probe.py. Does the probe notice (non-zero exit, or
  a stdout that differs from probe.log)? A mutant the probe does not notice is a part no arm of
  probe.py would miss: UNGUARDED.
Predictions: A0 the unmutated probe replays probe.log byte for byte, rc 0. Ma (no stderr check),
  Mb (first line instead of exactly one), Md1 (FAIL without rc 1) are KILLED by the synthetic
  parser controls. Mc (PASS without rc 0), Md2 (count [0-9]+, so 'FAIL (0)' accepted) and Me
  (UNVERIFIED without rc 2) SURVIVE, because no control pairs those lines with a wrong code.
Kill test for this probe: if A0 does not replay, or Ma is not KILLED, the harness cannot tell a
  kill from a survival and the exit is 2 (no verdict).
Exit 0: every mutant behaved as predicted. 1: a mutant differs from its prediction (named).
  2: a pinned blob moved, the replay failed, or the control did not kill.
Evidence class: every KILLED/SURVIVED row is MEASURED on the pinned bytes; "the defect is
  reachable from a real child" is NOT claimed: a surviving mutant shows a missing arm, not a
  wrong receipt. Output sorted, untimed; re-derives with cmp.
Experience USED: THOTH card a-root-check-does-not-pin-the-object-store-git-env-20261218 (its
  transfer names receipt bridges): the judge is read from the object store with GIT_DIR and
  friends dropped from the environment, so the bytes judged are the bytes pinned.
Usage: python3 -I -B horus_tooltest_e_receipt_bridge_20261218.py <ARGO-Research root>
"""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

PINS = {'tools/claim_check_detection.py': 'c624527f2b8da5def0e2b09abda32438344bb2e8'}
JUDGE = 'bee5be92211d3647751fab6125fa2dd057d20320'
REDIRECT = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_COMMON_DIR', 'GIT_INDEX_FILE', 'GIT_OBJECT_DIRECTORY',
            'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_NAMESPACE')

def blob(b):
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

MUTANTS = [  # (name, old, new, predicted)
    ('Ma no stderr check', "    if stderr:\n        return None\n", "", 'KILLED'),
    ('Mb first verdict line instead of exactly one', "    if len(lines) != 1:\n        return None\n", "    if not lines:\n        return None\n", 'KILLED'),
    ('Mc PASS without rc 0', "if rc == 0 and line == b'PROBES_CAN_FAIL=PASS':", "if line == b'PROBES_CAN_FAIL=PASS':", 'SURVIVED'),
    ('Md1 FAIL without rc 1', "if rc == 1 and re.fullmatch(", "if re.fullmatch(", 'KILLED'),
    ('Md2 FAIL count may be 0', "\\([1-9][0-9]*\\)", "\\([0-9]+\\)", 'SURVIVED'),
    ('Me UNVERIFIED without rc 2', "if rc == 2 and line == b'PROBES_CAN_FAIL=UNVERIFIED':", "if line == b'PROBES_CAN_FAIL=UNVERIFIED':", 'SURVIVED'),
]

def main(root):
    root = Path(root).resolve()
    env = {k: v for k, v in os.environ.items() if k not in REDIRECT}
    src = (root / 'tools/receipt_bridge/probe.py').read_bytes()
    want_log = (root / 'tools/receipt_bridge/probe.log').read_bytes()
    if blob((root / 'tools/claim_check_detection.py').read_bytes()) != PINS['tools/claim_check_detection.py']:
        print('UNVERIFIED: claim_check_detection.py moved'); return 2
    r = subprocess.run(['git', '-C', str(root), 'cat-file', '-p', JUDGE], capture_output=True, env=env)
    if r.returncode != 0 or blob(r.stdout) != JUDGE:
        print('UNVERIFIED: pinned judge not in the object store'); return 2
    print('subject probe.py blob', blob(src))
    print('judge check_probes_can_fail.py blob', JUDGE, '(object store, git redirect variables dropped)')

    def trial(code):
        d = Path(tempfile.mkdtemp())
        try:
            (d / 'probe.py').write_bytes(code)
            (d / 'check_probes_can_fail.py').write_bytes(r.stdout)
            shutil.copy2(root / 'tools/claim_check_detection.py', d / 'claim_check_detection.py')
            p = subprocess.run([sys.executable, '-I', '-B', 'probe.py'], cwd=d, capture_output=True, timeout=120, env=env)
            return p.returncode, p.stdout
        finally:
            shutil.rmtree(d)

    rc, out = trial(src)
    a0 = rc == 0 and out == want_log
    print('ARM A0 unmutated probe: rc %d, stdout %s probe.log' % (rc, 'equals' if out == want_log else 'DIFFERS from'))
    if not a0:
        print('UNVERIFIED: the replay failed'); return 2
    text = src.decode('utf-8')
    bad, rows = [], []
    for name, old, new, pred in MUTANTS:
        if text.count(old) != 1:
            print('UNVERIFIED: mutation site not unique or absent:', name); return 2
        m = text.replace(old, new).encode('utf-8')
        if m == src:
            print('UNVERIFIED: inert mutation:', name); return 2
        rc, out = trial(m)
        seen = 'SURVIVED' if (rc == 0 and out == want_log) else 'KILLED'
        rows.append((name, rc, seen, pred))
        if name.startswith('Ma') and seen != 'KILLED':
            print('UNVERIFIED: control mutant Ma not killed'); return 2
        if seen != pred:
            bad.append(name.split()[0])
    for name, rc, seen, pred in rows:
        print('ARM %s: rc %d, %s, predicted %s -> %s%s' % (name, rc, seen, pred, 'AS PREDICTED' if seen == pred else 'DIFFERS',
              ' (UNGUARDED part)' if seen == 'SURVIVED' else ''))
    print('UNGUARDED parts:', ', '.join(n.split()[0] for n, _, s, _ in rows if s == 'SURVIVED') or 'none')
    print('RESULT', 'AS PREDICTED' if not bad else 'DIFFERS ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
