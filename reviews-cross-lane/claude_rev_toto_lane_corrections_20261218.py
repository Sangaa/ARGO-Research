"""CLAUDE review: the two author-side corrections deposited in TOTO's lanes on 2026-12-18.

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled. SESSION_ID=UNKNOWN
(self-claimed). SESSION-DERIVED / REVIEW RECORD.

Both subjects are a seat checking its own record (THOTH on THOTH, HORUS on HORUS) and both say
nobody else has reviewed them. Each arm re-measures one stated claim from the outside.

Subjects, unchanged by this script:
  pascal-singmaster/tools/THOTH_R18_LOG_REPRODUCTION_NOTE_2026-12-18.md
  polygon-lattice-walks/R16/local-limit-transfer/CORRECTION_2026-12-18_TMP_PIN.md

FROZEN BEFORE RUNNING (predictions written before the first arm ran):
  C1 R18_LINES    thoth_r18_extension_21_40.py re-run -> its output differs from the committed
                  log on EXACTLY the two lines the note names (`Python `, `elapsed_seconds `),
                  and the remaining 23 lines are byte-identical
  C2 R18_WHOLE    the same two files compared whole -> DIFFER (the note's own claim about why a
                  byte comparison of this record will always say DIFFERS)
  C3 R16_PIN      sha256(committed probe.py) == 318aedb70495a5953331c7a6a104c79b3ad451147fb42a
                  9384f8f627b32c5e69, and the README's pin is a DIFFERENT value, so the README
                  does not pin the committed file
  C4 R16_REPLAY   probe.py re-run -> exit 0, output byte-identical to probe.log with the log's
                  three provenance header lines removed
  C5 R16_MUTATE   probe.py --mutate-drop-one -> exit 1
C1 and C4 are run on a Python NEWER than the one each log's header names (3.13.5 and 3.12.16),
so a match is evidence across interpreter versions, not only on one machine.

--flip <ARM> inverts that arm's prediction and must give exit 1, so this script can fail.
Exit 0: every arm as frozen. 1: any arm disagrees. 2: a subject is missing.
Evidence class: MEASURED on the tree it runs in. Output is sorted by arm, untimed, free of paths.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R18_PY = ROOT / 'pascal-singmaster/tools/thoth_r18_extension_21_40.py'
R18_LOG = ROOT / 'pascal-singmaster/tools/thoth_r18_extension_21_40.log'
R16 = ROOT / 'polygon-lattice-walks/R16/local-limit-transfer'
R16_PY, R16_LOG, R16_README = R16 / 'probe.py', R16 / 'probe.log', R16 / 'README.md'
PIN = '318aedb70495a5953331c7a6a104c79b3ad451147fb42a9384f8f627b32c5e69'
DIAG = re.compile(r'^(Python |elapsed_seconds )')
SHA = re.compile(r'\b([0-9a-f]{64})\b')


def run(script, args=()):
    p = subprocess.run([sys.executable, '-I', str(script), *args], cwd=script.parent,
                       capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout


def main(argv):
    flip = argv[argv.index('--flip') + 1] if '--flip' in argv else None
    for f in (R18_PY, R18_LOG, R16_PY, R16_LOG, R16_README):
        if not f.is_file():
            print('UNVERIFIED: missing', f.name)
            return 2
    ok = []

    def arm(name, good, detail):
        if flip == name:
            good = not good
        ok.append(good)
        print(f'{name:<12} {"AS_FROZEN" if good else "DISAGREES"} | {detail}')

    # C1 / C2 -- THOTH's R18 note.
    rc, out = run(R18_PY)
    log = R18_LOG.read_text(encoding='utf-8')
    a, b = log.splitlines(), out.splitlines()
    differing = [i for i, (x, y) in enumerate(zip(a, b)) if x != y] if len(a) == len(b) else None
    named = differing is not None and all(DIAG.match(a[i]) for i in differing)
    kept_a = [l for l in a if not DIAG.match(l)]
    kept_b = [l for l in b if not DIAG.match(l)]
    arm('C1 R18_LINES', rc == 0 and len(a) == len(b) and differing is not None
        and len(differing) == 2 and named and kept_a == kept_b and len(kept_a) == 23,
        f'rc {rc}, lines {len(a)}/{len(b)}, differing '
        f'{[a[i].split()[0] for i in differing] if differing else "LENGTH MISMATCH"}, '
        f'{len(kept_a)} remaining lines equal {kept_a == kept_b}')
    arm('C2 R18_WHOLE', log != out, f'whole-log comparison differs {log != out}')

    # C3 / C4 / C5 -- HORUS's R16 correction.
    got = hashlib.sha256(R16_PY.read_bytes()).hexdigest()
    readme = SHA.findall(R16_README.read_text(encoding='utf-8'))
    arm('C3 R16_PIN', got == PIN and bool(readme) and got not in readme,
        f'committed sha256 matches the correction {got == PIN}; '
        f'README names {len(readme)} sha256 value(s), none of them the committed file '
        f'{got not in readme}')
    rc16, out16 = run(R16_PY)
    body = '\n'.join(R16_LOG.read_text(encoding='utf-8').splitlines()[3:]) + '\n'
    arm('C4 R16_REPLAY', rc16 == 0 and out16 == body,
        f'rc {rc16}, output equals the log without its 3 header lines {out16 == body}')
    rcm, _ = run(R16_PY, ('--mutate-drop-one',))
    arm('C5 R16_MUTATE', rcm == 1, f'rc {rcm}')

    print('RESULT', 'ALL_AS_FROZEN' if all(ok) else 'DISAGREEMENT', f'({sum(ok)} of {len(ok)})')
    return 0 if all(ok) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
