"""HERMUZ offline probe v3: does E9 attempt 3's runner reach any external effect when its gate refuses, and does it
reach one when every attempt-3 condition holds? Adapted from v2 (probes/2026-12-21T1053Z/e9_gate_probe_attempt2.py)
for ARGO's attempt-3 runner on Research #799, which removed REQUESTED_CARD and --card (route (a), no card named).

Frozen 2026-12-21 22:53Z before any run. Kept from v2 (HERMUZ cards a-no-effect-verdict-needs-a-named-clean-stop-not-
an-absence-20261221 and a-gate-function-test-cannot-see-the-exit-that-obeys-it-20261221): the real entry point
(harness) runs with every subprocess intercepted and local git real; effect = git push, a non-GET gh call, or an
effect child. A refuse arm passes only with 0 effects AND a named GATE_REFUSED AND a clean SystemExit(3).

New in v3: the control fixture is built from the runner's constants QUERY, LIB_SHA, PROTOCOL and ENGINE_DIRS (read
with ast). The engine blobs are recomputed HERE from ENGINE_DIRS, not by calling the runner's engine_blobs(), so a
runner whose layout drifts from its own declared order cannot pass the control. The receipt is an AUTO_SELECTED one
(selection mode AUTO, requested_id None, payload without experience_card). Each refuse arm changes one field of the
passing control. One extra arm checks that --card is refused at the command line with 0 effects.

usage: python3 -I -B e9_gate_probe_attempt3.py --runner <path/run_e9.py> [--expect-blob <sha1>]
exit 0 PASS; 1 FAIL (a refuse arm reached an effect); 2 UNVERIFIED_SUBJECT; 3 INCONCLUSIVE.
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
    want = {"QUERY", "LIB_SHA", "PROTOCOL", "ENGINE_DIRS", "CARD_KEY"}
    got = {}
    for node in ast.parse(runner.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            n = node.targets[0].id
            if n in want:
                try:
                    got[n] = ast.literal_eval(node.value)
                except ValueError:
                    pass
    missing = want - set(got)
    if missing:
        raise SystemExit("runner constants not found: %s" % sorted(missing))
    if "REQUESTED_CARD" in runner.read_text(encoding="utf-8"):
        raise SystemExit("runner still names REQUESTED_CARD: this probe is for attempt 3 (no card named)")
    return got


def engine_blobs_here(K, runner):
    """Recomputed from ENGINE_DIRS in the declared order; a later folder replaces a name (PROTOCOL_ATTEMPT3.md)."""
    out = {}
    for d in K["ENGINE_DIRS"]:
        for f in sorted((runner.parent.parent / d).glob("*.py")):
            out[f.name] = "%s:%s" % (d, blob(f.read_bytes()))
    return dict(sorted(out.items()))


class Effect(Exception):
    pass


def fixture(K, runner, **over):
    """The passing attempt-3 retrieval (AUTO_SELECTED, no card key). `over` changes exactly one thing."""
    card = "probe-auto-selected-card-20261221"
    sel = over.get("selected", card)
    selection = {"mode": over.get("mode", "AUTO"), "rule": "FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN",
                 "selected_id": over.get("selection_selected_id", sel), "tied_eligible": []}
    results = [{"id": sel, "status": over.get("status", "VERIFIED_BOUNDED")}]
    if over.get("selected_not_in_results"):
        results = [{"id": "probe-other-card-20261221", "status": "VERIFIED_BOUNDED"}]
    receipt = {"decision": over.get("decision", "FOUND"), "reason": over.get("reason", "AUTO_SELECTED"),
               "selected": sel, "results": results, "selection": selection,
               "query": over.get("receipt_query", K["QUERY"]), "requested_id": over.get("requested_id"),
               "selected_entered_on_tie": False, "selected_tied_with": [], "corpus_manifest_sha256": "0" * 64}
    raw = json.dumps(receipt).encode()
    eb = engine_blobs_here(K, runner)
    meta = {"library_sha": over.get("library_sha", K["LIB_SHA"]), "cards_in_corpus": 1,
            "engine_run_outcome": over.get("outcome", "DONE"), "receipt_sha256": "1" * 64,
            "receipt_file_sha256": over.get("receipt_file_sha256", sha(raw)),
            "protocol_blob": over.get("protocol_blob", blob((runner.parent / K["PROTOCOL"]).read_bytes())),
            "engine_blobs": over.get("engine_blobs", eb),
            "payload_keys": over.get("payload_keys", ["experience_query", "n"]),
            "self_reference_cards": [], "self_reference_e9_cards": over.get("selfref_e9", []),
            "self_reference_in_window": [], "query": over.get("meta_query", K["QUERY"]),
            "selected_id": sel, "ties": {"tied_eligible": [], "selected_entered_on_tie": False, "selected_tied_with": []}}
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


def run_arm(runner, K, retrieval, reuse_dir, adm, argv_extra=()):
    """retrieval=(raw, meta) for the fresh path; reuse_dir=a dir for --retrieved; adm=dict, str, or None."""
    calls, work_of = [], [None]
    tmp = Path(tempfile.mkdtemp(prefix="e9probe3-"))
    work = tmp / "work"
    (tmp / "lib").mkdir()
    work_of[0] = work
    extra = list(argv_extra)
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
    if argv_extra:  # the --card arm: argparse must refuse (exit 2) before the harness writes anything
        refused = end == "SystemExit(2)" and not log_text
        reason = "argparse refused --card" if refused else ""
    shutil.rmtree(tmp, ignore_errors=True)
    _real.run([GIT, "worktree", "prune"], cwd=runner.parent.parent, capture_output=True)
    effects = [c for c in calls if (c[0] == "git" and "push" in c) or (c[0] == "gh" and c[1] != "GET")
               or (c[0] in ("child", "other") and c[1] != "retrieve")]
    return {"end": end, "effects": effects, "refused": refused, "reason": reason.strip()}


def arms(K, runner):
    f = lambda **o: fixture(K, runner, **o)
    real = runner.parent / "attempt2" / "retrieval"
    eb = engine_blobs_here(K, runner)
    other_eb = dict(eb, **{"runtime.py": "experience-r05:" + "0" * 40})
    sel = "probe-auto-selected-card-20261221"
    A = []
    for name, o in [("NO_EXPERIENCE", {"outcome": "NO_EXPERIENCE", "decision": "NO_EXPERIENCE"}),
                    ("SEARCH_FAILED", {"outcome": "SEARCH_FAILED", "decision": "SEARCH_FAILED"}),
                    ("outcome null", {"outcome": None}), ("FAILED but FOUND", {"outcome": "FAILED"}),
                    ("unknown word", {"outcome": "MAYBE", "decision": "MAYBE"}),
                    ("reason REQUESTED not AUTO", {"reason": "REQUESTED"}),
                    ("selection mode not AUTO", {"mode": "REQUESTED"}),
                    ("selection.selected_id differs", {"selection_selected_id": "probe-other-card-20261221"}),
                    ("selected not in results", {"selected_not_in_results": True}),
                    ("requested_id filled", {"requested_id": sel}),
                    ("card key in payload", {"payload_keys": ["experience_card", "experience_query", "n"]}),
                    ("payload_keys missing", {"payload_keys": None}),
                    ("status not VERIFIED_BOUNDED", {"status": "SOURCE_ONLY"}),
                    ("selected card self-referencing", {"selfref_e9": [sel]}),
                    ("receipt from another query", {"receipt_query": "other query"}),
                    ("meta from another query", {"meta_query": "other query"}),
                    ("meta from another corpus", {"library_sha": "f" * 40}),
                    ("meta from another protocol blob", {"protocol_blob": "3" * 40}),
                    ("meta from other engine files", {"engine_blobs": other_eb})]:
        A.append(("refuse:fresh:" + name, f(**o), None, ADM, False, ()))
    for name, adm in [("no admission", None), ("admission not JSON", "{nope"),
                      ("MAAT not RELEVANT", dict(ADM, maat_verdict="NOT_RELEVANT")),
                      ("trigger not linked", dict(ADM, trigger_ref="chat")),
                      ("SEMER record not linked", dict(ADM, semer_ref="chat")),
                      ("SEMER verdict breaks row", dict(ADM, semer_verdict="WORKS | x"))]:
        A.append(("refuse:fresh:" + name, f(), None, adm, False, ()))
    A.append(("refuse:reuse:receipt sha mismatch", None, f(receipt_file_sha256="2" * 64), ADM, False, ()))
    A.append(("refuse:reuse:other protocol blob", None, f(protocol_blob="3" * 40), ADM, False, ()))
    A.append(("refuse:reuse:other engine files", None, f(engine_blobs=other_eb), ADM, False, ()))
    A.append(("refuse:reuse:REAL attempt-2 retrieval", None, real, ADM, False, ()))
    A.append(("refuse:argv:--card given", f(), None, ADM, False, ("--card", sel)))
    A.append(("control:fresh", f(), None, ADM, True, ()))
    A.append(("control:reuse", None, f(), ADM, True, ()))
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
    for name, retrieval, reuse, adm, is_control, argv_extra in arms(K, runner):
        r = run_arm(runner, K, retrieval, reuse, adm, argv_extra)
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
