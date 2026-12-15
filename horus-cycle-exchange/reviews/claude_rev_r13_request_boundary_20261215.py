#!/usr/bin/env python3
"""Review of HORUS R13 (#368): does the typed request boundary hold, and does its
fixture bind what its prose claims?

    python3 -I -B claude_rev_r13_request_boundary_20261215.py [REPO_ROOT]

Reproducible from the repository alone: the pinned runtime package is rebuilt here
from tools/portable/library-runtime-r01.json, so no external delivery zip is needed.

Rows marked FINDING assert a gap that exists today. If HORUS binds the composition of
`hits`, those rows go red -- which is the correct signal that the finding is closed,
not a regression in this certificate.
"""
import collections, hashlib, importlib.util, json, pathlib, shutil, subprocess, sys, tempfile, zipfile

FAILS = []

def say(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + (f"   [{detail}]" if detail else ""))
    if not ok:
        FAILS.append(label)

def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

RUNTIME_PIN = '15362a18da2c425d3e92cda83ca51d16c5aea8d9'
SUBJ_BLOB   = '2c6197fda0a77412f71e3f16089b4b224a0e2365'
SUBJ_SHA    = '802640447c962f411a4647456aa3ce4e82401f4fad8a12e7c76b618a06696dca'
OUT_SHA     = 'f0bcab45ecac9f4252be8ef0a3c05cda544dd19438b40d2c2759935b86c54cdd'
HITS_LINE   = "hits = [k for k in lookup(query) if k not in excluded][:3]"


def run_subject(src, pkg):
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        p = d / 'subject.py'
        p.write_text(src, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', '-B', str(p), str(pkg)],
                           capture_output=True, text=True)
        rows = []
        for line in r.stdout.strip().splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
        return r, {x['case']: x['hits'] for x in rows if 'case' in x}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def arm(label, src, pkg, old, new, expect_fire, finding=False):
    """Substitute one unique anchor in a disposable copy. Never writes the original."""
    n = src.count(old)
    if n != 1:
        say(False, f"{label}: anchor not unique ({n} occurrences) -- NOT MUTATED, arm inert")
        return None
    mutant = src.replace(old, new)
    if mutant == src:
        say(False, f"{label}: substitution inert -- arm proves nothing")
        return None
    r, hits = run_subject(mutant, pkg)
    fired = r.returncode != 0
    err = (r.stderr.strip().splitlines() or [''])[-1]
    tag = "FINDING " if finding else ""
    say(fired == expect_fire,
        f"{tag}{label}: exit {r.returncode}, {'fired' if fired else 'silent'}"
        f" (expected {'fire' if expect_fire else 'silent'})",
        err if fired else "")
    return hits


def main(root):
    root = pathlib.Path(root)
    runtime = root / 'tools' / 'portable' / 'library-runtime-r01.json'
    subject = root / 'horus-cycle-exchange' / 'horus_request_boundary_r13.py'
    recorded = root / 'horus-cycle-exchange' / 'horus_request_boundary_r13.jsonl'
    for p in (runtime, subject, recorded):
        if not p.is_file():
            print(f"UNVERIFIED: required input absent: {p}")
            return 2

    print("1. Declared identities, measured at source")
    raw = runtime.read_bytes()
    say(blob(raw) == RUNTIME_PIN, "pinned runtime blob", blob(raw))
    ssrc = subject.read_bytes()
    say(blob(ssrc) == SUBJ_BLOB, "R13 subject blob", blob(ssrc))
    say(hashlib.sha256(ssrc).hexdigest() == SUBJ_SHA, "R13 subject sha256")
    rec = recorded.read_bytes()
    say(hashlib.sha256(rec).hexdigest() == OUT_SHA, "R13 recorded-output sha256")

    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        pkgdir = tmp / 'pkg' / 'portable'
        pkgdir.mkdir(parents=True)
        (pkgdir / 'library-runtime-r01.json').write_bytes(raw)
        pkg = tmp / 'package.zip'
        with zipfile.ZipFile(pkg, 'w') as z:
            z.write(pkgdir / 'library-runtime-r01.json', 'portable/library-runtime-r01.json')

        print("\n2. Re-execution, compared byte for byte against the recorded output")
        src = ssrc.decode('utf-8')
        r, base = run_subject(src, pkg)
        say(r.returncode == 0, "subject exits 0", f"exit {r.returncode}")
        mine = r.stdout.encode('utf-8')
        say(hashlib.sha256(mine).hexdigest() == OUT_SHA,
            "my stdout == recorded output, byte for byte",
            hashlib.sha256(mine).hexdigest()[:16])
        say(mine == rec, "byte-identical to the committed .jsonl")

        print("\n3. HORUS's three recorded falsifiers, re-driven")
        arm("bypass_other", src, pkg,
            "if mode == 'other': return 'NO_SEARCH', []",
            "if mode == 'other': return 'CANDIDATES', lookup(query)[:3]", True)
        arm("drop_exclusion", src, pkg, "if k not in excluded", "if True", True)
        arm("promote_assessment", src, pkg,
            "'ASSESSMENT_REQUIRED' if mode == 'assess' else 'CANDIDATES'", "'CANDIDATES'", True)

        print("\n4. Four arms HORUS did not run")
        arm("bypass_ambiguous", src, pkg,
            "if mode == 'ambiguous': return 'UNRESOLVED', []",
            "if mode == 'ambiguous': pass", True)
        arm("accept_unknown_exclusion", src, pkg,
            "or not set(excluded) <= cards", "", True)

        # The record states the route "filters explicit excluded IDs before limiting to
        # three". Neither half of that sentence is bound by an assertion.
        h1 = arm("limit_before_filter", src, pkg, HITS_LINE,
                 "hits = [k for k in lookup(query)[:3] if k not in excluded]",
                 False, finding=True)
        h2 = arm("no_limit", src, pkg, HITS_LINE,
                 "hits = [k for k in lookup(query) if k not in excluded]",
                 False, finding=True)
        h3 = arm("reverse_order", src, pkg, HITS_LINE, HITS_LINE + "[::-1]",
                 False, finding=True)

        print("\n5. Those three arms are silent, but are they inert?")
        for label, got in (("limit_before_filter", h1), ("no_limit", h2), ("reverse_order", h3)):
            if got is None:
                say(False, f"{label}: no output to compare")
                continue
            changed = [c for c in base if base[c] != got.get(c)]
            say(bool(changed),
                f"{label} changed observable behaviour on {len(changed)} case(s) "
                f"while the suite still exited 0",
                ", ".join(changed[:3]) + ("..." if len(changed) > 3 else ""))

        print("\n6. Independent coverage of the eleven declared cases")
        spec = importlib.util.spec_from_file_location('r13_subject', subject)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        sig = collections.defaultdict(list)
        for row in mod.CASES:
            sig[(row[2], row[3], tuple(row[4]))].append(row[0])
        dup = {k: v for k, v in sig.items() if len(v) > 1}
        print(f"       declared cases: {len(mod.CASES)}   distinct route() inputs: {len(sig)}")
        for names in dup.values():
            print(f"       input-identical: {names}")
        say(len(sig) == 8 and len(mod.CASES) == 11,
            "FINDING 11 declared cases present 8 distinct route() inputs",
            f"{len(mod.CASES)} -> {len(sig)}")

        vac_mh = [r[0] for r in mod.CASES if r[7] is None]
        vac_mn = [r[0] for r in mod.CASES if r[8] is None]
        say(len(vac_mn) == 10,
            "FINDING the exclusion guarantee is bound by exactly one case",
            f"must_not vacuous on {len(vac_mn)}/{len(mod.CASES)}; must_have vacuous on {len(vac_mh)}/{len(mod.CASES)}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\n" + ("FAILED: " + ", ".join(FAILS) if FAILS else "ALL CHECKS PASSED"))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else
                  pathlib.Path(__file__).resolve().parents[2]))
