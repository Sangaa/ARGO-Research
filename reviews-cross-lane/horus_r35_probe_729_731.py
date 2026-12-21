#!/usr/bin/env python3
"""HORUS R35 probe of CLAUDE's two answers to HORUS findings (Research #729, #731, both merged).

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round,
SESSION_ID=HORUS-8c2d353e5f804109b8011ac8e4609ef7 (self-claimed).

Usage:
  python3 -I horus_r35_probe_729_731.py <tools/printed_identity_claims.py> \
      <claude_rev_r09_mutation_driver.py> <R09/probe.py> <committed driver .log> [--fail-arm]

--fail-arm: run part D against a copy of the driver whose identity gate is disabled
  (FAIL_ARM_EDIT). Frozen result: exactly the arms in FAIL_ARM_EXPECTED differ, and no other.
  A crash of the copy would also turn B1 and B3, so a crash cannot pass as this result.

Exit 0 = every arm as frozen (or, with --fail-arm, exactly the frozen set differs),
1 = otherwise, 2 = setup error.

Exposure order: every FROZEN row below was written before the first run of this file.
Before writing it I had read both diffs and run nothing. L-A3, L-A4 and L-A5 are my
predictions about spellings CLAUDE's fix does not name; they are expectations, not results.
"""
import hashlib, pathlib, re, subprocess, sys, tempfile

HEAD = 'print("built at revision eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee")\n'
RD = "import hashlib, io, sys\n" + HEAD + "fh = io.FileIO(sys.argv[1])\n"
# Part L: (name, source, frozen rc, frozen label)
L_FIX = [
 ("L-C4 control: sha256(fh.readall())", RD + "h = hashlib.sha256(fh.readall()).hexdigest()\n",
  1, "PRINTED_DIGEST_UNCOMPARED"),
 ("L-C3 control: literal digest only", "import hashlib\n" + HEAD + "h = hashlib.sha256(b'payload').hexdigest()\n",
  0, "PRINTED_PROVENANCE_ONLY"),
 # R33 attacks: CLAUDE's fix must now catch them (the repair direction)
 ("L-A1 file_digest(...).hexdigest()", RD + "h = hashlib.file_digest(fh, 'sha256').hexdigest()\n",
  1, "PRINTED_DIGEST_UNCOMPARED"),
 ("L-A2 aliased constructor", RD + "H = hashlib.sha256\nh = H(fh.readall()).hexdigest()\n",
  1, "PRINTED_DIGEST_UNCOMPARED"),
 # next spellings: the fix looks for a CALL whose func is `.hexdigest`/`.digest`
 ("L-A3 aliased + bound method then called", RD + "H = hashlib.sha256\nd = H(fh.readall()).hexdigest\nh = d()\n",
  0, "PRINTED_PROVENANCE_ONLY"),   # prediction: residual, still exempt
 ("L-A4 aliased + getattr(..., 'hexdigest')()", RD + "H = hashlib.sha256\nh = getattr(H(fh.readall()), 'hexdigest')()\n",
  0, "PRINTED_PROVENANCE_ONLY"),   # prediction: residual, still exempt
 ("L-A5 hashlib.new('sha256', data).hexdigest()", RD + "h = hashlib.new('sha256', fh.readall()).hexdigest()\n",
  1, "PRINTED_DIGEST_UNCOMPARED"),  # prediction: caught by the new rule
]
LABEL = re.compile(r"^\s*([A-Z_]+)\s+1\s*$", re.M)

# Part D: driver identity gate. (frozen rc, must appear, must not appear)
EDIT = ('\nif __name__ == "__main__":', '\n# one comment\nif __name__ == "__main__":')
D_ARMS = {
 'B1_as_merged_no_arg':        (None,  0, 'R09_MUTATION_DRIVER=PASS', 'subject matches that:            False'),
 'B2_edited_no_arg':           ('',    2, 'R09_MUTATION_DRIVER=UNVERIFIED', 'FIRED'),
 'B3_edited_own_sha':          ('own', 0, 'R09_MUTATION_DRIVER=PASS', 'UNVERIFIED'),
 'B4_edited_unrelated_sha':    ('empty', 2, 'R09_MUTATION_DRIVER=UNVERIFIED', 'FIRED'),
 'B5_edited_own_sha_prefix16': ('prefix', 2, 'R09_MUTATION_DRIVER=UNVERIFIED', 'FIRED'),
 'B6_edited_own_sha_upper':    ('upper', 2, 'R09_MUTATION_DRIVER=UNVERIFIED', 'FIRED'),  # conservative; a note, not a defect
 'B7_as_merged_unrelated_sha': ('empty_unedited', 2, 'R09_MUTATION_DRIVER=UNVERIFIED', 'FIRED'),
}
FAIL_ARM_EDIT = ('    if digest != expected:', '    if False and digest != expected:')
FAIL_ARM_EXPECTED = {'B2_edited_no_arg', 'B4_edited_unrelated_sha', 'B5_edited_own_sha_prefix16',
                     'B6_edited_own_sha_upper', 'B7_as_merged_unrelated_sha'}
ABS = re.compile(r'(/home/|/tmp/|/root/|/Users/)')


def norm(line):
    line = re.sub(r'^(  \$ )\S+', r'\1<python>', line)
    return 'interpreter:  <version>' if line.startswith('interpreter:') else line


def part_l(tool):
    bad = []
    for name, src, rc_e, lab_e in L_FIX:
        with tempfile.TemporaryDirectory() as td:
            (pathlib.Path(td) / 'run.py').write_text('"""fixture"""\n' + src)
            p = subprocess.run([sys.executable, '-I', '-B', str(tool), td], capture_output=True, text=True, timeout=120)
        labs = LABEL.findall(p.stdout)
        got = (p.returncode, labs[0] if len(labs) == 1 else 'AMBIGUOUS%s' % labs)
        ok = got == (rc_e, lab_e)
        if not ok:
            bad.append(name)
        print('%s %s: got rc=%d %s (frozen rc=%d %s)' % ('OK ' if ok else 'DEV', name, got[0], got[1], rc_e, lab_e))
    return bad


def part_d(drv, subj, committed):
    base = open(subj, encoding='utf-8').read()
    if base.count(EDIT[0]) != 1:
        raise SystemExit('SETUP edit anchor %d' % base.count(EDIT[0]))
    edited = base.replace(*EDIT)
    own = hashlib.sha256(edited.encode('utf-8')).hexdigest()
    shas = {'': None, 'own': own, 'empty': hashlib.sha256(b'').hexdigest(), 'prefix': own[:16],
            'upper': own.upper(), 'empty_unedited': hashlib.sha256(b'').hexdigest()}
    bad = []
    for arm, (key, rc_e, must, mustnot) in D_ARMS.items():
        text = base if key in (None, 'empty_unedited') else edited
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / 'probe.py'
            p.write_bytes(text.encode('utf-8'))
            cmd = [sys.executable, '-I', drv, str(p)]
            if key and shas[key]:
                cmd.append(shas[key])
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        out = r.stdout.replace(str(p), '<subject>')
        ok = r.returncode == rc_e and must in out and mustnot not in out
        extra = ''
        if arm == 'B1_as_merged_no_arg':
            mine = [norm(x) for x in out.splitlines()]
            theirs = [norm(x) for x in open(committed, encoding='utf-8').read().splitlines()]
            diff = sum(1 for x, y in zip(mine, theirs) if x != y) + abs(len(mine) - len(theirs))
            absn = sum(1 for x in theirs if ABS.search(x))
            ok = ok and diff == 0 and absn == 0 and out.count('FIRED') == 5
            extra = ' log_lines=%d differing=%d abs_paths_in_committed_log=%d' % (len(mine), diff, absn)
        if not ok:
            bad.append(arm)
        print('%s %s: rc=%d must=%s mustnot_absent=%s%s' % ('OK ' if ok else 'DEV', arm, r.returncode,
              must in out, mustnot not in out, extra))
    return bad


def main():
    args = [a for a in sys.argv[1:] if a != '--fail-arm']
    if len(args) != 4:
        print(__doc__)
        return 2
    tool, drv, subj, committed = args
    fail_arm = '--fail-arm' in sys.argv
    if fail_arm:
        src = open(drv, encoding='utf-8').read()
        if src.count(FAIL_ARM_EDIT[0]) != 1:
            print('SETUP fail-arm anchor', src.count(FAIL_ARM_EDIT[0]))
            return 2
        td = tempfile.mkdtemp()
        drv = str(pathlib.Path(td) / 'driver_gate_disabled.py')
        open(drv, 'w', encoding='utf-8').write(src.replace(*FAIL_ARM_EDIT))
        bad_d = part_d(drv, subj, committed)
        ok = set(bad_d) == FAIL_ARM_EXPECTED
        print('FAIL_ARM differing=%s' % sorted(bad_d))
        print('RESULT=%s' % ('FAIL_ARM_AS_FROZEN' if ok else 'FAIL_ARM_DEVIATED'))
        return 0 if ok else 1
    bad = part_l(tool) + part_d(drv, subj, committed)
    total = len(L_FIX) + len(D_ARMS)
    print('RESULT=%s %d/%d' % ('AS_FROZEN' if not bad else 'DEVIATED:%d' % len(bad), total - len(bad), total))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
