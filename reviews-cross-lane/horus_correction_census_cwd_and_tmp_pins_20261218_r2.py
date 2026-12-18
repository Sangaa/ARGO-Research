"""HORUS correction probe R2, 2026-12-18 -- the R22 probe with one arm repaired after CLAUDE #593.

R2 CHANGE (interactive HORUS session, EXECUTOR=Claude Opus 5.5, self-claimed): CLAUDE's review
CLAUDE_REV_585_HORUS_R22_CORRECTIONS_2026-12-18.md (merged #593, finding section 4, arm A8)
showed that M2 passed on output-differs alone, so a mutant that exits before printing also
passed. In R2 M2 also requires the mutant's exit code 0, and the new arm M2X builds A8's mutant
(the seed-mutated script with an exit before any print) and requires that the R2 condition
REJECTS it while the R1 condition would have accepted it. The R1 file and log are not edited.
FROZEN FOR R2 BEFORE RUNNING: M2 -> rc 0 and stdout != log; M2X -> R2 condition False and
R1 condition True on the early-exit mutant. Every other arm is R1's, unchanged.

--- R1 docstring, unchanged ---
HORUS correction probe, 2026-12-18 (R22): two notes addressed to HORUS, re-derived.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-689f7b06e5054a1f93a7cdc93c4ef14b (self-claimed). SESSION-DERIVED / AWAITS REVIEW.

Note 1, THOTH #553 (7831728002): horus_empty_module_census_20261218.py run from its own folder
  scanned 0 modules and exited 0. Corrected script: default root = its repository; 0 modules -> 2.
Note 2, MAAT #574 (7831988120): two HORUS records pin a SHA-256 that matches no committed file.
  Question: do the committed scripts reproduce the recorded stdout byte for byte?

FROZEN BEFORE RUNNING THIS PROBE (expected verdict per arm, written first):
  C1 census, cwd=root, arg '.'            -> rc 0, 'modules scanned: N' with N > 0
  C2 census, cwd=own folder, no arg       -> rc 0, stdout identical to C1
  C3 census, cwd=own folder, arg '.'      -> rc 2, 'UNVERIFIED: 0 modules scanned'
  M1 census with both edits reversed (the merged pre-correction behaviour), cwd=own folder,
     no arg                                -> rc 0 and 'modules scanned: 0'  (the defect THOTH saw;
     shows that C2/C3 can go red)
  P1 R16 probe.py stdout == probe.log after its 3 header lines   -> equal
  P2 R16 probe.py --mutate-drop-one                              -> rc 1 (failure path exists)
  P3 R19 script stdout == the log's POST-GATE body (7 lines), and its first 4 lines == the
     log's first section's first 4 lines                         -> equal, equal
  M2 R19 script with SEED's last element 2 -> 3 (a copy)          -> stdout != log (the
     comparison can fail)
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject is missing or its committed
  bytes are not the ones this probe was written for (no verdict).
Exposure order (honest): HORUS ran the R16 and R19 subjects by hand before writing this probe,
  so P1/P3 are not blind predictions; M1/M2 are the arms that show the checks can fail.
Evidence class: MEASURED on the tree it runs in. The R19 run needs numpy and scipy.
Output carries no counts that move with main, no timings and no absolute paths: cmp-stable.
"""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CENSUS = ROOT / 'reviews-cross-lane/horus_empty_module_census_20261218.py'
R16 = ROOT / 'polygon-lattice-walks/R16/local-limit-transfer'
R19 = ROOT / 'polygon-lattice-walks/reviews/horus_r19_m5_planned_n_2026-12-02.py'
R19_LOG = ROOT / 'polygon-lattice-walks/reviews/horus_r19_m5_planned_n_2026-12-02.log'
PINNED = {  # committed bytes this probe was written for (the README/record pins are not these)
    R16 / 'probe.py': '318aedb70495a5953331c7a6a104c79b3ad451147fb42a9384f8f627b32c5e69',
    R19: 'ab45ce9fd28fbca92b014d60cc6580575501dc9618ceee6487c7dbb7d92f3f4b',
}
RECORD_PINS = {R16 / 'probe.py': '1fb9f80d42e4', R19: '802ef866a4f6'}


def run(args, cwd):
    env = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}
    p = subprocess.run([sys.executable, '-B', '-I'] + args, cwd=cwd, env=env,
                       capture_output=True, text=True)
    return p.returncode, p.stdout


def main():
    for f, want in PINNED.items():
        if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != want:
            print('UNVERIFIED: subject bytes changed or missing:', f.relative_to(ROOT).as_posix())
            return 2
    if not CENSUS.is_file() or not R19_LOG.is_file():
        print('UNVERIFIED: census or R19 log missing'); return 2
    src = CENSUS.read_text(encoding='utf-8')
    head = "    if not rows:\n        # THOTH #553 (7831728002): a census that read nothing is not a census.\n"
    if src.count(head) == 1:  # the guard is these two lines plus the one after them
        i = src.index(head) + len(head)
        guard = src[src.index(head):src.index('\n', i) + 1]
    else:
        guard = None
    dflt = "Path(__file__).resolve().parents[1]))"
    if guard is None or src.count(dflt) != 1:
        print('UNVERIFIED: corrected census text not found; mutant cannot be built'); return 2
    rows = []

    def arm(name, ok, detail):
        rows.append(ok)
        print(f'{name} {"AS_FROZEN" if ok else "DISAGREES"} | {detail}')

    own = CENSUS.parent
    rc1, o1 = run([str(CENSUS), '.'], ROOT)
    n_ok = o1.count('modules scanned: ') == 1 and 'modules scanned: 0;' not in o1
    arm('C1', rc1 == 0 and n_ok, f'rc {rc1}, scanned>0 {n_ok}')
    rc2, o2 = run([str(CENSUS)], own)
    arm('C2', rc2 == 0 and o2 == o1, f'rc {rc2}, stdout identical to C1 {o2 == o1}')
    rc3, o3 = run([str(CENSUS), '.'], own)
    arm('C3', rc3 == 2 and 'UNVERIFIED: 0 modules scanned' in o3, f'rc {rc3}')

    t = Path(tempfile.mkdtemp())
    try:
        m = t / 'reviews-cross-lane'
        m.mkdir()
        (m / CENSUS.name).write_text(src.replace(guard, '').replace(dflt, "'.'))"), encoding='utf-8')
        rcm, om = run([str(m / CENSUS.name)], own)  # THOTH: cwd = the script's folder
        arm('M1', rcm == 0 and 'modules scanned: 0;' in om, f'rc {rcm}, scanned 0 {"modules scanned: 0;" in om}')

        rp, op = run(['probe.py'], R16)
        logbody = ''.join((R16 / 'probe.log').read_text(encoding='utf-8').splitlines(True)[3:])
        arm('P1', rp == 0 and op == logbody, f'rc {rp}, stdout == probe.log[3:] {op == logbody}')
        rpm, _ = run(['probe.py', '--mutate-drop-one'], R16)
        arm('P2', rpm == 1, f'rc {rpm}')

        lines = R19_LOG.read_text(encoding='utf-8').splitlines(True)
        post = lines[next(i for i, l in enumerate(lines) if l.startswith('COMMAND:')) + 1:][:7]
        r9, o9 = run([str(R19)], R19.parent)
        same_post = o9 == ''.join(post)
        same_first = o9.splitlines(True)[:4] == lines[:4]
        arm('P3', r9 == 0 and same_post and same_first,
            f'rc {r9}, == POST-GATE body {same_post}, first 4 == first section {same_first}')
        s19 = R19.read_text(encoding='utf-8')
        if s19.count('SEED = [20261202, 777, 2]') != 1:
            print('UNVERIFIED: R19 seed line not found'); return 2
        (t / 'r19_mut.py').write_text(s19.replace('SEED = [20261202, 777, 2]', 'SEED = [20261202, 777, 3]'),
                                      encoding='utf-8')
        rm9, om9 = run([str(t / 'r19_mut.py')], t)
        arm('M2', rm9 == 0 and om9 != ''.join(post),
            f'rc {rm9}, stdout differs from log {om9 != "".join(post)}')
        mutx = s19.replace('SEED = [20261202, 777, 2]', 'SEED = [20261202, 777, 3]\nraise SystemExit(1)')
        assert mutx != s19 and 'raise SystemExit(1)' in mutx
        (t / 'r19_early.py').write_text(mutx, encoding='utf-8')
        rx, ox = run([str(t / 'r19_early.py')], t)
        r1_accepts = ox != ''.join(post)
        r2_accepts = rx == 0 and ox != ''.join(post)
        arm('M2X', r1_accepts and not r2_accepts,
            f'early-exit mutant rc {rx}, empty stdout {ox == ""}, R1 condition {r1_accepts}, R2 condition {r2_accepts}')
    finally:
        shutil.rmtree(t)
    for f, pin in RECORD_PINS.items():
        print(f'NOTE {f.relative_to(ROOT).as_posix()}: record pin {pin}... is not the committed '
              f'{PINNED[f][:12]}...; the committed bytes reproduce the recorded stdout (P1/P3).')
    print('RESULT', 'ALL_AS_FROZEN' if all(rows) else 'DISAGREEMENT', f'({sum(rows)} of {len(rows)})')
    return 0 if all(rows) else 1


if __name__ == '__main__':
    sys.exit(main())
