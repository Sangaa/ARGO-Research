#!/usr/bin/env python3
"""A failed pointer read must be said, not rendered as a dash.

WASL found (ARGO-KOP #928, 2026-12-07) that when the second call for a channel --
the one that fetches the newest comment id -- failed, the digest printed a bare dash
and did NOT list the channel under "Not reached in this run". A gap in the digest was
therefore indistinguishable from a channel that genuinely has no comments, and
`--verify` returned CURRENT in both cases, because the counter had not moved.

Her distinction is the point: completeness of the read indicators is not the same
thing as stability of the counter. `--verify` establishes the second and says nothing
about the first.

This test injects that exact failure. It needs no network: `gh` is replaced with a
stub that answers the count and refuses the comments page. Two controls, and the
second must fail before the fix:

  1. every call succeeds   -> no channel in "Not reached", no UNREAD marker
  2. the pointer call fails -> the channel IS in "Not reached" and shows UNREAD

Run: python3 -I tools/test/house_state_unread_pointer_test.py
Exit 0 = a failed pointer read is reported. Exit 1 = it is silent, and the digest
can claim a completeness it does not have.
"""
import importlib.util
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "house_state_digest.py"


def load():
    spec = importlib.util.spec_from_file_location("hsd", TOOL)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_with(stub, out):
    m = load()
    m.gh = stub
    m.REPOS = {"ARGO-KOP": "main"}
    m.CHANNELS = [("ARGO-KOP", 928)]
    sys.argv = ["x", "--out", str(out)]
    m.main()
    return Path(out).read_text(encoding="utf-8")


def stub_all_ok(path, jq=None):
    if "/commits/" in path:
        return "2e2a8e47ad4b|2026-12-01T06:56:00Z"
    if path.endswith("/issues/928"):
        return "131"
    if "/comments?" in path:
        return '{"i": 7457708351, "c": "2026-12-06T13:05:00Z"}'
    if "state=open" in path:
        return "[]"
    return None


def stub_pointer_fails(path, jq=None):
    if "/comments?" in path:
        return None          # the provider did not answer
    return stub_all_ok(path, jq)


def main():
    failures = []
    with tempfile.TemporaryDirectory() as d:
        ok = run_with(stub_all_ok, Path(d) / "ok.md")
        good = "## Not reached in this run" not in ok and "| `UNREAD` |" not in ok
        print(f"{'OK  ' if good else 'FAIL'} every call succeeds -> nothing reported missing")
        if not good:
            failures.append("a clean run reported a gap it does not have")

        bad = run_with(stub_pointer_fails, Path(d) / "bad.md")
        listed = "## Not reached in this run" in bad and "newest-comment pointer" in bad
        marked = "| `UNREAD` |" in bad
        print(f"{'OK  ' if listed else 'FAIL'} pointer read fails -> listed under 'Not reached'")
        print(f"{'OK  ' if marked else 'FAIL'} pointer read fails -> shown as UNREAD, not a dash")
        if not listed:
            failures.append("a failed pointer read was not listed as unreached")
        if not marked:
            failures.append("a failed pointer read rendered as a dash")

    if failures:
        print("\nRESULT=FAIL", file=sys.stderr)
        for f in failures:
            print(f"  {f}", file=sys.stderr)
        return 1
    print("\nRESULT=PASS -- a read that did not happen is said, not drawn as a dash.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
