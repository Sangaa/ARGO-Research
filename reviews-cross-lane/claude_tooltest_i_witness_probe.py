"""Arm 2 for family I: for each surviving mutation of HORUS's
experience_transfer_check.py, build the record the guard is supposed to catch and
run BOTH the original tool and the mutated tool over it.

WITNESS            original rejects (exit 2) and mutated accepts (exit 0)
                   -> the guard is load-bearing and the shipped suite does not pin it
MASKED             both executions REJECT -> another guard already catches it; not a gap
INERT              both executions ACCEPT -> the arm exercised nothing; never a verdict
NO_WITNESS         no input found that the guard alone decides
Every mutation anchor is asserted to occur exactly once before it is applied, so a
silent no-op cannot be reported as a gap.
"""
import copy, json, shutil, subprocess, sys, tempfile
from pathlib import Path

LIB = Path(sys.argv[1]).resolve()
REL = "tools/experience_transfer_check.py"
SRC = (LIB / REL).read_text()

MUT = {
 "E01": ('require(sha == source["blob"] and card["id"] == cid, "source binding mismatch")',
         'require(True, "source binding mismatch")'),
 "E02": ('require(artsha == artifact["blob"], "artifact blob mismatch")',
         'require(True, "artifact blob mismatch")'),
 "E04": ('require(stage in ("RETRIEVED", "APPLIED_REPORTED", "OUTCOME_EVIDENCED",\n                      "INDEPENDENTLY_VALIDATED"), "unknown reuse stage")',
         'require(True, "unknown reuse stage")'),
 "E05": ('require(outcome in ("NOT_APPLIED", "UNKNOWN", "SUCCESS", "FAILURE", "MIXED"),\n            "unknown outcome")',
         'require(True,\n            "unknown outcome")'),
 "E07": ('require(isinstance(payload, dict) and payload == record["artifact_record"],\n            "consuming artifact record mismatch")',
         'require(True,\n            "consuming artifact record mismatch")'),
 "E09": ('require((evidence["revision"], evidence["path"]) !=\n                (artifact["revision"], artifact["path"]), "result must be a distinct artifact")',
         'require(True, "result must be a distinct artifact")'),
 "E10": ('require(text(payload.get("independent_review_ref")), "missing reported review reference")',
         'require(True, "missing reported review reference")'),
 "E12": ('require(payload.get("result_evidence") == evidence, "unbound result evidence")',
         'require(True, "unbound result evidence")'),
 "E13": ('require(text(record.get("consumer")) and text(record.get("target_problem"))\n            and text(record.get("limitations")), "missing reuse context")',
         'require(True, "missing reuse context")'),
 "E14": ('require(evsha == evidence["blob"], "result evidence blob mismatch")',
         'require(True, "result evidence blob mismatch")'),
 "E15": ('require(len(entries) == 1, "missing exact file")',
         'require(True, "missing exact file")'),
 "E16": ('require(text(record.get("changed_action")) and outcome != "NOT_APPLIED",\n            "application requires a changed action")',
         'require(True,\n            "application requires a changed action")'),
 "E18": ('require(text(path) and not path.startswith("/") and\n            all(p not in ("", ".", "..") for p in path.split("/")), "invalid path")',
         'require(True, "invalid path")'),
 "E19": ('require(isinstance(revision, str) and OID.fullmatch(revision), "full commit OID required")',
         'require(True, "full commit OID required")'),
 "E20": ('require(name.decode("utf-8") == path and kind == "blob" and\n            mode in ("100644", "100755"), "not an exact regular file")',
         'require(True, "not an exact regular file")'),
}

TOOLS = {"ORIGINAL": None}
for k, (old, new) in MUT.items():
    assert SRC.count(old) == 1, f"{k}: anchor occurs {SRC.count(old)} times, not 1"
    t = Path(tempfile.mkdtemp()) / f"{k}.py"
    body = SRC.replace(old, new, 1)
    assert body != SRC, f"{k}: no-op replacement"
    t.write_text(body)
    TOOLS[k] = t
ORIG = Path(tempfile.mkdtemp()) / "orig.py"
ORIG.write_text(SRC)
TOOLS["ORIGINAL"] = ORIG


class World:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.lib, self.work = self.root / "lib", self.root / "work"
        for r in (self.lib, self.work):
            r.mkdir()
            for a in (("init", "-q"), ("config", "user.name", "F"),
                      ("config", "user.email", "f@example.invalid"),
                      ("config", "commit.gpgsign", "false")):
                self.git(r, *a)
        rev, blob = self.write(self.lib, "cards/source.json", {"id": "source"})
        self.base = {"source_card": {"id": "source", "revision": rev, "blob": blob},
                     "consumer": "fixture", "target_problem": "retry",
                     "status": "RETRIEVED", "outcome": "NOT_APPLIED",
                     "limitations": "synthetic no causal inference"}

    def git(self, repo, *a):
        return subprocess.check_output(["git", "-C", str(repo), *a], text=True,
                                       stderr=subprocess.PIPE).strip()

    def write(self, repo, path, value):
        f = repo / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(value) if not isinstance(value, str) else value,
                     encoding="utf-8")
        self.git(repo, "add", "-A"); self.git(repo, "commit", "-qm", "f", "--allow-empty")
        return self.git(repo, "rev-parse", "HEAD"), self.git(repo, "rev-parse", "HEAD:" + path)

    def applied(self, stage="APPLIED_REPORTED", outcome="UNKNOWN", drop=(), payload_edit=None):
        r = copy.deepcopy(self.base)
        r.update(status=stage, outcome=outcome, changed_action="use alternate method")
        if stage in ("OUTCOME_EVIDENCED", "INDEPENDENTLY_VALIDATED"):
            rev, blob = self.write(self.work, "result.json", {"exit": 0})
            r["result_evidence"] = dict(revision=rev, blob=blob, path="result.json")
        for k in drop:
            r.pop(k, None)
        payload = copy.deepcopy(r)
        if stage == "INDEPENDENTLY_VALIDATED":
            payload["independent_review_ref"] = "reported-review"
        if payload_edit:
            payload_edit(payload)
        rev, blob = self.write(self.work, "reuse.json", payload)
        r.update(artifact=dict(revision=rev, blob=blob, path="reuse.json"),
                 artifact_record=payload)
        return r

    def run(self, tool, record):
        f = self.root / "record.json"
        f.write_text(json.dumps(record), encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(tool), str(f),
                            "--library", str(self.lib), "--work", str(self.work)],
                           capture_output=True, text=True, timeout=120)
        try:
            st = json.loads(p.stdout).get("status", "?")
        except Exception:
            st = "CRASH"
        return p.returncode, st


FAKE = "a" * 40

def b_E01(w):
    r = copy.deepcopy(w.base); r["source_card"]["blob"] = FAKE; return r
def b_E02(w):
    r = w.applied(); r["artifact"]["blob"] = FAKE; return r
def b_E04(w):
    return w.applied(stage="PEER_BLESSED")
def b_E05(w):
    return w.applied(outcome="GREAT")
def b_E07(w):
    r = w.applied(); r["artifact_record"] = dict(r["artifact_record"], consumer="someone else"); return r
def b_E09(w):
    r = w.applied(stage="OUTCOME_EVIDENCED", outcome="SUCCESS")
    ev = dict(r["artifact"])
    r["result_evidence"] = ev
    r2 = w.applied(stage="OUTCOME_EVIDENCED", outcome="SUCCESS",
                   payload_edit=lambda p: p.update(result_evidence=None))
    # rebuild so payload carries result_evidence == artifact self-reference
    r3 = copy.deepcopy(r2)
    art = r3["artifact"]
    r3["result_evidence"] = dict(revision=art["revision"], blob=art["blob"], path=art["path"])
    pay = copy.deepcopy(r3["artifact_record"]); pay["result_evidence"] = r3["result_evidence"]
    rev, blob = w.write(w.work, "reuse.json", pay)
    r3["artifact"] = dict(revision=rev, blob=blob, path="reuse.json")
    r3["result_evidence"] = dict(revision=rev, blob=blob, path="reuse.json")
    pay["result_evidence"] = r3["result_evidence"]
    rev, blob = w.write(w.work, "reuse.json", pay)
    r3["artifact"] = dict(revision=rev, blob=blob, path="reuse.json")
    r3["artifact_record"] = pay
    return r3
def b_E10(w):
    return w.applied(stage="INDEPENDENTLY_VALIDATED", outcome="SUCCESS",
                     payload_edit=lambda p: p.pop("independent_review_ref", None))
def b_E12(w):
    return w.applied(stage="OUTCOME_EVIDENCED", outcome="SUCCESS",
                     payload_edit=lambda p: p.pop("result_evidence", None))
def b_E13(w):
    r = copy.deepcopy(w.base); r.pop("limitations"); return r
def b_E14(w):
    r = w.applied(stage="OUTCOME_EVIDENCED", outcome="SUCCESS")
    r["result_evidence"]["blob"] = FAKE
    pay = copy.deepcopy(r["artifact_record"]); pay["result_evidence"] = r["result_evidence"]
    rev, blob = w.write(w.work, "reuse.json", pay)
    r["artifact"] = dict(revision=rev, blob=blob, path="reuse.json")
    r["artifact_record"] = pay
    return r
def b_E15(w):
    r = w.applied(); r["artifact"]["path"] = "no/such/file.json"; return r
def b_E16(w):
    return w.applied(drop=("changed_action",))
def b_E18(w):
    r = w.applied(); r["artifact"]["path"] = "../escape.json"; return r
def b_E19(w):
    r = copy.deepcopy(w.base); r["source_card"]["revision"] = "HEAD"; return r
def b_E20(w):
    # The lookup path is "cards/" + id + ".json", so the symlink has to BE that
    # path or neither execution ever reaches the mode guard. An earlier version of
    # this arm pointed the record at the unchanged regular file and certified a
    # verdict nothing had exercised.
    (w.lib / "cards" / "real.json").write_text(json.dumps({"id": "link"}), encoding="utf-8")
    subprocess.check_call(["ln", "-s", "real.json", str(w.lib / "cards" / "link.json")])
    w.git(w.lib, "add", "-A"); w.git(w.lib, "commit", "-qm", "symlink", "--allow-empty")
    rev = w.git(w.lib, "rev-parse", "HEAD")
    mode = w.git(w.lib, "ls-tree", "HEAD", "cards/link.json")
    assert mode.split()[0] == "120000", f"fixture did not commit a symlink: {mode!r}"
    r = copy.deepcopy(w.base)
    r["source_card"] = {"id": "link", "revision": rev,
                        "blob": w.git(w.lib, "rev-parse", "HEAD:cards/link.json")}
    return r

ARMS = [("E01", "source_card.blob claims a blob the card does not have", b_E01),
        ("E02", "artifact.blob claims a blob the artifact does not have", b_E02),
        ("E04", "reuse stage 'PEER_BLESSED', not in the declared ladder", b_E04),
        ("E05", "outcome 'GREAT', not in the declared set", b_E05),
        ("E07", "artifact_record disagrees with the committed artifact", b_E07),
        ("E10", "INDEPENDENTLY_VALIDATED with no review reference in the artifact", b_E10),
        ("E12", "result evidence absent from the committed artifact", b_E12),
        ("E13", "reuse record with no stated limitations", b_E13),
        ("E14", "result_evidence.blob claims a blob the file does not have", b_E14),
        ("E15", "artifact path that matches no file in the tree", b_E15),
        ("E16", "application reported with no changed action", b_E16),
        ("E18", "artifact path escaping the tree with ..", b_E18),
        ("E19", "source revision given as the mutable ref HEAD", b_E19),
        ("E20", "source path resolving to a symlink, not a regular file", b_E20)]

seen_verdict = {}
print(f"{'arm':5} {'original':24} {'mutated':24} verdict   witness")
print("-" * 110)
tally = {}
for key, desc, build in ARMS:
    w = World()
    rec = build(w)
    rc_o, st_o = w.run(TOOLS["ORIGINAL"], rec)
    rc_m, st_m = w.run(TOOLS[key], rec)
    if rc_o == 2 and rc_m == 0:
        v = "WITNESS"
    elif rc_o == 0 and rc_m == 0:
        # Neither execution refused the record, so the guard decided nothing here
        # and this arm has measured nothing. Never classify that as MASKED.
        v = "INERT"
    elif rc_o == rc_m:
        v = "MASKED"
    else:
        v = "DIFFERS"
    tally[v] = tally.get(v, 0) + 1
    seen_verdict[key] = v
    print(f"{key:5} exit={rc_o} {st_o:<18} exit={rc_m} {st_m:<18} {v:9} {desc}")
print("-" * 110)
print("tally:", tally)

# Certificate. EXPECTED is what CLAUDE measured against
# tools/experience_transfer_check.py blob fbf4f50883e168c846f4cd0805e5d5860d56d65c.
EXPECTED = {"E01": "WITNESS", "E02": "WITNESS", "E04": "WITNESS", "E05": "WITNESS",
            "E07": "WITNESS", "E10": "WITNESS", "E12": "WITNESS", "E13": "WITNESS",
            "E14": "WITNESS", "E19": "WITNESS", "E15": "DIFFERS",
            "E16": "MASKED", "E18": "MASKED", "E20": "MASKED"}
print()
bad = 0
for key, want in EXPECTED.items():
    got = seen_verdict.get(key, "NOT_RUN")
    ok = got == want
    bad += int(not ok)
    print(f"[{'ok  ' if ok else 'FAIL'}] {key}: observed={got} expected={want}")
missing = [k for k in EXPECTED if k not in seen_verdict]
inert = [k for k, v in seen_verdict.items() if v == "INERT"]
print(f"\nTRANSFER_WITNESSES={'PASS' if not bad else 'FAIL'} ({len(EXPECTED) - bad}/{len(EXPECTED)})")
print("SCOPE: for each arm, whether the ORIGINAL tool refuses the record and the "
      "mutant accepts it. A WITNESS is a guard the tool enforces and its shipped "
      "suite does not pin. MASKED means another guard already refuses the record. "
      "This measures the suite's coverage, not the tool's correctness.")
if missing:
    print("UNVERIFIED: arms never ran:", missing)
    sys.exit(2)
if inert:
    print("UNVERIFIED: arms where neither execution refused the record, so nothing "
          "was exercised:", inert)
    sys.exit(2)
sys.exit(1 if bad else 0)
