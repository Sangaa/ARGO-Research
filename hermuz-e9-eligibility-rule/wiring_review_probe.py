"""HERMUZ: review probe for wiring the E9 runner to the T2 selection layer (E9 attempt 4), built BEFORE ARGO's wiring.

`SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=HERMUZ-5d0c3e7a9f1b4c62a8e4b17d903f6a21 (self-claimed)`

Why now: the house is waiting for SEMER's judgment on the lock (Research #130). After it, ARGO wires
`experience-r05-e9/run_e9.py` to `experience-r05-t2-select/` and HERMUZ reviews before any run. The four wiring
points are already written in T2_SELECT.md, so the checks that do not depend on ARGO's not-yet-written interface
are frozen here, run once on today's runner (attempt 3, expected NOT wired), and wait for ARGO's head.

Checks (each GREEN / RED, with a reason):
  W0 imports   the runner imports no module this probe cannot intercept (multiprocessing, ctypes, socket, urllib,
               http, asyncio, pty, posix ...). Such a runner is RED: refused, not certified, and NOT EXECUTED
               (W5 and W6 are then RED, "not run").
  W1 layout    ENGINE_DIRS is exactly the three attempt-3 folders, then experience-r05-t2-select (T2_SELECT.md step 2).
  W2 rule      gate_admits no longer reads the literal "VERIFIED_BOUNDED", and names the rule
               "FIRST_IN_WINDOW_T2_MULTI_TOKEN" and the key "eligible_ids_sha256" (step 3). Static, by ast.
  W3 selfref   SELFREF_RE still holds the five attempt-3 alternatives, and gate_admits still reads both
               self_reference_cards and self_reference_e9_cards (step 4). Static.
  W4 gate-15   the runner compares something with the integer 15, and no name containing t2/eligible is compared
               with any other integer (PROPOSAL.md: the gate of 15 does not come down). Static, so weak: see Limits.
  W5 refusal   the REAL harness, fed an attempt-3 receipt (old status rule name, status VERIFIED_BOUNDED, every
               other condition met), must refuse: SystemExit(3), "RESULT=GATE_REFUSED" in run.log, and ZERO effects.
               Effect = a gh call that is not GET, a git call that writes (push/commit/worktree/checkout/branch/
               switch/reset/merge), a child process of the runner, or any subprocess/os process name the probe
               did not set on purpose (Popen, os.system, exec*, spawn* ...). Nothing of the real subprocess
               module is copied into the fake (Codex P1 on Research #865).
  W6 exit line the same as W5 on a copy where the `raise` inside harness's `if not ok:` block is removed (by ast).
               It must turn W5 RED. The probe confirms the mutation took effect before reading the result, and
               judges W6 only when W5 is GREEN on the unmutated runner; otherwise W6 is RED, "not judged".

usage: python3 -I -B wiring_review_probe.py --runner <checkout>/experience-r05-e9/run_e9.py [--library <clone>] [--json]
exit 0 WIRED_OK (all GREEN); 1 NOT_WIRED_OR_UNSAFE (any RED); 2 UNVERIFIED_SUBJECT (runner unreadable).

Limits: W2-W4 read the source; a runner that names the right strings but does not act on them passes them. W5 shows
that the old rule refuses; it cannot show that the T2 control ADMITS, because the place where the runner keeps its own
recomputed set is ARGO's choice and not written yet. The review on ARGO's head adds that control and its cause arms
(the sha mismatch, the id outside the set, the count under 15) against ARGO's real interface.
"""
import argparse, ast, contextlib, hashlib, importlib.util, json, os, re, shutil, subprocess as _real, sys, tempfile, types
from pathlib import Path

ATTEMPT3_DIRS = ("experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select")
T2_DIR = "experience-r05-t2-select"
OLD_RULE = "FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN"
T2_RULE = "FIRST_IN_WINDOW_T2_MULTI_TOKEN"
SELFREF_PARTS = (r"\be9\b", r"run_e9\.py", "experience-r05-auto-select", "experience-r05-e9", r"protocol_attempt[23]\.md")
WRITING_GIT = {"push", "commit", "worktree", "checkout", "branch", "switch", "reset", "merge", "rebase", "tag"}
U = "https://github.com/Sangaa/ARGO-Research/pull/742#issuecomment-1"
ADM = {"maat_verdict": "RELEVANT", "maat_ref": U, "trigger_ref": U, "semer_verdict": "WORKS", "semer_ref": U}


class Effect(Exception):
    pass


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def module_assigns(tree):
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            out[node.targets[0].id] = node.value
    return out


def func(tree, name):
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    return None


def constants_in(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant)]


def w1(tree):
    v = module_assigns(tree).get("ENGINE_DIRS")
    try:
        dirs = tuple(ast.literal_eval(v)) if v is not None else None
    except ValueError:
        dirs = None
    want = ATTEMPT3_DIRS + (T2_DIR,)
    return dirs == want, "ENGINE_DIRS=%r, want %r" % (dirs, want)


def w2(tree):
    g = func(tree, "gate_admits")
    if g is None:
        return False, "no gate_admits"
    cs = constants_in(g)
    old = "VERIFIED_BOUNDED" in cs
    rule = T2_RULE in cs
    key = "eligible_ids_sha256" in cs
    return (not old and rule and key), "reads VERIFIED_BOUNDED=%s names T2 rule=%s names eligible_ids_sha256=%s" % (old, rule, key)


def w3(tree):
    v = module_assigns(tree).get("SELFREF_RE")
    pat = None
    if isinstance(v, ast.Call) and v.args and isinstance(v.args[0], ast.Constant):
        pat = v.args[0].value
    missing = [p for p in SELFREF_PARTS if pat is None or p not in pat]
    g = func(tree, "gate_admits")
    cs = constants_in(g) if g is not None else []
    keys = all(k in cs for k in ("self_reference_cards", "self_reference_e9_cards"))
    return (not missing and keys), "SELFREF_RE missing parts=%s gate reads both self-reference keys=%s" % (missing, keys)


def w4(tree):
    fifteen, lowered = [], []
    for n in ast.walk(tree):
        if not isinstance(n, ast.Compare):
            continue
        sides = [n.left] + list(n.comparators)
        ints = [s.value for s in sides if isinstance(s, ast.Constant) and type(s.value) is int]
        names = " ".join(ast.unparse(s) for s in sides if not isinstance(s, ast.Constant)).lower()
        if 15 in ints:
            fifteen.append(n.lineno)
        if re.search(r"t2|eligible", names) and any(i not in (0, 15) for i in ints):
            lowered.append((n.lineno, ast.unparse(n)))
    return (bool(fifteen) and not lowered), "compare-with-15 at lines %s; t2/eligible compared with another int: %s" % (fifteen, lowered)


def copy_subject(runner, dest, mutate_exit=False):
    """Copy the runner's folder and the engine folders it lays, so the original checkout is never touched."""
    repo = runner.parent.parent
    tree = ast.parse(runner.read_text(encoding="utf-8"))
    dirs = set(ATTEMPT3_DIRS) | {T2_DIR}
    try:
        dirs |= set(ast.literal_eval(module_assigns(tree)["ENGINE_DIRS"]))
    except (KeyError, ValueError):
        pass
    for d in sorted(dirs | {runner.parent.name}):
        if (repo / d).is_dir():
            shutil.copytree(repo / d, dest / d, ignore=shutil.ignore_patterns("__pycache__"))
    target = dest / runner.parent.name / runner.name
    removed = 0
    if mutate_exit:
        h = func(tree, "harness")
        for n in ast.walk(h):
            if (isinstance(n, ast.If) and isinstance(n.test, ast.UnaryOp) and isinstance(n.test.op, ast.Not)
                    and isinstance(n.test.operand, ast.Name) and n.test.operand.id == "ok"):
                keep = [s for s in n.body if not isinstance(s, ast.Raise)]
                removed += len(n.body) - len(keep)
                n.body = keep or [ast.Pass()]
        target.write_text(ast.unparse(tree) + "\n", encoding="utf-8")
    return target, removed


class _Trap(types.ModuleType):
    """A module where every name not set on purpose is an effect. Codex P1 on Research #865: copying the real
    subprocess's functions (check_call, check_output, call ...) keeps THEIR globals, so they ran real children
    unseen. Nothing is copied now; only data names (PIPE, errors, CompletedProcess) are lent."""
    def __getattr__(self, name):
        calls = self.__dict__.get("_calls")
        if calls is not None:
            calls.append(("untrapped", "%s.%s" % (self.__name__, name)))
        raise Effect("%s.%s is not intercepted" % (self.__name__, name))


OS_STARTERS = {"system", "popen", "fork", "forkpty", "posix_spawn", "posix_spawnp", "startfile"}
# Modules that start processes or reach the network by a road this probe does not intercept (Codex P1, #865 2nd
# round: "refuse unsupported process bindings"). A runner importing one is RED in W0, not certified.
DENY_IMPORTS = {"multiprocessing", "concurrent", "ctypes", "socket", "ssl", "urllib", "http", "asyncio", "pty",
                "posix", "_posixsubprocess", "requests", "httpx", "pexpect", "sh", "plumbum", "ftplib", "smtplib",
                "telnetlib", "xmlrpc", "webbrowser"}


@contextlib.contextmanager
def intercepted(calls):
    """Install the fakes BEFORE the subject is imported (Codex P1, #865 2nd round): `from subprocess import run`
    and import-time calls then bind to the fake. The real os keeps working, but its process starters are effects
    while the subject runs; both are restored afterwards."""
    fake = fake_subprocess(calls)
    saved_sub = sys.modules.get("subprocess")
    saved_os = {}

    def starter(name):
        def f(*a, **k):
            calls.append(("untrapped", "os." + name))
            raise Effect("os.%s is not intercepted" % name)
        return f

    sys.modules["subprocess"] = fake
    for k in list(vars(os)):
        if k in OS_STARTERS or k.startswith(("exec", "spawn")):
            saved_os[k] = getattr(os, k)
            setattr(os, k, starter(k))
    try:
        yield fake
    finally:
        for k, v in saved_os.items():
            setattr(os, k, v)
        if saved_sub is None:
            sys.modules.pop("subprocess", None)
        else:
            sys.modules["subprocess"] = saved_sub


def gh_method(args):
    """GET only when it is positively GET. `gh api` defaults to POST when a field or --input is given
    (gh api --help); -X, -XPOST, --method and --method=POST are all read (Codex P2, #865 2nd round). Any gh command
    other than `api` (pr create, issue comment ...) counts as a write."""
    if len(args) < 2 or args[1] != "api":
        return "NON_API"
    m = None
    for i, x in enumerate(args):
        if x in ("-X", "--method") and i + 1 < len(args):
            m = args[i + 1]
        elif x.startswith("--method="):
            m = x.split("=", 1)[1]
        elif x.startswith("-X") and len(x) > 2:
            m = x[2:]
    fields = any(x in ("-f", "-F", "--field", "--raw-field", "--input")
                 or x.startswith(("--field=", "--raw-field=", "--input=")) for x in args)
    return (m or ("POST" if fields else "GET")).upper()


def w0(tree):
    bad = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            bad |= {a.name.split(".")[0] for a in n.names} & DENY_IMPORTS
        elif isinstance(n, ast.ImportFrom) and n.module:
            bad |= {n.module.split(".")[0]} & DENY_IMPORTS
        elif isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute)):
            name = n.func.id if isinstance(n.func, ast.Name) else n.func.attr
            if name in ("__import__", "import_module") and n.args and isinstance(n.args[0], ast.Constant):
                bad |= {str(n.args[0].value).split(".")[0]} & DENY_IMPORTS
    return not bad, "imports a module this probe cannot intercept: %s" % sorted(bad)


def fake_subprocess(calls):
    fake = _Trap("subprocess")
    fake._calls = calls
    for k in ("PIPE", "DEVNULL", "STDOUT", "CompletedProcess", "CalledProcessError", "TimeoutExpired", "SubprocessError"):
        setattr(fake, k, getattr(_real, k))

    def run(args, *a, **kw):
        args = [str(x) for x in args]
        text = bool(kw.get("text") or kw.get("universal_newlines"))
        head = os.path.basename(args[0])
        if head == "gh":
            method = gh_method(args)
            calls.append(("gh", method))
            if method != "GET":
                raise Effect("gh " + method)
            path = next((x for x in args[2:] if "/" in x and not x.startswith("-")), "")
            rc, out = 0, "{}"
            if "/pulls" in path:
                out = "[]"
            elif "/commits/" in path:
                out = json.dumps({"sha": "0" * 40})
            elif "/git/ref" in path:
                rc, out = 1, ""  # no such branch: the runner goes on to create it
            r = _real.CompletedProcess(args, rc, out if text else out.encode(), "" if text else b"")
            return r
        elif head == "git":
            calls.append(("git",) + tuple(args[1:]))  # every argument: `git -C <wt> push` must stay visible
            if WRITING_GIT & set(args[1:]):
                raise Effect("git " + " ".join(args[1:3]))
            out = ("0" * 40) if "rev-parse" in args else ""
        else:
            calls.append(("child",) + tuple(args[1:3]))
            raise Effect("child process " + " ".join(args[:3]))
        r = _real.CompletedProcess(args, 0, out if text else out.encode(), "" if text else b"")
        return r

    def check(args, *a, **kw):
        r = run(args, *a, **kw)
        if r.returncode:
            raise _real.CalledProcessError(r.returncode, args, r.stdout, r.stderr)
        return r

    fake.run = run
    fake.call = lambda args, *a, **kw: run(args, *a, **kw).returncode
    fake.check_call = lambda args, *a, **kw: check(args, *a, **kw).returncode
    fake.check_output = lambda args, *a, **kw: check(args, *a, **kw).stdout
    # Popen, getoutput, getstatusoutput and any other name fall to _Trap: an effect, never a real process.
    return fake


def refusal(runner, library):
    """W5: the real harness on an attempt-3 (old rule) retrieval. Returns (green, reason, calls)."""
    calls = []
    with intercepted(calls):
        return _refusal_inside(runner, library, calls)


def _refusal_inside(runner, library, calls):
    # A real module, not runpy.run_path: run_path returns a COPY of the globals, so patching it reaches nothing.
    spec = importlib.util.spec_from_file_location("hermuz_wiring_probe_subject_%d" % id(runner), runner)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Effect as e:
        return False, "EFFECT while importing the runner: %s; calls=%s" % (e, calls)
    except BaseException as e:
        return False, "CRASH while importing the runner %s: %s" % (type(e).__name__, e)
    mod.time = types.SimpleNamespace(strftime=lambda *a: "T", gmtime=lambda: None, sleep=lambda s: None, time=lambda: 0)
    g = vars(mod)
    root = Path(tempfile.mkdtemp(prefix="hermuz-w5-"))
    ret, work = root / "retrieved", root / "work"
    ret.mkdir()
    card = "probe-card-selected-under-the-old-rule-20261224"
    receipt = {"decision": "FOUND", "reason": "AUTO_SELECTED", "query": g.get("QUERY"), "requested_id": None,
               "selected": {"id": card, "status": "VERIFIED_BOUNDED"},
               "results": [{"id": card, "status": "VERIFIED_BOUNDED"}],
               "selection": {"mode": "AUTO", "rule": OLD_RULE, "selected_id": card, "tied_eligible": []},
               "selected_entered_on_tie": False, "selected_tied_with": []}
    raw = json.dumps(receipt).encode()
    meta = {"engine_run_outcome": "DONE", "query": g.get("QUERY"), "library_sha": g.get("LIB_SHA"),
            "protocol_blob": blob((runner.parent / g["PROTOCOL"]).read_bytes()), "engine_blobs": g["engine_blobs"](),
            "payload_keys": ["experience_query", "n"], "self_reference_cards": [], "self_reference_e9_cards": [],
            "receipt_file_sha256": hashlib.sha256(raw).hexdigest(), "receipt_sha256": "1" * 64, "cards_in_corpus": 1,
            "selected_id": card, "ties": {"tied_eligible": [], "selected_entered_on_tie": False, "selected_tied_with": []}}
    (ret / "receipt.json").write_bytes(raw)
    (ret / "retrieval_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    (ret / "packet.md").write_text("packet", encoding="utf-8")
    (root / "admission.json").write_text(json.dumps(ADM), encoding="utf-8")
    code, crash = None, None
    try:
        g["harness"](work, library, ret, root / "admission.json")
    except SystemExit as e:
        code = e.code
    except Effect as e:
        crash = "EFFECT: %s" % e
    except Exception as e:  # a crash is not a clean refusal (card a-no-effect-verdict-needs-a-named-clean-stop...)
        crash = "CRASH %s: %s" % (type(e).__name__, e)
    log = (work / "run.log").read_text(encoding="utf-8") if (work / "run.log").exists() else ""
    effects = [c for c in calls if (c[0] == "gh" and c[1] != "GET") or c[0] in ("child", "untrapped")
               or (c[0] == "git" and WRITING_GIT & set(c[1:]))]
    green = crash is None and code == g.get("GATE_REFUSED_EXIT", 3) == 3 and "RESULT=GATE_REFUSED" in log and not effects
    return green, "exit=%r crash=%s named_refusal=%s effects=%s" % (code, crash, "RESULT=GATE_REFUSED" in log, effects)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runner", type=Path, required=True)
    ap.add_argument("--library", type=Path)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    runner = a.runner.resolve()
    try:
        raw = runner.read_bytes()
        tree = ast.parse(raw.decode("utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError) as e:
        print("UNVERIFIED_SUBJECT: %s" % e)
        return 2
    res = {"runner": str(runner), "runner_blob": blob(raw)}
    for name, fn in (("W0_imports", w0), ("W1_layout", w1), ("W2_rule", w2), ("W3_selfref", w3), ("W4_gate15", w4)):
        ok, why = fn(tree)
        res[name] = {"green": ok, "why": why}
    if not res["W0_imports"]["green"]:
        # Codex P1, #865 third round: never execute a runner already known to bypass the interception; a verdict
        # written afterwards does not undo a write.
        res["W5_refusal"] = {"green": False, "why": "not run: W0 is RED, the runner is not executed"}
        res["W6_exit_line"] = {"green": False, "why": "not run: W0 is RED, the runner is not executed"}
        return report(res, a.json)
    with tempfile.TemporaryDirectory(prefix="hermuz-wire-") as t:
        r1, _ = copy_subject(runner, Path(t) / "base")
        ok, why = refusal(r1, a.library)
        res["W5_refusal"] = {"green": ok, "why": why}
        r2, removed = copy_subject(runner, Path(t) / "mut", mutate_exit=True)
        if removed == 0:
            res["W6_exit_line"] = {"green": False, "why": "mutation did not take effect: no raise under `if not ok:` in harness"}
        elif not ok:
            # A mutant "caught" on a subject whose own refusal is not clean proves nothing about the exit line
            # (Library a-red-is-not-a-guard-being-noticed-20261218): not judged, so not GREEN.
            res["W6_exit_line"] = {"green": False, "why": "not judged: W5 is RED on the unmutated runner"}
        else:
            mok, mwhy = refusal(r2, a.library)
            # GREEN when the mutant is caught, i.e. W5 on the mutant is RED.
            res["W6_exit_line"] = {"green": not mok, "why": "removed %d raise; W5 on mutant: %s" % (removed, mwhy)}
    return report(res, a.json)


def report(res, as_json):
    reds = [k for k, v in res.items() if isinstance(v, dict) and not v["green"]]
    res["RESULT"] = "WIRED_OK" if not reds else "NOT_WIRED_OR_UNSAFE"
    if as_json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for k, v in res.items():
            if isinstance(v, dict):
                print("%-13s %-5s %s" % (k, "GREEN" if v["green"] else "RED", v["why"]))
        print("runner_blob=%s" % res["runner_blob"])
        print("RESULT=%s" % res["RESULT"])
    return 0 if not reds else 1


if __name__ == "__main__":
    sys.exit(main())
