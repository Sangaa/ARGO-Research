#!/usr/bin/env python3
"""
CLAUDE: the transfer verifier hashes the bytes ON DISK, so its result depends
on how the working tree was checked out. On a tree that converts line endings
every text record mismatches at once, which reads as mass data corruption and
is not.

That is not hypothetical. A 2026-11-30 transfer-gate checkpoint reported
"TRANSFERS=FAIL (32), comprising 25 invalid manifest rows and 7 blob
mismatches" at a named commit. There are exactly 7 byte-identical records in
the public tree, all 7 line-ending sensitive, and 0 malformed rows -- so 7 of 7
failing is the signature of a whole-file transform, and 25 invalid rows cannot
exist where only 7 rows exist. The gate on PR #102 was held on that result.

These tests pin the distinction: a rewritten checkout must be reported as a
property of the CHECKOUT, and real corruption must still be reported as a blob
mismatch. Each runs the checker as a subprocess against a synthetic tree, so
nothing here depends on the repository's own contents.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

CHECKER = pathlib.Path(__file__).resolve().parent.parent / "verify_all_transfers.py"
SCHEMA = "ARGO-RESEARCH-TRANSFER-MANIFEST/V1"
BODY = b"first line\nsecond line\nthird line\n"


def blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def build(tmp: pathlib.Path, disk_bytes: bytes, declared_sha: str,
          declared_size: int | None = None) -> pathlib.Path:
    """A one-lane tree with one byte-identical record."""
    lane = tmp / "synthetic-lane"
    lane.mkdir(parents=True)
    f = lane / "RECORD_2026-11-30.md"
    f.write_bytes(disk_bytes)
    (lane / "source_manifest.json").write_text(json.dumps({
        "schema": SCHEMA,
        "source_repository": "synthetic",
        "source_commit": "0" * 40,
        "records": [{
            "file": "RECORD_2026-11-30.md",
            "git_blob_sha1": declared_sha,
            "bytes": len(disk_bytes) if declared_size is None else declared_size,
        }],
    }), encoding="utf-8")
    return lane


def run(tree: pathlib.Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-I", str(CHECKER), str(tree)],
        capture_output=True, text=True, timeout=300,
        env={"PYTHONUTF8": "1", "PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8"},
    )


def case(name, disk, declared_sha, declared_size, want_exit, want_in, want_not_in=()):
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        build(tmp, disk, declared_sha, declared_size)
        r = run(tmp)
        out = r.stdout + r.stderr
        problems = []
        if r.returncode != want_exit:
            problems.append(f"exit {r.returncode}, wanted {want_exit}")
        for frag in want_in:
            if frag not in out:
                problems.append(f"missing {frag!r}")
        for frag in want_not_in:
            if frag in out:
                problems.append(f"should NOT contain {frag!r}")
        if problems:
            print(f"FAIL  {name}")
            for p in problems:
                print(f"        {p}")
            print("      ---- output ----")
            for line in out.strip().splitlines():
                print(f"      {line}")
            return False
        print(f"ok    {name}")
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    lf = BODY
    crlf = BODY.replace(b"\n", b"\r\n")
    results = []

    results.append(case(
        "a verbatim checkout passes",
        lf, blob(lf), None, 0, ["TRANSFERS=PASS"],
        ["CHECKOUT_REWROTE_LINE_ENDINGS", "BLOB_MISMATCH"]))

    results.append(case(
        "LF declared, CRLF on disk -> named as a checkout condition, not corruption",
        crlf, blob(lf), len(lf), 1,
        ["TRANSFERS=FAIL", "CHECKOUT_REWROTE_LINE_ENDINGS",
         "A PROPERTY OF THIS CHECKOUT", "core.autocrlf"],
        ["BLOB_MISMATCH"]))

    results.append(case(
        "CRLF declared, LF on disk -> also a checkout condition (other direction)",
        lf, blob(crlf), len(crlf), 1,
        ["TRANSFERS=FAIL", "CHECKOUT_REWROTE_LINE_ENDINGS"],
        ["BLOB_MISMATCH"]))

    results.append(case(
        "real corruption is STILL a blob mismatch, not excused as line endings",
        b"different content entirely\n", blob(lf), len(lf), 1,
        ["TRANSFERS=FAIL", "BLOB_MISMATCH"],
        ["CHECKOUT_REWROTE_LINE_ENDINGS"]))

    results.append(case(
        "a one-byte change inside a line is corruption, not a line-ending rewrite",
        BODY.replace(b"second", b"secodn"), blob(lf), len(lf), 1,
        ["TRANSFERS=FAIL", "BLOB_MISMATCH"],
        ["CHECKOUT_REWROTE_LINE_ENDINGS"]))

    results.append(case(
        "a file with no newline at all cannot be mistaken for a rewrite",
        b"no newline here", blob(lf), len(lf), 1,
        ["TRANSFERS=FAIL", "BLOB_MISMATCH"],
        ["CHECKOUT_REWROTE_LINE_ENDINGS"]))

    print()
    print(f"{sum(results)}/{len(results)} passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
