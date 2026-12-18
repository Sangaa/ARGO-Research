"""CLAUDE cross-test, family I: mutation coverage of HORUS's
tools/experience_transfer_check.py against tests/experience_transfer_check_R01.py.

Same contract as the family-F probe: exact single-occurrence anchors, a copied
tree per arm, and a skip (exit 2) if any anchor fails to apply.
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
REL = "tools/experience_transfer_check.py"
SUITE = "tests/experience_transfer_check_R01.py"

M = [
 ("E01 source card blob/id binding not checked",
  'require(sha == source["blob"] and card["id"] == cid, "source binding mismatch")',
  'require(True, "source binding mismatch")'),
 ("E02 consuming artifact blob not checked",
  'require(artsha == artifact["blob"], "artifact blob mismatch")',
  'require(True, "artifact blob mismatch")'),
 ("E03 git blob identity recomputation dropped",
  'require(hashlib.sha1(b"blob %d\\0" % len(data) + data).hexdigest() == sha,\n            "blob identity mismatch")',
  'require(True,\n            "blob identity mismatch")'),
 ("E04 unknown reuse stage accepted",
  'require(stage in ("RETRIEVED", "APPLIED_REPORTED", "OUTCOME_EVIDENCED",\n                      "INDEPENDENTLY_VALIDATED"), "unknown reuse stage")',
  'require(True, "unknown reuse stage")'),
 ("E05 unknown outcome accepted",
  'require(outcome in ("NOT_APPLIED", "UNKNOWN", "SUCCESS", "FAILURE", "MIXED"),\n            "unknown outcome")',
  'require(True,\n            "unknown outcome")'),
 ("E06 RETRIEVED may carry an artifact and an applied outcome",
  'require(outcome == "NOT_APPLIED" and not record.get("artifact"),\n                "retrieval is not an applied outcome")',
  'require(True,\n                "retrieval is not an applied outcome")'),
 ("E07 consuming artifact record need not equal the claimed record",
  'require(isinstance(payload, dict) and payload == record["artifact_record"],\n            "consuming artifact record mismatch")',
  'require(True,\n            "consuming artifact record mismatch")'),
 ("E08 per-field artifact binding dropped",
  'require(key in payload and payload[key] == record[key], "unbound artifact field: " + key)',
  'require(True, "unbound artifact field: " + key)'),
 ("E09 result evidence may be the same artifact as the application",
  'require((evidence["revision"], evidence["path"]) !=\n                (artifact["revision"], artifact["path"]), "result must be a distinct artifact")',
  'require(True, "result must be a distinct artifact")'),
 ("E10 INDEPENDENTLY_VALIDATED needs no review reference",
  'require(text(payload.get("independent_review_ref")), "missing reported review reference")',
  'require(True, "missing reported review reference")'),
 ("E11 tool emits an independent-validation pass",
  'out["status"] = "INDEPENDENT_REVIEW_REPORTED_NOT_VERIFIED"',
  'out["status"] = "INDEPENDENTLY_VALIDATED"'),
 ("E12 result evidence need not be bound in the artifact",
  'require(payload.get("result_evidence") == evidence, "unbound result evidence")',
  'require(True, "unbound result evidence")'),
 ("E13 reuse context (consumer/problem/limitations) not required",
  'require(text(record.get("consumer")) and text(record.get("target_problem"))\n            and text(record.get("limitations")), "missing reuse context")',
  'require(True, "missing reuse context")'),
 ("E14 result evidence blob not checked",
  'require(evsha == evidence["blob"], "result evidence blob mismatch")',
  'require(True, "result evidence blob mismatch")'),
 ("E15 ls-tree may match more or fewer than one file",
  'require(len(entries) == 1, "missing exact file")',
  'require(True, "missing exact file")'),
 ("E16 application needs no changed action",
  'require(text(record.get("changed_action")) and outcome != "NOT_APPLIED",\n            "application requires a changed action")',
  'require(True,\n            "application requires a changed action")'),
 ("E17 UNVERIFIED exits 0 instead of 2",
  '        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(e)}))\n        return 2',
  '        print(json.dumps({"status": "UNVERIFIED", "authority": "NONE", "error": str(e)}))\n        return 0'),
 ("E18 path traversal / absolute path accepted",
  'require(text(path) and not path.startswith("/") and\n            all(p not in ("", ".", "..") for p in path.split("/")), "invalid path")',
  'require(True, "invalid path")'),
 ("E19 revision need not be a full commit OID",
  'require(isinstance(revision, str) and OID.fullmatch(revision), "full commit OID required")',
  'require(True, "full commit OID required")'),
 ("E20 tree entry mode/kind/name not checked",
  'require(name.decode("utf-8") == path and kind == "blob" and\n            mode in ("100644", "100755"), "not an exact regular file")',
  'require(True, "not an exact regular file")'),
]

def run(repo):
    p = subprocess.run([sys.executable, "-I", "-B", str(repo / SUITE)],
                       capture_output=True, text=True, timeout=600, cwd=str(repo))
    return p.returncode

def main():
    src = (REPO / REL).read_text()
    base = run(REPO)
    print(f"BASELINE {SUITE} -> exit={base}")
    if base != 0:
        print("UNVERIFIED: baseline is not green"); return 2
    killed, alive, skipped = [], [], []
    for lab, old, new in M:
        n = src.count(old)
        if n != 1:
            skipped.append((lab, n)); print(f"[SKIP ] {lab} -- anchor occurs {n} times"); continue
        with tempfile.TemporaryDirectory() as td:
            w = Path(td) / "L"
            shutil.copytree(REPO, w, symlinks=True)
            mut = src.replace(old, new, 1)
            assert mut != src
            (w / REL).write_text(mut)
            rc = run(w)
        (killed if rc else alive).append(lab)
        print(f"[{'KILL ' if rc else 'ALIVE'}] {lab} -- exit={rc}")
    print(f"\napplied={len(killed)+len(alive)} killed={len(killed)} survived={len(alive)} skipped={len(skipped)}")
    for lab in alive: print(f"  SURVIVOR {lab}")
    for lab, n in skipped: print(f"  SKIPPED {lab} (anchor x{n})")
    return 2 if skipped else 0

sys.exit(main())
