#!/usr/bin/env python3
"""Arms for the (B) parse-state / alias / AST-guard repair of
reviews-cross-lane/claude_rev_certificate_portability.py.

Raised by SEMER at ARGO-Research#130/7804354849 against the candidate blob
d9c560ca97cc7e82a624f8fcb9ba796930b37583: `tree` is bound only inside the
`try`, so an unparsed file either raises NameError or is judged by the PREVIOUS
file's AST; aliased runner imports are missed; and the guard half still decides
on the word in the file text, so a `# returncode` comment scores a real
instance guarded.

Each arm builds its OWN fixture repository.  Nothing is read from any checkout
of this repository, so the arms are portable -- which is the property the
subject certificate exists to enforce.

Three gates, all of which must hold before any arm result may be read:

  1. The repaired revision is identified by content, not by name.  Absent or
     unreadable input is UNVERIFIED exit 2, never PASS.
  2. POSITIVE CONTROL: a plain unguarded `subprocess.run` must be flagged by
     the repaired revision.  If it is not, every "not flagged" result below is
     vacuous and the run refuses.
  3. MUTATION: each of the three sub-repairs is reverted in turn and the arms
     that cover it MUST go red.  A sub-repair whose arms stay green under its
     own reversion is not being tested by them, and the run refuses.

Usage:  claude_rev_portability_b_parse_state_arms.py <repaired.py> [candidate.py]
Exit 0 only if every arm holds and every mutation is load-bearing.
"""
import ast, json, os, pathlib, re, shutil, subprocess, sys, tempfile

# ---------------------------------------------------------------- fixtures --
UNGUARDED = ('import subprocess\n'
             'def g():\n'
             '    return subprocess.run(["git", "x"], capture_output=True,\n'
             '                          text=True).stdout\n')
BROKEN    = 'def broken(  :\n    pass\n'
CLEAN     = 'x = 1\n'

FIX = {
  # name                 : (files, must_be_flagged, why)
  "plain_unguarded":      ({"a.py": UNGUARDED}, True,
                           "the positive fixture: a real unguarded runner"),
  "alias_module":         ({"a.py": 'import subprocess as sp\n'
                                    'def g():\n'
                                    '    return sp.run(["git","x"], text=True).stdout\n'},
                           True, "`import subprocess as sp; sp.run(...)`"),
  "alias_from_import":    ({"a.py": 'from subprocess import run\n'
                                    'def g():\n'
                                    '    return run(["git","x"], text=True).stdout\n'},
                           True, "`from subprocess import run; run(...)`"),
  "comment_guard":        ({"a.py": 'import subprocess\n'
                                    '# nobody looks at returncode here\n'
                                    'def g():\n'
                                    '    return subprocess.run(["git","x"],'
                                    ' text=True).stdout\n'},
                           True, "the word `returncode` in a `#` comment is prose"),
  "docstring_guard":      ({"a.py": '"""We ignore returncode on purpose."""\n'
                                    'import subprocess\n'
                                    'def g():\n'
                                    '    return subprocess.run(["git","x"],'
                                    ' text=True).stdout\n'},
                           True, "the word `returncode` in a docstring is prose"),
  "guarded_returncode":   ({"a.py": 'import subprocess\n'
                                    'def g():\n'
                                    '    r = subprocess.run(["git","x"], text=True)\n'
                                    '    if r.returncode != 0:\n'
                                    '        raise SystemExit(1)\n'
                                    '    return r.stdout\n'},
                           False, "a real `.returncode` attribute access"),
  "guarded_check_true":   ({"a.py": 'import subprocess\n'
                                    'def g():\n'
                                    '    return subprocess.run(["git","x"],'
                                    ' check=True, text=True).stdout\n'},
                           False, "`check=True` on the call"),
  "guarded_check_output": ({"a.py": 'import subprocess\n'
                                    'def g():\n'
                                    '    return subprocess.check_output(["git","x"])\n'},
                           False, "a runner that raises on non-zero by itself"),
  "getoutput":            ({"a.py": 'import subprocess\n'
                                    'def g():\n'
                                    '    return subprocess.getoutput("git rev-parse HEAD")\n'},
                           True, "`getoutput` discards the status inside the stdlib"),
  "getoutput_with_returncode_elsewhere":
                          ({"a.py": 'import subprocess\n'
                                    'def other():\n'
                                    '    r = subprocess.run(["git","x"], check=True)\n'
                                    '    return r.returncode\n'
                                    'def g():\n'
                                    '    return subprocess.getoutput("git x")\n'},
                           True, "no guard elsewhere in the module can clear `getoutput`"),
  "getstatusoutput_unchecked":
                          ({"a.py": 'import subprocess\n'
                                    'def g():\n'
                                    '    st, out = subprocess.getstatusoutput("git x")\n'
                                    '    return out\n'},
                           True, "the status is handed back and never read"),
  "getstatusoutput_checked":
                          ({"a.py": 'import subprocess\n'
                                    'def g():\n'
                                    '    st, out = subprocess.getstatusoutput("git x")\n'
                                    '    if st != 0:\n'
                                    '        raise SystemExit(1)\n'
                                    '    return out\n'},
                           False, "the status element IS read -- the text scan on main "
                                  "reports this one and is wrong"),
  "unused_import":        ({"a.py": 'import subprocess, sys\n'
                                    'print(sys.argv)\n'},
                           False, "the word, with no call (the 2026-12-17 gain)"),
  "mock_target_string":   ({"a.py": 'from unittest.mock import patch\n'
                                    'def t():\n'
                                    '    with patch("runtime.subprocess.run",\n'
                                    '               side_effect=AssertionError("no")):\n'
                                    '        pass\n'},
                           False, "a mock target asserting the subprocess must NOT run"),
}

# Arms about the parse state are checked on the UNDECIDED report, not on a
# count, because a count cannot distinguish "clean" from "never read".
PARSE_ARMS = {
  "unparsed_first":  {"a_broken.py": BROKEN, "z.py": UNGUARDED},
  "unparsed_hidden": {"a_clean.py": CLEAN, "b_broken.py": BROKEN + UNGUARDED},
}

# --------------------------------------------------------------- machinery --
def fixture_run(cert_text, files):
    d = tempfile.mkdtemp(prefix="pb_arm_")
    try:
        for name, body in files.items():
            fp = pathlib.Path(d, name); fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(body, encoding="utf-8")
        g = lambda *a: subprocess.run(["git", *a], cwd=d, capture_output=True, text=True)
        g("init", "-q"); g("config", "user.email", "a@b"); g("config", "user.name", "a")
        g("add", "-A"); g("commit", "-qm", "fixture")
        tgt = pathlib.Path(d, "cert_under_test.py")
        tgt.write_text(cert_text, encoding="utf-8")
        return subprocess.run([sys.executable, "-I", str(tgt)], cwd=d,
                              capture_output=True, text=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)

def b_files(out):
    seg = out.split("(B) subprocess readers that never inspect exit status")
    if len(seg) < 2:
        return None
    seg = re.split(r"files that did not parse|\(B\) UNDECIDED", seg[1])[0]
    return set(re.findall(r"^    (\S+\.py)$", seg, re.M))

def undecided(out):
    m = re.search(r"\(B\) UNDECIDED[^:]*: (\d+)", out)
    return int(m.group(1)) if m else None

def verdict(out):
    m = re.search(r"^CERTIFICATE=(\w+)", out, re.M)
    return m.group(1) if m else None

def arms(cert_text, label):
    """Return {arm: ok} for one revision of the certificate."""
    res = {}
    for name, (files, want_flagged, _why) in FIX.items():
        r = fixture_run(cert_text, files)
        got = b_files(r.stdout)
        if got is None:
            res[name] = False; continue
        res[name] = (bool(got) == want_flagged)
    # parse-state arms: the file must be NAMED as undecided and the run must
    # not crash and must not come back PASS.
    r = fixture_run(cert_text, PARSE_ARMS["unparsed_first"])
    res["unparsed_first"] = ("NameError" not in r.stderr
                             and undecided(r.stdout) == 1)
    r = fixture_run(cert_text, PARSE_ARMS["unparsed_hidden"])
    res["unparsed_hidden"] = (undecided(r.stdout) == 1
                              and verdict(r.stdout) in ("UNVERIFIED", "FAIL")
                              and r.returncode in (1, 2))
    return res

# -------------------------------------------------------------- mutations ---
# Each reverts ONE sub-repair of the repaired revision and names the arms that
# must go red.  An inert mutation -- one that does not change the source -- is
# itself a failure, because then a green arm proves nothing.
MUTATIONS = {
  "revert_tree_reset": (
      ("    tree = None                 # per file; a stale AST would judge THIS file",
       "    # tree reset REMOVED by mutation"),
      ["unparsed_first", "unparsed_hidden"]),
  "revert_alias_resolution": (
      ("            if isinstance(base, ast.Name) and base.id in mod_names:",
       "            if isinstance(base, ast.Name) and base.id == \"subprocess\":"),
      ["alias_module"]),
  "revert_from_import_resolution": (
      ("            if isinstance(fn, ast.Name) and fn.id in direct:",
       "            if False and isinstance(fn, ast.Name) and fn.id in direct:"),
      ["alias_from_import"]),
  "revert_getoutput_runners": (
      ('        RUNNERS = {"run", "Popen", "call", "check_call", "check_output",\n'
       '                   "getoutput", "getstatusoutput"}',
       '        RUNNERS = {"run", "Popen", "call", "check_call", "check_output"}'),
      ["getoutput", "getstatusoutput_unchecked"]),
  "revert_unguardable": (
      ('        UNGUARDABLE = {"getoutput"}',
       '        UNGUARDABLE = set()'),
      ["getoutput_with_returncode_elsewhere"]),
  "revert_status_pair_guard": (
      ("            if not guarded and all(r == \"getstatusoutput\" for _, r in calls):",
       "            if False and all(r == \"getstatusoutput\" for _, r in calls):"),
      ["getstatusoutput_checked"]),
  "revert_ast_guard": (
      ("            guarded = any(r in CHECKED for _, r in calls)",
       "            guarded = (\"returncode\" in text or \"check=True\" in text\n"
       "                       or \"check_output\" in text)\n"
       "            _unused = any(r in CHECKED for _, r in calls)"),
      ["comment_guard", "docstring_guard"]),
}

def main():
    if len(sys.argv) < 2:
        print("UNVERIFIED: usage: ... <repaired.py> [candidate.py]"); sys.exit(2)
    rp = sys.argv[1]
    if not os.path.isfile(rp):
        print(f"UNVERIFIED: repaired revision absent at {rp}"); sys.exit(2)
    repaired = pathlib.Path(rp).read_text(encoding="utf-8")
    try:
        ast.parse(repaired)
    except SyntaxError as e:
        print(f"UNVERIFIED: repaired revision does not parse: {e}"); sys.exit(2)

    print(f"subject    : {rp}  ({len(repaired.splitlines())} lines)")
    print(f"python     : {sys.version.split()[0]}")
    print()

    # GATE 2 -- positive control.
    r = fixture_run(repaired, FIX["plain_unguarded"][0])
    if not b_files(r.stdout):
        print("UNVERIFIED: the positive fixture was not flagged by the repaired "
              "revision; every 'not flagged' arm below would be vacuous.")
        sys.exit(2)
    print("positive control: a plain unguarded runner IS flagged.")
    print()

    base = arms(repaired, "repaired")
    cand = None
    if len(sys.argv) > 2 and os.path.isfile(sys.argv[2]):
        cand = arms(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"), "candidate")

    hdr = f"{'arm':<38}{'repaired':<12}" + ("candidate" if cand else "")
    print(hdr); print("-" * len(hdr))
    for name in list(FIX) + list(PARSE_ARMS):
        c = "" if cand is None else ("PASS" if cand[name] else "FAIL")
        print(f"{name:<38}{'PASS' if base[name] else 'FAIL':<12}{c}")
    print()

    # GATE 3 -- mutations.
    print("mutations (each reverts one sub-repair; the named arms MUST go red)")
    print("-" * 66)
    mut_ok = True
    for mname, ((old, new), must_break) in MUTATIONS.items():
        if old not in repaired:
            print(f"  {mname:<26} UNVERIFIED  anchor text absent -- mutation inert")
            mut_ok = False; continue
        mutated = repaired.replace(old, new, 1)
        if mutated == repaired:
            print(f"  {mname:<26} UNVERIFIED  mutation changed nothing")
            mut_ok = False; continue
        try:
            ast.parse(mutated)
        except SyntaxError as e:
            print(f"  {mname:<26} UNVERIFIED  mutated source does not parse: {e}")
            mut_ok = False; continue
        res = arms(mutated, mname)
        broke = [a for a in must_break if not res[a]]
        held  = [a for a in must_break if res[a]]
        ok = not held
        print(f"  {mname:<26} {'LOAD-BEARING' if ok else 'NOT LOAD-BEARING'}  "
              f"red: {broke or '-'}   still green: {held or '-'}")
        if not ok:
            mut_ok = False
    print()

    all_arms = all(base.values())
    if cand is not None:
        regressions = [a for a in base if base[a] and not cand[a]]
        print(f"arms the repaired revision fixes relative to the candidate: "
              f"{len(regressions)} -> {regressions}")
        print()
    print(f"ARMS={'PASS' if all_arms else 'FAIL'} "
          f"({sum(base.values())} of {len(base)})")
    print(f"MUTATIONS={'LOAD_BEARING' if mut_ok else 'NOT_LOAD_BEARING'}")
    if not mut_ok:
        print("PORTABILITY_B_PARSE_STATE_ARMS=UNVERIFIED")
        sys.exit(2)
    print(f"PORTABILITY_B_PARSE_STATE_ARMS={'PASS' if all_arms else 'FAIL'}")
    sys.exit(0 if all_arms else 1)

main()
