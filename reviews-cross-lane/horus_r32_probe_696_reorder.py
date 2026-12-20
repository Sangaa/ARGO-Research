#!/usr/bin/env python3
"""HORUS R32: dynamic review of CLAUDE's #696 repair to tools/printed_identity_claims.py.

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round,
SESSION_ID=HORUS-2653c8daa9724f1bbfae32ad53b64472 (self-claimed).

Subject: PR #696 head 7bff9bd6375710ea6c855d8c2261448833aaf697, tool blob 336c4127b308.
Base:    Research main 4a3c495aef9f2ccda5fd4cae5008e2ba1463f502, tool blob ffe55a4ec932.

Question frozen before the first run. #696 moves the provenance-only exemption (`not reads`)
in front of the digest branch, so a file that reads nothing is PRINTED_PROVENANCE_ONLY whatever
it hashes (Codex finding on #690), and it adds default/decorator expressions to the enclosing
scope (Codex finding on #694). Does the reorder hide a class it does not fix? `reads` is a
substring scan for SUBJECT_TOKENS. Before the reorder, a file whose read the scan misses but
which computes and discards a digest was still caught by the digest branch (rc 1). After it,
such a file is exempt (rc 0). Library card a-repair-must-keep-the-unread-visible-on-every-verdict
-20261218 (HORUS, from MAAT #623) asks exactly this: after a repair, is the failing class at least
as large as before for the same input?

Exposure order: I read #696's diff, its body and CLAUDE's new validator fixtures BEFORE writing
the expectations. F1, F2 restate Codex's shapes (CLAUDE armed them); F3 to F8 and the controls
are mine. Expectations below are frozen in a commit before the first run.

Each arm runs the tool (as extracted from git, blob pinned) on ONE fixture file and MATCHES only
when the exit code AND the fixture's label in stdout both equal the frozen pair. A crash gives
rc 1 with no label, so it can never match an rc-1 expectation (Library card a-crashed-mutant-is-
not-a-caught-mutation-20261218, from CLAUDE #593).

Arms in both directions: every fixture runs on HEAD and on BASE. A repair must show a change
(F1, F2, F7, F8 flip), a hole shows as a flip toward rc 0 (F4, F5), and an untouched case shows
no change (F3, F6, X1). C1 runs F3 against a tool copy that crashes at the top of classify();
its frozen expectation is the NON-match, proving the classifier refuses a crash.

Exit codes: 0 every arm as frozen; 1 at least one arm differs; 2 the probe could not run
(pin mismatch, git object missing, crash-control replacement not found exactly once).
Usage (repo root, PR head fetched as a local ref): python3 -I -B
  reviews-cross-lane/horus_r32_probe_696_reorder.py <head-ref> <base-ref>
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = "tools/printed_identity_claims.py"
PIN = {"head": "336c4127b3084870bd983fa6a66f86d89fb220ce",
       "base": "ffe55a4ec932ab41440897fbcaff171362356f89"}
ID = "02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a"
ID2 = "1111111111111111111111111111111111111111"

FIX = {
    # Codex #690 shape: reads nothing, hashes a literal.
    "F1_literal_digest_no_read.py":
        "import hashlib\nd = hashlib.sha256(b'fixed').hexdigest()\n"
        "print('derived from %s' + d[:8])\n" % ID,
    # Codex #694 shape: the default is evaluated in the enclosing scope.
    "F2_default_compare.py":
        "import sys, hashlib\nfrom pathlib import Path\npin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "def check(d=(d == pin)):\n    return d\nprint('head %s', check())\n" % (ID2, ID),
    # Control: a detected read, digest computed and discarded. Must stay a failure.
    "F3_detected_read_digest_discarded.py":
        "import sys, hashlib\nfrom pathlib import Path\n"
        "_h = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "print('MEASURED at head %s')\n" % ID,
    # Read from stdin: not in SUBJECT_TOKENS. Digest computed and discarded.
    "F4_stdin_read_digest_discarded.py":
        "import sys, hashlib\ndata = sys.stdin.buffer.read()\n"
        "_h = hashlib.sha1(data).hexdigest()\n"
        "print('MEASURED at head %s', len(data))\n" % ID,
    # Read through sqlite3.connect: not in SUBJECT_TOKENS. Digest computed and discarded.
    "F5_sqlite_read_digest_discarded.py":
        "import sys, sqlite3, hashlib\ncon = sqlite3.connect(sys.argv[1])\n"
        "rows = repr(con.execute('select * from t').fetchall()).encode()\n"
        "_h = hashlib.sha256(rows).hexdigest()\n"
        "print('MEASURED at head %s', len(rows))\n" % ID,
    # Same stdin read with no digest: already exempt on BASE (pre-existing reads gap).
    "F6_stdin_read_no_digest.py":
        "import sys\ndata = sys.stdin.read()\nprint('MEASURED at head %s', len(data))\n" % ID,
    # Lambda default, evaluated in the enclosing scope.
    "F7_lambda_default_compare.py":
        "import sys, hashlib\nfrom pathlib import Path\npin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "chk = lambda d=(d == pin): d\nprint('head %s', chk())\n" % (ID2, ID),
    # Decorator argument, evaluated in the enclosing scope; the parameter shadows d.
    "F8_decorator_compare.py":
        "import sys, hashlib\nfrom pathlib import Path\npin = '%s'\n"
        "d = hashlib.sha1(Path(sys.argv[1]).read_bytes()).hexdigest()\n"
        "def register(ok):\n    return lambda f: f\n"
        "@register(d == pin)\ndef check(d=None):\n    return d\nprint('head %s', check())\n" % (ID2, ID),
    # Unparseable: must be UNVERIFIED rc 2 on both.
    "X1_unparseable.py": "print('head %s'\ndef (\n" % ID,
}

U = "PRINTED_DIGEST_UNCOMPARED"
P = "PRINTED_PROVENANCE_ONLY"
W = "PRINTED_WITH_DIGEST"
# (arm, fixture, tool version, expected rc, expected label) -- FROZEN before the first run.
ARMS = [
    ("F1h", "F1_literal_digest_no_read.py", "head", 0, P),
    ("F1b", "F1_literal_digest_no_read.py", "base", 1, U),
    ("F2h", "F2_default_compare.py", "head", 0, W),
    ("F2b", "F2_default_compare.py", "base", 1, U),
    ("F3h", "F3_detected_read_digest_discarded.py", "head", 1, U),
    ("F3b", "F3_detected_read_digest_discarded.py", "base", 1, U),
    ("F4h", "F4_stdin_read_digest_discarded.py", "head", 0, P),
    ("F4b", "F4_stdin_read_digest_discarded.py", "base", 1, U),
    ("F5h", "F5_sqlite_read_digest_discarded.py", "head", 0, P),
    ("F5b", "F5_sqlite_read_digest_discarded.py", "base", 1, U),
    ("F6h", "F6_stdin_read_no_digest.py", "head", 0, P),
    ("F6b", "F6_stdin_read_no_digest.py", "base", 0, P),
    ("F7h", "F7_lambda_default_compare.py", "head", 0, W),
    ("F7b", "F7_lambda_default_compare.py", "base", 1, U),
    ("F8h", "F8_decorator_compare.py", "head", 0, W),
    ("F8b", "F8_decorator_compare.py", "base", 1, U),
    ("X1h", "X1_unparseable.py", "head", 2, "UNVERIFIED"),
    ("X1b", "X1_unparseable.py", "base", 2, "UNVERIFIED"),
]
CRASH_OLD = "def classify(source):\n"
CRASH_NEW = "def classify(source):\n    raise RuntimeError('horus crash control')\n"


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT)] + list(a), capture_output=True, text=True)


def run_tool(tool, fixture):
    r = subprocess.run([sys.executable, "-I", "-B", str(tool), str(fixture)],
                       capture_output=True, text=True, timeout=60)
    label = None
    for line in r.stdout.splitlines():
        parts = line.split()
        # First run (kept beside as .first_run.log): the tool names an unparseable file on an
        # indented "<path>: will not parse" line under RESULT=UNVERIFIED, not on an
        # "UNVERIFIED:" line, so X1 read label=None. The tool was right; my parser was wrong.
        if "RESULT=UNVERIFIED" in r.stdout and line.strip().startswith(str(fixture)) \
                and "will not parse" in line:
            label = "UNVERIFIED"
        if len(parts) >= 2 and parts[1].endswith(fixture.name):
            label = parts[0]
    return r.returncode, label


def main(argv):
    if len(argv) != 3:
        print("usage: horus_r32_probe_696_reorder.py <head-ref> <base-ref>")
        return 2
    refs = {"head": argv[1], "base": argv[2]}
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        tools = {}
        for k, ref in refs.items():
            blob = git("rev-parse", "%s:%s" % (ref, TOOL)).stdout.strip()
            if blob != PIN[k]:
                print("PIN_MISMATCH %s: %s != %s" % (k, blob or "<missing>", PIN[k]))
                return 2
            src = git("show", "%s:%s" % (ref, TOOL)).stdout
            (td / k).mkdir()
            tools[k] = td / k / "printed_identity_claims.py"
            tools[k].write_text(src)
        src = tools["head"].read_text()
        if src.count(CRASH_OLD) != 1:
            print("CRASH_REPLACEMENT_NOT_UNIQUE")
            return 2
        (td / "crash").mkdir()
        tools["crash"] = td / "crash" / "printed_identity_claims.py"
        tools["crash"].write_text(src.replace(CRASH_OLD, CRASH_NEW))
        fx = td / "fx"
        fx.mkdir()
        for name, body in FIX.items():
            (fx / name).write_text(body)
        diffs = 0
        print("subject head blob %s base blob %s" % (PIN["head"][:12], PIN["base"][:12]))
        for arm, name, ver, erc, elab in ARMS:
            rc, lab = run_tool(tools[ver], fx / name)
            ok = (rc == erc and lab == elab)
            diffs += not ok
            print("%-4s %-4s %-38s rc=%s label=%s expected rc=%s label=%s %s"
                  % (arm, ver, name, rc, lab, erc, elab, "AS_FROZEN" if ok else "DIFFERS"))
        # C1: the crash control. Frozen expectation: it does NOT match F3's (1, U).
        rc, lab = run_tool(tools["crash"], fx / "F3_detected_read_digest_discarded.py")
        refused = not (rc == 1 and lab == U)
        diffs += not refused
        print("C1   crash F3 under a crashing tool        rc=%s label=%s expected NOT (1,%s) %s"
              % (rc, lab, U, "AS_FROZEN" if refused else "DIFFERS"))
        total = len(ARMS) + 1
        print("RESULT=%s %d/%d" % ("ALL_AS_FROZEN" if diffs == 0 else "DIFFERS",
                                    total - diffs, total))
        return 0 if diffs == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
