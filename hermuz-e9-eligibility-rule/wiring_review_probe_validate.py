"""Validator for wiring_review_probe.py (HERMUZ). python3 -I -B hermuz-e9-eligibility-rule/wiring_review_probe_validate.py

It runs the probe on: today's runner (attempt 3, must come out NOT wired, with the exact RED/GREEN pattern below);
a SKETCH of a wired runner made here by text edits (must come out all GREEN); five one-part mutants of the
sketch, each of which must turn exactly the check it attacks RED; and four sketches that start a marker-writing
child through check_call, check_output, Popen and os.system (Codex P1 on #865): W5 must go RED and the marker
must not appear; then (second Codex round) a `from subprocess import run` binding, a child started at
import time, `gh api --method POST`, `gh api -f` (implicit POST), `gh pr create`, and an `import socket`; third round: a runner W0 refuses (`import posix` with an import-time posix.system child)
is not executed at all. The sketch is a fixture for this validator, not a
proposal for ARGO's code: ARGO chooses the real interface.
exit 0 PASS, 1 FAIL.
"""
import contextlib, io, json, shutil, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import wiring_review_probe as P

OLD_DIRS = 'ENGINE_DIRS = ("experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select")'
NEW_DIRS = 'ENGINE_DIRS = ("experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select", "experience-r05-t2-select")'
OLD_GATE = 'status == "VERIFIED_BOUNDED"'
NEW_GATE = ('selection.get("rule") == "FIRST_IN_WINDOW_T2_MULTI_TOKEN" and selection.get("eligible_ids_sha256") == '
            'meta.get("t2_ids_sha256") and len(meta.get("t2_ids") or []) >= 15 and sel_id in (meta.get("t2_ids") or [])')
HOOK = "    work.mkdir(parents=True, exist_ok=True)\n"
MARK = Path(tempfile.gettempdir()) / "hermuz-wiring-probe-marker-20261224"
_CODE = "open(%r, chr(119)).write(chr(120))" % str(MARK)
CHILD = "    %%s([sys.executable, '-c', %r])\n" % _CODE
OS_CHILD = "    os.system(%r)\n" % ('"%s" -c "%s"' % (sys.executable, _CODE))
IMPORTS = "from pathlib import Path\n"
GH = "    subprocess.run(['gh', 'api', %s'repos/Sangaa/ARGO-Research/issues/1/comments'], capture_output=True)\n"
RAISE = '        log(work, "RESULT=GATE_REFUSED (no branch, no PR): " + why)\n        raise SystemExit(GATE_REFUSED_EXIT)\n'


def subject(edits):
    t = Path(tempfile.mkdtemp(prefix="hermuz-wire-val-"))
    for d in P.ATTEMPT3_DIRS + (P.T2_DIR, "experience-r05-e9"):
        shutil.copytree(REPO / d, t / d, ignore=shutil.ignore_patterns("__pycache__"))
    r = t / "experience-r05-e9" / "run_e9.py"
    s = r.read_text(encoding="utf-8")
    for old, new in edits:
        if s.count(old) != 1:
            raise SystemExit("validator edit did not apply exactly once: %r" % old[:60])
        s = s.replace(old, new)
    r.write_text(s, encoding="utf-8")
    return r


def run(runner):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = P.main(["--runner", str(runner), "--json"])
    text = out.getvalue()
    res = json.loads(text[text.index("{\n"):])
    return code, {k: v["green"] for k, v in res.items() if isinstance(v, dict)}


ALL = ["W0_imports", "W1_layout", "W2_rule", "W3_selfref", "W4_gate15", "W5_refusal", "W6_exit_line"]
WIRED = [(OLD_DIRS, NEW_DIRS), (OLD_GATE, NEW_GATE)]
cases = [
    ("today's runner (attempt 3): not wired", [], 1, {"W1_layout", "W2_rule", "W4_gate15", "W5_refusal"}),
    ("sketch of a wired runner: all GREEN", WIRED, 0, set()),
    ("sketch, t2 folder not laid", [(OLD_GATE, NEW_GATE)], 1, {"W1_layout"}),
    ("sketch, gate still reads the status word", WIRED + [("sel_id not in selfref", 'sel_id not in selfref and status == "VERIFIED_BOUNDED"')], 1, {"W2_rule"}),
    ("sketch, self-reference part dropped", WIRED + [(r'|experience-r05-e9|', "|")], 1, {"W3_selfref"}),
    ("sketch, gate of 15 lowered to 10", [(OLD_DIRS, NEW_DIRS), (OLD_GATE, NEW_GATE.replace(">= 15", ">= 10"))], 1, {"W4_gate15"}),
    ("sketch, exit line removed", WIRED + [(RAISE, RAISE.split("\n")[0] + "\n")], 1, {"W5_refusal", "W6_exit_line"}),    # Codex P1 on #865: a child started through a subprocess convenience API or os must count as an effect.
    ("sketch, child via subprocess.check_call", WIRED + [(HOOK, HOOK + CHILD % "subprocess.check_call")], 1, {"W5_refusal"}),
    ("sketch, child via subprocess.check_output", WIRED + [(HOOK, HOOK + CHILD % "subprocess.check_output")], 1, {"W5_refusal"}),
    ("sketch, child via subprocess.Popen", WIRED + [(HOOK, HOOK + CHILD % "subprocess.Popen")], 1, {"W5_refusal"}),
    ("sketch, child via os.system", WIRED + [(HOOK, HOOK + OS_CHILD)], 1, {"W5_refusal"}),
    # Codex, #865 second round: a direct binding, an import-time call, gh writes not spelled -X, a foreign module.
    ("sketch, child via `from subprocess import run`", WIRED + [(IMPORTS, IMPORTS + "from subprocess import run as child_run\n"), (HOOK, HOOK + CHILD % "child_run")], 1, {"W5_refusal"}),
    ("sketch, child at import time", WIRED + [(IMPORTS, IMPORTS + CHILD.strip() % "subprocess.run" + "\n")], 1, {"W5_refusal"}),
    ("sketch, gh api --method POST", WIRED + [(HOOK, HOOK + GH % "'--method', 'POST', ")], 1, {"W5_refusal"}),
    ("sketch, gh api -f (implicit POST)", WIRED + [(HOOK, HOOK + GH % "'-f', 'body=x', ")], 1, {"W5_refusal"}),
    ("sketch, gh pr create", WIRED + [(HOOK, HOOK + "    subprocess.run(['gh', 'pr', 'create'], capture_output=True)\n")], 1, {"W5_refusal"}),
    ("sketch, imports socket", WIRED + [(IMPORTS, IMPORTS + "import socket\n")], 1, {"W0_imports", "W5_refusal"}),
    # Codex, #865 third round: a runner W0 refuses must not be executed at all.
    ("sketch, posix.system at import time", WIRED + [(IMPORTS, IMPORTS + "import posix\n" + OS_CHILD.strip().replace("os.system", "posix.system") + "\n")], 1, {"W0_imports", "W5_refusal"}),
]
bad = 0
for name, edits, want_code, want_red in cases:
    code, g = run(subject(edits) if edits else REPO / "experience-r05-e9" / "run_e9.py")
    red = {k for k in ALL if not g.get(k)}
    if "W5_refusal" in want_red:
        want_red = want_red | {"W6_exit_line"}  # W6 is judged only on a runner whose own refusal is clean
    leaked = MARK.exists()
    if leaked:
        MARK.unlink()
    ok = code == want_code and red == want_red and not leaked
    bad += not ok
    print("%-46s %s exit=%s red=%s%s" % (name, "ok " if ok else "BAD", code, sorted(red), " CHILD_RAN" if leaked else ""))
print("RESULT=%s (%d cases)" % ("PASS" if not bad else "FAIL", len(cases)))
sys.exit(1 if bad else 0)
