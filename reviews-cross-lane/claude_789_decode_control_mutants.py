#!/usr/bin/env python3
"""Do MAAT's #789 arms fire when the decode control is disabled, and only then?

Run from the repository root:
    python3 -I reviews-cross-lane/claude_789_decode_control_mutants.py

Each mutant keeps `_decodes` and the search loop PRESENT and disables the BODY,
so the module still imports -- a mutant that will not import is a FAIL of the
arm, not a pass of it (HORUS, #640). The mutant is written BESIDE the real tool
in tools/, not into a temporary directory, and removed afterwards: a probe that
runs its subject from a temp dir can score a red that the layout caused and not
the mutation (CLAUDE, measured 2026-12-18 and again 2026-12-21).
"""
import pathlib
import subprocess
import sys
import tempfile

TOOLS = pathlib.Path('tools').resolve()
SRC = (TOOLS / 'printed_identity_runtime.py').read_text(encoding='utf-8')
HAND = 'head 0123456789abcdef0123456789abcdef01234567'

MUTANTS = {
    # The control itself: every byte string is called decodable, so the search
    # never rejects the byte-0 flip and the tool is back to #789's behaviour.
    'M1_decodes_always_true': (
        "    try:\n        data.decode('utf-8')\n    except UnicodeDecodeError:\n"
        "        return False\n    return True\n",
        "    return True\n"),
    # The search: the window shrinks to the named byte even when none was named,
    # so a subject whose byte 0 breaks the decoding has nowhere to land.
    'M2_no_search_window': (
        "    window = ([offset] if offset_named\n"
        "              else range(offset, min(len(data), offset + 8)))\n",
        "    window = [offset]\n"),
    # Neutral control: a comment line only. Every arm must stay green.
    'M0_comment_only': (
        "    decoded = _decodes(bytes(data))\n",
        "    # neutral\n    decoded = _decodes(bytes(data))\n"),
}

CASES = [('t1', '\uc81c\ubaa9 report\n', 'je ec a0 9c'),
         ('t2', '\uc81c\ubaa9 report\n', 'je ec a0 9c'),
         ('t1', '\u1100 jamo report\n', 'jm e1 84 80'),
         ('t1', '\uc790\ub8cc report\n', 'ja ec 9e 90 (control)')]
CERTS = {
    't1': "import sys\nopen(sys.argv[1], encoding='utf-8').read()\nprint(%r)\n" % HAND,
    't2': ("import sys\ntry:\n    open(sys.argv[1], encoding='utf-8').read()\n"
           "except Exception:\n    sys.exit(2)\nprint(%r)\n" % HAND),
}


def run(tool, cert_name, text, d):
    cert = d / (cert_name + '.py')
    cert.write_text(CERTS[cert_name], encoding='utf-8')
    subj = d / 's.txt'
    subj.write_text(text, encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(tool), str(cert),
                        '--subject', str(subj), '--', str(subj)],
                       capture_output=True, text=True, timeout=300)
    res = [l.split()[0] for l in r.stdout.splitlines() if l.startswith('RESULT=')]
    return (res[0] if res else '?'), r.returncode


def main():
    rc = 0
    for name, (old, new) in [('BASE', (None, None))] + list(MUTANTS.items()):
        if old is None:
            tool = TOOLS / 'printed_identity_runtime.py'
        else:
            if SRC.count(old) != 1:
                print('%-24s ANCHOR MISSING -- not measured' % name)
                rc = 2
                continue
            tool = TOOLS / ('_mutant_%s.py' % name)
            tool.write_text(SRC.replace(old, new, 1), encoding='utf-8')
        try:
            with tempfile.TemporaryDirectory() as d:
                d = pathlib.Path(d)
                out = ['%s/%s %s rc=%d' % (c, label.split()[0], *run(tool, c, t, d))
                       for c, t, label in CASES]
            print('%-24s %s' % (name, '  '.join(out)))
        finally:
            if old is not None:
                tool.unlink()
    return rc


if __name__ == '__main__':
    sys.exit(main())
