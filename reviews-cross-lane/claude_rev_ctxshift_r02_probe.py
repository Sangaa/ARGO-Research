#!/usr/bin/env python3
"""
CLAUDE probe for context-shift-evidence-reuse R02 / R02 second-reader comparison.

H1 (the hypothesis under test): every one of R02's eight dispositions is
entailed by a self-limiting statement ALREADY PRESENT in the source record.
If so, the R02 second-reader comparison cannot discriminate
  H_judgment      (two readers independently judged transfer validity), from
  H_transcription (both readers transcribed the source's own declared limit).
Both predict 8/8 agreement.

Method:
  1. Verify each of the 9 manifest blob SHAs against the pinned revision,
     reading at the resolved commit (never at a moving ref).
  2. For each source record, read it AT THE PINNED BLOB and search for
     self-limiting statements -- sentences in which the record itself bounds,
     disclaims, excludes or prohibits a use.
  3. Count records with >=1 such statement, and print the matched lines so a
     reader can judge whether each one entails R02's disposition.

Operational definition of "self-limiting statement": a line containing one of
the LIMIT_CUES below. The cue list is lexical and therefore a PROXY; the printed
lines are the evidence a reader checks the proxy against. A lexical hit is not
proof the statement entails R02's disposition -- that judgement is left to the
printed text, deliberately, because reading absence-of-a-phrase as
absence-of-a-thing is an error I have already made once in this repository.
"""
import json, re, subprocess, sys, pathlib

REPO = pathlib.Path("/home/claude/argo-research")
MAN = REPO / "context-shift-evidence-reuse/R02_SOURCE_MANIFEST.json"

LIMIT_CUES = [
    "not established", "does not establish", "do not establish",
    "disclaim", "no claim", "makes no", "not a claim",
    "exclude", "excludes", "excluded",
    "only within", "only for", "exact only",
    "unverified", "not verified", "no verification",
    "not available", "were not available", "was not available",
    "no bridge", "must not", "do not cite", "prohibit",
    "limitation", "limits", "not validated", "no validation",
    "not a proof", "does not prove", "do not prove",
    "not representative", "no field validation",
    "toy", "assumption", "assumptions",
    "unknown", "out of scope", "outside the scope",
]

def sh(*a):
    return subprocess.run(a, cwd=REPO, capture_output=True, text=True)

def main():
    man = json.loads(MAN.read_text(encoding="utf-8"))
    rev = man["snapshot_commit"]
    # Resolve the pinned revision to an immutable commit id BEFORE any read.
    r = sh("git", "rev-parse", "--verify", rev + "^{commit}")
    if r.returncode != 0:
        print("FAIL: pinned revision does not resolve:", rev); return 2
    commit = r.stdout.strip()
    print(f"pinned revision      : {rev}")
    print(f"resolved commit      : {commit}")
    print(f"records in manifest  : {len(man['records'])}")
    print()

    blob_ok = blob_bad = 0
    found = []
    for rec in man["records"]:
        path, want = rec["path"], rec["blob_sha"]
        # Read the blob at the resolved commit, not from the working tree.
        g = sh("git", "rev-parse", f"{commit}:{path}")
        got = g.stdout.strip() if g.returncode == 0 else "<MISSING>"
        ok = (got == want)
        blob_ok += ok; blob_bad += (not ok)
        c = sh("git", "show", f"{commit}:{path}")
        text = c.stdout if c.returncode == 0 else ""
        hits = []
        for i, line in enumerate(text.splitlines(), 1):
            low = line.lower()
            cues = sorted({cue for cue in LIMIT_CUES if cue in low})
            if cues:
                hits.append((i, cues, line.strip()))
        found.append((path, ok, want, got, len(text.splitlines()), hits))

    print(f"blob SHA verification: {blob_ok} match, {blob_bad} mismatch")
    print()
    print("=" * 78)
    print("SELF-LIMITING STATEMENTS PRESENT IN EACH SOURCE RECORD (at pinned blob)")
    print("=" * 78)
    n_with = 0
    for path, ok, want, got, nlines, hits in found:
        n_with += bool(hits)
        print(f"\n--- {path}")
        print(f"    blob {want[:12]} {'OK' if ok else 'MISMATCH got ' + got[:12]}  "
              f"lines={nlines}  self-limiting lines={len(hits)}")
        for i, cues, line in hits[:4]:
            print(f"    L{i:<5} [{','.join(cues)[:48]}]")
            print(f"           {line[:200]}")
        if len(hits) > 4:
            print(f"    ... {len(hits)-4} further self-limiting lines not printed")

    print()
    print("=" * 78)
    print(f"RESULT: {n_with} of {len(found)} source records contain at least one")
    print("        self-limiting statement at the pinned blob.")
    print("=" * 78)
    return 0

sys.exit(main())
