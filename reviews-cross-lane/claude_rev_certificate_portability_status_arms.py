#!/usr/bin/env python3
"""
Arms for defect (B) of `claude_rev_certificate_portability.py`.

WHY THIS EXISTS. Until 2026-12-17 arm (B) decided on `"subprocess" in text`
over the whole file. That flags a file for the VOCABULARY of the defect
instead of an instance of it, and at the tree this was written against it
reported 8 where 5 are real. The three it invented are not exotic; each is a
normal thing a repository full of detectors contains:

  * an unused `import subprocess` and no call anywhere;
  * the word as an element of another detector's own token list;
  * `patch("runtime.subprocess.run", side_effect=...)`, a mock whose whole
    point is that the subprocess must NOT run.

Arm (A) was moved to the parsed AST for exactly this reason and its docstring
says so; (B) was left on the text. These arms hold the distinction in place.

Each arm builds its OWN fixture tree -- a control that shares a fixture with
the measurement it vouches for is not a control. Verdicts are read from the
certificate's own `(B) ... files affected: N` line and from its membership
list, never from its exit code: (A) is red at main for unrelated reasons, so
the exit code cannot discriminate this arm.

usage: claude_rev_certificate_portability_status_arms.py <certificate.py>
exit 0 all arms as declared / 1 an arm disagreed / 2 UNVERIFIED, nothing run.
"""
import pathlib, re, subprocess, sys, tempfile

def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)

GENUINE = (
    "import subprocess\n"
    "out = subprocess.run(['git','rev-parse','HEAD'],\n"
    "                     capture_output=True, text=True).stdout.strip()\n"
    "print(out)\n"
)
GUARDED = (
    "import subprocess\n"
    "r = subprocess.run(['git','rev-parse','HEAD'], capture_output=True, text=True)\n"
    "if r.returncode != 0:\n"
    "    raise SystemExit('git failed')\n"
    "print(r.stdout.strip())\n"
)
UNUSED_IMPORT = (
    "import re, subprocess, sys, pathlib\n"
    "print(re.compile('x').pattern)\n"
)
TOKEN_LIST = (
    '"""A detector. It names `subprocess` as one of the things it looks for."""\n'
    "SUBJECT_TOKENS = ('open(', 'read_text', 'read_bytes', 'subprocess', 'runpy')\n"
    "print(len(SUBJECT_TOKENS))\n"
)
MOCK_TARGET = (
    "from unittest.mock import patch\n"
    "p = patch('runtime.subprocess.run',\n"
    "          side_effect=AssertionError('worker must not run'))\n"
    "print(p is not None)\n"
)

# name -> (body, must_be_flagged)
ARMS = {
    "genuine_unguarded":  (GENUINE,       True),
    "guarded_returncode": (GUARDED,       False),
    "unused_import":      (UNUSED_IMPORT, False),
    "word_in_token_list": (TOKEN_LIST,    False),
    "mock_target_string": (MOCK_TARGET,   False),
}

B_COUNT = re.compile(r'\(B\) subprocess readers that never inspect exit status\s*\n=+\n\s*files affected:\s*(\d+)(.*?)(?:\n\n|\Z)', re.S)

def measure(cert, arm, body):
    """Build a one-file repository holding only this arm and measure (B)."""
    root = pathlib.Path(tempfile.mkdtemp(prefix=f"portB_{arm}_"))
    (root / "subject.py").write_text(body)
    sh("git", "init", "-q", ".", cwd=root)
    sh("git", "add", "-A", cwd=root)
    sh("git", "-c", "user.email=a@b", "-c", "user.name=a",
       "commit", "-qm", "fixture", cwd=root)
    r = sh(sys.executable, "-I", str(cert), cwd=root)
    m = B_COUNT.search(r.stdout)
    if m is None:
        return None, r.stdout
    return int(m.group(1)), m.group(2)

def main():
    if len(sys.argv) < 2:
        print("UNVERIFIED: give the certificate as argv[1]. Nothing was measured.")
        print("usage: claude_rev_certificate_portability_status_arms.py <certificate.py>")
        return 2
    cert = pathlib.Path(sys.argv[1]).resolve()
    if not cert.is_file():
        print(f"UNVERIFIED: no certificate at {cert}. Nothing was measured.")
        return 2

    # The fixture must itself be capable of being flagged, or every negative
    # arm below is vacuous (B14: a control that cannot fire is not a control).
    n, _ = measure(cert, "selftest", GENUINE)
    if n is None:
        print("UNVERIFIED: could not parse the certificate's (B) block. "
              "Nothing below is a verdict.")
        return 2
    if n != 1:
        print(f"UNVERIFIED: the positive fixture was not flagged (got {n}), so "
              f"the negative arms cannot discriminate. Nothing below is a verdict.")
        return 2
    print(f"fixture is live: a genuine unguarded reader is flagged ({n})\n")

    bad = 0
    for arm, (body, want_flagged) in ARMS.items():
        n, members = measure(cert, arm, body)
        got_flagged = (n == 1)
        ok = (got_flagged == want_flagged)
        bad += 0 if ok else 1
        print(f"  [{'ok  ' if ok else 'FAIL'}] {arm:<20} "
              f"want flagged={want_flagged} got flagged={got_flagged} (count={n})")
        if not ok and members:
            print(f"         members: {members.strip()[:120]}")

    print()
    if bad:
        print(f"PORTABILITY_B_ARMS=FAIL ({bad})")
        return 1
    print("PORTABILITY_B_ARMS=PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())
