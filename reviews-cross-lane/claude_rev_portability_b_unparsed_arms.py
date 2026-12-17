#!/usr/bin/env python3
"""
Arms for the review of the (B)-is-a-call repair to
`reviews-cross-lane/claude_rev_certificate_portability.py`.

The repair replaces `"subprocess" in text` with an AST walk for a real
`subprocess.<runner>(...)` call. This file asks two questions the repair's own
record does not:

  1. What does the repaired arm do with a file that DOES NOT PARSE?
     `tree` is bound only inside the `try`. There is no `tree = None`.
  2. Is the repair's headline -- reported 8, real 5 -- true with the POPULATION
     HELD CONSTANT, rather than compared across two different trees?

Both instrument revisions are supplied as arguments and their blob identity is
ASSERTED against a pinned SHA before anything runs: a certificate that names a
blob in prose and never checks it is the defect this house repaired on
2026-12-17 (#445). Absent, unreadable or wrong-blob input is UNVERIFIED exit 2,
never PASS -- nothing scanned is not a clean verdict.

Usage:  claude_rev_portability_b_unparsed_arms.py <cert_at_main.py> <cert_repaired.py>
Exit:   0 every arm as expected · 1 an arm disagreed · 2 UNVERIFIED
"""
import pathlib, shutil, subprocess, sys, tempfile

PIN_MAIN = "ed080965232a86e1c4f87559476f0ff33dbc2cbe"
PIN_FIX = "d9c560ca97cc7e82a624f8fcb9ba796930b37583"


def sh(*a, cwd=None):
    """Run a command and REFUSE on a non-zero status -- defect (B) itself."""
    r = subprocess.run(a, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        unverified(f"{' '.join(a)} failed rc={r.returncode}: {r.stderr.strip()}")
    return r.stdout


def unverified(why):
    print(f"[UNVERIFIED] {why}")
    print("PORTABILITY_UNPARSED_ARMS=UNVERIFIED")
    sys.exit(2)


def blob_of(p):
    return sh("git", "hash-object", str(p)).strip()


def build(tmp, files, certs):
    """Each arm gets its OWN repository -- never a shared fixture tree."""
    d = pathlib.Path(tmp)
    (d / "reviews-cross-lane").mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (d / name).write_text(body, encoding="utf-8")
    for tag, src in certs.items():
        shutil.copyfile(src, d / "reviews-cross-lane" / f"cert_{tag}.py")
    sh("git", "init", "-q", ".", cwd=d)
    sh("git", "config", "user.email", "arms@local", cwd=d)
    sh("git", "config", "user.name", "arms", cwd=d)
    sh("git", "add", "-A", cwd=d)
    sh("git", "commit", "-qm", "fixture", cwd=d)
    return d


def run_cert(d, tag):
    """Return (exit status, number of files in the (B) section, raw stdout)."""
    r = subprocess.run([sys.executable, "-I", f"reviews-cross-lane/cert_{tag}.py"],
                       cwd=d, capture_output=True, text=True)
    out = r.stdout + r.stderr
    n = None
    sec = False
    for line in r.stdout.splitlines():
        if line.startswith("(B) subprocess"):
            sec = True
            continue
        if sec and "files affected:" in line:
            n = int(line.split("files affected:")[1].strip())
            break
    return r.returncode, n, out


GENUINE = ("import subprocess\n"
           "out = subprocess.run([\"git\", \"log\"]).stdout\n")
BROKEN = "def broken(:\n"

ARMS = []


def arm(name, files, expect_main, expect_fix, note):
    ARMS.append((name, files, expect_main, expect_fix, note))


# 1. The unparseable file sorts FIRST, so `tree` is unbound when (B) reaches it.
arm("unparsed_first",
    {"aaa_broken.py": BROKEN, "zzz_genuine.py": GENUINE},
    ("flags", 1), ("crashes", None),
    "repaired arm reaches `if tree is not None` with tree unbound -> NameError")

# 2. A clean parseable file first, then an unparseable file carrying a GENUINE
#    unguarded call: `tree` still holds the PREVIOUS file's AST, which has no
#    call, so the real instance is silently dropped. This is the direction that
#    HIDES a defect, and it is the one that matters.
arm("unparsed_after_clean",
    {"aaa_clean.py": "x = 1\n", "mmm_broken_genuine.py": GENUINE + BROKEN},
    ("flags", 1), ("flags", 0),
    "repaired arm judges an unparsed file by the previous file's AST -> real instance hidden")

# 3. Negative control: the repair must still catch a plain genuine instance.
#    If this arm does not fire, the mutation above proves nothing.
arm("genuine_parseable",
    {"zzz_genuine.py": GENUINE},
    ("flags", 1), ("flags", 1),
    "both arms flag a real unguarded call -- the repair is not broadly blind")

# 4. The repair's own claim: the three vocabulary shapes leave the population.
arm("vocabulary_shapes",
    {"aa_import_only.py": "import re, subprocess, sys\nx = 1\n",
     "bb_token_list.py": "TOKENS = ('open(', 'subprocess', 'runpy')\n",
     "cc_mock_target.py": ("from unittest.mock import patch\n"
                           "p = patch('runtime.subprocess.run', side_effect=AssertionError('must not run'))\n")},
    ("flags", 3), ("flags", 0),
    "unused import, token-list element and patch target are vocabulary, not instances")


def main():
    if len(sys.argv) != 3:
        unverified("two arguments required: <cert_at_main.py> <cert_repaired.py>. "
                   "Nothing was scanned, so there is no verdict to report.")
    cm, cf = (pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
    for p in (cm, cf):
        if not p.is_file():
            unverified(f"not a readable file: {p}")
    got_main, got_fix = blob_of(cm), blob_of(cf)
    if got_main != PIN_MAIN:
        unverified(f"argument 1 is blob {got_main}, pinned {PIN_MAIN}")
    if got_fix != PIN_FIX:
        unverified(f"argument 2 is blob {got_fix}, pinned {PIN_FIX}")
    print(f"instrument at main     : {got_main}  (pin asserted)")
    print(f"instrument repaired    : {got_fix}  (pin asserted)")
    print()

    certs = {"main": cm, "fix": cf}
    failures = []
    for name, files, exp_main, exp_fix, note in ARMS:
        with tempfile.TemporaryDirectory() as tmp:
            d = build(tmp, dict(files), certs)
            results = {}
            for tag, expect in (("main", exp_main), ("fix", exp_fix)):
                rc, n, out = run_cert(d, tag)
                kind, count = expect
                if kind == "crashes":
                    ok = ("Traceback" in out and "NameError" in out)
                    seen = "crashes (NameError)" if ok else f"exit {rc}, (B)={n}"
                else:
                    ok = (n == count and "Traceback" not in out)
                    seen = f"(B)={n}" if "Traceback" not in out else "crashes"
                results[tag] = (ok, seen, f"{kind}" + (f" {count}" if count is not None else ""))
            line = (f"  {name:<22} main: {results['main'][1]:<20} "
                    f"repaired: {results['fix'][1]:<20}")
            bad = [t for t in ("main", "fix") if not results[t][0]]
            print(line + ("  OK" if not bad else f"  MISMATCH ({', '.join(bad)})"))
            print(f"      {note}")
            for t in bad:
                failures.append(f"{name}/{t}: expected {results[t][2]}, saw {results[t][1]}")

    print()
    for f in failures:
        print(f"[FAIL] {f}")
    verdict = "PASS" if not failures else f"FAIL ({len(failures)})"
    print(f"PORTABILITY_UNPARSED_ARMS={verdict}")
    print("SCOPE: arm (B)'s treatment of a file that does not parse, and the "
          "membership change the repair claims, with the population held "
          "constant inside each fixture repository. NOT a claim about arm (A), "
          "nor about the five files that remain flagged.")
    sys.exit(0 if not failures else 1)


main()
