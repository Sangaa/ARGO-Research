"""HERMUZ probe (maintenance point): CLAUDE's forgeries from Research #130 8109954573 against the repaired trace.py.

Reuses CLAUDE's own forge() from reviews-cross-lane/claude_trace_code_window_probe_20261227.py (not re-written), so
the forged receipts are his. Frozen expectations, written before the run:
  F1 reordered code window  -> REFUSED CODE_WINDOW_RANK, exit 3   (was TRACED exit 0)
  F2 top row dropped        -> TRACED exit 0                       (a limit, not a defect: no CODES map in the receipt)
  C1 reordered, no code     -> REFUSED ORDER_PARITY, exit 3        (unchanged)

    python3 -I -B hermuz-engineering-log/probes/2026-12-27T0253Z/code_window_rank_probe.py --research . --library <Library with history>
"""
import argparse, importlib.util, subprocess, sys, tempfile
from pathlib import Path

EXPECTED = {"F1_reordered_code_window.json": (3, "RESULT=REFUSED CODE_WINDOW_RANK step 1"),
            "F2_dropped_top_row.json": (0, "RESULT=TRACED"),
            "C1_reorder_nocode.json": (3, "RESULT=REFUSED ORDER_PARITY step 1")}

ap = argparse.ArgumentParser(); ap.add_argument("--research", default="."); ap.add_argument("--library", required=True)
a = ap.parse_args()
research = Path(a.research).resolve()
spec = importlib.util.spec_from_file_location("claude_probe", research / "reviews-cross-lane/claude_trace_code_window_probe_20261227.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
ok = True
with tempfile.TemporaryDirectory() as d:
    mod.forge(research, Path(d))
    for name, (code, head) in EXPECTED.items():
        p = subprocess.run([sys.executable, "-I", "-B", str(research / "hermuz-retrieval-trace/trace.py"),
                            "--receipt", str(Path(d) / name), "--library", a.library], capture_output=True, text=True)
        first = p.stdout.splitlines()[0] if p.stdout else p.stderr.strip()
        good = p.returncode == code and first.startswith(head)
        ok &= good
        print("%-32s exit=%d %-48s %s" % (name, p.returncode, first[:48], "AS_EXPECTED" if good else "**UNEXPECTED**"))
print("PROBE=%s" % ("PASS" if ok else "FAIL"))
sys.exit(0 if ok else 1)
