#!/usr/bin/env python3
"""Do the decode-control arms fire when the control is disabled, and only then?

Run from the repository root:
    python3 -I reviews-cross-lane/claude_789_decode_control_mutants.py
Exit 0 only when every one of the 20 runs matched its EXPECTED outcome; 1 on any
mismatch; 2 when an anchor is missing, so nothing was measured.

The first version of this file PRINTED the outcomes and returned 0 whatever they
were, and the Codex reviewer measured the cost on #802: with a runtime exception
injected before the runner's entry point and every anchor intact, all 16 runs
printed `?` and the probe still exited 0 -- an unfailable check, which is the
defect this house has a tool for. Reproduced before it was accepted. So each run
is now compared with what it must be, and a missing result is a mismatch, not a
blank. A mutant that will not import is a FAIL of its arm, not a pass of it
(HORUS, #640), so each mutation disables a BODY and keeps its name.

The mutants are written BESIDE the real tool in tools/, never into a temporary
directory: a probe that runs its subject from a temp dir can score a red that the
layout caused rather than the mutation (CLAUDE, measured 2026-12-18 and again
2026-12-21).
"""
import pathlib
import subprocess
import sys
import tempfile

TOOLS = pathlib.Path('tools').resolve()
SRC = (TOOLS / 'printed_identity_runtime.py').read_text(encoding='utf-8')
HAND = 'head 0123456789abcdef0123456789abcdef01234567'

MUTANTS = {
    # The decode control itself: every byte string is called decodable, so no
    # candidate is ever rejected and bit 0 at byte 0 is used unconditionally --
    # the behaviour MAAT measured on #789.
    'M1_decodes_always_true': (
        "    try:\n        data.decode('utf-8')\n    except UnicodeDecodeError:\n"
        "        return False\n    return True\n",
        "    return True\n"),
    # The bit search: only bit 0 is tried, so a boundary lead sends the change to
    # the next byte -- the shape the Codex reviewer found on #802.
    'M2_only_bit_zero': (
        "        for mask in (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40):\n",
        "        for mask in (0x01,):\n"),
    # The no-accusation rule on a moved change. The rule only bites once the
    # change has actually moved, so disabling it ALONE changes no outcome here --
    # measured, and an inert mutation reported as a gap is a false finding. So
    # this mutant disables the rule AND reduces the bit search, which together
    # are the exact state #802 shipped: the one-byte prefix reader is accused.
    'M3_only_bit_zero_and_accuse': (
        "        for mask in (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40):\n",
        "        for mask in (0x01,):\n",
        "    if label == IDENTITY_UNCHECKED and moved_from is not None:\n",
        "    if label == IDENTITY_UNCHECKED and moved_from is not None and False:\n"),
    # Neutral control: one comment line. Every arm must stay as it is in BASE.
    'M0_comment_only': (
        "    decoded = _decodes(bytes(data))\n",
        "    # neutral\n    decoded = _decodes(bytes(data))\n"),
}

JE = '\uc81c\ubaa9 report\n'      # ec a0 9c: EC -> ED before A0 is a surrogate
JM = '\u1100 jamo report\n'       # e1 84 80: E1 -> E0 before 84 is overlong
JA = '\uc790\ub8cc report\n'      # ec 9e 90: control, bit 0 at byte 0 is valid
MAX = '\U0010ffff max report\n'   # f4 8f bf bf: NO bit of byte 0 stays valid
CERTS = {
    't1': "import sys\nopen(sys.argv[1], encoding='utf-8').read()\nprint(%r)\n" % HAND,
    't2': ("import sys\ntry:\n    open(sys.argv[1], encoding='utf-8').read()\n"
           "except Exception:\n    sys.exit(2)\nprint(%r)\n" % HAND),
    'one': ('import hashlib, sys\n'
            "with open(sys.argv[1], 'rb') as fh:\n"
            '    _h = hashlib.sha1(fh.read(1)).hexdigest()\n'
            "print('MEASURED at head %s' % _h)\n"),
}
CASES = [('t1', 'je', JE), ('t2', 'je', JE), ('t1', 'jm', JM),
         ('t1', 'ja', JA), ('one', 'je', JE)]

D, C, U = ('DEFECT', 1), ('CHECKED', 0), ('UNVERIFIED', 2)
EXPECTED = {
    # the repaired tool: the three text fixtures are DEFECT, the control is
    # DEFECT, and the one-byte prefix reader is not accused
    'BASE':                   {'t1/je': D, 't2/je': D, 't1/jm': D, 't1/ja': D, 'one/je': C},
    'M0_comment_only':        {'t1/je': D, 't2/je': D, 't1/jm': D, 't1/ja': D, 'one/je': C},
    # MAAT's false pass returns: a hand-written head is called CHECKED
    'M1_decodes_always_true': {'t1/je': C, 't2/je': C, 't1/jm': C, 't1/ja': D, 'one/je': C},
    # only bit 0: the change moves off byte 0, so nothing is scored on the text
    # fixtures, and the prefix reader is NOT accused because the rule holds. This
    # row was predicted as CHECKED for one/je and measured as UNVERIFIED; the
    # prediction was wrong and the table carries the measurement, which is the
    # whole reason this file now compares instead of printing.
    'M2_only_bit_zero':       {'t1/je': U, 't2/je': U, 't1/jm': U, 't1/ja': D, 'one/je': U},
    # bit search reduced AND the rule removed: exactly what #802 shipped, where
    # the one-byte prefix reader was accused over correct code
    'M3_only_bit_zero_and_accuse':
                              {'t1/je': D, 't2/je': D, 't1/jm': D, 't1/ja': D, 'one/je': D},
}


def run(tool, cert_name, text, d):
    cert = d / (cert_name + '.py')
    cert.write_text(CERTS[cert_name], encoding='utf-8')
    subj = d / 's.txt'
    subj.write_text(text, encoding='utf-8')
    r = subprocess.run([sys.executable, '-I', str(tool), str(cert),
                        '--subject', str(subj), '--', str(subj)],
                       capture_output=True, text=True, timeout=300)
    res = [l for l in r.stdout.splitlines() if l.startswith('RESULT=')]
    if not res:
        return None, r.returncode
    return res[0].split()[0].split('=', 1)[1], r.returncode


def main():
    bad = []
    for name in ['BASE'] + list(MUTANTS):
        pairs = () if name == 'BASE' else MUTANTS[name]
        if not pairs:
            tool = TOOLS / 'printed_identity_runtime.py'
        else:
            text = SRC
            for old, new in zip(pairs[::2], pairs[1::2]):
                if text.count(old) != 1:
                    print('%-28s ANCHOR MISSING -- nothing measured' % name)
                    return 2
                text = text.replace(old, new, 1)
            tool = TOOLS / ('_mutant_%s.py' % name)
            tool.write_text(text, encoding='utf-8')
        try:
            with tempfile.TemporaryDirectory() as d:
                d = pathlib.Path(d)
                cells = []
                for cert_name, key, text in CASES:
                    got = run(tool, cert_name, text, d)
                    want = EXPECTED[name]['%s/%s' % (cert_name, key)]
                    ok = got == want
                    if not ok:
                        bad.append('%s %s/%s: wanted %s got %s'
                                   % (name, cert_name, key, want,
                                      (got[0] or 'NO RESULT', got[1])))
                    cells.append('%s/%s %s%s rc=%d'
                                 % (cert_name, key, '' if ok else 'WRONG ',
                                    got[0] or 'NO_RESULT', got[1]))
            print('%-28s %s' % (name, '  '.join(cells)))
        finally:
            if pairs:
                tool.unlink()
    print()
    if bad:
        for line in bad:
            print('FAIL  %s' % line)
        print('RESULT=PROBE_FAILED over %d run(s)' % (len(CASES) * 5))
        return 1
    print('RESULT=PROBE_PASS: %d run(s), every outcome as EXPECTED.' % (len(CASES) * 5))
    print('SCOPE: one CPython run per cell, this runtime only. PASS means each '
          'mutation moved exactly the outcomes named above -- not that the tool '
          'is correct on a certificate nobody constructed here.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
