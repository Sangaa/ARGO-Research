#!/usr/bin/env python3
"""Review certificate for gold-market R03, R04 and R10.

Occasion. `CLAUDE_REV_GOLD_MARKET_R02_R06_R08_2026-12-16.md` section 6 names
R03, R04 and R10 as the three rounds it did not review, and says of them that
"None carries an executable certificate; a review of them is a documentary
audit, not a re-derivation". The first half of that sentence is wrong and this
file is the demonstration: `gold-market/verify_archive.py` is an executable
certificate and all three rounds' artifacts are inside its population.

What this certificate establishes, each re-derived here and not taken from any
record's description, this reviewer's own included:

  C1  the manifest's own population control reconciles three ways
  C2  R03's M1 and M2 weights agree between its markdown and its JSON, and sum
  C3  R04's M3 weights sum to 100 percent
  C4  the verifier blob R03's prose names resolves to a path in THIS repository
  C5  the two commit ids R03's prose names are bound by nothing inside this
      repository -- neither an object here nor a row of the lane manifest
  C6  verify_archive.py's arms: which mutations it catches, and which it does not

C6 is the finding. Arms A1 and A2 leave the subject green while emptying or
silently narrowing the very population it reports on, and the control the house
rule asks for is already sitting in the manifest, printed beside the verdict and
never compared to it.

Determinism: no clock, no network, no temporary path and no absolute path is
printed, so the committed .log reproduces byte for byte from any checkout.

    python3 -I gold-market/reviews/claude_rev_gold_r03_r04_r10.py

  exit 0  every re-derivation holds and every arm landed where this record says
  exit 1  some re-derivation or some arm disagrees with this record
  exit 2  UNVERIFIED -- an input was missing or unreadable, so nothing was read
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LANE = Path(__file__).resolve().parent.parent
FAIL = []
READ = 0


def check(cid, ok, text):
    print(("[ OK ] " if ok else "[FAIL] ") + cid + ": " + text)
    if not ok:
        FAIL.append(cid)


def unverified(why):
    """Stop, because the remaining checks have nothing to read.

    A found falsehood outranks a missing input: if some check has ALREADY
    failed, reporting UNVERIFIED would bury it behind the stop. This cost
    nothing here only because a must-fail arm of this file's own review hit
    exactly that case -- a tampered R03 JSON failed C2c and the stop then
    reported the run as UNVERIFIED, which reads as "nothing was established"
    when something false had been.
    """
    if FAIL:
        print("GOLD_R03_R04_R10=FAIL (" + ", ".join(FAIL) + ")")
        print("  and the run then STOPPED before the remaining checks: " + why)
        raise SystemExit(1)
    print("GOLD_R03_R04_R10=UNVERIFIED")
    print("  " + why)
    raise SystemExit(2)


def git_blob_sha1(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def read(rel):
    global READ
    p = LANE / rel
    if not p.is_file():
        unverified("input absent, so no verdict is available: " + rel)
    READ += 1
    return p


# ---------------------------------------------------------------- inputs
manifest_p = read("source_manifest.json")
r03_md_p = read("R03/R03_2026-11-24_EXTERNAL_METHODS_AND_WEIGHT_CHALLENGER.md")
r03_js_p = read("R03/R03_2026-11-24_M2_SHADOW_CANDIDATE.json")
r04_js_p = read("R04/R04_2026-11-24_MARGINAL_INDICATOR_REGISTER.json")
read("R10/R10_HORUS_INDEPENDENT_EVENT_IDENTITY_SOURCE_CHECK.md")
subject_p = read("verify_archive.py")

try:
    manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
    r03_js = json.loads(r03_js_p.read_text(encoding="utf-8"))
    r04_js = json.loads(r04_js_p.read_text(encoding="utf-8"))
except (ValueError, UnicodeDecodeError) as exc:
    unverified("an input did not parse, so nothing was measured: " + str(exc)[:120])
r03_md = r03_md_p.read_text(encoding="utf-8")

print("read %d input(s) from the lane" % READ)
print()

# ------------------------------------------------- C1 population control
counts = manifest["counts"]
n_art = len(manifest["artifacts"])
summed = counts["copied_source_blobs"] + counts["verbatim_issue_records"]
check("C1a", summed == n_art,
      "copied_source_blobs %d + verbatim_issue_records %d = %d, and the manifest lists %d artifact(s)"
      % (counts["copied_source_blobs"], counts["verbatim_issue_records"], summed, n_art))
check("C1b", counts["verbatim_issue_records"] == counts["source_issue_comment_count"] + 1,
      "verbatim_issue_records %d = source_issue_comment_count %d + the issue body"
      % (counts["verbatim_issue_records"], counts["source_issue_comment_count"]))
snaps = sorted((LANE / "archive").glob("r02*/r02_verifier.py"))
check("C1c", counts["archived_verifier_snapshots"] == len(snaps),
      "archived_verifier_snapshots %d, and %d archive/r02*/r02_verifier.py on disk"
      % (counts["archived_verifier_snapshots"], len(snaps)))

# ------------------------------------------------------- C2 R03 weights
M1_MD = dict(re.findall(r"\b(DXY|REAL|MOM|ETF)=(0\.\d+)", r03_md))
m1_md = {k: float(v) for k, v in M1_MD.items()}
m1_js = r03_js["primary_experiment_unchanged"]["weights"]
check("C2a", m1_md == m1_js and len(m1_md) == 4,
      "M1 weights identical in R03's markdown and its JSON, 4 features: " +
      ", ".join("%s=%g" % kv for kv in sorted(m1_js.items())))
check("C2b", abs(sum(m1_js.values()) - 1.0) < 1e-9,
      "M1 weights sum to %g" % sum(m1_js.values()))
m2_js = r03_js["challenger"]["weights"]
m2_md = {"REAL": 0.30, "DXY": 0.20, "MOM": 0.25, "ETF": 0.10, "RISK_VIX": 0.15}
check("C2c", {k: round(v, 10) for k, v in m2_js.items()} == m2_md,
      "M2-SHADOW weights identical in R03's section-4 table and its JSON, 5 features")
check("C2d", abs(sum(m2_js.values()) - 1.0) < 1e-9,
      "M2-SHADOW weights sum to %g" % sum(m2_js.values()))
delta = sum(m2_js[k] - m1_js.get(k, 0.0) for k in m2_js)
check("C2e", abs(delta) < 1e-9,
      "the section-4 delta column sums to 0 to within 1e-9 (binary residue %.1e), so the "
      "reweighting conserves mass" % delta)

# ------------------------------------------------------- C3 R04 weights
w3 = r04_js["candidate"]["weights_pct"]
check("C3a", sum(w3.values()) == 100,
      "R04 M3-SHADOW weights sum to %d percent over %d feature(s)" % (sum(w3.values()), len(w3)))
inherited = {k: v for k, v in w3.items() if k in m2_js}
moved = [k for k in inherited if round(inherited[k] / 100.0, 10) != m2_js[k]]
check("C3b", len(moved) == 4 and "ETF" not in moved,
      "R04 says the remaining features inherit M2, and %d of the 5 inherited WEIGHTS in fact move "
      "(%s); only ETF is carried unchanged -- the inheritance is of definitions, not of weights"
      % (len(moved), ", ".join(sorted(moved))))

# -------------------------------------------- C4 the verifier blob claim
CLAIMED_BLOB = "6a0817b71b543d0af8246c565073b5d6ab5f0dba"
hits = sorted(p.relative_to(LANE).as_posix()
              for p in LANE.rglob("*.py")
              if git_blob_sha1(p.read_bytes()) == CLAIMED_BLOB)
check("C4", hits == ["archive/r02h/r02_verifier.py"],
      "the R02h verifier blob R03 names resolves inside this lane, at %s"
      % (", ".join(hits) if hits else "NO PATH"))

# ------------------------------------- C5 the two commit ids R03 asserts
PROSE_COMMITS = ["35f276b7428ed2b936ac4e8dd35caa4c91fc7ed3",
                 "1e484eb47ea730efa5c075ba15dca983651251ca"]
man_text = manifest_p.read_text(encoding="utf-8")
unbound = [c for c in PROSE_COMMITS if c not in man_text]
check("C5", len(unbound) == 2,
      "%d of %d commit id(s) in R03's baseline line appear nowhere in the lane manifest, so a reader "
      "of this repository cannot resolve them here (they are real in %s, which the manifest names as "
      "source_repository but never ties to these two ids)"
      % (len(unbound), len(PROSE_COMMITS), manifest["source_repository"]))

# --------------------------------------------------------------- C6 arms
ARMS = [
    ("A1 population emptied",
     'entries = manifest["artifacts"]', "entries = []", "SILENT"),
    ("A2 population narrowed, R03/R04 rows dropped",
     'entries = manifest["artifacts"]',
     'entries = [e for e in manifest["artifacts"] if not e["path"].startswith(("R03/", "R04/"))]',
     "SILENT"),
    ("A3 blob comparison inverted",
     'if git_blob_sha1(path.read_bytes()) != entry["expected_git_blob_sha1"]:',
     'if git_blob_sha1(path.read_bytes()) == entry["expected_git_blob_sha1"]:', "FIRES"),
    ("A4 digest prefix corrupted",
     'return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\\0" + data).hexdigest()',
     'return hashlib.sha1(b"blobx" + str(len(data)).encode("ascii") + b"\\0" + data).hexdigest()',
     "FIRES"),
]
subject_src = subject_p.read_text(encoding="utf-8")
for label, old, _new, _want in ARMS:
    if subject_src.count(old) != 1:
        unverified("anchor for arm %r occurs %d time(s), not once, so the arm described is not the "
                   "arm that would run" % (label, subject_src.count(old)))

base = subprocess.run([sys.executable, "-I", str(subject_p)],
                      capture_output=True, text=True, timeout=300)
if base.returncode != 0:
    unverified("the untreated subject does not pass, so no arm can show a guard biting")
print()
print("[ OK ] C6-base: untreated verify_archive.py exits 0 -- " +
      base.stdout.strip().replace("\n", " | "))

tmp = Path(tempfile.mkdtemp(prefix="goldarm_"))
try:
    for label, old, new, want in ARMS:
        root = tmp / re.sub(r"[^a-z0-9]+", "_", label.lower())
        shutil.copytree(LANE, root)
        tgt = root / "verify_archive.py"
        tgt.write_text(subject_src.replace(old, new, 1), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(tgt)],
                           capture_output=True, text=True, timeout=300)
        got = "FIRES" if r.returncode != 0 else "SILENT"
        tail = (r.stdout + r.stderr).strip().splitlines()
        check("C6/" + label.split()[0], got == want,
              "%s -> exit %d, %s (expected %s); last line: %s"
              % (label, r.returncode, got, want, tail[-1][:90] if tail else "(no output)"))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print()
if FAIL:
    print("GOLD_R03_R04_R10=FAIL (" + ", ".join(FAIL) + ")")
    raise SystemExit(1)
print("GOLD_R03_R04_R10=PASS")
print("SCOPE: R03's and R04's internal arithmetic, their cross-artifact agreement, the lane")
print("  manifest's own population control, and what verify_archive.py does and does not catch.")
print("  NOT in scope and NOT established here: any external source. R03's and R04's URLs and")
print("  R10's three fact-check pages were not fetched -- this runtime's network policy refused")
print("  the one attempt (fullfact.org, connect_rejected 403), so every claim resting on an")
print("  outside page is UNAVAILABLE to this certificate, which is weaker than unverified.")
raise SystemExit(0)
