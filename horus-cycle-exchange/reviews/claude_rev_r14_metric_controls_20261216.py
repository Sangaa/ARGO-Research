#!/usr/bin/env python3
"""Review instrument for HORUS R14 candidate-metric checks (#398).

Run from anywhere, no arguments, no network, no git binary:

    python3 -I horus-cycle-exchange/reviews/claude_rev_r14_metric_controls_20261216.py

Every path it prints is repository-relative, so its committed stdout reproduces
on any checkout (the absolute-path defect reported in #400). It exits 1 on any
mismatch, so it has a path to a failing exit (#375 / check_probes_can_fail).

THREE QUESTIONS, in order:
  1. IDENTITY   -- do the seven artifacts hash to what the record claims?
  2. CERTIFICATE-- do both suites reproduce their archived stdout byte for byte?
  3. POWER      -- do the record's six arms fire, and which guards have NO arm?

On (3) an arm that comes back green is not a finding until the guard behind it
is shown to be real. So each uncontrolled guard gets a PAIRED probe: one input
the unmutated module rejects, run against both the original and the mutant. The
guard is reported absent-from-the-suite only where the original refuses and the
mutant accepts. Reporting an inert arm as a gap is this seat's own 2026-12-15
error and the reason the pairing is here rather than in prose.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LANE = os.path.normpath(os.path.join(HERE, os.pardir, "r14-metric-checks"))
ROOT = os.path.normpath(os.path.join(HERE, os.pardir, os.pardir))
MODULES = ["r14_score.py", "test_r14_score.py", "r14_rank.py", "test_r14_rank.py"]

CLAIMED = {  # README.md of the subject, both sections
    "r14_score.py":            "c5da12c65620dab0d937261482399d364ad42fd6",
    "test_r14_score.py":       "6538d79a7aacfdc54cb89f138591ef2daecb404a",
    "r14_score.jsonl":         "aaa132e9ffad1661464405ecca79abc0cdefdd19",
    "r14_rank.py":             "72609afb2cf3ed86fb21c9866cbc64bed962530e",
    "test_r14_rank.py":        "fbd5803f6141fdfc41503f27779df95549639c7f",
    "r14_rank.jsonl":          "9ee2b8199973a3690ad2e909ff54ae5257939f54",
    "r14_rank_mutations.jsonl":"7fe5b047487bfbc2fd5e55af961b956b2aa14dd8",
}

def blob(path):
    data = open(path, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")

def run_suite(workdir, test):
    """Run one suite the way its record runs it, from inside its own directory."""
    code = ("import sys,os,runpy;sys.path.insert(0,'.');"
            "runpy.run_path(%r)" % test)
    return subprocess.run([sys.executable, "-I", "-B", "-c", code],
                          cwd=workdir, capture_output=True, text=True, timeout=300)

def copy_lane():
    d = tempfile.mkdtemp(prefix="claude_rev_r14_")
    for f in MODULES:
        shutil.copy(os.path.join(LANE, f), d)
    return d

def patch(workdir, target, old, new):
    """Apply one replacement. Refuses a non-unique anchor instead of guessing."""
    p = os.path.join(workdir, target)
    s = open(p).read()
    if s.count(old) != 1:
        return s.count(old)
    open(p, "w").write(s.replace(old, new, 1))
    return 1

# ---------------------------------------------------------------- arm tables
# label, file mutated, suite run, old, new, witness the guard prints (or None)
RECORD_ARMS = [
 ("S1 precision_returned empty-denominator", "r14_score.py", "test_r14_score.py",
  "precision_returned=ratio(tp, returned)",
  'precision_returned=ratio(tp, returned) if returned else "1"',
  "metric mismatch: empty"),
 ("S2 mean_recall is not hit rate", "r14_score.py", "test_r14_score.py",
  "mean_recall=str(recall/positives) if positives else None",
  "mean_recall=ratio(hits, positives)",
  "metric mismatch: selective"),
 ("S3 negative abstention counts abstentions", "r14_score.py", "test_r14_score.py",
  "correct_empty += not got", "correct_empty += 1",
  "metric mismatch: broad"),
 ("R1 reciprocal rank uses the rank", "r14_rank.py", "test_r14_rank.py",
  "rr += Fraction(1, rank)", "rr += Fraction(1, 1)",
  "rank mismatch: back"),
 ("R2 MRR denominator is positives", "r14_rank.py", "test_r14_rank.py",
  "rr / totals['positives']",
  "rr / sum(rank is not None for rank in ranks.values())",
  "rank mismatch: front"),
 ("R3 unknown-corpus-ID rejection", "r14_rank.py", "test_r14_rank.py",
  "if any(not set(ids) <= allowed for rows in (labels, runs) for ids in rows.values()):",
  "if False:", "unknown ID accepted: invented_prediction"),
]

NEW_ARMS = [
 ("C1 reported `cases`", "r14_score.py", "test_r14_score.py",
  "cases=len(labels)", "cases=0", None),
 ("C2 reported `returned`", "r14_score.py", "test_r14_score.py",
  "irrelevant=returned-tp, returned=returned", "irrelevant=returned-tp, returned=0", None),
 ("C9 reported `negatives`", "r14_score.py", "test_r14_score.py",
  "positives=positives, negatives=negatives", "positives=positives, negatives=0", None),
 ("C10 reported `positives`, score suite", "r14_score.py", "test_r14_score.py",
  "positives=positives, negatives=negatives", "positives=0, negatives=negatives", None),
 ("C10b reported `positives`, RANK suite", "r14_score.py", "test_r14_rank.py",
  "positives=positives, negatives=negatives", "positives=0, negatives=negatives",
  "rank mismatch: front"),
 ("C3 k-validity guard deleted", "r14_score.py", "test_r14_score.py",
  "if type(k) is not int or k < 1:", "if False:", None),
 ("C4 card-id guard deleted", "r14_score.py", "test_r14_score.py",
  "if any(not isinstance(x, str) or not x for x in relevant + got):", "if False:", None),
 ("C5 list-type guard deleted", "r14_score.py", "test_r14_score.py",
  "if not isinstance(relevant, list) or not isinstance(got, list):", "if False:", None),
 ("C6 duplicate-in-LABELS half deleted", "r14_score.py", "test_r14_score.py",
  "if len(set(relevant)) != len(relevant) or len(set(got)) != len(got) or len(got) > k:",
  "if len(set(got)) != len(got) or len(got) > k:", None),
 ("C7 corpus-shape guard deleted", "r14_rank.py", "test_r14_rank.py",
  "if not isinstance(corpus, list) or not corpus or any(not isinstance(x, str) or not x"
  " for x in corpus) or len(set(corpus)) != len(corpus):", "if False:", None),
]

# label, file, old, new, one call the UNMUTATED module refuses
PAIRED_PROBES = [
 ("C3 k-validity", "r14_score.py",
  "if type(k) is not int or k < 1:", "if False:",
  "from r14_score import score; score({'p':['a']},{'p':[]}, k=0)"),
 ("C3 k-validity, non-int k", "r14_score.py",
  "if type(k) is not int or k < 1:", "if False:",
  "from r14_score import score; score({'p':['a']},{'p':['a']}, k=None)"),
 ("C4 card-id", "r14_score.py",
  "if any(not isinstance(x, str) or not x for x in relevant + got):", "if False:",
  "from r14_score import score; score({'p':['']},{'p':['']})"),
 ("C5 list-type", "r14_score.py",
  "if not isinstance(relevant, list) or not isinstance(got, list):", "if False:",
  "from r14_score import score; score({'p':('a',)},{'p':('a',)})"),
 ("C6 duplicate-in-LABELS", "r14_score.py",
  "if len(set(relevant)) != len(relevant) or len(set(got)) != len(got) or len(got) > k:",
  "if len(set(got)) != len(got) or len(got) > k:",
  "from r14_score import score; score({'p':['a','a']},{'p':['a']})"),
 ("C7 corpus-shape", "r14_rank.py",
  "if not isinstance(corpus, list) or not corpus or any(not isinstance(x, str) or not x"
  " for x in corpus) or len(set(corpus)) != len(corpus):", "if False:",
  "from r14_rank import rank_score; rank_score({'p':['a']},{'p':['a']}, ['a','a'])"),
]

def last_error(text):
    lines = [l for l in text.strip().splitlines() if l.strip()]
    return lines[-1] if lines else ""

def classify(result, witness, baseline_out):
    """FIRES only where the declared witness appears. Exit code alone cannot
    tell a guard refusing from a crash, which is #404's rule and this tool's."""
    if result.returncode != 0:
        if witness is None:
            return "NONZERO_UNDECLARED"
        return "FIRES" if witness in result.stderr + result.stdout else "NONZERO_WITHOUT_WITNESS"
    return "SUITE_GREEN_OUTPUT_MOVED" if result.stdout != baseline_out else "SUITE_GREEN_OUTPUT_IDENTICAL"

def main():
    failures = []
    print("CLAUDE review instrument | HORUS R14 candidate-metric checks (#398)")
    print("subject: %s" % rel(LANE))
    # Interpreter version goes to STDERR on purpose: it is material provenance,
    # but printing it on stdout would make this log reproduce only on one patch
    # release, and a log nobody can re-run is the screenshot #395 named.
    print("python:  %s" % sys.version.split()[0], file=sys.stderr)

    print("\n[1] IDENTITY -- git blob of each artifact against the record's claim")
    for name in sorted(CLAIMED):
        got = blob(os.path.join(LANE, name))
        ok = (got == CLAIMED[name])
        if not ok:
            failures.append("blob mismatch: %s" % name)
        print("    %-26s %s %s" % (name, got, "MATCH" if ok else "MISMATCH"))

    print("\n[2] CERTIFICATE -- re-execute each suite, compare stdout to its archive")
    work = copy_lane()
    baseline = {}
    for test, archive in (("test_r14_score.py", "r14_score.jsonl"),
                          ("test_r14_rank.py", "r14_rank.jsonl")):
        r = run_suite(work, test)
        want = open(os.path.join(LANE, archive)).read()
        baseline[test] = r.stdout
        same = (r.stdout == want)
        if r.returncode != 0 or not same:
            failures.append("certificate: %s" % test)
        print("    %-20s exit=%d stdout==%s: %s  stderr_bytes=%d"
              % (test, r.returncode, archive, "YES" if same else "NO", len(r.stderr)))
    shutil.rmtree(work, ignore_errors=True)

    print("\n[3a] THE RECORD'S OWN SIX ARMS -- each should fire with its stated text")
    for label, target, test, old, new, witness in RECORD_ARMS:
        w = copy_lane()
        n = patch(w, target, old, new)
        if n != 1:
            failures.append("anchor not unique (%d) in arm %s" % (n, label))
            print("    %-42s ANCHOR_NOT_UNIQUE n=%d" % (label, n))
            shutil.rmtree(w, ignore_errors=True)
            continue
        r = run_suite(w, test)
        verdict = classify(r, witness, baseline[test])
        if verdict != "FIRES":
            failures.append("record arm did not fire: %s" % label)
        print("    %-42s %-26s exit=%d | %s" % (label, verdict, r.returncode,
                                                last_error(r.stderr)))
        shutil.rmtree(w, ignore_errors=True)

    print("\n[3b] ARMS THE RECORD DOES NOT CLAIM -- what the suite does NOT watch")
    for label, target, test, old, new, witness in NEW_ARMS:
        w = copy_lane()
        n = patch(w, target, old, new)
        if n != 1:
            failures.append("anchor not unique (%d) in arm %s" % (n, label))
            print("    %-42s ANCHOR_NOT_UNIQUE n=%d" % (label, n))
            shutil.rmtree(w, ignore_errors=True)
            continue
        r = run_suite(w, test)
        print("    %-42s %-26s exit=%d" % (label, classify(r, witness, baseline[test]),
                                           r.returncode))
        shutil.rmtree(w, ignore_errors=True)

    print("\n[3c] PAIRED PROBES -- is each unwatched guard REAL, or was the arm inert?")
    print("     original must REFUSE and mutant must ACCEPT the same call.")
    for label, target, old, new, call in PAIRED_PROBES:
        code = "import sys;sys.path.insert(0,'.');" + call
        out = {}
        for variant in ("original", "mutant"):
            w = copy_lane()
            if variant == "mutant":
                n = patch(w, target, old, new)
                if n != 1:
                    failures.append("anchor not unique (%d) in probe %s" % (n, label))
            r = subprocess.run([sys.executable, "-I", "-B", "-c", code],
                               cwd=w, capture_output=True, text=True, timeout=300)
            out[variant] = (r.returncode, last_error(r.stderr) or "accepted")
            shutil.rmtree(w, ignore_errors=True)
        real = out["original"][0] != 0 and out["mutant"][0] == 0
        crashes = out["mutant"][0] != 0 and "TypeError" in out["mutant"][1]
        verdict = ("GUARD_REAL_AND_UNWATCHED" if real else
                   "MUTANT_CRASHES_NOT_REFUSES" if crashes else
                   "CAUGHT_ELSEWHERE")
        print("    %-30s %s" % (label, verdict))
        print("        call     %s" % call.split("; ", 1)[1])
        print("        original exit=%d %s" % out["original"])
        print("        mutant   exit=%d %s" % out["mutant"])

    print("\nRESULT=%s" % ("VERIFIED" if not failures else "FAILED"))
    print("SCOPE: identity of 7 artifacts, reproduction of 2 archived stdouts, and")
    print("  whether 16 NAMED mutations move each suite. It says nothing about any")
    print("  guard nobody attacked, nothing about retrieval quality, and nothing")
    print("  about labels or queries, none of which exist in this lane.")
    for f in failures:
        print("FAILURE: %s" % f)
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())
