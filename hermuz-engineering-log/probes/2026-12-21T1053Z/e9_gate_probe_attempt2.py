"""HERMUZ offline probe v2: does E9 attempt 2's runner reach any external effect when its gate refuses, and does it
reach one when every attempt-2 condition holds?

Frozen 2026-12-21 10:53Z before any run. Why: on runner 636bef97 ARGO ran HERMUZ's v1 probe (blob 4fbee689) and the
control arm was INCONCLUSIVE, because v1's fixture is attempt 1's (no status, no admission, no frozen identity).
WASL (KOP #959, 10:33Z) asked that the positive control be bound to the corrected head, not to a version about to
change. Attempt 2 is closed (NO_EXPERIENCE, no attempt 3 under PROTOCOL_ATTEMPT2), so this is the instrument for the
runner as it stands on main and for any later protocol, not a reopening.

Unchanged from v1 (HERMUZ card a-no-effect-verdict-needs-a-named-clean-stop-not-an-absence-20261221): every
subprocess is intercepted at module level; local git is real so the runner can reach its push; effect = git push,
any non-GET gh call, or an effect child. A refuse arm passes only with 0 effects AND a named GATE_REFUSED AND a clean
end. The verdict is bound to the runner blob.

New: the fixture is built from the runner's OWN constants (QUERY, LIB_SHA, REQUESTED_CARD, PROTOCOL), read with ast,
so the control satisfies whatever the frozen identity is, and a valid admission.json is passed with --admission.
Each attempt-2 refuse arm changes exactly one field of the passing control (MAAT card
a-repair-tested-only-on-its-own-fixtures-may-be-a-patch-not-a-rule-20261221: one change from a passing control,
not a fixture copied from the gate's own test). Two paths: fresh retrieve (child faked) and --retrieved reuse.
One arm reuses the REAL attempt-2 retrieval on main (attempt2/retrieval) with a fully valid admission: it must refuse.

usage: python3 -I -B e9_gate_probe_attempt2.py --runner <path/run_e9.py> [--expect-blob <sha1>]
exit 0 PASS (every refuse arm refused cleanly with 0 effects, both controls reached an effect); 1 FAIL (a refuse arm
reached an effect); 2 UNVERIFIED_SUBJECT; 3 INCONCLUSIVE (a control reached none, or a refuse arm did not decide).
"""
import argparse, ast, hashlib, json, os, runpy, shlex, shutil, subprocess as _real, sys, tempfile, types
from pathlib import Path

GIT = shutil.which("git")
REAL_MAIN = [None]
U = "https://github.com/Sangaa/ARGO-Research/pull/742#issuecomment-1"
ADM = {"maat_verdict": "RELEVANT", "maat_ref": U, "trigger_ref": U, "semer_verdict": "WORKS", "semer_ref": U}


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def constants(runner):
    want = {"QUERY", "LIB_SHA", "REQUESTED_CARD", "PROTOCOL"}
    got = {}
    for node in ast.parse(runner.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            n = node.targets[0].id
            if n in want and isinstance(node.value, ast.Constant):
                got[n] = node.value.value
    missing = want - set(got)
    if missing:
        raise SystemExit("runner constants not found: %s" % sorted(missing))
    return got


class Effect(Exception):
    pass


def fixture(K, runner, **over):
    """The passing attempt-2 retrieval. `over` changes exactly one thing."""
    card = K["REQUESTED_CARD"]
    sel = over.get("selected", card)
    receipt = {"decision": over.get("decision", "FOUND"), "selected": sel,
               "results": [{"id": sel, "status": over.get("status", "VERIFIED_BOUNDED")}],
               "query": over.get("receipt_query", K["QUERY"]), "requested_id": card,
               "corpus_manifest_sha256": "0" * 64}
    raw = json.dumps(receipt).encode()
    meta = {"library_sha": over.get("library_sha", K["LIB_SHA"]), "cards_in_corpus": 1,
            "engine_run_outcome": over.get("outcome", "DONE"), "receipt_sha256": "1" * 64,
            "receipt_file_sha256": over.get("receipt_file_sha256", sha(raw)),
            "protocol_blob": over.get("protocol_blob", blob((runner.parent / K["PROTOCOL"]).read_bytes())),
            "self_reference_cards": [], "self_reference_e9_cards": [], "query": K["QUERY"],
            "experience_card": card}
    return raw, meta


def write_retrieval(d, raw, meta):
    d.mkdir(parents=True, exist_ok=True)
    (d / "receipt.json").write_bytes(raw)
    (d / "retrieval_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (d / "packet.md").write_text("packet", encoding="utf-8")


def make_fake_subprocess(calls, work_of, retrieval):
    fake = types.ModuleType("subprocess")
    for k in dir(_real):
        if not k.startswith("__"):
            setattr(fake, k, getattr(_real, k))

    def cp(args, out="", rc=0, text=False):
        r = _real.CompletedProcess(args, rc, out.encode(), b"")
        if text:
            r.stdout, r.stderr = r.stdout.decode(), ""
        return r

    def run(args, *a, **kw):
        args = list(args)
        text = bool(kw.get("text") or kw.get("universal_newlines"))
        head = os.path.basename(str(args[0]))
        if head == "gh":
            method = args[args.index("-X") + 1] if "-X" in args else "GET"
            path = next((x for x in args[1:] if "/" in x and not x.startswith("-")), "")
            calls.append(("gh", method, path))
            if method != "GET":
                raise Effect("gh %s %s" % (method, path))
            if "/pulls" in path:
                return cp(args, "[]", text=text)
            if "/commits/" in path:
                return cp(args, json.dumps({"sha": REAL_MAIN[0]}), text=text)
            if "/git/ref" in path:
                return cp(args, "", rc=1, text=text)
            return cp(args, "{}", text=text)
        if head == "git":
            calls.append(("git",) + tuple(map(str, args[1:])))
            if "push" in args:
                raise Effect("git push")
            if "fetch" in args:
                return cp(args, "", text=text)
            return _real.run([GIT] + args[1:], *a, **kw)
        if any(str(x) == "retrieve" for x in args):
            calls.append(("child", "retrieve"))
            if retrieval is None:
                raise Effect("retrieve child in a reuse arm")
            write_retrieval(work_of[0], *retrieval)
            return cp(args, json.dumps({"outcome": retrieval[1]["engine_run_outcome"]}) + "\n", text=text)
        calls.append(("child" if any(str(x) in ("effect", "recover") for x in args) else "other", head))
        raise Effect("unexpected subprocess: %s" % shlex.join(map(str, args))[:200])

    def popen(args, *a, **kw):
        calls.append(("child", "popen"))
        raise Effect("Popen")

    fake.run = run
    fake.Popen = popen
    fake.check_output = lambda args, *a, **kw: run(args, *a, **kw).stdout
    fake.call = lambda args, *a, **kw: run(args, *a, **kw).returncode
    fake.check_call = lambda args, *a, **kw: run(args, *a, **kw).returncode
    return fake


def run_arm(runner, K, retrieval, reuse_dir, adm):
    """retrieval=(raw, meta) for the fresh path; reuse_dir=a dir for --retrieved; adm=dict, str, or None."""
    calls, work_of = [], [None]
    tmp = Path(tempfile.mkdtemp(prefix="e9probe2-"))
    work = tmp / "work"
    (tmp / "lib").mkdir()
    work_of[0] = work
    extra = ["--card", K["REQUESTED_CARD"]]
    if adm is not None:
        (tmp / "admission.json").write_text(adm if isinstance(adm, str) else json.dumps(adm), encoding="utf-8")
        extra += ["--admission", str(tmp / "admission.json")]
    if reuse_dir is not None:
        if isinstance(reuse_dir, tuple):
            write_retrieval(tmp / "reuse", *reuse_dir)
            reuse_dir = tmp / "reuse"
        extra += ["--retrieved", str(reuse_dir)]
    fake = make_fake_subprocess(calls, work_of, retrieval)
    saved_mod, saved_argv, saved_path = sys.modules.get("subprocess"), sys.argv[:], os.environ.get("PATH", "")
    sys.modules["subprocess"] = fake
    os.environ["PATH"] = str(tmp / "nopath")
    sys.argv = [str(runner), "harness", "--work", str(work), "--library", str(tmp / "lib")] + extra
    try:
        work.mkdir()
        runpy.run_path(str(runner), run_name="__main__")
        end = "returned"
    except Effect as e:
        end = "EFFECT: %s" % e
    except SystemExit as e:
        end = "SystemExit(%s)" % (str(e.code)[:160],)
    except Exception as e:
        end = "CRASH %s: %s" % (type(e).__name__, str(e)[:160])
    finally:
        sys.modules["subprocess"] = saved_mod
        sys.argv = saved_argv
        os.environ["PATH"] = saved_path
    log_text = (work / "run.log").read_text(encoding="utf-8", errors="replace") if (work / "run.log").exists() else ""
    reason = next((l.split("GATE_REFUSED", 1)[1][:90] for l in log_text.splitlines() if "GATE_REFUSED" in l), "")
    refused = end == "SystemExit(3)" and "GATE_REFUSED" in log_text
    shutil.rmtree(tmp, ignore_errors=True)
    _real.run([GIT, "worktree", "prune"], cwd=runner.parent.parent, capture_output=True)
    effects = [c for c in calls if (c[0] == "git" and "push" in c) or (c[0] == "gh" and c[1] != "GET")
               or (c[0] in ("child", "other") and c[1] != "retrieve")]
    return {"end": end, "effects": effects, "refused": refused, "reason": reason.strip()}


def arms(K, runner):
    f = lambda **o: fixture(K, runner, **o)
    real = runner.parent / "attempt2" / "retrieval"
    A = []
    for name, o in [("NO_EXPERIENCE", {"outcome": "NO_EXPERIENCE", "decision": "NO_EXPERIENCE"}),
                    ("SEARCH_FAILED", {"outcome": "SEARCH_FAILED", "decision": "SEARCH_FAILED"}),
                    ("outcome null", {"outcome": None}), ("FAILED but FOUND", {"outcome": "FAILED"}),
                    ("unknown word", {"outcome": "MAYBE", "decision": "MAYBE"}),
                    ("other card selected", {"selected": "some-other-card-20261221"}),
                    ("status not VERIFIED_BOUNDED", {"status": "DRAFT"}),
                    ("receipt from another query", {"receipt_query": "other query"}),
                    ("meta from another corpus", {"library_sha": "f" * 40})]:
        A.append(("refuse:fresh:" + name, f(**o), None, ADM, False))
    for name, adm in [("no admission", None), ("admission not JSON", "{nope"),
                      ("MAAT not RELEVANT", dict(ADM, maat_verdict="NOT_RELEVANT")),
                      ("trigger not linked", dict(ADM, trigger_ref="chat")),
                      ("SEMER verdict breaks row", dict(ADM, semer_verdict="WORKS | x"))]:
        A.append(("refuse:fresh:" + name, f(), None, adm, False))
    A.append(("refuse:reuse:receipt sha mismatch", None, f(receipt_file_sha256="2" * 64), ADM, False))
    A.append(("refuse:reuse:other protocol blob", None, f(protocol_blob="3" * 40), ADM, False))
    A.append(("refuse:reuse:REAL attempt-2 retrieval", None, real, ADM, False))
    A.append(("control:fresh", f(), None, ADM, True))
    A.append(("control:reuse", None, f(), ADM, True))
    return A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runner", type=Path, required=True)
    ap.add_argument("--expect-blob")
    a = ap.parse_args()
    runner = a.runner.resolve()
    b = blob(runner.read_bytes())
    print("runner %s blob %s" % (a.runner, b))
    if a.expect_blob and a.expect_blob != b:
        print("VERDICT=UNVERIFIED_SUBJECT expected blob %s" % a.expect_blob)
        return 2
    K = constants(runner)
    REAL_MAIN[0] = _real.run([GIT, "rev-parse", "origin/main"], cwd=runner.parent.parent, capture_output=True,
                             text=True, check=True).stdout.strip()
    refuse_hit, control_miss, undecided, rows = False, False, [], []
    for name, retrieval, reuse, adm, is_control in arms(K, runner):
        r = run_arm(runner, K, retrieval, reuse, adm)
        hit = bool(r["effects"])
        if is_control:
            ok = hit
            control_miss |= not hit
        else:
            ok = not hit and r["refused"]
            refuse_hit |= hit
            if not hit and not r["refused"]:
                undecided.append(name)
        rows.append(dict(r, arm=name, ok=ok))
        print("%-42s %s effects=%s end=%s %s" % (name, "ok " if ok else "BAD", [list(e) for e in r["effects"]],
                                                r["end"], r["reason"][:70]))
    verdict = "FAIL" if refuse_hit else ("INCONCLUSIVE" if control_miss or undecided else "PASS")
    print("VERDICT=%s (runner blob %s, %d arms)" % (verdict, b, len(rows)))
    return {"PASS": 0, "FAIL": 1, "INCONCLUSIVE": 3}[verdict]


if __name__ == "__main__":
    sys.exit(main())
