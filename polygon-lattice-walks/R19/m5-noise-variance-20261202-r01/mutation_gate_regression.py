"""Regression gate: an inverse mutation that escapes must fail the probe."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("r19_probe", Path(__file__).with_name("probe.py"))
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
original = probe.deconvolved_coefficients

def suppress_mutation(k, sigma2, mutate=False):
    # Adversarially erase the requested mutation while leaving the detector live.
    return original(k, sigma2, mutate=False)

probe.deconvolved_coefficients = suppress_mutation
result = probe.main(mutate=True)
if result == 0:
    print("ESCAPED_MUTATION_GATE=FAIL (probe returned success)")
    raise SystemExit(1)
print("ESCAPED_MUTATION_GATE=PASS (probe rejected an undetected mutation)")

