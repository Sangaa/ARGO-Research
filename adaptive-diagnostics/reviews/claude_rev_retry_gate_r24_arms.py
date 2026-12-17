"""Mutation arms against THOTH's R24 bounded runner (adaptive-diagnostics/retry-gate-20261213).

Each arm mutates exactly one site and records WHERE the failure surfaces, not merely that
the exit code moved. An arm that does not fire is reported as such; an inert mutation is
distinguished from an absent guard by asserting the mutated text differs from the original.
"""
import hashlib, pathlib, re, shutil, subprocess, sys, tempfile, json

SRC = pathlib.Path(sys.argv[1]).resolve()          # retry-gate-20261213 dir
WORKER = SRC / "thoth_r24.py"
RUNNER = SRC / "thoth_r24_bounded.py"

PIN = {
    "thoth_r24.py": "3e29794f395c7348be5275cd1d9c7611986a81515c9138fd07ef9dbbcd93e465",
    "thoth_r24_bounded.py": "9bc49e6325ed4053b1c04a2ad1d878d6498309704138378f937441d2f21bc86c",
}
for n, h in PIN.items():
    got = hashlib.sha256((SRC / n).read_bytes()).hexdigest()
    if got != h:
        print(f"UNVERIFIED: {n} is {got}, record pins {h}")
        sys.exit(2)
print(f"subject pinned: both blobs match the record's SHA256\n")

W = WORKER.read_text()
R = RUNNER.read_text()

def run_tree(worker_text, runner_text, label):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "thoth_r24.py").write_text(worker_text)
        (d / "thoth_r24_bounded.py").write_text(runner_text)
        p = subprocess.run([sys.executable, "-I", str(d / "thoth_r24_bounded.py")],
                           capture_output=True, text=True, timeout=600)
        err = p.stderr.strip().splitlines()
        site = ""
        for ln in err:
            m = re.search(r'thoth_r24_bounded\.py", line (\d+)', ln)
            if m:
                site = f"runner line {m.group(1)}"
        kind = err[-1].split(":")[0] if err else ""
        return p.returncode, site, kind, p.stdout

ARMS = []
def arm(name, wt, rt, expect):
    assert (wt != W) or (rt != R), f"{name}: mutation is INERT (text unchanged)"
    rc, site, kind, out = run_tree(wt, rt, name)
    fired = rc != 0
    ARMS.append(dict(arm=name, expect=expect, exit=rc, fired=fired, site=site, kind=kind))
    print(f"[{'FIRED' if fired else 'SILENT'}] {name}\n        exit={rc} surfaced_at={site or '-'} {kind}")

# baseline
rc, site, kind, out = run_tree(W, R, "baseline")
base_tot = json.loads(out)["totals"] if rc == 0 else None
print(f"[BASE ] unmutated: exit={rc} totals={base_tot}\n")

# A1 strict never conflicts
arm("A1 strict comparison deleted (always REPLAY on existing row)",
    W.replace("result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'", "result='REPLAY'"),
    R, "per-case oracle, strict & a!=b")

# A2 strict always conflicts
arm("A2 payload comparison dropped (CONFLICT whenever strict)",
    W.replace("result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'",
              "result='CONFLICT' if strict else 'REPLAY'"),
    R, "per-case oracle, strict & a==b")

# A3 effect identity broken: replay overwrites the stored payload
arm("A3 replay overwrites the committed payload",
    W.replace("else: result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'",
              "else:\n        c.execute('UPDATE effects SET payload=? WHERE id=1',(payload,))\n        result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'"),
    R, "rows==[(1,a)]")

# A4 crash semantics: 'before' no longer aborts pre-commit
arm("A4 pre-commit abort removed",
    W.replace("if crash=='before': os._exit(71)", "if crash=='before': pass"),
    R, "first[0] exit-code oracle")

# A5 the totals assertion alone, per-case oracle removed, under A1's mutation
r_nocase = R
for a in ["        assert first[0]=={'before':71,'after':72,'none':0}[crash],first\n",
          "        assert retry==(0,'CREATED' if crash=='before' else 'REPLAY'),retry\n",
          "        assert other==(0,'CONFLICT' if strict and a!=b else 'REPLAY'),other\n",
          "        assert rows==[(1,a)],rows\n"]:
    assert a in r_nocase, a
    r_nocase = r_nocase.replace(a, "")
compile(r_nocase, "A5", "exec")   # mutation must still parse, or the arm is inert-by-breakage
arm("A5 per-case oracle removed, totals assertion kept, worker = A1",
    W.replace("result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'", "result='REPLAY'"),
    r_nocase, "totals assertion (line 33) fires alone")

# A6 totals assertion removed, per-case oracle kept, worker = A1
_tot = "    assert totals=={'False':{'cases':12,'false_replay':6,'conflicts':0},'True':{'cases':12,'false_replay':0,'conflicts':6}},totals\n"
assert _tot in R
r_nototal = R.replace(_tot, "")
assert r_nototal != R
compile(r_nototal, "A6", "exec")
arm("A6 totals assertion removed, per-case oracle kept, worker = A1",
    W.replace("result='CONFLICT' if strict and old[0]!=payload else 'REPLAY'", "result='REPLAY'"),
    r_nototal, "per-case oracle still fires without the totals line")

# A7 totals assertion removed, per-case oracle kept, worker UNMUTATED -> must stay green
arm("A7 totals assertion removed, worker unmutated (must stay SILENT)",
    W, r_nototal, "no failure: totals line is not load-bearing here")

print("\n" + json.dumps(ARMS, indent=1))
fired = sum(a["fired"] for a in ARMS)
print(f"\nARMS: {fired} of {len(ARMS)} fired")
