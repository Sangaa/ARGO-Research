"""Disable each guard of use.py alone in a copy of the repository and run its suite. usage: python3 -I -B guard_arms.py
exit 0: control green and every arm red by a named test, on its own assertion or on use.py's own refusal (a ValueError
where the test expects none); 1 otherwise. Any other exception is a broken arm and not a caught one."""
import platform, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ARMS = {
    "a record opened twice": ("if path.exists():", "if False:"),
    "a closed record": ('if "closed" in rec:', "if False:"),
    "an empty plan": ("if not isinstance(value, str) or not value.strip():", "if False:"),
    "a card that differs on replay": ('if got != s["card"]:', "if False:"),
    "a trail that differs on replay": ("if again != t:", "if False:"),
    "an opening that differs": ('if rec["opening_sha256"] != opening_sha256(rec):', "if False:"),
    "the plan inside the fingerprint": ('rec["plan_before"], t["need"]', 't["need"]'),
    "no_code replayed before the questions": ('if t["no_code"] is not None:', "if False:"),
    "an idea that is eligible or unknown": ("if c not in texts or c in L.ELIGIBLE_IDS:", "if False:"),
    "an effect with no card behind it": ('if a.effect != "NO_HELP" and', "if False and"),
    "the pinned Library commit": ("E.LIB_SHA = library_sha", 'E.LIB_SHA = "HEAD"'),
}


def suite(root):
    r = subprocess.run([sys.executable, "-B", "tests/test_engine_in_use.py"], cwd=root, capture_output=True, text=True)
    return r.returncode, re.findall(r"^FAIL: (\w+)", r.stderr, re.M), re.findall(r"^ERROR: (\w+)", r.stderr, re.M), re.findall(r"^Ran .*", r.stderr, re.M), re.findall(r"^(?!AssertionError)(\w+(?:Error|Exception): .*)", r.stderr, re.M)


print("python", platform.python_version(), "| use.py blob", subprocess.run(["git", "hash-object", str(ROOT / "engine-in-use/use.py")], capture_output=True, text=True).stdout.strip(),
      "| suite blob", subprocess.run(["git", "hash-object", str(ROOT / "tests/test_engine_in_use.py")], capture_output=True, text=True).stdout.strip())
with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / "r"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    target = copy / "engine-in-use/use.py"
    text = target.read_text(encoding="utf-8")
    rc, fails, errors, ran, _ = suite(copy)
    ok = rc == 0
    print("CONTROL exit", rc, ran, fails + errors)
    for name, (old, new) in ARMS.items():
        if text.count(old) != 1:
            print("NOT RUN", name); ok = False; continue
        target.write_text(text.replace(old, new), encoding="utf-8")
        rc, fails, errors, _, raised = suite(copy)
        ok = ok and rc != 0 and bool(fails or errors) and (not errors or all(m.startswith("ValueError: ") for m in raised))
        print("exit", rc, "|", name, "| FAIL", fails, "| ERROR", errors, *(raised if errors else []))
        target.write_text(text, encoding="utf-8")
print("RESULT=" + ("ALL_RED_CONTROL_GREEN" if ok else "NOT_PROVEN"))
sys.exit(not ok)
