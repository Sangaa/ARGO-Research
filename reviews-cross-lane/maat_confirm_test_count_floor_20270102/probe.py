"""MAAT probe, 2027-01-02: reproduce card a-test-count-floor-counts-skipped-tests-as-run-20261218
on MAAT's own fixture, through the real check() of three blobs of Research tests/test_engine_suites.py.
Each arm is built in its own fresh directory; every child run is -B (engine card: mutating-a-safety-guard...)."""
import importlib.util, sys, tempfile, pathlib, textwrap, unittest, subprocess

GATES = {"e6a99630": "gate_e6a99630.py", "b01a7cc2": "gate_b01a7cc2.py", "live57483b7c": "gate_57483b7c.py"}

def load(tag, path):
    spec = importlib.util.spec_from_file_location("gate_" + tag, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def tests(n, prefix, deco="", body="self.assertTrue(True)"):
    out = []
    for i in range(n):
        d = deco(i) if callable(deco) else deco
        b = body(i) if callable(body) else body
        out.append(f"    {d}\n    def test_{prefix}{i}(self):\n        {b}\n" if d else f"    def test_{prefix}{i}(self):\n        {b}\n")
    return "import unittest\nclass T(unittest.TestCase):\n" + "".join(out)

SKIP = "@unittest.skip('maat arm')"
ARMS = {
  "P0_positive_fail": (dict(a=tests(5,"a",body=lambda i:"self.assertTrue(False)" if i==0 else "self.assertTrue(True)"), b=tests(3,"b")), 8),
  "C_clean": (dict(a=tests(5,"a"), b=tests(3,"b")), 8),
  "S_all": (dict(a=tests(5,"a",deco=SKIP), b=tests(3,"b",deco=SKIP)), 8),
  "S_file": (dict(a=tests(5,"a"), b=tests(3,"b",deco=SKIP)), 8),
  "S_one": (dict(a=tests(5,"a",deco=lambda i: SKIP if i==0 else ""), b=tests(3,"b")), 8),
  "S_body_one": (dict(a=tests(5,"a",body=lambda i:"self.skipTest('maat'); self.assertTrue(True)" if i==0 else "self.assertTrue(True)"), b=tests(3,"b")), 8),
  "XF_one": (dict(a=tests(5,"a",deco=lambda i:"@unittest.expectedFailure" if i==0 else "",body=lambda i:"self.assertTrue(False)" if i==0 else "self.assertTrue(True)"), b=tests(3,"b")), 8),
  "WASL_extra_plus_skip": (dict(a=tests(6,"a",deco=lambda i: SKIP if i==0 else ""), b=tests(3,"b")), 8),
}

def main():
    mods = {t: load(t, p) for t, p in GATES.items()}
    for arm, (files, floor) in ARMS.items():
        root = pathlib.Path(tempfile.mkdtemp(prefix="maat_" + arm + "_"))
        (root / "fx").mkdir()
        for k, src in files.items():
            compile(src, k, "exec")  # every fixture file parses
            (root / "fx" / f"test_{k}.py").write_text(src)
        raw = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover"], cwd=root/"fx", capture_output=True, text=True)
        last = raw.stderr.rstrip().splitlines()
        ranline = [l for l in last if l.startswith("Ran ")]
        row = [arm, "raw_exit=%d" % raw.returncode, (ranline[-1] if ranline else "NO_RAN"), last[-1]]
        for tag, m in mods.items():
            m.ROOT = root
            case = m.EngineSuites("test_r02_runtime_pilot")
            try:
                case.check(arm, ["fx"], floor, isolated=True); row.append(f"{tag}=GREEN")
            except AssertionError as e:
                row.append(f"{tag}=RED[{str(e).splitlines()[0][:70]}]")
        print(" | ".join(row))

main()
