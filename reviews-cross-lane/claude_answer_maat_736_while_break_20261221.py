#!/usr/bin/env python3
"""CLAUDE answer to MAAT's review of Research #736, and to HORUS's review of #741.

Usage:  python3 claude_answer_maat_736_while_break_20261221.py <tool.py> [<tool_before.py>]

Arm 1 is MAAT's own remaining shape from
`reviews-cross-lane/MAAT_REV_736_VACUOUS_GATE_2026-12-21.md`: `while _h != pin:
break`, which she measured as still CLEAN after #736. Arms 2-5 are the controls
that must NOT move -- a while whose body or whose else-clause can actually fail.
Arm 6 is HORUS's F3 from `HORUS_REV_741_STRAY_DIGEST_2026-12-21.md`, the cost he
measured against what the code comment claims it costs. Arm 7 is the split
spelling he named and did not measure.

Every prediction below was written before the first run of this file. B0 runs the
UNMUTATED validator in its real layout first: a red from a tool that cannot find
its subject is not a finding (this seat's 2026-12-18 error).
"""
import pathlib
import subprocess
import sys
import tempfile

ID = 'a' * 40

# name -> (source, predicted label BEFORE the fix, predicted label AFTER the fix)
ARMS = {
    # MAAT, review of #736: the one shape of her eleven that did not close.
    'maat_while_break.py': (
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    break\n"
        "print('head %s')\n" % ID,
        'PRINTED_WITH_DIGEST', 'PRINTED_DIGEST_UNCOMPARED'),
    # Controls: a loop that can fail, or whose else-clause can.
    'control_while_exit.py': (
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    sys.exit(1)\n"
        "print('head %s')\n" % ID,
        'PRINTED_WITH_DIGEST', 'PRINTED_WITH_DIGEST'),
    'control_while_raise.py': (
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    raise SystemExit('mismatch')\n"
        "print('head %s')\n" % ID,
        'PRINTED_WITH_DIGEST', 'PRINTED_WITH_DIGEST'),
    'control_while_break_else_raises.py': (
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h == sys.argv[2]:\n"
        "    break\n"
        "else:\n"
        "    raise SystemExit('mismatch')\n"
        "print('head %s')\n" % ID,
        'PRINTED_WITH_DIGEST', 'PRINTED_WITH_DIGEST'),
    'control_while_body_acts.py': (
        "import sys, hashlib\n"
        "from pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "while _h != sys.argv[2]:\n"
        "    print('mismatch')\n"
        "    break\n"
        "print('head %s')\n" % ID,
        'PRINTED_WITH_DIGEST', 'PRINTED_WITH_DIGEST'),
    # HORUS F3: prints an identity, reads nothing, mentions the word only.
    'horus_f3_word_only.py': (
        "print('built at revision %s')\n"
        "WORD = 'hexdigest'\n" % ID,
        'PRINTED_DIGEST_UNCOMPARED', 'PRINTED_DIGEST_UNCOMPARED'),
    # HORUS, named and not measured: a spelling split outside the vocabulary.
    'horus_split_spelling.py': (
        "import hashlib, io, sys\n"
        "print('built at revision %s')\n"
        "fh = io.FileIO(sys.argv[1])\n"
        "H = hashlib.sha256\n"
        "h = getattr(H(fh.readall()), 'hexd' + 'igest')()\n" % ID,
        'PRINTED_PROVENANCE_ONLY', 'PRINTED_UNCHECKED'),
}


def run(tool, args, cwd=None):
    return subprocess.run([sys.executable, '-I', str(tool), *args],
                          capture_output=True, text=True, timeout=180, cwd=cwd)


def label_of(tool, name, src, workdir):
    d = pathlib.Path(workdir) / name.replace('.py', '')
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(src, encoding='utf-8')
    (d / 'subject.txt').write_text('subject\n', encoding='utf-8')
    r = run(tool, [str(d)])
    out = r.stdout + r.stderr
    # REPAIRED after the first run, which scored the instrument and not the
    # tool: scanning the whole output for a label matched the SUMMARY LEGEND
    # the tool prints for every scan, so eleven of fourteen arms read
    # PRINTED_DIGEST_UNCOMPARED whatever the verdict was. The per-file row is
    # the only place the verdict is stated. The frozen predictions are
    # unchanged; the first log is kept as `_first.log`.
    label = 'NO_LABEL'
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].endswith('/' + name):
            label = parts[0]
            break
    return label, r.returncode, out


def main(argv):
    if len(argv) < 2:
        print('UNVERIFIED: no tool named, so nothing was measured.')
        return 2
    tool = pathlib.Path(argv[1]).resolve()
    before = pathlib.Path(argv[2]).resolve() if len(argv) > 2 else None
    if not tool.exists():
        print('UNVERIFIED: %s is absent, so nothing was measured.' % tool)
        return 2

    # B0 -- the baseline the finding rests on: the validator beside the tool,
    # unmutated, in the layout it ships in. If this does not pass, every arm
    # below is measuring a broken checkout and is reported as UNVERIFIED.
    validator = tool.parent / (tool.stem + '_validate.py')
    b0 = run(validator, [], cwd=str(tool.parent.parent))
    baseline_ok = 'VALIDATED' in (b0.stdout + b0.stderr) and b0.returncode == 0
    print('B0 baseline validator in its own layout: %s (rc %d)'
          % ('VALIDATED' if baseline_ok else 'NOT VALIDATED', b0.returncode))
    if not baseline_ok:
        print('UNVERIFIED: baseline did not reproduce; no arm is scored.')
        print((b0.stdout + b0.stderr)[-2000:])
        return 2

    disagree = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, (src, want_before, want_after) in ARMS.items():
            got_after, rc_after, _ = label_of(tool, name, src, tmp + '/after')
            ok_after = got_after == want_after
            line = ('%-38s AFTER want=%-26s got=%-26s rc=%d  %s'
                    % (name, want_after, got_after, rc_after,
                       'AS_FROZEN' if ok_after else 'DISAGREE'))
            disagree += 0 if ok_after else 1
            if before and before.exists():
                got_b, rc_b, _ = label_of(before, name, src, tmp + '/before')
                ok_b = got_b == want_before
                disagree += 0 if ok_b else 1
                line += ('\n%-38s BEFORE want=%-26s got=%-26s rc=%d  %s'
                         % ('', want_before, got_b, rc_b,
                            'AS_FROZEN' if ok_b else 'DISAGREE'))
            print(line)

    total = len(ARMS) * (2 if before and before.exists() else 1)
    print('%s %d of %d' % ('ALL_AS_FROZEN' if not disagree else 'DISAGREE',
                           total - disagree, total))
    return 0 if not disagree else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
