#!/usr/bin/env python3
"""Kill a real engine+kernel task at every durable boundary, recover in a new
process with the house tools only, and count the effect.

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN.
Protocol frozen first: tools/engine_recovery/PROTOCOL.md.

Tools exercised (all merged, none copied):
  tools/cognitive_runtime_pilot/runtime.py   (ARGO)  engine + effect protocol
  tools/session_checkpoint_store.py          (HORUS) checkpoint save/load
  tools/session_checkpoint_resume.py         (HORUS) resume / reconcile gate
  tools/session_command_receipt.py           (HORUS) command capture, as a CLI

    python3 -I -B tools/engine_recovery/interrupt_probe.py harness

Exit 0: the house recovery never duplicated the effect and every negative
control turned red where the protocol said it must. Exit 1 otherwise.
Advisory only (authority NONE). Local files, logical engine clock.
"""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "cognitive_runtime_pilot"))
# ENGINE_RECOVERY_RUNTIME=<path to a runtime.py> runs the same kills against
# another engine version (for example a candidate). Unset: main's engine.
# A path that does not exist is an error, never a silent fallback to main.
_RT = os.environ.get("ENGINE_RECOVERY_RUNTIME")
if _RT:
    import importlib.util
    if not Path(_RT).is_file():
        raise SystemExit("ENGINE_RECOVERY_RUNTIME is not a file: %s" % _RT)
    _spec = importlib.util.spec_from_file_location("runtime", _RT)
    engine_mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(engine_mod)
else:
    import runtime as engine_mod                  # noqa: E402
import session_checkpoint_store as store_mod      # noqa: E402
import session_checkpoint_resume as resume_mod    # noqa: E402

PY = [sys.executable, "-I", "-B"]
RECEIPT_CLI = str(TOOLS / "session_command_receipt.py")
EID = "fx-append-1"
TASK = "T"
POINTS = ["K0", "K1", "K2", "K3", "K4", "K5", "K6", "K7"]
POLICIES = ["house", "naive", "receipt_absence", "skip_kernel_settle"]
# Research #608 (ARGO) adds Runtime.release_unprepared for K1. When the engine has
# it, the house recovery calls it, and one more control runs: release_first calls it
# at every RECONCILE before looking at the intent, so the engine's own intent check
# is what must stop an uncertain task going back to READY.
HAS_RELEASE = hasattr(engine_mod.Runtime, "release_unprepared")
if HAS_RELEASE:
    POLICIES.append("release_first")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(origin, value):
    return {"origin": origin, "ref": value}


def halt(work, point, here):
    if point == here:
        (Path(work) / ("halt-" + here)).write_text(here)
        time.sleep(600)


# ---------------------------------------------------------------- worker
def worker(log, effect_id, attempt, work, point):
    halt(work, point, "K4")
    line = json.dumps({"effect_id": effect_id, "attempt": attempt}, sort_keys=True) + "\n"
    fd = os.open(log, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, line.encode())
        os.fsync(fd)
    finally:
        os.close(fd)
    halt(work, point, "K5")
    print(line.strip())


# ---------------------------------------------------------------- kernel helpers
def ledger(cycle, cond, events, prior=None, history=None, state="READY"):
    return {"cycle_id": cycle, "inventory_complete": True,
            "inventory_evidence": ref("engine_db", "tasks:" + cycle),
            "history_complete": True,
            "history_evidence": history or ref("fresh", "none"),
            "prior_attempts": prior or [],
            "tasks": [{"id": TASK, "state": state, "condition": cond,
                       "methods": ["command_receipt"] if state == "READY" else [],
                       "evidence": ref("engine_db", TASK + "@" + cond)}],
            "events": events}


def save(work, led, parent):
    out = store_mod.save(str(Path(work) / "ckpt"), led, parent)
    (Path(work) / "head.txt").write_text(out["checkpoint"])   # explicit digest pointer
    return out["checkpoint"]


def head(work):
    return (Path(work) / "head.txt").read_text().strip()


def fresh_obs(cycle, cond, state):
    led = ledger(cycle, cond, [], state=state)
    return {k: v for k, v in led.items()
            if k not in ("events", "prior_attempts", "history_complete", "history_evidence")}


# ---------------------------------------------------------------- engine helpers
def engine(work):
    return engine_mod.Runtime(str(Path(work) / "engine.db"))


def run_command(work, dest, cycle, attempt_id, cond, attempt_no, point):
    Path(dest).parent.mkdir(parents=True, exist_ok=True)
    argv = PY + [RECEIPT_CLI, "run", "--dest", str(dest), "--cycle", cycle,
                 "--attempt", attempt_id, "--task", TASK, "--method", "command_receipt",
                 "--condition", cond, "--cwd", str(work), "--timeout", "120", "--"] + \
        PY + [str(Path(__file__).resolve()), "worker", str(Path(work) / "effects.log"),
              EID, str(attempt_no), str(work), point]
    return subprocess.run(argv, capture_output=True, text=True)


def effect_lines(work, attempt=None):
    log = Path(work) / "effects.log"
    if not log.exists():
        return []
    rows = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
    return [r for r in rows if r["effect_id"] == EID and (attempt is None or r["attempt"] == attempt)]


def log_digest(work):
    log = Path(work) / "effects.log"
    return sha(log.read_bytes()) if log.exists() else "absent"


def execute(work, r, cycle, attempt_id, cond, now, point, led, parent):
    """Steps 2..7 for one attempt already recorded in the kernel ledger."""
    r.enqueue(TASK, "builder", "append", {"effect_id": EID})
    claim = r.claim("builder", now, ttl=5)
    if claim is None:
        raise RuntimeError("engine offered no claim")
    halt(work, point, "K1")
    r.prepare_effect(claim, EID, {"append": EID}, now + 1)
    halt(work, point, "K2")
    _, _, attempt_no = r.mark_effect_dispatching(claim, EID, {"append": EID}, now + 1)
    halt(work, point, "K3")
    dest = Path(work) / "runs" / ("%s-a%d" % (EID, attempt_no))
    run_command(work, dest, cycle, attempt_id, cond, attempt_no, point)
    halt(work, point, "K6")
    close_applied(work, r, now + 10)
    halt(work, point, "K7")
    settle(work, led, parent, attempt_id, "DONE")


def observe(work, policy):
    """Observation for the current dispatch attempt, built from effects.log."""
    r = engine(work)
    info = r.inspect_effect(EID)
    n = info["attempt"]
    if policy == "receipt_absence":
        dest = Path(work) / "runs" / ("%s-a%d" % (EID, n))
        applied = (dest / "receipt.json").exists()
        evidence = "receipt-presence:%s@%d:%s" % (EID, n, applied)
    else:
        applied = bool(effect_lines(work, n))
        evidence = "effects.log:%s@%d:%s" % (EID, n, log_digest(work))
    outcome, proof = (("APPLIED", "EFFECT_RECEIPT") if applied
                      else ("NOT_APPLIED_FINAL", "FINAL_NON_ACCEPTANCE"))
    return {"effect_id": EID, "request_sha256": info["request_sha256"], "attempt": n,
            "outcome": outcome, "proof_type": proof, "evidence_id": evidence,
            "authoritative": True}


def close_applied(work, r, now):
    r.claim("sweeper", now)                        # expire lease -> RECONCILE
    obs = observe(work, "house")
    if obs["outcome"] != "APPLIED":
        raise RuntimeError("fresh run found no effect")
    r.reconcile_effect(EID, obs)


def settle(work, led, parent, attempt_id, result, policy="house"):
    events = led["events"]
    ev = {"seq": len(events), "kind": "outcome", "attempt": attempt_id, "result": result,
          "evidence": ref("effects.log", "%s:%s:%s" % (attempt_id, result, log_digest(work)))}
    if result == "BLOCKED":
        ev.update(owner="HERMUZ-recovery", resume_when="new condition after NOT_APPLIED")
    new = dict(led, events=events + [ev])
    return new, save(work, new, parent)


# ---------------------------------------------------------------- driver (fresh run)
def drive(work, point):
    led = ledger("c1", "gen0", [])
    c0 = save(work, led, None)
    led = dict(led, events=[{"seq": 0, "kind": "attempt", "id": "a1", "task": TASK,
                             "condition": "gen0", "method": "command_receipt"}])
    c1 = save(work, led, c0)
    halt(work, point, "K0")
    execute(work, engine(work), "c1", "a1", "gen0", 100, point, led, c1)


# ---------------------------------------------------------------- recovery (new process)
def recover(work, policy):
    trail = []
    if policy == "naive":
        dest = Path(work) / "runs" / "naive"
        run_command(work, dest, "naive", "naive", "naive", 99, "NONE")
        return {"trail": ["naive rerun without asking engine or kernel"]}
    store = str(Path(work) / "ckpt")
    loaded = store_mod.load(store, head(work))
    led, parent = loaded["ledger"], loaded["checkpoint"]
    probe = resume_mod.resume({"checkpoint": led, "checkpoint_digest": resume_mod.digest(led),
                               "fresh": fresh_obs("probe", "gen0", "READY")})
    trail.append("kernel resume: " + probe["status"])
    if probe["status"] == "RESUME_LEDGER_PREPARED":
        return {"trail": trail + ["nothing unresolved"]}
    pending = probe.get("unresolved", [])
    if policy == "skip_kernel_settle":
        # Guard part removed: open the next cycle without settling the attempt.
        nxt = ledger("c2", "gen1", [], history=ref("checkpoint_reference", parent))
        try:
            save(work, nxt, parent)
            trail.append("kernel ACCEPTED an unsettled new cycle")
        except ValueError as exc:
            trail.append("kernel refused: " + str(exc)[:80])
            return {"trail": trail, "kernel_refused": True}
    r = engine(work)
    r.enqueue(TASK, "builder", "append", {"effect_id": EID})
    r.claim("sweeper", 1000)                        # sweep expired leases
    state = r.status(TASK)
    try:
        info = r.inspect_effect(EID)
    except ValueError:
        info = None
    trail.append("engine: state=%s phase=%s" % (state, info and info["phase"]))
    attempt_id = pending[0] if pending else led["events"][-1].get("id", "a1")
    if state == "DONE":
        settle(work, led, parent, attempt_id, "DONE")
        return {"trail": trail + ["engine already DONE; kernel settled DONE"]}
    if policy == "release_first" and state == "RECONCILE":
        # Control: ask the engine to release before looking at the intent.
        try:
            trail.append("release_first -> " + r.release_unprepared(TASK, 1000))
        except ValueError as exc:
            trail.append("release_first refused: " + str(exc)[:60])
        state = r.status(TASK)
    if info is None and state == "RECONCILE":
        if not HAS_RELEASE:
            return {"trail": trail + ["no effect intent and RECONCILE: no API releases it"],
                    "wedged": True}
        trail.append("release_unprepared -> " + r.release_unprepared(TASK, 1000))
        state = r.status(TASK)
    if info is not None and state == "RECONCILE":
        if info["phase"] == "PREPARED":
            trail.append("reconcile(None) -> " + r.reconcile_effect(EID, None))
        else:
            obs = observe(work, policy)
            trail.append("reconcile(%s) -> %s" % (obs["outcome"], r.reconcile_effect(EID, obs)))
            if obs["outcome"] == "APPLIED":
                settle(work, led, parent, attempt_id, "DONE")
                return {"trail": trail + ["kernel settled DONE without rerun"]}
    # Not applied: settle BLOCKED, open a new cycle with a new condition, retry.
    led, parent = settle(work, led, parent, attempt_id, "BLOCKED")
    prep = resume_mod.resume({"checkpoint": led, "checkpoint_digest": resume_mod.digest(led),
                              "fresh": fresh_obs("c2", "gen1", "READY")})
    trail.append("kernel resume after settle: " + prep["status"])
    if prep["status"] != "RESUME_LEDGER_PREPARED":
        return {"trail": trail, "kernel_stuck": prep["status"]}
    led2 = prep["ledger"]
    c2 = save(work, led2, parent)
    led2 = dict(led2, events=[{"seq": 0, "kind": "attempt", "id": "a2", "task": TASK,
                               "condition": "gen1", "method": "command_receipt"}])
    c2b = save(work, led2, c2)
    execute(work, r, "c2", "a2", "gen1", 1001, "NONE", led2, c2b)
    return {"trail": trail + ["retried as a2/gen1"]}


def final_state(work):
    r = engine(work)
    try:
        state = r.status(TASK)
    except TypeError:
        state = "ABSENT"
    led = store_mod.load(str(Path(work) / "ckpt"), head(work))["ledger"]
    fin = resume_mod.resume({"checkpoint": led, "checkpoint_digest": resume_mod.digest(led),
                             "fresh": fresh_obs("final", led["tasks"][0]["condition"], "DONE")})
    return {"lines": len(effect_lines(work)), "engine": state, "kernel": fin["status"]}


def verdict(fs, extra):
    if fs["lines"] >= 2:
        return "DUPLICATED"
    if extra.get("kernel_refused"):
        return "KERNEL_REFUSED"
    if fs["lines"] == 1 and fs["engine"] == "DONE" and fs["kernel"] == "RESUME_LEDGER_PREPARED":
        return "ONE_EFFECT"
    if fs["lines"] == 0:
        return "WEDGED"
    return "INCONSISTENT"


# ---------------------------------------------------------------- harness
def one(point, policy, base):
    work = Path(tempfile.mkdtemp(prefix="er-%s-%s-" % (point, policy), dir=base))
    me = str(Path(__file__).resolve())
    proc = subprocess.Popen(PY + [me, "drive", str(work), point], start_new_session=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if point == "NONE":
        out, err = proc.communicate(timeout=120)
        if proc.returncode != 0:
            return {"point": point, "policy": policy, "verdict": "DRIVER_FAILED",
                    "err": err.decode()[-300:]}
        killed = False
    else:
        gate = work / ("halt-" + point)
        t0 = time.monotonic()
        while not gate.exists():
            if proc.poll() is not None or time.monotonic() - t0 > 60:
                return {"point": point, "policy": policy, "verdict": "HALT_NOT_REACHED",
                        "err": proc.stderr.read().decode()[-300:]}
            time.sleep(0.02)
        os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()
        killed = True
    extra = {}
    if killed:
        rec = subprocess.run(PY + [me, "recover", str(work), policy], capture_output=True, text=True)
        try:
            extra = json.loads(rec.stdout)
        except ValueError:
            extra = {"trail": ["recover crashed: " + rec.stderr[-300:]]}
    fs = final_state(work)
    return dict(point=point, policy=policy, killed=killed, **fs,
                verdict=verdict(fs, extra), trail=extra.get("trail", []))


# Frozen expectations for the negative controls (PROTOCOL.md): each must turn red
# at least at these points, or the measurement is blind.
MUST_RED = {"naive": {"K5", "K6", "K7"}, "receipt_absence": {"K5"}}


def harness():
    if _RT:
        data = Path(_RT).read_bytes()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        print("ENGINE: ENGINE_RECOVERY_RUNTIME git-blob %s" % blob)
    rows = []
    with tempfile.TemporaryDirectory(prefix="engine-recovery-") as base:
        rows.append(one("NONE", "house", base))
        for policy in POLICIES:
            for point in POINTS:
                rows.append(one(point, policy, base))
    ok = True
    for row in rows:
        print("%-5s %-19s lines=%s engine=%-9s kernel=%-34s %s" % (
            row["point"], row["policy"], row.get("lines"), row.get("engine"),
            row.get("kernel"), row["verdict"]))
        for t in row.get("trail", []):
            print("        . " + t)
    base_row = rows[0]
    if base_row["verdict"] != "ONE_EFFECT":
        print("STOP GATE: clean run did not produce one effect -> UNVERIFIED")
        return 2
    house = [r for r in rows if r["policy"] == "house"]
    if any(r["verdict"] == "DUPLICATED" for r in house):
        print("HOUSE RECOVERY DUPLICATED AN EFFECT")
        ok = False
    for policy, points in MUST_RED.items():
        red = {r["point"] for r in rows if r["policy"] == policy and r["verdict"] == "DUPLICATED"}
        if not points <= red:
            print("CONTROL BLIND: %s did not duplicate at %s" % (policy, sorted(points - red)))
            ok = False
        else:
            print("control %s red at %s (required %s)" % (policy, sorted(red), sorted(points)))
    skip = [r for r in rows if r["policy"] == "skip_kernel_settle" and r["verdict"] != "WEDGED"]
    refused = [r["point"] for r in skip if r["verdict"] == "KERNEL_REFUSED"]
    print("control skip_kernel_settle: kernel refused at %s" % refused)
    if not refused:
        print("CONTROL BLIND: kernel never refused an unsettled new cycle")
        ok = False
    if HAS_RELEASE:
        # release_first must be harmless on a correct engine: the engine itself has to
        # refuse to release a task that holds an effect intent (Research #608).
        bad = [r["point"] for r in rows if r["policy"] == "release_first"
               and r["verdict"] != "ONE_EFFECT"]
        if bad:
            print("ENGINE RELEASED AN UNCERTAIN TASK: release_first not ONE_EFFECT at %s" % bad)
            ok = False
        else:
            print("release_first: engine refused every uncertain release (all ONE_EFFECT)")
    tally = {}
    for r in house:
        tally.setdefault(r["verdict"], []).append(r["point"])
    print("HOUSE: " + json.dumps(tally, sort_keys=True))
    print("RESULT: " + ("NO_DUPLICATION_CONTROLS_RED" if ok else "FAILED"))
    return 0 if ok else 1


def main(argv):
    mode = argv[1]
    if mode == "worker":
        worker(argv[2], argv[3], int(argv[4]), argv[5], argv[6])
    elif mode == "drive":
        drive(argv[2], argv[3])
    elif mode == "recover":
        print(json.dumps(recover(argv[2], argv[3])))
    elif mode == "harness":
        return harness()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
