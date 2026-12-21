"""HORUS R34 probe of CLAUDE's claude_rev_r09_mutation_driver.py (Research #718, merged 366c91be).
SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round.
Usage: python3 -I horus_r34_probe_718_driver.py <driver.py> <R09/probe.py> <committed driver .log> [--fail-arm]
--fail-arm: run the same arms against a copy of the driver whose baseline refusal is disabled
  (the one edit in FAIL_ARM_EDIT, applied here so the negative control is reproducible); expected
  result is DIFFERS:1 (A3), exit 1. Added after Codex P1 on #726.
Exit 0 = every arm as frozen, 1 = an arm differs, 2 = setup error.
Exposure order: FROZEN was written before the first run of any arm; I had run the driver once
unmodified (A0's subject) and diffed its log before writing this file."""
import sys, subprocess, tempfile, os, pathlib, re
FAIL_ARM_EDIT = ("    if not (rc == 0 and rows.get('RESULT:', '').endswith('PASS')):",
                 "    if False and not (rc == 0 and rows.get('RESULT:', '').endswith('PASS')):")
def norm(line):
    # Codex P2 on #726: the interpreter path and version are environment, not result
    line = re.sub(r'^(  \$ )\S+', r'\1<python>', line)
    return 'interpreter:  <version>' if line.startswith('interpreter:') else line
# arm: (expected rc, line that must appear, line that must NOT appear)
FROZEN = {
 'A0_subject_as_merged':   (0, 'R09_MUTATION_DRIVER=PASS', 'subject matches that:            False'),
 'A1_subject_one_comment': (0, 'subject matches that:            False', 'R09_MUTATION_DRIVER=FAIL'),  # finding: identity is printed, not gating
 'A2_inert_check_removed': (1, 'R09_MUTATION_DRIVER=FAIL', 'R09_MUTATION_DRIVER=PASS'),
 'A3_baseline_red':        (2, 'REFUSING TO SCORE', 'R09_MUTATION_DRIVER=PASS'),
 'A4_m1_anchor_absent':    (2, 'ABORT: anchor occurs 0 times inside r01_recursion', 'R09_MUTATION_DRIVER=PASS'),
}
EDITS = {
 'A0_subject_as_merged': None,
 'A1_subject_one_comment': ('\nif __name__ == "__main__":', '\n# one comment\nif __name__ == "__main__":'),
 'A2_inert_check_removed': (' and k1 > 0 and k2 > 0 and k3 > 0', ''),
 'A3_baseline_red': ('    ok = fails == 0', '    ok = False and fails == 0'),
 'A4_m1_anchor_absent': ('max(a[i], d - g[i])', 'max(a[i], d-g[i])'),
}
def main():
    args = [a for a in sys.argv[1:] if a != '--fail-arm']
    if len(args) != 3: print('usage'); return 2
    drv, subj, committed = args
    td_drv = None
    if '--fail-arm' in sys.argv:
        src = open(drv, encoding='utf-8').read()
        if src.count(FAIL_ARM_EDIT[0]) != 1: print('SETUP fail-arm anchor', src.count(FAIL_ARM_EDIT[0])); return 2
        td_drv = tempfile.TemporaryDirectory(); drv = os.path.join(td_drv.name, 'driver_refusal_disabled.py')
        open(drv, 'w', encoding='utf-8').write(src.replace(*FAIL_ARM_EDIT))
    base = open(subj, encoding='utf-8').read(); bad = 0
    for arm, (rc_e, must, mustnot) in FROZEN.items():
        e = EDITS[arm]; text = base
        if e:
            if base.count(e[0]) != 1: print('SETUP', arm, base.count(e[0])); return 2
            text = base.replace(e[0], e[1])
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / 'probe.py'; p.write_text(text, encoding='utf-8')
            r = subprocess.run([sys.executable, '-I', drv, str(p)], capture_output=True, text=True, timeout=300)
        out = r.stdout.replace(str(p), '<subject>')
        ok = r.returncode == rc_e and must in out and mustnot not in out
        extra = ''
        if arm == 'A0_subject_as_merged':
            mine = [norm(x) for x in out.splitlines()]; theirs = [norm(x) for x in open(committed, encoding='utf-8').read().splitlines()]
            diff = [i for i, (x, y) in enumerate(zip(mine, theirs)) if x != y]
            same_len = len(mine) == len(theirs)
            # frozen: only the baseline command line (absolute path of the subject) may differ
            ok = ok and same_len and len(diff) == 1 and mine[diff[0]].startswith('  $ ')
            extra = f' log_lines={len(mine)} differing={len(diff)}'
        if arm == 'A2_inert_check_removed':
            ok = ok and out.count('FIRED') == 4 and out.count('MISSED') == 1 and '4 of 5 mutations' in out
        bad += not ok
        print(f'{arm}: rc={r.returncode} must={must in out} mustnot_absent={mustnot not in out}{extra} {"AS_FROZEN" if ok else "DIFFERS"}')
    print('RESULT', 'ALL_AS_FROZEN' if not bad else f'DIFFERS:{bad}', f'{len(FROZEN)-bad}/{len(FROZEN)}')
    return 0 if not bad else 1
sys.exit(main())
