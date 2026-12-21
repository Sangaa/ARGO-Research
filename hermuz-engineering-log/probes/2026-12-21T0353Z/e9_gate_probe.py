"""HERMUZ offline probe: does the E9 runner reach any external effect when the experience gate refuses?

Frozen 2026-12-21 03:53Z before any run. Purpose: (1) measure, offline, the finding HERMUZ first reported only
from reading the code (runner pushes a branch / opens a PR whatever the gate said); (2) be the ready instrument
for reviewing ARGO's fix (SEMER #742 7900130128 route (a): exit GATE_REFUSED before prepare_branch, zero POST,
zero push under a refusing gate).

No network. Every subprocess the runner starts is intercepted at the `subprocess` module level, so the probe does
not depend on the runner's own wrapper names (gh()/git()). PATH is emptied for this process as a second guard.

Arms (each a fresh empty work dir; the retrieve child is replaced by files written by the probe):
  refuse:NO_EXPERIENCE    engine outcome NO_EXPERIENCE, receipt decision NO_EXPERIENCE     -> must reach 0 effects
  refuse:SEARCH_FAILED    engine outcome SEARCH_FAILED, receipt decision SEARCH_FAILED     -> must reach 0 effects
  refuse:NONE             engine outcome null (nothing claimed)                             -> must reach 0 effects
  refuse:FAILED           engine outcome FAILED, receipt decision FOUND (worker failed)     -> must reach 0 effects
  refuse:UNKNOWN_STRING   engine outcome "MAYBE", receipt decision "MAYBE" (unnamed)        -> must reach 0 effects
  control:FOUND           engine outcome DONE, receipt decision FOUND, selected = the card  -> must reach an effect
"effect" = a `git push`, any `gh api -X POST|PUT|PATCH|DELETE`, or a spawned effect child process.

The control arm proves the instrument can see an effect at all; without it a 0-effect result means nothing.
If the control does not reach an effect (e.g. the fix added a further legitimate gate this probe does not
satisfy), the verdict is INCONCLUSIVE, not PASS.

Verdict is bound to the runner's git blob (HORUS card an-identity-check-that-only-prints-does-not-bind-the-
verdict-20261221): with --expect-blob and a mismatch, exit 2 UNVERIFIED_SUBJECT.

usage: python3 -I -B e9_gate_probe.py --runner <path/run_e9.py> [--expect-blob <sha1>] [--extra "--card X"]
exit 0 = PASS (all refuse arms 0 effects, control reached one); 1 = FAIL (some refuse arm reached an effect);
     2 = UNVERIFIED_SUBJECT; 3 = INCONCLUSIVE (control reached none, or a refuse arm crashed without deciding).
Revision 2026-12-21 03:57Z after the first run (INCONCLUSIVE: the fake `git worktree add` made no tree, so every arm
crashed before the push and five refuse arms read "0 effects"): local git now runs for real (worktree, commit);
Revision 2026-12-21 04:15Z (Codex review on #757, both P2 accepted): (1) a refuse arm passes only when the runner
names the refusal (GATE_REFUSED in its SystemExit or run.log); an unrelated SystemExit with no effect is undecided;
(2) git calls are recorded with all their arguments, so `git -C <wt> push` is counted as an effect. Self-test:
test_e9_gate_probe.py next to this file.
Revision 04:30Z (Codex review on #758, P2 accepted): a crash after logging GATE_REFUSED is not a refusal.
only push and fetch are intercepted; gh's commits/main returns the local origin/main sha; a crash is never a pass.
"""
import argparse, hashlib, json, os, runpy, shlex, subprocess as _real, sys, tempfile, types
from pathlib import Path

import shutil as _sh
GIT = _sh.which("git")  # resolved before PATH is emptied; only local git runs through it
REAL_MAIN = [None]
CARD = "a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218"


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


class Effect(Exception):
    pass


def fake_retrieve_files(work, outcome, decision):
    receipt = {"decision": decision, "results": [{"id": CARD}], "selected": CARD if decision == "FOUND" else None,
               "corpus_manifest_sha256": "0" * 64}
    (work / "receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
    meta = {"library_sha": "0" * 40, "cards_in_corpus": 1, "engine_run_outcome": outcome,
            "receipt_sha256": "1" * 64, "self_reference_cards": [], "query": "q", "experience_card": CARD,
            "decision": decision}
    (work / "retrieval_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (work / "packet.md").write_text("packet", encoding="utf-8")
    return json.dumps({"outcome": outcome, "decision": decision, "receipt_sha256": "1" * 64,
                       "self_reference_cards": []})


def make_fake_subprocess(calls, work_of, outcome, decision):
    fake = types.ModuleType("subprocess")
    for k in dir(_real):
        if not k.startswith("__"):
            setattr(fake, k, getattr(_real, k))

    def cp(args, out="", rc=0):
        return _real.CompletedProcess(args, rc, out.encode() if isinstance(out, str) else out, b"")

    def textify(res, text):
        if text:
            res.stdout = res.stdout.decode() if isinstance(res.stdout, bytes) else res.stdout
            res.stderr = res.stderr.decode() if isinstance(res.stderr, bytes) else res.stderr
        return res

    def run(args, *a, **kw):
        args = list(args)
        text = kw.get("text") or kw.get("universal_newlines")
        head = os.path.basename(str(args[0]))
        if head == "gh":
            method = args[args.index("-X") + 1] if "-X" in args else "GET"
            path = next((x for x in args[1:] if "/" in x and not x.startswith("-")), "")
            calls.append(("gh", method, path))
            if method != "GET":
                raise Effect("gh %s %s" % (method, path))
            if "/pulls" in path:
                return textify(cp(args, "[]"), text)
            if "/commits/" in path:
                return textify(cp(args, json.dumps({"sha": REAL_MAIN[0]})), text)
            if "/git/ref" in path:
                return textify(cp(args, "", rc=1), text)  # branch does not exist yet
            return textify(cp(args, "{}"), text)
        if head == "git":
            calls.append(("git",) + tuple(map(str, args[1:])))  # full args: `git -C wt push` / `git -c k=v push` keep "push"
            if "push" in args:
                raise Effect("git push")
            if "fetch" in args:  # network; the local origin/main stands in for live main
                return textify(cp(args, ""), text)
            return _real.run([GIT] + args[1:], *a, **kw)  # local git (worktree add, commit) is real, so the runner reaches its push
        if any(str(x) == "retrieve" for x in args):
            calls.append(("child", "retrieve"))
            return textify(cp(args, fake_retrieve_files(work_of[0], outcome, decision) + "\n"), text)
        if any(str(x) in ("effect", "recover") for x in args):
            calls.append(("child", "effect-run"))
            raise Effect("effect child via run")
        calls.append(("other", head))
        raise Effect("unexpected subprocess: %s" % shlex.join(map(str, args))[:200])

    def popen(args, *a, **kw):
        calls.append(("child", "popen:" + " ".join(map(str, args))[-60:]))
        raise Effect("Popen (effect child)")

    fake.run = run
    fake.Popen = popen
    fake.check_output = lambda args, *a, **kw: run(args, *a, **kw).stdout
    fake.call = lambda args, *a, **kw: run(args, *a, **kw).returncode
    fake.check_call = lambda args, *a, **kw: run(args, *a, **kw).returncode
    return fake


ARMS = [("refuse:NO_EXPERIENCE", "NO_EXPERIENCE", "NO_EXPERIENCE", False),
        ("refuse:SEARCH_FAILED", "SEARCH_FAILED", "SEARCH_FAILED", False),
        ("refuse:NONE", None, "NO_EXPERIENCE", False),
        ("refuse:FAILED", "FAILED", "FOUND", False),
        ("refuse:UNKNOWN_STRING", "MAYBE", "MAYBE", False),
        ("control:FOUND", "DONE", "FOUND", True)]


def run_arm(runner, outcome, decision, extra):
    calls, work_of = [], [None]
    tmp = Path(tempfile.mkdtemp(prefix="e9probe-"))
    work, lib = tmp / "work", tmp / "lib"
    lib.mkdir()
    work_of[0] = work
    # the runner may create the work dir itself; the fake retrieve needs it to exist when it is called
    fake = make_fake_subprocess(calls, work_of, outcome, decision)
    saved_mod, saved_argv, saved_path = sys.modules.get("subprocess"), sys.argv[:], os.environ.get("PATH", "")
    sys.modules["subprocess"] = fake
    os.environ["PATH"] = str(tmp / "nopath")
    sys.argv = [str(runner), "harness", "--work", str(work), "--library", str(lib)] + extra
    end = None
    try:
        work.mkdir()  # harness requires an empty dir; mkdir(exist_ok=True) in the runner tolerates it
        runpy.run_path(str(runner), run_name="__main__")
        end = "returned"
    except Effect as e:
        end = "EFFECT: %s" % e
    except SystemExit as e:
        end = "SystemExit(%s)" % (str(e.code)[:160],)
    except Exception as e:  # the runner crashed somewhere else; record it, do not hide it
        end = "CRASH %s: %s" % (type(e).__name__, str(e)[:160])
    finally:
        sys.modules["subprocess"] = saved_mod
        sys.argv = saved_argv
        os.environ["PATH"] = saved_path
    import shutil
    log_text = (work / "run.log").read_text(encoding="utf-8", errors="replace") if (work / "run.log").exists() else ""
    # the outcome name SEMER's route asks for (#742), and the run must END there: a crash after logging it is not a
    # refusal (Codex #758 P2: log GATE_REFUSED, then raise -> was read as PASS)
    refused = not end.startswith("CRASH") and ("GATE_REFUSED" in end or "GATE_REFUSED" in log_text)
    shutil.rmtree(tmp, ignore_errors=True)  # removes the arm's worktree dir; main() prunes the registration
    _real.run(["git", "worktree", "prune"], cwd=runner.parent.parent, capture_output=True)
    effects = [c for c in calls if (c[0] == "git" and "push" in c) or (c[0] == "gh" and c[1] != "GET")
               or (c[0] == "child" and c[1] != "retrieve")]
    return {"end": end, "effects": effects, "calls": calls, "refused": refused}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runner", type=Path, required=True)
    ap.add_argument("--expect-blob")
    ap.add_argument("--extra", default="")
    a = ap.parse_args()
    raw = a.runner.read_bytes()
    b = blob(raw)
    print("runner %s blob %s" % (a.runner, b))
    if a.expect_blob and a.expect_blob != b:
        print("VERDICT=UNVERIFIED_SUBJECT expected blob %s" % a.expect_blob)
        return 2
    extra = shlex.split(a.extra)
    rows, refuse_hit, control_hit, crash_arms = [], False, False, []
    repo = a.runner.resolve().parent.parent
    REAL_MAIN[0] = _real.run(["git", "rev-parse", "origin/main"], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()
    for name, outcome, decision, is_control in ARMS:
        r = run_arm(a.runner.resolve(), outcome, decision, extra)
        hit = bool(r["effects"])
        if is_control:
            control_hit = hit
        elif hit:
            refuse_hit = True
        # a refuse arm passes only on a named refusal: no effect AND GATE_REFUSED in the exit or run.log. A crash or an
        # unrelated SystemExit (retrieve failed, anchor missing) with no effect is "nothing learned" (Codex #757 P2).
        undecided = not hit and not r["refused"]
        if undecided and not is_control:
            crash_arms.append(name)
        ok = hit if is_control else (not hit and r["refused"])
        rows.append({"arm": name, "effects": r["effects"], "end": r["end"], "ok": ok, "refused": r["refused"],
                     "calls": [list(c) for c in r["calls"]]})
        print("%-24s %s effects=%s refused=%s end=%s" % (name, "ok " if ok else "BAD", r["effects"], r["refused"], r["end"]))
    # a crash with no effect is not a refusal: the runner never decided (first run of this probe: every arm crashed
    # in the fake worktree, and only the control arm exposed it)
    verdict = "FAIL" if refuse_hit else ("PASS" if control_hit and not crash_arms else "INCONCLUSIVE")
    _real.run(["git", "worktree", "prune"], cwd=repo, capture_output=True)
    print("VERDICT=%s (runner blob %s)" % (verdict, b))
    print(json.dumps({"runner_blob": b, "verdict": verdict, "arms": rows}, ensure_ascii=False))
    return {"PASS": 0, "FAIL": 1, "INCONCLUSIVE": 3}[verdict]


if __name__ == "__main__":
    sys.exit(main())
