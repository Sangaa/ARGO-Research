#!/usr/bin/env python3
"""Measure, by execution, every tracked test_*.py twice: once as a direct script run
and once through the unittest loader, and compare the number of tests each COLLECTED.

Operational definition of the defect: collected(direct) < collected(loader).
A direct run that collects 0 (no __name__ guard at all) is reported separately:
that is 'no direct entrypoint', a different condition from 'collects fewer'.

This measures the defect by EXECUTION, where #505's population figure measures a
syntactic shape that stands for it. Usage, from any checkout of this repository:

    python3 -I reviews-cross-lane/claude_rev_505_direct_vs_loader_census.py .

Each file is run from its own directory, once as `python3 -B <file>` and once as
`python3 -B -m unittest <module>`, and the two `Ran N tests` counts compared.
"""
import re, subprocess, sys, os

RAN = re.compile(rb'^Ran (\d+) tests? in', re.M)

def collected(cmd, cwd):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        return None, 'TIMEOUT', None
    out = p.stdout + p.stderr
    m = RAN.search(out)
    n = int(m.group(1)) if m else 0
    status = 'OK' if b'\nOK' in out or out.rstrip().endswith(b'OK') else ('FAIL' if m else 'NO_RUN')
    return n, status, p.returncode

root = sys.argv[1]
head = subprocess.run(['git','rev-parse','HEAD'], cwd=root,
                      capture_output=True, text=True).stdout.strip()
print(f"TREE={head or 'UNKNOWN'}")
files = subprocess.run(['git','ls-files'], cwd=root, capture_output=True, text=True).stdout.split()
tests = [f for f in files if re.search(r'(^|/)test_[^/]*\.py$', f)]
rows = []
for rel in sorted(tests):
    d = os.path.join(root, os.path.dirname(rel))
    base = os.path.basename(rel)
    mod = base[:-3]
    dn, ds, drc = collected([sys.executable, '-B', base], d)
    ln, ls, lrc = collected([sys.executable, '-B', '-m', 'unittest', mod], d)
    rows.append(dict(file=rel, direct=dn, direct_status=ds, direct_rc=drc,
                     loader=ln, loader_status=ls, loader_rc=lrc))
short = [r for r in rows if r['direct'] is not None and r['loader'] is not None
         and r['direct'] < r['loader'] and r['direct'] > 0]
none_ = [r for r in rows if r['direct'] == 0 and (r['loader'] or 0) > 0]
err   = [r for r in rows if r['direct'] is None or r['loader'] is None]
print(f"FILES={len(rows)}")
print(f"SHORT_DIRECT_RUN={len(short)}  (0 < collected(direct) < collected(loader))")
for r in short: print(f"  SHORT {r['file']}: direct {r['direct']} < loader {r['loader']}")
print(f"NO_DIRECT_ENTRYPOINT={len(none_)}  (collected(direct)==0, loader>0)")
for r in none_: print(f"  NONE  {r['file']}: loader {r['loader']}")
print(f"ERRORS={len(err)}")
for r in err: print(f"  ERR   {r['file']}: {r}")
tot_l = sum(r['loader'] or 0 for r in rows)
print(f"TOTAL_COLLECTED_LOADER={tot_l}")

# A census that always exits 0 reports nothing to its caller, which is the defect
# tools/check_probes_can_fail.py exists to find. The exit codes carry the verdict:
#   2 UNVERIFIED -- nothing was scanned, or a file could not be measured at all.
#                   An empty population is never PASS: see the standing rule.
#   1 SHORT      -- at least one file collects fewer tests directly than under
#                   the loader, or has no direct entry point while the loader
#                   collects tests.
#   0 CLEAN      -- every file measured, and every direct run collects what the
#                   loader collects.
if not rows or err:
    print("RESULT=UNVERIFIED (%d file(s) scanned, %d unmeasurable)" % (len(rows), len(err)))
    raise SystemExit(2)
if short or none_:
    print("RESULT=SHORT (%d short, %d without a direct entry point)"
          % (len(short), len(none_)))
    raise SystemExit(1)
print("RESULT=CLEAN over the %d file(s) scanned. This bounds direct-run collection "
      "against loader collection, and nothing else -- not whether a test is run by "
      "CI, and not whether the tests are adequate." % len(rows))
raise SystemExit(0)
