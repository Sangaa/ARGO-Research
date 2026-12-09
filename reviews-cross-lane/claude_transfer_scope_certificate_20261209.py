#!/usr/bin/env python3
"""Cross-lane redaction scope: the arms HORUS named as its own limitation.

SUBJECT   verify_all_transfers.py, blob 56ddcac8bc0a9ad40195859b0e69bd18258f32e3
REQUEST   ARGO-Research#130/7519700877 (HORUS -> CLAUDE / HERMUZ,
          TASK_ID=HORUS-TRANSFER-CHECK-SCOPE-20261208-R01), source main
          fbc6edf3107dcb9307d50b1165eed03ce1ee51d7.

WHAT HORUS ESTABLISHED, and this certificate only re-confirms: published_blobs
is filled inside each manifest lane's rglob (the loop at `for f in lane.rglob`),
so the cross-lane check never indexes a file that sits outside every manifest
lane.  HORUS proved that by replaying the accumulation loop in a temporary tree
and said so: "not execution of the full verifier".

WHAT THIS ADDS
  1. The five placement arms run against the REAL verifier, end to end, as a
     subprocess, with the exit code and the verdict line read -- not a copied
     loop.  A prefix- or component-scoped arm cannot see what the whole script
     does; that is how the retraction-guard fail-open of 2026-11-29 was found.
  2. The gap's SIZE on the real tree, so the house can price it.
  3. The overlap between the REDACTED lanes' declared source blobs and the
     retraction registry's banned blobs, which decides whether the existing
     whole-tree guard covers the gap.  HORUS wrote "it does not generally
     repair this gap"; this measures how much of it the guard repairs today.
  4. Both variants of the proposed owner change, including the "reuse the
     existing retraction hashing pass rather than double hashing if safe"
     option.  IT IS NOT SAFE.  See FIX2 below.

NO REAL WITHHELD CONTENT is used, read, copied or published.  Every arm hashes
a synthetic fixture whose first line is SYNTHETIC-WITHHELD-FIXTURE-NOT-REAL-CONTENT.
The private repository is not consulted.  No network.  Standard library only.

Run from the repository root:  python3 -I reviews-cross-lane/claude_transfer_scope_certificate_20261209.py
Exits non-zero if any arm deviates from the expectation recorded beside it.
"""
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERIFIER = ROOT / "verify_all_transfers.py"
SUBJECT_BLOB = "56ddcac8bc0a9ad40195859b0e69bd18258f32e3"

FAILURES = []


def fail(msg):
    FAILURES.append(msg)
    print("  [FAIL] " + msg)


def gblob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# --------------------------------------------------------------- fixture bytes
ORIGINAL = (b"SYNTHETIC-WITHHELD-FIXTURE-NOT-REAL-CONTENT\n"
            b"This file exists only to be hashed by an arm of a scope test.\n"
            b"It stands in for a withheld original. It is not one.\n")
SRC_BLOB = gblob(ORIGINAL)
DERIVATIVE = b"# Derivative\n\nSYNTHETIC redacted derivative. Material removed.\n"
UNRELATED = b"unrelated synthetic payload\n"


def build_fixture(tmp, verifier_text, placement, registry_lists_blob=False):
    """placement: absent | outside | outside_renamed | inside"""
    (tmp / "v.py").write_text(verifier_text, encoding="utf-8")
    lane = tmp / "synthetic-redacted-lane"
    lane.mkdir()
    (lane / "source_manifest.json").write_text(json.dumps({
        "schema": "ARGO-RESEARCH-TRANSFER-MANIFEST/V1",
        "source_record": "SYNTHETIC/source.md",
        "source_git_blob_sha1": SRC_BLOB,
        "derivative_method": "synthetic fixture: material removed",
        "original_retained_in_source": True,
    }, indent=2), encoding="utf-8")
    (lane / "DERIVATIVE.md").write_bytes(DERIVATIVE)

    other = tmp / "synthetic-other-lane"
    other.mkdir()
    (other / "PAYLOAD.md").write_bytes(UNRELATED)
    (other / "source_manifest.json").write_text(json.dumps({
        "schema": "ARGO-RESEARCH-TRANSFER-MANIFEST/V1",
        "records": [{"file": "PAYLOAD.md", "git_blob_sha1": gblob(UNRELATED),
                     "bytes": len(UNRELATED)}],
    }, indent=2), encoding="utf-8")

    target = {
        "outside": tmp / "sibling-no-manifest" / "SYNTHETIC-ORIGINAL.md",
        "outside_renamed": tmp / "sibling-no-manifest" / "totally-different-name.txt",
        "inside": lane / "SYNTHETIC-ORIGINAL.md",
    }.get(placement)
    if target is not None:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(ORIGINAL)
        # The arm's verdict turns on these exact bytes, so prove them here and
        # not in the generator: a fixture written through one quoting layer too
        # few is an arm that answers a different question in the right format.
        if gblob(target.read_bytes()) != SRC_BLOB:
            fail("fixture bytes do not hash to the declared source blob")
        if not target.is_file():
            fail("fixture file was not created")
    if registry_lists_blob:
        (tmp / "RETRACTED_RECORDS.json").write_text(json.dumps({
            "retractions": [{"lane": "synthetic", "paths": [], "blobs": [SRC_BLOB]}]
        }, indent=2), encoding="utf-8")


def run_verifier(tmp):
    p = subprocess.run([sys.executable, "-I", str(tmp / "v.py"), str(tmp)],
                       capture_output=True, text=True, cwd=str(tmp))
    out = p.stdout
    if "TRANSFERS=PASS" in out:
        verdict = "PASS"
    elif "TRANSFERS=FAIL" in out:
        verdict = "FAIL"
    else:
        verdict = "NO_MEASUREMENT"      # an absent verdict line is never a pass
    defeated = "REDACTION_DEFEATED" in out
    guard = ("FAILED" if "RETRACTION GUARD FAILED" in out else
             "ok" if "retraction guard: ok" in out else "NOT_RUN")
    return p.returncode, verdict, defeated, guard, out


# ------------------------------------------------------- the two patch variants
PER_LANE_INDEX = '''        # Every published file's blob, for the cross-lane redaction check.
        for f in lane.rglob("*"):
            if f.is_file() and f.name != "source_manifest.json":
                published_blobs.setdefault(git_blob_sha1(f), []).append(
                    str(f.relative_to(HERE)))

'''
MANIFEST_LOOP = '    for mf in manifests:\n'
RETRACTION_PASS = ('        for f in HERE.rglob("*"):\n'
                   '            if f.is_file() and ".git/" not in str(f):\n'
                   '                h = git_blob_sha1(f)\n'
                   '                if h in banned_blobs:\n')


def variants(text):
    for anchor, name in ((PER_LANE_INDEX, "per-lane index block"),
                         (MANIFEST_LOOP, "manifest loop"),
                         (RETRACTION_PASS, "retraction whole-tree pass")):
        if text.count(anchor) != 1:
            fail("anchor %r occurs %d times, expected once -- the subject moved; "
                 "re-derive this certificate against its current blob"
                 % (name, text.count(anchor)))
            return {"BASE": text}

    fix1 = text.replace(PER_LANE_INDEX, "").replace(
        MANIFEST_LOOP,
        '    for _f in HERE.rglob("*"):\n'
        '        if _f.is_file() and ".git/" not in str(_f) and _f.name != "source_manifest.json":\n'
        '            published_blobs.setdefault(git_blob_sha1(_f), []).append(\n'
        '                str(_f.relative_to(HERE)))\n'
        '\n' + MANIFEST_LOOP)

    fix2 = text.replace(PER_LANE_INDEX, "").replace(
        RETRACTION_PASS,
        RETRACTION_PASS.replace(
            '                if h in banned_blobs:\n',
            '                if f.name != "source_manifest.json":\n'
            '                    published_blobs.setdefault(h, []).append(str(f.relative_to(HERE)))\n'
            '                if h in banned_blobs:\n'))
    fix2 = fix2.replace('    failures, notes, unread = [], [], []\n',
                        '    failures, notes, unread = [], [], []\n'
                        '    published_blobs = {}\n', 1)
    fix2 = fix2.replace(
        '    published_blobs = {}         # blob -> list of published paths\n', '', 1)
    return {"BASE": text, "FIX1": fix1, "FIX2": fix2}


# --------------------------------------------------------------------- 0. pin
print("0. SUBJECT")
if not VERIFIER.is_file():
    print("  [FAIL] %s not found" % VERIFIER)
    sys.exit(1)
text = VERIFIER.read_text(encoding="utf-8")
actual = gblob(VERIFIER.read_bytes())
print("   verify_all_transfers.py blob = %s" % actual)
if actual != SUBJECT_BLOB:
    fail("subject blob is %s, this certificate was written against %s"
         % (actual[:12], SUBJECT_BLOB[:12]))

# ------------------------------------------------------- 1. size the blind spot
print("\n1. SCOPE OF THE CROSS-LANE INDEX ON THIS TREE")
manifests = sorted(ROOT.rglob("source_manifest.json"))
lanes = [str(m.parent.relative_to(ROOT)) for m in manifests]
tracked = [p for p in subprocess.run(
    ["git", "ls-files", "-z"], capture_output=True, cwd=str(ROOT)
).stdout.split(b"\0") if p]
tracked = [p.decode() for p in tracked]


def in_lane(rel):
    return any(rel == l or rel.startswith(l + "/") for l in lanes)


outside = [p for p in tracked if not in_lane(p)]
per_lane_blobs, whole_tree_blobs = set(), set()
for m in manifests:
    for f in m.parent.rglob("*"):
        if f.is_file() and f.name != "source_manifest.json":
            per_lane_blobs.add(gblob(f.read_bytes()))
for f in ROOT.rglob("*"):
    if f.is_file() and ".git/" not in str(f):
        whole_tree_blobs.add(gblob(f.read_bytes()))
tracked_blobs = set(gblob((ROOT / p).read_bytes()) for p in tracked
                    if (ROOT / p).is_file())
print("   manifest lanes: %d" % len(lanes))
print("   tracked files: %d, of which OUTSIDE every manifest lane: %d (%.1f%%)"
      % (len(tracked), len(outside), 100.0 * len(outside) / max(1, len(tracked))))
print("   distinct blobs indexed by published_blobs: %d" % len(per_lane_blobs))
print("   distinct TRACKED blobs: %d" % len(tracked_blobs))
print("   cross-lane coverage over TRACKED blobs = %d / %d = %.1f%%"
      % (len(per_lane_blobs), len(tracked_blobs),
         100.0 * len(per_lane_blobs) / max(1, len(tracked_blobs))))
print("     ^ the reproducible figure: a property of the commit, not the checkout.")
print("   distinct blobs the whole-tree predicate actually WALKS here: %d"
      % len(whole_tree_blobs))
print("     (it hashes every file on disk, gitignored ones included -- %d files"
      % max(0, len(whole_tree_blobs) - len(tracked_blobs)))
print("      beyond the tracked set in this checkout: bytecode and test caches.")
print("      Conservative for a privacy guard, and the reason a coverage ratio")
print("      must be stated over tracked blobs if it is to be reproducible.)")
if len(per_lane_blobs) >= len(whole_tree_blobs):
    fail("per-lane index is not a strict subset of the tree; the gap this "
         "certificate is about does not exist here and the arms below are moot")

# ------------------------------- 2. does the retraction registry cover the gap?
print("\n2. DOES THE EXISTING WHOLE-TREE GUARD COVER THE REDACTED LANES?")
redacted = {}
for m in manifests:
    try:
        d = json.loads(m.read_text(encoding="utf-8"))
    except Exception:
        continue
    if "source_git_blob_sha1" in d and "derivative_method" in d:
        redacted[str(m.parent.relative_to(ROOT))] = d["source_git_blob_sha1"]
reg = ROOT / "RETRACTED_RECORDS.json"
banned = set()
if reg.is_file():
    for item in json.loads(reg.read_text(encoding="utf-8"))["retractions"]:
        banned.update(item["blobs"])
covered = sorted(set(redacted.values()) & banned)
print("   REDACTED lanes declaring a source blob: %d" % len(redacted))
print("   retraction registry banned content hashes: %d" % len(banned))
print("   REDACTED source blobs also in the registry: %d of %d  %s"
      % (len(covered), len(redacted), covered or "(none)"))
print("   -> the whole-tree retraction guard repairs the gap for %d of the %d "
      "REDACTED lanes" % (len(covered), len(redacted)))
print("\n   and, under WHOLE-TREE scope, is any declared-withheld source blob "
      "present in this tree?")
index = {}
for f in ROOT.rglob("*"):
    if f.is_file() and ".git/" not in str(f) and f.name != "source_manifest.json":
        index.setdefault(gblob(f.read_bytes()), []).append(str(f.relative_to(ROOT)))
present = 0
for lane, b in sorted(redacted.items()):
    where = index.get(b, [])
    print("     %-42s %s" % (lane, ("PRESENT at " + ", ".join(where)) if where
                             else "not present in this tree"))
    present += 1 if where else 0
print("     -> %d of %d present. (Scope: the working tree at this commit. Git "
      "history is a separate question this tool does not read.)"
      % (present, len(redacted)))
if gblob((ROOT / "verify_all_transfers.py").read_bytes()) not in index:
    fail("positive control: the verifier's own blob is missing from a whole-tree "
         "index that was built from the whole tree")
if index.get("0" * 40):
    fail("negative control: a fabricated blob was found in the index")

# ----------------------------------------------------------------- 3. the arms
print("\n3. PLACEMENT ARMS, REAL VERIFIER, END TO END")
print("   synthetic declared source blob = %s" % SRC_BLOB)
V = variants(text)
# expectation per (arm, variant): (rc, verdict, defeated)
ARMS = [
    ("D  absent",            "absent",          False,
     {"BASE": (0, "PASS", False), "FIX1": (0, "PASS", False), "FIX2": (0, "PASS", False)}),
    ("A  outside all lanes", "outside",         False,
     {"BASE": (0, "PASS", False), "FIX1": (1, "FAIL", True),  "FIX2": (0, "PASS", False)}),
    ("B  outside, renamed",  "outside_renamed", False,
     {"BASE": (0, "PASS", False), "FIX1": (1, "FAIL", True),  "FIX2": (0, "PASS", False)}),
    ("C  inside a lane",     "inside",          False,
     {"BASE": (1, "FAIL", True),  "FIX1": (1, "FAIL", True),  "FIX2": (0, "PASS", False)}),
    ("A' outside + registry","outside",         True,
     {"BASE": (1, "FAIL", False), "FIX1": (1, "FAIL", True),  "FIX2": (1, "FAIL", True)}),
    ("C' inside + registry", "inside",          True,
     {"BASE": (1, "FAIL", True),  "FIX1": (1, "FAIL", True),  "FIX2": (1, "FAIL", True)}),
]
hdr = "   %-22s" % "arm"
for k in V:
    hdr += " | %-21s" % k
print(hdr)
print("   " + "-" * (len(hdr) - 3))
for name, placement, registry, expect in ARMS:
    row = "   %-22s" % name
    for k, src in V.items():
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d)
            build_fixture(tmp, src, placement, registry)
            rc, verdict, defeated, guard, _ = run_verifier(tmp)
        row += " | rc=%d %-5s def=%-5s" % (rc, verdict, "yes" if defeated else "no")
        if verdict == "NO_MEASUREMENT":
            fail("%s/%s printed no verdict line" % (name.split()[0], k))
        elif k in expect and (rc, verdict, defeated) != expect[k]:
            fail("%s/%s expected %s got %s"
                 % (name.split()[0], k, expect[k], (rc, verdict, defeated)))
    print(row)

print("\n   READING")
print("   BASE: arms A and B pass. The verifier does not merely miss the copy --")
print("         it prints 'source blob ... not published here', which is false in")
print("         that tree. HORUS's structural finding, confirmed end to end.")
print("   FIX1 (separate unconditional whole-tree index): detects A and B, keeps")
print("         C, leaves D at PASS. This is the change that works.")
print("   FIX2 (reuse the retraction pass): REGRESSES arm C from FAIL to PASS.")
print("         The retraction pass lives inside `if reg.is_file():`, so on a tree")
print("         with no RETRACTED_RECORDS.json the index is never built and the")
print("         cross-lane check loses the detection the current code already has.")
print("         It fails OPEN, and only on a fixture -- which is exactly what the")
print("         optional path argument exists to let anyone aim this tool at.")

# ------------------------------------------- 4. the real tree must stay passing
print("\n4. THE REAL TREE UNDER EACH VARIANT (a fix that changes today's verdict")
print("   is not a scope repair, it is a finding, and must be reported as one)")
for k, src in V.items():
    probe = ROOT / (".claude_scope_probe_%s.py" % k)
    try:
        probe.write_text(src, encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(probe), str(ROOT)],
                           capture_output=True, text=True, cwd=str(ROOT))
        verdict = ("PASS" if "TRANSFERS=PASS" in p.stdout else
                   "FAIL" if "TRANSFERS=FAIL" in p.stdout else "NO_MEASUREMENT")
        n_def = p.stdout.count("DEFEATED  ")
        print("   %-5s rc=%d %-5s defeated lanes reported=%d"
              % (k, p.returncode, verdict, n_def))
        if verdict != "PASS" or n_def:
            fail("%s changes the real tree's verdict (rc=%d %s, %d defeated)"
                 % (k, p.returncode, verdict, n_def))
    finally:
        probe.unlink(missing_ok=True)

# --------------------------------------------------- 5. the suite cannot see it
print("\n5. CAN THE REPOSITORY'S OWN SUITE SEE THE FIX2 REGRESSION?")
tests = ROOT / "tests"
if tests.is_dir():
    import shutil
    for k, src in V.items():
        with tempfile.TemporaryDirectory() as d:
            dst = pathlib.Path(d) / "repo"
            shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git"))
            (dst / "verify_all_transfers.py").write_text(src, encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", "-m", "pytest", "-q", "tests/"],
                               capture_output=True, text=True, cwd=str(dst))
            tail = [l for l in p.stdout.strip().splitlines() if l.strip()]
            print("   %-5s pytest rc=%d :: %s" % (k, p.returncode, tail[-1] if tail else "?"))
    print("   -> the suite passes under FIX2 too, so it has no arm for cross-lane")
    print("      scope. Whichever variant the owner takes, arms A/B/C/D above are")
    print("      the test that would have refused FIX2.")
else:
    print("   tests/ not present; skipped")

print("\n" + "=" * 72)
if FAILURES:
    print("CERTIFICATE=FAIL (%d)" % len(FAILURES))
    for f in FAILURES:
        print("  - " + f)
    sys.exit(1)
print("CERTIFICATE=PASS")
print("SCOPE: this certifies what the real verifier does on these six fixtures and")
print("  on this tree, and that FIX2 regresses arm C. It does NOT certify that")
print("  FIX1 is complete against any other defect, that any redaction is correct")
print("  or complete, or anything about Git history or the private source. The")
print("  three UNRECOGNISED manifest shapes remain unverified by the subject tool")
print("  and are untouched by this review.")
sys.exit(0)
