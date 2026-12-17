"""Arms against THOTH's R01-R12 Node replay wrapper (retry-gate-r01-r12-20261213/replay.cjs).

The wrapper's oracle is: run the stored code, require its single logged value to deep-equal
the stored `observed`, and - only `if (r.expected)` - require it to deep-equal `expected`
as well. Arms C1-C4 test whether each half discriminates, and C5 tests the guard on the
`expected` half itself.
"""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile

SRC = pathlib.Path(sys.argv[1]).resolve()
PIN = {"replay.cjs": "17e1eb2dc4287590741e4e0a204ba61e05fe0e26",
       "recovered.json": "9b6f1383a4e0ae7e4fcd4f9e11c4ecb54995fc25",
       "reconstructed.json": "e8470781d16f34bb0ccae2c5baaaeb1529f1c23d"}
for n, blob in PIN.items():
    got = subprocess.run(["git", "hash-object", str(SRC / n)], capture_output=True, text=True).stdout.strip()
    if got != blob:
        print(f"UNVERIFIED: {n} blob is {got}, pinned {blob}"); sys.exit(2)
print("subjects pinned: 3 of 3 git blobs match the tree at live main\n")

rec = json.loads((SRC / "recovered.json").read_text())
con = json.loads((SRC / "reconstructed.json").read_text())

# --- census of the expected-half's coverage -------------------------------------------
def census(name, doc):
    rs = doc["records"]
    have = [r for r in rs if "expected" in r]
    truthy = [r for r in have if r["expected"] or r["expected"] == 0 and False]
    falsy = [r for r in have if not r["expected"]]
    print(f"{name}: {len(rs)} records, {len(have)} carry `expected`, "
          f"{len(falsy)} of those are falsy (the `if (r.expected)` guard skips these)")
    for r in falsy:
        print(f"    falsy expected on R{r.get('round')}: {r['expected']!r}")
    return rs, have, falsy
r_all, r_have, r_falsy = census("recovered.json", rec)
c_all, c_have, c_falsy = census("reconstructed.json", con)
print()

def run(tmp, label):
    p = subprocess.run(["node", "replay.cjs"], cwd=tmp, capture_output=True, text=True, timeout=120)
    passes = sum(1 for l in p.stdout.splitlines() if l.startswith("PASS"))
    print(f"[{'FIRED' if p.returncode else 'SILENT'}] {label}\n"
          f"        exit={p.returncode} passes={passes} "
          f"{(p.stderr.strip().splitlines() or [''])[0][:110]}")
    return p.returncode

def tree(mutate=None):
    d = tempfile.mkdtemp()
    for n in PIN: shutil.copy(SRC / n, d)
    if mutate: mutate(pathlib.Path(d))
    return d

# C0 baseline
run(tree(), "C0 baseline, nothing mutated (must stay SILENT)")

# C1 corrupt stored code so its output no longer matches `observed`
def c1(d):
    doc = json.loads((d / "recovered.json").read_text())
    doc["records"][0]["code"] += "\nconsole.log('EXTRA');"
    (d / "recovered.json").write_text(json.dumps(doc))
run(tree(c1), "C1 stored code emits an extra value (observed half)")

# C2 corrupt `observed` only
def c2(d):
    doc = json.loads((d / "recovered.json").read_text())
    doc["records"][0]["observed"] = {"__mutated__": True}
    (d / "recovered.json").write_text(json.dumps(doc))
run(tree(c2), "C2 stored `observed` replaced (observed half)")

# C3 corrupt `expected` only, leaving observed intact -> only the expected half can catch it
def c3(d):
    doc = json.loads((d / "reconstructed.json").read_text())
    tgt = next(r for r in doc["records"] if "expected" in r)
    tgt["expected"] = {"__mutated__": True}
    (d / "reconstructed.json").write_text(json.dumps(doc))
run(tree(c3), "C3 stored `expected` replaced, `observed` left intact (expected half)")

# C4 inertness control: rewrite the JSON byte-for-byte differently but semantically equal
def c4(d):
    doc = json.loads((d / "reconstructed.json").read_text())
    (d / "reconstructed.json").write_text(json.dumps(doc, indent=3))
run(tree(c4), "C4 re-serialised JSON, same semantics (must stay SILENT)")

# C5 the guard on the expected half: make expected falsy AND wrong at once
def c5(d):
    doc = json.loads((d / "reconstructed.json").read_text())
    tgt = next(r for r in doc["records"] if "expected" in r)
    tgt["expected"] = 0          # falsy, and not equal to the real logged value
    (d / "reconstructed.json").write_text(json.dumps(doc))
    print(f"        (C5 target: R{tgt.get('round')}, observed={tgt['observed']!r}, expected set to 0)")
run(tree(c5), "C5 `expected` set to falsy 0 while `observed` stays right")
