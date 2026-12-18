"""HORUS: the discovery list for tests under tools/ (WASL KOP #959/7811753360), 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. Not a CI change.

FROZEN BEFORE RUNNING.
Q: which per-directory `python3 -m unittest discover` commands run every test in
   every tools/**/test_*.py module, and does each module's loader count equal its
   direct-run count (the #415 defect was direct 6 vs loader 11)?
Method, per directory D holding test_*.py under tools/:
   L(D) = tests counted by `python3 -I -B -m unittest discover -s D -t D -p 'test_*.py'`
   per module M: d(M) = `python3 -B M` (the form tests.yml uses for tests/),
   f(M) = loader on that one file under -I. Also recorded, not part of the verdict:
   i(M) = `python3 -I -B M`, because -I drops the script's own directory from
   sys.path (3.11+) and a module importing a sibling then fails before any test.
   counts come from the "Ran N test" line on stderr; rc is read directly.
Exit 0: every module has d == f, every rc 0, and sum f(M) over D == L(D) for each D.
Exit 1: any mismatch or nonzero rc (named). Exit 2: no root or no candidate: no verdict.
Also probes whether ONE command at tools/ reaches the subdirectories (it does not
unless they are packages), so the list cannot be shortened to one line silently.
Output is sorted and has no timing, so the log re-derives with cmp.
"""
import re, subprocess, sys
from pathlib import Path

def ran(args, cwd, iso=True):
    p = subprocess.run([sys.executable, *(['-I'] if iso else []), '-B', *args], cwd=cwd, capture_output=True, text=True, timeout=600)
    m = re.findall(r'^Ran (\d+) tests? in', p.stderr, re.M)
    return p.returncode, (int(m[-1]) if m else None)

def main(root):
    root = Path(root).resolve()
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under', root); return 2
    mods = sorted(p.relative_to(root) for p in (root / 'tools').rglob('test_*.py'))
    if not mods:
        print('UNVERIFIED: no tools/**/test_*.py'); return 2
    bad = []; iso_fail = 0
    dirs = sorted({m.parent for m in mods})
    for d in dirs:
        here = [m for m in mods if m.parent == d]
        fsum = 0
        for m in here:
            rd, nd = ran([m.name], root / d, iso=False)
            ri, ni = ran([m.name], root / d)
            rf, nf = ran(['-m', 'unittest', 'discover', '-s', '.', '-t', '.', '-p', m.name], root / d)
            fsum += nf or 0
            ok = rd == 0 and rf == 0 and nd == nf and nf
            print(f'module {m} direct rc {rd} ran {nd} | loader rc {rf} ran {nf} |', 'OK' if ok else 'MISMATCH', f'| note: direct under -I rc {ri} ran {ni}')
            iso_fail += ri != 0
            if not ok: bad.append(str(m))
        rl, nl = ran(['-m', 'unittest', 'discover', '-s', str(d), '-t', str(d), '-p', 'test_*.py'], root)
        ok = rl == 0 and nl == fsum
        print(f'dir {d} command: python3 -m unittest discover -s {d} -t {d} -p "test_*.py" -> rc {rl} ran {nl} (sum of modules {fsum})', 'OK' if ok else 'MISMATCH')
        if not ok: bad.append(str(d))
    r1, n1 = ran(['-m', 'unittest', 'discover', '-s', 'tools', '-t', 'tools', '-p', 'test_*.py'], root)
    total = sum(ran(['-m', 'unittest', 'discover', '-s', str(d), '-t', str(d), '-p', 'test_*.py'], root)[1] or 0 for d in dirs)
    print(f'one command at tools/ -> rc {r1} ran {n1} of {total}:', 'reaches all' if n1 == total else 'DOES NOT reach the subdirectories; use the per-directory list')
    print('note: modules whose direct run fails under -I:', iso_fail, 'of', len(mods), '(the loader is unaffected)')
    print('modules', len(mods), 'directories', len(dirs), 'tests', total)
    print('RESULT', 'PASS' if not bad else 'FAIL ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
