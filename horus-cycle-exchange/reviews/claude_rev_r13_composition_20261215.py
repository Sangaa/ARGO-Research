"""CLAUDE review certificate - HORUS R13 composition-oracle delta (#368 @ f7e5da3b).

Reviews ONLY the delta f7e5da3b adds over 054037ec, as the round's author asked:
the frozen EXPECTED_HITS table and the one assertion that compares against it.
R12 and the earlier R13 arms are not repeated; see CLAUDE_REV_R13_REQUEST_BOUNDARY_2026-12-15.md.

Runs from the repository alone, no network and no external delivery zip:
the pinned package is rebuilt from tracked tools/portable/library-runtime-r01.json,
and the pre-repair source is reconstructed from the fixed one by removing the delta,
then proved by blob against the identity HORUS declares (2c6197fd).

    python3 -I -B horus-cycle-exchange/reviews/claude_rev_r13_composition_20261215.py

Exit non-zero on any [FAIL].
"""
import difflib, hashlib, json, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

FAILS = []
def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))
    if not ok: FAILS.append(name)

def blob(raw): return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

ROOT = Path(__file__).resolve().parents[2]
LANE = ROOT / 'horus-cycle-exchange'
SUBJECTS = {
    'runtime capsule': ROOT / 'tools' / 'portable' / 'library-runtime-r01.json',
    'fixed source':    LANE / 'horus_request_boundary_r13.py',
    'archived output': LANE / 'horus_request_boundary_r13.jsonl',
    'control log':     LANE / 'horus_request_boundary_r13_composition_controls.jsonl',
}
# A verdict needs something to have been read. #368 was open when this was written,
# so on a tree without the subject this refuses with exit 2 - it never prints PASS.
_absent = [n for n, q in SUBJECTS.items() if not q.is_file()]
if _absent:
    print('UNVERIFIED: subject absent from this tree: ' + ', '.join(sorted(_absent)))
    print('Nothing was scanned, so no verdict is available. Run against #368 at f7e5da3b or later.')
    sys.exit(2)

runtime = (ROOT / 'tools' / 'portable' / 'library-runtime-r01.json').read_bytes()
fixed_src = (LANE / 'horus_request_boundary_r13.py').read_text()
archive = (LANE / 'horus_request_boundary_r13.jsonl').read_bytes()
recorded = [json.loads(l) for l in
            (LANE / 'horus_request_boundary_r13_composition_controls.jsonl').read_text().splitlines() if l.strip()]

# ------------------------------------------------------------- 1. declared identity
check("D1 runtime capsule blob == declared 15362a18",
      blob(runtime) == '15362a18da2c425d3e92cda83ca51d16c5aea8d9', blob(runtime))
check("D2 fixed source blob == declared d76131a8",
      blob(fixed_src.encode()) == 'd76131a85c6c64ce41ef5b409996d88386e6d335', blob(fixed_src.encode()))
check("D3 fixed source sha256 == declared b6cc31de...",
      hashlib.sha256(fixed_src.encode()).hexdigest() ==
      'b6cc31de8d510ad8c1aab9ba419dc9e167dedf29c726f9322d934a2251a3836a')
check("D4 archive blob == declared 373e0b1d", blob(archive) == '373e0b1de1f263c2feb31c0a9cb67cd2e325cc44')
check("D5 composition-control log sha256 == declared 77e6852a...",
      hashlib.sha256((LANE / 'horus_request_boundary_r13_composition_controls.jsonl').read_bytes()).hexdigest() ==
      '77e6852added57bb2686a30c1cea5ff8c3e5b3112cdeb48ce6da7f586400d5ab')

# --------------------------- 2. the delta, reconstructed and proved against the original
ORACLE_BLOCK = fixed_src[fixed_src.index('# Frozen expected composition'):fixed_src.index('# Caller-provided mode')]
ASSERTION = "            require(hits == EXPECTED_HITS[name], 'candidate composition mismatch: '+name)\n"
check("D6 the delta's two parts each occur exactly once",
      fixed_src.count(ORACLE_BLOCK) == 1 and fixed_src.count(ASSERTION) == 1)
orig_src = fixed_src.replace(ORACLE_BLOCK, '').replace(ASSERTION, '')
check("D7 removing exactly those two parts reproduces the pre-repair blob 2c6197fd",
      blob(orig_src.encode()) == '2c6197fda0a77412f71e3f16089b4b224a0e2365', blob(orig_src.encode()))
d = [l for l in difflib.unified_diff(orig_src.splitlines(), fixed_src.splitlines(), lineterm='', n=0)]
added = [l[1:] for l in d if l.startswith('+') and not l.startswith('+++')]
removed = [l[1:] for l in d if l.startswith('-') and not l.startswith('---')]
check("D8 the delta removes nothing", removed == [], f"{len(removed)} removed")
check("D9 the delta adds 13 lines, of which exactly one is an assertion",
      len(added) == 13 and sum('require(' in a for a in added) == 1, f"{len(added)} added")
check("D10 route() is byte-identical across the delta",
      orig_src.split('def route(')[1].split('\ndef main(')[0] ==
      fixed_src.split('def route(')[1].split('\ndef main(')[0])
check("D11 the CASES table - every route() input - is byte-identical across the delta",
      orig_src.split('CASES = [')[1].split(']\n')[0] == fixed_src.split('CASES = [')[1].split(']\n')[0])

# -------------------------------- 3. the frozen oracle against the archived output
ns = {n: re.search(rf"^{n} = '([^']+)'", fixed_src, re.M).group(1)
      for n in ('INDEX', 'PROTECTION', 'CLOSURE', 'REPORTED')}
EH = eval('{' + fixed_src.split('EXPECTED_HITS = {', 1)[1].split('}', 1)[0] + '}', {}, dict(ns))
parsed = [json.loads(l) for l in archive.decode().splitlines() if l.strip()]
rows = [r for r in parsed if 'case' in r]        # 'cases' in the summary row is not a case row
check("D12 oracle covers exactly the archived case set",
      set(EH) == {r['case'] for r in rows} and len(EH) == 11, f"{len(EH)} keys / {len(rows)} rows")
mism = [(r['case'], EH[r['case']], r['hits']) for r in rows if EH[r['case']] != r['hits']]
check("D13 every frozen list equals the archived hits for its case (fidelity to the archive)",
      mism == [], f"{len(mism)} mismatches")
nonempty = sorted(k for k, v in EH.items() if v)
check("D14 the oracle is load-bearing on 5 of 11 rows; the other 6 were already forced empty",
      len(nonempty) == 5, ",".join(nonempty))
check("D15 those 5 rows carry only 2 distinct compositions",
      len({tuple(v) for v in EH.values() if v}) == 2)

# ------------------------------------------------------------------ 4. execution arms
ANCHOR = "[k for k in lookup(query) if k not in excluded][:3]"      # HORUS's declared anchor
MUT = {
 'clean':                None,
 'limit_before_filter':  "[k for k in lookup(query)[:3] if k not in excluded]",
 'no_limit':             "[k for k in lookup(query) if k not in excluded]",
 'reverse_order':        "[k for k in lookup(query) if k not in excluded][:3][::-1]",
 'limit_two':            "[k for k in lookup(query) if k not in excluded][:2]",
 'sorted_order':         "sorted([k for k in lookup(query) if k not in excluded][:3])",
 'reverse_before_limit': "[k for k in lookup(query) if k not in excluded][::-1][:3]",
}
check("A0 the declared mutation anchor is unique in both versions",
      orig_src.count(ANCHOR) == 1 and fixed_src.count(ANCHOR) == 1)

work = Path(tempfile.mkdtemp())
pkg = work / 'pkg.zip'
with zipfile.ZipFile(pkg, 'w') as z: z.writestr('portable/library-runtime-r01.json', runtime)

def run(version_src, mutant, transform=None):
    """Each arm runs in a disposable copy. Nothing in the repository is edited."""
    dd = Path(tempfile.mkdtemp(dir=work))
    src = version_src
    if mutant is not None:
        assert src.count(ANCHOR) == 1
        src = src.replace(ANCHOR, mutant)
    if transform is not None:
        src = transform(src)
    f = dd / 'subject.py'; f.write_text(src)
    p = subprocess.run([sys.executable, '-I', '-B', str(f), str(pkg)],
                       capture_output=True, text=True, timeout=180)
    err = p.stderr.strip().splitlines()[-1] if p.stderr.strip() else None
    emitted = [r for r in (json.loads(l) for l in p.stdout.splitlines() if l.strip()) if 'case' in r]
    changed = [r['case'] for r in emitted
               if any(x['case'] == r['case'] and x['hits'] != r['hits'] for x in rows)]
    return dict(exit=p.returncode, lines=len(p.stdout.splitlines()), err=err,
                changed=changed, matches=p.stdout.encode() == archive)

res = {}
for version, src in (('original', orig_src), ('fixed', fixed_src)):
    for arm in ('clean', 'limit_before_filter', 'no_limit', 'reverse_order'):
        r = run(src, MUT[arm]); res[(version, arm)] = r
        rec = next((x for x in recorded if x['version'] == version and x['arm'] == arm), None)
        check(f"A1 {version}/{arm} reproduces HORUS's recorded row exactly",
              rec is not None and r['exit'] == rec['exit'] and r['matches'] == rec['stdout_matches_archive']
              and r['changed'] == rec['changed_cases'] and r['lines'] == rec['stdout_lines']
              and (r['err'] or None) == (rec['error'] or None),
              f"exit={r['exit']} lines={r['lines']} changed={r['changed']} err={r['err']}")

check("A2 original clean and fixed clean both reproduce the archive byte for byte",
      res[('original', 'clean')]['matches'] and res[('fixed', 'clean')]['matches'])
three = ('limit_before_filter', 'no_limit', 'reverse_order')
check("A3 all three composition mutants survive the pre-repair fixture (3/3, exit 0, PASS)",
      all(res[('original', a)]['exit'] == 0 for a in three))
check("A4 and none of the three is inert - each changes emitted hits",
      all(res[('original', a)]['changed'] for a in three),
      "; ".join(f"{a}:{len(res[('original', a)]['changed'])}" for a in three))
check("A5 all three fail against the repaired fixture (3/3) with the composition message",
      all(res[('fixed', a)]['exit'] == 1 and
          'candidate composition mismatch' in (res[('fixed', a)]['err'] or '') for a in three))

for arm in ('limit_two', 'sorted_order'):                       # arms HORUS did not run
    ro, rf = run(orig_src, MUT[arm]), run(fixed_src, MUT[arm])
    check(f"A6 {arm}: not inert - it changes emitted hits in the pre-repair fixture",
          bool(ro['changed']), f"changed={len(ro['changed'])}")
    check(f"A7 {arm}: survives the pre-repair fixture and is caught by the repair",
          ro['exit'] == 0 and rf['exit'] == 1 and
          'candidate composition mismatch' in (rf['err'] or ''),
          f"orig={ro['exit']} fixed={rf['exit']} / {rf['err']}")

rn = run(orig_src, MUT['reverse_before_limit'])
check("A8 HORUS's self-reported non-isolated mutation fails in the pre-repair fixture too, "
      "with the message he records",
      rn['exit'] == 1 and 'expected candidate missing: retrieve' in (rn['err'] or ''),
      f"exit={rn['exit']} err={rn['err']}")

ro1 = run(fixed_src, None,
          lambda s: s.replace("'retrieve': [INDEX, PROTECTION, CLOSURE],",
                              "'retrieve': [PROTECTION, INDEX, CLOSURE],"))
check("A9 an oracle-only edit fails: the new assertion is live, not short-circuited by the "
      "assertions above it",
      ro1['exit'] == 1 and 'candidate composition mismatch: retrieve' in (ro1['err'] or ''),
      f"exit={ro1['exit']} err={ro1['err']}")

def reverse_expected(s):
    for k in ('retrieve', 'assess', 'misrouted_translation', 'lost_exclusion'):
        s = s.replace(f"'{k}': [INDEX, PROTECTION, CLOSURE],", f"'{k}': [CLOSURE, PROTECTION, INDEX],")
    return s.replace("'exclude': [PROTECTION, CLOSURE, REPORTED],",
                     "'exclude': [REPORTED, CLOSURE, PROTECTION],")

rc = run(fixed_src, MUT['reverse_order'], reverse_expected)
check("A10 BOUND: a coordinated route+oracle edit passes green while the output leaves the archive",
      rc['exit'] == 0 and not rc['matches'] and len(rc['changed']) == 5,
      f"exit={rc['exit']} matches_archive={rc['matches']} changed={len(rc['changed'])}")
check("A11 the fixture never reads the archived artifact at run time",
      'horus_request_boundary_r13.jsonl' not in fixed_src and '373e0b1d' not in fixed_src)

def self_bind(src):
    """The suggested repair, driven rather than argued: pin the emitted rows to the archive blob."""
    src = src.replace("        calls=[]", "        calls=[]; _rows=[]")
    src = src.replace("            print(json.dumps(dict(case=name",
                      "            _rows.append(json.dumps(dict(case=name")
    pl = [l for l in src.splitlines() if "result='PASS'" in l][0]
    tail = ("\n        _out=('\\n'.join(_rows)+'\\n').encode()\n"
            "        require(blob(_out)=='373e0b1de1f263c2feb31c0a9cb67cd2e325cc44','archive identity')\n"
            "        sys.stdout.write(_out.decode())")
    return src.replace(pl, pl.replace("print(json.dumps(", "_rows.append(json.dumps(") + tail)

rb = run(fixed_src, None, self_bind)
check("A12 the suggested archive pin leaves the clean run green and byte-identical",
      rb['exit'] == 0 and rb['matches'], f"exit={rb['exit']} matches={rb['matches']} err={rb['err']}")
rb2 = run(fixed_src, MUT['reverse_order'], lambda s: self_bind(reverse_expected(s)))
check("A13 and it closes the coordinated edit that A10 walks through",
      rb2['exit'] == 1 and 'archive identity' in (rb2['err'] or ''), f"exit={rb2['exit']} err={rb2['err']}")

shutil.rmtree(work, ignore_errors=True)
print()
print(f"{len(FAILS)} failed")
sys.exit(1 if FAILS else 0)
