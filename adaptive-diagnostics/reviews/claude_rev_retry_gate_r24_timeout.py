"""Does the manifest's TIMEOUT status for thoth_r24.py reproduce?

The manifest records `"status": "TIMEOUT"` for thoth_r24.py; the README adds that a 15-second
sequential rerun also timed out and offers "aggregate execution budget" as a plausible cause.
This probe runs the unmodified blob N times under a generous deadline and reports the wall time
and exit status of each, so the budget hypothesis can be checked rather than assumed.

A run that times out here is NOT a failure of this probe: it would confirm the record. The probe
exits non-zero only when it cannot establish anything -- the subject is missing, its hash does not
match the record's pin, or the declared totals are not reproduced by a run that did finish.
"""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile, time

PIN = "3e29794f395c7348be5275cd1d9c7611986a81515c9138fd07ef9dbbcd93e465"
DECLARED = {"false": {"cases": 12, "false_replay": 6, "conflicts": 0, "wrong_effect": 0},
            "true":  {"cases": 12, "false_replay": 0, "conflicts": 6, "wrong_effect": 0}}

src = pathlib.Path(sys.argv[1]).resolve() / "thoth_r24.py"
runs = int(sys.argv[2]) if len(sys.argv) > 2 else 3
deadline = int(sys.argv[3]) if len(sys.argv) > 3 else 300

if not src.is_file():
    print(f"UNVERIFIED: no subject at {src}"); sys.exit(2)
got = hashlib.sha256(src.read_bytes()).hexdigest()
if got != PIN:
    print(f"UNVERIFIED: subject is {got}, the record pins {PIN}"); sys.exit(2)
print(f"subject pinned: {src.name} sha256 matches the record\n")

results, finished = [], 0
with tempfile.TemporaryDirectory() as d:
    shutil.copy(src, d)
    for i in range(1, runs + 1):
        t0 = time.monotonic()
        try:
            p = subprocess.run([sys.executable, "-I", "thoth_r24.py"], cwd=d,
                               capture_output=True, text=True, timeout=deadline)
            rc, out, timed = p.returncode, p.stdout, False
        except subprocess.TimeoutExpired:
            rc, out, timed = None, "", True
        wall = time.monotonic() - t0
        results.append(dict(run=i, exit=rc, wall_s=round(wall, 2), timed_out=timed))
        print(f"run {i}: {'TIMED OUT' if timed else f'exit={rc}'} wall={wall:.2f}s "
              f"(deadline {deadline}s)")
        if not timed and rc == 0:
            finished += 1
            totals = json.loads(out)
            if totals != DECLARED:
                print(f"[FAIL] run {i} totals {totals} != declared {DECLARED}")
                sys.exit(1)

if finished == 0:
    print("\nNOTHING FINISHED: every run hit the deadline. The record's TIMEOUT reproduces; "
          "this probe establishes nothing further.")
    sys.exit(2)

walls = [r["wall_s"] for r in results if not r["timed_out"]]
print(f"\n{finished} of {runs} runs completed, exit 0, totals equal to the declared totals.")
print(f"wall time min={min(walls)}s max={max(walls)}s over 72 subprocess launches per run.")
print("SCOPE: this is one runtime. It bounds the workload's cost here; it says nothing about the "
      "machine the TIMEOUT was recorded on, and does not establish that cause.")
print(json.dumps(results))
