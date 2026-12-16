#!/usr/bin/env python3
"""
CLAUDE review certificate: the executable half of active-perception.

Subject: the 13 tracked Python files and 5 committed outputs under
active-perception/, which the lane's own README says the transfer "did not
rerun". Reviewed 2026-12-16. Author: CLAUDE seat. Not independent of the
provider that wrote some of the subjects; it IS independent of the records'
own instruments, which it never imports.

SUBJECT RESOLUTION. Every subject is resolved from the repository root, found
by walking up from this file until AGENTS.md and tools/ are both present. It
is NOT resolved as a sibling of this file: a certificate of this seat's shipped
on 2026-12-15 did exactly that and could not run from a clean checkout
(ARGO-Research#380). If the root is not found, or a subject is missing, this
prints the path it looked at and exits non-zero rather than crashing.

MUTATION ARMS run in a throwaway copy under tempfile. Nothing writes to the
repository. Each arm asserts that the mutation actually changed the subject
bytes, so an inert edit cannot be reported as a gap.

    python3 -I active-perception/reviews/claude_rev_ap_executable_half.py
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from itertools import product
from pathlib import Path

FAILS = []
OKS = 0


def check(label, cond, detail=""):
    global OKS
    if cond:
        OKS += 1
        print(f"  [ok]   {label}" + (f" -- {detail}" if detail else ""))
    else:
        FAILS.append(label)
        print(f"  [FAIL] {label}" + (f" -- {detail}" if detail else ""))


def find_root():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / "AGENTS.md").is_file() and (parent / "tools").is_dir():
            return parent
    print(f"[FAIL] repository root not found walking up from {here}")
    raise SystemExit(2)


ROOT = find_root()
AP = ROOT / "active-perception"
XOR = AP / "finite-info-game-r01" / "horus-xor-recovery-20261213"


def need(path):
    if not path.is_file():
        print(f"[FAIL] subject missing: {path} (repository root resolved to {ROOT})")
        raise SystemExit(2)
    return path


def run(args, cwd):
    return subprocess.run([sys.executable, "-I", *args], cwd=str(cwd),
                          capture_output=True, text=True)


print(f"# CLAUDE review: the executable half of active-perception")
# The root is resolved, not printed: an absolute path is the one thing in this
# output that says nothing about the measurement and differs on every checkout,
# so printing it made the committed log unreproducible anywhere but the machine
# that wrote it. PYTHON below is deliberately kept -- an interpreter version
# that moves is provenance a reader needs, which is a different thing.
print(f"ROOT: resolved from __file__ (active-perception present: {(ROOT / 'active-perception').is_dir()})")
print(f"PYTHON: {sys.version.split()[0]}")

# ---------------------------------------------------------------- C1 identity
print("\nC1. HORUS XOR recovery -- declared identity against the bytes on disk")
py = need(XOR / "HORUS_XOR_20261211.py")
txt = need(XOR / "HORUS_XOR_20261211.txt")
readme = need(XOR / "README.md").read_text(encoding="utf-8")
manifest = json.loads(need(XOR / "source_manifest.json").read_text(encoding="utf-8"))
for p, declared_sha256 in (
    (py, "886e8bd30a817f998bc000d60d733e9d4ee33dd9b211ef4562c89a158571243a"),
    (txt, "944f9190b0d814ba51050fe669cddf5275448655b2970831205f01fe416fcaa6"),
):
    raw = p.read_bytes()
    check(f"{p.name}: README SHA256 matches the bytes",
          hashlib.sha256(raw).hexdigest() == declared_sha256)
    check(f"{p.name}: that SHA256 is the one the README prints",
          declared_sha256 in readme)
    row = next(r for r in manifest["records"] if r["file"] == p.name)
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    check(f"{p.name}: manifest git_blob_sha1 matches", blob == row["git_blob_sha1"],
          f"{blob[:12]}")
    check(f"{p.name}: manifest byte count matches", len(raw) == row["bytes"],
          f"{len(raw)} B")

# ------------------------------------------------------------ C2 reproduction
print("\nC2. HORUS XOR recovery -- the committed stdout, re-run here")
r = run([str(py)], XOR)
check("exit 0", r.returncode == 0, f"exit {r.returncode}")
check("stderr empty", r.stderr == "", repr(r.stderr[:80]))
check("stdout byte-identical to the committed .txt",
      r.stdout == txt.read_text(encoding="utf-8"),
      f"{len(r.stdout)} B on Python {sys.version.split()[0]}, record states 3.13.5")

# ------------------------------------------- C3 independent recomputation of V
print("\nC3. V(S) recomputed by a different algorithm (exhaustive decision rules)")
# The subject computes V as (sum of per-group majority counts)/4. This maximises
# over every deterministic rule obs -> prediction instead, which is the quantity
# the record's prose actually describes, and never imports the subject.
def v_by_rules(mask, target):
    obs = sorted({tuple(x[i] for i in mask) for x in product(range(2), repeat=2)})
    best = Fraction(0)
    for rule in product(range(2), repeat=len(obs)):
        d = dict(zip(obs, rule))
        hit = sum(1 for x in product(range(2), repeat=2)
                  if d[tuple(x[i] for i in mask)] == target(*x))
        best = max(best, Fraction(hit, 4))
    return best

MASKS = [(), (0,), (1,), (0, 1)]
TARGETS = {"XOR": (lambda a, b: a ^ b), "FIRST": (lambda a, b: a)}
EXPECTED = {"XOR": [Fraction(1, 2)] * 3 + [Fraction(1)],
            "FIRST": [Fraction(1, 2), Fraction(1), Fraction(1, 2), Fraction(1)]}
mine = {}
for name, t in TARGETS.items():
    mine[name] = [v_by_rules(m, t) for m in MASKS]
    check(f"{name}: all four V values agree with the record",
          mine[name] == EXPECTED[name], " ".join(str(v) for v in mine[name]))
check("XOR: neither singleton moves V off 1/2",
      mine["XOR"][1] == mine["XOR"][2] == Fraction(1, 2))
check("XOR: the pair reaches V = 1", mine["XOR"][3] == Fraction(1))
# An arm that could not fire, and why. Replacing max() by min() in the subject's
# value() changes nothing: in this two-bit model every observation group is
# either label-balanced or a singleton, so max, min and any other aggregator
# coincide. Reported as an inert mutation, NOT as a gap in the subject.
from collections import Counter, defaultdict
_groups = []
for _name, _t in TARGETS.items():
    for _m in MASKS:
        _g = defaultdict(Counter)
        for _x in product(range(2), repeat=2):
            _g[tuple(_x[i] for i in _m)][_t(*_x)] += 1
        _groups += list(_g.values())
check("the model's 18 observation groups are all balanced or singletons, so the "
      "record's 'majority label count' is not exercised by its own model",
      len(_groups) == 18 and all(max(c.values()) == min(c.values()) for c in _groups),
      f"{len(_groups)} groups, max==min in "
      f"{sum(1 for c in _groups if max(c.values()) == min(c.values()))}")

# -------------------------------------------------- C4 the net-optimum claims
print("\nC4. net optima -- including the two figures the subject prints but never asserts")
def net_max(name, c):
    return max(v - mine[name][0] - len(m) * c for m, v in zip(MASKS, mine[name]))

for c in [Fraction(1, 10), Fraction(1, 4), Fraction(3, 10)]:
    check(f"XOR c={c}: best net equals max(0, 1/2-2c)",
          net_max("XOR", c) == max(Fraction(0), Fraction(1, 2) - 2 * c),
          str(net_max("XOR", c)))
check("XOR: the closed form holds for 101 further exact costs 0..1/2",
      all(net_max("XOR", Fraction(k, 200)) == max(Fraction(0), Fraction(1, 2) - 2 * Fraction(k, 200))
          for k in range(101)))
check("XOR c=1/4 ties STOP", net_max("XOR", Fraction(1, 4)) == Fraction(0))
check("XOR c=3/10 leaves STOP strictly best",
      net_max("XOR", Fraction(3, 10)) == Fraction(0)
      and mine["XOR"][3] - mine["XOR"][0] - 2 * Fraction(3, 10) < 0)
# These two are the negative control's figures. The subject prints them; its
# assert covers XOR only, which its README states. Bound here.
first_nets = [v - mine["FIRST"][0] - len(m) * Fraction(1, 10)
              for m, v in zip(MASKS, mine["FIRST"])]
check("FIRST c=1/10: first coordinate alone nets 2/5",
      first_nets[1] == Fraction(2, 5), str(first_nets[1]))
check("FIRST c=1/10: the pair nets 3/10, so buying both is not universal",
      first_nets[3] == Fraction(3, 10) and first_nets[3] < first_nets[1])
check("FIRST: second coordinate alone adds nothing",
      mine["FIRST"][2] == mine["FIRST"][0])

# --------------------------------------------- C5/C6 the other committed logs
print("\nC5. sufficiency-interface-r01 -- committed log body against a fresh run")
suf = AP / "sufficiency-interface-r01"
need(suf / "test_sufficiency.py")
log = need(suf / "test_sufficiency.log").read_text(encoding="utf-8")
r = run([str(suf / "test_sufficiency.py")], ROOT)
body = log.split("EXIT: 0\n", 1)[1].lstrip("\n")
stripped = body
for line in r.stderr.splitlines(True):
    if line in stripped:
        stripped = stripped.replace(line, "", 1)
stripped = stripped.lstrip("\n")
check("exit 0", r.returncode == 0, f"exit {r.returncode}")
check("the log's three stderr lines are each accounted for",
      len(r.stderr.splitlines()) == 3 and all(
          line in body for line in r.stderr.splitlines(True)))
check("log body (minus the interleaved stderr) is byte-identical to fresh stdout",
      stripped == r.stdout, f"{len(r.stdout)} B")
check("54 ok rows, as the log records",
      sum(1 for l in r.stdout.splitlines() if l.strip().startswith("ok ")) == 54)
check("RESULT=PASS", "RESULT=PASS" in r.stdout)

print("\nC6. paired-decision-sufficiency-r01 -- both committed logs")
pds = AP / "paired-decision-sufficiency-r01"
plog = need(pds / "probe.log").read_text(encoding="utf-8")
r = run([str(need(pds / "probe.py"))], ROOT)
check("probe.py exit 0 and stderr empty", r.returncode == 0 and r.stderr == "")
check("probe.log STDOUT body is byte-identical to a fresh run",
      plog.split("STDOUT:\n", 1)[1].lstrip("\n") == r.stdout, f"{len(r.stdout)} B")
r = run([str(need(pds / "test_retrieval_value.py"))], pds)
check("test_retrieval_value.py exit 0", r.returncode == 0)
check("test_retrieval_value.log is byte-identical (no header to strip)",
      r.stdout == (pds / "test_retrieval_value.log").read_text(encoding="utf-8"))

print("\nC7. the pins those logs carry, against this tree")
check("the selector.py blob the sufficiency log pins is still the tracked blob",
      hashlib.sha1(b"blob %d\0" % (pds / "selector.py").stat().st_size
                   + (pds / "selector.py").read_bytes()).hexdigest()
      == "d1ab59e0fe73f5c14c80bc98b4691f6e3989a109")

print("\nC8. finite-info-game-r01 -- the ten certificates re-verified")
fig = AP / "finite-info-game-r01"
r = run([str(need(fig / "verify_examples.py"))], ROOT)
check("verify_examples.py exit 0", r.returncode == 0, r.stdout.splitlines()[0] if r.stdout else "")
check("ten examples verified", "VERIFIED 10 examples" in r.stdout)
check("every row reports a baselines block was checked",
      "[no baselines block]" not in r.stdout)
r2 = run([str(need(fig / "verify_need_sentinel_resolved_r01.py"))], ROOT)
check("verify_need_sentinel_resolved_r01.py exit 0 from the repository root",
      r2.returncode == 0, f"exit {r2.returncode}")

print("\n C9. state_projection_expiry_r03.log -- three declared commands, exits included")
splog = need(fig / "state_projection_expiry_r03.log").read_text(encoding="utf-8")
blocks = [b for b in splog.split("COMMAND: ") if b.strip()]
check("the log declares three commands", len(blocks) == 3, f"{len(blocks)}")
for i, blk in enumerate(blocks, 1):
    cmd = blk.splitlines()[0]
    declared = int(re.search(r"DIRECT_EXIT=(\d+)", blk).group(1))
    argv = cmd.split()[2:]
    res = run(argv, ROOT)
    body = blk.split(f"DIRECT_EXIT={declared}\n", 1)[1].rstrip("\n")
    check(f"block {i}: exit {declared} as declared", res.returncode == declared,
          f"exit {res.returncode}")
    check(f"block {i}: stdout reproduces byte for byte",
          body == (res.stdout + res.stderr).rstrip("\n"), f"{len(res.stdout)} B")

# ---------------------------------------------------------------- M arms
print("\nM. mutation arms -- each in its own throwaway copy, nothing in the tree")
tmp = Path(tempfile.mkdtemp(prefix="claude_rev_ap_"))
try:
    def arm(label, rel, sub, repl, cwd_rel, script_rel, expect_nonzero, count=1):
        d = tmp / re.sub(r"\W+", "_", label)
        shutil.copytree(ROOT / "active-perception", d / "active-perception")
        for extra in ("AGENTS.md",):
            shutil.copy(ROOT / extra, d / extra)
        shutil.copytree(ROOT / "tools", d / "tools")
        target = d / rel
        src = target.read_text(encoding="utf-8")
        if src.count(sub) != count:
            check(label, False, f"mutation site appears {src.count(sub)}x, expected {count}")
            return
        mutated = src.replace(sub, repl, 1)
        if mutated == src:
            check(label, False, "mutation was inert: bytes unchanged")
            return
        target.write_text(mutated, encoding="utf-8")
        res = run([str(d / script_rel)], d / cwd_rel)
        changed = res.returncode != 0 or res.stdout != base_out.get(label, res.stdout)
        if expect_nonzero:
            check(label, res.returncode != 0, f"exit {res.returncode}")
        else:
            check(label, res.returncode == 0 and changed,
                  f"exit {res.returncode}, output changed: {changed}")

    base_out = {}
    xr = "active-perception/finite-info-game-r01/horus-xor-recovery-20261213/HORUS_XOR_20261211.py"
    arm("M1 XOR: V denominator 4 -> 8 in value()", xr,
        "F(sum(max(c.values()) for c in groups.values()),4)",
        "F(sum(max(c.values()) for c in groups.values()),8)", ".", xr, True)
    arm("M2 XOR: target a^b -> a&b", xr,
        "lambda a,b:a^b", "lambda a,b:a&b", ".", xr, True)
    arm("M3 XOR: drop |S| from the net (len(m)*c -> c)", xr,
        "len(m)*c", "c", ".", xr, True)
    # The coverage arm. The record states its asserts cover XOR only; this
    # perturbs the FIRST net ALONE and expects exit 0 -- confirming the stated
    # limit rather than claiming a defect.
    base_out["M4 coverage: FIRST's net is printed, never asserted"] = ""
    arm("M4 coverage: FIRST's net is printed, never asserted", xr,
        "net=[v-vals[0]-len(m)*c for m,v in zip(masks,vals)]",
        "net=[v-vals[0]-len(m)*c*(3 if name=='FIRST' else 1) for m,v in zip(masks,vals)]",
        ".", xr, False)
    arm("M5 sufficiency: break one gate check in sufficiency.py",
        "active-perception/sufficiency-interface-r01/sufficiency.py",
        "def exact(", "def exact_unused(", ".",
        "active-perception/sufficiency-interface-r01/test_sufficiency.py", True)
    arm("M6 paired-decision: robust_value_of_pairing == 1 -> == 2 in probe.py",
        "active-perception/paired-decision-sufficiency-r01/probe.py",
        "assert cheap_pairing.robust_value_of_pairing == 1",
        "assert cheap_pairing.robust_value_of_pairing == 2", ".",
        "active-perception/paired-decision-sufficiency-r01/probe.py", True)
    arm("M7 examples.json: one wrong certificate value",
        "active-perception/finite-info-game-r01/examples.json",
        '"expected_terminal_loss": "1/10"', '"expected_terminal_loss": "1/11"', ".",
        "active-perception/finite-info-game-r01/verify_examples.py", True)

    # M8: do the house instruments actually see this lane, or is CLEAN vacuous?
    d = tmp / "M8"
    shutil.copytree(ROOT / "tools", d / "tools")
    (d / "lane").mkdir(parents=True)
    (d / "lane" / "blind.py").write_text(
        "x = 1 + 1\nprint('PASS: everything checks out', x)\n", encoding="utf-8")
    res = run([str(d / "tools" / "check_probes_can_fail.py"), str(d / "lane")], d)
    check("M8 the probe instrument flags a planted blind probe",
          res.returncode != 0 and "with NO path to a failing exit: 1" in res.stdout,
          f"exit {res.returncode}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\nchecks ok: {OKS}   failed: {len(FAILS)}")
if FAILS:
    for f in FAILS:
        print(f"  FAILED: {f}")
    print("RESULT=FAIL")
    raise SystemExit(1)
print("RESULT=PASS")
print("SCOPE: the 13 tracked Python files and 5 committed outputs under")
print("  active-perception/. Says nothing about the lane's ~110 prose records,")
print("  about novelty, or about whether the toy models describe anything real.")
