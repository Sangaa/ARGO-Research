"""CLAUDE review probe -- HORUS R02 (checkpoint freshness) and R04 (scoped handoff).

Rebuilds the short-retention delivery package from repository blobs, reproduces the
rounds against it, re-verifies every identity value the records publish, and measures
how much of this lane tools/rebuild_pinned_package.py can actually serve.

Run from this directory:  python3 -I -B claude_rev_horus_r02_r04_probe.py
Exit 0 only if every check passes; 2 if the lane cannot be found beside this file.
"""
import ast, hashlib, os, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(os.path.abspath(__file__)).parent
LANE = HERE.parent
REPO = LANE.parent
if not (LANE / "horus_checkpoint_freshness_r02.py").exists():
    print("UNVERIFIED: cannot find the lane's harnesses beside this file; looked in " + str(LANE))
    raise SystemExit(2)

FAIL = []
def check(name, ok, detail=""):
    print(("[ok]   " if ok else "[FAIL] ") + name + (" | " + detail if detail else ""))
    if not ok: FAIL.append(name)

def blob(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
def cat(pin):
    p = subprocess.run(['git', 'cat-file', 'blob', pin], cwd=REPO, capture_output=True)
    return p.stdout if p.returncode == 0 else None

# ---------- 1: identity, against what the records publish ----------
CLAIMS = {
 'horus_checkpoint_freshness_r02.py':  ('3d01de45766df6d25c4efc2f5daeb5c5247d2a17', None),
 'horus_checkpoint_freshness_r02.jsonl': ('c9f92c7d24f6437db9513315c6c07da3fa4698b8', None),
 'horus_handoff_r04.py':  ('53a9f70b3b623a864f3886be2218a5e710bb2b67',
                           '2b4d8ec622d189438b72137efed94466990f77db3f169ec30f60a0a10bbc692f'),
 'horus_handoff_r04.jsonl': ('5af7cea3fb8237de49d9c3851392821d2f6dee61',
                             '1b2149e07806fc12191e42ac03b0c9e7effcacdb4bf90206532dd0d3be1031fc'),
}
rows = []
for name, (want_blob, want_sha) in CLAIMS.items():
    raw = (LANE / name).read_bytes()
    gb, gs = blob(raw), hashlib.sha256(raw).hexdigest()
    ok = gb == want_blob and (want_sha is None or gs == want_sha)
    rows.append((name, ok))
check("1 every Git blob and SHA256 the R02 and R04 records publish equals the bytes on "
      "disk", all(ok for _, ok in rows), str([(n, ok) for n, ok in rows]))

# ---------- 2: rebuild the delivery package from repository blobs ----------
PINS = {'install_session_kernel.py': 'f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46',
        'portable/session-kernel-r03.json': '03a92ebd8c4b4fef910e578b057b0ba9f826b174',
        'portable/library-runtime-r01.json': '15362a18da2c425d3e92cda83ca51d16c5aea8d9'}
tmpd = tempfile.mkdtemp()
ZIP = Path(tmpd) / "delivery.zip"
resolved = {}
for name, pin in PINS.items():
    raw = cat(pin)
    resolved[name] = (raw is not None and blob(raw) == pin, len(raw) if raw else 0)
check("2 all three pinned members resolve by blob id from this repository",
      all(ok for ok, _ in resolved.values()),
      str({k: v[1] for k, v in resolved.items()}))
with zipfile.ZipFile(ZIP, 'w') as z:
    for name, pin in PINS.items():
        z.writestr(name, cat(pin))
with zipfile.ZipFile(ZIP) as z:
    reverify = all(blob(z.read(n)) == p for n, p in PINS.items())
check("2b every member re-hashes to its pin when read back out of the written zip, not "
      "from memory", reverify)
# the pins R02 and R04 themselves declare must be a subset of what was written
declared = {}
for h in ('horus_checkpoint_freshness_r02.py', 'horus_handoff_r04.py'):
    tree = ast.parse((LANE / h).read_text())
    vals = {t.id: n.value.value for n in tree.body if isinstance(n, ast.Assign)
            for t in n.targets if isinstance(t, ast.Name) and isinstance(n.value, ast.Constant)}
    declared[h] = (vals.get('INSTALLER'), vals.get('PIN'))
check("2c the pins R02 and R04 declare are exactly the installer and kernel capsule "
      "written into the rebuilt zip",
      all(v == (PINS['install_session_kernel.py'], PINS['portable/session-kernel-r03.json'])
          for v in declared.values()), str(declared))

# ---------- 3: reproduction ----------
print("\n3   harness                              exit  stderr  stdout vs committed .jsonl")
for h, jl in (('horus_checkpoint_freshness_r02.py', 'horus_checkpoint_freshness_r02.jsonl'),
              ('horus_checkpoint_fork_r03.py', 'horus_checkpoint_fork_r03.jsonl'),
              ('horus_handoff_r04.py', 'horus_handoff_r04.jsonl')):
    work = tempfile.mkdtemp()
    subprocess.run(['cp', str(LANE / h), work], check=True)
    p = subprocess.run([sys.executable, '-I', '-B', h, str(ZIP)], cwd=work,
                       capture_output=True, text=True, timeout=600)
    same = p.stdout == (LANE / jl).read_text()
    print(f"    {h:<38}{p.returncode:<6}{len(p.stderr):<8}{'byte-identical' if same else 'DIFFERS'}")
    check(f"3 {h} reproduces from a repository-only rebuild: exit 0, empty stderr, "
          "stdout byte-identical to the committed record",
          p.returncode == 0 and not p.stderr and same)

# ---------- 4: how much of this lane can the rebuild tool serve? ----------
needs_zip, has_pins_dict, has_scalars = [], [], []
for h in sorted(LANE.glob('horus_*.py')):
    src = h.read_text()
    if 'zipfile' not in src: continue
    needs_zip.append(h.name)
    tree = ast.parse(src)
    names = {t.id for n in tree.body if isinstance(n, ast.Assign)
             for t in n.targets if isinstance(t, ast.Name)}
    if 'PINS' in names: has_pins_dict.append(h.name)
    elif {'PIN', 'INSTALLER'} <= names: has_scalars.append(h.name)
print(f"\n4   harnesses installing from the delivery zip: {len(needs_zip)}")
print(f"    declaring a PINS mapping (the tool parses these): {len(has_pins_dict)} "
      f"{has_pins_dict}")
print(f"    declaring PIN + INSTALLER scalars instead:        {len(has_scalars)} "
      f"{has_scalars}")
tool = REPO / 'tools' / 'rebuild_pinned_package.py'
verdicts = {}
for h in needs_zip:
    out = tempfile.mkdtemp()
    p = subprocess.run([sys.executable, '-I', str(tool), str(LANE / h),
                        str(Path(out) / 'x.zip'), '--repo', str(REPO), '--ref', 'HEAD'],
                       capture_output=True, text=True, timeout=300)
    verdicts[h] = p.returncode
print("    tool exit per harness:", verdicts)
check("4 the rebuild tool returns UNVERIFIED with exit 2 -- never a pass -- on every "
      "harness whose pins it cannot parse",
      all(verdicts[h] == 2 for h in has_scalars) and bool(has_scalars),
      f"scalar-form harnesses {has_scalars}")
check("4b the tool resolves the harnesses that do declare a PINS mapping",
      all(verdicts[h] == 0 for h in has_pins_dict) and bool(has_pins_dict),
      f"PINS-form harnesses {has_pins_dict}")

print("\nFAILED:", FAIL if FAIL else "none")
raise SystemExit(1 if FAIL else 0)
