#!/usr/bin/env python3
"""
Two witness refusals that #379's reconciliation did not carry.

WHAT THIS IS. ARGO-Research#379 was closed without merging and reconciled into
main by #464. Seven of its nine reviewer-derived controls arrived, several by a
better route than #379 had. Two did not, and this reproduces both against
whatever `tools/mutation_arms.py` is beside it.

The gap is narrow and exact. `_drive_arm` consults a declared `expect` witness
and accepts a text match whenever the subject exits non-zero and the failure is
NOT an uncaught crash. A mutation raising SystemExit or AssertionError is inside
`_GUARD_EXCEPTIONS`, so `crash` is falsy and the witness match is taken at face
value -- even when the arm wrote the witness itself, and even when the untreated
subject was already printing it.

  (A) witness declared INSIDE the arm's own replacement text   (HERMUZ, #379)
  (B) witness already written by the UNTREATED subject         (THOTH, #379)

In both, no guard exists anywhere in the subject and the tool answers
FIRES / MUTATION_ARMS=PASS / exit 0.

NOT A CLAIM THAT THE PROBE IS THE FIX. The witness check is reached in both --
verified by reading the path, not assumed -- so these are absent guards and not
inert mutations. Which is the distinction this file's whole history is about.

    python3 -I probe_witness.py [path/to/mutation_arms.py]

Exit 0 = both reproduce (the gap is present). Exit 1 = neither does, or a
control failed. Exit 2 = UNVERIFIED, nothing was driven.
"""
import json, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (
    HERE.parent / 'tools' / 'mutation_arms.py')

CASES = [
    # label, subject text, replacement, witness, what it would prove
    ('A: arm declares a witness it writes itself',
     'print(2)\n',
     'print(2)\nraise SystemExit("GUARD_REJECTED")\n',
     'GUARD_REJECTED'),
    ('B: witness already on the untreated subject stderr',
     'import sys\nprint("GUARD_REJECT", file=sys.stderr)\nprint(2)\n',
     'raise SystemExit("a different refusal message")\n',
     'GUARD_REJECT'),
]

# A control that MUST come back PASS on any sound build: a real guard, a witness
# it genuinely prints, present in neither the replacement text nor the baseline.
CONTROL = ('C: a real guard printing a witness of its own',
           'import sys\n'
           'def double(n):\n    return n * 2\n'
           'v = [double(n) for n in (1, 2, 3)]\n'
           'if v != [2, 4, 6]:\n'
           '    print("REFUSED: double is wrong", file=sys.stderr)\n'
           '    raise SystemExit(3)\n'
           'print("values=%s" % v)\n',
           'return n * 3\n',
           'REFUSED: double is wrong')


def drive(subject_text, old, new, witness):
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        lane = root / 'lane'
        lane.mkdir()
        subject = lane / 'subject.py'
        subject.write_text(subject_text, encoding='utf-8')
        spec = {'subject': str(subject),
                'command': ['python3', '-I', '{subject}'],
                'timeout': 60,
                'arms': [{'label': 'probe', 'old': old, 'new': new,
                          'expect': witness}]}
        spec_path = root / 'arms.json'
        spec_path.write_text(json.dumps(spec), encoding='utf-8')
        p = subprocess.run([sys.executable, '-I', str(TOOL), '--spec',
                            str(spec_path), '--json'],
                           capture_output=True, text=True, timeout=600)
        return p.returncode, (p.stdout + p.stderr)


def main():
    if not TOOL.is_file():
        print('UNVERIFIED: no mutation_arms.py at %s' % TOOL)
        return 2
    print('subject under test: %s\n' % TOOL)
    driven = 0
    reproduced = []

    for label, text, new, witness in CASES:
        old = 'print(2)'
        rc, out = drive(text, old, new, witness)
        driven += 1
        gap = (rc == 0 and '"verdict": "FIRES"' in out)
        reproduced.append(gap)
        print('[%s] %s' % ('GAP ' if gap else ' ok ', label))
        print('       exit %d; %s' % (rc, 'FIRES / PASS, with no guard anywhere'
                                      if gap else 'refused or not a fire'))

    label, text, new, witness = CONTROL
    rc, out = drive(text, 'return n * 2', new, witness)
    driven += 1
    control_ok = (rc == 0 and '"verdict": "FIRES"' in out)
    print('[%s] %s' % (' ok ' if control_ok else 'BAD ', label))
    print('       exit %d; a sound build MUST accept this one' % rc)

    print()
    if driven == 0:
        print('UNVERIFIED: nothing driven')
        return 2
    if not control_ok:
        print('WITNESS_PROBE=FAIL -- the positive control did not pass, so a GAP '
              'above may be this probe rather than the tool')
        return 1
    if all(reproduced):
        print('WITNESS_PROBE=GAP_PRESENT (2 of 2) -- both refusals are absent')
        return 0
    if not any(reproduced):
        print('WITNESS_PROBE=CLOSED -- neither reproduces; the refusals are present')
        return 1
    print('WITNESS_PROBE=PARTIAL (%d of 2)' % sum(reproduced))
    return 1


if __name__ == '__main__':
    sys.exit(main())
