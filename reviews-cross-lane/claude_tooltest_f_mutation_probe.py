"""CLAUDE cross-test, family F: mutation coverage of THOTH's claim_check_detection.py
against the test files THOTH ships for it.

Each mutation is an exact single-occurrence source replacement on a scratch copy of
the tool. A mutation that leaves every shipped test green is a guard the suite does
not pin -- but only once the mutation is shown to be NOT inert, which arm 2 does
separately for every survivor.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
TOOL = REPO / "tools" / "claim_check_detection.py"
SUITES = [REPO / "tests" / "test_claim_check_detection.py",
          REPO / "tests" / "test_claim_check_detection_scope_notes.py"]

MUTATIONS = [
 ("M01 duplicates no longer invalidate",
  "if self.unexpected or self.duplicates or any(r.invalid for r in self.regions):",
  "if self.unexpected or any(r.invalid for r in self.regions):"),
 ("M02 unexpected keys no longer invalidate",
  "if self.unexpected or self.duplicates or any(r.invalid for r in self.regions):",
  "if self.duplicates or any(r.invalid for r in self.regions):"),
 ("M03 non-bool observations no longer invalidate",
  "if self.unexpected or self.duplicates or any(r.invalid for r in self.regions):",
  "if self.unexpected or self.duplicates:"),
 ("M04 false positives no longer fail",
  "if any(r.fp or r.fn for r in self.regions):",
  "if any(r.fn for r in self.regions):"),
 ("M05 false negatives no longer fail",
  "if any(r.fp or r.fn for r in self.regions):",
  "if any(r.fp for r in self.regions):"),
 ("M06 infeasible plan no longer reported",
  "if any(not r.declared_support_ok for r in self.regions):",
  "if False:"),
 ("M07 missing observations no longer incomplete",
  "if any(r.missing or not r.support_ok for r in self.regions):",
  "if any(not r.support_ok for r in self.regions):"),
 ("M08 unmet observed-arm minimum no longer incomplete",
  "if any(r.missing or not r.support_ok for r in self.regions):",
  "if any(r.missing for r in self.regions):"),
 ("M09 observed positive arm minimum waived",
  "return (self.observed_positive >= self.min_positive\n                and self.observed_negative >= self.min_negative)",
  "return (True\n                and self.observed_negative >= self.min_negative)"),
 ("M10 declared negative arm minimum waived",
  "return self.positive >= self.min_positive and self.negative >= self.min_negative",
  "return self.positive >= self.min_positive"),
 ("M11 non-bool expected label accepted",
  '            if type(c.expected) is not bool:\n                raise TypeError("expected label must be bool")',
  '            if False:\n                raise TypeError("expected label must be bool")'),
 ("M12 non-bool observation counted as truthy, not invalid",
  "                elif type(seen[c.key]) is not bool:\n                    invalid += 1",
  "                elif False:\n                    invalid += 1"),
 ("M13 duplicate case key accepted",
  '            if type(c.key) is not str or not c.key.strip() or c.key in keys:\n                raise ValueError("empty or duplicate case key")',
  '            if type(c.key) is not str or not c.key.strip():\n                raise ValueError("empty or duplicate case key")'),
 ("M14 duplicate requirement region accepted",
  '            if type(r.region) is not str or not r.region.strip() or r.region in regions:',
  '            if type(r.region) is not str or not r.region.strip():'),
 ("M15 region requiring neither arm accepted",
  '            if r.min_positive + r.min_negative == 0:\n                raise ValueError("at least one arm must be required per region")',
  '            if False:\n                raise ValueError("at least one arm must be required per region")'),
 ("M16 plan with no regions accepted",
  '        if not regions:\n            raise ValueError("no required regions")',
  '        if False:\n            raise ValueError("no required regions")'),
 ("M17 exit code always success",
  'return 0 if self.status == "PASS_DECLARED_FIXTURES" else 1',
  'return 0'),
 ("M18 record_in always records a pass",
  'return checker.check(f"{name} [finite fixtures: {status}]",\n                             status == "PASS_DECLARED_FIXTURES", detail=detail)',
  'return checker.check(f"{name} [finite fixtures: {status}]",\n                             True, detail=detail)'),
 ("M19 duplicate observation keys not recorded",
  "            if key in seen:\n                duplicates.add(key)\n            else:\n                seen[key] = value",
  "            if key in seen:\n                pass\n            else:\n                seen[key] = value"),
 ("M20 unexpected observation keys not recorded",
  "            if key not in expected_keys:\n                unexpected.add(key)",
  "            if False:\n                unexpected.add(key)"),
 ("M21 case outside declared regions accepted",
  '            if type(c.region) is not str or c.region not in regions:\n                raise ValueError("case outside declared regions")',
  '            if False:\n                raise ValueError("case outside declared regions")'),
 ("M22 observed negative arm minimum waived",
  "                and self.observed_negative >= self.min_negative)",
  "                and True)"),
]

def run_suites(repo):
    worst, lines = 0, []
    for s in SUITES:
        p = subprocess.run([sys.executable, "-I", "-B", str(repo / "tests" / s.name)],
                           capture_output=True, text=True, timeout=180, cwd=str(repo))
        worst = max(worst, 1 if p.returncode else 0)
        lines.append(f"{s.name}:{p.returncode}")
    return worst, " ".join(lines)

def main():
    src = TOOL.read_text()
    base_rc, base_detail = run_suites(REPO)
    print(f"BASELINE unmutated suites -> {base_detail}")
    if base_rc != 0:
        print("UNVERIFIED: baseline suite is not green; mutation coverage is unreadable")
        return 2
    killed, survived, inapplicable = [], [], []
    for label, old, new in MUTATIONS:
        n = src.count(old)
        if n != 1:
            inapplicable.append((label, f"anchor occurs {n} times, not 1"))
            print(f"[SKIP ] {label} -- anchor occurs {n} times")
            continue
        with tempfile.TemporaryDirectory() as td:
            w = Path(td) / "R"
            shutil.copytree(REPO, w, symlinks=True,
                            ignore=shutil.ignore_patterns(".git"))
            mutated = src.replace(old, new, 1)
            assert mutated != src, "replacement produced identical text"
            (w / "tools" / "claim_check_detection.py").write_text(mutated)
            rc, detail = run_suites(w)
        if rc:
            killed.append(label)
            print(f"[KILL ] {label} -- {detail}")
        else:
            survived.append(label)
            print(f"[ALIVE] {label} -- {detail}")
    print()
    print(f"applied={len(killed)+len(survived)} killed={len(killed)} "
          f"survived={len(survived)} skipped={len(inapplicable)}")
    for lab, why in inapplicable:
        print(f"  SKIPPED {lab}: {why}")
    for lab in survived:
        print(f"  SURVIVOR {lab}")
    if inapplicable:
        print("UNVERIFIED: at least one mutation anchor did not apply")
        return 2
    return 0

sys.exit(main())
