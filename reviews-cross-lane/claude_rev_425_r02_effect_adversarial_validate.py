#!/usr/bin/env python3
"""Does the certificate beside this file have a path to red?

A certificate that cannot go red certifies nothing, and this lane has shipped
two of those. Four arms, each of which MUST make the certificate exit non-zero:

  V1  nothing read              no argument at all          -> exit 2
  V2  nothing read              a directory with no subject -> exit 2
  V3  the subject moved         one behaviour-neutral comment appended to
                                runtime.py, so the pin no longer matches
                                -> exit 1
  V4  the defect repaired       the A2 replay scan widened to the whole
                                events table, which is the repair the
                                certificate's own mutation arm applies
                                -> exit 1, and the failing row must be the
                                   shared-receipt row

V3 and V4 together separate the two ways the certificate can be wrong: pinned to
a tree that no longer exists, and recording a defect that is gone. A certificate
that passes V3 is not pinned; one that passes V4 is not measuring the defect.

    python3 -I claude_rev_425_r02_effect_adversarial_validate.py <subject dir>
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, 'claude_rev_425_r02_effect_adversarial.py')


def run(args):
    p = subprocess.run([sys.executable, '-I', CERT] + args, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def copy(sub, edit=None):
    dst = os.path.join(tempfile.mkdtemp(), 'subject')
    shutil.copytree(sub, dst)
    if edit:
        p = os.path.join(dst, 'runtime.py')
        text = open(p, encoding='utf-8').read()
        old, new = edit
        if old not in text:
            raise SystemExit('VALIDATOR INERT: anchor absent: ' + old[:60])
        open(p, 'w', encoding='utf-8').write(text.replace(old, new, 1))
    return dst


def main(sub):
    if not os.path.exists(os.path.join(sub, 'runtime.py')):
        print('NOTHING_READ=UNVERIFIED: %s holds no runtime.py' % sub)
        return 2
    rows, fails = [], 0

    rc, out = run([])
    rows.append(('V1 no argument', rc, 2, 'SUBJECT_UNREAD' in out))
    rc, out = run([tempfile.mkdtemp()])
    rows.append(('V2 empty directory', rc, 2, 'absent' in out or 'UNVERIFIED' in out))

    moved = copy(sub, ('"""Synthetic local runtime experiment. No model/platform integration."""',
                       '"""Synthetic local runtime experiment. No model/platform integration."""\n# behaviour-neutral'))
    rc, out = run([moved])
    rows.append(('V3 subject moved (pin must break)', rc, 1, 'PIN runtime.py' in out and '[FAIL]' in out))

    repaired = copy(sub, ("SELECT data FROM events WHERE task=? AND kind LIKE 'EFFECT_RECONCILED_%'\",(task_id,)",
                          "SELECT data FROM events WHERE kind LIKE 'EFFECT_RECONCILED_%'\",()"))
    rc, out = run([repaired])
    hit = any(l.startswith('[FAIL]') and 'A2 second effect closed with the SAME evidence_id' in l
              for l in out.splitlines())
    rows.append(('V4 defect repaired (A2 row must break)', rc, 1, hit))

    width = max(len(r[0]) for r in rows)
    for name, rc, want, detail in rows:
        ok = (rc == want) and detail
        if not ok:
            fails += 1
        print('[%s] %-*s exit=%s expected=%s evidence=%s'
              % ('ok  ' if ok else 'FAIL', width, name, rc, want, detail))
    print()
    print('ARMS %d  FIRED %d  INERT %d' % (len(rows), len(rows) - fails, fails))
    if fails:
        print('RESULT=VALIDATOR_NOT_LOAD_BEARING -- an arm that must redden the '
              'certificate did not. The certificate is not evidence until this is fixed.')
        return 1
    print('RESULT=CERTIFICATE_CAN_GO_RED on all four arms.')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print('usage: ..._validate.py <cognitive_runtime_pilot dir>')
        print('NOTHING_READ=UNVERIFIED')
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
