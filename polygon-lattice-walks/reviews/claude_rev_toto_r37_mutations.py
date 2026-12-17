#!/usr/bin/env python3
"""
CLAUDE | Are R37's four assertions load-bearing?

WHY. A probe that passes says nothing until each of its guards has been shown to
fail when the thing it guards is broken. R37's probe carries four assertion sites.
This mutates the probe at exactly ONE site per arm and requires the mutant to exit
non-zero, with the intended assertion named as the failing line.

INERT MUTATIONS. A relaxation can never turn a passing assertion red, and a
mutation whose text does not appear is not a mutation at all. Each arm therefore
asserts the replacement count is exactly one BEFORE the mutant is run, and the arm
is believed only if the traceback's failing line is the site the arm names. An arm
that does not fire is reported as INERT or as a gap, and this certificate does not
decide between them by analogy -- it reports the mutant's own exit, output and
failing line so the next reader can.

The repository is never written to: each arm copies the real probe into a
throwaway directory outside the tree, and the lane is re-checked for changed paths
afterwards.

A verdict needs something to have been read: a missing or unreadable probe is
UNVERIFIED with exit 2, never a pass. The subject is resolved from this file's own
position; only repository-relative paths are printed.

    python3 -I claude_rev_toto_r37_mutations.py
"""
import pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve()
LANE = HERE.parent.parent
ROOT = LANE.parent
PROBE = LANE / "R37" / "probe.py"
LOG = LANE / "R37" / "probe.log"

# (arm, text to replace, replacement, the assertion that must be the one to fail)
ARMS = [
    ("A1 greedy choice",
     "i=max(range(3),key=lambda i:p[i]*s[i]*(1-s[i])**a[i])",
     "i=min(range(3),key=lambda i:p[i]*s[i]*(1-s[i])**a[i])",
     "assert g<=miss(p,s,b)"),
    ("A2 gain exponent",
     "key=lambda i:p[i]*s[i]*(1-s[i])**a[i]",
     "key=lambda i:p[i]*s[i]*(1-s[i])**(a[i]+1)",
     "assert g<=miss(p,s,b)"),
    ("A3 closed form",
     "==(1-s)**q*(1-F(r,k)*s)",
     "==(1-s)**q*(1-F(r,k)*s/2)",
     "assert miss([F(1,k)]*k,[s]*k,a)=="),
    ("A4 cycle balance",
     "a=[sum((start+j)%k==i for j in range(n)) for i in range(k)]",
     "a=[sum(start%k==i for j in range(n)) for i in range(k)]",
     "assert sorted(a)=="),
    ("A5 floor control",
     "miss([F(1,2)]*2,[F(4,5),F(0)],[100,100])",
     "miss([F(1,2)]*2,[F(4,5),F(4,5)],[100,100])",
     "assert miss([F(1,2)]*2,"),
    ("A6 miss definition",
     "return sum(pi*(1-si)**ai for pi,si,ai in zip(p,s,a))",
     "return sum(pi*(1-si)**(ai//2) for pi,si,ai in zip(p,s,a))",
     "assert "),
]


def rel(p):
    return str(pathlib.Path(p).resolve().relative_to(ROOT))


def unverified(msg):
    print(f"UNVERIFIED: {msg}")
    print("RESULT=UNVERIFIED. A verdict needs something to have been read.")
    return 2


def run(src_text, workdir):
    """Run a copy and report (exit, stdout, exception, failing line number, its source).

    Only the line NUMBER and the source TEXT of the deepest frame are returned.
    The traceback's path is deliberately dropped: it is a throwaway directory, and
    a certificate that prints one cannot reproduce anywhere else.
    """
    f = pathlib.Path(workdir) / "probe.py"
    f.write_text(src_text)
    cp = subprocess.run([sys.executable, "-I", "probe.py"], cwd=workdir,
                        capture_output=True, text=True, timeout=300)
    lines = cp.stderr.strip().split("\n")
    num, text = "", ""
    for i, line in enumerate(lines):
        m = re.search(r'^\s*File "[^"]*probe\.py", line (\d+), in ', line)
        if m:
            num = m.group(1)
            text = lines[i + 1].strip() if i + 1 < len(lines) else ""
    return cp.returncode, cp.stdout, lines[-1][:40], num, text


def lane_dirty():
    cp = subprocess.run(["git", "status", "--porcelain", "--", str(LANE / "R37")],
                        cwd=ROOT, capture_output=True, text=True, timeout=120)
    if cp.returncode != 0:
        return None
    return [l[3:] for l in cp.stdout.split("\n") if l.strip()]


def main():
    if not PROBE.is_file() or not LOG.is_file():
        return unverified(f"{rel(PROBE)} or its log is absent")
    try:
        src, committed = PROBE.read_text(), LOG.read_text()
    except (OSError, UnicodeDecodeError) as exc:
        return unverified(f"subject unreadable: {type(exc).__name__}")
    if not src.strip():
        return unverified(f"{rel(PROBE)} is empty")

    print(f"subject: {rel(PROBE)}")
    before = lane_dirty()
    fired, inert, problems = 0, [], []

    with tempfile.TemporaryDirectory() as td:
        rc, out, exc, num, text = run(src, td)
        if rc != 0 or out != committed:
            return unverified(f"baseline does not reproduce: exit {rc}, stdout match "
                              f"{out == committed}")
        print(f"A0 baseline                          exit 0, stdout identical to "
              f"{rel(LOG)} ({len(committed)} B)")

        for name, old, new, expect in ARMS:
            count = src.count(old)
            if count != 1:
                problems.append(f"{name}: text occurs {count} times, not once")
                print(f"{name:<22} NOT A ONE-SITE MUTATION ({count} occurrences)")
                continue
            mutant = src.replace(old, new)
            assert mutant != src, "replacement produced no change"
            rc, out, exc, num, text = run(mutant, td)
            if rc == 0:
                inert.append(name)
                print(f"{name:<22} DID NOT FIRE   exit 0 -- inert or a gap, not decided here")
            elif not num or expect not in text:
                problems.append(f"{name}: failed at {text!r}, not at {expect!r}")
                print(f"{name:<22} FIRED ELSEWHERE line {num or '?'}: {text[:44]!r}")
            else:
                fired += 1
                print(f"{name:<22} exit {rc} at line {num:>2}  {text[:46]}   [{exc}]")

    after = lane_dirty()
    if before is None or after is None:
        print("tree check: UNAVAILABLE (git did not answer)")
        changed = None
    else:
        changed = [p for p in after if p not in before]
        print(f"tree check: {len(changed)} path(s) under {rel(LANE / 'R37')} changed by these arms")

    print(f"\n{fired} of {len(ARMS)} arms fired, {len(inert)} inert-or-gap, "
          f"{len(problems)} not one-site")
    if problems or changed is None or changed:
        print("RESULT=UNVERIFIED. An arm could not be bounded, or the tree moved.")
        return 2
    if inert:
        print("RESULT=INCOMPLETE. At least one guard was not shown to be load-bearing.")
        return 1
    print("RESULT=ALL GUARDS LOAD-BEARING over the six arms above, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
