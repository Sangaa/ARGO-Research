"""Two measurements on THOTH's R24 bounded runner, independent of the worker.

B1: are the record's headline totals derivable from the per-case oracle plus the spec grid
    alone, with no worker executed at all?
B2: how many of the 12 strict-arm cases actually discriminate a strict worker from a
    non-strict one? Measured by running the A1 worker (strict comparison deleted) over
    each strict case on its own and recording which ones still pass.
"""
import hashlib, itertools, pathlib, re, subprocess, sys, tempfile

SRC = pathlib.Path(sys.argv[1]).resolve()
W = (SRC / "thoth_r24.py").read_text()
PIN = "3e29794f395c7348be5275cd1d9c7611986a81515c9138fd07ef9dbbcd93e465"
got = hashlib.sha256((SRC / "thoth_r24.py").read_bytes()).hexdigest()
if got != PIN:
    print(f"UNVERIFIED: worker is {got}, record pins {PIN}"); sys.exit(2)

# ---- B1: totals from the oracle alone -------------------------------------------------
specs = list(itertools.product((False, True), 'AB', 'AB', ('before', 'after', 'none')))
derived = {}
for strict in (False, True):
    rows = [s for s in specs if s[0] == strict]
    # the oracle at runner line 21 forces this value of other[1] for every passing case
    oracle = ['CONFLICT' if (st and a != b) else 'REPLAY' for st, a, b, _ in rows]
    derived[str(strict)] = {
        'cases': len(rows),
        'false_replay': sum(a != b and o == 'REPLAY' for (_, a, b, _), o in zip(rows, oracle)),
        'conflicts': sum(o == 'CONFLICT' for o in oracle),
    }
record = {'False': {'cases': 12, 'false_replay': 6, 'conflicts': 0},
          'True': {'cases': 12, 'false_replay': 0, 'conflicts': 6}}
print("B1 totals derived from the per-case oracle and the grid, no worker run:")
print(f"    derived = {derived}")
print(f"    record  = {record}")
print(f"    EQUAL   = {derived == record}   -> the headline figures are DERIVED, not measured\n")

# ---- B2: which strict cases discriminate ----------------------------------------------
A1 = W.replace("result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'", "result='REPLAY'")
assert A1 != W, "A1 mutation inert"

SINGLE = '''
import itertools, pathlib, sqlite3, subprocess, sys, tempfile
SOURCE = pathlib.Path(__file__).with_name('thoth_r24.py')
def case(spec):
    strict,a,b,crash=spec
    with tempfile.TemporaryDirectory() as d:
        p=str(pathlib.Path(d)/'db')
        c=sqlite3.connect(p)
        c.execute('CREATE TABLE effects(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)')
        c.close()
        def launch(x,phase):
            r=subprocess.run([sys.executable,'-I',str(SOURCE),'worker',p,x,phase,str(int(strict))],capture_output=True,text=True,timeout=12)
            return r.returncode,r.stdout.strip()
        first=launch(a,crash); retry=launch(a,'none'); other=launch(b,'none')
        c=sqlite3.connect(p); rows=c.execute('SELECT * FROM effects').fetchall(); c.close()
        assert first[0]=={'before':71,'after':72,'none':0}[crash],first
        assert retry==(0,'CREATED' if crash=='before' else 'REPLAY'),retry
        assert other==(0,'CONFLICT' if strict and a!=b else 'REPLAY'),other
        assert rows==[(1,a)],rows
case((sys.argv[1]=='1', sys.argv[2], sys.argv[3], sys.argv[4]))
print('PASS')
'''

strict_cases = [s for s in specs if s[0] is True]
silent = []
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    (d / "thoth_r24.py").write_text(A1)
    (d / "one.py").write_text(SINGLE)
    for st, a, b, crash in strict_cases:
        p = subprocess.run([sys.executable, "-I", str(d / "one.py"), "1", a, b, crash],
                           capture_output=True, text=True, timeout=120)
        ok = p.returncode == 0
        if ok:
            silent.append((a, b, crash))
        print(f"    strict a={a} b={b} crash={crash:6} against the strict-deleted worker: "
              f"{'PASSES (pins nothing about strict)' if ok else 'fails (discriminates)'}")
print(f"\nB2: {len(silent)} of {len(strict_cases)} strict-arm cases pass unchanged when the "
      f"strict comparison is deleted from the worker.")
print(f"    all of them are a==b: {all(a == b for a, b, _ in silent)}")
