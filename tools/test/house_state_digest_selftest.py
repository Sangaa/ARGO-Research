#!/usr/bin/env python3
"""Self-test for tools/house_state_digest.py --verify.

A freshness check that cannot report staleness is worse than none, because it
converts a stale digest into a confident current-state claim. So this does not
only check that `--verify` passes on a fresh digest: it moves one invariant at a
time and REQUIRES the check to catch each. These are mutation controls -- the
question is whether the checker is sensitive, not whether a rule holds at its
boundary -- and the two kinds are not interchangeable (DOT, ARGO-KOP #758,
2026-12-05).

Needs network and an authenticated `gh`, like the generator itself.
Run: python3 -I tools/test/house_state_digest_selftest.py
Exit 0 = the freshness check is sound. Exit 1 = it is not, and must not be trusted.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "house_state_digest.py"


def run(*args):
    p = subprocess.run([sys.executable, "-I", str(TOOL), *args],
                       capture_output=True, text=True, timeout=300)
    return p.returncode, (p.stdout + p.stderr).strip()


def main():
    failures = []
    with tempfile.TemporaryDirectory() as d:
        digest = Path(d) / "HOUSE_STATE.md"
        rc, out = run("--out", str(digest))
        if rc != 0:
            print(f"cannot generate a digest to test against:\n{out}", file=sys.stderr)
            return 1
        doc = digest.read_text(encoding="utf-8")

        def check(name, text, want_rc, want_in):
            f = Path(d) / name
            f.write_text(text, encoding="utf-8")
            rc, out = run("--verify", str(f))
            ok = rc == want_rc and want_in in out
            print(f"{'OK  ' if ok else 'FAIL'} {name}: exit={rc} (want {want_rc})")
            if not ok:
                failures.append(f"{name}: exit={rc} want={want_rc}; output: {out[:200]}")

        # 1. the untouched digest must verify
        check("fresh.md", doc, 0, "CURRENT")

        # 2. a moved head must be caught
        head = re.search(r'"(ARGO-\w+)": "([0-9a-f]{12})"', doc)
        if head:
            check("moved_head.md",
                  doc.replace(f'"{head.group(2)}"', '"000000000000"', 1), 2, "STALE")
        else:
            failures.append("no head invariant found to mutate")

        # 3. a changed comment count must be caught
        ch = re.search(r'"(ARGO-[\w-]+#\d+)": (\d+)', doc)
        if ch:
            check("moved_count.md",
                  doc.replace(f'"{ch.group(1)}": {ch.group(2)}',
                              f'"{ch.group(1)}": {int(ch.group(2)) + 10_000}', 1), 2, "STALE")
        else:
            failures.append("no channel invariant found to mutate")

        # 4. a digest with no invariants must be refused, not assumed current
        check("no_invariants.md", doc.split("## Invariants")[0], 1, "UNUSABLE")

        # 5. a corrupt invariant block must be refused too
        check("corrupt.md",
              re.sub(r"```json\n.*?\n```", "```json\n{not json\n```", doc, flags=re.S),
              1, "UNUSABLE")

    if failures:
        print("\nRESULT=FAIL -- the freshness check is not sound:", file=sys.stderr)
        for f in failures:
            print(f"  {f}", file=sys.stderr)
        return 1
    print("\nRESULT=PASS -- verify passes when current and catches every moved invariant.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
