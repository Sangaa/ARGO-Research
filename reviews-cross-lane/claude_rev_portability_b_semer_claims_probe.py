#!/usr/bin/env python3
"""Execute SEMER's three claims (#130/7804354849) against the candidate (B) repair.

Each claim is run as a fixture repository of its own.  The subject revision's
blob identity is asserted against a pinned SHA before any arm runs; absent,
unreadable or wrong-blob input is UNVERIFIED exit 2, never PASS.
"""
import hashlib, os, pathlib, re, shutil, subprocess, sys, tempfile

CAND_SHA = "d9c560ca97cc7e82a624f8fcb9ba796930b37583"
MAIN_SHA = "ed080965232a86e1c4f87559476f0ff33dbc2cbe"

def blob(p):
    b = pathlib.Path(p).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()

def need(p, want, label):
    if not os.path.isfile(p):
        print(f"UNVERIFIED: {label} absent at {p}"); sys.exit(2)
    got = blob(p)
    if got != want:
        print(f"UNVERIFIED: {label} is blob {got}, pinned {want}"); sys.exit(2)
    print(f"  pinned {label}: {got}")
    return p

def run_cert(cert, files):
    """Build a fixture repo containing `files`, commit, run `cert` in it."""
    d = tempfile.mkdtemp(prefix="semer_arm_")
    try:
        for name, body in files.items():
            fp = pathlib.Path(d, name); fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(body, encoding="utf-8")
        g = lambda *a: subprocess.run(["git", *a], cwd=d, capture_output=True, text=True)
        g("init", "-q"); g("config", "user.email", "a@b"); g("config", "user.name", "a")
        g("add", "-A"); g("commit", "-qm", "fixture")
        tgt = pathlib.Path(d, "cert_under_test.py")
        shutil.copy(cert, tgt)
        r = subprocess.run([sys.executable, "-I", str(tgt)], cwd=d,
                           capture_output=True, text=True)
        return r
    finally:
        shutil.rmtree(d, ignore_errors=True)

UNGUARDED = ('import subprocess\n'
             'def g():\n'
             '    return subprocess.run(["git","x"], capture_output=True, text=True).stdout\n')
BROKEN    = 'def broken(  :\n    pass\n'
ALIASED   = ('import subprocess as sp\n'
             'def g():\n'
             '    return sp.run(["git","x"], capture_output=True, text=True).stdout\n')
COMMENTED = ('import subprocess\n'
             '# we do not look at returncode here, deliberately\n'
             'def g():\n'
             '    return subprocess.run(["git","x"], capture_output=True, text=True).stdout\n')

def bcount(out):
    m = re.search(r"\(B\) subprocess readers that never inspect exit status\n=+\n"
                  r"  files affected: (\d+)", out)
    return int(m.group(1)) if m else None

def main():
    if len(sys.argv) != 3:
        print("UNVERIFIED: usage: semer_claims_probe.py <main_rev.py> <candidate_rev.py>")
        sys.exit(2)
    main_rev = need(sys.argv[1], MAIN_SHA, "main revision")
    cand     = need(sys.argv[2], CAND_SHA, "candidate revision")
    print()
    verdicts = {}

    # CLAIM 1a -- unparsed file reached FIRST: candidate raises NameError.
    r = run_cert(cand, {"a_broken.py": BROKEN, "z_unguarded.py": UNGUARDED})
    first = "NameError" in r.stderr
    print(f"[1a] unparsed file first   -> rc={r.returncode} NameError={first}")
    verdicts["1a NameError when the unparsed file is first"] = first

    # CLAIM 1b -- unparsed file reached SECOND, after a clean parse that is
    # itself a (B) instance: the stale AST makes the unparsed file inherit the
    # previous file's calls.  Direction that matters: does a REAL instance get
    # hidden?  Fixture: clean guarded file first, broken file second that
    # CONTAINS a real unguarded call in text form -- it cannot be judged.
    r = run_cert(cand, {"a_unguarded.py": UNGUARDED,
                        "b_broken.py": BROKEN + UNGUARDED})
    stale = (r.returncode != 2 and "NameError" not in r.stderr)
    print(f"[1b] unparsed file second  -> rc={r.returncode} B={bcount(r.stdout)} "
          f"no-crash={stale}")
    verdicts["1b unparsed file silently decided by the previous file's AST"] = stale

    # Control for 1a/1b: the SAME fixtures against the revision on main, which
    # has no `tree is not None` gate at all.  If main also crashes, the defect
    # is not the repair's.
    r_m1 = run_cert(main_rev, {"a_broken.py": BROKEN, "z_unguarded.py": UNGUARDED})
    print(f"[1c] CONTROL main revision, same fixture -> rc={r_m1.returncode} "
          f"NameError={'NameError' in r_m1.stderr} B={bcount(r_m1.stdout)}")
    verdicts["1c the defect is introduced by the repair, not present on main"] = (
        "NameError" not in r_m1.stderr and r_m1.returncode in (0, 1))

    # CLAIM 1d -- THE DIRECTION THAT MATTERS.  A clean file with no subprocess
    # at all is parsed first; the unparsed file that follows it DOES contain a
    # real unguarded call.  The stale AST has no calls, so the candidate scores
    # the unparsed file clean and the real instance is HIDDEN.  main, which
    # decides (B) on the text, catches it.
    CLEAN = "x = 1\n"
    r_c = run_cert(cand,     {"a_clean.py": CLEAN, "b_broken.py": BROKEN + UNGUARDED})
    r_m = run_cert(main_rev, {"a_clean.py": CLEAN, "b_broken.py": BROKEN + UNGUARDED})
    print(f"[1d] stale AST HIDES a real instance -> candidate B={bcount(r_c.stdout)}  "
          f"main B={bcount(r_m.stdout)}")
    verdicts["1d stale AST hides a real (B) instance that main catches"] = (
        bcount(r_c.stdout) == 0 and bcount(r_m.stdout) == 1)

    # CLAIM 2 -- aliased import hides a real call in the candidate.
    r_c = run_cert(cand, {"aliased.py": ALIASED})
    r_m = run_cert(main_rev, {"aliased.py": ALIASED})
    print(f"[2 ] aliased import        -> candidate B={bcount(r_c.stdout)}  "
          f"main B={bcount(r_m.stdout)}")
    verdicts["2 candidate misses `import subprocess as sp; sp.run(...)`"] = (
        bcount(r_c.stdout) == 0 and bcount(r_m.stdout) == 1)

    # CLAIM 3 -- the word `returncode` in a COMMENT suppresses a real instance,
    # in BOTH revisions, because the guard test was never moved off the text.
    r_c = run_cert(cand, {"commented.py": COMMENTED})
    r_m = run_cert(main_rev, {"commented.py": COMMENTED})
    print(f"[3 ] `returncode` in a comment -> candidate B={bcount(r_c.stdout)}  "
          f"main B={bcount(r_m.stdout)}")
    verdicts["3 a `# returncode` comment suppresses a real instance in BOTH"] = (
        bcount(r_c.stdout) == 0 and bcount(r_m.stdout) == 0)

    # POSITIVE CONTROL -- the fixture that must be flagged by both, or the
    # whole probe is inert and every negative above is meaningless.
    r_c = run_cert(cand, {"plain.py": UNGUARDED})
    r_m = run_cert(main_rev, {"plain.py": UNGUARDED})
    ok = bcount(r_c.stdout) == 1 and bcount(r_m.stdout) == 1
    print(f"[+ ] POSITIVE CONTROL plain unguarded call -> candidate "
          f"B={bcount(r_c.stdout)} main B={bcount(r_m.stdout)}")
    if not ok:
        print("UNVERIFIED: the positive control was not flagged; the fixtures are "
              "inert and no negative result above can be read."); sys.exit(2)

    print()
    for k, v in verdicts.items():
        print(f"  {'CONFIRMED' if v else 'REFUTED  '}  {k}")
    print()
    print(f"SEMER_CLAIMS={sum(verdicts.values())} OF {len(verdicts)} CONFIRMED")
    sys.exit(0 if all(verdicts.values()) else 1)

main()
